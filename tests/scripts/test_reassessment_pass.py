"""The re-assessment pass of Feature 488 (``contracts/pr2-detection.md`` §5, §10, §12): ``tachi-stage.py reassess-plan`` (T062, T063).

Each case drives ``main(argv)`` in-process over the ``arch-change`` fixture (``generate_large_arch_fixture.materialize``), after ``layers``, as a run
does. The fixture's ``expected-outcomes.json`` holds the candidates, their ``why`` and ``lines``, the renames and the removed components. It has no
cap case and no baseline-only component that the file still names, so those are built here, on the fixture's files.

``reassess-check``, the watch mode and the joiner's overlay are W2′'s (T064, T065), and so are their §10 cases.

Standard library and pytest only, and Python 3.9 syntax.
"""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from . import generate_large_arch_fixture as gen
from ..conftest import _load_hyphenated_script

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATE = "2026-12-23"
EXPECTED = json.loads(gen.ac_expected())


@pytest.fixture(scope="module")
def stage():
    return _load_hyphenated_script("tachi_stage_for_the_reassessment_pass", "tachi-stage.py")


class Case(object):
    """The ``arch-change`` scenario for one test: the working directory, its run directory ``run/`` and its baseline run ``baseline/``."""

    def __init__(self, stage, root, capsys):
        self.stage, self.root, self.capsys = stage, root, capsys
        self.out, self.baseline = root / "run", root / "baseline" / "threats.md"
        self.build = self.out / ".tachi-build"
        self.printed = None
        self.err = ""

    def call(self, *argv):
        self.capsys.readouterr()
        code = self.stage.main([str(arg) for arg in argv])
        captured = self.capsys.readouterr()
        self.printed, self.err = (json.loads(captured.out) if captured.out else None), captured.err
        return code

    def layers(self):
        assert self.call("layers", "--out", self.out, "--baseline", self.baseline) == 0, self.err

    def plan(self, baseline=None):
        return self.call("reassess-plan", "--out", self.out, "--baseline", baseline or self.baseline)

    def run(self):
        """``layers`` and ``reassess-plan``, both of which succeed: the plan."""
        self.layers()
        assert self.plan() == 0, self.err
        return self.read("reassess/plan.json")

    def read(self, relative):
        return json.loads((self.build / relative).read_text(encoding="utf-8"))

    def edit(self, path, old, new, count=1):
        path = self.root / path
        text = path.read_text(encoding="utf-8")
        assert text.count(old) >= 1, "%s does not hold %r" % (path.name, old)
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def edit_json(self, relative, change):
        path = self.build / relative
        document = json.loads(path.read_text(encoding="utf-8"))
        change(document)
        path.write_text(json.dumps(document), encoding="utf-8")

    def inputs(self):
        """``{finding ID: its entry}`` over every input that was written."""
        folder = self.build / "reassess" / "inputs"
        return {entry["finding_id"]: entry for path in sorted(folder.glob("*.json")) for entry in json.loads(path.read_text(encoding="utf-8"))["candidates"]}


@pytest.fixture
def case(stage, tmp_path, monkeypatch, capsys):
    root = tmp_path.resolve()
    gen.materialize("arch-change", str(root))
    monkeypatch.chdir(root)
    return Case(stage, root, capsys)


def _candidates(plan):
    return {entry["finding_id"]: {key: entry[key] for key in ("component", "why", "lines")} for entry in plan["candidates"]}


# =============================================================================
# The fixture's seeded changes (SC-4(a) and (c))
# =============================================================================

def test_the_plan_holds_the_expected_candidates_why_lines_renames_and_removed(case):
    plan = case.run()
    assert plan["baseline_sha256"] == case.stage.tp.file_digest(str(case.baseline))
    assert plan["facts"] == EXPECTED["run"]
    assert plan["renames"] == EXPECTED["renames"]
    assert sorted(plan["removed"]) == sorted(EXPECTED["removed"])
    assert _candidates(plan) == EXPECTED["candidates"]
    assert plan["left_out"] == EXPECTED["left_out"]
    assert not set(EXPECTED["component_removed"] + EXPECTED["not_candidates"]) & {entry["finding_id"] for entry in plan["candidates"]}


