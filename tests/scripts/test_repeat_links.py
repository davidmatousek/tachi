"""Tests for the link step (F-511; ``specs/511-link-repeated-findings/contracts/links.md``).

The shared code of §6 and §7 first: ``link_findings``, ``link_problems``, the renderer, ``links_block``, ``without_links`` and ``links_prompt``, all
in ``scripts/tachi_parts.py``. Then the three subcommands of ``scripts/tachi-stage.py`` (§1, §4, §5 and §7), driven in-process through ``main(argv)``
on reports that these tests write in the joiner's shape. Standard library and pytest only, and Python 3.9 syntax.
"""
from __future__ import annotations

import collections
import functools
import hashlib
import json
import os
import sys
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script
from .test_render_risk_scores import invoke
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
    ("a row with a character that no report may hold", LINKED.replace("API Gateway", "API " + chr(0x202E) + " Gateway"), (LINE, None)),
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


# =============================================================================
# A report in the joiner's shape, and a run of the link step on it
# =============================================================================

PLAN = "20261228T101500Z-0123456789ab"
TABLES = [section for section in tp.THREATS_MD_SECTIONS if section.keyed == "prefixes"]
BASELINE_LINES = ('baseline:\n  source: "baseline/threats.md"\n  date: "2026-11-09"\n  finding_count: 3\n'
                  '  run_id: "2026-11-09T10-00-00"\n')


def markdown_table(header, rows):
    lines = ["| %s |" % " | ".join(header), "|%s|" % "|".join("-" * (len(cell) + 2) for cell in header)]
    return "\n".join(lines + ["| %s |" % " | ".join(tp.report_cell(cell) for cell in row) for row in rows])


def report_text(findings, baseline=True):
    """A ``threats.md`` for ``findings``, each ``(ID, component, status, threat)``: the category tables, Section 7 and, on a baseline, Section 8."""
    blocks = ["---\nschema_version: \"1.4\"\n%s---" % (BASELINE_LINES if baseline else ""), "# Threat Model Report"]
    for section in TABLES:
        rows = []
        for fid, component, status, threat in findings:
            if fid.partition("-")[0] in section.prefixes:
                values = {"finding_id": fid, "status": status, "component": component, "maestro_layer": "L1", "threat": threat,
                          "owasp_reference": "ASI-01", "likelihood": "MEDIUM", "impact": "MEDIUM", "risk_level": "Medium", "mitigation": "Fix it"}
                rows.append([values[key] for key in section.keys])
        blocks += list(section.headings) + [markdown_table(section.header, rows)]
    actions = tp.THREATS_MD_BY_KEY["actions"]
    blocks += list(actions.headings) + [markdown_table(actions.header, [
        [fid, status, "Spoofing", "\u2014", component, "L1", threat, "Medium", "Fix it"] for fid, component, status, threat in findings])]
    if baseline:
        new = sum(status == "NEW" for _, _, status, _ in findings)
        blocks += ["## 8. Delta Summary", "### Finding Lifecycle",
                   "| Status | Count | Description |\n|--------|-------|-------------|\n| NEW | %d | New |\n| **Total** | **%d** | Sum |"
                   % (new, len(findings)),
                   "### Baseline Reference", "| Field | Value |\n|-------|-------|\n| Source | baseline/threats.md |"]
    return "\n\n".join(blocks) + "\n"


@pytest.fixture(scope="module")
def stage():
    return _load_hyphenated_script("tachi_stage_for_the_link_tests", "tachi-stage.py")


class LinkRun:
    """One ``--out`` directory with a ``threats.md``, and the link step's calls on it."""

    def __init__(self, stage, root, text):
        self.stage, self.out = stage, Path(root) / "out"
        self.out.mkdir(parents=True, exist_ok=True)
        self.report = self.out / "threats.md"
        self.report.write_bytes(text.encode("utf-8"))
        self.links = self.out / ".tachi-build" / "threat-model" / PLAN / "links"
        self.links.parent.mkdir(parents=True, exist_ok=True)

    def call(self, command, *flags, plan=PLAN):
        return invoke(self.stage, [command, "--out", self.out, "--plan", plan] + list(flags), self.out.parent)

    def ok(self, command, *flags, code=0):
        result = self.call(command, *flags)
        assert result.code == code, result.describe()
        return json.loads(result.out)

    def document(self, *names):
        return json.loads(self.links.joinpath(*names).read_text(encoding="utf-8"))

    def inputs(self):
        folder = self.links / "inputs"
        return [json.loads(path.read_text(encoding="utf-8")) for path in sorted(folder.iterdir())] if folder.exists() else []

    def reply(self, name, answers, retry=False, raw=None, **override):
        """The command's one Write of a reply's block; ``raw`` is a block that the command copied as it stood."""
        document = dict({"schema": "tachi.links-return/1", "batch": name,
                         "findings": [{"new": new, "may_repeat": target} for new, target in answers]}, **override)
        path = self.links / "returns" / (name + (".retry" if retry else "") + ".json")
        path.parent.mkdir(exist_ok=True)
        path.write_text(json.dumps(document) if raw is None else raw, encoding="utf-8")


