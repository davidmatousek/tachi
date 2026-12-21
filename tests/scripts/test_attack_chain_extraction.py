"""Integration tests for attack chain extraction in extract-report-data.py.

Tests parse_attack_chains fixture parsing, Mermaid flowchart syntax generation,
Typst data structure injection, and the conditional has-attack-chains gate.
"""

import importlib.util
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pytest

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPT_PATH = REPO_ROOT / "scripts" / "extract-report-data.py"
TEMPLATE_DIR = REPO_ROOT / "templates" / "tachi" / "security-report"

# Import the hyphenated module via importlib
sys.path.insert(0, str(REPO_ROOT / "scripts"))
_spec = importlib.util.spec_from_file_location("extract_report_data", str(SCRIPT_PATH))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)

generate_chain_mermaid = _mod.generate_chain_mermaid
prepare_attack_chains = _mod.prepare_attack_chains
generate_report_data_typ = _mod.generate_report_data_typ
_MAESTRO_LAYER_NAMES = _mod._MAESTRO_LAYER_NAMES
_MAESTRO_LAYER_COLORS = _mod._MAESTRO_LAYER_COLORS

from tachi_parsers import parse_attack_chains


# ---------------------------------------------------------------------------
# Fixtures: sample attack-chains.md content
# ---------------------------------------------------------------------------

SAMPLE_ATTACK_CHAINS_MD = """\
---
schema_version: "1.0"
generated_by: orchestrator
---

# Attack Chain Summary

| Chain ID | Layers | Max Severity | Finding Count | Initial Exploit | Business Impact |
|----------|--------|-------------|---------------|-----------------|-----------------|
| CHAIN-001 | L2 → L3 → L7 | Critical | 3 | Data poisoning at vector store | Unauthorized agent actions |
| CHAIN-002 | L1 → L3 | High | 2 | Model extraction via API | Framework compromise |

## Chain Details

### CHAIN-001: Data Poisoning to Agent Ecosystem Compromise

**Layers**: L2 → L3 → L7
**Max Severity**: Critical
**Surfaced**: Yes

#### Member Findings

| Finding ID | MAESTRO Layer | Role | Component | Category | Severity |
|------------|--------------|------|-----------|----------|----------|
| T-003 | L2 | Initial Exploit | Vector DB | Tampering | High |
| AG-002 | L3 | Intermediate Cascade | Agent Orchestrator | Agentic Threats | Critical |
| S-001 | L7 | Terminal Impact | Chat UI | Spoofing | High |

#### Attack Progression

The attacker poisons the vector store at L2 Data Operations, injecting adversarial embeddings into the RAG pipeline. This enables corrupted context retrieval at L3 Agent Framework, where the orchestrator consumes poisoned data during planning. The compromised plan triggers unauthorized actions at L7 Agent Ecosystem, where the chat UI presents fabricated responses to end users.

#### Chain-Breaking Controls

**Target**: AG-002 (L3)
**Rationale**: Highest betweenness centrality — bridges data layer to ecosystem layer
**Recommendation**: Implement output validation on orchestrator planning stage

### CHAIN-002: Model Extraction to Framework Compromise

**Layers**: L1 → L3
**Max Severity**: High
**Surfaced**: Yes

#### Member Findings

| Finding ID | MAESTRO Layer | Role | Component | Category | Severity |
|------------|--------------|------|-----------|----------|----------|
| I-005 | L1 | Initial Exploit | LLM Service | Information Disclosure | High |
| E-001 | L3 | Terminal Impact | Tool Server | Elevation of Privilege | Medium |

#### Attack Progression

An attacker extracts model weights via the inference API at L1 Foundation Model, gaining knowledge of the model behavior. This enables targeted prompt injection at L3 Agent Framework, escalating privileges on the tool server to execute unauthorized tool calls.

#### Chain-Breaking Controls

**Target**: I-005 (L1)
**Rationale**: Only finding in chain with High severity; initial exploit entry point
**Recommendation**: Rate-limit inference API and add output watermarking
"""

SAMPLE_NO_CHAINS_MD = """\
---
schema_version: "1.0"
---

# Attack Chain Summary

No cross-layer attack chains detected.
"""


