"""Contract-text drift tests for Feature 488 (PR 1: T028, FR-4, FR-9.1, FR-23; PR 2: T086, sections 4 on).

The scoring rules that PR 1 changed are stated in skills, schemas, templates, the hand-kept adapter copy and the architecture documents.
This module keeps those places in step. It reads text and imports the rules and part-contract modules; it never runs a script, writes a
file or touches the network. PR 1's count keys are pinned in ``test_contract_text_374.py`` (T085). PR 2's sections pin what ``tachi_parts``
holds for the layer and ``AGP-`` plan files, the advisories, the likelihood counts and the warning codes against PR 2's contract.

Inputs (read-only; repository-relative): the files of ``SWEPT_DOCS`` and ``SWEPT_SCRIPTS`` below,
``specs/488-scoring-delta-rules/contracts/pr1-scoring.md``, ``contracts/pr2-detection.md`` in the same folder,
``specs/374-large-architecture-pipeline-resilience/contracts/part-files.md`` and ``tests/scripts/generate_large_arch_fixture.py`` (its
renderer-form methodology only: the generator's other methodology text reproduces what an older release wrote).

``docs/guides/CONSUMER_GUIDE_TACHI.md`` is outside the sweep: the maintainer keeps it unchanged. The ADRs are outside it too, because
they keep their history under dated notes.

Stdlib and pytest only; Python 3.9 syntax; ASCII source.
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest

from .test_contract_text_374 import PART_FILES_CONTRACT, PR2_DETECTION, feature_488_key_sets, section_text, table_after, text_of, ticks

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import tachi_parts  # noqa: E402  -- after the sys.path mutation
import tachi_scoring_rules as rules  # noqa: E402

SKILL = ".claude/skills/tachi-risk-scoring"
REFERENCES = SKILL + "/references"
TRUST_ZONES = REFERENCES + "/trust-zones.md"
SEVERITY_BANDS = REFERENCES + "/severity-bands.md"
OUTPUT_FORMATTING = REFERENCES + "/output-formatting.md"
DISPATCH_RULES = ".claude/skills/tachi-orchestration/references/dispatch-rules.md"
SCORES_TEMPLATE = "templates/tachi/output-schemas/risk-scores.md"
THREATS_TEMPLATE = "templates/tachi/output-schemas/threats.md"
ADAPTER = "adapters/claude-code/agents/risk-scorer.md"
SCHEMA = "schemas/risk-scoring.yaml"
RENDERER = "scripts/render-risk-scores.py"
GENERATOR = "tests/scripts/generate_large_arch_fixture.py"
PR1 = "specs/488-scoring-delta-rules/contracts/pr1-scoring.md"
VARIANCE_RECORD = "https://github.com/davidmatousek/tachi/blob/main/docs/guides/RISK_SCORE_VARIANCE.md"

SWEPT_DOCS = (
    SKILL + "/SKILL.md",
    REFERENCES + "/asset-modifiers.md",
    REFERENCES + "/cvss-vectors.md",
    OUTPUT_FORMATTING,
    REFERENCES + "/reachability-analysis.md",
    SEVERITY_BANDS,
    TRUST_ZONES,
    ".claude/agents/tachi/risk-scorer.md",
    ".claude/commands/tachi.risk-score.md",
    DISPATCH_RULES,
    ".claude/skills/tachi-orchestration/references/baseline-correlation.md",
    ".claude/skills/tachi-shared/references/part-file-contract-shared.md",
    ADAPTER,
    SCORES_TEMPLATE,
    THREATS_TEMPLATE,
    SCHEMA,
    "docs/architecture/01_system_design/README.md",
    "docs/architecture/00_Tech_Stack/README.md",
)
SWEPT_SCRIPTS = (RENDERER, "scripts/tachi_scoring.py", "scripts/tachi_scoring_rules.py")

# A statement of the old bound as a rule that still holds. A description of what an older release did doesn't match.
BOUND_CLAIM = re.compile(r"bounded (scoring|range|within)|score fresh with bounds|then bounded|bound for a NEW finding|to the category bound"
                         r"|(within (\u00b1|\+/-)|plus or minus)\s*1\.0\b", re.IGNORECASE)
# The scripts may say what the old bound was, where they read an old baseline, so only the rule's names are refused there.
BOUND_CLAIM_IN_CODE = re.compile(r"bounded (scoring|range|within)", re.IGNORECASE)
SAME_ISSUE = re.compile(r"(same|single) underlying", re.IGNORECASE)
TOLERANCE_CLAIM = re.compile(r"(\u00b1|\+/-)[\s*]*0\.5|0\.5 tolerance", re.IGNORECASE)


def hits(pattern: "re.Pattern[str]", text: str) -> list:
    return ["line %d: %s" % (number, line.strip()[:160]) for number, line in enumerate(text.splitlines(), 1) if pattern.search(line)]


# =============================================================================
# 1. The bound, the peers and the tolerance claim
# =============================================================================


@pytest.mark.parametrize("path", SWEPT_DOCS + SWEPT_SCRIPTS)
def test_no_swept_file_states_the_old_bound(path):
    pattern = BOUND_CLAIM_IN_CODE if path in SWEPT_SCRIPTS else BOUND_CLAIM
    assert not hits(pattern, text_of(path)), path


@pytest.mark.parametrize("path", [path for path in SWEPT_DOCS if path != SCHEMA])
def test_a_document_names_score_bounds_only_as_legacy(path):
    stray = [line for line in text_of(path).splitlines() if "score_bounds" in line and "legacy" not in line.lower()]
    assert not stray, "%s: %s" % (path, stray[:2])


def test_the_schema_marks_score_bounds_legacy():
    block = text_of(SCHEMA).split("\n  score_bounds:\n", 1)[1].split("properties:", 1)[0]
    assert "Legacy and read-only" in block


@pytest.mark.parametrize("path", SWEPT_DOCS + SWEPT_SCRIPTS)
def test_no_swept_file_calls_a_correlation_group_one_issue(path):
    assert not hits(SAME_ISSUE, text_of(path)), path


@pytest.mark.parametrize("path", [SEVERITY_BANDS, DISPATCH_RULES, THREATS_TEMPLATE])
def test_the_two_peer_limits_are_documented(path):
    text = text_of(path)
    assert "although their threats may differ" in text or "although its threat differs" in text
    assert re.search(r"roadmap still lists (a group's )?peers under (their|its) primary", text), path


@pytest.mark.parametrize("path", [RENDERER, SCORES_TEMPLATE, OUTPUT_FORMATTING, ADAPTER])
def test_the_tolerance_claim_is_gone_and_the_variance_record_is_cited(path):
    text = text_of(path)
    assert not hits(TOLERANCE_CLAIM, text), path
    assert "temperature 0" not in text.lower(), "%s: tachi sets no temperature" % path
    assert VARIANCE_RECORD in text, path


def test_the_generator_s_renderer_form_methodology_makes_no_tolerance_claim():
    method = text_of(GENERATOR).split('SCORING_METHOD_11 = """', 1)[1].split('"""', 1)[0]
    assert "Reproducibility" in method and not hits(TOLERANCE_CLAIM, method)


# =============================================================================
# 2. trust-zones.md 2c states the resolver's rule (pr1 section 3)
# =============================================================================

OUTCOMES = "**No label that denies or lowers trust reads as Trusted.**"


def section_2c() -> str:
    return "## 2c.\n" + section_text(text_of(TRUST_ZONES), "## 2c. Trust Level Normalization", TRUST_ZONES)


def test_2c_states_the_contract_s_rule_word_for_word():
    contract, reference = text_of(PR1), section_2c()
    assert table_after(reference, "## 2c.", where=TRUST_ZONES) == table_after(
        contract, "`trust-zones.md` 2c states this table word for word", where=PR1)
    assert table_after(reference, OUTCOMES, where=TRUST_ZONES) == table_after(contract, OUTCOMES, where=PR1)
    steps = re.findall(r"^[1-9]\. \*\*.*$", contract.split("## 3. The trust resolver", 1)[1].split("\n## 4. ", 1)[0], re.MULTILINE)
    assert len(steps) == 9
    assert not [step[:40] for step in steps if step not in reference.splitlines()]


def test_2c_lists_equal_the_resolver_s():
    reference = section_2c()
    table = table_after(reference, "## 2c.", where=TRUST_ZONES)
    documented = tuple((level, tuple(ticks(words)), tuple(ticks(stems))) for level, words, stems in table.rows)
    assert documented == rules.TRUST_KEYWORDS
    for name in ("TRUST_QUALIFIERS", "TRUST_NEGATIONS", "TRUST_LOWERING"):
        lines = [line for line in reference.splitlines() if "(`%s`): " % name in line]
        assert len(lines) == 1, name
        assert tuple(ticks(lines[0].split("): ", 1)[1])) == getattr(rules, name), name


# =============================================================================
# 3. The template's flag legend equals pr1 section 1
# =============================================================================


def test_the_flag_legend_equals_the_contract_s_vocabulary_amendment():
    contract = table_after(text_of(PR1), "## 1. Flag vocabulary amendment", where=PR1)
    legend = table_after(text_of(SCORES_TEMPLATE), "**Flag legend**", where=SCORES_TEMPLATE)
    assert contract.header[:3] == legend.header == ["Flag", "Fires on", "On later runs"]
    live = [row for row in contract.rows if not row[0].startswith("*Retired")]
    assert len(live) == 9
    assert [(row[0], row[2]) for row in legend.rows] == [(row[0], row[2]) for row in live]


def test_the_legend_maps_each_retired_flag_to_its_successor():
    contract = table_after(text_of(PR1), "## 1. Flag vocabulary amendment", where=PR1)
    retired = [flag for row in contract.rows if row[0].startswith("*Retired") for flag in ticks(row[0])]
    assert len(retired) == 2
    paragraph = [line for line in text_of(SCORES_TEMPLATE).splitlines() if line.startswith("**Retired flags.**")]
    assert len(paragraph) == 1 and all("`%s`" % flag in paragraph[0] for flag in retired)
    assert "it is now `unchecked:reachability:rule-not-applied`" in paragraph[0]
    assert "The second becomes `corrected:cvss_base:bound-removed`" in paragraph[0]


# =============================================================================
# 4. PR 2: the layer and AGP- plan schemas equal pr2 section 11 (T086; T069 pins the pass's five)
# =============================================================================

# The Feature 488 key sets that exist from T049. The pass's own come with T049b.
PLAN_KEY_SETS = ("layers", "layers-component", "agp-plan", "agp-facts", "agp-new", "agp-cells", "agp-resolved", "advisory")
SCHEMA_CONSTANTS = ("INVENTORY_SCHEMA", "LAYERS_SCHEMA", "AGP_PLAN_SCHEMA")
CLOSED_VALUES = ("LAYER_RULES", "AGP_PATTERNS", "AGP_CAUSES", "AGP_CONDITIONS", "CHANGE_STATES", "ADVISORY_CODES")


def pr2_row(anchor: str, name: str) -> list:
    """The one row of the pr2 contract's table after ``anchor`` whose first cell names ``name``."""
    rows = [row for row in table_after(text_of(PR2_DETECTION), anchor, where=PR2_DETECTION).rows if name in ticks(row[0])]
    assert len(rows) == 1, "%s: %d rows name %s" % (PR2_DETECTION, len(rows), name)
    return rows[0]