def test_layers_planned_the_agp_findings_that_the_pass_reads(case):
    case.run()
    agp = case.read("phase1/agp.json")
    assert {key: agp[key] for key in ("new", "kept", "resolved")} == EXPECTED["agp"]


def test_each_seeded_change_that_names_a_component_makes_candidates_and_the_unnamed_line_makes_none(case):
    plan = case.run()
    found = {entry["finding_id"] for entry in plan["candidates"]}
    for change in EXPECTED["changes"]:
        assert set(change["candidates"]) <= found, change["change"]
    unnamed = next(change for change in EXPECTED["changes"] if change["change"] == "unnamed-line")
    assert set(unnamed["lines"]) <= set(plan["facts"]["unnamed_lines"]) and not any(set(unnamed["lines"]) & set(entry["lines"]) for entry in plan["candidates"])


def test_the_plan_is_in_the_contracts_form_and_holds_no_carried_text(case):
    plan = case.run()
    case.stage.tp.read_document(case.build / "reassess" / "plan.json", case.out, case.stage.tp.REASSESS_PLAN_SCHEMA)
    routes = {entry["finding_id"]: entry["route"] for entry in plan["candidates"]}
    assert (routes["S-2"], routes["T-2"], routes["E-1"]) == ("spoofing", "tampering", "privilege-escalation")
    assert (routes["AG-1"], routes["AG-2"], routes["LLM-1"]) == ("agent-autonomy", "tool-abuse", "prompt-injection")
    raw = (case.build / "reassess" / "plan.json").read_text(encoding="utf-8")
    assert "threat to" not in raw and "safeguard" not in raw


def test_the_printed_object_names_each_dispatch_with_its_prompt_in_the_routes_order(case):
    plan = case.run()
    assert set(case.printed) == {"state", "candidates", "left_out", "dispatches"}
    assert (case.printed["state"], case.printed["candidates"], case.printed["left_out"]) == ("changed", len(EXPECTED["candidates"]), 0)
    routes = [entry["route"] for entry in case.printed["dispatches"]]
    assert routes == [route for route in case.stage.tp.REASSESS_ROUTES if route in routes]
    assert [(entry["route"], entry["count"]) for entry in case.printed["dispatches"]] == [(entry["route"], entry["count"]) for entry in plan["dispatches"]]
    for entry in case.printed["dispatches"]:
        path = str(case.build / "reassess" / "inputs" / ("%s.json" % entry["route"]))
        assert entry["agent_type"] == "tachi-" + entry["route"]
        assert entry["prompt"] == case.stage.tp.reassess_prompt(path, str(PROJECT_ROOT))
        assert "Read and follow the re-assessment input at %s." % path in entry["prompt"] and str(PROJECT_ROOT) + "/.claude/" in entry["prompt"]


def test_each_input_holds_its_candidates_changed_lines_their_text_and_the_carried_row_as_data(case):
    plan = case.run()
    current = (case.out / "architecture.md").read_text(encoding="utf-8").split("\n")
    before = (case.baseline.parent / "architecture.md").read_text(encoding="utf-8").split("\n")
    for dispatch in plan["dispatches"]:
        document = case.stage.tp.read_document(case.build / dispatch["input"], case.out, case.stage.tp.REASSESS_INPUT_SCHEMA)
        mine = [entry for entry in plan["candidates"] if entry["route"] == dispatch["route"]]
        assert document["architecture"] == str(case.out / "architecture.md")
        assert [entry["finding_id"] for entry in document["candidates"]] == [entry["finding_id"] for entry in mine]
        held = {line for entry in mine for line in entry["lines"]}
        assert [entry["line"] for entry in document["changed_lines"]] == [line for line in plan["facts"]["changed_lines"] if line in held]
        for entry in document["changed_lines"]:
            assert entry["text"] == (current[entry["line"] - 1] if entry["line"] > 0 else before[-entry["line"] - 1]).rstrip()


