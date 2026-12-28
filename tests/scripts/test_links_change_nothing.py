"""SC-4: a link changes nothing else (F-511; spec FR-9 and FR-10, ``contracts/links.md`` §9).

Every reader of ``threats.md`` in SC-4's list is run on the fixture runs ``report`` and ``forms``, without links and with them, and must give the
same output. Links are inserted by the shipped code (``link_findings``, ``link_problems``, ``render_links``, ``with_links``) into a temporary copy.
The SARIF alone may differ, in ``may-repeat`` and in the stamp's ``input_digest``. A planted change to a finding's row must show in every reader, so
that no comparison is vacuous. Every script runs in the test process. Standard library and pytest only, and Python 3.9 syntax.
"""
from __future__ import annotations

import collections
import functools
import json
import re
import shutil
import sys
import types
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script
from . import generate_large_arch_fixture as gen
from .test_render_risk_scores import invoke
from .test_runtime_floor_374 import _write_valid_part

REPO_ROOT = Path(__file__).resolve().parents[2]
SCRIPTS_DIR = REPO_ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import tachi_parsers  # noqa: E402
import tachi_parts as tp  # noqa: E402

RUNS = ("report", "forms")
# The states of the split line (links §7) that a written report can be in. "linked" is checked on both runs, and the others on one: the two
# runs' threats.md are the same bytes, and only the files around them differ.
STATES = ("linked", "unchecked", "no-link", "failed")
CASES = [("report", state) for state in STATES] + [("forms", "linked")]
PLAN_DATE = "2026-11-23"
DIGEST = re.compile("[0-9a-f]{64}")
TEMPLATES = ("baseball-card", "system-architecture", "risk-funnel", "maestro-stack", "maestro-heatmap", "executive-architecture")


@functools.lru_cache(maxsize=None)
def script(name):
    """A script of its own for this module, so that nothing stubbed here reaches another module's copy."""
    module = _load_hyphenated_script("%s_for_the_equivalence_tests" % name.replace("-", "_"), name + ".py")
    if name == "extract-report-data":
        module.render_mermaid_to_png = lambda *args, **kwargs: None  # mmdc draws the trees, and reads nothing of threats.md
    return module


def call(name, argv, cwd, codes=(0,)):
    module = script(name)
    if name.startswith("extract-"):  # their ``main()`` reads ``sys.argv``
        def entry(args, main=module.main):
            saved, sys.argv = sys.argv, [name] + args
            try:
                return main()
            finally:
                sys.argv = saved
        module = types.SimpleNamespace(main=entry)
    result = invoke(module, argv, cwd)
    assert result.code in codes, "%s %s exited %s: %s%s" % (name, argv, result.code, result.out, result.err)
    return result


# =============================================================================
# The links, and the planted change
# =============================================================================

def linked_text(text, state="linked"):
    """``text`` with the links of ``state``: each NEW finding takes the first carried finding of its group that the rules allow."""
    findings = tp.link_findings(tachi_parsers, text.encode("utf-8"))
    new = sorted((fid for fid, item in findings.items() if item["status"] == "NEW"), key=tp.finding_sort_key)
    links = []
    for source in new:
        for target in findings:
            valid = tp.link_problems([{"new": source, "may_repeat": target}], findings)[0]
            if valid:
                links.extend(valid)
                break
    assert len(links) > 1 and len(new) > len(links)
    if state == "failed":
        line, block = tp.render_links(findings, len(new), None)
    elif state == "no-link":
        line, block = tp.render_links(findings, len(new), [])
    elif state == "unchecked":
        line, block = tp.render_links(findings, len(new), links[:1], unchecked=len(new) - len(links))
    else:
        line, block = tp.render_links(findings, len(new), links)
    linked = tp.with_links(text, line, block)
    assert linked != text and tp.without_links(linked) == text and (block is None) == (state in ("failed", "no-link"))
    return linked


def planted(text):
    """A linked report with the rows of its first linked NEW finding and of that one's target changed, in their category table and in Section 7."""
    first = tp.links_block(text)[2][0]
    lines, header, done = text.split("\n"), [], collections.Counter()
    for index, line in enumerate(lines):
        cells = line[2:-2].split(" | ") if line.startswith("| ") and line.endswith(" |") else None
        if cells is None:
            continue
        if cells[0] in ("ID", "Finding ID"):
            header = cells
            continue
        if cells[0] in (first["new"], first["may_repeat"]) and "Threat" in header and len(cells) == len(header):
            changes = {"Component": "client-portal", "Threat": "A planted threat.", "Risk Level": "Low", "Likelihood": "LOW", "Impact": "LOW",
                       "Mitigation": "A planted mitigation."}
            lines[index] = "| %s |" % " | ".join(changes.get(name, cell) for name, cell in zip(header, cells))
            done[cells[0]] += 1
    assert sorted(done.values()) == [2, 2], done
    return "\n".join(lines)


