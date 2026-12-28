"""Tests for ``scripts/check-threat-model.py`` (F-374 T095, with the code that T096 wrote to them; ADR-050 D12).

They target ADR-050 D12 (the provenance and completeness check), FR-N4.5, FR-N4.6, P-11, FR-E.10 and FR-E.19 (ruling B), ``contracts/cli.md`` (the
entry's row and the exit table), ``contracts/part-files.md`` section 6 (the ``tachi.check-handoff/1`` file, its closed warning codes and S1P-A103's four
coverage-gap codes) and ``contracts/threat-model-records.md`` (records, briefs, the ID map, the four ``reason`` values of S1P-A31), never an
implementation detail beyond the two public tables that a drift test compares with ``agent-roster-shared.md`` (AR-T12).

How they run (ADR-050 D16, H15): the entry is loaded through ``tests/conftest.py``'s ``_load_hyphenated_script`` and driven in-process through
``main(argv)``, so pytest-cov counts it. A real interpreter is used for the two things a process alone shows: ``--version`` and the exit code of the
``__main__`` guard. The worlds are T103's committed scenarios (``fixtures/large_arch/pr2-runs``: ``forms``, ``truncation``, ``reissue-mark`` and
``reissue-no-mark``), each materialized into a real directory with ``generate_large_arch_fixture.materialize``. The fixture holds no run-level plan, so
each world runs ``tachi-stage.py plan --stage threat-model`` in-process first (S1P-A105), as Step 1.5 does, and the check writes its hand-off under that
plan's ``checks/``. The cases below edit one file of a world and name what the check must say. The oracles in the scenarios' ``expected-outcomes.json``
pin the counts, the batches, the exit code and the warning codes of the four clean worlds.

Feature 488 (``contracts/pr2-detection.md`` §7a item 4 and §9) has the check read ``phase1/agp.json``, ``reassess/plan.json`` and
``reassess/checked.json`` at the digests that the ``threats-md`` plan pinned, and no scenario holds that plan either. So each world writes the three
files, quiet ones unless a case gives others, and runs ``tachi-stage.py plan --stage threats-md`` over them (``World.pin``). That plan holds the ID
map to the run's files (``contracts/idmap-check.md`` §3), so the manifest's ``open`` and ``checked.json``'s outcomes come from the world's own
``threats.md``.

Disagreements between the fixture and the contracts: none found. The oracle's ``findings`` (class, form) agree with D12's three classes; the Section 6 of
the generator's ``threats.md`` is deduplicated, with each level's raw count in parentheses and percentages by largest remainder, which is how
``output-schemas.md`` and this check read it (a model that rounds each share on its own is accepted too: ``test_section6_*``).

Standard library, pytest and the shipped helpers; Python 3.9 syntax.
"""
from __future__ import annotations

import contextlib
import io
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script
from . import generate_large_arch_fixture as gen

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
ENTRY = SCRIPTS_DIR / "check-threat-model.py"
ROSTER_FILE = REPO_ROOT / ".claude" / "skills" / "tachi-shared" / "references" / "agent-roster-shared.md"
SUBPROCESS_TIMEOUT = 120
EM = "—"

if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))
import tachi_parsers  # noqa: E402
import tachi_parts as tp  # noqa: E402

REASONS = ("no_end_marker", "overflow_error", "agent_failed", "timed_out")


@pytest.fixture(scope="module")
def chk():
    return _load_hyphenated_script("check_threat_model_under_test", "check-threat-model.py")


@pytest.fixture(scope="module")
def stage():
    module = _load_hyphenated_script("tachi_stage_for_threat_model_checks", "tachi-stage.py")
    # This module's worlds hand-write the files that code decides, so the plan can't make them again (pr2 §7a, ruling 60).
    module._hold_to_derivation = lambda *_args: None
    return module


def call(module, argv):
    """``module.main(argv)`` in-process: ``(exit code, stdout, stderr)``."""
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        code = module.main([str(a) for a in argv])
    return code, out.getvalue(), err.getvalue()


def link_step(run_dir, plan_id, links=(), dropped=(), unchecked=()):
    """What the link step leaves (F-511; links §4, §7): the split line and the block in ``threats.md``, and ``links/checked.json`` under the run-level
    plan. With no argument it is a run with nothing to compare. A file with no NEW finding, where the step writes neither, is left alone."""
    path = Path(run_dir) / "threats.md"
    text = path.read_text(encoding="utf-8")
    findings = tp.link_findings(tachi_parsers, text.encode("utf-8"))
    new = sum(1 for row in findings.values() if row["status"] == "NEW")
    if not new:
        return
    path.write_text(tp.with_links(text, *tp.render_links(findings, new, list(links), len(unchecked))), encoding="utf-8")
    checked = {"schema": "tachi.links-checked/1", "threats_sha256": tp.sha256_hex(text.encode("utf-8")), "new": new, "links": list(links),
               "dropped": list(dropped), "unchecked": list(unchecked)}
    target = Path(run_dir) / ".tachi-build" / "threat-model" / plan_id / "links" / "checked.json"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(checked), encoding="utf-8")


class World(object):
    """One materialized scenario with its run-level plan, and the means to edit it and run the check."""

    def __init__(self, tmp_path, scenario, chk, stage):
        self.chk, self.scenario = chk, scenario
        self.root = tmp_path / "case"
        gen.materialize(scenario, str(self.root))
        self.expected = json.loads((self.root / "expected-outcomes.json").read_text(encoding="utf-8"))
        self.run = self.root / "run"
        code, out, err = call(stage, ["plan", "--stage", "threat-model", "--out", self.run, "--date", "2026-11-23"])
        assert code == 0, err
        self.plan = json.loads(out)["plan_id"]
        recorded = self.expected["run"]["baseline"]
        self.baseline = None if recorded is None else self.root / recorded
        self.stage = stage
        self.pin()
        if self.baseline is not None:   # a baseline run has been through the link step
            link_step(self.run, self.plan)

    def pin(self, new=None, candidates=(), unassessed=(), outcomes=None, facts=None, accepted=True):
        """The files that the check reads at pinned digests, and the ``threats-md`` plan that pins them.

        ``new`` is ``agp.json``'s new IDs (default: every ``AGP-`` finding that this run's Section 7 calls NEW). ``candidates`` are ``(ID, route)``,
        ``unassessed`` ``(ID, reason)``, ``outcomes`` ``checked.json``'s and ``facts`` ``plan.json``'s. With a baseline, every carried row is
        ``unchanged`` unless a case says otherwise. The manifest's ``open`` is ``threats.md``'s, plus any planned or carried ID that the file lacks,
        less any that a case resolves. The planner must accept the files, unless ``accepted`` is false: then its exit code and printed object come back.
        """
        text = (self.run / "threats.md").read_text(encoding="utf-8")
        statuses = {tp.canonical_finding_id(row["id"]): row.get("delta_status") or "NEW"
                    for row in tachi_parsers.parse_reference_set(text, "threats.md")["open"]}
        if new is None:
            new = sorted(found for found, status in statuses.items() if found.startswith("AGP-") and status == "NEW")
        held: dict = {}
        digest = None if self.baseline is None else tp.file_digest(self.baseline)
        cells = {"component": "worker-2", "threat": "A threat.", "likelihood": "MEDIUM", "impact": "MEDIUM", "risk_level": "Medium",
                 "mitigation": "A fix.", "owasp_reference": "ASI-07"}
        patterns = ("agent_collusion", "temporal_attack", "emergent_behavior")
        documents = {
            "phase1/layers.json": {"schema": tp.LAYERS_SCHEMA, "components": [{"name": "worker-2", "layer": "Unclassified", "keyword": "", "rule": "none"}]},
            "phase1/agp.json": {"schema": tp.AGP_PLAN_SCHEMA, "baseline_sha256": digest,
                                "facts": {"state": "none" if digest is None else "unchanged", "changed_lines": []},
                                "new": [{"id": found, "pattern": patterns[number]} for number, found in enumerate(new)],
                                "cells": {found: cells for found in new}, "kept": [], "resolved": []}}
        if digest is not None:
            routed = [(route, sum(r == route for _, r in candidates)) for route in tp.REASSESS_ROUTES]
            facts = facts or {"state": "changed" if candidates else "unchanged", "changed_lines": [], "unnamed_lines": []}
            documents["reassess/plan.json"] = {
                "schema": tp.REASSESS_PLAN_SCHEMA, "baseline_sha256": digest, "facts": facts, "renames": [], "removed": [],
                "candidates": [{"finding_id": found, "component": "worker-2", "route": route, "why": "type", "lines": []} for found, route in candidates],
                "left_out": [{"finding_id": found, "reason": reason} for found, reason in unassessed
                             if reason in ("cap", "invalid") and found not in [c for c, _ in candidates]],
                "dispatches": [{"route": route, "input": "reassess/inputs/%s.json" % route, "count": count} for route, count in routed if count]}
            quiet = [found for found, status in statuses.items() if status != "NEW"] + [found for found, _ in unassessed]
            held = dict({found: {"outcome": "unchanged", "component": "worker-2"} for found in quiet}, **(outcomes or {}))
            documents["reassess/checked.json"] = {
                "schema": tp.REASSESS_CHECKED_SCHEMA, "baseline_sha256": digest, "ignored": 0, "outcomes": held,
                "unassessed": [{"finding_id": found, "reason": reason} for found, reason in sorted(unassessed, key=lambda e: tp.finding_sort_key(e[0]))]}
        source = None if self.baseline is None else self.expected["run"]["baseline"]
        gone = {found for found, entry in held.items() if entry["outcome"].startswith("resolved:")}
        opened = sorted((set(statuses) | set(held) | set(new)) - gone, key=tp.finding_sort_key)
        documents["sections.json"] = {
            "schema": tp.SECTIONS_SCHEMA,
            "frontmatter": {"date": "2026-11-23", "input_format": "mermaid", "classification": "confidential", "run_id": "2026-11-23T10-00-00",
                            "baseline": {"source": source, "date": None if source is None else "2026-11-01", "finding_count": None if source is None else 1,
                                         "run_id": None if source is None else "2026-11-01T10-00-00"},
                            "coverage_gate": {"status": "pass", "gaps": []}},
            "open": opened, "resolved": None if source is None else [], "rows": {s.key: 0 for s in tp.THREATS_MD_SECTIONS if s.keyed == "row"}}
        for relative, document in documents.items():
            path = self.build / relative
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps(document), encoding="utf-8")
        code, out, err = call(self.stage, ["plan", "--stage", "threats-md", "--out", self.run, "--date", "2026-11-23"])
        if not accepted:
            return code, json.loads(out)
        assert code == 0, err

    @property
    def threats_md_plan(self):
        pointer = json.loads((self.build / "threats-md" / "current.json").read_text(encoding="utf-8"))
        return "threats-md/%s/plan.json" % pointer["plan_id"]

    @property
    def build(self):
        return self.run / ".tachi-build"

    @property
    def handoff(self):
        return self.build / "threat-model" / self.plan / "checks" / "provenance.json"

    def edit(self, relative, change):
        path = self.build / relative
        document = json.loads(path.read_text(encoding="utf-8"))
        change(document)
        path.write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")

    def replace(self, old, new, path=None, count=1):
        path = path or self.run / "threats.md"
        text = path.read_text(encoding="utf-8")
        assert old in text, "the world has no %r to replace" % old
        path.write_text(text.replace(old, new, count), encoding="utf-8")

    def argv(self, baseline=True):
        tail = ["--no-baseline"] if self.baseline is None or not baseline else ["--baseline", self.baseline]
        return ["--run-dir", self.run, "--plan", self.plan] + tail

    def check(self, **kwargs):
        code, out, err = call(self.chk, self.argv(**kwargs))
        return Result(code, out, err, self.handoff)

    def give(self, dsp, *entries):
        """``dsp``'s list in the ID map, with its record's ``count`` and ``local_ids`` to match."""
        self.edit("idmap.json", lambda d: d["records"].update({dsp: list(entries)}))
        record = json.loads((self.build / "records" / (dsp + ".json")).read_text(encoding="utf-8"))
        local_ids = gen.pr2r_local_ids(record["agent_type"], len(entries))
        self.edit("records/%s.json" % dsp, lambda d: d.update({"count": len(entries), "local_ids": local_ids}))

    def add_gap_record(self, dsp, reason, status="unrecovered"):
        """A coverage-gap record and its brief, beside the world's own."""
        component = json.loads((self.build / "phase1" / "inventory.json").read_text(encoding="utf-8"))["components"][0]["name"]
        brief = json.loads((self.build / "briefs" / "dsp-001.json").read_text(encoding="utf-8"))
        brief.update({"dispatch_id": dsp, "targets": [component], "baseline_focus": None})
        path = str(self.build / "briefs" / (dsp + ".json"))
        record = {"schema": tp.DISPATCH_RECORD_SCHEMA, "dispatch_id": dsp, "agent_type": "tachi-spoofing", "origin": "coverage-gap",
                  "scope": {"components": [component]}, "brief": path, "prompt": tp.FIXED_PROMPT % path,
                  "end_marker": status == "complete", "status": status, "supersedes": None, "superseded_by": [],
                  "reason": None if status == "complete" else reason, "count": 0, "local_ids": []}
        for place, document in (("briefs", brief), ("records", record)):
            (self.build / place / (dsp + ".json")).write_text(json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")


class Result(object):
    def __init__(self, code, out, err, handoff):
        self.code, self.out, self.err, self.handoff_path = code, out, err, handoff

    @property
    def printed(self):
        return json.loads(self.out)

    @property
    def handoff(self):
        return json.loads(self.handoff_path.read_text(encoding="utf-8"))

    @property
    def codes(self):
        return [w["code"] for w in self.printed["warnings"]]

    @property
    def error(self):
        return self.printed["error"]


@pytest.fixture
def world(tmp_path, chk, stage):
    return lambda scenario: World(tmp_path, scenario, chk, stage)


def tree(root):
    return {str(p.relative_to(root)): p.read_bytes() for p in sorted(Path(root).rglob("*")) if p.is_file()}


# =============================================================================
# 1. The four clean worlds, against T103's oracles
# =============================================================================

@pytest.mark.parametrize("scenario", ["forms", "truncation", "reissue-mark", "reissue-no-mark"])
def test_each_scenario_gives_the_oracles_exit_counts_batches_and_warnings(world, scenario):
    w = world(scenario)
    result = w.check()
    expected = w.expected["provenance"]
    assert result.code == expected["check"]["exit_code"], result.err
    assert result.printed["counts"] == expected["counts"]
    assert result.printed["batches"] == expected["batches"]
    assert result.codes == expected["check"]["warnings"]
    assert result.printed["status"] == expected["check"]["status"]
    assert result.error is None


@pytest.mark.parametrize("scenario", ["forms", "truncation", "reissue-mark", "reissue-no-mark"])
def test_the_hand_off_is_written_once_under_the_plans_checks_and_loads(world, scenario):
    w = world(scenario)
    before = tree(w.run)
    result = w.check()
    after = tree(w.run)
    assert set(after) - set(before) == {os.path.relpath(w.handoff, w.run)} and all(after[k] == before[k] for k in before)
    document = result.handoff
    tp.validate_check_handoff(document)
    assert document["schema"] == "tachi.check-handoff/1" and document["check"] == "provenance" and document["plan_id"] == w.plan
    assert document["counts"] == w.expected["provenance"]["counts"] and document["error"] is None
    assert document["status"] == ("warn" if result.code == 5 else "pass")
    assert tp.read_document(w.handoff, w.run, tp.HANDOFF_SCHEMA) == document
    again = w.check()
    assert again.code == result.code and w.handoff.read_text(encoding="utf-8") == tp.dump_json(document)


def test_carried_renumbered_folded_and_pattern_findings_are_each_counted_once(world):
    w = world("forms")
    findings = w.expected["provenance"]["findings"]
    result = w.check()
    classes = {1: 0, 2: 0, 3: 0}
    for item in findings.values():
        classes[item["class"]] += 1
    assert (result.printed["counts"]["recorded"], result.printed["counts"]["carried"], result.printed["counts"]["rule"]) == (classes[1], classes[2], classes[3])
    forms = [item["form"] for item in findings.values() if item["class"] == 1]
    assert forms.count("folded") == result.printed["counts"]["folded"] == 3 and forms.count("renumbered") == result.printed["counts"]["renumbered"] == 5
    assert classes[3] == 1 and "AGP-01" in findings


def test_a_truncation_that_is_re_dispatched_in_a_stateless_run_passes_with_all_four_reasons(world):
    w = world("truncation")
    reasons = {json.loads(p.read_text(encoding="utf-8"))["reason"] for p in (w.build / "records").glob("*.json")}
    assert reasons == {None, *REASONS}
    result = w.check()
    assert result.code == 0 and result.printed["batches"] == {"planned": 14, "dispatched": 24, "done": 20, "retried": 10, "split": 4, "exhausted": 0}
    assert result.printed["counts"]["reused-id"] == 0 and w.baseline is None


@pytest.mark.parametrize("scenario", ["forms", "truncation"])
def test_the_planned_set_is_the_oracles(world, chk, scenario):
    w = world(scenario)
    table = tp.read_document(w.build / "phase1" / "dispatch.json", w.run, tp.DISPATCH_TABLE_SCHEMA)
    assert chk.planned_set(table) == {p["agent_type"]: p["scope"] for p in w.expected["provenance"]["planned"]}


# =============================================================================
# 2. The roster (AR-T12) and #356's fold table
# =============================================================================

def test_the_code_roster_matches_agent_roster_shared(chk):
    rows = []
    for line in ROSTER_FILE.read_text(encoding="utf-8").split("\n"):
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0].startswith("`tachi-"):
            rows.append((cells[0].strip("`"), cells[1], cells[3], None if cells[4] == EM or cells[4] == "—" else cells[4]))
    assert rows and len(rows) == 14
    assert tuple(rows) == chk.ROSTER_TABLE
    assert [row[0] for row in chk.ROSTER_TABLE] == list(tp.ROSTER)


