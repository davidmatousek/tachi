"""Tests for the link step (F-511; ``specs/511-link-repeated-findings/contracts/links.md``).

The shared code of §6 and §7 first: ``link_findings``, ``link_problems``, the renderer, ``links_block``, ``without_links`` and ``links_prompt``, all
in ``scripts/tachi_parts.py``. Standard library and pytest only, and Python 3.9 syntax.
"""
from __future__ import annotations

import collections
import functools
import sys
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script
from .test_threats_md_join import Run

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import tachi_parsers  # noqa: E402
import tachi_parts as tp  # noqa: E402

LARGE_ARCH = Path(__file__).resolve().parent / "fixtures" / "large_arch"
PR2_RUNS = LARGE_ARCH / "pr2-runs"


def finding(table, component, status, spelled=None, fid=None):
    return {"id": spelled or fid, "table": table, "component": component, "status": status, "threat": "a threat"}


def world():
    """A finding map in ``link_findings``' shape."""
    rows = (("S-10", "spoofing", "API Gateway", "UNCHANGED"), ("S-11", "spoofing", "api   gateway", "UPDATED"),
            ("S-9", "spoofing", "API Gateway", "NEW"), ("S-21", "spoofing", "API Gateway", "NEW"), ("S-22", "spoofing", "API Gateway", "NEW"),
            ("S-30", "spoofing", "Other", "UNCHANGED"), ("T-3", "tampering", "API Gateway", "UNCHANGED"), ("LLM-2", "llm", "Model", "UNCHANGED"),
            ("OI-4", "llm", "Model", "NEW"), ("AG-1", "agentic", "Agent", "UNCHANGED"), ("AG-5", "agentic", "Agent", "NEW"),
            ("AGP-1", "agentic", "Agent", "UNCHANGED"), ("AGP-2", "agentic", "Agent", "NEW"))
    return {fid: finding(table, component, status, "AGP-01" if fid == "AGP-1" else None, fid) for fid, table, component, status in rows}


def entry(new, may_repeat):
    return {"new": new, "may_repeat": may_repeat}


link = entry


def drop(rule, new):
    return {"rule": rule, "new": new}


# =============================================================================
# The rules (links §6)
# =============================================================================

RULES = [
    ("a valid link", [entry("S-21", "S-10")], [link("S-21", "S-10")], []),
    ("an updated target, letter case and runs of spaces ignored", [entry("S-21", "S-11")], [link("S-21", "S-11")], []),
    ("an answer without a link", [entry("S-21", None)], [], []),
    ("a source that isn't a string", [entry(5, "S-10")], [], [drop("bad-id", None)]),
    ("a source that isn't canonical", [entry("S-021", "S-10")], [], [drop("bad-id", None)]),
    ("a target that isn't canonical", [entry("S-21", "S-010")], [], [drop("bad-id", "S-21")]),
    ("a target that isn't a string", [entry("S-21", ["S-10"])], [], [drop("bad-id", "S-21")]),
    ("no link, and a bad source", [entry("nothing", None)], [], [drop("bad-id", None)]),
    ("a carried source", [entry("S-10", "S-30")], [], [drop("source", "S-10")]),
    ("a source that the report doesn't hold", [entry("S-99", "S-10")], [], [drop("source", "S-99")]),
    ("an AGP source never has a link", [entry("AGP-2", "AG-1")], [], [drop("source", "AGP-2")]),
    ("an AGP source without a link", [entry("AGP-2", None)], [], [drop("source", "AGP-2")]),
    ("a NEW target: two NEW findings that repeat each other", [entry("S-21", "S-22"), entry("S-22", "S-21")], [],
     [drop("target", "S-21"), drop("target", "S-22")]),
    ("a target that the report doesn't hold", [entry("S-21", "S-99")], [], [drop("target", "S-21")]),
    ("another component", [entry("S-21", "S-30")], [], [drop("other-group", "S-21")]),
    ("another category table", [entry("S-21", "T-3")], [], [drop("other-group", "S-21")]),
    ("an OI finding beside an LLM one", [entry("OI-4", "LLM-2")], [link("OI-4", "LLM-2")], []),
    ("a carried AGP finding as the target", [entry("AG-5", "AGP-1")], [link("AG-5", "AGP-1")], []),
    ("two NEW findings on one carried one", [entry("S-21", "S-10"), entry("S-22", "S-10")], [link("S-21", "S-10"), link("S-22", "S-10")], []),
    ("a finding named twice", [entry("S-21", "S-10"), entry("S-21", "S-11")], [link("S-21", "S-10")], [drop("second-link", "S-21")]),
    ("a second entry after no link", [entry("S-21", None), entry("S-21", "S-10")], [], [drop("second-link", "S-21")]),
    ("a second entry after a dropped one", [entry("S-21", "S-30"), entry("S-21", "S-10")], [],
     [drop("other-group", "S-21"), drop("second-link", "S-21")]),
    ("a second entry without a link", [entry("S-21", "S-10"), entry("S-21", None)], [link("S-21", "S-10")], [drop("second-link", "S-21")]),
]