# =============================================================================
# The fixture runs, each in a directory that is put back before every reading
# =============================================================================

class World(object):
    def __init__(self, root, run):
        self.run, self.work, self.pristine = run, root / run / "work", root / run / "pristine"
        self.work.mkdir(parents=True)
        gen.materialize(run, str(self.work))  # the paths inside the files name ``work``, so every reading happens there
        forms = gen.pr2r_provenance_files("forms", str(self.work))
        (self.work / "run" / "architecture.md").write_bytes(forms["run/architecture.md"].encode("utf-8"))
        phase1 = self.work / "run" / ".tachi-build" / "phase1"  # Phase 1's inventory, which ``layers`` and the chains read
        phase1.mkdir(parents=True, exist_ok=True)
        (phase1 / "inventory.json").write_bytes(forms["run/tachi-build/phase1/inventory.json"].encode("utf-8"))
        (self.work / "app").mkdir()
        self.text = (self.work / "run" / "threats.md").read_bytes().decode("utf-8")
        shutil.copytree(str(self.work), str(self.pristine))

    def fresh(self, text=None, where="run/threats.md"):
        shutil.rmtree(str(self.work))
        shutil.copytree(str(self.pristine), str(self.work))
        if text is not None:
            (self.work / where).write_bytes(text.encode("utf-8"))
        return self.work


@pytest.fixture(scope="module")
def worlds(tmp_path_factory):
    root = tmp_path_factory.mktemp("links")
    return functools.lru_cache(maxsize=None)(lambda run: World(root, run))


def planned_units(work, name, pointers):
    """The units of a ``tachi-stage.py plan``, in batch order. The plan's digest of the whole file is not among them."""
    out = work / "run"
    planned = json.loads(call("tachi-stage", ["plan", "--stage", name, "--out", out, "--date", PLAN_DATE] + pointers, work).out)
    inputs = [json.loads(Path(batch["input_path"]).read_text(encoding="utf-8")) for wave in planned["waves"] for batch in wave]
    return planned, inputs


def scored(world):
    """A ``risk-scores.md`` of the run without links, which the controls stage is planned from. Made once, and kept beside the pristine copy, so
    that no other reader finds it."""
    kept = world.pristine.parent / "risk-scores.md"
    if not kept.exists():
        work = world.fresh()
        out = work / "run"
        planned, _ = planned_units(work, "risk-score", ["--threats", out / "threats.md"])
        for batch in (batch for wave in planned["waves"] for batch in wave):
            _write_valid_part(batch["input_path"])
        common = ["--out", out, "--plan", planned["plan_id"]]
        reconciled = json.loads(call("tachi-stage", ["reconcile", "--stage", "risk-score"] + common + ["--plan-digest", planned["plan_digest"]], work).out)
        call("render-risk-scores", common + ["--plan-digest", reconciled["plan_digest"]], work, codes=(0, 5))
        shutil.copy(str(out / "risk-scores.md"), str(kept))
    return kept


# =============================================================================
# SC-4's readers
# =============================================================================

def read_reference_set(world, text):
    reference = tachi_parsers.parse_reference_set(text, "threats.md")
    return reference, tp.reference_digest(reference)


def read_baseline_rows(world, text):
    """The baseline's rows and its listing."""
    work = world.fresh(text, "baseline/threats.md")
    listing = call("tachi-stage", ["baseline-index", "--baseline", work / "baseline" / "threats.md"], work).out
    assert listing.strip()
    return tp.baseline_rows(tachi_parsers, text.encode("utf-8")), listing


def read_next_run_baseline(world, text):
    """What the next run's earlier steps take from its baseline: the ID mark's floor, the layers and the AGP- plan."""
    work = world.fresh(text, "baseline/threats.md")
    baseline = work / "baseline" / "threats.md"
    mark = call("tachi-stage", ["id-mark", "--threats", work / "run" / "threats.md", "--baseline", baseline], work).out
    layers = call("tachi-stage", ["layers", "--out", work / "run", "--baseline", baseline], work).out
    agp = json.loads((work / "run" / ".tachi-build" / "phase1" / "agp.json").read_text(encoding="utf-8"))
    del agp["baseline_sha256"]
    return mark, layers, agp, (work / "run" / ".tachi-build" / "phase1" / "layers.json").read_bytes()