BANNER = "TACHI THREAT-MODEL LINKS FAILED: "
REMEDY = "Remedy: the run goes on without links: run link-apply --none"
NONE_REMEDY = "Remedy: the run goes on: go to Step 2.8"


def refused(result, code, remedy=REMEDY):
    """A refusal of the link step: its own banner, the reason, one remedy and nothing on stdout."""
    assert result.code == code and result.out == "", result.describe()
    lines = result.err.rstrip("\n").split("\n")
    assert lines[0].startswith(BANNER) and lines[1:] == [remedy], result.describe()


# =============================================================================
# link-plan (links §1, §4 and §5)
# =============================================================================

# B2's shape as the harness grouped it: the NEW findings of each group, in order, by category table. The batches hold 40, 38 and 31.
B2_SHAPE = (
    ("spoofing", "S", [1] * 9), ("tampering", "T", [2, 1, 1, 1, 2, 1, 1, 2, 1]), ("repudiation", "R", [1, 2] + [1] * 7),
    ("information_disclosure", "I", [1, 1, 1, 1, 2, 2, 1, 1, 1]), ("denial_of_service", "D", [2, 3, 1, 1, 2, 1, 1, 1, 1]),
    ("elevation_of_privilege", "E", [1] * 7), ("agentic", "AG", [5, 3, 5, 2, 1]), ("llm", "LLM", [12, 5, 10, 4]))


def shaped(shape, threat="A threat"):
    """Findings in groups of ``shape``'s sizes, each with one carried finding: a table's carried IDs first, then its NEW ones in group order."""
    findings = []
    for table, prefix, sizes in shape:
        number = len(sizes)
        for group, size in enumerate(sizes, 1):
            component = "%s part %d" % (table, group)
            findings.append(("%s-%d" % (prefix, group), component, "UNCHANGED", threat))
            for _ in range(size):
                number += 1
                findings.append(("%s-%d" % (prefix, number), component, "NEW", threat))
    return findings


def test_b2s_shape_gives_the_harness_s_three_batches_of_whole_groups(stage, tmp_path):
    run = LinkRun(stage, tmp_path, report_text(shaped(B2_SHAPE, "A finding about SECRETTHREAT")))
    result = run.call("link-plan")
    assert result.code == 0, result.describe()
    printed, inputs = json.loads(result.out), run.inputs()
    assert [sum(len(group["new"]) for group in document["groups"]) for document in inputs] == [40, 38, 31]
    assert [len(group["new"]) for document in inputs for group in document["groups"]] == [size for _, _, sizes in B2_SHAPE for size in sizes]
    assert [group["category"] for document in inputs for group in document["groups"]] == [
        table for table, _, sizes in B2_SHAPE for _ in sizes]
    assert [document["batch"] for document in inputs] == ["links-001", "links-002", "links-003"]
    assert printed == {"state": "planned", "new": 109, "over_cap": 0, "dispatches": [
        {"batch": name, "agent_type": "tachi-repeat-linker", "prompt": tp.links_prompt(str(run.links / "inputs" / (name + ".json")))}
        for name in ("links-001", "links-002", "links-003")]}
    plan = run.document("plan.json")
    assert plan["new"] == 109 and plan["over_cap"] == [] and plan["threats_sha256"] == tp.sha256_hex(run.report.read_bytes())
    assert [(batch["batch"], batch["new"]) for batch in plan["batches"]] == [
        (document["batch"], [finding["id"] for group in document["groups"] for finding in group["new"]]) for document in inputs]
    assert "SECRETTHREAT" not in result.out + result.err and "SECRETTHREAT" not in (run.links / "plan.json").read_text(encoding="utf-8")


def test_an_input_is_the_measured_form_byte_for_byte_with_a_table_ordered_by_prefix_and_then_number(stage, tmp_path):
    """links \u00a74: the contract's key order, one space of indent, the characters as they are, no newline at the end. Prefixes go by the alphabet
    (``LLM``, ``MI``, ``OI``), which isn't Section 7's order, and numbers by value."""
    component, text = "Mod\u00e8le \u2014 \u00ab\u03b1\u00bb", "a | b & <c> \u201cq\u201d"
    rows = [("OI-10", "NEW"), ("OI-2", "NEW"), ("LLM-3", "NEW"), ("OI-1", "UPDATED"), ("LLM-2", "UNCHANGED"), ("MI-1", "UNCHANGED"),
            ("AGP-1", "NEW")]
    run = LinkRun(stage, tmp_path, report_text([(fid, component, status, "%s %s" % (fid, text)) for fid, status in rows]))
    run.ok("link-plan")
    expected = {"schema": "tachi.links-input/1", "batch": "links-001", "groups": [{
        "component": component, "category": "llm",
        "new": [{"id": fid, "threat": "%s %s" % (fid, text)} for fid in ("LLM-3", "OI-2", "OI-10")],
        "carried": [{"id": fid, "threat": "%s %s" % (fid, text)} for fid in ("LLM-2", "MI-1", "OI-1")]}]}
    assert (run.links / "inputs" / "links-001.json").read_bytes() == json.dumps(expected, indent=1, ensure_ascii=False).encode("utf-8")