def test_the_fold_table_is_pinned_until_356_narrows_it(chk):
    assert chk.FOLDS == {"OI": "LLM", "MI": "LLM", "TE": "AG"}
    assert chk.ALLOWED_PREFIXES["tachi-output-integrity"] == {"OI", "LLM"}
    assert chk.ALLOWED_PREFIXES["tachi-human-trust-exploitation"] == {"TE", "AG"}
    assert chk.ALLOWED_PREFIXES["tachi-spoofing"] == {"S"}


def test_a_kept_id_in_a_prefix_its_agent_may_not_emit_fails(world):
    w = world("forms")
    w.give("dsp-001", "T-4")   # a spoofing agent keeps a tampering ID, and a tampering agent the spoofing one
    w.give("dsp-002", "S-5")
    result = w.check()
    assert result.code == 4 and result.error["code"] == "provenance" and "T-4" in result.error["finding_ids"]
    assert "a prefix that its agent is not allowed" in result.error["message"]


# =============================================================================
# 3. The failures (exit 4), one case each
# =============================================================================

def test_no_records_at_all_fails_and_the_remedy_names_the_installer(world):
    w = world("forms")
    for path in (w.build / "records").glob("*.json"):
        path.unlink()
    result = w.check()
    assert result.code == 4 and result.error["code"] == "no-records"
    assert "install.sh" in result.error["remedy"] and "/tachi.threat-model" in result.error["remedy"]
    assert result.handoff["status"] == "fail" and result.handoff["batches"]["planned"] == 0
    assert "TACHI THREAT-MODEL PROVENANCE FAILED" in result.err and "install.sh" in result.err


def test_a_missing_records_directory_is_no_records_too(world):
    w = world("forms")
    for path in (w.build / "records").glob("*"):
        path.unlink()
    (w.build / "records").rmdir()
    assert w.check().error["code"] == "no-records"


def test_a_planned_agent_with_no_record_fails_p11(world):
    w = world("forms")
    (w.build / "records" / "dsp-003.json").unlink()
    (w.build / "briefs" / "dsp-003.json").unlink()
    result = w.check()
    assert result.code == 4 and result.error["code"] == "completeness" and "tachi-repudiation" in result.error["message"]
    assert result.handoff["counts"]["open"] == w.expected["provenance"]["counts"]["open"], "counts are complete in every file the check writes"


def test_a_planned_record_with_another_scope_fails_p11(world):
    w = world("forms")
    w.edit("records/dsp-001.json", lambda d: d["scope"].update({"components": d["scope"]["components"][:-1]}))
    w.edit("briefs/dsp-001.json", lambda d: d.update({"targets": d["targets"][:-1], "baseline_focus": [f for f in d["baseline_focus"] if f["component"] in d["targets"][:-1]]}))
    assert w.check().error["code"] == "completeness"


def test_a_finding_that_no_baseline_carries_fails_in_a_stateless_run(world):
    w = world("forms")
    result = w.check(baseline=False)   # forms' carried findings have no baseline to come from
    assert result.code == 4 and result.error["code"] == "provenance"


@pytest.mark.parametrize("change,fragment", [
    (lambda d: d.update({"extra": 1}), "brief"),
    (lambda d: d["inputs"].update({"extra": "x"}), "brief"),
], ids=["a-key-in-the-brief", "a-key-in-its-inputs"])
def test_an_extra_brief_key_fails_the_envelope(world, change, fragment):
    w = world("forms")
    w.edit("briefs/dsp-004.json", change)
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "dsp-004" in result.error["message"] and fragment in result.error["message"]