def test_an_inputs_changes_and_inventory_say_what_differs_for_the_component(case):
    case.run()
    found = case.inputs()
    nothing = {"type": None, "trust_level": None, "neighbours_added": [], "neighbours_removed": []}
    assert found["T-2"]["changes"] == dict(nothing, type={"from": "Data Store", "to": "Process"})
    assert found["E-2"]["changes"] == dict(nothing, trust_level={"from": "Trusted", "to": "Semi-Trusted"})
    assert found["AG-2"]["changes"] == dict(nothing, neighbours_added=["Ledger Store"])
    assert found["D-3"]["changes"] == dict(nothing, neighbours_removed=["Cache Proxy"])
    assert found["T-6"]["component"] == "Alert Dispatcher" and found["T-6"]["changes"] == nothing   # the renamed neighbour and name are no change
    assert found["T-6"]["carried_data"] == {
        "component": "Notice Sender", "threat": "Tampering threat to Notice Sender, recorded as T-6.", "likelihood": "LOW", "impact": "HIGH",
        "risk_level": "Medium", "mitigation": "Apply the tampering safeguard for Notice Sender."}
    assert found["E-2"]["inventory"] == {"dfd_type": "Process", "description": "compiles the daily delivery report.", "zone": "Reporting zone",
                                         "trust_level": "Semi-Trusted"}


def test_a_renamed_neighbours_lines_count_under_both_of_its_names(case):
    """Ruling 29: the Status Board's neighbour is renamed, so the Status Board takes the lines of both names, though no line names it."""
    case.edit_json("phase1/inventory.json", lambda d: next(c for c in d["components"] if c["name"] == "Status Board").update(dfd_type="Data Store"))
    case.run()
    entry = case.inputs()["E-3"]
    rename = next(change for change in EXPECTED["changes"] if change["change"] == "rename")
    assert entry["lines"] == rename["lines"] and entry["changes"]["neighbours_added"] == entry["changes"]["neighbours_removed"] == []


def test_an_unchanged_architecture_file_gives_no_candidate_whatever_the_descriptions_say(case):
    """SC-4(a): the inventory's types, levels and flows still differ from the baseline's, and code still picks nothing."""
    (case.out / "architecture.md").write_bytes((case.baseline.parent / "architecture.md").read_bytes())
    plan = case.run()
    assert plan["facts"] == {"state": "unchanged", "changed_lines": [], "unnamed_lines": []}
    assert plan["candidates"] == [] and plan["left_out"] == [] and plan["removed"] == [] and plan["dispatches"] == []
    assert case.printed == {"state": "unchanged", "candidates": 0, "left_out": 0, "dispatches": []}
    assert not list((case.build / "reassess").glob("inputs/*"))


def test_with_no_baseline_copy_the_type_level_and_neighbours_decide_and_nothing_is_removed(case):
    (case.baseline.parent / "architecture.md").unlink()
    plan = case.run()
    assert plan["facts"] == {"state": "unknown", "changed_lines": [], "unnamed_lines": []} and plan["removed"] == []
    found = {entry["finding_id"]: (entry["why"], entry["lines"]) for entry in plan["candidates"]}
    assert found["T-2"] == ("type", []) and found["E-2"] == ("trust-level", []) and found["E-1"] == ("flow-neighbours", [])
    assert not {"S-2", "T-1", "I-1", "S-3"} & set(found), "only the changed lines made these candidates"
    # A component that is gone from this run can't be called removed: its findings are candidates by their name alone, and no line names it.
    assert not set(EXPECTED["component_removed"]) & set(found)


def test_two_isolated_components_do_not_match_and_the_old_one_is_removed(case):
    plan = case.run()
    assert [entry["from"] for entry in plan["renames"]] == ["Notice Sender"] and "Legacy Exporter" in plan["removed"]
    assert "D-2" not in {entry["finding_id"] for entry in plan["candidates"] + plan["left_out"]}