def test_an_agp_finding_is_a_target_and_never_a_source_and_a_group_needs_both_kinds(stage, tmp_path):
    findings = [("AG-1", "Agent", "NEW", "x"), ("AGP-2", "Agent", "NEW", "x"), ("AGP-1", "agent", "UNCHANGED", "x"),
                ("S-1", "Alone", "NEW", "x"), ("S-2", "Carried only", "UNCHANGED", "x"), ("T-1", "Agent", "UNCHANGED", "x")]
    run = LinkRun(stage, tmp_path, report_text(findings))
    printed = run.ok("link-plan")
    [document] = run.inputs()
    assert [(group["component"], group["category"], [f["id"] for f in group["new"]], [f["id"] for f in group["carried"]])
            for group in document["groups"]] == [("Agent", "agentic", ["AG-1"], ["AGP-1"])]
    assert printed["new"] == 3


def sized(*groups):
    """Spoofing groups, each ``(NEW findings, characters of each threat)`` with one carried finding."""
    findings, number = [], 1000
    for index, (new, chars) in enumerate(groups, 1):
        findings.append(("S-%d" % index, "c%d" % index, "UNCHANGED", "x" * chars))
        for _ in range(new):
            number += 1
            findings.append(("S-%d" % number, "c%d" % index, "NEW", "x" * chars))
    return findings


@pytest.mark.parametrize("groups, batches", [
    (((1, 15000), (1, 15000)), [2]),
    (((1, 15000), (1, 15001)), [1, 1]),
    (((20, 10), (20, 10)), [40]),
    (((20, 10), (21, 10)), [20, 21]),
    (((1, 10), (41, 10), (1, 10)), [1, 41, 1]),
    (((3, 16000), (1, 10)), [3, 1]),
], ids=["60,000 characters", "over 60,000 characters", "40 findings", "over 40 findings", "a group over 40 alone", "a group over 60,000 alone"])
def test_a_batch_takes_whole_groups_up_to_both_limits(stage, tmp_path, groups, batches):
    run = LinkRun(stage, tmp_path, report_text(sized(*groups)))
    run.ok("link-plan")
    assert [sum(len(group["new"]) for group in document["groups"]) for document in run.inputs()] == batches


def test_the_groups_past_the_sixteenth_batch_are_not_checked(stage, tmp_path):
    run = LinkRun(stage, tmp_path, report_text(sized(*[(40, 5)] * 17)))
    printed = run.ok("link-plan")
    plan = run.document("plan.json")
    assert len(printed["dispatches"]) == len(run.inputs()) == len(plan["batches"]) == 16
    assert plan["over_cap"] == ["S-%d" % number for number in range(1641, 1681)] and printed["over_cap"] == 40 and printed["new"] == 680
    for document in run.inputs():
        [group] = document["groups"]
        run.reply(document["batch"], [(found["id"], None if index else group["carried"][0]["id"])
                                      for index, found in enumerate(group["new"])])
    assert run.ok("link-check") == {"retry": [], "links": 16, "dropped": {}, "not_checked": 40}
    assert run.document("checked.json")["unchecked"] == plan["over_cap"]
    run.ok("link-apply")
    assert tp.links_block(run.report.read_text(encoding="utf-8"))[0] == (
        "Of the 680 NEW findings, 16 may repeat a carried finding, 624 have no link, and 40 weren't checked.")


@pytest.mark.parametrize("state, findings, baseline", [
    ("no-baseline", [("S-1", "G", "NEW", "x"), ("S-2", "G", "UNCHANGED", "x")], False),
    ("no-new", [("S-1", "G", "UNCHANGED", "x")], True),
    ("nothing-to-compare", [("S-1", "G", "NEW", "x"), ("S-2", "Other", "UNCHANGED", "x")], True),
    ("nothing-to-compare", [("AGP-1", "G", "NEW", "x"), ("AG-2", "G", "UNCHANGED", "x")], True),
], ids=["no baseline", "no NEW finding", "no group of both kinds", "only an AGP source"])
def test_link_plan_writes_no_input_when_there_is_nothing_to_ask(stage, tmp_path, state, findings, baseline):
    run = LinkRun(stage, tmp_path, report_text(findings, baseline))
    printed = run.ok("link-plan")
    assert printed["state"] == state and printed["dispatches"] == [] and run.inputs() == []
    assert run.document("plan.json")["batches"] == []