def test_a_prompt_that_does_not_match_fails_the_envelope(world):
    w = world("forms")
    w.edit("records/dsp-002.json", lambda d: d.update({"prompt": "Do the analysis described in the brief."}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "dsp-002" in result.error["message"]


@pytest.mark.parametrize("reason", ["agent_failed", "timed_out"])
@pytest.mark.parametrize("change", [lambda d: d.update({"count": 1, "local_ids": ["TE-1"]}), lambda d: d.update({"local_ids": ["TE-1"]})],
                         ids=["a-count-above-zero", "local-ids-though-no-report-came"])
def test_a_record_with_no_report_has_count_zero_and_no_local_ids(world, reason, change):
    w = world("truncation")
    name = [p for p in (w.build / "records").glob("*.json") if json.loads(p.read_text(encoding="utf-8"))["reason"] == reason][0].name
    w.edit("records/" + name, change)
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and name[:-5] in result.error["message"]


def test_the_envelope_names_a_stem_that_is_no_dispatch_id_and_an_unpaired_file(world):
    w = world("forms")
    (w.build / "records" / "notes.json").write_text("{}", encoding="utf-8")
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "notes" in result.error["message"]
    (w.build / "records" / "notes.json").unlink()
    (w.build / "briefs" / "dsp-010.json").unlink()
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "dsp-010" in result.error["message"]


def test_the_envelope_names_a_brief_that_disagrees_with_its_record(world):
    w = world("forms")
    w.edit("briefs/dsp-005.json", lambda d: d.update({"agent_type": "tachi-spoofing"}))
    assert w.check().error["code"] == "envelope"
    w = world("forms")
    w.edit("briefs/dsp-005.json", lambda d: d.update({"targets": d["targets"][:-1], "baseline_focus": None}))
    assert w.check().error["code"] == "envelope"


def test_the_envelope_names_a_stored_path_that_is_not_the_one_the_run_dir_builds(world):
    w = world("forms")
    other = str(w.build / "briefs" / "dsp-006.json")
    w.edit("records/dsp-007.json", lambda d: d.update({"brief": other, "prompt": tp.FIXED_PROMPT % other}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "dsp-007" in result.error["message"]


def test_records_and_briefs_built_from_an_out_that_ends_in_a_slash_fail_the_envelope(world):
    """S1P-A115: the orchestrator builds its paths by string, so an {out} with a trailing slash gives ``out//.tachi-build``. The strict
    comparison stays, and the producer's rule (use {out} exactly as given) is what keeps a run from failing here."""
    w = world("forms")
    plain, doubled = str(w.run) + "/.tachi-build", str(w.run) + "//.tachi-build"
    touched = 0
    for place in ("records", "briefs"):
        for path in sorted((w.build / place).glob("*.json")):
            text = path.read_text(encoding="utf-8")
            assert plain in text, path.name
            path.write_text(text.replace(plain, doubled), encoding="utf-8")
            touched += 1
    assert touched >= 2
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope", (result.code, result.out)


def test_the_envelope_names_a_brief_whose_project_root_is_not_this_install(world, tmp_path):
    """The agent's own reference files are under that root (Refs #397). A brief from an older run names none, and still passes."""
    w = world("forms")
    before = w.check().code

    def give(brief_root, prompt_root):
        w.edit("briefs/dsp-004.json", lambda d: d["inputs"].update({"project_root": str(brief_root)}))
        w.edit("records/dsp-004.json", lambda d: d.update({"prompt": tp.fixed_prompt(d["brief"], str(prompt_root))}))
        return w.check()

    assert give(REPO_ROOT, REPO_ROOT).code == before != 4
    for roots in ((tmp_path, tmp_path), (REPO_ROOT, tmp_path), (tmp_path, REPO_ROOT)):
        result = give(*roots)
        assert result.code == 4 and result.error["code"] == "envelope" and "dsp-004" in result.error["message"] and "project root" in result.error["message"], roots


def test_the_envelope_names_a_snapshot_that_is_not_one_regular_file_directly_in_the_run_dir(world, tmp_path):
    w = world("forms")
    other = tmp_path / "elsewhere.md"
    other.write_text("# x\n", encoding="utf-8")
    w.edit("briefs/dsp-008.json", lambda d: d["inputs"].update({"architecture": str(other)}))
    assert w.check().error["code"] == "envelope"
    w = world("forms")
    snapshot = w.run / "architecture.md"
    snapshot.unlink()
    snapshot.symlink_to(tmp_path / "nowhere.md")
    assert w.check().error["code"] == "envelope"
    w = world("forms")
    (w.run / "second.md").write_text("# y\n", encoding="utf-8")
    w.edit("briefs/dsp-008.json", lambda d: d["inputs"].update({"architecture": str(w.run / "second.md")}))
    assert w.check().error["code"] == "envelope"   # two snapshots


def test_the_envelope_names_a_snapshot_that_is_a_regular_file_but_not_architecture_md_s1p_a124(world):
    # The snapshot's name is fixed (ADR-050 D4, S1P-A118): the compiled model is a regular file in the run directory too, and is no snapshot.
    w = world("forms")
    w.edit("briefs/dsp-008.json", lambda d: d["inputs"].update({"architecture": str(w.run / "threats.md")}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope", (result.code, result.out)
    assert "architecture.md" in result.error["message"]
    w = world("forms")   # the control: the snapshot itself passes
    assert w.check().code == 0


def test_the_envelope_names_an_inventory_component_that_has_no_dispatch_row_s1p_a120(world):
    # The reverse of "a row names a component that is not in the inventory": a dropped row plans no agent for its component, so P-11 would pass it.
    w = world("forms")
    dropped = json.loads((w.build / "phase1" / "inventory.json").read_text(encoding="utf-8"))["components"][0]["name"]
    w.edit("phase1/dispatch.json", lambda d: d.update({"rows": [r for r in d["rows"] if r["component"].casefold() != dropped.casefold()]}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope", (result.code, result.out)
    assert "no dispatch row" in result.error["message"]


def test_the_envelope_names_a_scope_component_that_is_not_in_the_inventory_and_a_missing_table_or_map(world):
    w = world("forms")
    w.edit("records/dsp-009.json", lambda d: d["scope"].update({"components": d["scope"]["components"] + ["ghost-service"]}))
    assert w.check().error["code"] == "envelope"
    for name in ("idmap.json", "phase1/dispatch.json", "phase1/inventory.json"):
        w = world("forms")
        (w.build / name).unlink()
        result = w.check()
        assert result.code == 4 and result.error["code"] == "envelope" and name.split("/")[-1] in result.error["message"]


def test_a_symbolic_link_in_place_of_the_records_directory_fails_the_envelope(world):
    w = world("forms")
    real = w.build / "real-records"
    (w.build / "records").rename(real)
    (w.build / "records").symlink_to(real)
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "symbolic link" in result.error["message"]


def test_a_supersession_that_disagrees_in_either_direction_fails_the_lineage(world):
    w = world("truncation")
    w.edit("records/dsp-007.json", lambda d: d.update({"superseded_by": [x for x in d["superseded_by"] if x != "dsp-018"]}))   # dsp-018 still names its parent
    result = w.check()
    assert result.code == 4 and result.error["code"] == "lineage" and "dsp-007" in result.error["message"]
    w = world("truncation")
    w.edit("records/dsp-018.json", lambda d: d.update({"supersedes": "dsp-009"}))   # another parent, which doesn't list it
    assert w.check().error["code"] == "lineage"


def test_a_replacement_set_that_is_neither_a_split_nor_a_repeat_fails_the_lineage(world):
    w = world("truncation")
    # dsp-007 has four components, so its replacements must be one for each; two replacements of two components each is neither a split nor a repeat.
    w.edit("records/dsp-017.json", lambda d: d["scope"].update({"components": d["scope"]["components"] + ["audit-ledger"]}))
    w.edit("briefs/dsp-017.json", lambda d: d.update({"targets": d["targets"] + ["audit-ledger"], "baseline_focus": None}))
    assert w.check().error["code"] == "lineage"


def test_a_lineage_that_passes_three_attempts_fails(world):
    w = world("truncation")
    for place in ("records", "briefs"):   # a fourth attempt, cloned from dsp-023 (the third)
        document = json.loads((w.build / place / "dsp-023.json").read_text(encoding="utf-8"))
        document["dispatch_id"] = "dsp-025"
        if place == "records":
            brief = str(w.build / "briefs" / "dsp-025.json")
            document.update({"brief": brief, "prompt": tp.FIXED_PROMPT % brief, "supersedes": "dsp-023"})
        (w.build / place / "dsp-025.json").write_text(json.dumps(document), encoding="utf-8")
    w.edit("records/dsp-023.json", lambda d: d.update({"status": "superseded", "end_marker": False, "reason": "no_end_marker", "superseded_by": ["dsp-025"],
                                                      "count": 0, "local_ids": []}))
    w.edit("idmap.json", lambda d: d["records"].update({"dsp-025": d["records"].pop("dsp-023")}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "lineage" and "dsp-023" in result.error["message"]


def test_a_lineage_that_ends_unrecovered_fails_completeness_and_names_the_record(world):
    w = world("truncation")
    w.edit("records/dsp-023.json", lambda d: d.update({"status": "unrecovered", "end_marker": False, "reason": "no_end_marker", "count": 0, "local_ids": []}))
    w.edit("idmap.json", lambda d: d["records"].pop("dsp-023"))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "completeness"
    assert "dsp-007" in result.error["message"] or "dsp-023" in result.error["message"]
    assert result.handoff["batches"]["exhausted"] == 1


def test_a_replacement_that_names_another_parent_fails_the_lineage(world):
    w = world("truncation")
    w.edit("records/dsp-016.json", lambda d: d.update({"status": "complete", "end_marker": True, "reason": None, "superseded_by": []}))   # dsp-023 repeats it too
    w.edit("records/dsp-023.json", lambda d: d.update({"supersedes": "dsp-007"}))
    result = w.check()
    assert result.code == 4 and result.error["code"] == "lineage"


def test_a_run_with_no_complete_record_fails(world):
    w = world("forms")
    for path in (w.build / "records").glob("*.json"):
        document = json.loads(path.read_text(encoding="utf-8"))
        document.update({"status": "unrecovered", "end_marker": False, "reason": "no_end_marker", "count": 0, "local_ids": []})
        path.write_text(json.dumps(document), encoding="utf-8")
    w.edit("idmap.json", lambda d: d["records"].clear())
    assert w.check().code == 4


def test_an_error_names_the_first_20_ids_then_a_count(world):
    w = world("truncation")
    w.edit("idmap.json", lambda d: [d["records"].update({key: []}) for key in list(d["records"])])   # no disposition anywhere
    for path in (w.build / "records").glob("*.json"):
        document = json.loads(path.read_text(encoding="utf-8"))
        document.update({"count": 0, "local_ids": []})
        path.write_text(json.dumps(document), encoding="utf-8")
    result = w.check()
    assert result.code == 4 and result.error["code"] == "provenance"
    assert len(result.error["finding_ids"]) == 20 and "41 involved" in result.error["message"] and "and 21 more" in result.error["message"]
    assert "the ID map breaks only-in-open (41 involved" in result.error["message"]
    order = [tp.finding_sort_key(i) for i in result.error["finding_ids"]]
    assert order == sorted(order)
    assert "re-run /tachi.threat-model" in result.err and "TACHI THREAT-MODEL PROVENANCE FAILED" in result.err


# =============================================================================
# 3b. The ID map's rules after the join, as the planner applies them (contracts/idmap-check.md §2 and §5)
# =============================================================================

def _no_list(dsp):
    return lambda w: w.edit("idmap.json", lambda d: d["records"].pop(dsp))


def _give(dsp, *entries):
    return lambda w: w.give(dsp, *entries)


def _each(*changes):
    return lambda w: [change(w) for change in changes]


# (scenario, the change, the rules broken in §2's order, the dispatches and the findings that the message lists, finding_ids)
ID_MAP_CASES = {
    "not-plain": ("forms", _give("dsp-003", "=S-01"), ["not-plain"], ["dsp-003"], [], ["S-1"]),
    "missing-list": ("forms", _no_list("dsp-003"), ["missing-list"], ["dsp-003"], [], []),
    "extra-list": ("truncation", lambda w: w.edit("idmap.json", lambda d: d["records"].update({"dsp-007": ["S-99"]})),   # a superseded record
                   ["extra-list"], ["dsp-007"], [], []),
    "list-length": ("forms", lambda w: w.edit("records/dsp-001.json", lambda d: d.update({"count": 2, "local_ids": ["S-1", "S-2"]})),
                    ["list-length"], ["dsp-001"], [], []),
    "repeated-id": ("forms", _give("dsp-001", "S-5", "S-5"), ["repeated-id"], ["dsp-001"], [], ["S-5"]),
    "carried-id": ("forms", _give("dsp-001", "S-5", "S-1"), ["carried-id"], ["dsp-001"], [], ["S-1"]),
    "missing-from-open, from the map": ("forms", _give("dsp-003", "R-9"), ["missing-from-open"], ["dsp-003"], [], ["R-9"]),
    "missing-from-open, carried": ("forms", lambda w: w.pin(outcomes={"R-9": {"outcome": "unchanged", "component": "worker-2"}}),
                                   ["missing-from-open"], [], ["R-9"], ["R-9"]),
    "only-in-open": ("forms", _give("dsp-001"), ["only-in-open"], [], ["S-5"], ["S-5"]),
    "a list and a finding": ("forms", _each(_no_list("dsp-003"), _give("dsp-001")), ["missing-list", "only-in-open"], ["dsp-003"], ["S-5"], ["S-5"]),
    "the IDs in S-2 order": ("forms", _each(_give("dsp-001", "S-5", "S-5"), _give("dsp-002", "T-4", "S-1")),
                             ["repeated-id", "carried-id"], ["dsp-001", "dsp-002"], [], ["S-1", "S-5"]),
}


@pytest.mark.parametrize("case", list(ID_MAP_CASES))
def test_each_rule_of_the_id_map_is_refused_after_the_join(world, case):
    scenario, change, rules, dispatches, findings, finding_ids = ID_MAP_CASES[case]
    w = world(scenario)
    change(w)
    result = w.check()
    assert result.code == 4 and result.error["code"] == "provenance", result.err
    message = result.error["message"]
    head = "the ID map breaks %s (" % ", ".join(rules)
    lists = ["%d involved: %s" % (len(found), ", ".join(found)) for found in (dispatches, findings) if found]
    assert head in message, message
    if len(lists) == 1:
        assert message.endswith("%s%s)" % (head, lists[0])), message
    else:
        assert -1 < message.find(lists[0]) < message.find(lists[1]), message
    assert result.error["finding_ids"] == finding_ids
    assert result.handoff["status"] == "fail" and result.handoff["error"]["remedy"] == result.error["remedy"]


def test_the_id_maps_refusal_lists_dispatches_in_numeric_order(world):
    w = world("forms")
    w.edit("idmap.json", lambda d: d["records"].update({"dsp-1000": [], "dsp-999": []}))
    assert "(2 involved: dsp-999, dsp-1000)" in w.check().error["message"]


@pytest.mark.parametrize("damage", [lambda path: path.unlink(), lambda path: path.write_text("{}", encoding="utf-8")], ids=["map-missing", "map-invalid"])
def test_a_missing_or_invalid_id_map_stays_an_envelope_error(world, damage):
    w = world("forms")
    damage(w.build / "idmap.json")
    result = w.check()
    assert result.code == 4 and result.error["code"] == "envelope" and "idmap.json" in result.error["message"]


# =============================================================================
# 4. Coverage-gap records: the four reasons (S1P-A31, S1P-A103)
# =============================================================================

@pytest.mark.parametrize("reason", REASONS)
def test_an_unrecovered_coverage_gap_record_warns_with_its_reason_and_exits_5(world, reason):
    w = world("forms")
    w.add_gap_record("dsp-015", reason)
    result = w.check()
    assert result.code == 5 and result.error is None
    assert result.codes == ["coverage-gap:unrecovered:%s" % reason]
    assert "dsp-015" in result.printed["warnings"][0]["detail"]
    document = result.handoff
    tp.validate_check_handoff(document)
    assert document["batches"] == w.expected["provenance"]["batches"], "coverage-gap records stay out of batches"


def test_a_complete_coverage_gap_record_is_live_and_needs_its_map_key(world):
    w = world("forms")
    w.add_gap_record("dsp-015", None, status="complete")
    assert "the ID map breaks missing-list" in w.check().error["message"]
    w.edit("idmap.json", lambda d: d["records"].update({"dsp-015": []}))
    result = w.check()
    assert result.code == 0 and result.printed["batches"] == w.expected["provenance"]["batches"]


# =============================================================================
# 5. FR-E.19: reissued IDs (ruling B)
# =============================================================================

def test_reissued_ids_are_the_oracles_on_a_baseline_with_a_mark(world):
    w = world("reissue-mark")
    result = w.check()
    flagged = w.expected["provenance"]["check"]["reissued"]
    assert result.code == 5 and flagged == ["S-5", "T-4", "I-5"]
    detail = result.printed["warnings"][0]["detail"]
    assert all(i in detail for i in flagged) and result.printed["counts"]["reused-id"] == 3
    assert result.codes == ["id:reissued"] and result.handoff["status"] == "warn"


def test_the_first_pr2_run_on_a_baseline_with_no_mark_seeds_the_floor_from_the_live_ids_and_section_4c(world, chk):
    w = world("reissue-no-mark")
    text = w.baseline.read_text(encoding="utf-8")
    assert not chk._mark_lines(text), "the baseline has no mark line"
    baseline = chk.Baseline(text, "baseline")
    reference = __import__("tachi_parsers").parse_reference_set(text, "baseline")
    live = {tp.canonical_finding_id(r["id"]) for r in reference["open"] + reference["resolved"]}
    assert baseline.used == live and not baseline.marked
    assert baseline.floor["S"] == 6 and baseline.floor["T"] == 4, "S-6 and T-4 come from Section 4c's resolved IDs"
    result = w.check()
    assert result.code == 5 and result.printed["counts"]["reused-id"] == 1 and "S-6" in result.printed["warnings"][0]["detail"]
    assert "T-5" not in result.printed["warnings"][0]["detail"], "T-5 sits above the seeded mark"


def test_the_check_reads_the_baselines_mark_and_never_this_runs(world):
    w = world("reissue-mark")
    run = w.run / "threats.md"
    text = run.read_text(encoding="utf-8")
    run.write_text(text.replace("\n## 1.", "\n**ID high-water mark**: `S-99, T-99, I-99`\n\n## 1.", 1), encoding="utf-8")
    assert "S-99" in run.read_text(encoding="utf-8")
    assert w.check().printed["counts"]["reused-id"] == 3


def test_a_mark_line_in_a_code_fence_or_twice_reads_as_absent(chk):
    mark = "**ID high-water mark**: `S-4, T-2`"
    plain = "---\nx: 1\n---\n\n%s\n\n## 1. A\n" % mark
    assert chk._mark_lines(plain) == [mark]
    fenced = "---\nx: 1\n---\n\n```\n%s\n```\n\n## 1. A\n" % mark
    assert chk._mark_lines(fenced) == []
    assert len(chk._mark_lines("%s\n%s\n\n## 1. A\n" % (mark, mark))) == 2   # two lines: the caller reads none
    assert chk._mark_lines("## 1. A\n%s\n" % mark) == [], "a mark after the first heading is no mark"
    assert chk._read_mark(mark) == {"S": 4, "T": 2}
    assert chk._read_mark("**ID high-water mark**: `S-4, S-5`") is None and chk._read_mark("**ID high-water mark**: S-4") is None
    assert chk._read_mark("**ID high-water mark**: `AGP-01`") == {"AGP": 1}


def test_the_mark_reader_agrees_with_id_marks(chk, stage):
    marks = ["**ID high-water mark**: `S-4, T-2, AGP-01`", "**ID high-water mark**: `S-4, S-5`", "**ID high-water mark**: `S-4,T-2`",
             "**ID high-water mark**: `X-4`", "**ID high-water mark**: ``", "**ID high-water mark**: `LLM-3` trailing"]
    for line in marks:
        assert chk._read_mark(line) == stage._read_mark(line), line
    for text in ("---\nk: 1\n---\n\n%s\n\n## 1. A\n" % marks[0], "%s\n\n## 1. A\n" % marks[0], "```\n%s\n```\n## 1. A\n" % marks[0]):
        spans, _ = stage._mark_scan(text)
        assert [text[a:b].rstrip("\n") for a, b in spans] == chk._mark_lines(text)


def test_only_new_findings_are_flagged_and_a_stateless_run_flags_none(world):
    w = world("reissue-mark")
    assert w.check(baseline=False).printed["counts"]["reused-id"] == 0   # no baseline, no reissue to see (and no carried findings: it fails elsewhere)
    result = world("forms").check()
    assert result.printed["counts"]["reused-id"] == 0 and result.codes == []


# =============================================================================
# 6. FR-E.10: Section 6
# =============================================================================

def mismatches(result):
    return [w["detail"] for w in result.printed["warnings"] if w["code"] == "section6:mismatch"]


def test_a_section_6_that_agrees_with_the_reference_set_passes(world):
    result = world("forms").check()
    assert result.code == 0 and mismatches(result) == []


@pytest.mark.parametrize("old,new,needles", [
    ("| High | 6 (10 raw) | 18.2% |", "| High | 7 (10 raw) | 18.2% |", ("High", "Count")),
    ("| Medium | 11 (14 raw) | 33.3% |", "| Medium | 11 | 33.3% |", ("Medium", "Count")),
    ("| Medium | 11 (14 raw) | 33.3% |", "| Medium | 11 (15 raw) | 33.3% |", ("Medium", "Count")),
    ("| Critical | 7 | 21.2% |", "| Critical | 7 | 22.0% |", ("Critical", "Percentage")),
    ("| **Total** | **33 (42 raw)** | **100%** |", "| **Total** | **34 (42 raw)** | **100%** |", ("Total", "Count")),
    ("| **Total** | **33 (42 raw)** | **100%** |", "| **Total** | **33 (42 raw)** | **99%** |", ("Total", "Percentage")),
    ("| L3 — Agent Framework | 21 | Critical |", "| L3 — Agent Framework | 20 | Critical |", ("L3", "Finding Count")),
    ("| L2 — Data Operations | 3 | Critical |", "| L2 — Data Operations | 3 | High |", ("L2", "Highest Severity")),
    ("| L1 — Foundation Model | 1 | High |", "| L1 — Foundation Model | 1 | Analyzed — no findings this scan |", ("L1", "Highest Severity")),
    ("| L7 — Agent Ecosystem | 0 | Analyzed — no findings this scan |", "| L7 — Agent Ecosystem | 0 | High |", ("L7", "Highest Severity")),
    ("| L4 — Deployment Infrastructure | 4 | Critical |\n", "", ("L4", "row")),
], ids=["level-count", "raw-parenthetical-missing", "raw-count-wrong", "level-percentage", "total-count", "total-percentage", "layer-count",
        "layer-severity", "findings-row-with-a-clean-token", "zero-row-with-a-severity", "layer-row-missing"])
def test_each_disagreeing_cell_is_one_section_6_mismatch(world, old, new, needles):
    w = world("forms")
    w.replace(old, new)
    result = w.check()
    found = mismatches(result)
    assert result.code == 5 and len(found) == 1, found
    assert all(n in found[0] for n in needles) and "reference set gives" in found[0]
    document = result.handoff
    tp.validate_check_handoff(document)
    assert [x["code"] for x in document["warnings"]] == ["section6:mismatch"]


def test_two_disagreeing_cells_are_two_mismatches_and_both_forms_of_rounding_pass(world):
    w = world("forms")
    w.replace("| High | 6 (10 raw) | 18.2% |", "| High | 5 (10 raw) | 18.2% |")
    w.replace("| Low | 8 (10 raw) | 24.3% |", "| Low | 8 (10 raw) | 24.2% |")   # plain rounding, where largest remainder gave 24.3: accepted
    w.replace("| L3 — Agent Framework | 21 | Critical |", "| L3 — Agent Framework | 22 | Critical |")
    found = mismatches(w.check())
    assert len(found) == 2 and any("High" in f for f in found) and any("L3" in f for f in found)


def test_a_zero_finding_layers_token_is_read_by_the_helper_and_either_token_passes(world):
    w = world("forms")
    w.replace("| L5 — Evaluation and Observability | 0 | Not applicable — no components map to this layer |",
              "| L5 — Evaluation and Observability | 0 | Analyzed — no findings this scan |")
    assert mismatches(w.check()) == [], "applicability is the orchestrator's: the check never re-derives it"


def test_a_missing_risk_table_is_one_mismatch(world):
    w = world("forms")
    text = (w.run / "threats.md").read_text(encoding="utf-8")
    start = text.index("| Risk Level | Count | Percentage |")
    end = text.index("---", start)
    (w.run / "threats.md").write_text(text[:start] + text[end:], encoding="utf-8")
    result = w.check()
    assert result.code == 5 and any("risk table" in m and "missing" in m for m in mismatches(result))


def test_the_unclassified_row_is_needed_when_a_finding_has_no_layer(world):
    w = world("forms")
    w.replace("| L1 — Foundation Model | 1 | High |", "| L1 — Foundation Model | 1 | High |\n| Unclassified | 3 | High |")
    found = mismatches(w.check())
    assert len(found) == 1 and "Unclassified" in found[0]


def relayer_s1(w, layer):
    """The ``truncation`` run's S-1, a Low finding on edge-gateway (an L4 component), with both of its own rows' layer cells set to ``layer``."""
    w.replace("| S-1 | NEW | edge-gateway | L4 — Deployment Infrastructure |", "| S-1 | NEW | edge-gateway | %s |" % layer)
    w.replace("| S-1 | NEW | Spoofing | — | edge-gateway | L4 — Deployment Infrastructure |", "| S-1 | NEW | Spoofing | — | edge-gateway | %s |" % layer)


def drop_layer_column(w):
    """A ``threats.md`` from before Section 1 had the column (pr2 §6, ruling 13): its findings keep their own rows' layers."""
    path = w.run / "threats.md"
    head, rest = path.read_text(encoding="utf-8").split("### Components\n", 1)
    table, tail = rest.split("\n### ", 1)
    assert "| MAESTRO Layer |" in table
    rows = [line.split("|") for line in table.split("\n")]
    table = "\n".join("|".join(cells[:3] + cells[4:] if len(cells) > 4 else cells) for cells in rows)
    path.write_text(head + "### Components\n" + table + "\n### " + tail, encoding="utf-8")


def blank_layer_column(w):
    """Section 1 keeps its MAESTRO Layer column, with no layer in any row."""
    path = w.run / "threats.md"
    head, rest = path.read_text(encoding="utf-8").split("### Components\n", 1)
    table, tail = rest.split("\n### ", 1)
    table, blanked = re.subn(r"(?m)^(\|[^|]*\|[^|]*\|) L[1-7][^|]*\|", r"\1  |", table)
    assert blanked
    path.write_text(head + "### Components\n" + table + "\n### " + tail, encoding="utf-8")


def test_an_empty_layer_column_and_no_layer_column_are_read_differently(world):
    w = world("forms")
    drop_layer_column(w)   # no column: each finding's own rows hold its layer, and Section 6 agrees with them
    result = w.check()
    assert result.code == 0 and mismatches(result) == [], (result.code, mismatches(result))


def test_a_column_with_no_layer_in_it_leaves_every_finding_unclassified(world):
    w = world("forms")
    blank_layer_column(w)   # the column is there, so the findings' own cells aren't read, for a correlation group neither
    found = mismatches(w.check())
    assert any("Unclassified" in f for f in found) and any("L3" in f and "'21'" in f and "gives '0'" in f for f in found), found


def test_a_file_with_no_section_1_column_counts_a_finding_whose_cells_say_unclassified_there_s1p_a119(world):
    # ADR-050 D2's chain falls back to the component's layer only when no cell holds a value; `Unclassified` is a value (a cell the contract allows).
    w = world("truncation")
    drop_layer_column(w)
    relayer_s1(w, "Unclassified")
    w.replace("| L4 — Deployment Infrastructure | 4 | Critical |", "| L4 — Deployment Infrastructure | 3 | Critical |\n| Unclassified | 1 | Low |")
    result = w.check()
    assert result.code == 0 and mismatches(result) == [], (result.code, mismatches(result))


def test_a_section_6_that_keeps_an_unclassified_finding_in_its_components_layer_is_a_mismatch_s1p_a119(world):
    w = world("truncation")
    drop_layer_column(w)
    relayer_s1(w, "Unclassified")
    result = w.check()   # Section 6 still counts S-1 at L4 and has no Unclassified row
    found = mismatches(result)
    assert result.code == 5 and found, (result.code, result.out)
    assert any("Unclassified" in f for f in found) and any("L4" in f for f in found), found


@pytest.mark.parametrize("cells", ["L2 — Data Operations", "Unclassified"])
def test_section_6_counts_a_finding_in_its_components_section_1_layer_not_its_own_rows(world, cells):
    w = world("truncation")   # its inventory is /2, which holds no layer: Section 1 of threats.md is the one source (pr2 §6)
    inventory = json.loads((w.build / "phase1" / "inventory.json").read_text(encoding="utf-8"))
    assert inventory["schema"] == "tachi.phase1-inventory/2" and not any("maestro_layer" in c for c in inventory["components"])
    relayer_s1(w, cells)
    result = w.check()
    assert result.code == 0 and mismatches(result) == [], (result.code, mismatches(result))


@pytest.mark.parametrize("cell,row", [("L2 — Data Operations", "L2"), ("", "Unclassified")], ids=["another-layer", "no-entry"])
def test_a_component_layer_that_section_6_does_not_follow_is_a_mismatch(world, cell, row):
    w = world("truncation")   # the findings' own rows still say L4, and Section 6 agrees with them, not with Section 1
    w.replace("| edge-gateway | Process | L4 — Deployment Infrastructure |", "| edge-gateway | Process | %s |" % cell)
    result = w.check()
    found = mismatches(result)
    assert result.code == 5 and any(row in f for f in found) and any("L4" in f for f in found), (result.code, found)


def test_a_correlation_group_counts_once_at_its_group_risk_level(world):
    w = world("forms")
    w.replace("| CG-3 | E-3, AG-2 | planner-agent |", "| CG-3 | E-3, AG-2 | planner-agent |")   # the group stays; its risk level is the cell that Section 6 reads
    text = (w.run / "threats.md").read_text(encoding="utf-8")
    cg = re.search(r"\| CG-3 \|.*\| (Critical) \|", text)
    assert cg, "CG-3 is a Critical group"
    w.replace(cg.group(0), cg.group(0)[:-len("Critical |")] + "High |")
    assert len(mismatches(w.check())) >= 1, "a lower group level moves a count"


def test_a_finding_that_two_groups_list_warns_once_and_changes_no_count(world):
    w = world("forms")
    w.replace("| CG-2 | R-1, E-2, AG-1 |", "| CG-2 | R-1, E-2, AG-1, I-1 |")   # I-1 is CG-1's: the first group claims it
    result = w.check()
    assert result.code == 5 and result.codes == ["correlation-member-repeated"]
    detail = result.printed["warnings"][0]["detail"]
    assert "I-1" in detail and detail.startswith("1 finding")


# =============================================================================
# The likelihood counts and the calibration advisory (FR-11; pr2 §8)
# =============================================================================

LIKELIHOODS = ("HIGH", "MEDIUM", "LOW")


def rate(w, level_of):
    """Set every open finding's Likelihood cell, in the eight category tables, to ``level_of(finding ID, its oracle status)``."""
    findings, rated, column = w.expected["provenance"]["findings"], [], None
    path = w.run / "threats.md"
    lines = path.read_text(encoding="utf-8").split("\n")
    for index, line in enumerate(lines):
        cells = line.split("|")
        if " Likelihood " in cells:
            column = cells.index(" Likelihood ")
        elif not line.startswith("|"):
            column = None
        elif column is not None and cells[1].strip() in findings:
            finding = cells[1].strip()
            cells[column] = " %s " % level_of(finding, findings[finding]["status"])
            lines[index] = "|".join(cells)
            rated.append(finding)
    assert sorted(rated) == sorted(findings), "every open finding has one category-table row"
    path.write_text("\n".join(lines), encoding="utf-8")


def likelihood_counts(w, level_of):
    """What the six counts must be: by the oracle's statuses, without ``AGP-``, with no baseline's cell and no resolved finding."""
    counts = {"likelihood_%s_%s" % (group, level.lower()): 0 for group in ("new", "carried") for level in LIKELIHOODS}
    for finding, item in w.expected["provenance"]["findings"].items():
        if not finding.startswith("AGP-"):
            counts["likelihood_%s_%s" % ("new" if item["status"] == "NEW" else "carried", level_of(finding, item["status"]).lower())] += 1
    return counts


UNCHANGED_NOTE = ("The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from "
                  "a fresh reading, and many may repeat carried findings.")
CHANGED = {"state": "changed", "changed_lines": [3], "unnamed_lines": []}   # a world's facts that give no architecture:unchanged note


def skewed(finding, status):
    return "HIGH" if status == "NEW" else "LOW"


def test_the_six_counts_are_the_new_and_carried_likelihoods_without_agp(world):
    def mixed(finding, status):
        return "HIGH" if finding.startswith("AGP-") else LIKELIHOODS[int(finding.split("-")[1]) % 3]

    w = world("forms")
    rate(w, mixed)
    result = w.check()
    wanted = likelihood_counts(w, mixed)
    assert sum(wanted.values()) == 41 and {s for s in (i["status"] for i in w.expected["provenance"]["findings"].values())} == {"NEW", "UNCHANGED", "UPDATED"}
    assert {name: result.printed["counts"][name] for name in wanted} == wanted
    assert {name: result.handoff["counts"][name] for name in wanted} == wanted


def test_a_skewed_baseline_run_gives_the_advisory_and_changes_no_rating_status_or_exit_code(world, chk, monkeypatch):
    monkeypatch.setattr(chk, "CALIBRATION_MIN_FINDINGS", 5)   # the world has 8 NEW findings; test_likelihood_rubric.py holds the real minimum
    w = world("forms")
    rate(w, skewed)
    before = (w.run / "threats.md").read_bytes()
    result = w.check()
    assert result.code == 0 and result.printed["status"] == "pass" and result.printed["warnings"] == [], result.err
    advisories = result.printed["advisories"]
    assert [a["code"] for a in advisories] == ["likelihood-calibration", "architecture:unchanged"]
    detail = advisories[0]["detail"]
    assert detail.startswith("8 of 8 new findings are rated HIGH for likelihood (100.0%), against 0 of 33 carried findings (0.0%).")
    assert "The difference may be legitimate" in detail
    assert "Older ratings may also predate the rubric in .claude/skills/tachi-shared/references/severity-bands-shared.md." in detail
    assert "No rating was changed. To check, compare" in detail
    assert "NOTE likelihood-calibration: %s\n" % detail in result.err and "WARNING" not in result.err
    assert result.handoff["advisories"] == advisories and result.handoff["status"] == "pass"
    tp.validate_check_handoff(result.handoff)
    assert (w.run / "threats.md").read_bytes() == before


def test_an_advisory_beside_a_warning_leaves_the_warnings_status_and_exit_code(world, chk, monkeypatch):
    monkeypatch.setattr(chk, "CALIBRATION_MIN_FINDINGS", 5)
    w = world("forms")
    rate(w, skewed)
    w.replace("| High | 6 (10 raw) | 18.2% |", "| High | 7 (10 raw) | 18.2% |")
    result = w.check()
    assert result.code == 5 and result.printed["status"] == "warn" and result.codes == ["section6:mismatch"]
    assert [a["code"] for a in result.printed["advisories"]] == ["likelihood-calibration", "architecture:unchanged"]


def test_a_run_whose_new_group_is_under_the_minimum_gives_no_advisory_and_no_key(world):
    w = world("forms")
    rate(w, skewed)
    w.pin(facts=CHANGED)
    result = w.check()
    assert result.code == 0 and result.printed["advisories"] == [] and "advisories" not in result.handoff and "NOTE" not in result.err


def test_a_run_with_no_baseline_counts_new_findings_only_and_is_not_evaluated(world, chk, monkeypatch):
    monkeypatch.setattr(chk, "CALIBRATION_MIN_FINDINGS", 0)   # with no floor, only the baseline's absence can keep the advisory quiet
    monkeypatch.setattr(chk, "CALIBRATION_GAP_POINTS", 0)
    w = world("truncation")
    assert w.baseline is None
    rate(w, skewed)
    result = w.check()
    wanted = likelihood_counts(w, skewed)
    assert wanted["likelihood_new_high"] > 0 and not any(wanted[name] for name in wanted if "carried" in name)
    assert result.code == 0 and {name: result.printed["counts"][name] for name in wanted} == wanted
    assert result.printed["advisories"] == [] and "advisories" not in result.handoff


# =============================================================================
# 7. Exit 2: nothing is written
# =============================================================================

def test_exit_2_for_each_usage_or_guard_failure_and_nothing_is_written(world, chk, tmp_path):
    w = world("forms")
    before = tree(w.run)
    cases = [
        ["--run-dir", tmp_path / "no-such-directory", "--plan", w.plan, "--no-baseline"],
        ["--run-dir", w.run, "--plan", "../escape", "--no-baseline"],
        ["--run-dir", w.run, "--plan", "20261125T120000Z-aaaaaaaaaaaa", "--no-baseline"],        # no such plan directory
        ["--run-dir", w.run, "--plan", w.plan, "--baseline", tmp_path / "no-baseline.md"],
    ]
    for argv in cases:
        code, out, err = call(chk, argv)
        assert code == 2 and out == "" and "TACHI THREAT-MODEL PROVENANCE FAILED" in err, (argv, err)
    assert tree(w.run) == before


@pytest.mark.parametrize("argv", [[], ["--run-dir", "x", "--plan", "y"], ["--run-dir", "x", "--plan", "y", "--baseline", "b", "--no-baseline"]],
                         ids=["no-arguments", "neither-baseline-flag", "both-baseline-flags"])
def test_a_usage_error_is_exit_2(chk, argv):
    with pytest.raises(SystemExit) as stop, contextlib.redirect_stderr(io.StringIO()):
        chk.main(argv)
    assert stop.value.code == 2


@pytest.mark.parametrize("damage", ["missing", "too-large", "not-utf8", "no-section-7", "linked", "forbidden"])
def test_threats_md_that_cannot_be_used_is_exit_2(world, damage, monkeypatch):
    w = world("forms")
    path = w.run / "threats.md"
    if damage == "missing":
        path.unlink()
    elif damage == "too-large":
        monkeypatch.setattr(tp, "MAX_AGENT_INPUT_BYTES", 1000)
    elif damage == "not-utf8":
        path.write_bytes(b"\xff\xfe not utf-8")
    elif damage == "no-section-7":
        path.write_text("# a threat model\n\nno findings here\n", encoding="utf-8")
    elif damage == "linked":
        real = w.run / "real.md"
        path.rename(real)
        path.symlink_to(real)
    else:
        w.replace("| I-5 | NEW | Information Disclosure | \u2014 | vector-store-a |", "| I-5 | NEW | Information Disclosure | \u2014 | vector\x1b-store-a |")
    before = tree(w.run)
    result = w.check()
    assert result.code == 2 and result.out == "" and not w.handoff.exists()
    assert tree(w.run) == before


def test_a_baseline_that_cannot_be_read_is_exit_2(world):
    w = world("forms")
    w.baseline.write_text("# nothing here\n", encoding="utf-8")
    result = w.check()
    assert result.code == 2 and "Section 7" in result.err and not w.handoff.exists()


def test_a_baseline_with_a_readable_mark_line_and_a_refused_section_7_is_exit_2_and_writes_no_hand_off(world):
    """S1P-A110: ``id-mark`` needs only the mark, but this check also needs the baseline's open set and the IDs it used (FR-N4.5, FR-E.19),
    so a baseline whose Section 7 the reader refuses is exit 2 even when its mark line reads fine."""
    w = world("reissue-mark")
    text = w.baseline.read_text(encoding="utf-8")
    mark = [line for line in text.splitlines() if line.startswith("**ID high-water mark**")]
    assert len(mark) == 1, "the world's baseline has one mark line"
    w.baseline.write_text("---\nk: 1\n---\n\n%s\n\n# nothing here\n" % mark[0], encoding="utf-8")
    assert w.chk._read_mark(mark[0]), "the mark line itself reads"
    before = tree(w.run)
    result = w.check()
    assert result.code == 2 and result.out == "" and "Section 7" in result.err and not w.handoff.exists()
    assert tree(w.run) == before


def test_a_hand_off_place_that_is_a_link_or_not_a_directory_is_exit_2_before_anything_changes(world, tmp_path):
    w = world("forms")
    checks = w.handoff.parent
    checks.mkdir(parents=True, exist_ok=True)
    checks.rmdir()
    elsewhere = tmp_path / "elsewhere"
    elsewhere.mkdir()
    checks.symlink_to(elsewhere)
    result = w.check()
    assert result.code == 2 and list(elsewhere.iterdir()) == [] and "checks" in result.err
    checks.unlink()
    checks.write_text("a file", encoding="utf-8")
    assert w.check().code == 2
    checks.unlink()
    plan_dir = w.build / "threat-model" / w.plan
    moved = w.build / "threat-model" / "moved"
    plan_dir.rename(moved)
    plan_dir.symlink_to(moved)
    assert w.check().code == 2


def test_checks_is_made_when_the_plan_directory_has_none(world):
    w = world("forms")
    assert not w.handoff.parent.exists() or not list(w.handoff.parent.iterdir())
    assert w.check().code == 0 and w.handoff.is_file()


def test_a_hand_off_that_cannot_be_written_is_exit_2(world, monkeypatch):
    w = world("forms")

    def refuse(path, data, mode_of=None):
        raise OSError(13, "Permission denied")

    monkeypatch.setattr(tp, "atomic_write", refuse)
    result = w.check()
    assert result.code == 2 and "provenance.json could not be written" in result.err


def test_a_defect_is_exit_4_and_writes_no_hand_off(world, chk, monkeypatch):
    w = world("forms")

    def boom(*args, **kwargs):
        raise RuntimeError("synthetic defect")

    monkeypatch.setattr(chk, "planned_set", boom)
    result = w.check()
    assert result.code == 4 and "unexpected error" in result.err and not w.handoff.exists()


def test_a_hand_off_is_replaced_never_written_through_a_link(world, tmp_path):
    w = world("forms")
    w.handoff.parent.mkdir(parents=True, exist_ok=True)
    target = tmp_path / "victim.json"
    target.write_text("untouched", encoding="utf-8")
    w.handoff.symlink_to(target)
    assert w.check().code == 0
    assert target.read_text(encoding="utf-8") == "untouched" and not w.handoff.is_symlink()


# =============================================================================
# 8. What a process alone shows
# =============================================================================

def test_exit_codes_and_the_version_come_from_a_real_interpreter(world, tmp_path):
    w = world("reissue-mark")
    version = subprocess.run([sys.executable, "-I", "-B", str(ENTRY), "--version"], capture_output=True, encoding="utf-8", timeout=SUBPROCESS_TIMEOUT)
    assert version.returncode == 0 and tp.VERSION in (version.stdout + version.stderr)
    argv = [sys.executable, "-I", "-B", str(ENTRY)] + [str(a) for a in w.argv()]
    ran = subprocess.run(argv, capture_output=True, encoding="utf-8", timeout=SUBPROCESS_TIMEOUT)
    assert ran.returncode == 5 and json.loads(ran.stdout)["counts"]["reused-id"] == 3 and "id:reissued" in ran.stderr
    bad = subprocess.run([sys.executable, "-I", "-B", str(ENTRY), "--run-dir", str(tmp_path / "nope"), "--plan", w.plan, "--no-baseline"],
                         capture_output=True, encoding="utf-8", timeout=SUBPROCESS_TIMEOUT)
    assert bad.returncode == 2 and bad.stdout == ""


# =============================================================================
# 9. Feature 488: the AGP- rule and the files at their pinned digests (pr2 §7a item 4, §9)
# =============================================================================

def test_a_new_agp_finding_passes_only_when_agp_json_plans_its_id(world):
    w = world("forms")
    assert w.check().code == 0, "premise: AGP-01 is new, and agp.json plans it"
    refusal = {"status": "refused", "problems": [{"dispatch": None, "position": None, "rule": "only-in-open", "value": "AGP-1"}]}
    for planned in ([], ["AGP-2"]):   # another planned ID is no cover
        assert w.pin(new=planned, accepted=False) == (3, refusal), planned


def test_a_carried_agp_finding_needs_no_planned_id(world):
    w = world("reissue-mark")
    w.pin(new=[])
    assert w.check().error is None


def _append(w, relative, text=" "):
    path = w.build / relative   # an absolute ``relative`` (the baseline) stands as it is
    path.write_text(path.read_text(encoding="utf-8") + text, encoding="utf-8")


def _unpin(name):
    return lambda w: w.edit(w.threats_md_plan, lambda d: d["inputs"].pop(name))


def _repin(relative, content):
    """The file holds ``content`` and the plan holds that file's digest, so only the loader refuses it."""
    def apply(w):
        path = w.build / relative
        path.write_text(content, encoding="utf-8")
        name = {"phase1/agp.json": "agp_plan", "reassess/checked.json": "reassess_checked"}[relative]
        w.edit(w.threats_md_plan, lambda d: d["inputs"][name].update(sha256=tp.file_digest(path), bytes=path.stat().st_size))
    return apply


@pytest.mark.parametrize("fault,named,apply", [
    ("no-pointer", "threats-md/current.json", lambda w: (w.build / "threats-md" / "current.json").unlink()),
    ("no-plan", "plan.json", lambda w: (w.build / w.threats_md_plan).unlink()),
    ("a-bad-pointer", "threats-md/current.json", lambda w: (w.build / "threats-md" / "current.json").write_text("{}", encoding="utf-8")),
    ("agp-changed", "phase1/agp.json", lambda w: _append(w, "phase1/agp.json")),
    ("plan-changed", "reassess/plan.json", lambda w: _append(w, "reassess/plan.json")),
    ("checked-changed", "reassess/checked.json", lambda w: _append(w, "reassess/checked.json")),
    ("checked-missing", "reassess/checked.json", lambda w: (w.build / "reassess" / "checked.json").unlink()),
    ("agp-missing", "phase1/agp.json", lambda w: (w.build / "phase1" / "agp.json").unlink()),
    ("agp-bad", "phase1/agp.json", _repin("phase1/agp.json", "{}")),
    ("checked-bad", "reassess/checked.json", _repin("reassess/checked.json", "{}")),
    ("checked-not-pinned", "reassess/checked.json", _unpin("reassess_checked")),
    ("agp-not-pinned", "phase1/agp.json", _unpin("agp_plan")),
])
def test_a_pinned_file_that_differs_is_missing_or_does_not_load_is_a_provenance_error_and_no_warning(world, fault, named, apply):
    w = world("forms")
    w.pin(unassessed=[("AG-1", "cap")])
    apply(w)
    result = w.check()
    assert result.code == 4 and result.error["code"] == "provenance", "%s: %s" % (fault, result.err)
    assert named in result.error["message"] and result.handoff["status"] == "fail"
    assert not [code for code in result.codes if code.startswith(("reassess:", "arch-change:"))]


def test_a_run_with_no_baseline_reads_agp_json_alone(world):
    w = world("truncation")
    assert not (w.build / "reassess").exists()
    assert w.check().code == 0
    _append(w, "phase1/agp.json")
    assert "phase1/agp.json" in w.check().error["message"]


GONE = {"S-2": {"outcome": "resolved:component-removed", "component": "legacy-batch-1"}}
OTHER_BASELINE = "the baseline is not the one that the re-assessment pass was made over"


def _refused_baseline(result):
    assert result.code == 4 and result.error["code"] == "provenance", result.err
    assert OTHER_BASELINE in result.error["message"] and "the baseline threats.md" in result.error["message"]
    assert result.printed["advisories"] == [] and not [code for code in result.codes if code.startswith(("reassess:", "arch-change:"))]


def test_the_check_refuses_a_baseline_other_than_the_one_the_pass_used(world):
    w = world("forms")
    w.pin(outcomes=GONE, unassessed=[("AG-1", "cap")])
    assert w.check().printed["advisories"], "premise: the pass's own baseline gives the resolved note"
    _append(w, w.baseline, "\n")
    _refused_baseline(w.check())


def test_the_check_refuses_no_baseline_on_a_baseline_run(world):
    w = world("forms")
    w.pin(outcomes=GONE, unassessed=[("AG-1", "cap")])
    _refused_baseline(w.check(baseline=False))

# =============================================================================
# 10. Feature 488: the pass's warnings and trust-label:differs (§9)
# =============================================================================

def warned(result, code):
    return [warning["detail"] for warning in result.printed["warnings"] if warning["code"] == code]


def test_the_unassessed_warning_groups_the_ids_by_reason_and_names_a_route_with_no_usable_verdict(world):
    w = world("forms")
    w.pin(candidates=[("S-1", "spoofing"), ("S-3", "spoofing"), ("T-1", "tampering"), ("T-2", "tampering"), ("AG-1", "agent-autonomy")],
          unassessed=[("S-3", "timed_out"), ("S-1", "timed_out"), ("T-2", "invalid"), ("D-1", "cap"), ("AG-1", "failed"), ("S-4", "invalid")])
    result = w.check()
    assert result.code == 5 and result.printed["status"] == "warn", result.err
    assert warned(result, "reassess:unassessed") == [
        "6 carried findings weren't re-assessed and keep UNCHANGED. Section 8 lists every one. "
        "The spoofing agent gave no usable verdict (the agent timed out, 2 findings). "
        "The agent-autonomy agent gave no usable verdict (the agent failed, 1 finding). "
        "over the limit of 200 findings a run or 40 an agent: D-1; the agent failed: AG-1; the agent timed out: S-1, S-3; "
        "no usable answer or baseline row: S-4, T-2"]
    assert "WARNING reassess:unassessed: 6 carried findings" in result.err


def _failed_routes(world, routes, each):
    """The warning's detail when each of the first ``routes`` routes has ``each`` candidates and gives no usable verdict, and the route names."""
    w = world("forms")
    names = list(tp.REASSESS_ROUTES[:routes])
    candidates = [("S-%d" % (100 + number), route) for number, route in enumerate(route for route in names for _ in range(each))]
    w.pin(candidates=candidates, unassessed=[(found, "failed") for found, _ in candidates])
    return warned(w.check(), "reassess:unassessed")[0], names


def test_three_routes_with_no_usable_verdict_share_one_sentence(world):
    detail, names = _failed_routes(world, 3, 1)
    assert detail == ("3 carried findings weren't re-assessed and keep UNCHANGED. Section 8 lists every one. "
                      "3 agents gave no usable verdict: the %s, %s and %s agents. the agent failed: S-100, S-101, S-102" % tuple(names))


@pytest.mark.parametrize("routes,each", [(5, 40), (14, 14)], ids=["five-routes-of-40", "all-14-routes"])
def test_the_unassessed_warning_names_every_failed_route_within_500_characters(world, routes, each):
    detail, names = _failed_routes(world, routes, each)
    sentence = "%d agents gave no usable verdict: the %s and %s agents. " % (routes, ", ".join(names[:-1]), names[-1])
    assert len(detail) <= 500
    assert detail.startswith("%d carried findings weren't re-assessed and keep UNCHANGED. Section 8 lists every one. %s" % (routes * each, sentence))
    assert detail.endswith(" and %d more" % (routes * each - len(re.findall(r"S-[0-9]+", detail))))


def test_one_unassessed_finding_reads_in_the_singular(world):
    w = world("forms")
    w.pin(candidates=[("S-1", "spoofing"), ("S-3", "spoofing")], unassessed=[("S-3", "invalid")])
    assert warned(w.check(), "reassess:unassessed") == [
        "1 carried finding wasn't re-assessed and keeps UNCHANGED. Section 8 lists every one. no usable answer or baseline row: S-3"]


def test_a_long_unassessed_list_is_cut_at_500_characters_and_counts_the_rest(world):
    w = world("forms")
    ids = ["S-%d" % number for number in range(100, 260)]
    w.pin(unassessed=[(found, "cap") for found in ids])
    detail = warned(w.check(), "reassess:unassessed")[0]
    shown = re.findall(r"S-[0-9]+", detail)
    assert len(detail) <= 500 and len(detail) > 470 and shown == ids[:len(shown)]
    assert detail.endswith(" and %d more" % (160 - len(shown))) and detail.startswith("160 carried findings weren't")


@pytest.mark.parametrize("lines,expected", [
    ([12], "1 changed line of the architecture file names no known component: line 12"),
    ([40, 12, -9], "3 changed lines of the architecture file name no known component: lines 12, 40; baseline line 9"),
])
def test_the_unnamed_lines_are_warned_once_in_the_reasons_form(world, lines, expected):
    w = world("forms")
    w.pin(facts={"state": "changed", "changed_lines": lines, "unnamed_lines": lines})
    result = w.check()
    assert result.code == 5 and warned(result, "arch-change:unnamed-lines") == [expected] and warned(result, "arch-change:not-checked") == []


def test_a_long_list_of_unnamed_lines_is_cut_at_500_characters(world):
    w = world("forms")
    lines = list(range(1000, 1200)) + [-7]
    w.pin(facts={"state": "changed", "changed_lines": lines, "unnamed_lines": lines})
    detail = warned(w.check(), "arch-change:unnamed-lines")[0]
    shown = re.findall(r"\b1[01][0-9][0-9]\b", detail)
    assert len(detail) <= 500 and len(detail) > 480 and detail.endswith(" and %d more" % (201 - len(shown)))


@pytest.mark.parametrize("gone,whose", [(("run",), "this run's copy can't be read"), (("baseline",), "the baseline's copy can't be read"),
                                        (("run", "baseline"), "neither copy can be read")])
def test_a_comparison_that_could_not_be_made_says_whose_copy_it_was(world, monkeypatch, gone, whose):
    w = world("forms")
    w.pin(facts={"state": "unknown", "changed_lines": [], "unnamed_lines": []})
    for name, folder in (("run", w.run), ("baseline", w.baseline.parent)):
        (folder / "architecture.md").write_bytes(b"\xff\xfe" if name in gone else b"# Architecture\n")   # not UTF-8: it can't be compared
    monkeypatch.chdir(w.root)   # as the command runs: the copies are run files below the working directory
    result = w.check()
    assert warned(result, "arch-change:not-checked") == ["the architecture file couldn't be compared (%s), so text changes weren't checked" % whose]
    assert result.code == 5


def set_label(w, zone, label):
    w.edit("phase1/inventory.json", lambda d: next(z for z in d["trust_zones"] if z["name"] == zone).update(trust_level=label))


@pytest.mark.parametrize("scenario", ["forms", "truncation"])
def test_a_trust_label_that_section_2_does_not_show_is_warned_once_for_each_zone(world, scenario):
    w = world(scenario)
    set_label(w, "Data Zone", "Semi-Trusted")
    set_label(w, "Edge DMZ", "Internal, semi-trusted")
    result = w.check()
    assert result.code == 5, result.err
    assert warned(result, "trust-label:differs") == ["zone Edge DMZ: Section 2 says 'Semi-trusted' and the inventory says 'Internal, semi-trusted'",
                                                     "zone Data Zone: Section 2 says 'Trusted' and the inventory says 'Semi-Trusted'"]


def test_a_trust_label_is_compared_by_name_key_and_a_zone_on_one_side_gives_no_warning(world):
    w = world("forms")
    set_label(w, "Data Zone", "  TRUSTED ")
    w.edit("phase1/inventory.json", lambda d: d["trust_zones"].append({"name": "Vault", "trust_level": "Restricted", "components": []}))
    w.replace("| Operations Zone | Trusted |", "| Back Office | Untrusted |")
    result = w.check()
    assert warned(result, "trust-label:differs") == [] and result.code == 0, result.err


def test_the_pass_warnings_follow_the_tables_order(world, monkeypatch):
    w = world("forms")
    w.pin(candidates=[("S-1", "spoofing")], unassessed=[("S-1", "failed")], facts={"state": "changed", "changed_lines": [3], "unnamed_lines": [3]})
    set_label(w, "Data Zone", "Semi-Trusted")
    assert w.check().codes == ["reassess:unassessed", "arch-change:unnamed-lines", "trust-label:differs"]


# =============================================================================
# 11. Feature 488: the notes (§9) — on the advisories channel, with no effect on status or exit code
# =============================================================================

CARRIED_TABLES = """## 3. STRIDE Tables

### 3.1 Spoofing (S)

| ID | Status | Component | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|--------|------------|--------|------------|------------|
| S-1 | NEW | edge-gateway | A threat. | LOW | MEDIUM | Low | A fix. |
| S-3 | NEW | auth-broker | A threat. | MEDIUM | MEDIUM | Medium | A fix. |

## 4. AI Threat Tables

### 4.1 Agentic Threats (AG)

| ID | Status | Component | Threat | OWASP Reference | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|--------|-----------------|------------|--------|------------|------------|
| AG-1 | NEW | intake-agent | A threat. | ASI-01 | HIGH | HIGH | Critical | A fix. |
| AG-2 | NEW | planner-agent | A threat. | ASI-02 | HIGH | HIGH | Critical | A fix. |

"""


def with_tables(w, tables=CARRIED_TABLES):
    w.replace("## 4c. Resolved Findings", tables + "## 4c. Resolved Findings", path=w.baseline)


def updated(component, **fields):
    return {"outcome": "updated", "component": component, "fields": fields, "reason": "It changed."}


def noted(result, code):
    return [entry["detail"] for entry in result.printed["advisories"] if entry["code"] == code]


def test_the_lowered_note_gives_each_value_that_fell_old_and_new_in_finding_id_order(world):
    w = world("forms")
    with_tables(w)
    w.pin(outcomes={"AG-2": updated("planner-agent", impact="MEDIUM"), "AG-1": updated("intake-agent", likelihood="LOW", impact="MEDIUM"),
                    "S-1": updated("edge-gateway", likelihood="HIGH"), "S-3": updated("auth-broker", threat="Said another way.")})
    result = w.check()
    assert result.code == 0 and result.printed["status"] == "pass" and result.printed["warnings"] == [], result.err
    assert noted(result, "reassess:lowered") == [
        "2 findings were rated lower: AG-1 likelihood HIGH to LOW, impact HIGH to MEDIUM, risk Critical to Low; "
        "AG-2 impact HIGH to MEDIUM, risk Critical to High"]
    assert "NOTE reassess:lowered: 2 findings were rated lower" in result.err
    assert result.handoff["advisories"] == result.printed["advisories"]


def test_one_lowered_finding_reads_in_the_singular_and_none_gives_no_note_and_no_key(world):
    w = world("forms")
    with_tables(w)
    w.pin(outcomes={"AG-2": updated("planner-agent", likelihood="MEDIUM")})
    assert noted(w.check(), "reassess:lowered") == ["1 finding was rated lower: AG-2 likelihood HIGH to MEDIUM, risk Critical to High"]
    w.pin(outcomes={"S-1": updated("edge-gateway", likelihood="HIGH")}, facts=CHANGED)
    result = w.check()
    assert result.printed["advisories"] == [] and "advisories" not in result.handoff


def test_the_resolved_note_gives_component_old_level_and_section_4cs_reason(world):
    w = world("forms")
    gone = {"outcome": "resolved:component-removed", "component": "legacy-batch-1"}
    w.pin(outcomes={"I-2": {"outcome": "resolved:component-removed", "component": "report-export-2"}, "S-2": gone,
                    "R-2": {"outcome": "resolved:verdict", "component": "edge-gateway", "reason": "Moved.", "cause": {"lines": [], "note": "moved"}}})
    result = w.check()
    assert result.code == 0 and result.printed["warnings"] == [], result.err
    assert noted(result, "reassess:resolved") == [
        "3 findings were resolved: S-2 (legacy-batch-1, was High): Component 'legacy-batch-1' removed from architecture; "
        "R-2 (edge-gateway, was Low): Threat category no longer applicable to 'edge-gateway' (request logging moved to trace-collector); "
        "I-2 (report-export-2, was Medium): Component 'report-export-2' removed from architecture"]
    assert "NOTE reassess:resolved: 3 findings were resolved" in result.err


def test_the_resolved_note_has_no_stop_before_its_separator(world):
    w = world("forms")
    moved = {"outcome": "resolved:verdict", "component": "edge-gateway", "cause": {"lines": [], "note": "moved"}}
    w.pin(outcomes={"S-9": dict(moved, reason="The route is gone."), "I-6": dict(moved, reason="The store moved. ")})
    assert noted(w.check(), "reassess:resolved") == [
        "2 findings were resolved: S-9 (edge-gateway, was unknown): The route is gone; I-6 (edge-gateway, was unknown): The store moved"]

def _rows_4c(w, ids, reason):
    rows = "".join("| %s | edge-gateway | A threat. | Low | %s |\n" % (found, reason) for found in ids)
    w.replace("| S-2 | legacy-batch-1 |", rows + "| S-2 | legacy-batch-1 |")


@pytest.mark.parametrize("code,where", [("reassess:lowered", "Section 8"), ("reassess:resolved", "Section 4c")])
def test_a_long_note_keeps_whole_entries_within_2000_characters_and_says_where_the_rest_are(world, code, where):
    w = world("forms")
    ids = ["S-%d" % number for number in range(100, 160)]
    if code == "reassess:lowered":
        table = "".join("| %s | NEW | edge-gateway | A threat. | HIGH | HIGH | Critical | A fix. |\n" % found for found in ids)
        with_tables(w, CARRIED_TABLES.replace("| S-1 | NEW |", table + "| S-1 | NEW |"))
        w.pin(outcomes={found: updated("edge-gateway", likelihood="LOW") for found in ids})
    else:
        _rows_4c(w, ids, "The route that this finding was about is gone from the file, so nothing is left to attack.")
        w.pin(outcomes={found: {"outcome": "resolved:component-removed", "component": "edge-gateway"} for found in ids})
    result = w.check()
    detail = noted(result, code)[0]
    shown = re.findall(r"S-[0-9]{3}", detail)
    assert len(detail) <= 2000 and len(detail) > 1850 and shown == ids[:len(shown)]
    assert result.handoff["advisories"] == result.printed["advisories"]
    assert detail.endswith(" and %d more, listed in %s" % (60 - len(shown), where)) and detail.startswith("60 findings were ")


def test_the_notes_follow_the_calibration_advisory_and_a_run_with_no_baseline_has_none(world):
    w = world("truncation")
    assert w.check().printed["advisories"] == []


def test_the_architecture_note_comes_between_the_calibration_advisory_and_the_passes_notes(world, chk, monkeypatch):
    monkeypatch.setattr(chk, "CALIBRATION_MIN_FINDINGS", 5)
    w = world("forms")
    rate(w, skewed)
    with_tables(w)
    w.pin(outcomes={"AG-2": updated("planner-agent", impact="MEDIUM"), "S-2": {"outcome": "resolved:component-removed", "component": "legacy-batch-1"}})
    assert [entry["code"] for entry in w.check().printed["advisories"]] == [
        "likelihood-calibration", "architecture:unchanged", "reassess:lowered", "reassess:resolved"]


# =============================================================================
# 12. The unchanged-architecture note (idmap-check §7; FR-9)
# =============================================================================

def test_an_unchanged_architecture_gives_the_note_and_changes_no_status_or_exit_code(world):
    w = world("forms")
    result = w.check()
    assert result.code == 0 and result.printed["status"] == "pass" and result.printed["warnings"] == [], result.err
    assert result.printed["advisories"] == [{"code": "architecture:unchanged", "detail": UNCHANGED_NOTE}]
    assert "NOTE architecture:unchanged: %s\n" % UNCHANGED_NOTE in result.err
    assert result.handoff["advisories"] == result.printed["advisories"] and result.handoff["status"] == "pass"
    tp.validate_check_handoff(result.handoff)


@pytest.mark.parametrize("facts", [CHANGED, {"state": "unknown", "changed_lines": [], "unnamed_lines": []}], ids=["changed", "unknown"])
def test_a_changed_or_unknown_architecture_gives_no_note(world, facts):
    w = world("forms")
    w.pin(facts=facts)
    assert w.check().printed["advisories"] == []


def test_a_run_whose_only_new_findings_are_agp_gives_no_note(world):
    w = world("forms")
    path = w.run / "threats.md"
    agents = {found for found, item in w.expected["provenance"]["findings"].items() if item["status"] == "NEW" and not found.startswith("AGP-")}
    lines = path.read_text(encoding="utf-8").split("\n")   # the agents' NEW findings leave the file and the map, so the check still passes
    text = "\n".join(line for line in lines if not (line.startswith("|") and line.split("|")[1].strip() in agents))
    path.write_text(text, encoding="utf-8")
    for dsp, entries in json.loads((w.build / "idmap.json").read_text(encoding="utf-8"))["records"].items():
        if entries:
            w.give(dsp)
    w.pin()
    rows = tachi_parsers.parse_reference_set(text, "threats.md")["open"]
    assert [row["id"] for row in rows if row["delta_status"] == "NEW"] == ["AGP-01"], "premise"
    result = w.check()
    assert result.error is None and result.printed["counts"]["rule"] == 1, result.err
    assert result.printed["advisories"] == []


# =============================================================================
# The links (F-511; links §8). ``forms`` is a baseline run with 9 NEW findings, and ``link_step`` leaves what the link step leaves.
# =============================================================================

TAIL = "The findings themselves aren't affected."
NOT_PROPOSED = ("Links were not proposed in this run, so any of the 9 NEW findings may repeat a carried one. Read each beside the carried findings "
                "of its component. " + TAIL)
MISMATCH = "The links in Section 8 don't match the links that were checked, so don't rely on them in this run. " + TAIL
LINK = {"new": "S-5", "may_repeat": "S-4"}
OTHER = {"new": "T-4", "may_repeat": "T-1"}


def link_entry(rule, new):
    return {"batch": "links-001", "rule": rule, "new": new}


def link_codes(result):
    return ([w["code"] for w in result.printed["warnings"] if w["code"].startswith("links:")],
            [n["code"] for n in result.printed["advisories"] if n["code"].startswith("links:")])


def checked_path(w):
    return w.build / "threat-model" / w.plan / "links" / "checked.json"


def report_without_links(w):
    path = w.run / "threats.md"
    path.write_text(tp.without_links(path.read_text(encoding="utf-8")), encoding="utf-8")


def test_links_that_match_what_was_checked_give_no_event(world):
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK, OTHER])
    result = w.check()
    assert link_codes(result) == ([], []) and result.code == w.expected["provenance"]["check"]["exit_code"], result.err


def left_by(w, how):
    """``threats.md`` and ``links/`` as a step that didn't finish leaves them. ``checked.json`` holds events that must not be reported."""
    link_step(w.run, w.plan, links=[LINK], dropped=[link_entry("target", "T-4")], unchecked=["I-5"])
    report_without_links(w)
    if how.startswith("failed"):
        path = w.run / "threats.md"
        text = path.read_text(encoding="utf-8")
        path.write_text(tp.with_links(text, *tp.render_links(tp.link_findings(tachi_parsers, text.encode("utf-8")), 9)), encoding="utf-8")
    if how in ("skipped", "failed-in-none-too"):
        checked_path(w).unlink()
    if how == "failed-and-edited":
        w.replace("any of the 9 NEW", "any of the 999 NEW")
        add_foreign_table(w, "before")


@pytest.mark.parametrize("how", ["skipped", "crashed", "failed", "failed-in-none-too", "failed-and-edited"])
def test_a_link_step_that_left_no_links_gives_not_proposed_alone(world, how):
    w = world("forms")
    left_by(w, how)
    result = w.check()
    assert link_codes(result) == (["links:not-proposed"], []), result.printed
    assert [x["detail"] for x in result.printed["warnings"] if x["code"] == "links:not-proposed"] == [NOT_PROPOSED]
    assert result.code == 5 and result.handoff["status"] == "warn" and result.error is None
    assert "links:not-proposed" in [x["code"] for x in result.handoff["warnings"]]


@pytest.mark.parametrize("damage", ["missing", "not-json", "another-schema", "a-rule-it-does-not-have", "links-is-a-link"])
def test_a_checked_json_that_cannot_be_used_is_a_mismatch_and_never_an_error(world, tmp_path, damage):
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK], unchecked=["I-5"])
    path = checked_path(w)
    if damage == "missing":
        path.unlink()
    elif damage == "not-json":
        path.write_text("{", encoding="utf-8")
    elif damage == "another-schema":
        w.edit(str(path.relative_to(w.build)), lambda d: d.update(schema="tachi.links-plan/1"))
    elif damage == "a-rule-it-does-not-have":
        w.edit(str(path.relative_to(w.build)), lambda d: d.update(dropped=[link_entry("<script>", None)]))
    else:
        moved = tmp_path / "elsewhere"
        path.parent.rename(moved)
        path.parent.symlink_to(moved, target_is_directory=True)
    result = w.check()
    assert link_codes(result) == (["links:mismatch"], []), result.printed
    assert [x["detail"] for x in result.printed["warnings"] if x["code"] == "links:mismatch"] == [MISMATCH]
    assert result.code == 5 and result.handoff["status"] == "warn" and result.error is None


@pytest.mark.parametrize("old, new", [("| S-5 | S-4 |", "| S-5 | S-3 |"), ("### Possible Repeats", "### Possible repeats"),
                                      ("| Spoofing |\n", "| Tampering |\n")], ids=["another-target", "no-longer-the-block", "another-category"])
def test_a_hand_edited_block_is_a_mismatch(world, old, new):
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK])
    w.replace(old, new)
    result = w.check()
    assert link_codes(result) == (["links:mismatch"], []) and result.code == 5 and result.error is None, result.printed


@pytest.mark.parametrize("old, new", [("1 may repeat", "2 may repeat"), ("Of the 9 NEW", "Of the 999 NEW"), ("1 wasn't checked", "2 weren't checked")],
                         ids=["linked", "new", "unchecked"])
def test_an_edited_count_in_the_split_line_is_a_mismatch(world, old, new):
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK], unchecked=["I-5"])
    w.replace(old, new)
    result = w.check()
    assert link_codes(result) == (["links:mismatch"], ["links:unchecked"]) and result.code == 5 and result.error is None, result.printed


FOREIGN = "### Possible Repeats\n\n| NEW finding | May repeat |\n|---|---|\n| S-5 | S-4 |\n"


def add_foreign_table(w, where):
    """A table that isn't the block's form, before or after the Baseline Reference of Section 8, or under a later section."""
    path = w.run / "threats.md"
    text = path.read_text(encoding="utf-8")
    start = text.index("## 8. Delta Summary")
    later = text.find("\n## ", start + 1)
    end = len(text) if later < 0 else later + 1
    if where == "before":
        at = text.index("### Baseline Reference", start)
        text = text[:at] + FOREIGN + "\n" + text[at:]
    elif where == "after":
        text = text[:end] + "\n" + FOREIGN + "\n" + text[end:]
    else:
        text = text + "\n## Appendix\n\n" + FOREIGN
    path.write_text(text, encoding="utf-8")


@pytest.mark.parametrize("where", ["before", "after"])
def test_a_table_in_section_8_that_is_not_the_block_is_a_mismatch_when_no_link_was_checked(world, where):
    w = world("forms")
    add_foreign_table(w, where)
    result = w.check()
    assert link_codes(result) == (["links:mismatch"], []) and result.code == 5 and result.error is None, result.printed


def test_a_second_table_beside_a_valid_block_is_a_mismatch(world):
    """A damaged table that a second run of the step left standing, beside the block that it wrote."""
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK])
    add_foreign_table(w, "after")
    result = w.check()
    assert link_codes(result) == (["links:mismatch"], []) and result.code == 5 and result.error is None, result.printed