def test_a_component_that_the_file_still_names_is_not_removed_and_its_findings_are_candidates_by_name_alone(case):
    """A model can leave a component out on a file that still names it: its inventory entry is null, and nothing is listed as changed."""
    case.edit("run/architecture.md", "- Rate limits are enforced", "- The Cache Proxy is retired next quarter.\n- Rate limits are enforced")
    plan = case.run()
    assert plan["removed"] == ["Legacy Exporter"]
    by_id = {entry["finding_id"]: entry for entry in plan["candidates"]}
    assert by_id["T-4"]["why"] == by_id["I-6"]["why"] == "name-in-changed-line" and by_id["T-4"]["component"] == "Cache Proxy"
    entry = case.inputs()["T-4"]
    assert entry["inventory"] is None and entry["changes"] == {"type": None, "trust_level": None, "neighbours_added": [], "neighbours_removed": []}


def test_a_finding_whose_component_section_1_does_not_list_is_a_candidate_by_its_name_alone(case):
    case.edit("baseline/threats.md", "| Intake API | Process | L4", "| Intake Desk | Process | L4")
    plan = case.run()
    by_id = {entry["finding_id"]: entry for entry in plan["candidates"]}
    assert by_id["S-2"]["why"] == "name-in-changed-line" and "Intake API" not in plan["removed"]
    assert case.inputs()["S-2"]["changes"] == {"type": None, "trust_level": None, "neighbours_added": [], "neighbours_removed": []}


# =============================================================================
# Usable rows, carried text and the cap
# =============================================================================

@pytest.mark.parametrize("fault,old,new", [
    ("no-row", "| S-2 | NEW | Intake API | L4", "| S-20 | NEW | Intake API | L4"),
    ("a-blank-threat", "| Spoofing threat to Intake API, recorded as S-2. | HIGH |", "|  | HIGH |"),
    ("an-open-level", "recorded as S-2. | HIGH | HIGH | Critical |", "recorded as S-2. | High | HIGH | Critical |"),
    ("an-unknown-risk-level", "| HIGH | HIGH | Critical | Apply the spoofing safeguard for Intake API.", "| HIGH | HIGH | Severe | Apply the spoofing safeguard for Intake API."),
    ("a-forbidden-character", "Apply the spoofing safeguard for Intake API. |", "Apply the spoofing" + chr(0x202E) + " safeguard. |"),
])
def test_a_candidate_with_no_usable_row_is_left_out_as_invalid_and_nothing_is_repaired(case, fault, old, new):
    case.edit("baseline/threats.md", old, new)
    plan = case.run()
    assert plan["left_out"] == [{"finding_id": "S-2", "reason": "invalid"}], fault
    assert "S-2" not in _candidates(plan) and case.printed["left_out"] == 1


def test_a_rating_that_disagrees_with_the_matrix_is_still_usable(case):
    case.edit("baseline/threats.md", "recorded as S-2. | HIGH | HIGH | Critical |", "recorded as S-2. | HIGH | HIGH | Low |")
    plan = case.run()
    assert plan["left_out"] == [] and case.inputs()["S-2"]["carried_data"]["risk_level"] == "Low"


def test_carried_text_and_changed_lines_are_held_on_one_line_and_cut_at_2000_characters(case):
    long = "Spoofing threat to Intake API, recorded as S-2.&#10;Second line" + " word" * 500
    case.edit("baseline/threats.md", "Spoofing threat to Intake API, recorded as S-2. | HIGH", long + " | HIGH")
    case.edit("run/architecture.md", "- Rate limits are enforced on the Partner Gateway.",
              "- Rate limits\tare enforced on the Partner Gateway" + chr(0x202E) + " for every caller" + " and more" * 300)
    case.run()
    threat = case.inputs()["S-2"]["carried_data"]["threat"]
    assert len(threat) == 2000 and threat.endswith("...") and "recorded as S-2. Second line" in threat
    document = case.read("reassess/inputs/spoofing.json")
    line = next(entry["text"] for entry in document["changed_lines"] if entry["text"].startswith("- Rate limits"))
    assert len(line) == 2000 and line.startswith("- Rate limits are enforced on the Partner Gateway  for every caller")