def test_link_plan_reads_a_report_that_holds_links_as_the_report_without_them(stage, tmp_path):
    findings = [("S-1", "G", "UNCHANGED", "x"), ("S-2", "G", "NEW", "x")]
    text = report_text(findings)
    run = LinkRun(stage, tmp_path, tp.with_links(text, "The one NEW finding has no link.", None))
    run.ok("link-plan")
    assert run.document("plan.json")["threats_sha256"] == tp.sha256_hex(text.encode("utf-8"))


@pytest.mark.parametrize("damage, plan, code", [
    (lambda run: run.report.unlink(), PLAN, 1),
    (lambda run: run.report.write_bytes(b"\xff\xfe"), PLAN, 2),
    (lambda run: None, "not-a-plan", 2),
    (lambda run: (run.report.rename(run.out / "real.md"), run.report.symlink_to(run.out / "real.md")), PLAN, 2),
    (lambda run: ((run.out / ".tachi-build").rename(run.out / "moved"), (run.out / ".tachi-build").symlink_to(run.out / "moved")), PLAN, 2),
], ids=["no report", "a report that isn't UTF-8", "a bad plan ID", "a linked report", "a linked build directory"])
def test_link_plan_refuses_a_missing_or_unacceptable_input(stage, tmp_path, damage, plan, code):
    run = LinkRun(stage, tmp_path, report_text([("S-1", "G", "UNCHANGED", "x"), ("S-2", "G", "NEW", "x")]))
    damage(run)
    refused(run.call("link-plan", plan=plan), code)


@pytest.mark.parametrize("threat, carried", [("a" + chr(0x202E) + "b", 1), ("x" * 16000, 70)], ids=["a forbidden character", "over the input's cap"])
def test_link_plan_writes_nothing_when_an_input_would_break_its_contract(stage, tmp_path, threat, carried):
    findings = [("S-%d" % number, "G", "UNCHANGED", threat) for number in range(1, carried + 1)] + [("S-99", "G", "NEW", "y")]
    run = LinkRun(stage, tmp_path, report_text(findings))
    result = run.call("link-plan")
    refused(result, 2)
    assert "threats.md" in result.err and "bug" not in result.err and not run.links.exists(), result.describe()


# =============================================================================
# link-check (links §3, §5 and §6)
# =============================================================================

# One batch: S-2 and S-3 beside the carried S-1, and T-2 beside the carried T-1.
ONE_BATCH = [("S-1", "G", "UNCHANGED", "SECRETTHREAT one"), ("S-2", "G", "NEW", "SECRETTHREAT two"), ("S-3", "G", "NEW", "SECRETTHREAT three"),
             ("T-1", "G", "UPDATED", "SECRETTHREAT four"), ("T-2", "G", "NEW", "SECRETTHREAT five")]
# Two batches: 41 NEW spoofing findings are one of their own, and T-2 is the second.
TWO_BATCHES = ([("S-1", "G", "UNCHANGED", "x")] + [("S-%d" % number, "G", "NEW", "x") for number in range(2, 43)]
               + [("T-1", "G", "UNCHANGED", "x"), ("T-2", "G", "NEW", "x")])
SPOOFING_NEW = ["S-%d" % number for number in range(2, 43)]


def planned(stage, root, findings=ONE_BATCH):
    run = LinkRun(stage, root, report_text(findings))
    run.ok("link-plan")
    return run


def test_link_check_writes_each_link_each_dropped_entry_and_each_finding_left_out(stage, tmp_path):
    run = planned(stage, tmp_path)
    run.reply("links-001", [("T-2", "T-1"), ("S-2", "S-1"), ("S-2", None), ("S-3", "SECRETREPLY")])
    result = run.call("link-check")
    assert result.code == 0, result.describe()
    assert json.loads(result.out) == {"retry": [], "links": 2, "dropped": {"bad-id": 1, "second-link": 1}, "not_checked": 0}
    assert run.document("checked.json") == {
        "schema": "tachi.links-checked/1", "threats_sha256": tp.sha256_hex(run.report.read_bytes()), "new": 3,
        "links": [{"new": "S-2", "may_repeat": "S-1"}, {"new": "T-2", "may_repeat": "T-1"}],
        "dropped": [{"batch": "links-001", "rule": "second-link", "new": "S-2"}, {"batch": "links-001", "rule": "bad-id", "new": "S-3"}],
        "unchecked": []}
    assert "SECRET" not in result.out + result.err


def test_a_finding_that_the_reply_leaves_out_is_not_checked(stage, tmp_path):
    run = planned(stage, tmp_path)
    run.reply("links-001", [("S-3", None)])
    assert run.ok("link-check") == {"retry": [], "links": 0, "dropped": {}, "not_checked": 2}
    assert run.document("checked.json")["unchecked"] == ["S-2", "T-2"]