def read_pdf_data(world, text):
    work = world.fresh(text)
    call("extract-report-data", ["--target-dir", work / "run", "--output", work / "run" / "report-data.typ",
                                 "--template-dir", REPO_ROOT / "templates" / "tachi" / "security-report"], work)
    data = (work / "run" / "report-data.typ").read_text(encoding="utf-8")
    assert "I-5" in data
    return data


def read_infographic_data(world, text):
    work = world.fresh(text)
    payloads = {}
    for template in TEMPLATES:
        output = work / "run" / (template + ".json")
        call("extract-infographic-data", ["--target-dir", work / "run", "--template", template, "--output", output], work)
        payloads[template] = json.loads(output.read_text(encoding="utf-8"))
        payloads[template].get("metadata", {}).pop("generation_timestamp", None)  # the clock's, not the report's
    return payloads


def read_affected_assets(world, text):
    work = world.fresh(text)
    out = call("populate-affected-assets", ["--architecture", work / "run" / "architecture.md", "--threats", work / "run" / "threats.md",
                                            "--output", "-"], work).out
    assert "## Affected Assets" in out and tp.links_block(out)[:2] == tp.links_block(text)[:2]
    return tp.without_links(out)


def run_level_plan(work):
    return json.loads(call("tachi-stage", ["plan", "--stage", "threat-model", "--out", work / "run", "--date", PLAN_DATE], work).out)["plan_id"]


def read_attack_chain_check(world, text):
    """Phase 3.5's three steps: the chains, the file and the record, and the check of the two."""
    work = world.fresh(text)
    out = work / "run"
    planned = call("attack-chains", ["plan", "--run-dir", out], work).out
    rendered = call("attack-chains", ["render", "--run-dir", out], work).out
    checked = call("attack-chains", ["check", "--run-dir", out, "--plan", run_level_plan(work)], work, codes=(0, 5))
    after = (out / "threats.md").read_text(encoding="utf-8")
    assert tp.links_block(after)[:2] == tp.links_block(text)[:2]
    chains = out / "attack-chains.md"
    return (planned, rendered, checked.code, checked.out, (out / ".tachi-build" / "chains" / "chains.json").read_bytes(),
            chains.read_bytes() if chains.exists() else None, tp.without_links(after))


def read_risk_score_units(world, text):
    work = world.fresh(text)
    _, inputs = planned_units(work, "risk-score", ["--threats", work / "run" / "threats.md"])
    assert inputs
    return [(batch["finding_ids"], batch["units"]) for batch in inputs]


def read_controls_units(world, text):
    scores = scored(world)
    work = world.fresh(text)
    shutil.copy(str(scores), str(work / "run" / "risk-scores.md"))
    _, inputs = planned_units(work, "compensating-controls", ["--risk-scores", work / "run" / "risk-scores.md", "--target", work / "app"])
    assert inputs
    return [(batch["finding_ids"], batch["units"]) for batch in inputs]


READERS = {"reference-set-and-digest": read_reference_set, "baseline-rows-and-listing": read_baseline_rows,
           "next-run-baseline": read_next_run_baseline, "pdf-data": read_pdf_data, "infographic-data": read_infographic_data,
           "affected-assets": read_affected_assets, "attack-chain-check": read_attack_chain_check, "risk-score-units": read_risk_score_units,
           "controls-units": read_controls_units}


@pytest.fixture(scope="module")
def without(worlds):
    """Each reader's output without links, read once."""
    return functools.lru_cache(maxsize=None)(lambda reader, run: READERS[reader](worlds(run), worlds(run).text))


@pytest.mark.parametrize("run, state", CASES, ids=["-".join(case) for case in CASES])
@pytest.mark.parametrize("reader", sorted(READERS))
def test_each_reader_gives_the_same_output_with_the_links(worlds, without, reader, run, state):
    world = worlds(run)
    assert READERS[reader](world, linked_text(world.text, state)) == without(reader, run)


@pytest.mark.parametrize("reader", sorted(READERS))
def test_a_planted_change_to_a_findings_row_shows_in_each_reader(worlds, without, reader):
    world = worlds("report")
    linked = linked_text(world.text)
    # The next run's earlier steps read only the IDs and the AGP- rows, so for them the planted change is to the row's ID.
    changed = linked.replace("\n| I-5 |", "\n| I-99 |") if reader == "next-run-baseline" else planted(linked)
    assert READERS[reader](world, changed) != without(reader, "report")


# =============================================================================
# The next run's join, with a linked report as its baseline (FR-9)
# =============================================================================