# ---------------------------------------------------------------------------
# Test: parse_attack_chains from fixture
# ---------------------------------------------------------------------------

class TestParseAttackChains:

    def test_parse_two_chains(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        assert len(chains) == 2

    def test_chain_001_fields(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        c1 = chains[0]
        assert c1["chain_id"] == "CHAIN-001"
        assert c1["title"] == "Data Poisoning to Agent Ecosystem Compromise"
        assert c1["layers"] == ["L2", "L3", "L7"]
        assert c1["max_severity"] == "Critical"
        assert c1["surfaced"] is True

    def test_chain_001_findings(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        findings = chains[0]["findings"]
        assert len(findings) == 3
        assert findings[0]["finding_id"] == "T-003"
        assert findings[0]["maestro_layer"] == "L2"
        assert findings[0]["role"] == "Initial Exploit"
        assert findings[2]["finding_id"] == "S-001"
        assert findings[2]["role"] == "Terminal Impact"

    def test_chain_001_narrative(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        narrative = chains[0]["narrative"]
        assert "vector store" in narrative.lower()
        assert "L2" in narrative or "Data Operations" in narrative

    def test_chain_001_controls(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        controls = chains[0]["chain_breaking_controls"]
        assert len(controls) == 1
        assert controls[0]["target_finding_id"] == "AG-002"
        assert controls[0]["target_layer"] == "L3"

    def test_chain_002_fields(self):
        chains = parse_attack_chains(SAMPLE_ATTACK_CHAINS_MD)
        c2 = chains[1]
        assert c2["chain_id"] == "CHAIN-002"
        assert c2["layers"] == ["L1", "L3"]
        assert c2["max_severity"] == "High"
        assert c2["surfaced"] is True

    def test_no_chains_returns_empty(self):
        chains = parse_attack_chains(SAMPLE_NO_CHAINS_MD)
        assert chains == []

    def test_empty_content_returns_empty(self):
        assert parse_attack_chains("") == []
        assert parse_attack_chains(None) == []


# ---------------------------------------------------------------------------
# Test: generate_chain_mermaid
# ---------------------------------------------------------------------------

class TestGenerateChainMermaid:

    def _make_chain(self, layers, findings=None):
        if findings is None:
            findings = [
                {"finding_id": f"F-{i}", "maestro_layer": layer,
                 "component": f"Component {i}", "category": "Tampering",
                 "causal_relationship": "enables"}
                for i, layer in enumerate(layers, 1)
            ]
        return {
            "chain_id": "CHAIN-001",
            "title": "Test Chain",
            "layers": layers,
            "findings": findings,
        }

    def test_flowchart_td_header(self):
        chain = self._make_chain(["L2", "L3"])
        mermaid = generate_chain_mermaid(chain)
        assert mermaid.startswith("flowchart TD")

    def test_nodes_contain_layer_names(self):
        chain = self._make_chain(["L2", "L3", "L7"])
        mermaid = generate_chain_mermaid(chain)
        assert "Data Operations" in mermaid
        assert "Agent Framework" in mermaid
        assert "Agent Ecosystem" in mermaid

    def test_nodes_contain_finding_ids(self):
        chain = self._make_chain(["L1", "L3"])
        mermaid = generate_chain_mermaid(chain)
        assert "F-1" in mermaid
        assert "F-2" in mermaid

    def test_edges_with_causal_labels(self):
        chain = self._make_chain(["L2", "L3"])
        mermaid = generate_chain_mermaid(chain)
        assert '-->|"enables"|' in mermaid

    def test_three_node_chain_has_two_edges(self):
        chain = self._make_chain(["L2", "L3", "L7"])
        mermaid = generate_chain_mermaid(chain)
        edge_count = mermaid.count("-->|")
        assert edge_count == 2

    def test_empty_findings_returns_empty(self):
        chain = {"findings": []}
        assert generate_chain_mermaid(chain) == ""

    def test_node_colors_applied(self):
        chain = self._make_chain(["L2"])
        mermaid = generate_chain_mermaid(chain)
        assert _MAESTRO_LAYER_COLORS["L2"] in mermaid

    def test_all_layers_have_names(self):
        for layer_id in ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]:
            assert layer_id in _MAESTRO_LAYER_NAMES

    def test_all_layers_have_colors(self):
        for layer_id in ["L1", "L2", "L3", "L4", "L5", "L6", "L7"]:
            assert layer_id in _MAESTRO_LAYER_COLORS


# ---------------------------------------------------------------------------
# Test: Typst data structure for chains
# ---------------------------------------------------------------------------

class TestTypstChainData:

    def _make_data_with_chains(self, chains=None):
        """Build a minimal data dict with attack chain entries."""
        if chains is None:
            chains = [{
                "chain_id": "CHAIN-001",
                "title": "Test Chain",
                "layers": ["L2", "L3"],
                "max_severity": "Critical",
                "surfaced": True,
                "has_image": False,
                "image_path": "",
                "narrative": "Test narrative text.",
                "findings": [
                    {"finding_id": "T-001", "maestro_layer": "L2"},
                    {"finding_id": "AG-001", "maestro_layer": "L3"},
                ],
                "chain_breaking_controls": [],
            }]
        return {
            "project_name": "Test",
            "assessment_date": "2026-04-12",
            "classification": None,
            "tier": 3,
            "artifacts": {
                "threats_md": True, "threat_report_md": False,
                "risk_scores_md": False, "compensating_controls_md": False,
                "funnel_image": False, "baseball_image": False,
                "architecture_image": False,
            },
            "severity": {"critical": 1, "high": 1, "medium": 0, "low": 0, "note": 0, "total": 2},
            "findings": [],
            "component_distribution": [],
            "executive_narrative": None,
            "funnel_image_path": "",
            "baseball_image_path": "",
            "architecture_image_path": "",
            "maestro_stack_image_path": "",
            "maestro_heatmap_image_path": "",
            "executive_architecture_image_path": "",
            "has_maestro_data": False,
            "maestro_layer_distribution": [],
            "most_exposed_layer": "",
            "maestro_findings_by_layer": [],
            "has_attack_trees": False,
            "attack_trees": [],
            "has_attack_chains": True,
            "attack_chains": chains,
            "has_baseline": False,
            "baseline_source": "",
            "baseline_date": "",
            "baseline_finding_count": "0",
            "baseline_run_id": "",
            "delta_counts": {"new": 0, "unchanged": 0, "updated": 0, "resolved": 0},
            "resolved_findings": [],
            "coverage_matrix": [],
            "controls": [],
            "coverage_summary": {"total-found": 0, "total-partial": 0, "total-missing": 0},
            "remediation_actions": [],
            "scope_components": [],
            "scope_data_flows": [],
            "scope_trust_boundaries": [],
            "scope_boundary_crossings": [],
            "has_logo_primary": False,
            "has_logo_horizontal": False,
            "logo_primary_path": None,
            "logo_primary_dark_path": None,
            "logo_horizontal_path": None,
        }

    def test_has_attack_chains_true(self):
        data = self._make_data_with_chains()
        typst = generate_report_data_typ(data)
        assert "#let has-attack-chains = true" in typst

    def test_has_attack_chains_false_when_empty(self):
        data = self._make_data_with_chains(chains=[])
        data["has_attack_chains"] = False
        typst = generate_report_data_typ(data)
        assert "#let has-attack-chains = false" in typst

    def test_chain_entry_in_typst(self):
        data = self._make_data_with_chains()
        typst = generate_report_data_typ(data)
        assert 'id: "CHAIN-001"' in typst
        assert 'title: "Test Chain"' in typst
        assert "L2" in typst

    def test_finding_ids_in_typst(self):
        data = self._make_data_with_chains()
        typst = generate_report_data_typ(data)
        assert '"T-001"' in typst
        assert '"AG-001"' in typst

    def test_layers_string_in_typst(self):
        data = self._make_data_with_chains()
        typst = generate_report_data_typ(data)
        # The layers are joined with arrow
        assert "L2" in typst and "L3" in typst

    def test_no_chains_emits_empty_array(self):
        data = self._make_data_with_chains(chains=[])
        data["has_attack_chains"] = False
        typst = generate_report_data_typ(data)
        assert "#let attack-chains = ()" in typst

    def test_unsurfaced_chains_not_in_typst(self):
        chains = [{
            "chain_id": "CHAIN-099",
            "title": "Low severity chain",
            "layers": ["L2", "L3"],
            "max_severity": "Low",
            "surfaced": False,
            "findings": [],
            "narrative": "",
            "chain_breaking_controls": [],
        }]
        data = self._make_data_with_chains(chains=chains)
        typst = generate_report_data_typ(data)
        # Unsurfaced chains should not appear in the Typst array
        assert "CHAIN-099" not in typst


# ---------------------------------------------------------------------------
# Test: conditional gate — no chains = no chain variables
# ---------------------------------------------------------------------------

@pytest.fixture
def _no_diagram_renderer(monkeypatch):
    """Stub the chain diagram renderer, as ``_extract`` does: these cases assert on the chain data, so no mmdc is needed and no PNG is written.

    ``extraction-fidelity`` has no mmdc, and a chain file beside the record would otherwise reach it (PD-8)."""
    monkeypatch.setattr(_mod, "_render_chain_diagrams", lambda entries, *args, **kwargs: None)


@pytest.mark.usefixtures("_no_diagram_renderer")
class TestConditionalGate:

    def test_no_chains_file_produces_false_flag(self):
        """When attack-chains.md does not exist, has-attack-chains should be false."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            has_chains, chains = prepare_attack_chains(target, [], TEMPLATE_DIR)
            assert has_chains is False
            assert chains == []

    def test_empty_chains_file_produces_false_flag(self):
        """When attack-chains.md exists but has no chains, return empty."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "attack-chains.md").write_text(SAMPLE_NO_CHAINS_MD, encoding="utf-8")
            has_chains, chains = prepare_attack_chains(target, [], TEMPLATE_DIR)
            assert has_chains is False
            assert chains == []

    def test_valid_chains_file_produces_true_flag(self):
        """When attack-chains.md has valid chains, return True and chain data."""
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp)
            (target / "attack-chains.md").write_text(SAMPLE_ATTACK_CHAINS_MD, encoding="utf-8")
            has_chains, chains = prepare_attack_chains(target, [], TEMPLATE_DIR)
            assert has_chains is True
            assert len(chains) == 2


# ---------------------------------------------------------------------------
# Test: the outcome record, in the report extractor (F-374, ADR-050 D13, FR-K4.1; T120)
#
# prepare_attack_chains reads the record first. generate_report_data_typ emits `#let chain-outcome` only when a record exists, so a pre-fix input's
# report-data.typ is unchanged. main.typ reads it with `default: none`, and the Assessment Scope page prints any outcome other than `chains written`.
# ---------------------------------------------------------------------------

_LABEL = "**Attack chain outcome**: "
_WRITTEN_RECORD = _LABEL + "chains written (2); candidates 2; surfaced 2"
_ZERO_RECORD = _LABEL + "0 chains passed filter (no candidate links); candidates 3"
_SKIPPED_RECORD = _LABEL + "skipped (inventory missing)"
WEB_APP_THREATS = REPO_ROOT / "examples" / "web-app" / "threats.md"   # read only: the tests copy its text into a tmp directory


def _target(tmp_path, record=None, chains=SAMPLE_ATTACK_CHAINS_MD):
    """A run directory: a real ``threats.md`` with the ``record`` line appended (when there is one), and ``attack-chains.md`` (when ``chains``)."""
    text = WEB_APP_THREATS.read_text(encoding="utf-8")
    if record is not None:
        text = text.rstrip("\n") + "\n\n## Attack Chain Outcome\n\n" + record + "\n"
    (tmp_path / "threats.md").write_text(text, encoding="utf-8")
    if chains is not None:
        (tmp_path / "attack-chains.md").write_text(chains, encoding="utf-8")
    return tmp_path


def _extract(monkeypatch, target, out):
    """Run the extractor in-process, as its CLI does, with the diagram renderer stubbed: no mmdc is needed and no PNG is written."""
    monkeypatch.setattr(_mod, "_render_chain_diagrams", lambda entries, *args, **kwargs: None)
    monkeypatch.setattr(sys, "argv", ["extract-report-data.py", "--target-dir", str(target), "--template-dir", str(TEMPLATE_DIR),
                                      "--output", str(out)])
    with pytest.raises(SystemExit) as stop:
        _mod.main()
    assert stop.value.code == 0
    return out.read_text(encoding="utf-8")


@pytest.mark.usefixtures("_no_diagram_renderer")
class TestPrepareAttackChainsReadsTheRecord:
    def test_no_record_reads_the_file_as_before(self, tmp_path):
        has_chains, chains = prepare_attack_chains(_target(tmp_path), [], TEMPLATE_DIR)
        assert has_chains is True and [c["chain_id"] for c in chains] == ["CHAIN-001", "CHAIN-002"]

    def test_a_written_record_reads_the_file(self, tmp_path):
        has_chains, chains = prepare_attack_chains(_target(tmp_path, _WRITTEN_RECORD), [], TEMPLATE_DIR)
        assert has_chains is True and len(chains) == 2

    def test_a_written_record_without_the_file_has_no_chains(self, tmp_path):
        assert prepare_attack_chains(_target(tmp_path, _WRITTEN_RECORD, chains=None), [], TEMPLATE_DIR) == (False, [])

    @pytest.mark.parametrize("record", [_ZERO_RECORD, _SKIPPED_RECORD, _LABEL + "maybe", _SKIPPED_RECORD + "\n" + _ZERO_RECORD],
                             ids=["zero", "skipped", "malformed", "multiple"])
    def test_any_other_record_builds_no_chain_from_a_file_beside_it(self, tmp_path, record):
        assert prepare_attack_chains(_target(tmp_path, record), [], TEMPLATE_DIR) == (False, [])

    def test_a_target_without_threats_md_falls_back_to_the_file(self, tmp_path):
        (tmp_path / "attack-chains.md").write_text(SAMPLE_ATTACK_CHAINS_MD, encoding="utf-8")
        has_chains, _ = prepare_attack_chains(tmp_path, [], TEMPLATE_DIR)
        assert has_chains is True

    def test_chain_ids_past_999_read(self, tmp_path):
        wide = SAMPLE_ATTACK_CHAINS_MD.replace("CHAIN-002", "CHAIN-1002")
        _, chains = prepare_attack_chains(_target(tmp_path, chains=wide), [], TEMPLATE_DIR)
        assert [c["chain_id"] for c in chains] == ["CHAIN-001", "CHAIN-1002"]


class TestChainOutcomeInTheDataFile:
    def _data(self, **extra):
        return TestTypstChainData()._make_data_with_chains(chains=[]) | extra

    def test_no_record_emits_no_variable(self):
        assert "chain-outcome" not in generate_report_data_typ(self._data())

    def test_a_none_outcome_emits_no_variable(self):
        assert generate_report_data_typ(self._data(chain_outcome=None)) == generate_report_data_typ(self._data())

    def test_a_record_emits_one_string_variable_after_the_chain_data(self):
        typst = generate_report_data_typ(self._data(chain_outcome="skipped (inventory missing)"))
        assert typst.count("#let chain-outcome = ") == 1
        assert '#let chain-outcome = "skipped (inventory missing)"' in typst.splitlines()
        assert typst.index("#let attack-chains") < typst.index("#let chain-outcome")

    def test_a_record_changes_only_its_own_line(self):
        plain = generate_report_data_typ(self._data()).splitlines()
        recorded = generate_report_data_typ(self._data(chain_outcome=_ZERO_RECORD[len(_LABEL):])).splitlines()
        assert [line for line in recorded if not line.startswith("#let chain-outcome")] == plain

    def test_the_text_goes_through_the_typst_string_escape(self):
        typst = generate_report_data_typ(self._data(chain_outcome='x "y" \\z'))
        assert '#let chain-outcome = "x \\"y\\" \\\\z"' in typst.splitlines()


class TestExtractorEndToEnd:
    def test_a_pre_fix_input_emits_no_outcome_and_its_chain_pages(self, tmp_path, monkeypatch):
        typst = _extract(monkeypatch, _target(tmp_path), tmp_path / "out.typ")
        assert "chain-outcome" not in typst
        assert "#let has-attack-chains = true" in typst and 'id: "CHAIN-001"' in typst

    def test_a_written_record_emits_the_outcome_and_its_chain_pages(self, tmp_path, monkeypatch):
        typst = _extract(monkeypatch, _target(tmp_path, _WRITTEN_RECORD), tmp_path / "out.typ")
        assert '#let chain-outcome = "chains written (2); candidates 2; surfaced 2"' in typst.splitlines()
        assert "#let has-attack-chains = true" in typst and 'id: "CHAIN-002"' in typst

    @pytest.mark.parametrize("record, shown", [
        (_ZERO_RECORD, "0 chains passed filter (no candidate links); candidates 3"),
        (_SKIPPED_RECORD, "skipped (inventory missing)"),
        (_LABEL + "maybe", "skipped (outcome record malformed)"),
        (_SKIPPED_RECORD + "\n" + _ZERO_RECORD, "skipped (multiple outcome records)"),
    ], ids=["zero", "skipped", "malformed", "multiple"])
    def test_any_other_record_emits_its_line_and_no_chain_page(self, tmp_path, monkeypatch, record, shown):
        typst = _extract(monkeypatch, _target(tmp_path, record), tmp_path / "out.typ")
        assert '#let chain-outcome = "%s"' % shown in typst.splitlines()
        assert "#let has-attack-chains = false" in typst and "#let attack-chains = ()" in typst
        assert "CHAIN-001" not in typst, "a stale chain file never reaches the report"

    def test_a_record_with_no_chain_file_is_the_only_difference_from_a_pre_fix_input(self, tmp_path, monkeypatch):
        (tmp_path / "a").mkdir()
        (tmp_path / "b").mkdir()
        plain = _extract(monkeypatch, _target(tmp_path / "a", chains=None), tmp_path / "a.typ")
        recorded = _extract(monkeypatch, _target(tmp_path / "b", _SKIPPED_RECORD, chains=None), tmp_path / "b.typ")
        assert [line for line in recorded.splitlines() if not line.startswith("#let chain-outcome")] == plain.splitlines()


class TestTemplateReadsTheOutcome:
    """main.typ and scope.typ, read as text: a compile is a PDF render, which the data-layer suites don't run (H2)."""

    MAIN = (TEMPLATE_DIR / "main.typ").read_text(encoding="utf-8")
    SCOPE = (TEMPLATE_DIR / "scope.typ").read_text(encoding="utf-8")

    def test_main_reads_the_variable_with_default_none_and_hands_it_to_the_scope_page(self):
        assert '#let chain-outcome = _report-data-dict.at("chain-outcome", default: none)' in self.MAIN
        scope_call = self.MAIN[self.MAIN.index("#scope-page("):]
        assert "chain-outcome: chain-outcome," in scope_call[:scope_call.index("\n)\n")]

    def test_the_variable_is_read_before_it_is_used(self):
        assert self.MAIN.index("#let chain-outcome") < self.MAIN.index("#scope-page(")
        assert self.MAIN.index("#let _report-data-dict") < self.MAIN.index("#let chain-outcome")

    def test_the_scope_page_defaults_it_to_none_and_prints_every_outcome_but_written(self):
        assert "chain-outcome: none,\n) = {" in self.SCOPE
        note = self.SCOPE[self.SCOPE.index("#let _chain-outcome-note"):self.SCOPE.index("// Exported: scope-page")]
        assert 'chain-outcome == none or chain-outcome.starts-with("chains written")' in note
        assert self.SCOPE.count("\n      _chain-outcome-note(chain-outcome)\n") == 2, "the rich and the degraded scope page both print it"

    def test_the_degraded_and_the_rich_page_end_their_branch_with_the_note(self):
        body = self.SCOPE[self.SCOPE.index("#let scope-page("):]
        assert "_empty-scope-notice(component-count, data-flow-count, trust-boundary-count)\n      _chain-outcome-note(chain-outcome)\n    } else {" in body
        assert "_trust-boundaries-table(trust-boundaries)\n      _chain-outcome-note(chain-outcome)\n    }\n  ]" in body
