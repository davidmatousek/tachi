"""tachi's agents load their reference files from this install, by absolute path (Refs #397).

Four agents take their work from a planned batch. For them, the planner puts the absolute path of each reference file in the batch input, refuses to
plan when one is missing, and ``reconcile`` accepts a part only with every file's check value. The other agents get the project root and one loading
rule. This module checks both, and that each file's check value is true.
"""

import hashlib
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ..conftest import _load_hyphenated_script, load_references
from .test_tachi_stage import make_threats_md, scorer_item

REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import tachi_parts as tp  # noqa: E402

AGENTS = REPO_ROOT / ".claude" / "agents" / "tachi"
SPECS = sorted(AGENTS.glob("[!_]*.md"))
BATCH_AGENTS = ("risk-scorer", "control-analyzer", "attack-tree-delta", "threat-report")
NO_REFERENCES = "repeat-linker"  # it has no reference file: its input is the one file it reads (Feature 511)
REPORT_SECTIONS = [section for section, _ in tp.REPORT_PARTS]
BATCHES = [(stage, []) for stage in tp.STAGE_REFERENCES] + [("report", [{"section": section}]) for section in REPORT_SECTIONS]
REFERENCES = sorted({path for stage, units in BATCHES for path in tp.batch_references(stage, units).values()})
CHECK_LINE = re.compile(r"^<!-- tachi-reference-check: [0-9a-f]{8} -->\n", re.M)
OUT = "docs/security/run"


# ---- the files


@pytest.mark.parametrize("path", REFERENCES)
def test_each_reference_file_has_one_true_check_line(path):
    text = (REPO_ROOT / path).read_text(encoding="utf-8")
    expected = hashlib.sha256(CHECK_LINE.sub("", text).encode("utf-8")).hexdigest()[:8]
    assert tp.reference_check(text) == expected, "%s changed: its one check line must read <!-- tachi-reference-check: %s -->" % (path, expected)


def test_the_part_contracts_check_line_ends_the_half_that_a_writer_reads():
    text = (REPO_ROOT / tp.STAGE_REFERENCES["risk-score"]["part_contract"]).read_text(encoding="utf-8")
    assert re.search(r"<!-- tachi-reference-check: [0-9a-f]{8} -->\n\n---\n\n## The Planner's Contract\n", text)


@pytest.mark.parametrize("text", ["", "no line", "<!-- tachi-reference-check: 0123abcd -->\n" * 2, "x <!-- tachi-reference-check: 0123abcd -->",
                                  "<!-- tachi-reference-check: 0123ABCD -->"])
def test_a_file_with_no_check_line_or_two_has_no_check_value(text):
    assert tp.reference_check(text) is None
    assert tp.reference_check("a\r\n<!-- tachi-reference-check: 0123abcd -->\r\nb") == "0123abcd"


# ---- an install: the planner and reconcile


@pytest.fixture
def install(tmp_path):
    """A project that tachi is installed in through a linked ``.claude/skills``, and that also holds another copy of every tachi skill."""
    root = tmp_path / "project"
    for folder in ("scripts", "templates/tachi/output-schemas", ".claude/agents/tachi"):
        shutil.copytree(str(REPO_ROOT / folder), str(root / folder), ignore=shutil.ignore_patterns("__pycache__"))
    for base in (root / ".agents" / "skills", root / "other" / ".claude" / "skills"):
        for skill in (REPO_ROOT / ".claude" / "skills").glob("tachi-*"):
            shutil.copytree(str(skill), str(base / skill.name))
    (root / ".claude" / "skills").symlink_to("../.agents/skills")
    out = root / OUT
    out.mkdir(parents=True)
    (out / "threats.md").write_text(make_threats_md(["S-1", "T-1"]), encoding="utf-8")
    return root


def run(root, *args):
    done = subprocess.run([sys.executable, "scripts/tachi-stage.py", *args], cwd=str(root), capture_output=True, text=True, timeout=60)
    return done.returncode, json.loads(done.stdout) if done.returncode in (0, 3) else None, done.stderr


def plan(root, stage="risk-score"):
    threats = [] if stage == "threat-model" else ["--threats", OUT + "/threats.md"]
    return run(root, "plan", "--stage", stage, "--out", OUT, "--date", "2026-12-21", *threats)