def test_an_entry_for_another_batchs_finding_is_dropped_and_answers_nothing(stage, tmp_path):
    run = planned(stage, tmp_path, TWO_BATCHES)
    run.reply("links-001", [("S-2", "S-1"), ("T-2", "T-1")])
    run.reply("links-002", [("T-2", None)])
    assert run.ok("link-check") == {"retry": [], "links": 1, "dropped": {"source": 1}, "not_checked": 40}
    checked = run.document("checked.json")
    assert checked["links"] == [{"new": "S-2", "may_repeat": "S-1"}] and checked["unchecked"] == SPOOFING_NEW[1:]
    assert checked["dropped"] == [{"batch": "links-001", "rule": "source", "new": "T-2"}]


BAD_RETURNS = {
    "no file": None,
    "not JSON": {"raw": "I could not read it SECRETREPLY"},
    "another batch": {"batch": "links-002"},
    "an extra key": {"note": "SECRETREPLY"},
    "an answer with an extra key": {"findings": [{"new": "S-2", "may_repeat": None, "why": "x"}]},
    "another schema": {"schema": "tachi.links-return/2"},
}


@pytest.mark.parametrize("bad", sorted(BAD_RETURNS))
def test_a_batch_without_a_valid_return_is_retried_once_and_then_not_checked(stage, tmp_path, bad):
    run = planned(stage, tmp_path, TWO_BATCHES)
    if BAD_RETURNS[bad] is not None:
        run.reply("links-001", [(fid, None) for fid in SPOOFING_NEW], **BAD_RETURNS[bad])
    run.reply("links-002", [("T-2", "T-1")])
    result = run.call("link-check")
    assert result.code == 3 and "SECRETREPLY" not in result.out + result.err, result.describe()
    assert json.loads(result.out) == {"retry": [{"batch": "links-001", "agent_type": "tachi-repeat-linker",
                                                 "prompt": tp.links_prompt(str(run.links / "inputs" / "links-001.json"))}],
                                      "links": 1, "dropped": {}, "not_checked": 41}
    assert not (run.links / "checked.json").exists()
    assert run.ok("link-check", "--final") == {"retry": [], "links": 1, "dropped": {}, "not_checked": 41}
    assert run.document("checked.json")["unchecked"] == SPOOFING_NEW


@pytest.mark.parametrize("retried", ["valid", "invalid"])
def test_the_retrys_file_stands_in_for_the_first_one_and_there_is_no_third_dispatch(stage, tmp_path, retried):
    run = planned(stage, tmp_path, TWO_BATCHES)
    run.reply("links-002", [("T-2", "T-1")])
    if retried == "valid":
        run.reply("links-001", [(fid, "S-1") for fid in SPOOFING_NEW], retry=True)
    else:
        run.reply("links-001", [], retry=True, raw="SECRETREPLY")
    printed = run.ok("link-check")
    assert printed == {"retry": [], "links": 42 if retried == "valid" else 1, "dropped": {}, "not_checked": 0 if retried == "valid" else 41}


@pytest.mark.parametrize("flags", [(), ("--final",)], ids=["first", "final"])
def test_a_run_in_which_no_new_finding_gets_an_answer_is_a_total_failure(stage, tmp_path, flags):
    run = planned(stage, tmp_path)
    run.reply("links-001", [("S-1", None), ("SECRETREPLY", None)])
    result = run.call("link-check", *flags)
    refused(result, 1)
    assert "SECRET" not in result.err and not (run.links / "checked.json").exists()


def test_no_return_at_all_is_a_total_failure_only_once_the_retry_is_over(stage, tmp_path):
    run = planned(stage, tmp_path)
    assert run.ok("link-check", code=3)["not_checked"] == 3
    result = run.call("link-check", "--final")
    assert result.code == 1 and not (run.links / "checked.json").exists(), result.describe()


def test_with_no_batch_link_check_writes_an_empty_checked_document(stage, tmp_path):
    run = planned(stage, tmp_path, [("S-1", "G", "NEW", "x"), ("S-2", "Other", "UNCHANGED", "x")])
    assert run.ok("link-check", "--final") == {"retry": [], "links": 0, "dropped": {}, "not_checked": 0}
    checked = run.document("checked.json")
    assert (checked["new"], checked["links"], checked["dropped"], checked["unchecked"]) == (1, [], [], [])


def test_link_check_needs_the_plan_and_the_report_that_it_was_made_from(stage, tmp_path):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    assert run.call("link-check").code == 1
    run.ok("link-plan")
    run.reply("links-001", [("S-2", "S-1")])
    run.report.write_bytes(run.report.read_bytes().replace(b"Fix it", b"Fix that", 1))
    result = run.call("link-check")
    assert result.code == 2 and not (run.links / "checked.json").exists(), result.describe()
    (run.links / "plan.json").write_text("{}", encoding="utf-8")
    assert run.call("link-check").code == 2