@pytest.mark.parametrize("name", PLAN_KEY_SETS)
def test_a_key_set_equals_the_contract_s_table(name):
    assert name in feature_488_key_sets()
    required, optional = tachi_parts.KEY_SETS[name]
    assert (sorted(required), optional) == (sorted(ticks(pr2_row("**Key sets** (`KEY_SETS` names", name)[1])), ())


@pytest.mark.parametrize("constant", SCHEMA_CONSTANTS)
def test_a_schema_s_value_cap_and_validator_equal_the_contract_s(constant):
    _, value, cap, validator, _ = pr2_row("## 11. Key sets", constant)
    number, unit = cap.split()
    schema = getattr(tachi_parts, constant)
    assert [schema] == ticks(value)
    assert tachi_parts.MAX_DOCUMENT_BYTES[schema] == int(number) * {"KiB": 1024, "MiB": 1024 * 1024}[unit]
    assert callable(getattr(tachi_parts, ticks(validator)[0]))


@pytest.mark.parametrize("name", CLOSED_VALUES)
def test_a_closed_list_equals_the_contract_s(name):
    # A value cell may go on after a semicolon to say what one object also takes.
    assert list(getattr(tachi_parts, name)) == ticks(pr2_row("**Closed values:**", name)[1].split(";")[0])