def reconcile_with(root, change):
    """Plan, write one part whose ``references`` ``change`` has edited, and reconcile. Returns what ``run`` does."""
    code, planned, err = plan(root)
    assert code == 0, err
    entry = planned["waves"][0][0]
    batch = json.loads(Path(entry["input_path"]).read_text(encoding="utf-8"))
    part = {"schema": "tachi.part/1", "plan_id": batch["plan_id"], "batch_id": batch["batch_id"], "stage": batch["stage"], "agent_type": batch["agent_type"],
            "finding_ids": batch["finding_ids"], "references": load_references(batch), "items": [scorer_item(i) for i in batch["finding_ids"]], "fragments": []}
    change(part)
    Path(batch["part_path"]).write_text(json.dumps(part), encoding="utf-8")
    return run(root, "reconcile", "--stage", "risk-score", "--out", OUT, "--plan", planned["plan_id"], "--plan-digest", planned["plan_digest"])


def test_the_batch_input_names_every_reference_by_its_absolute_path_in_the_install(install):
    code, planned, err = plan(install)
    assert code == 0, err
    batch = json.loads(Path(planned["waves"][0][0]["input_path"]).read_text(encoding="utf-8"))
    root = Path(batch["references"]["part_contract"]).parents[4]
    assert root.samefile(install)
    assert batch["references"] == {name: str(root / path) for name, path in tp.STAGE_REFERENCES["risk-score"].items()}
    assert not set(batch["references"]) & set(batch["refs"]), "method files and third-party files are named apart"


def test_a_part_that_loaded_every_reference_is_done(install):
    code, printed, err = reconcile_with(install, lambda part: None)
    assert (code, printed and printed["done"]) == (0, ["B001"]), err


OTHER_COPY = "other/.claude/skills/tachi-risk-scoring/references/trust-zones.md"


@pytest.mark.parametrize("change", [
    pytest.param(lambda part: part.pop("references"), id="none-given"),
    pytest.param(lambda part: part["references"].pop("trust_zones"), id="one-skipped"),
    pytest.param(lambda part: part["references"].update(trust_zones="00000000"), id="a-guess"),
    pytest.param(lambda part: part["references"].update(trust_zones=None), id="not-a-value"),
    pytest.param(lambda part: part["references"].update(extra="00000000"), id="one-too-many"),
])
def test_a_part_without_every_reference_is_dispatched_again(install, change):
    code, printed, err = reconcile_with(install, change)
    assert code == 3 and printed["done"] == [] and [b["batch_id"] for wave in printed["waves"] for b in wave] == ["B001"], err


def test_a_part_written_from_another_versions_copy_is_dispatched_again(install):
    """Another version's file carries another check value, so a part that quotes it isn't accepted."""
    copy = install / OTHER_COPY
    body = CHECK_LINE.sub("", copy.read_text(encoding="utf-8")) + "Another version's rule.\n"
    value = hashlib.sha256(body.encode("utf-8")).hexdigest()[:8]
    copy.write_text(body + "<!-- tachi-reference-check: %s -->\n" % value, encoding="utf-8")
    code, printed, err = reconcile_with(install, lambda part: part["references"].update(trust_zones=tp.reference_check(copy.read_text(encoding="utf-8"))))
    assert code == 3 and printed["done"] == [], err


@pytest.mark.parametrize("damage", ["missing", "no-check-line"])
def test_a_reference_that_is_not_this_installs_stops_the_plan_and_no_other_copy_is_used(install, damage):
    path = install / tp.STAGE_REFERENCES["risk-score"]["trust_zones"]
    if damage == "missing":
        path.unlink()
    else:
        path.write_text("Another tool's file.\n", encoding="utf-8")
    code, _, err = plan(install)
    assert code == 1 and "trust-zones.md" in err and "scripts/install.sh" in err and "other/" not in err
    assert not (install / OUT / ".tachi-build").exists(), "a plan that stops writes nothing"


@pytest.mark.parametrize("gone", [".agents/skills/tachi-spoofing/references/detection-patterns.md", ".agents/skills/tachi-orchestration/references/dispatch-rules.md",
                                  ".agents/skills/tachi-threat-reporting/references/narrative-templates.md"])
def test_a_threat_model_run_stops_first_when_any_agents_reference_is_missing(install, gone):
    code, _, err = plan(install, "threat-model")
    assert code == 0, err
    (install / gone).unlink()
    code, _, err = plan(install, "threat-model")
    assert code == 1 and Path(gone).name in err and "scripts/install.sh" in err