# =============================================================================
# link-apply (links §5 and §7)
# =============================================================================

ANSWERS = [("S-2", "S-1"), ("S-3", None), ("T-2", "T-1")]
LINKED_LINE = "Of the 3 NEW findings, 2 may repeat a carried finding and 1 has no link."
LINKED_ROWS = [{"new": "S-2", "may_repeat": "S-1"}, {"new": "T-2", "may_repeat": "T-1"}]
FAILED_LINE = "Links were not proposed in this run, so any of the 3 NEW findings may repeat a carried one."


def checked_run(stage, root, findings=ONE_BATCH, answers=ANSWERS):
    run = planned(stage, root, findings)
    run.reply("links-001", answers)
    run.ok("link-check")
    return run


def test_link_apply_writes_the_line_and_the_table_in_their_places_and_a_second_run_changes_no_byte(stage, tmp_path):
    run = checked_run(stage, tmp_path)
    before = run.report.read_bytes()
    assert run.ok("link-apply") == {"state": "written", "links": 2, "new": 3}
    after = run.report.read_bytes()
    text = after.decode("utf-8")
    line, block, rows = tp.links_block(text)
    assert (line, rows) == (LINKED_LINE, LINKED_ROWS) and tp.without_links(text).encode("utf-8") == before
    assert "| **Total** | **5** | Sum |\n\n%s\n\n" % LINKED_LINE in text and "%s\n\n### Baseline Reference" % block in text
    assert "| S-2 | S-1 | G | Spoofing |\n| T-2 | T-1 | G | Tampering |" in block
    assert run.ok("link-apply") == {"state": "unchanged", "links": 2, "new": 3} and run.report.read_bytes() == after


def test_an_older_spelling_of_an_id_is_shown_and_read_back(stage, tmp_path):
    findings = [("AGP-01", "Agent", "UNCHANGED", "x"), ("AG-2", "Agent", "NEW", "x")]
    run = checked_run(stage, tmp_path, findings, [("AG-2", "AGP-1")])
    run.ok("link-apply")
    text = run.report.read_text(encoding="utf-8")
    assert "| AG-2 | AGP-01 | Agent | Agentic |" in text and tp.links_block(text)[2] == [{"new": "AG-2", "may_repeat": "AGP-1"}]
    assert "The one NEW finding may repeat a carried finding." in text


def outside_the_links(monkeypatch, run):
    real = tp.with_links
    monkeypatch.setattr(tp, "with_links", lambda *args: real(*args).replace("Fix it", "Fix that", 1))


def changed_since_the_check(monkeypatch, run):
    run.report.write_bytes(run.report.read_bytes().replace(b"Fix it", b"Fix that", 1))


def a_row_left_out(monkeypatch, run):
    real = tp.with_links
    monkeypatch.setattr(tp, "with_links", lambda *args: real(*args).replace("| T-2 | T-1 | G | Tampering |\n", ""))


def another_line(monkeypatch, run):
    real = tp.with_links
    monkeypatch.setattr(tp, "with_links", lambda *args: real(*args).replace("2 may repeat", "1 may repeat"))


def another_write(monkeypatch, run):
    real, calls = tp.atomic_write, []

    def write(path, data, *args, **kwargs):
        calls.append(path)
        real(path, data[:-20] if len(calls) == 1 else data, *args, **kwargs)
    monkeypatch.setattr(tp, "atomic_write", write)


def a_write_that_fails(monkeypatch, run):
    def write(path, data, *args, **kwargs):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(tp, "atomic_write", write)


@pytest.mark.parametrize("plant, words", [
    (outside_the_links, "outside the links"), (changed_since_the_check, "changed since link-check"), (a_row_left_out, "read back"),
    (another_line, "read back"), (another_write, "was put back"), (a_write_that_fails, "could not be written"),
], ids=["a byte outside the links", "another report", "a row left out", "another line", "a file that reads back otherwise", "no write"])
def test_on_any_difference_the_report_is_as_it_was_and_link_apply_exits_1(stage, tmp_path, monkeypatch, plant, words):
    run = checked_run(stage, tmp_path)
    plant(monkeypatch, run)
    before = run.report.read_bytes()
    result = run.call("link-apply")
    assert result.code == 1 and words in result.err and result.out == "", result.describe()
    assert run.report.read_bytes() == before and sorted(path.name for path in run.out.iterdir()) == [".tachi-build", "threats.md"]


def test_link_apply_needs_the_checked_links(stage, tmp_path):
    run = planned(stage, tmp_path)
    before = run.report.read_bytes()
    assert run.call("link-apply").code == 1 and run.report.read_bytes() == before
    (run.links / "checked.json").write_text("{}", encoding="utf-8")
    assert run.call("link-apply").code == 2 and run.report.read_bytes() == before