def next_join(dest, monkeypatch, baseline):
    """``(the report, its stamp line without the digest, the digest)`` that the joiner writes for the next run over ``baseline``, from the
    fixture's parts with their carried rows by reference."""
    monkeypatch.setattr(gen, "pr2r_threats_md_baseline", lambda world: baseline)
    if dest.exists():
        shutil.rmtree(str(dest))
    dest.mkdir(parents=True)
    gen.materialize("threats-md", str(dest))
    info = json.loads((dest / "expected-outcomes.json").read_text(encoding="utf-8"))["threats_md"]
    call("join-threats-md", ["--out", dest / "run", "--plan", info["plan_id"], "--plan-digest", info["plan_digest"]], dest)
    body, stamp = (dest / "run" / "threats.md").read_text(encoding="utf-8").rstrip("\n").rsplit("\n", 1)
    digests = DIGEST.findall(stamp)
    assert len(digests) == 1
    return body, DIGEST.sub("", stamp), digests[0]


@pytest.mark.parametrize("run, state", CASES, ids=["-".join(case) for case in CASES])
def test_the_next_runs_join_over_a_linked_report_is_the_same_and_passes_on_no_link(worlds, tmp_path, monkeypatch, run, state):
    text = worlds(run).text
    body, stamp, digest = next_join(tmp_path / "next", monkeypatch, linked_text(text, state))
    plain = next_join(tmp_path / "next", monkeypatch, text)
    # The stamp's input digest covers every input's bytes, so the baseline's own change is in it, as it is in the SARIF's.
    assert (body, stamp) == plain[:2] and digest != plain[2]
    assert tp.links_block(body) == (None, None, []) and "may repeat a carried finding" not in body


def test_a_planted_change_to_a_carried_row_shows_in_the_next_runs_join(worlds, tmp_path, monkeypatch):
    text = worlds("report").text
    assert next_join(tmp_path / "next", monkeypatch, planted(linked_text(text)))[0] != next_join(tmp_path / "next", monkeypatch, text)[0]


# =============================================================================
# The next run's re-assessment pass over a linked baseline: reassess-plan and reassess-check
# =============================================================================

def reassessment(world, text):
    """``(plan, inputs, checked)`` of a next run over the baseline ``text``, without ``baseline_sha256``. Its architecture file gained a line for each
    component, so carried findings are candidates. No agent replied, which ``reassess-check`` records for each candidate."""
    work = world.fresh(text, "baseline/threats.md")
    out, baseline = work / "run", work / "baseline" / "threats.md"
    phase1 = out / ".tachi-build" / "phase1"
    inventory = json.loads((phase1 / "inventory.json").read_text(encoding="utf-8"))
    lines = "".join("Since that run, %s logs each request itself.\n" % component["name"] for component in inventory["components"])
    (out / "architecture.md").write_bytes((out / "architecture.md").read_bytes() + ("\n" + lines).encode("utf-8"))
    for command in (["layers"], ["reassess-plan"], ["reassess-check"]):
        call("tachi-stage", command + ["--out", out, "--baseline", baseline], work)
    reassess = out / ".tachi-build" / "reassess"
    plan, checked = (json.loads((reassess / name).read_text(encoding="utf-8")) for name in ("plan.json", "checked.json"))
    del plan["baseline_sha256"], checked["baseline_sha256"]
    inputs = {path.name: path.read_bytes() for path in sorted((reassess / "inputs").iterdir())}
    assert plan["candidates"] and inputs and checked["outcomes"]
    return plan, inputs, checked


def test_the_reassessment_of_a_linked_baseline_is_the_same_and_a_planted_change_shows(worlds):
    world = worlds("forms")  # the run with the Phase 2 records that the pass waits for
    linked = linked_text(world.text)
    plain = reassessment(world, world.text)
    assert reassessment(world, linked) == plain
    assert reassessment(world, planted(linked))[1] != plain[1]


# =============================================================================
# threats.sarif: may-repeat and the stamp's input digest are the only differences (the may-repeat half waits for T011)
# =============================================================================

def sarif(world, text):
    work = world.fresh(text)
    call("generate-threats-sarif", ["--threats", work / "run" / "threats.md", "--out", work / "run", "--architecture",
                                    work / "run" / "architecture.md"], work)
    return json.loads((work / "run" / "threats.sarif").read_text(encoding="utf-8"))