@pytest.mark.parametrize("entries, links, dropped", [case[1:] for case in RULES], ids=[case[0] for case in RULES])
def test_link_problems_applies_each_rule(entries, links, dropped):
    assert tp.link_problems(entries, world()) == (links, dropped)


def test_link_problems_with_the_ids_that_a_batch_asked_about_drops_any_other_source_which_answers_nothing():
    entries = [entry("S-22", None), entry("S-22", "S-10"), entry("S-21", "S-10")]
    assert tp.link_problems(entries, world(), asked=["S-21"]) == ([link("S-21", "S-10")], [drop("source", "S-22"), drop("source", "S-22")])


# =============================================================================
# The findings of a report (links §6)
# =============================================================================

def lifecycle_counts(text):
    rows = tachi_parsers.parse_markdown_table(text, section_header="### Finding Lifecycle")
    return {row["Status"]: int(row["Count"]) for row in rows if row["Status"] in ("NEW", "UNCHANGED", "UPDATED")}


@pytest.mark.parametrize("name", ["forms", "report"])
def test_link_findings_reads_every_open_finding_of_a_run_with_its_table_component_status_and_spelling(name):
    raw = (PR2_RUNS / name / "run" / "threats.md").read_bytes()
    found = tp.link_findings(tachi_parsers, raw)
    reference = tachi_parsers.parse_reference_set(raw.decode("utf-8"), name)["open"]
    assert set(found) == {tp.canonical_finding_id(row["id"]) for row in reference}
    for row in reference:
        item = found[tp.canonical_finding_id(row["id"])]
        assert (item["id"], item["component"], item["status"]) == (row["id"], row["component"], row["delta_status"])
        assert item["table"] in tp.CATEGORY_TITLES and item["threat"]
    assert collections.Counter(item["status"] for item in found.values()) == lifecycle_counts(raw.decode("utf-8"))
    assert found["AGP-1"]["id"] == "AGP-01" and found["AGP-1"]["table"] == "agentic"
    groups = collections.defaultdict(set)
    for item in found.values():
        groups[(item["table"], item["component"])].add(item["status"] == "NEW")
    assert sum(kinds == {True, False} for kinds in groups.values()) >= 5


@pytest.mark.parametrize("raw", [None, b"", b"\xff\xfe", b"# A file with no tables\n"])
def test_link_findings_of_a_file_that_cannot_be_read_is_empty(raw):
    assert tp.link_findings(tachi_parsers, raw) == {}


# =============================================================================
# The split line and the table (links §7)
# =============================================================================

LINES = [
    (3, 1, 0, "Of the 3 NEW findings, 1 may repeat a carried finding and 2 have no link."),
    (2, 1, 0, "Of the 2 NEW findings, 1 may repeat a carried finding and 1 has no link."),
    (2, 2, 0, "Of the 2 NEW findings, 2 may repeat a carried finding and 0 have no link."),
    (5, 0, 0, "Of the 5 NEW findings, 0 may repeat a carried finding and 5 have no link."),
    (5, 1, 1, "Of the 5 NEW findings, 1 may repeat a carried finding, 3 have no link, and 1 wasn't checked."),
    (4, 1, 2, "Of the 4 NEW findings, 1 may repeat a carried finding, 1 has no link, and 2 weren't checked."),
    (1, 1, 0, "The one NEW finding may repeat a carried finding."),
    (1, 0, 0, "The one NEW finding has no link."),
    (1, 0, 1, "The one NEW finding wasn't checked."),
    (4, None, 0, "Links were not proposed in this run, so any of the 4 NEW findings may repeat a carried one."),
    (1, None, 0, "Links were not proposed in this run, so the one NEW finding may repeat a carried one."),
]

