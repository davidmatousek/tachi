"""The likelihood rubric and its calibration check (Feature 488 T052; FR-10, FR-11, SC-7; contracts/pr2-detection.md §8).

Two halves. The drift checks: one rubric, in ``severity-bands-shared.md``; every threat agent and adapter copy points to it and states no scale of
its own; and no text leans a rating upward. The advisory: ``check-threat-model.py``'s pure comparison of the six likelihood counts, on seeded skewed,
balanced and small sets and on P-12's recorded counts (``test-results/p12-thresholds.md``).
"""
from __future__ import annotations

import re
import sys
from pathlib import Path

import pytest
import yaml

from ..conftest import _load_hyphenated_script

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import tachi_parts as tp  # noqa: E402

SHARED = ".claude/skills/tachi-shared/references/severity-bands-shared.md"
HEADING = "## Likelihood Rubric"
AGENTS = [".claude/agents/tachi/%s.md" % name[len("tachi-"):] for name in tp.ROSTER]
ADAPTERS = ["adapters/claude-code/agents/%s.md" % stem for stem in (
    "denial-of-service", "info-disclosure", "privilege-escalation", "repudiation", "spoofing", "tampering")]
FORMAT = ".claude/skills/tachi-shared/references/finding-format-shared.md"   # every threat agent reads it
POINTER_FILES = AGENTS + ADAPTERS

# What a sentence about likelihood may not hold: a level, or a factor to rate it by. The rubric is the one place for both.
SCALE = re.compile(r"\b(?:LOW|MEDIUM|HIGH)\b|OWASP factors|(?i:attacker (?:skill|motivation|awareness)|opportunity|ease of|detection (?:difficulty|capability)|"
                   r"availability of|tool(?:ing)? availability|exposure surface|access surface|log coverage|input validation coverage)")
# A kind of deployment may set impact and nothing else (pr2 §8a): in such a sentence, only "<level> impact" may name a level.
DEPLOYMENT = re.compile(r"stakes|deployment|consumer-facing|vulnerable[- ]population", re.I)
TIED = re.compile(r"(?<!-)\b(?:LOW|MEDIUM|HIGH|CRITICAL|Critical)\b|severity (?:baseline|floor)")   # not "Decision-Critical"
EXAMPLE = re.compile(r"^(likelihood|impact|risk_level): (\w+)$|^\| `(likelihood|impact|risk_level)` \|.*\| `(\w+)` \|$")
UP_BIASED = re.compile(r"worst[- ]case|rate (?:it |them )?(?:the )?higher|when in doubt|err on the side|round(?:ed)? up|(?:choose|pick|take|use) the higher",
                       re.I)


def read(path):
    return (REPO_ROOT / path).read_text(encoding="utf-8")


def rubric():
    """The rubric's section, from its heading to the next ``## `` heading."""
    text = read(SHARED)
    assert text.count("\n%s\n" % HEADING) == 1, "expected one rubric heading"
    return text.split("\n%s\n" % HEADING)[1].split("\n## ")[0]


def likelihood_sentences(text):
    """Each sentence outside code fences that names likelihood. A table row gives its description cell only (its example cell isn't a statement),
    and the 3x3 matrix's header row is the matrix, not a scale."""
    found, fenced = [], False
    for line in text.split("\n"):
        if line.startswith("```"):
            fenced = not fenced
            continue
        if fenced or "LOW Likelihood" in line:
            continue
        if line.startswith("|"):
            line = "|".join(line.split("|")[1:3])
        found += [s for s in re.split(r"(?<=\.)\s+", line) if "likelihood" in s.lower()]
    return found


# =============================================================================
# 1. One rubric (FR-10, S-10)
# =============================================================================

def test_the_shared_severity_file_holds_the_one_rubric():
    others = [p for root in (".claude/agents/tachi", ".claude/skills", "adapters") for p in (REPO_ROOT / root).rglob("*.md")
              if p != REPO_ROOT / SHARED and re.search(r"^#+ .*Likelihood Rubric", p.read_text(encoding="utf-8"), re.M)]
    assert rubric() and others == []