def test_the_heading_outside_section_8_is_no_link_event(world):
    w = world("forms")
    add_foreign_table(w, "outside")
    assert link_codes(w.check()) == ([], [])


def test_a_row_that_breaks_a_rule_is_a_mismatch_even_when_checked_json_holds_it(world):
    w = world("forms")
    link_step(w.run, w.plan, links=[{"new": "S-5", "may_repeat": "T-1"}])
    assert link_codes(w.check()) == (["links:mismatch"], [])


def test_dropped_answers_and_unchecked_findings_are_notes_that_change_no_status_or_exit_code(world):
    w = world("forms")
    link_step(w.run, w.plan, links=[LINK], unchecked=["LLM-7", "I-5"],
              dropped=[link_entry("second-link", "T-4"), link_entry("bad-id", None), link_entry("second-link", "S-5")])
    result = w.check()
    assert link_codes(result) == ([], ["links:dropped", "links:unchecked"]), result.printed
    assert noted(result, "links:dropped") == ["3 answers about links broke a rule and were left out: bad-id 1, second-link 2. " + TAIL]
    assert noted(result, "links:unchecked") == [
        "2 of the 9 NEW findings weren't checked for a carried finding that they may repeat: I-5, LLM-7. Read them beside the carried findings "
        "of their component."]
    assert result.code == w.expected["provenance"]["check"]["exit_code"] and result.handoff["status"] == w.expected["provenance"]["check"]["status"]
    assert [n["code"] for n in result.handoff["advisories"]][-2:] == ["links:dropped", "links:unchecked"]