HEAD = ("### Possible Repeats\n\nA link is a suggestion. The NEW finding stays a finding of its own, with its own alert. It may add an attack path, "
        "a weakness or a component, so read both.\n\n| NEW finding | May repeat | Component | Category |\n"
        "|-------------|------------|-----------|----------|\n")


@pytest.mark.parametrize("new, linked, unchecked, expected", LINES, ids=["%s-%s-%s" % case[:3] for case in LINES])
def test_the_split_line_of_each_state(new, linked, unchecked, expected):
    links = None if linked is None else [link("S-%d" % number, "S-10") for number in range(21, 21 + linked)]
    line, block = tp.render_links(world(), new, links, unchecked)
    assert line == expected and (block is None) == (not linked)
    assert tp.links_block(tp.with_links(BARE, line, block))[0] == expected


def test_the_table_is_in_numeric_id_order_with_section_7s_spelling_and_the_new_findings_component_and_category():
    findings = world()
    findings["S-21"]["component"] = "A | B #1 {{x}} <c>"
    _, block = tp.render_links(findings, 4, [link("AG-5", "AGP-1"), link("S-21", "S-10"), link("S-9", "S-10")])
    assert block == HEAD + ("| S-9 | S-10 | API Gateway | Spoofing |\n"
                            "| S-21 | S-10 | A &#124; B &#35;1 &#123;&#123;x}} &lt;c&gt; | Spoofing |\n"
                            "| AG-5 | AGP-01 | Agent | Agentic |")


def test_the_table_of_a_link_whose_finding_is_not_in_the_report_does_not_raise():
    _, block = tp.render_links({}, 1, [link("S-21", "S-10")])
    assert block == HEAD + "| S-21 | S-10 | \u2014 | \u2014 |"


def test_links_prompt_is_the_one_line_of_section_2():
    assert tp.links_prompt("/p/links-001.json") == "Read and follow the links input at /p/links-001.json. Reply only as your instructions say."


# =============================================================================
# In threats.md (links §7): the reader, the remover and the insertion
# =============================================================================

BARE = """## 7. Recommended Actions

## 8. Delta Summary

### Finding Lifecycle

| Status | Count | Description |
|--------|-------|-------------|
| NEW | 2 | New |
| **Total** | **2** | Sum |

**Updated in this run**:

- S-1: threat changed

### Baseline Reference

| Field | Value |
|-------|-------|
| Source | baseline/threats.md |
"""

LINE = "Of the 2 NEW findings, 1 may repeat a carried finding and 1 has no link."
BLOCK = HEAD + "| S-21 | AGP-01 | API Gateway | Spoofing |"
LINKED = BARE.replace("| Sum |\n\n", "| Sum |\n\n%s\n\n" % LINE).replace("### Baseline Reference", BLOCK + "\n\n### Baseline Reference")


def test_the_insertion_puts_the_line_under_the_total_row_and_the_block_before_the_baseline_reference():
    assert tp.with_links(BARE, LINE, BLOCK) == LINKED
    assert tp.without_links(LINKED) == BARE and tp.without_links(BARE) == BARE
    assert tp.links_block(LINKED) == (LINE, BLOCK, [link("S-21", "AGP-1")])
    assert tp.links_block(BARE) == (None, None, [])


def test_a_second_insertion_replaces_the_links_and_changes_no_byte():
    assert tp.with_links(LINKED, LINE, BLOCK) == LINKED
    line, block = tp.render_links(world(), 2, None)
    failed = tp.with_links(LINKED, line, block)
    assert tp.links_block(failed) == (line, None, []) and tp.without_links(failed) == BARE


@pytest.mark.parametrize("text", ["", "# A report\n", BARE.split("## 8.")[0], BARE.split("### Baseline Reference")[0],
                                  BARE.replace("| **Total** |", "| Total |"), BARE.replace("\n", "\r\n")],
                         ids=["empty", "no-section", "no-section-8", "no-baseline-reference", "no-total-row", "crlf"])
def test_a_report_without_a_place_for_the_links_reads_as_none_and_takes_none(text):
    assert tp.links_block(text) == (None, None, []) and tp.without_links(text) == text
    with pytest.raises(ValueError):
        tp.with_links(text, LINE, BLOCK)