def test_the_rubric_defines_three_levels_by_access_preconditions_and_known_techniques():
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in rubric().split("\n") if line.startswith("|")]
    table = {row[0]: row[1:] for row in rows}
    assert table["Level"] == ["Attacker access", "Preconditions", "Known techniques"]
    for level in ("HIGH", "MEDIUM", "LOW"):
        assert len(table[level]) == 3 and all(table[level]), level


def test_the_rubric_maps_to_the_owasp_factors_and_says_that_it_is_tachis():
    text = rubric()
    assert "OWASP Risk Rating" in text and "tachi's" in text
    for factor in ("skill level", "motive", "opportunity", "size", "ease of discovery", "ease of exploit", "awareness", "intrusion detection"):
        assert factor in text.lower(), factor


def test_the_tie_break_takes_the_dimensions_in_order_and_ends_at_medium():
    found = [line for line in rubric().split("\n") if line.startswith("**Tie-break.**")]
    assert len(found) == 1
    text = found[0].lower()
    places = [text.index(dimension) for dimension in ("attacker access", "preconditions", "known techniques")]
    assert places == sorted(places)
    assert "rate it medium" in text and "both levels" in text and text.index("rate it medium") > places[-1]


@pytest.mark.parametrize("path", POINTER_FILES)
def test_each_threat_agent_and_adapter_points_to_the_rubric_once(path):
    found = [line for line in read(path).split("\n") if "Likelihood Rubric" in line]
    assert len(found) == 1 and SHARED in found[0], found


@pytest.mark.parametrize("path", POINTER_FILES)
def test_no_threat_agent_or_adapter_states_a_likelihood_scale_of_its_own(path):
    sentences = likelihood_sentences(read(path))
    assert sentences, "a threat agent names the likelihood it rates"
    assert [s for s in sentences if SCALE.search(s)] == []


def test_the_finding_schema_points_to_the_rubric():
    described = yaml.safe_load(read("schemas/finding.yaml"))["finding"]["likelihood"]["description"]
    assert "Likelihood Rubric" in described and SHARED in described
    assert not SCALE.search(described)


def test_the_finding_format_points_to_the_rubric_and_states_no_scale():
    found = [line for line in read(FORMAT).split("\n") if "Likelihood Rubric" in line]
    assert len(found) == 1 and "severity-bands-shared.md" in found[0], found
    guidance = [s for s in likelihood_sentences(found[0]) if "Pick" not in s]
    assert guidance and not any(SCALE.search(s) for s in guidance)
    assert "for likelihood" not in read(FORMAT)


@pytest.mark.parametrize("path", POINTER_FILES + [SHARED, FORMAT, "schemas/finding.yaml"])
def test_no_wording_leans_a_rating_upward(path):
    assert UP_BIASED.findall(read(path)) == []


@pytest.mark.parametrize("path", POINTER_FILES)
def test_no_agent_ties_a_kind_of_deployment_to_a_likelihood_or_a_risk_level(path):
    sentences = [s for line in read(path).split("\n") for s in re.split(r"(?<=\.)\s+", line) if DEPLOYMENT.search(s)]
    assert [s for s in sentences if TIED.search(re.sub(r"\b(?:LOW|MEDIUM|HIGH) impact\b", "", s))] == []


def examples(text):
    """Each example finding's ``(likelihood, impact, risk_level)``: a YAML example's three lines, or an adapter's three field rows."""
    found, seen = [], {}
    for match in filter(None, map(EXAMPLE.match, text.split("\n"))):
        name, value = match.group(1) or match.group(3), match.group(2) or match.group(4)
        seen[name] = value
        if name == "risk_level":
            found.append((seen.pop("likelihood"), seen.pop("impact"), seen.pop("risk_level")))
    return found


@pytest.mark.parametrize("path", AGENTS + sorted("adapters/claude-code/agents/%s" % p.name for p in (REPO_ROOT / "adapters/claude-code/agents").glob("*.md")))
def test_each_example_findings_risk_level_is_what_the_matrix_gives(path):
    found = examples(read(path))
    assert found or path not in POINTER_FILES, "each of these files shows an example"
    assert [row for row in found if tp.risk_level(row[0], row[1]) != row[2]] == []


