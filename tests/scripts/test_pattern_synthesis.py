"""Phase 3.6 pattern synthesis (Feature 142) on small architectures, through ``scripts/tachi_maestro_rules.py`` (F-488 T057).

The engine was agent text until F-488, and this module tested a copy of the algorithm and of the rule table. It now tests the
shipped rules. The expectations that moved, each by pr2 §3:

- R-02 and R-04 also need one of their definitions' keyword indicators in the finding's text (FR-17).
- No two rules share a priority, so no finding gets ``multiple``. The synthetic tied rules are gone with the copy.
- An ``AGP-`` finding is suppressed only by a carried ``AGP-`` finding of its pattern, not by a labelled or similar finding.
- ``AGP-`` IDs are ``AGP-1``, not ``AGP-01``.
- ``mermaid-agentic-app`` is rebuilt from the real example: it has one agent, because a tool server isn't one (M-3), so it
  fails the multi-agent test.
"""

from __future__ import annotations

import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import tachi_maestro_rules as rules  # noqa: E402
from tachi_parsers import VALID_AGENTIC_PATTERNS, parse_markdown_table, parse_threats_findings  # noqa: E402

FIXTURES_DIR = Path(__file__).parent / "fixtures" / "pattern_synthesis"
BASELINES = ("web_app", "microservices", "ascii_web_api", "free_text_microservice", "mermaid_agentic_app")
EXTENDED = "agentic_app_extended"
GENERATORS = ["agent_collusion", "temporal_attack", "emergent_behavior"]


def _architecture(name):
    data = yaml.safe_load((FIXTURES_DIR / ("arch_%s.yaml" % name)).read_text(encoding="utf-8"))
    return rules.Architecture(
        [rules.Component(c["name"], c["type"], c.get("description", "")) for c in data["components"]],
        [rules.Flow(f["source"], f["destination"]) for f in data["data_flows"]])


def _gate(name):
    return rules.multi_agent(*_architecture(name))


def _classify(finding_id, text, component, name=EXTENDED):
    architecture = _architecture(name)
    by_name = {c.name: c for c in architecture.components}
    return rules.classify_pattern(rules.FindingText(finding_id, text), rules.multi_agent(*architecture), by_name[component],
                                  architecture.flows)


def _plan(name, carried=(), high_water=0):
    architecture = _architecture(name)
    return rules.generate_agp(rules.multi_agent(*architecture), architecture, rules.BaselineAgp(carried, high_water, "unchanged"))


# =============================================================================
# The multi-agent test
# =============================================================================


@pytest.mark.parametrize("name", BASELINES + ("single_agent_with_fine_tuning",))
def test_the_multi_agent_test_fails_on_the_baselines_and_on_one_agent(name):
    gate = _gate(name)
    assert (gate.passed, gate.reason) == (False, "no condition holds")


def test_the_extended_architecture_passes_on_all_three_conditions():
    gate = _gate(EXTENDED)
    assert gate.passed and gate.persistent_state
    assert gate.agents == ("LLM Agent Orchestrator", "Specialist Agent", "Inter-Agent Channel")
    assert gate.reason == "3 agents; inter-agent data flow; keywords: multi-agent"


def test_the_mermaid_fixture_is_the_real_example():
    text = (REPO_ROOT / "examples" / "mermaid-agentic-app" / "threats.md").read_text(encoding="utf-8")
    components, flows = _architecture("mermaid_agentic_app")
    assert components == [rules.Component(row["Component"], row["Type"], row["Description"])
                          for row in parse_markdown_table(text, "### Components")]
    assert flows == [rules.Flow(row["Source"], row["Destination"]) for row in parse_markdown_table(text, "### Data Flows")]
    assert _gate("mermaid_agentic_app").agents == ("LLM Agent Orchestrator",)


# =============================================================================
# Classification
# =============================================================================


def test_the_lowest_priority_wins():
    """Coordination (R-01, priority 10) and identity spoofing (R-04, priority 40) in one finding."""
    assert _classify("AG-9", "Coordinated peer-agent exploit with identity spoofing.", "LLM Agent Orchestrator") == "agent_collusion"