@pytest.mark.parametrize("flags", [(), ("--none",)], ids=["links", "none"])
def test_a_report_with_no_place_for_the_links_is_refused_untouched(stage, tmp_path, flags):
    run = checked_run(stage, tmp_path)
    text = run.report.read_text(encoding="utf-8").replace("| **Total** |", "| Total |")
    run.report.write_text(text, encoding="utf-8")
    result = run.call("link-apply", *flags)
    assert result.code == 2 and run.report.read_text(encoding="utf-8") == text, result.describe()


def test_none_needs_nothing_under_links_and_writes_the_line_of_a_total_failure(stage, tmp_path):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    before = run.report.read_bytes()
    assert run.ok("link-apply", "--none") == {"state": "written", "links": 0, "new": 3}
    text = run.report.read_text(encoding="utf-8")
    assert tp.links_block(text) == (FAILED_LINE, None, []) and tp.without_links(text).encode("utf-8") == before
    assert not run.links.exists()
    assert run.ok("link-apply", "--none")["state"] == "unchanged"


def test_none_removes_the_links_that_are_there(stage, tmp_path):
    run = checked_run(stage, tmp_path)
    before = run.report.read_bytes()
    run.ok("link-apply")
    assert run.ok("link-apply", "--none") == {"state": "written", "links": 0, "new": 3}
    text = run.report.read_text(encoding="utf-8")
    assert tp.links_block(text) == (FAILED_LINE, None, []) and "Possible Repeats" not in text
    assert tp.without_links(text).encode("utf-8") == before


@pytest.mark.parametrize("flags", [(), ("--none",)], ids=["links", "none"])
@pytest.mark.parametrize("findings, baseline, new", [([("S-1", "G", "NEW", "x")], False, 1), ([("S-1", "G", "UNCHANGED", "x")], True, 0)],
                         ids=["no baseline", "no NEW finding"])
def test_link_apply_changes_nothing_without_a_baseline_or_a_new_finding(stage, tmp_path, flags, findings, baseline, new):
    run = LinkRun(stage, tmp_path, report_text(findings, baseline))
    before = run.report.read_bytes()
    assert run.ok("link-apply", *flags) == {"state": "none", "links": 0, "new": new} and run.report.read_bytes() == before


# =============================================================================
# What was measured stays what ships (spec S-7; links, sections 1 to 3)
# =============================================================================

FEATURE = REPO_ROOT / "specs" / "511-link-repeated-findings"
FROZEN_BYTES = 2587  # the contract's sections 1 to 3, up to the blank line before the rule under them


def test_the_agent_the_prompt_line_and_the_contracts_first_sections_are_the_measured_ones():
    """A change here is a change to the measured text, which scores it again: don't update a hash without that."""
    frozen = json.loads((FEATURE / "test-results" / "spike" / "FROZEN.json").read_text(encoding="utf-8"))
    shipped = {"agent": (REPO_ROOT / ".claude" / "agents" / "tachi" / "repeat-linker.md").read_bytes(),
               "prompt": tp.LINKS_PROMPT.encode("utf-8"),
               "contract": (FEATURE / "contracts" / "links.md").read_bytes()[:FROZEN_BYTES]}
    assert {name: hashlib.sha256(data).hexdigest() for name, data in shipped.items()} == frozen


# =============================================================================
# What the link step refuses or clears
# =============================================================================

def without_a_total_row(run):
    run.report.write_bytes(run.report.read_bytes().replace(b"| **Total** |", b"| Total |"))


@pytest.mark.parametrize("command, flags, damage, code, remedy", [
    ("link-plan", (), lambda run: run.report.unlink(), 1, REMEDY),
    ("link-check", (), lambda run: None, 1, REMEDY),
    ("link-check", ("--final",), lambda run: run.report.write_bytes(b"\xff"), 1, REMEDY),
    ("link-apply", (), lambda run: None, 1, REMEDY),
    ("link-apply", ("--none",), without_a_total_row, 2, NONE_REMEDY),
    ("link-apply", ("--none",), lambda run: run.report.unlink(), 1, NONE_REMEDY),
], ids=["plan: no report", "check: no plan", "check: no plan, final", "apply: no checked links", "none: no place", "none: no report"])
def test_every_refusal_of_the_link_step_says_that_the_run_goes_on(stage, tmp_path, command, flags, damage, code, remedy):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    damage(run)
    refused(run.call(command, *flags), code, remedy)


def test_link_plan_refuses_a_plan_that_has_no_directory_and_makes_nothing(stage, tmp_path):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    other = "20260101T000000Z-aaaaaaaaaaaa"
    refused(run.call("link-plan", plan=other), 1)
    assert [path.name for path in run.links.parents[1].iterdir()] == [PLAN]