# =============================================================================
# 2. The calibration advisory's comparison (FR-11, SC-7; pr2 §8)
# =============================================================================

@pytest.fixture(scope="module")
def chk():
    return _load_hyphenated_script("check_threat_model_for_the_rubric", "check-threat-model.py")


def counts(new_high, new, carried_high, carried):
    """The six counts for two groups, the findings that aren't HIGH split between MEDIUM and LOW."""
    found = {}
    for group, high, total in (("new", new_high, new), ("carried", carried_high, carried)):
        low = (total - high) // 2
        found.update({"likelihood_%s_high" % group: high, "likelihood_%s_medium" % group: total - high - low, "likelihood_%s_low" % group: low})
    return found


def test_the_thresholds_are_p12s(chk):
    assert (chk.CALIBRATION_MIN_FINDINGS, chk.CALIBRATION_GAP_POINTS) == (30, 15)


@pytest.mark.parametrize("sets,fires", [
    ((2, 60, 24, 60), True),       # skewed: new findings rated lower
    ((30, 60, 6, 60), True),       # skewed the other way
    ((11, 60, 13, 60), False),     # balanced
    ((29, 29, 0, 100), False),     # small: the new group is under the minimum, whatever the gap
    ((0, 100, 29, 29), False),     # small: the carried group
    ((30, 30, 0, 30), True),       # both at the minimum
    ((0, 0, 24, 60), False),       # no NEW finding at all
    ((30, 100, 15, 100), True),    # exactly 15 points
    ((29, 100, 15, 100), False),   # 14 points
    ((15, 60, 4, 40), True),       # exactly 15 points across unequal groups: 25% against 10%
], ids=["skewed-low", "skewed-high", "balanced", "small-new", "small-carried", "at-the-minimum", "no-new", "at-the-gap", "under-the-gap", "unequal-at-the-gap"])
def test_the_advisory_fires_only_on_two_large_groups_far_apart(chk, sets, fires):
    assert (chk.calibration_advisory(counts(*sets)) is not None) is fires


@pytest.mark.parametrize("sets,fires", [
    ((1, 185, 44, 202), True),                                                              # (a) #397's counts
    ((1, 105, 2, 67), False), ((1, 105, 2, 80), False), ((2, 67, 2, 80), False),           # (b) run-to-run noise
    ((12, 41, 1, 105), True), ((12, 41, 2, 67), True), ((12, 41, 2, 80), True),            # (c) 12 of 41 against the three runs
    ((12, 70, 10, 67), False),                                                             # (d) the two L0 runs
    ((1, 105, 116, 405), True), ((2, 67, 116, 405), True), ((2, 80, 116, 405), True),      # (d) each run against the fixture's carried findings
], ids=["a", "b-1-2", "b-1-3", "b-2-3", "c-1", "c-2", "c-3", "d-L0", "d-fixture-1", "d-fixture-2", "d-fixture-3"])
def test_p12s_recorded_counts_give_the_recorded_results(chk, sets, fires):
    assert (chk.calibration_advisory(counts(*sets)) is not None) is fires


def test_the_advisorys_text_is_fixed_and_names_both_groups(chk):
    assert chk.calibration_advisory(counts(1, 185, 44, 202)) == (
        "1 of 185 new findings are rated HIGH for likelihood (0.5%), against 44 of 202 carried findings (21.8%). The difference may be legitimate: "
        "the new findings may be of a different kind. Older ratings may also predate the rubric in "
        ".claude/skills/tachi-shared/references/severity-bands-shared.md. No rating was changed. To check, compare a few HIGH and a few MEDIUM "
        "findings of each group with the rubric.")


def test_a_percentage_has_one_decimal_rounded_half_up(chk):
    detail = chk.calibration_advisory(counts(3, 48, 30, 48))   # 6.25% and 62.5%
    assert "(6.3%)" in detail and "(62.5%)" in detail