@pytest.mark.parametrize("finding_id, text", [
    ("R-1", "The agent denies an action it took."),
    ("AG-2", "A benign workflow handles a simple user query."),
])
def test_a_finding_that_no_rule_matches_is_none(finding_id, text):
    assert _classify(finding_id, text, "LLM Agent Orchestrator") == "none"


def test_r03_needs_one_of_its_words():
    assert _classify("AG-20", "A cascade of agent interactions amplifies errors.", "Specialist Agent") == "emergent_behavior"
    assert _classify("AG-21", "A benign workflow handles a simple user query.", "Specialist Agent") == "none"


def test_no_architecture_that_fails_the_test_gets_a_label():
    for name in BASELINES + ("single_agent_with_fine_tuning",):
        first = _architecture(name).components[0].name
        assert _classify("AG-1", "Coordinated cascading impersonation of a peer, then dormant.", first, name) == "none", name


def test_a_finding_keeps_its_label_in_any_order():
    findings = [("S-2", "Identity impersonation across peer agents.", "Specialist Agent"),
                ("D-3", "Resource monopolization by one peer agent.", "Inter-Agent Channel"),
                ("AG-1", "Cascading agent interactions amplify failures.", "LLM Agent Orchestrator")]
    forward = [_classify(*finding) for finding in findings]
    assert forward == [_classify(*finding) for finding in reversed(findings)][::-1]
    assert forward == ["trust_exploitation", "resource_competition", "emergent_behavior"]


# =============================================================================
# AGP- generation
# =============================================================================


def test_one_finding_for_each_uncovered_pattern():
    plan = _plan(EXTENDED)
    assert [(item["id"], item["pattern"]) for item in plan.new] == list(zip(("AGP-1", "AGP-2", "AGP-3"), GENERATORS))
    assert [plan.cells[item["id"]]["component"] for item in plan.new] == [
        "LLM Agent Orchestrator", "Learning Loop", "LLM Agent Orchestrator"]


def test_a_carried_pattern_is_not_generated_again_and_the_ids_continue():
    plan = _plan(EXTENDED, carried=[("AGP-4", "agent_collusion")])
    assert plan.kept == ["AGP-4"]
    assert [(item["id"], item["pattern"]) for item in plan.new] == [("AGP-5", "temporal_attack"), ("AGP-6", "emergent_behavior")]


def test_a_second_run_over_the_first_runs_findings_adds_none():
    first = _plan(EXTENDED)
    again = _plan(EXTENDED, carried=[(item["id"], item["pattern"]) for item in first.new])
    assert (again.new, again.kept, again.resolved) == ([], ["AGP-1", "AGP-2", "AGP-3"], [])


@pytest.mark.parametrize("name", BASELINES + ("single_agent_with_fine_tuning",))
def test_nothing_is_generated_when_the_test_fails(name):
    assert _plan(name).new == []


def test_the_same_input_gives_the_same_plan():
    assert _plan(EXTENDED) == _plan(EXTENDED)


# =============================================================================
# Backward compatibility (FR-017)
# =============================================================================


def test_pre_f142_threats_md_parses_with_default_none():
    findings = parse_threats_findings((FIXTURES_DIR / "threats_pre_f142.md").read_text(encoding="utf-8"))
    assert len(findings) == 3
    assert {finding.get("agentic_pattern", "none") or "none" for finding in findings} == {"none"}


def test_post_f142_threats_md_parses_findings():
    """The Pattern column doesn't break the Section 7 rows, and an AGP- ID is a regular ID."""
    findings = parse_threats_findings((FIXTURES_DIR / "threats_post_f142.md").read_text(encoding="utf-8"))
    assert len(findings) == 5 and "AGP-01" in {finding["id"] for finding in findings}


def test_the_patterns_of_the_rules_are_the_schema_enums_six():
    assert len(VALID_AGENTIC_PATTERNS) == 8
    assert {rule["pattern"] for rule in rules.RULES} == set(VALID_AGENTIC_PATTERNS) - {"none", "multiple"}