def test_a_second_link_plan_removes_the_earlier_replies_and_checked_links_and_nothing_else(stage, tmp_path):
    run = checked_run(stage, tmp_path)
    run.reply("links-001", [], retry=True)
    returns, outside = run.links / "returns", tmp_path / "outside.json"
    outside.write_text("kept", encoding="utf-8")
    (returns / "links-002.json").symlink_to(outside)
    (returns / "notes.txt").write_text("kept", encoding="utf-8")
    run.ok("link-plan")
    assert [path.name for path in returns.iterdir()] == ["notes.txt"] and outside.read_text(encoding="utf-8") == "kept"
    assert not (run.links / "checked.json").exists()
    assert run.ok("link-check", code=3)["retry"], "no earlier reply stands in for this attempt's"


def test_link_plan_does_not_follow_a_linked_returns_directory(stage, tmp_path):
    run = planned(stage, tmp_path)
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    (elsewhere / "links-001.json").write_text("kept", encoding="utf-8")
    (run.links / "returns").symlink_to(elsewhere)
    refused(run.call("link-plan"), 2)
    assert (elsewhere / "links-001.json").read_text(encoding="utf-8") == "kept"


@pytest.mark.parametrize("edit", [
    {"links": [{"new": "S-1", "may_repeat": "T-99"}]},
    {"links": [{"new": "S-2", "may_repeat": "T-1"}]},
    {"new": 999999999999999999, "links": []},
], ids=["a link with no such source or target", "a link across tables", "another NEW count"])
def test_link_apply_refuses_checked_links_that_do_not_fit_the_report(stage, tmp_path, edit):
    run = checked_run(stage, tmp_path)
    document = dict(run.document("checked.json"), **edit)
    (run.links / "checked.json").write_text(json.dumps(document), encoding="utf-8")
    before = run.report.read_bytes()
    result = run.call("link-apply")
    refused(result, 1)
    assert "don't fit" in result.err and run.report.read_bytes() == before


@pytest.mark.parametrize("damage", [
    lambda data: data.replace(b"\n", b"\r\n"),
    lambda data: data.replace(b"| **Total** |", b"| Total |"),
    lambda data: data.replace(b"### Baseline Reference", b"### Baseline"),
], ids=["CRLF line ends", "no total row", "no baseline reference"])
def test_link_plan_refuses_a_report_that_cannot_take_links_before_any_agent_is_dispatched(stage, tmp_path, damage):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    run.report.write_bytes(damage(run.report.read_bytes()))
    result = run.call("link-plan")
    refused(result, 2)
    assert "can't take the links" in result.err and not run.links.exists()


def test_a_report_that_the_links_would_push_over_the_size_cap_is_left_as_it_was(stage, tmp_path, monkeypatch):
    run = checked_run(stage, tmp_path)
    before = run.report.read_bytes()
    monkeypatch.setattr(tp, "MAX_AGENT_INPUT_BYTES", len(before) + 10)
    result = run.call("link-apply")
    refused(result, 1)
    assert "bytes with the links" in result.err and run.report.read_bytes() == before


def test_a_read_back_that_fails_puts_the_old_report_back(stage, tmp_path, monkeypatch):
    run = checked_run(stage, tmp_path)
    before, real, calls = run.report.read_bytes(), tp.atomic_write, []

    def write(path, data, *args, **kwargs):
        calls.append(path)
        real(path, data, *args, **kwargs)
        if len(calls) == 1:
            Path(path).unlink()  # the read-back can't read it
    monkeypatch.setattr(tp, "atomic_write", write)
    result = run.call("link-apply")
    refused(result, 1)
    assert "was put back" in result.err and run.report.read_bytes() == before


def test_a_put_back_that_fails_says_that_the_report_was_not_restored(stage, tmp_path, monkeypatch):
    run = checked_run(stage, tmp_path)
    real, calls = tp.atomic_write, []

    def write(path, data, *args, **kwargs):
        calls.append(path)
        if len(calls) > 1:
            raise OSError(28, "No space left on device")
        real(path, data[:-20], *args, **kwargs)
    monkeypatch.setattr(tp, "atomic_write", write)
    result = run.call("link-apply")
    refused(result, 1)
    assert "could not be put back" in result.err and "No space left on device" in result.err


def no_space(*args, **kwargs):
    raise OSError(28, "No space left on device")


@pytest.mark.parametrize("command, broken", [("link-plan", (os, "makedirs")), ("link-plan", (tp, "atomic_write")),
                                             ("link-check", (tp, "atomic_write"))],
                         ids=["plan: a directory", "plan: a file", "check: a file"])
def test_a_file_system_error_under_links_ends_under_the_steps_banner(stage, tmp_path, monkeypatch, command, broken):
    run = LinkRun(stage, tmp_path, report_text(ONE_BATCH))
    if command == "link-check":
        run.ok("link-plan")
        run.reply("links-001", ANSWERS)
    monkeypatch.setattr(broken[0], broken[1], no_space)
    result = run.call(command)
    refused(result, 1)
    assert "No space left on device" in result.err