# ---- each stage, and each section of the report


def test_each_report_section_gets_the_file_its_text_needs():
    for section in REPORT_SECTIONS:
        expected = {"attack_chains": "attack_chain_patterns", "agentic_patterns": "agentic_patterns"}.get(section, "narrative_templates")
        assert list(tp.batch_references("report", [{"section": section}])) == [expected], section
    assert tp.batch_references("threats-md", [{"section": "components"}]) == {}


@pytest.mark.parametrize("stage,units", BATCHES, ids=["-".join([stage] + [unit["section"] for unit in units]) for stage, units in BATCHES])
def test_every_stage_holds_a_part_to_each_of_its_references(stage, units):
    script = _load_hyphenated_script("tachi_stage_for_reference_paths", "tachi-stage.py")
    given = {name: check for name, (_, check) in script._references(stage, units).items()}
    assert given and set(given) == set(tp.batch_references(stage, units))

    def held(references):
        return script._reference_hold(stage, tp.PartResult("done", "", {"references": references}), {"units": units}).state

    assert held(given) == "done"
    assert held({}) == "invalid"
    for name in given:
        assert held({key: value for key, value in given.items() if key != name}) == "invalid", "%s skipped" % name
        assert held(dict(given, **{name: "00000000"})) == "invalid", "%s guessed" % name


# ---- the agents' text


def test_every_agent_that_names_a_reference_file_has_a_loading_rule():
    assert len(SPECS) == 22
    for spec in SPECS:
        if spec.stem == NO_REFERENCES:
            continue
        text = spec.read_text(encoding="utf-8")
        assert text.count("**Loading them.**") == 1, spec.name
        search = ("Never look for a reference file by name or by folder, and never work out its path yourself." if spec.stem in BATCH_AGENTS else
                  "Never look for one with Glob or Grep, by name or by folder, and never read another copy.")
        assert search in text and "A file of the same name anywhere else isn't this install's." in text, spec.name
        assert "BLOCKED: <path>" in text or "TACHI THREAT MODEL FAILED: reference not loaded" in text, spec.name


def test_the_repeat_linker_names_no_file_but_its_input():
    text = (AGENTS / (NO_REFERENCES + ".md")).read_text(encoding="utf-8")
    assert "Read that file, the whole of it, and no other file." in text
    assert not re.findall(r"[\w}>-]\.(?:md|ya?ml|json|py|typ|sarif|txt)\b|(?:\.claude|docs|scripts|templates|schemas|adapters)/", text)


@pytest.mark.parametrize("name", BATCH_AGENTS)
def test_a_batch_agent_reads_its_references_by_key_and_is_given_no_path_to_resolve(name):
    text = (AGENTS / (name + ".md")).read_text(encoding="utf-8")
    stage = next(stage for stage, agent in tp.STAGE_AGENTS.items() if agent == "tachi-" + name)
    keys = {key for of, units in BATCHES if of == stage for key in tp.batch_references(of, units)}
    table = set(re.findall(r"^\| `([a-z_]+)` \|", text.split("## Skill References")[1].split("**Loading them.**")[0], re.M))
    assert table == keys, "the table's keys are the planner's"
    assert set(re.findall(r"`references\.([a-z_]+)`", text)) == keys, "each is read where it is used, and no other"
    assert not re.search(r"Read `[^`]*(?:\.claude|templates|schemas)/", text)


def test_no_agent_or_skill_text_sends_an_agent_up_from_its_own_folder():
    for path in SPECS + sorted((REPO_ROOT / ".claude" / "skills").glob("tachi-orchestration/references/*.md")):
        found = re.findall(r"(?<![(/.])(?:\.\./){3}(?:schemas|templates|docs)/\S*", path.read_text(encoding="utf-8"))
        assert not found, "%s: %s" % (path.name, found)


def test_the_commands_give_the_project_root_to_each_agent_that_resolves_its_own_paths():
    for command in ("threat-model", "infographic", "security-report"):
        text = (REPO_ROOT / ".claude" / "commands" / ("tachi.%s.md" % command)).read_text(encoding="utf-8")
        assert len(re.findall(r"^ +(?:- )?Project root: \{", text, re.M)) == 1, command
    orchestrator = (AGENTS / "orchestrator.md").read_text(encoding="utf-8")
    assert "- `inputs`: exactly `architecture`, `inventory`, `dispatch_table` and `project_root`" in orchestrator