def _crowd(case, rows):
    """Adds ``rows`` of ``(finding ID, likelihood, impact, risk level)`` on the Intake API, whose lines changed, to the baseline's tables and Section 7."""
    heads = {"S": "| S-3 | NEW |", "T": "| T-6 | NEW |", "R": "| R-2 | NEW |", "I": "| I-6 | NEW |", "D": "| D-4 | NEW |", "E": "| E-3 | NEW |"}
    text = case.baseline.read_text(encoding="utf-8")
    summary = []
    for finding_id, likelihood, impact, level in rows:
        row = "| %s | NEW | Intake API | L4 | A threat. | %s | %s | %s | A fix. |" % (finding_id, likelihood, impact, level)
        head = heads[finding_id.partition("-")[0]]
        start = text.index(head)
        text = text[:start] + row + "\n" + text[start:]
        summary.append("| %s | NEW | X | — | Intake API | L4 | A threat. | %s | A fix. |" % (finding_id, level))
    marker = "| S-2 | NEW | Spoofing |"
    text = text.replace(marker, "\n".join(summary) + "\n" + marker, 1)
    case.baseline.write_text(text, encoding="utf-8")


def test_a_route_takes_its_40_highest_risk_candidates_and_the_rest_are_left_out(case):
    _crowd(case, [("S-%d" % number, "LOW", "LOW", "Note") for number in range(100, 142)] + [("S-200", "HIGH", "HIGH", "Critical")])
    plan = case.run()
    mine = [entry["finding_id"] for entry in plan["candidates"] if entry["route"] == "spoofing"]
    assert len(mine) == 40 and mine[:3] == ["S-2", "S-200", "S-3"]                  # Critical, Critical, then High
    capped = [entry["finding_id"] for entry in plan["left_out"] if entry["reason"] == "cap"]
    assert capped == ["S-137", "S-138", "S-139", "S-140", "S-141"]                  # the lowest risk, highest IDs
    assert next(entry["count"] for entry in plan["dispatches"] if entry["route"] == "spoofing") == 40
    assert len(case.read("reassess/inputs/spoofing.json")["candidates"]) == 40


def test_the_run_takes_at_most_200_candidates_across_its_routes(case):
    _crowd(case, [("%s-%d" % (prefix, number), "LOW", "LOW", "Note") for prefix in "STRIDE" for number in range(100, 140)])
    plan = case.run()
    assert len(plan["candidates"]) == 200 and {entry["reason"] for entry in plan["left_out"]} == {"cap"}
    assert all(entry["count"] <= 40 for entry in plan["dispatches"]) and sum(entry["count"] for entry in plan["dispatches"]) == 200


# =============================================================================
# Before the pass: no carried data while Phase 2 runs (US-5 scenario 6), and the refusals (§5, §12)
# =============================================================================

def test_no_phase_2_brief_holds_a_carried_findings_id_text_or_rating(case):
    baseline = case.stage.tp.baseline_rows(case.stage.tpar, case.baseline.read_bytes())
    rows = [row for table, found in baseline.items() if table != "actions" for row in found.values()]
    assert len(rows) == len(gen.AC_FINDINGS)
    briefs = [path.read_text(encoding="utf-8") for path in sorted((case.build / "briefs").iterdir())]
    assert briefs
    for text in briefs:
        for row in rows:
            for key in ("finding_id", "threat", "mitigation"):
                assert row[key] not in text, (row["finding_id"], key)
        assert not [word for word in ("LOW", "MEDIUM", "HIGH", "Critical") if word in text]


def _no_record(case):
    (case.build / "records" / "dsp-002.json").unlink()


def _agent_without_a_record(case):
    (case.build / "records" / "dsp-002.json").unlink()
    (case.build / "briefs" / "dsp-002.json").unlink()


def _no_records_at_all(case):
    for folder in ("briefs", "records"):
        for path in (case.build / folder).iterdir():
            path.unlink()


def _a_return(case):
    (case.build / "reassess" / "returns").mkdir(parents=True)
    (case.build / "reassess" / "returns" / "spoofing.json").write_text("{}", encoding="utf-8")