def linked_run(tmp_path, new, **step):
    """A run directory that holds only what ``link_events`` reads: one category table with ``new`` NEW findings and a carried one, and Section 8."""
    rows = ["| S-%d | NEW | API | A threat. |" % number for number in range(1, new + 1)] + ["| S-900 | UNCHANGED | API | A threat. |"]
    text = "\n".join(["### 3.1 Spoofing (S)", "", "| ID | Status | Component | Threat |", "|---|---|---|---|"] + rows + [
        "", "## 8. Delta Summary", "", "### Finding Lifecycle", "", "| Status | Count | Description |", "|---|---|---|", "| **Total** | 1 | All |", "",
        "### Baseline Reference", ""])
    (tmp_path / "threats.md").write_text(text, encoding="utf-8")
    link_step(tmp_path, "20261123T000000Z-aaaaaaaaaaaa", **step)
    return str(tmp_path), "20261123T000000Z-aaaaaaaaaaaa", (tmp_path / "threats.md").read_text(encoding="utf-8")


def test_the_events_of_a_run_with_one_new_finding_read_in_the_singular(chk, tmp_path):
    run_dir, plan, text = linked_run(tmp_path, 1, dropped=[link_entry("source", None)], unchecked=["S-1"])
    warnings, notes = chk.link_events(run_dir, plan, text)
    assert warnings == [] and [n["detail"] for n in notes] == [
        "1 answer about links broke a rule and was left out: source 1. " + TAIL,
        "The one NEW finding wasn't checked for a carried finding that it may repeat: S-1. Read it beside the carried findings of its component."]
    warnings, notes = chk.link_events(run_dir, plan, tp.without_links(text))
    assert notes == [] and [w["detail"] for w in warnings] == [
        "Links were not proposed in this run, so the one NEW finding may repeat a carried one. Read it beside the carried findings of its component. "
        + TAIL]


def test_one_unchecked_finding_of_several_reads_in_the_singular(chk, tmp_path):
    notes = chk.link_events(*linked_run(tmp_path, 3, unchecked=["S-2"]))[1]
    assert [n["detail"] for n in notes] == [
        "1 of the 3 NEW findings wasn't checked for a carried finding that it may repeat: S-2. Read it beside the carried findings of its component."]


def test_a_long_unchecked_list_keeps_whole_ids_within_2000_characters_and_counts_the_rest(chk, tmp_path):
    ids = ["S-%d" % number for number in range(1, 601)]
    detail = chk.link_events(*linked_run(tmp_path, 600, unchecked=list(reversed(ids))))[1][0]["detail"]
    head, _, more = detail.partition(" and ")
    kept = head.partition("may repeat: ")[2].split(", ")
    assert len(detail) <= 2000 and kept == ids[:len(kept)] and more == "%d more" % (600 - len(kept)), detail[-80:]


def test_a_run_with_no_new_finding_or_no_baseline_has_no_link_event(chk, tmp_path, world):
    assert chk.link_events(*linked_run(tmp_path, 0)) == ([], [])
    assert link_codes(world("truncation").check()) == ([], [])