def split_sarif(document):
    """``(the document without the two permitted differences, {finding ID: may-repeat}, the stamp's input digest)``."""
    links, digests = {}, []
    for run in document["runs"]:
        for result in run["results"]:
            target = result["properties"].pop("may-repeat", None)
            if target is not None:
                links[result["properties"]["finding-id"]] = target

    def strip(node):
        if isinstance(node, dict):
            if "input_digest" in node:
                digests.append(node.pop("input_digest"))
            for value in node.values():
                strip(value)
        elif isinstance(node, list):
            for value in node:
                strip(value)

    strip(document)
    assert len(digests) == 1
    return document, links, digests[0]


@pytest.mark.parametrize("run, state", CASES, ids=["-".join(case) for case in CASES])
def test_the_sarif_differs_only_in_may_repeat_and_the_input_digest(worlds, run, state):
    world = worlds(run)
    plain, none, before = split_sarif(sarif(world, world.text))
    document, _, after = split_sarif(sarif(world, linked_text(world.text, state)))
    assert plain == document and none == {} and before != after


@pytest.mark.parametrize("run, state", CASES, ids=["-".join(case) for case in CASES])
def test_the_sarif_names_each_linked_findings_target_in_may_repeat(worlds, run, state):
    """Waits for T011."""
    world = worlds(run)
    text = linked_text(world.text, state)
    spelled = {fid: item["id"] for fid, item in tp.link_findings(tachi_parsers, text.encode("utf-8")).items()}
    expected = {spelled[row["new"]]: spelled[row["may_repeat"]] for row in tp.links_block(text)[2]}
    assert split_sarif(sarif(world, text))[1] == expected


def test_a_planted_change_to_a_findings_row_shows_in_the_sarif(worlds):
    world = worlds("report")
    assert split_sarif(sarif(world, planted(linked_text(world.text))))[0] != split_sarif(sarif(world, world.text))[0]


# =============================================================================
# The threat-model check, apart from its link events (the events' half waits for T017)
# =============================================================================

def check(world, text, checked=True):
    """``(hand-off without the link events, the link events' codes)`` for a run whose report is ``text``, with its ``checked.json`` in place."""
    work = world.fresh(text)
    out = work / "run"
    plan_id = run_level_plan(work)
    rows = tp.links_block(text)[2]
    if checked and tp.links_block(text)[0] is not None:
        findings = tp.link_findings(tachi_parsers, text.encode("utf-8"))
        new = sorted((fid for fid, item in findings.items() if item["status"] == "NEW"), key=tp.finding_sort_key)
        document = {"schema": "tachi.links-checked/1", "threats_sha256": tp.sha256_hex(tp.without_links(text).encode("utf-8")), "new": len(new),
                    "links": rows, "dropped": [], "unchecked": []}
        tp.validate_links_checked(document)
        links_dir = Path(tp.plan_dir(str(out), "threat-model", plan_id)) / "links"
        links_dir.mkdir(parents=True)
        (links_dir / "checked.json").write_text(tp.dump_json(document), encoding="utf-8")
    result = call("check-threat-model", ["--run-dir", out, "--plan", plan_id, "--baseline", work / "baseline" / "threats.md"], work, codes=(0, 5))
    handoff = json.loads((out / ".tachi-build" / "threat-model" / plan_id / "checks" / "provenance.json").read_text(encoding="utf-8"))
    events = []
    for name in ("warnings", "advisories"):
        held = handoff.pop(name, [])
        events += [event["code"] for event in held if event["code"].startswith("links:")]
        handoff[name] = [event for event in held if not event["code"].startswith("links:")]
    assert result.code == (5 if handoff["warnings"] or events and handoff["status"] == "warn" else 0)
    handoff["status"] = "warn" if handoff["warnings"] else "pass"
    del handoff["plan_id"]
    return handoff, events


def test_the_threat_model_check_says_the_same_with_the_links_apart_from_its_link_events(worlds):
    world = worlds("forms")
    assert check(world, linked_text(world.text))[0] == check(world, world.text)[0]


def test_the_threat_model_check_reports_links_only_where_the_report_has_none(worlds):
    """Waits for T017."""
    world = worlds("forms")
    assert check(world, linked_text(world.text))[1] == []
    assert check(world, world.text)[1] == ["links:not-proposed"]


def test_a_planted_change_to_a_findings_row_shows_in_the_threat_model_check(worlds):
    world = worlds("forms")
    assert check(world, planted(linked_text(world.text)), checked=False)[0] != check(world, world.text)[0]


def test_the_two_fixture_runs_hold_the_same_report(worlds):
    """So the check, which needs the records that ``forms`` alone holds, stands for ``report`` too."""
    assert worlds("report").text == worlds("forms").text