def _a_link(relative):
    def apply(case):
        path = case.root / relative
        real = path.with_name(path.name + ".real")
        path.rename(real)
        path.symlink_to(real)
    return apply


def _text(relative, content):
    def apply(case):
        (case.root / relative).write_text(content, encoding="utf-8")
    return apply


def _gone(relative):
    def apply(case):
        (case.root / relative).unlink()
    return apply


BUILD = "run/.tachi-build/"


@pytest.mark.parametrize("fault,code,apply", [
    ("no-inventory", 1, _gone(BUILD + "phase1/inventory.json")),
    ("a-bad-inventory", 2, _text(BUILD + "phase1/inventory.json", "{}")),
    ("no-dispatch-table", 1, _gone(BUILD + "phase1/dispatch.json")),
    ("no-agp-plan", 1, _gone(BUILD + "phase1/agp.json")),
    ("a-bad-agp-plan", 2, _text(BUILD + "phase1/agp.json", "{}")),
    ("no-baseline", 1, _gone("baseline/threats.md")),
    ("a-linked-baseline", 2, _a_link("baseline/threats.md")),
    ("another-baseline-than-layers-read", 2, lambda case: case.edit("baseline/threats.md", "# Threat Model Report", "# Threat Model Report, edited")),
    ("a-brief-with-no-record", 2, _no_record),
    ("a-planned-agent-with-no-record", 2, _agent_without_a_record),
    ("no-records-at-all", 2, _no_records_at_all),
    ("a-bad-record", 2, _text(BUILD + "records/dsp-001.json", "{}")),
    ("a-linked-record", 2, _a_link(BUILD + "records/dsp-001.json")),
    ("a-stray-file-in-briefs", 2, _text(BUILD + "briefs/notes.json", "{}")),
    ("a-return-exists", 2, _a_return),
])
def test_reassess_plan_refuses_and_writes_neither_the_plan_nor_an_input(case, fault, code, apply):
    case.layers()
    apply(case)
    assert case.plan() == code, "%s: %s" % (fault, case.err)
    assert "TACHI THREAT-MODEL FAILED:" in case.err and "Remedy: " in case.err and case.printed is None
    assert not (case.build / "reassess" / "plan.json").exists() and not (case.build / "reassess" / "inputs").exists()


def test_the_plan_is_written_before_any_input(case, monkeypatch):
    case.layers()
    written = []
    write = case.stage._write_document

    def recording(stage_name, path, *rest):
        written.append(Path(path).relative_to(case.build).as_posix())
        return write(stage_name, path, *rest)

    monkeypatch.setattr(case.stage, "_write_document", recording)
    assert case.plan() == 0, case.err
    assert written[0] == "reassess/plan.json" and len(written) > 1 and all(path.startswith("reassess/inputs/") for path in written[1:])


def test_reassess_plan_writes_the_same_bytes_twice_and_leaves_agp_json_alone(case):
    case.run()
    files = sorted((case.build / "reassess").rglob("*.json")) + [case.build / "phase1" / "agp.json"]
    first = [(path, path.read_bytes(), path.stat().st_mtime_ns) for path in files]
    assert case.plan() == 0, case.err
    assert [(path, path.read_bytes()) for path in files] == [(path, data) for path, data, _ in first]
    assert (case.build / "phase1" / "agp.json").stat().st_mtime_ns == first[-1][2]


@pytest.mark.parametrize("argv", [["--out", "run"], ["--baseline", "baseline/threats.md"]])
def test_reassess_plan_needs_both_of_its_flags(case, argv):
    with pytest.raises(SystemExit) as stopped:
        case.call("reassess-plan", *argv)
    assert stopped.value.code == 2


def test_every_dispatch_key_is_the_checks_own(stage):
    check = _load_hyphenated_script("check_threat_model_for_the_reassessment_pass", "check-threat-model.py")
    assert dict(zip(stage.tp.ROSTER, stage.ROSTER_KEYS)) == check.DISPATCH_KEY and len(stage.ROSTER_KEYS) == len(stage.tp.ROSTER)