DAMAGED = [
    ("an edited sentence", LINKED.replace("A link is a suggestion.", "A link is a fact."), (LINE, None)),
    ("an edited header", LINKED.replace("| NEW finding |", "| ID |"), (LINE, None)),
    ("a row with three cells", LINKED.replace("| AGP-01 | API Gateway |", "| API Gateway |"), (LINE, None)),
    ("a block with no row", LINKED.replace("| S-21 | AGP-01 | API Gateway | Spoofing |\n", ""), (LINE, None)),
    ("text between the block and the reference", LINKED.replace("### Baseline Reference", "A note.\n\n### Baseline Reference"), (LINE, None)),
    ("an edited line", LINKED.replace("1 has no link", "one has no link"), (None, BLOCK)),
    ("a line that isn't under the table", LINKED.replace("| Sum |\n\n", "| Sum |\n\nA note.\n\n"), (None, BLOCK)),
    ("a line with more on it", LINKED.replace("has no link.", "has no link. More."), (None, BLOCK)),
]


@pytest.mark.parametrize("text, expected", [case[1:] for case in DAMAGED], ids=[case[0] for case in DAMAGED])
def test_a_damaged_part_reads_as_none_and_the_other_part_still_reads(text, expected):
    line, block, rows = tp.links_block(text)
    assert (line, block) == expected and bool(rows) == (block is not None)


def test_a_hand_edited_row_is_read_and_fails_the_rules():
    text = LINKED.replace("| S-21 | AGP-01 |", "| S-021 | the first one |")
    rows = tp.links_block(text)[2]
    assert rows == [link("S-21", "the first one")]
    assert tp.link_problems(rows, world()) == ([], [drop("bad-id", "S-21")])


def test_links_block_and_without_links_never_raise_on_a_cut_or_shuffled_report():
    lines = LINKED.split("\n")
    for index in range(len(lines)):
        for text in ("\n".join(lines[:index]), "\n".join(lines[index:]), "\n".join(lines[:index] + lines[index + 1:]),
                     "\n".join(lines[:index] + [lines[index]] * 2 + lines[index + 1:])):
            tp.links_block(text)
            tp.without_links(text)


@functools.lru_cache(maxsize=None)
def committed_runs():
    """Every committed report with a Section 8, by its path under the large fixture."""
    return {path.relative_to(LARGE_ARCH).as_posix(): path for path in sorted(LARGE_ARCH.rglob("threats.md"))
            if b"### Baseline Reference" in path.read_bytes()}


def linked_copy(text):
    """``text`` with a link from each NEW finding of its own that has a carried finding in its group, and the findings map."""
    findings = tp.link_findings(tachi_parsers, text.encode("utf-8"))
    new = [fid for fid, item in findings.items() if item["status"] == "NEW"]
    links = []
    for source in new:
        for target in findings:
            valid = tp.link_problems([entry(source, target)], findings)[0]
            if valid:
                links.extend(valid)
                break
    line, block = tp.render_links(findings, len(new), links)
    return tp.with_links(text, line, block), line, block, links


def assert_round_trip(text):
    linked, line, block, links = linked_copy(text)
    assert linked != text and tp.without_links(linked) == text and tp.without_links(text) == text
    assert tp.links_block(linked) == (line, block, sorted(links, key=lambda item: tp.finding_sort_key(item["new"])))
    assert tp.with_links(linked, line, block) == linked
    return links


@pytest.mark.parametrize("name", sorted(committed_runs()))
def test_removing_the_links_gives_back_each_committed_runs_bytes(name):
    assert_round_trip(committed_runs()[name].read_bytes().decode("utf-8"))


def test_the_committed_runs_with_groups_of_both_kinds_are_among_them():
    assert {"pr2-runs/forms/run/threats.md", "pr2-runs/report/run/threats.md"} <= set(committed_runs())
    for name in ("forms", "report"):
        assert linked_copy((PR2_RUNS / name / "run" / "threats.md").read_bytes().decode("utf-8"))[3]


def test_removing_the_links_gives_back_a_freshly_joined_reports_bytes(tmp_path):
    joiner = _load_hyphenated_script("join_threats_md_for_the_link_tests", "join-threats-md.py")
    run = Run(tmp_path).ready()
    result = run.join(joiner)
    assert result.code == 0, result.describe()
    assert_round_trip(run.text)