# =============================================================================
# 5. PR 2: the likelihood counts, the warning codes and the advisory codes (pr2 sections 8 and 9)
# =============================================================================


def test_the_six_likelihood_counts_are_the_last_of_the_threat_model_s():
    lines = [line for line in text_of(PR2_DETECTION).splitlines() if line.startswith("`THREAT_MODEL_COUNTS` gains, last and in this order: ")]
    assert len(lines) == 1
    keys = ticks(lines[0].split("in this order: ", 1)[1].split(". ", 1)[0])
    assert len(keys) == 6 and list(tachi_parts.THREAT_MODEL_COUNTS[-6:]) == keys


def pr2_warning_codes() -> list:
    return [ticks(row[0])[0] for row in table_after(text_of(PR2_DETECTION), "Each warning's detail is at most", where=PR2_DETECTION).rows]


def test_the_four_warning_codes_are_the_last_of_the_provenance_check_s():
    codes = pr2_warning_codes()
    assert len(codes) == 4 and list(tachi_parts.HANDOFF_WARNING_CODES_BY_CHECK["provenance"][-4:]) == codes


def test_part_files_names_the_new_warning_and_advisory_codes():
    text = text_of(PART_FILES_CONTRACT)
    warnings = [line for line in text.splitlines() if line.startswith("| `warnings` |") and "The codes are closed" in line]
    advisories = [line for line in text.splitlines() if line.startswith("- **Advisories**")]
    assert len(warnings) == 1 and len(advisories) == 1
    assert not set(pr2_warning_codes()) - set(ticks(warnings[0]))
    assert not set(tachi_parts.ADVISORY_CODES) - set(ticks(advisories[0]))
