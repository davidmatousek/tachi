#!/usr/bin/env python3
"""Check a compiled threat model's provenance, completeness, Section 6 and ID reuse (F-374; ADR-050 D12; FR-N4.5, FR-N4.6, P-11, FR-E.10, FR-E.19).

    python3 scripts/check-threat-model.py --run-dir DIR --plan ID (--baseline FILE | --no-baseline)

It runs in the main session, at Step 2.8, after ``attack-chains.py check`` and before report assembly. ``--run-dir`` is the run's output directory,
``--plan`` the run-level plan's ID (it names the hand-off file's place) and the baseline is the earlier run's ``threats.md``, or ``--no-baseline``
for a stateless run. It reads, as untrusted inputs (NFR-10, through D3's strict loader and path guard): the run's ``threats.md``, the baseline, the
dispatch records and briefs, the ID map and the two persisted Phase 1 tables; and, at the digests that the ``threats-md`` plan pinned,
``phase1/agp.json`` and, on a run with a baseline, ``reassess/plan.json`` and ``reassess/checked.json`` (Feature 488; pr2 §9). It writes only its hand-off file,
``.tachi-build/threat-model/<plan_id>/checks/provenance.json`` (``tachi.check-handoff/1``), and prints one JSON object on stdout.

**What it fails on (exit 4).** The first failed rule, in this order, is the error (``code``: ``no-records``, ``envelope``, ``lineage``,
``completeness`` or ``provenance``), and the hand-off's counts are complete whatever fails:

1. ``no-records``: ``records/`` holds no record. Its remedy also says to re-run ``install.sh``.
2. ``envelope``: a ``.json`` file in ``records/`` or ``briefs/`` whose stem isn't a dispatch ID, a record and a brief that don't come as a pair, a file that
   fails its loader (an extra key in a brief, a prompt that isn't the fixed line, ``agent_failed`` or ``timed_out`` with a count above 0 or with local IDs),
   a brief that disagrees with its record, a stored path that isn't the one built from ``--run-dir``, an architecture snapshot that isn't one regular file
   directly in the run directory and the same in every brief, a scope component that isn't in the inventory, and a missing or invalid Phase 1 table or ID map.
3. ``completeness``, P-11: the planned records aren't exactly the planned set (one for each agent with a component in scope, with that scope).
4. ``lineage``: supersession that disagrees in either direction, a replacement set that is neither its parent's split nor its repeat, or a lineage past
   three attempts.
5. ``completeness``: a planned (agent, component) pair that isn't in exactly one ``complete`` record of its lineage, a lineage that ends ``unrecovered``,
   or a run with no live record.
6. ``provenance``, FR-N4.6: the ID map breaks a rule of ``contracts/idmap-check.md`` §2 (``tachi_parts.idmap_problems``, which the ``threats-md``
   planner applies too: each entry a plain finding ID, one list for each live record and as long as its ``count``, no ID twice or already carried, and
   the reference set's open IDs exactly the map's, the carried ones that aren't resolved and ``agp.json``'s ``new``), or a record keeps a prefix that
   its agent is not allowed; then FR-N4.5: a finding without exactly one provenance entry (a dispatch record that keeps it, with status NEW and an
   allowed prefix; a baseline carry-forward, with status UNCHANGED or UPDATED, in the baseline's open set and kept by no record; or Phase 3.6's ``AGP``
   rule, NEW, kept by no record and planned in ``agp.json``'s ``new``).
   A pinned file that changed, is missing or fails its loader, and a ``threats-md`` plan that doesn't pin one, is a ``provenance`` error too. So is a
   ``--baseline`` other than the one that ``checked.json`` was made over, or ``--no-baseline`` after a run that had one (ruling 55).

**What it warns about (exit 5).** ``section6:mismatch`` (one for each cell of Section 6 that the reference set disagrees with: the risk table and the
layer table, deduplicated through Section 4a, with a zero-finding row's state read by ADR-047 D2's ``classify_maestro_coverage_state``);
``id:reissued`` (a NEW finding whose ID the baseline used, or that sits at or below the baseline's high-water mark: the mark's own line, or, for a baseline
with none, the highest live or Section 4c ID); ``coverage-gap:unrecovered:<reason>``; and ``correlation-member-repeated`` (a finding that two or more of
Section 4a's groups list). A warning never ends the run. The re-assessment pass adds ``reassess:unassessed`` (the carried findings that weren't
re-assessed, grouped by reason), ``arch-change:unnamed-lines``, ``arch-change:not-checked`` and, on every run, ``trust-label:differs`` (a Section 2
Trust Level cell that isn't the inventory's label for the zone).

**What it notes** (FR-11; pr2 §8). The counts hold the likelihoods of the NEW and the carried findings, ``AGP-`` left out. On a run with a baseline, two
large groups whose HIGH shares are far apart give the ``likelihood-calibration`` advisory: a ``NOTE`` line, the hand-off's optional ``advisories`` and the
printed object's. On the same channel, ``architecture:unchanged`` says that no NEW finding comes from a change to the architecture, when the pass found
the file unchanged and an agent's finding is NEW (``contracts/idmap-check.md`` §7), and ``reassess:lowered`` and ``reassess:resolved`` say what the pass
decided. No note changes a rating, status or exit code.

**The links** (F-511; ``contracts/links.md`` §8). On a run with a baseline and a NEW finding it reads ``threats.md``'s split line and links block and the
link step's ``links/checked.json``, so a step that was skipped is reported too: the ``links:not-proposed`` and ``links:mismatch`` warnings, and the
``links:dropped`` and ``links:unchecked`` notes. Nothing about the links makes it exit 2 or 4.

**Exit 2** is a usage or guard failure and writes nothing: a directory option that isn't one, a plan ID off the allow-list, a hand-off place that is missing
or a link, a ``threats.md`` or baseline that can't be read or whose Section 7 the reference-set reader refuses, and a forbidden character in a value that
this check takes (P0-4). Its codes are 0, 2, 4 and 5 (contracts/cli.md). A defect is 4 (``run_entry``'s), and writes no hand-off, so ``close`` refuses the run.

Standard library plus the shared helpers, and Python 3.9 syntax. Nothing here reads the clock.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 9):  # the floor, checked before any other import (ADR-050 D4, S-11)
    sys.stderr.write("check-threat-model.py needs Python 3.9 or later (found %d.%d.%d)\n" % tuple(sys.version_info[:3]))
    sys.exit(2)

import argparse
import itertools
import os
import re
from decimal import Decimal, ROUND_HALF_UP
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

sys.dont_write_bytecode = True  # no bytecode cache for the local imports below (ADR-049 D8)
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.dirname(SCRIPTS_DIR)  # the project that tachi is installed in
sys.path.insert(0, SCRIPTS_DIR)

import tachi_parsers  # noqa: E402
import tachi_parts as tp  # noqa: E402
import tachi_scoring_rules as rules  # noqa: E402

STAGE = "threat-model provenance"   # the banner of D12's failure message
RENDERER = "check-threat-model.py"  # the installed file name, as a literal (contracts/cli.md)
THREAT_MODEL = "threat-model"       # the run-level plan's stage: the hand-off's place is under it
THREATS = "threats.md"
REMEDY = "re-run /tachi.threat-model"
REINSTALL = "re-run /tachi.threat-model; if the records are missing again, re-run install.sh from this project's root"
MAX_LISTED = 20                     # D12: an error names the first 20 IDs, then a count
MAX_FILES = 10000                   # the dispatch pattern stops at dsp-9999, so a directory with more entries holds no valid run

# The Phase 2 roster as agent-roster-shared.md gives it: (subagent_type, dispatch key, the prefix the agent emits, the prefix Phase 3 folds it into or None).
# ``test_threat_model_checks.py`` compares this table with that file, row by row (AR-T12), and with ``tachi_parts.ROSTER``. #356 narrows the folds.
ROSTER_TABLE: Tuple[Tuple[str, str, str, Optional[str]], ...] = (
    ("tachi-spoofing", "S", "S", None),
    ("tachi-tampering", "T", "T", None),
    ("tachi-repudiation", "R", "R", None),
    ("tachi-info-disclosure", "I", "I", None),
    ("tachi-denial-of-service", "D", "D", None),
    ("tachi-privilege-escalation", "E", "E", None),
    ("tachi-agent-autonomy", "AG", "AG", None),
    ("tachi-tool-abuse", "AG", "AG", None),
    ("tachi-human-trust-exploitation", "AG", "TE", "AG"),
    ("tachi-prompt-injection", "LLM", "LLM", None),
    ("tachi-data-poisoning", "LLM", "LLM", None),
    ("tachi-model-theft", "LLM", "LLM", None),
    ("tachi-output-integrity", "LLM", "OI", "LLM"),
    ("tachi-misinformation", "LLM", "MI", "LLM"),
)
DISPATCH_KEY = {row[0]: row[1] for row in ROSTER_TABLE}
ALLOWED_PREFIXES = {row[0]: frozenset(prefix for prefix in (row[2], row[3]) if prefix) for row in ROSTER_TABLE}
FOLDS = {row[2]: row[3] for row in ROSTER_TABLE if row[3]}   # a prefix that Phase 3 re-prefixes: OI and MI into LLM, TE into AG

CARRIED_STATUSES = ("UNCHANGED", "UPDATED")
LIKELIHOODS = ("HIGH", "MEDIUM", "LOW")
CALIBRATION_MIN_FINDINGS = 30   # pr2 §8 (P-12): each group needs this many findings,
CALIBRATION_GAP_POINTS = 15     # and their HIGH shares must be this many percentage points apart
# The files that the ``threats-md`` plan pins and this check reads (pr2 §9): by their name among the plan's inputs, under ``.tachi-build/``.
PINNED_FILES = {"agp_plan": ("phase1/agp.json", tp.AGP_PLAN_SCHEMA), "reassess_plan": ("reassess/plan.json", tp.REASSESS_PLAN_SCHEMA),
                "reassess_checked": ("reassess/checked.json", tp.REASSESS_CHECKED_SCHEMA)}
REASON_WORDS = {"cap": "over the limit of 200 findings a run or 40 an agent", "failed": "the agent failed", "timed_out": "the agent timed out",
                "invalid": "no usable answer or baseline row"}
UNCHANGED_NOTE = ("The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from "
                  "a fresh reading, and many may repeat carried findings.")
UNUSABLE_COPIES = {"run": "this run's copy can't be read", "baseline": "the baseline's copy can't be read", "both": "neither copy can be read"}
MARK_LABEL = "**ID high-water mark**: "
_H2 = re.compile(r" {0,3}## ")
_MARK_VALUE = re.compile(r"`([^`]*)`[ \t\r]*")
_SECTION_6 = r"^##\s+(?:Section\s+)?6[.:]\s+Risk Summary"
_SECTION_4A = r"^#{2,3}\s+(?:Section\s+)?4a[.:]"
_COUNT_CELL = re.compile(r"([0-9]{1,6})(?:\s*\(\s*([0-9]{1,6})\s+raw\s*\))?")
_PERCENT_CELL = re.compile(r"([0-9]{1,3}(?:\.[0-9]{1,2})?)\s*%")
_LAYER = re.compile(r"L([1-7])(?![0-9])", re.ASCII)
_LEVELS = {level.casefold(): level for level in tp.RISK_LEVELS}


def _fold(name: str) -> str:
    """A component name as the checks compare it: casefolded, each run of whitespace one space."""
    return " ".join(name.casefold().split())


def _safe(text: Any, limit: int = 80) -> str:
    """Text from an input, made fit for a warning's detail and a message: printable, with no forbidden character, cut at ``limit``."""
    return tp.printable_reason(text, limit=limit)


def _stop(code: int, reason: str, remedy: str) -> tp.StageFailure:
    return tp.StageFailure(code, STAGE, reason, remedy)


# =============================================================================
# The hand-off's place (the rule of ``attack-chains.py check``, in its words), and the plain inputs
# =============================================================================

def _handoff_directory(run_dir: str, plan_id: str) -> str:
    """``threat-model/<plan_id>/checks`` under ``.tachi-build``: the run-level plan's directory must be there, through no link, and ``checks`` must be a
    directory or absent. Checked before the check changes anything, so a refusal (exit 2) leaves the run as it was."""
    directory = run_dir
    for name in (tp.BUILD_DIR, THREAT_MODEL, plan_id):
        directory = os.path.join(directory, name)
        if os.path.islink(directory) or not os.path.isdir(directory):
            raise _stop(2, "the run-level plan %s has no directory under %s/%s" % (plan_id, tp.BUILD_DIR, THREAT_MODEL),
                        "pass the run-level plan's ID, which Step 1.5 printed")
    checks = os.path.join(directory, "checks")
    if os.path.islink(checks) or (os.path.lexists(checks) and not os.path.isdir(checks)):
        raise _stop(2, "%s/%s/%s/checks is a symbolic link or not a directory" % (tp.BUILD_DIR, THREAT_MODEL, plan_id), "remove it and re-run")
    return checks


def _read_markdown(path: str, what: str) -> str:
    raw, reason = tp.read_capped(path, tp.MAX_AGENT_INPUT_BYTES)
    if raw is None:
        raise _stop(2, "%s could not be read (%s)" % (what, reason), "check the path, or regenerate it with /tachi.threat-model")
    try:
        return raw.decode("utf-8")
    except UnicodeDecodeError:
        raise _stop(2, "%s is not strict UTF-8" % what, "regenerate it with /tachi.threat-model") from None


def _reference(text: str, source: str) -> Dict[str, Any]:
    """The reference set of a ``threats.md`` (FR-E.16), or exit 2 with the reader's own words."""
    try:
        return tachi_parsers.parse_reference_set(text, source)
    except tachi_parsers.ReferenceSetError as exc:
        raise _stop(2, "%s. Expected %s" % (exc.reason, exc.expected), exc.remedy) from None


def _refuse_forbidden(reference: Dict[str, Any]) -> None:
    """P0-4: a value that this check takes from ``threats.md`` holds no character that D3 forbids."""
    for row in reference["open"]:
        picked = {key: row.get(key, "") for key in ("id", "component", "risk_level", "delta_status")}
        problem = tp.forbidden_problem(THREATS, row["id"], picked)
        if problem is not None:
            raise _stop(2, problem, "regenerate threats.md with /tachi.threat-model")


# =============================================================================
# The baseline and ruling B's mark
# =============================================================================

def _mark_lines(text: str) -> List[str]:
    """The mark lines of a ``threats.md``: a line that starts with the label, between the frontmatter and the first ``## `` heading, outside code fences
    (``id-mark``'s scan, and the one fence rule of ``match_heading``). Zero or several read as absent, so the caller counts them."""
    lines = text.split("\n")
    first = 0
    if lines[0].rstrip("\r") == "---":
        for index in range(1, len(lines)):
            if lines[index].rstrip("\r") == "---":
                first = index + 1
                break
    found: List[str] = []
    for _, line in tachi_parsers._unfenced_lines(lines[first:]):
        if _H2.match(line.rstrip("\r")):
            break
        if line.startswith(MARK_LABEL):
            found.append(line.rstrip("\n"))
    return found


def _read_mark(line: str) -> Optional[Dict[str, int]]:
    """The number of each prefix in a mark line, or ``None`` when the line doesn't hold ``MARKS`` (one backtick-quoted run of allow-listed finding IDs
    separated by ``, ``, no prefix twice). Each ID is read in canonical form."""
    found = _MARK_VALUE.fullmatch(line[len(MARK_LABEL):])
    if found is None:
        return None
    numbers: Dict[str, int] = {}
    for token in found.group(1).split(", "):
        if not tp.id_matches("finding", token):
            return None
        prefix, number = tp.canonical_finding_id(token).split("-")
        if prefix in numbers:
            return None
        numbers[prefix] = int(number)
    return numbers


def _highest(finding_ids: Sequence[str]) -> Dict[str, int]:
    numbers: Dict[str, int] = {}
    for found in finding_ids:
        prefix, number = tp.canonical_finding_id(found).split("-")
        numbers[prefix] = max(numbers.get(prefix, 0), int(number))
    return numbers


class Baseline(object):
    """The baseline run's open set, every ID it used, and the high-water floor: its own mark line when it has exactly one that reads, else its highest
    live or Section 4c ID (ruling B: the first PR 2 run's seed)."""

    def __init__(self, text: str, source: str) -> None:
        reference = _reference(text, source)
        self.open: Set[str] = {tp.canonical_finding_id(row["id"]) for row in reference["open"]}
        self.used: Set[str] = self.open | {tp.canonical_finding_id(row["id"]) for row in reference["resolved"]}
        lines = _mark_lines(text)
        mark = _read_mark(lines[0]) if len(lines) == 1 else None
        self.marked = mark is not None
        self.floor: Dict[str, int] = mark if mark is not None else _highest(sorted(self.used))


# =============================================================================
# The records
# =============================================================================

def _listing(run_dir: str, name: str, problems: List[str]) -> List[str]:
    """The stems of the ``.json`` files in ``.tachi-build/<name>/``, sorted. A link in the way, a directory that can't be listed and one that holds more
    entries than a run can are problems, and an absent directory holds none."""
    build = os.path.join(run_dir, tp.BUILD_DIR)
    directory = os.path.join(build, name)
    if os.path.islink(build) or os.path.islink(directory):
        problems.append("%s/ is a symbolic link" % name)
        return []
    try:
        names = os.listdir(directory)
    except FileNotFoundError:
        return []
    except OSError:
        problems.append("%s/ is not a directory that can be listed" % name)
        return []
    if len(names) > MAX_FILES:
        problems.append("%s/ holds more than %d entries" % (name, MAX_FILES))
        return []
    return sorted(entry[:-len(".json")] for entry in names if entry.endswith(".json"))


class Records(object):
    """Everything the rules read, loaded once through D3's loader, with the problems that the loading found (the envelope's)."""

    def __init__(self, run_dir: str) -> None:
        self.run_dir = run_dir
        self.problems: List[str] = []
        self.listing_problems: List[str] = []         # a link in place of records/ or briefs/, or a directory that can't be listed: never "no records"
        self.involved: List[str] = []                 # dispatch IDs that the problems name
        self.record_stems: List[str] = []
        self.brief_stems: List[str] = []
        self.records: Dict[str, Dict[str, Any]] = {}  # dispatch ID -> a record that loaded
        self.briefs: Dict[str, Dict[str, Any]] = {}
        self.inventory: Optional[Dict[str, Any]] = None
        self.table: Optional[Dict[str, Any]] = None
        self.idmap: Optional[Dict[str, Any]] = None

    def problem(self, subject: str, text: str) -> None:
        self.problems.append("%s: %s" % (subject, text))
        if tp.id_matches("dispatch", subject) and subject not in self.involved:
            self.involved.append(subject)

    def path(self, *parts: str) -> str:
        return os.path.join(self.run_dir, tp.BUILD_DIR, *parts)

    def load(self) -> None:
        listed: List[str] = []
        self.record_stems = _listing(self.run_dir, "records", listed)
        self.brief_stems = _listing(self.run_dir, "briefs", listed)
        self.listing_problems = listed
        for text in listed:
            self.problem("directory", text)
        for stem in self.record_stems:
            if not tp.id_matches("dispatch", stem):
                self.problem(_safe(stem, 40), "a file in records/ whose name is not a dispatch ID")
                continue
            self.records[stem] = self._document(self.path("records", stem + ".json"), tp.DISPATCH_RECORD_SCHEMA, stem, "record")
        for stem in self.brief_stems:
            if not tp.id_matches("dispatch", stem):
                self.problem(_safe(stem, 40), "a file in briefs/ whose name is not a dispatch ID")
                continue
            self.briefs[stem] = self._document(self.path("briefs", stem + ".json"), tp.BRIEF_SCHEMA, stem, "brief")
        self.records = {key: value for key, value in self.records.items() if value is not None}  # type: ignore[misc]
        self.briefs = {key: value for key, value in self.briefs.items() if value is not None}  # type: ignore[misc]
        for stem in sorted(set(self.record_stems) ^ set(self.brief_stems)):
            self.problem(_safe(stem, 40), "a record and its brief do not come as a pair")
        self.inventory = self._document(self.path("phase1", "inventory.json"), tp.INVENTORY_SCHEMA, "phase1/inventory.json", "table")
        self.table = self._document(self.path("phase1", "dispatch.json"), tp.DISPATCH_TABLE_SCHEMA, "phase1/dispatch.json", "table")
        self.idmap = self._document(self.path("idmap.json"), tp.IDMAP_SCHEMA, "idmap.json", "ID map")

    def _document(self, path: str, schema: str, subject: str, what: str) -> Optional[Dict[str, Any]]:
        try:
            return tp.read_document(path, self.run_dir, schema)
        except tp.PartError as exc:
            self.problem(subject, "the %s is %s (%s)" % (what, "missing" if exc.kind == "missing" else "not acceptable", _safe(exc.detail, 120)))
            return None

    def envelope(self) -> None:
        """The envelope checks: each record and brief against the other, against the inventory and against the paths that the run directory builds."""
        names = {_fold(c["name"]) for c in self.inventory["components"]} if self.inventory else None
        snapshots: Set[str] = set()
        for stem, record in sorted(self.records.items()):
            if record["dispatch_id"] != stem:
                self.problem(stem, "the record names another dispatch")
            built = self.path("briefs", stem + ".json")
            if record["brief"] != built:
                self.problem(stem, "the record's brief path is not the one built from --run-dir")
            if names is not None and not {_fold(c) for c in record["scope"]["components"]} <= names:
                self.problem(stem, "the scope names a component that is not in the inventory")
            brief = self.briefs.get(stem)
            if brief is None:
                continue
            if brief["dispatch_id"] != stem or brief["agent_type"] != record["agent_type"]:
                self.problem(stem, "the brief names another dispatch or agent")
            if {_fold(c) for c in brief["targets"]} != {_fold(c) for c in record["scope"]["components"]}:
                self.problem(stem, "the brief's targets are not the record's scope")
            inputs = brief["inputs"]
            if inputs["inventory"] != self.path("phase1", "inventory.json") or inputs["dispatch_table"] != self.path("phase1", "dispatch.json"):
                self.problem(stem, "the brief's Phase 1 inputs are not at their fixed places")
            if "project_root" in inputs and os.path.realpath(inputs["project_root"]) != os.path.realpath(PROJECT_ROOT):  # where the agent's own files are
                self.problem(stem, "the brief's project root is not the project that this script is installed in")
            if record["prompt"] != tp.fixed_prompt(record["brief"], inputs.get("project_root")):
                self.problem(stem, "the prompt does not name the finding format under the brief's project root")
            snapshots.add(inputs["architecture"])
        if self.briefs:
            for snapshot in sorted(snapshots):
                if os.path.dirname(snapshot) != self.run_dir or os.path.basename(snapshot) != "architecture.md" or os.path.islink(snapshot) or not os.path.isfile(snapshot):
                    self.problem("snapshot", "the architecture snapshot is not `architecture.md`, a regular file directly in the run directory")
            if len(snapshots) > 1:
                self.problem("snapshot", "the briefs name more than one architecture snapshot")
        if self.table is not None and names is not None:
            rows = {_fold(row["component"]) for row in self.table["rows"]}
            if not rows <= names:
                self.problem("phase1/dispatch.json", "a row names a component that is not in the inventory")
            if names - rows:   # S1P-A120: a component with no row plans no agent, and P-11 would pass it
                self.problem("phase1/dispatch.json", "an inventory component has no dispatch row")


# =============================================================================
# The planned set, the lineages and the counts
# =============================================================================

def planned_set(table: Dict[str, Any]) -> Dict[str, List[str]]:
    """Agent -> its planned scope, in the table's order: every component whose row carries the agent's dispatch key. An agent with none has no entry."""
    planned: Dict[str, List[str]] = {}
    for agent, key, _, _ in ROSTER_TABLE:
        scope = [row["component"] for row in table["rows"] if key in row["stride"] or key in row["ai"]]
        if scope:
            planned[agent] = scope
    return planned


def _scope(record: Dict[str, Any]) -> Set[str]:
    return {_fold(name) for name in record["scope"]["components"]}


def batch_counts(records: Dict[str, Dict[str, Any]]) -> Dict[str, int]:
    """Phase 2's six counts (``threat-model-records.md``, "The stage record"): coverage-gap records stay out."""
    lineage = [r for r in records.values() if r["origin"] != "coverage-gap"]
    planned = sum(1 for r in lineage if r["origin"] == "planned")
    retried = sum(1 for r in lineage if r["origin"] == "redispatch")
    return {"planned": planned, "dispatched": planned + retried, "done": sum(1 for r in lineage if r["status"] == "complete"), "retried": retried,
            "split": sum(1 for r in lineage if r["status"] == "superseded"), "exhausted": sum(1 for r in lineage if r["status"] == "unrecovered")}


def _attempts(records: Dict[str, Dict[str, Any]]) -> Dict[str, int]:
    """Each record's attempt: 1 for a planned or coverage-gap record, its parent's plus one for a replacement. A parent that is missing, a cycle and a chain
    past three attempts all count 99, which the lineage rule refuses."""
    attempts: Dict[str, int] = {}
    for start in records:
        depth, current, seen = 1, start, set()
        while records[current]["supersedes"] is not None:
            if current in seen or records[current]["supersedes"] not in records or depth > 3:
                depth = 99
                break
            seen.add(current)
            current = records[current]["supersedes"]
            depth += 1
        attempts[start] = depth
    return attempts


def _lineage_problems(records: Dict[str, Dict[str, Any]]) -> List[str]:
    """Rule 3: supersession agrees in both directions, each replacement set is its parent's split or repeat, and no lineage passes three attempts."""
    bad: List[str] = []
    attempts = _attempts(records)
    for dsp, record in sorted(records.items()):
        parent_id = record["supersedes"]
        if parent_id is not None:
            parent = records.get(parent_id)
            if parent is None or parent["status"] != "superseded" or dsp not in parent["superseded_by"] or parent["agent_type"] != record["agent_type"]:
                bad.append(dsp)
        for child_id in record["superseded_by"]:
            child = records.get(child_id)
            if child is None or child["supersedes"] != dsp:
                bad.append(dsp)
        if attempts[dsp] > 3 or (record["status"] == "superseded" and attempts[dsp] >= 3):
            bad.append(dsp)
        if record["status"] != "superseded":
            continue
        children = [records[c] for c in record["superseded_by"] if c in records]
        scope = _scope(record)
        if attempts[dsp] == 1 and len(scope) >= 2:   # the split: one replacement for each component
            split = [{_fold(c) for c in child["scope"]["components"]} for child in children]
            if len(children) != len(scope) or any(len(part) != 1 for part in split) or set().union(*split) != scope:
                bad.append(dsp)
        elif len(children) != 1 or _scope(children[0]) != scope:   # the repeat
            bad.append(dsp)
    return sorted(set(bad))


def _pair_problems(records: Dict[str, Dict[str, Any]], roots: Dict[str, Dict[str, Any]]) -> Tuple[List[str], List[str]]:
    """Rule 4: ``(roots whose pairs aren't each in exactly one complete record, the records whose lineage ended unrecovered)``."""
    children: Dict[str, List[str]] = {}
    for dsp, record in records.items():
        if record["supersedes"] is not None:
            children.setdefault(record["supersedes"], []).append(dsp)
    short: List[str] = []
    unrecovered: List[str] = []
    for root_id, root in sorted(roots.items()):
        members, queue = [], [root_id]
        while queue:
            current = queue.pop()
            if current in members or current not in records:
                continue
            members.append(current)
            queue.extend(children.get(current, []))
        unrecovered += [m for m in members if records[m]["status"] == "unrecovered"]
        for component in sorted(_scope(root)):
            covering = [m for m in members if records[m]["status"] == "complete" and component in _scope(records[m])]
            if len(covering) != 1:
                short.append(root_id)
                break
    return sorted(set(short)), sorted(set(unrecovered))


# =============================================================================
# The provenance of each finding (FR-N4.5) and the ID map (FR-N4.6; idmap-check §5)
# =============================================================================

def _kept(records: Dict[str, Dict[str, Any]], idmap: Dict[str, Any]) -> List[Tuple[str, int, str]]:
    """Every plain ID of a live record's list, in order: ``(dispatch ID, position, canonical ID)``.
    An entry led by ``=``, ``~`` or ``>`` is not a plain ID: it keeps nothing, and the map's rules refuse it."""
    return [(dsp, position, tp.canonical_finding_id(value))
            for dsp in sorted(idmap["records"]) if dsp in records and records[dsp]["status"] == "complete"
            for position, value in enumerate(idmap["records"][dsp]) if value[0] not in "=~>"]


class Provenance(object):
    """FR-N4.5 and FR-N4.6 over a run: the three classes' counts, renumbered and folded, and the problems that fail it. ``checked`` says of each ID in
    ``checked.json``'s outcomes whether it is resolved."""

    def __init__(self, reference: Dict[str, Any], baseline: Optional[Baseline], records: Dict[str, Dict[str, Any]], idmap: Dict[str, Any],
                 planned_agp: Set[str], checked: Dict[str, bool]) -> None:
        self.reference, self.baseline, self.records, self.idmap, self.planned_agp = reference, baseline, records, idmap, planned_agp
        self.checked = checked
        self.counts = {"recorded": 0, "carried": 0, "rule": 0, "renumbered": 0, "folded": 0}
        self.statuses: Dict[str, str] = {}
        self.map_problems: List[Dict[str, Any]] = []   # idmap_problems' own
        self.prefix_problems: List[str] = []    # finding IDs: a record kept a prefix that its agent is not allowed
        self.entry_problems: List[str] = []     # finding IDs: not exactly one provenance entry
        self.run()

    def run(self) -> None:
        open_rows = self.reference["open"]
        open_ids = {tp.canonical_finding_id(row["id"]) for row in open_rows}
        counts = {dsp: record["count"] for dsp, record in self.records.items() if record["status"] == "complete"}
        self.map_problems = tp.idmap_problems(self.idmap["records"], counts, self.checked, self.planned_agp, open_ids)
        kept_ids = _kept(self.records, self.idmap)
        kept_by: Dict[str, List[str]] = {}
        for dsp, _, found in kept_ids:
            kept_by.setdefault(found, []).append(dsp)
        for row in open_rows:
            canonical = tp.canonical_finding_id(row["id"])
            status = row.get("delta_status") or ("NEW" if kept_by.get(canonical) or self.baseline is None or canonical not in self.baseline.open else "UNCHANGED")
            self.statuses[canonical] = status
        carried = {c for c, s in self.statuses.items() if s in CARRIED_STATUSES and self.baseline is not None and c in self.baseline.open}
        self.prefix_problems = sorted({found for dsp, _, found in kept_ids
                                       if found.partition("-")[0] not in ALLOWED_PREFIXES[self.records[dsp]["agent_type"]]}, key=tp.finding_sort_key)
        for canonical in sorted(open_ids, key=tp.finding_sort_key):
            prefix, status = canonical.partition("-")[0], self.statuses[canonical]
            kept = kept_by.get(canonical, [])
            entries = [("record", dsp) for dsp in kept]
            if status in CARRIED_STATUSES and canonical in carried and not kept:
                entries.append(("baseline", ""))
            if prefix == "AGP" and status == "NEW" and not kept and canonical in self.planned_agp:
                entries.append(("rule", ""))
            valid = len(entries) == 1 and status in tp.DELTA_STATUSES and (
                entries[0][0] != "record" or (status == "NEW" and prefix in ALLOWED_PREFIXES[self.records[entries[0][1]]["agent_type"]]))
            if not valid:
                self.entry_problems.append(canonical)
            elif entries[0][0] == "record":
                self.counts["recorded"] += 1
            elif entries[0][0] == "baseline":
                self.counts["carried"] += 1
            else:
                self.counts["rule"] += 1
        for dsp, position, target in kept_ids:
            local = self.records[dsp]["local_ids"][position] if position < len(self.records[dsp]["local_ids"]) else None
            if local is None:
                continue
            (local_prefix, local_number), (prefix, number) = tp.canonical_finding_id(local).split("-"), target.split("-")
            if local_prefix != prefix:
                self.counts["folded" if FOLDS.get(local_prefix) == prefix else "renumbered"] += 1
            elif local_number != number:
                self.counts["renumbered"] += 1


def reissued(reference: Dict[str, Any], baseline: Optional[Baseline], statuses: Dict[str, str]) -> List[str]:
    """FR-E.19 (ruling B): each NEW finding whose ID the baseline used, or that sits at or below the baseline's mark, in S-2 order. The mark is the
    baseline's, never this run's."""
    if baseline is None:
        return []
    flagged = []
    for row in reference["open"]:
        canonical = tp.canonical_finding_id(row["id"])
        prefix, number = canonical.split("-")
        if statuses.get(canonical) == "NEW" and (canonical in baseline.used or int(number) <= baseline.floor.get(prefix, 0)):
            flagged.append(canonical)
    return sorted(set(flagged), key=tp.finding_sort_key)


# =============================================================================
# The likelihood counts and the calibration advisory (FR-11; pr2 §8)
# =============================================================================

def likelihood_counts(text: str, statuses: Dict[str, str]) -> Dict[str, int]:
    """The six counts: the Likelihood cells of the eight category tables, for the NEW and the carried open findings, ``AGP-`` left out."""
    counts = {"likelihood_%s_%s" % (group, level.lower()): 0 for group in ("new", "carried") for level in LIKELIHOODS}
    for rows in tp.baseline_rows(tachi_parsers, text.encode("utf-8")).values():
        for finding, row in rows.items():
            status = statuses.get(finding)
            group = "new" if status == "NEW" else "carried" if status in CARRIED_STATUSES else None
            name = "likelihood_%s_%s" % (group, row.get("likelihood", "").lower())
            if name in counts and not finding.startswith("AGP-"):
                counts[name] += 1
    return counts


def calibration_advisory(counts: Dict[str, int]) -> Optional[str]:
    """The ``likelihood-calibration`` advisory's fixed text, or ``None`` when a group is too small or the HIGH shares are close. The comparison is in
    integers, so no rounding decides it."""
    new, carried = (sum(counts["likelihood_%s_%s" % (group, level.lower())] for level in LIKELIHOODS) for group in ("new", "carried"))
    high_new, high_carried = counts["likelihood_new_high"], counts["likelihood_carried_high"]
    if min(new, carried) < CALIBRATION_MIN_FINDINGS or 100 * abs(high_new * carried - high_carried * new) < CALIBRATION_GAP_POINTS * new * carried:
        return None
    share_new, share_carried = (_percentages((high, total - high))[0][0] for high, total in ((high_new, new), (high_carried, carried)))
    return ("%d of %d new findings are rated HIGH for likelihood (%s%%), against %d of %d carried findings (%s%%). The difference may be legitimate: "
            "the new findings may be of a different kind. Older ratings may also predate the rubric in "
            ".claude/skills/tachi-shared/references/severity-bands-shared.md. No rating was changed. To check, compare a few HIGH and a few MEDIUM "
            "findings of each group with the rubric." % (high_new, new, share_new, high_carried, carried, share_carried))


# =============================================================================
# The re-assessment pass: the pinned files, the warnings and the notes (Feature 488; pr2 §7a, §9)
# =============================================================================

def pinned_documents(run_dir: str, names: Sequence[str]) -> Tuple[Dict[str, Dict[str, Any]], Optional[Tuple[str, str]]]:
    """``({name: document}, None)`` for the ``PINNED_FILES`` that ``names`` lists, or ``({}, (file, what is wrong))``.

    The plan is the one that ``.tachi-build/threats-md/current.json`` names. Each file is read at its own fixed place, never at a path the plan
    gives, through its loader, and then held to the digest that the plan pinned.
    """
    build = os.path.join(run_dir, tp.BUILD_DIR)
    documents: Dict[str, Dict[str, Any]] = {}
    subject = "threats-md/current.json"
    try:
        pointer = tp.read_document(os.path.join(build, "threats-md", "current.json"), run_dir, tp.POINTER_SCHEMA)
        subject = "threats-md/%s/plan.json" % pointer["plan_id"]
        inputs = tp.read_document(os.path.join(tp.plan_dir(run_dir, "threats-md", pointer["plan_id"]), "plan.json"), run_dir, tp.PLAN_SCHEMA)["inputs"]
        for name in names:
            subject, schema = PINNED_FILES[name]
            path = os.path.join(build, *subject.split("/"))
            if name not in inputs:
                return {}, (subject, "the threats-md plan does not pin it")
            documents[name] = tp.read_document(path, run_dir, schema)
            if tp.file_digest(path) != inputs[name]["sha256"]:
                return {}, (subject, "it changed since the threats-md plan")
    except tp.PartError as exc:
        return {}, (subject, "it is missing" if exc.kind == "missing" else "it is not acceptable (%s)" % _safe(exc.detail, 120))
    return documents, None


def _on_the_passes_baseline(documents: Dict[str, Dict[str, Any]],
                            baseline_path: Optional[str]) -> Tuple[Dict[str, Dict[str, Any]], Optional[Tuple[str, str]]]:
    """``pinned_documents``' result, held to the baseline that the check was given (pr2 §9, ruling 55).

    A baseline's bytes must be the ones whose digest ``checked.json`` holds, and a check with none must follow a run whose ``agp.json`` was made over
    none. Otherwise the pass's warnings and notes would be written over another file.
    """
    if baseline_path is None:
        same = documents["agp_plan"]["baseline_sha256"] is None
    else:
        same = tp.file_digest(baseline_path) == documents["reassess_checked"]["baseline_sha256"]
    if same:
        return documents, None
    return {}, ("the baseline threats.md", "the baseline is not the one that the re-assessment pass was made over")


def _count(number: int, noun: str) -> str:
    return "%d %s%s" % (number, noun, "" if number == 1 else "s")


def _cut_list(head: str, entries: Sequence[Tuple[str, str]], limit: int, where: str = "") -> str:
    """``head``, then each entry behind its separator. Over ``limit``, whole entries are kept while they fit, and ``and <n> more`` (with ``where``)
    counts the rest (pr2 §9)."""
    full = head + "".join(separator + entry for separator, entry in entries)
    if len(full) <= limit:
        return full
    text, kept = head, 0
    for separator, entry in entries:
        if len(text) + len(separator) + len(entry) + len(" and %d more%s" % (len(entries) - kept - 1, where)) > limit:
            break
        text, kept = text + separator + entry, kept + 1
    more = " and %d more%s" % (len(entries) - kept, where)
    return tp.shorten(text, limit - len(more)) + more


def _unassessed_detail(plan: Dict[str, Any], unassessed: Sequence[Dict[str, str]]) -> str:
    """``reassess:unassessed``'s detail: the count, the routes with no usable verdict, and the IDs grouped by reason. One or two such routes take a
    sentence each. Three or more share one, so that every name fits in the detail (pr2 §9)."""
    reasons = {entry["finding_id"]: entry["reason"] for entry in unassessed}
    head = "%s re-assessed and keep%s UNCHANGED. Section 8 lists every one. " % (
        _count(len(reasons), "carried finding") + (" wasn't" if len(reasons) == 1 else " weren't"), "s" if len(reasons) == 1 else "")
    silent: List[Tuple[str, List[str]]] = []
    for dispatch in plan["dispatches"]:
        mine = [entry["finding_id"] for entry in plan["candidates"] if entry["route"] == dispatch["route"]]
        if all(reasons.get(finding) in ("failed", "timed_out", "invalid") for finding in mine):
            silent.append((dispatch["route"], mine))
    if len(silent) >= 3:
        names = [route for route, _ in silent]
        head += "%d agents gave no usable verdict: the %s and %s agents. " % (len(names), ", ".join(names[:-1]), names[-1])
    else:
        for route, mine in silent:
            head += "The %s agent gave no usable verdict (%s, %s). " % (route, REASON_WORDS[reasons[mine[0]]], _count(len(mine), "finding"))
    entries: List[Tuple[str, str]] = []
    for reason in tp.UNASSESSED_REASONS:
        ids = [finding for finding, why in reasons.items() if why == reason]   # ``checked.json`` lists them in finding-ID order
        entries += [("; " if entries else "", "%s: %s" % (REASON_WORDS[reason], ids[0]))] if ids else []
        entries += [(", ", finding) for finding in ids[1:]]
    return _cut_list(head, entries, 500)


def _unnamed_detail(lines: Sequence[int]) -> str:
    """``arch-change:unnamed-lines``'s detail, its line numbers as ``tachi_parts.line_list`` prints them."""
    entries: List[Tuple[str, str]] = []
    for label, numbers in (("line", sorted(n for n in lines if n > 0)), ("baseline line", sorted(-n for n in lines if n < 0))):
        if numbers:
            entries.append(("; " if entries else "", "%s%s %d" % (label, "" if len(numbers) == 1 else "s", numbers[0])))
            entries += [(", ", str(number)) for number in numbers[1:]]
    head = "%s of the architecture file name%s no known component: " % (_count(len(lines), "changed line"), "s" if len(lines) == 1 else "")
    return _cut_list(head, entries, 500)


def pass_warnings(run_dir: str, baseline_dir: str, plan: Dict[str, Any], checked: Dict[str, Any]) -> List[Dict[str, str]]:
    """The pass's three warnings, in pr2 §9's order: the work that tachi couldn't do."""
    warnings = []
    if checked["unassessed"]:
        warnings.append(tp.record_warning("reassess:unassessed", _unassessed_detail(plan, checked["unassessed"])))
    if plan["facts"]["unnamed_lines"]:
        warnings.append(tp.record_warning("arch-change:unnamed-lines", _unnamed_detail(plan["facts"]["unnamed_lines"])))
    if plan["facts"]["state"] == "unknown":
        unusable = rules.architecture_change(rules.architecture_copy(run_dir), rules.architecture_copy(baseline_dir), []).unusable
        warnings.append(tp.record_warning("arch-change:not-checked", "the architecture file couldn't be compared (%s), so text changes weren't checked"
                                          % UNUSABLE_COPIES.get(unusable, UNUSABLE_COPIES["both"])))
    return warnings


def label_warnings(text: str, inventory: Dict[str, Any]) -> List[Dict[str, str]]:
    """``trust-label:differs``, one for each zone that both Section 2 and the inventory hold and label differently, compared by ``name_key``."""
    labels = {rules.name_key(zone["name"]): zone["trust_level"] for zone in inventory["trust_zones"]}
    warnings = []
    for row in tachi_parsers.parse_scope_data(text)["trust_boundaries"]:
        label = labels.pop(rules.name_key(row["zone"]), None)   # a zone's first row
        if label is not None and rules.name_key(row["trust-level"]) != rules.name_key(label):
            warnings.append(tp.record_warning("trust-label:differs", "zone %s: Section 2 says '%s' and the inventory says '%s'"
                                              % (_safe(row["zone"], 120), _safe(row["trust-level"], 140), _safe(label, 140))))
    return warnings


def _fell(old: Dict[str, str], fields: Dict[str, str]) -> List[str]:
    """What an UPDATED finding's verdict lowered: each of likelihood, impact and the matrix's risk level that is below the baseline row's."""
    fallen = [(name, old.get(name), fields.get(name, old.get(name))) for name in ("likelihood", "impact")]
    levels = tp.THREATS_MD_LEVELS   # low to high
    said = ["%s %s to %s" % (name, was, now) for name, was, now in fallen if was in levels and levels.index(now) < levels.index(was)]
    if all(now in levels for _, _, now in fallen) and old.get("risk_level") in tp.RISK_LEVELS:
        risk = tp.risk_level(fallen[0][2], fallen[1][2])
        if tp.RISK_LEVELS.index(risk) > tp.RISK_LEVELS.index(old["risk_level"]):   # high to low
            said.append("risk %s to %s" % (old["risk_level"], risk))
    return said


def pass_notes(text: str, baseline_text: str, checked: Dict[str, Any]) -> List[Dict[str, str]]:
    """``reassess:lowered`` and ``reassess:resolved``: what the pass decided (pr2 §9). A resolved finding's component, old risk level and reason are
    Section 4c's of this run."""
    rows = {finding: row for table, found in tp.baseline_rows(tachi_parsers, baseline_text.encode("utf-8")).items() if table != "actions"
            for finding, row in found.items()}
    shown = {tp.canonical_finding_id(row["id"]): row for row in tachi_parsers.parse_resolved_findings(text) if tp.id_matches("finding", row["id"])}
    lowered: List[str] = []
    resolved: List[str] = []
    for finding in sorted(checked["outcomes"], key=tp.finding_sort_key):
        outcome = checked["outcomes"][finding]
        if outcome["outcome"] == "updated":
            fallen = _fell(rows.get(finding, {}), outcome["fields"])
            lowered += ["%s %s" % (finding, ", ".join(fallen))] if fallen else []
        elif outcome["outcome"].startswith("resolved:"):
            row = shown.get(finding, {})
            reason = str(row.get("resolution_reason") or outcome.get("reason") or outcome["outcome"]).strip()
            reason = reason[:-1] if reason.endswith(".") else reason   # no full stop before the "; " that joins the entries (§9's form)
            resolved.append("%s (%s, was %s): %s" % (finding, _safe(row.get("component") or outcome["component"], 200),
                                                     _safe(row.get("risk_level") or rows.get(finding, {}).get("risk_level") or "unknown", 20),
                                                     _safe(reason, 600)))
    notes = []
    for code, entries, what, where in (("reassess:lowered", lowered, "rated lower", ", listed in Section 8"),
                                       ("reassess:resolved", resolved, "resolved", ", listed in Section 4c")):
        if entries:
            head = "%s %s %s: " % (_count(len(entries), "finding"), "was" if len(entries) == 1 else "were", what)
            notes.append({"code": code, "detail": _cut_list(head, [("; " if number else "", entry) for number, entry in enumerate(entries)], 2000, where)})
    return notes


# =============================================================================
# The links: a NEW finding that may repeat a carried one (F-511; contracts/links.md §8)
# =============================================================================

def _unchecked_detail(unchecked: Sequence[str], new: int) -> str:
    """``links:unchecked``'s detail: the count and the IDs in numeric order. Over 2,000 characters it keeps whole IDs and ends ``and <n> more``."""
    ids = sorted(unchecked, key=tp.finding_sort_key)
    one = len(ids) == 1
    subject = "The one NEW finding wasn't" if new == 1 else "%d of the %d NEW findings %s" % (len(ids), new, "wasn't" if one else "weren't")
    head = "%s checked for a carried finding that %s may repeat: " % (subject, "it" if one else "they")
    full = head + ", ".join(ids) + ". Read %s beside the carried findings of %s component." % (("it", "its") if one else ("them", "their"))
    return full if len(full) <= 2000 else _cut_list(head, [(", " if number else "", found) for number, found in enumerate(ids)], 2000)


def link_events(run_dir: str, plan_id: str, text: str) -> Tuple[List[Dict[str, str]], List[Dict[str, str]]]:
    """``(warnings, notes)`` for the links of a baseline run, from ``threats.md`` and the link step's ``checked.json``.

    With no split line, or with the total failure's, ``links:not-proposed`` is all there is. A ``checked.json`` that is missing or doesn't load is
    then ``links:mismatch``, never an error."""
    findings = tp.link_findings(tachi_parsers, text.encode("utf-8"))
    new = sum(1 for row in findings.values() if row["status"] == "NEW")
    if not new:
        return [], []
    line, block, rows = tp.links_block(text)
    if line is None or line.startswith(tp.LINKS_NOT_PROPOSED):
        return [tp.record_warning("links:not-proposed", "%s Read %s beside the carried findings of its component. The findings themselves aren't "
                                  "affected." % (tp.render_links(findings, new)[0], "it" if new == 1 else "each"))], []
    mismatch = tp.record_warning("links:mismatch", "The links in Section 8 don't match the links that were checked, so don't rely on them in this "
                                                   "run. The findings themselves aren't affected.")
    try:
        checked = tp.read_document(os.path.join(tp.plan_dir(run_dir, THREAT_MODEL, plan_id), "links", "checked.json"), run_dir,
                                   tp.LINKS_CHECKED_SCHEMA)
    except tp.PartError:
        return [mismatch], []
    agrees = (line, block) == tp.render_links(findings, new, checked["links"], len(checked["unchecked"])) and not tp.link_problems(rows, findings)[1]
    lines = text.split("\n")   # a table in another form isn't read, so Section 8 may hold no such heading but the block's own
    section = itertools.takewhile(lambda held: not held.startswith("## "), lines[lines.index("## 8. Delta Summary") + 1:])   # the line is under it
    agrees = agrees and list(section).count("### Possible Repeats") == (block is not None)
    notes = []
    dropped = checked["dropped"]
    if dropped:
        rules_said = ", ".join("%s %d" % (rule, sum(entry["rule"] == rule for entry in dropped))
                               for rule in tp.LINK_RULES if any(entry["rule"] == rule for entry in dropped))
        notes.append({"code": "links:dropped", "detail": "%s about links broke a rule and %s left out: %s. The findings themselves aren't affected."
                      % (_count(len(dropped), "answer"), "was" if len(dropped) == 1 else "were", rules_said)})
    if checked["unchecked"]:
        notes.append({"code": "links:unchecked", "detail": _unchecked_detail(checked["unchecked"], new)})
    return ([] if agrees else [mismatch]), notes


# =============================================================================
# Section 6 (FR-E.10)
# =============================================================================

def _level(text: Any) -> Optional[str]:
    return _LEVELS.get(" ".join(str(text or "").split()).casefold())


def _layer_number(text: Any) -> int:
    found = _LAYER.match(str(text or "").strip())
    return int(found.group(1)) if found else 0


def _table(text: str, column: str) -> Optional[List[Dict[str, str]]]:
    """The first table of Section 6 whose header has ``column``, or ``None`` when the section or the table is missing."""
    start = tachi_parsers.match_heading(_SECTION_6, text, outside_fences=True)
    if start is None:
        return None
    lines = text.split("\n")
    end = len(lines)
    for index, line in tachi_parsers._unfenced_lines(lines[start + 1:]):
        if _H2.match(line.rstrip("\r")):
            end = start + 1 + index
            break
    rows = tachi_parsers._find_table_with_column("\n".join(lines[start:end]), lines[start].strip(), column)
    return rows or None


def _percentages(counts: Sequence[int]) -> Tuple[List[Decimal], List[Decimal]]:
    """``(plain, shared)``: each count's share of the total in tenths of a percent, rounded half up, and the same shares by largest remainder, which sum
    to 100.0 (ties to the earlier row). A model rounds either way, so a cell that equals either is right."""
    total = sum(counts)
    if total == 0:
        zero = [Decimal("0.0") for _ in counts]
        return zero, list(zero)
    plain = [(Decimal(100 * c) / Decimal(total)).quantize(Decimal("0.1"), ROUND_HALF_UP) for c in counts]
    base = [1000 * c // total for c in counts]
    for index in sorted(range(len(counts)), key=lambda i: (-(1000 * counts[i] % total), i))[:1000 - sum(base)]:
        base[index] += 1
    return plain, [Decimal(b) / Decimal(10) for b in base]


def _group_rows(text: str) -> Dict[str, Dict[str, str]]:
    start = tachi_parsers.match_heading(_SECTION_4A, text)
    if start is None:
        return {}
    rows: Dict[str, Dict[str, str]] = {}
    for row in tachi_parsers.parse_markdown_table(text, start_line=start):
        cells = list(row.values())
        if cells:
            rows.setdefault(cells[0], row)
    return rows


def section_6_mismatches(text: str, reference: Dict[str, Any], groups: Sequence[Dict[str, Any]]) -> List[str]:
    """FR-E.10: each cell of Section 6's risk table and layer table that disagrees with the reference set, as a detail for ``section6:mismatch``.

    The counts are deduplicated, as ``output-schemas.md`` has them: a correlation group is one unit at its group risk level, in the layer of its component
    (Section 4a's cells; the layers of :func:`tachi_parsers.parse_finding_layers` and ``component_layers``, pr2 §6), and the raw count follows in
    parentheses where it differs. A zero-finding layer row's state is
    ``classify_maestro_coverage_state``'s reading of the cell (ADR-047 D2), never a re-derivation from Section 1."""
    layers_of = tachi_parsers.parse_finding_layers(text)
    by_component = tachi_parsers.component_layers(text)   # None: Section 1 has no layer column, and each finding's own rows hold its layer
    risk_of: Dict[str, str] = {}
    layer_of: Dict[str, int] = {}
    for row in reference["open"]:
        canonical = tp.canonical_finding_id(row["id"])
        risk_of[canonical] = _level(row["risk_level"]) or "Note"
        layer_of[canonical] = _layer_number(layers_of.get(canonical))   # no entry, and `Unclassified`, count as no layer
    group_of = {member: group for group in groups for member in group["members"] if member in risk_of}
    cells = _group_rows(text)
    units: List[Tuple[str, int]] = []
    done: Set[str] = set()
    for canonical in sorted(risk_of, key=tp.finding_sort_key):
        group = group_of.get(canonical)
        if group is None:
            units.append((risk_of[canonical], layer_of[canonical]))
        elif group["group_id"] not in done:
            done.add(group["group_id"])
            row = cells.get(group["group_id"], {})
            risk = _level(row.get("Risk Level")) or max((risk_of[m] for m in group["members"] if m in risk_of), key=lambda lv: tp.RISK_LEVELS[::-1].index(lv))
            own = 0 if by_component is None else _layer_number(by_component.get(_fold(row.get("Component", ""))))
            units.append((risk, own or layer_of[group["primary"]]))
    mismatches: List[str] = []

    def disagree(table: str, row: str, column: str, cell: str, expected: str) -> None:
        mismatches.append("%s, %s, %s: the cell says '%s' and the reference set gives '%s'" % (table, _safe(row, 30), column, _safe(cell, 40), expected))

    levels = list(tp.RISK_LEVELS)
    deduplicated = [sum(1 for risk, _ in units if risk == level) for level in levels]
    raw = [sum(1 for risk in risk_of.values() if risk == level) for level in levels]
    plain, shared = _percentages(deduplicated)
    rows = _table(text, "Risk Level")
    if rows is None:
        mismatches.append("Risk Summary, the risk table: it is missing, so no count could be compared")
    else:
        found = {" ".join(row.get("Risk Level", "").split()).casefold(): row for row in rows}
        wanted = [(level, deduplicated[i], raw[i], i) for i, level in enumerate(levels)] + [("Total", sum(deduplicated), sum(raw), None)]
        for label, count, original, index in wanted:
            row = found.get(label.casefold())
            if row is None:
                disagree("Risk Summary", label, "row", "(missing)", "%d" % count)
                continue
            expected = str(count) if count == original else "%d (%d raw)" % (count, original)
            match = _COUNT_CELL.fullmatch(row.get("Count", "").strip())
            raw_ok = match is not None and (count == original if match.group(2) is None else int(match.group(2)) == original)
            if match is None or int(match.group(1)) != count or not raw_ok:
                disagree("Risk Summary", label, "Count", row.get("Count", ""), expected)
            percent = _PERCENT_CELL.fullmatch(row.get("Percentage", "").strip())
            wants = [Decimal("100.0")] if index is None else [plain[index], shared[index]]
            if percent is None or Decimal(percent.group(1)) not in wants:
                disagree("Risk Summary", label, "Percentage", row.get("Percentage", ""), "%s%%" % wants[-1])
    per_layer = {number: [risk for risk, layer in units if layer == number] for number in range(0, 8)}
    layer_rows = _table(text, "MAESTRO Layer")
    if layer_rows is None:
        mismatches.append("Risk Summary, the layer table: it is missing, so no count could be compared")
        return mismatches
    found_layers: Dict[int, Dict[str, str]] = {}
    for row in layer_rows:
        name = row.get("MAESTRO Layer", "").strip()
        number = _layer_number(name) or (0 if name.casefold().startswith("unclassified") else -1)
        if number >= 0:
            found_layers.setdefault(number, row)
    for number in range(0, 8):
        members = per_layer[number]
        label = "L%d" % number if number else "Unclassified"
        row = found_layers.get(number)
        highest = max(members, key=lambda lv: tp.RISK_LEVELS[::-1].index(lv)) if members else None
        if row is None:
            if members:
                disagree("Layer table", label, "row", "(missing)", "%d" % len(members))
            elif number:
                disagree("Layer table", label, "row", "(missing)", "0")
            continue
        cell = row.get("Finding Count", "").strip()
        severity = row.get("Highest Severity", "").strip()
        counted = int(cell) if re.fullmatch(r"[0-9]{1,6}", cell) else None
        if counted != len(members):
            disagree("Layer table", label, "Finding Count", cell, str(len(members)))
            continue
        state = tachi_parsers.classify_maestro_coverage_state(counted, severity)
        if members and (state != "findings" or _level(severity) != highest):
            disagree("Layer table", label, "Highest Severity", severity, str(highest))
        elif not members and (state == "findings" or _level(severity) is not None):
            disagree("Layer table", label, "Highest Severity", severity, "a zero-finding state")
    return mismatches


# =============================================================================
# The check
# =============================================================================

def _ids(ids: Sequence[str]) -> str:
    """D12's naming of IDs: the first 20, then a count."""
    shown = ", ".join(ids[:MAX_LISTED])
    return "%d involved: %s%s" % (len(ids), shown, "" if len(ids) <= MAX_LISTED else ", and %d more" % (len(ids) - MAX_LISTED))


def _error(code: str, what: str, ids: Sequence[str], finding_ids: bool, remedy: str = REMEDY) -> Dict[str, Any]:
    ordered = sorted(set(ids), key=tp.finding_sort_key) if finding_ids else sorted(set(ids))
    message = tp.shorten("%s (%s)" % (what, _ids(ordered)), 1900)
    return {"code": code, "message": message, "finding_ids": ordered[:MAX_LISTED] if finding_ids else [], "remedy": remedy}


def _map_error(problems: Sequence[Dict[str, Any]]) -> Dict[str, Any]:
    """idmap-check §5: the rules broken, in §2's order, then the problems' dispatches and the findings of the problems that have none. ``finding_ids`` holds
    the findings that the problems name. A list's own problem, with a dispatch and no position, names none."""
    broken = sorted({p["rule"] for p in problems}, key=tp.IDMAP_RULES.index)
    dispatches = sorted({p["dispatch"] for p in problems if p["dispatch"] is not None}, key=tp.dispatch_sort_key)
    loose = sorted({p["value"] for p in problems if p["dispatch"] is None}, key=tp.finding_sort_key)
    named = {tp.canonical_finding_id(p["value"].lstrip("=~>")) for p in problems if p["dispatch"] is None or p["position"] is not None}
    what = "the ID map breaks %s (%s)" % (", ".join(broken), "; ".join(_ids(ids) for ids in (dispatches, loose) if ids))
    return {"code": "provenance", "message": tp.shorten(what, 1900), "finding_ids": sorted(named, key=tp.finding_sort_key)[:MAX_LISTED], "remedy": REMEDY}


def _first_error(data: Records, reference: Dict[str, Any], provenance: Optional[Provenance], planned: Optional[Dict[str, List[str]]],
                 unpinned: Optional[Tuple[str, str]]) -> Optional[Dict[str, Any]]:
    """The first failed rule, in D12's order, or ``None``."""
    if not data.record_stems and not data.listing_problems:
        return _error("no-records", "the run has no dispatch records", [], False, REINSTALL)
    if data.problems:
        return _error("envelope", "%d problem%s with the records, briefs, Phase 1 tables or ID map; first: %s" % (
            len(data.problems), "" if len(data.problems) == 1 else "s", data.problems[0]), data.involved, False)
    records = data.records
    assert planned is not None and provenance is not None
    found = {r["agent_type"]: r for r in records.values() if r["origin"] == "planned"}
    plans = [r for r in records.values() if r["origin"] == "planned"]
    wrong = [r["dispatch_id"] for r in plans if r["agent_type"] not in planned or _scope(r) != {_fold(c) for c in planned[r["agent_type"]]}]
    wrong += [r["dispatch_id"] for r in plans if [p for p in plans if p["agent_type"] == r["agent_type"]][1:]]
    missing = sorted(agent for agent in planned if agent not in found)
    if wrong or missing:
        return _error("completeness", "the planned records are not the planned set: %s" % (
            "no planned record for %s" % ", ".join(missing) if missing else "a planned record's agent or scope is not the planned one"),
            sorted(set(wrong)) or missing, False)
    lineage = _lineage_problems(records)
    if lineage:
        return _error("lineage", "supersession disagrees, a replacement set is neither a split nor a repeat, or a lineage passes three attempts", lineage, False)
    short, unrecovered = _pair_problems(records, {r["dispatch_id"]: r for r in plans})
    if short or unrecovered:
        return _error("completeness", "a planned (agent, component) pair is not in exactly one complete record of its lineage%s" % (
            ", and a lineage ended unrecovered" if unrecovered else ""), sorted(set(short) | set(unrecovered)), False)
    if not any(r["status"] == "complete" for r in records.values()):
        return _error("completeness", "the run has no live record", sorted(records), False)
    if unpinned is not None:   # ahead of the findings' own rules, which read ``agp.json``
        return _error("provenance", "a file that the threats-md plan pins can't be taken: %s" % unpinned[1], [unpinned[0]], False)
    if provenance.map_problems:
        return _map_error(provenance.map_problems)
    if provenance.prefix_problems:
        return _error("provenance", "a dispatch record keeps a finding in a prefix that its agent is not allowed", provenance.prefix_problems, True)
    if provenance.entry_problems:
        return _error("provenance", "a finding does not have exactly one provenance entry (a dispatch record, a baseline carry-forward or a named rule)",
                      provenance.entry_problems, True)
    return None


def _check(run_dir: str, plan_id: str, handoff: str, baseline_path: Optional[str]) -> int:
    text = _read_markdown(os.path.join(run_dir, THREATS), THREATS)
    reference = _reference(text, THREATS)
    _refuse_forbidden(reference)
    baseline_text = _read_markdown(baseline_path, "the baseline") if baseline_path is not None else None
    baseline = Baseline(baseline_text, "the baseline") if baseline_text is not None else None
    data = Records(run_dir)
    data.load()
    data.envelope()
    planned = planned_set(data.table) if data.table is not None else None
    names = ("agp_plan",) if baseline is None else tuple(PINNED_FILES)
    pinned, unpinned = pinned_documents(run_dir, names)
    if unpinned is None:
        pinned, unpinned = _on_the_passes_baseline(pinned, baseline_path)
    planned_agp = {entry["id"] for entry in pinned["agp_plan"]["new"]} if "agp_plan" in pinned else set()
    outcomes = pinned["reassess_checked"]["outcomes"] if "reassess_checked" in pinned else {}
    checked = {found: entry["outcome"].startswith("resolved:") for found, entry in outcomes.items()}
    provenance = Provenance(reference, baseline, data.records, data.idmap, planned_agp, checked) if data.idmap is not None else None
    counts = {name: 0 for name in tp.THREAT_MODEL_COUNTS}
    counts["open"], counts["resolved"] = len(reference["open"]), len(reference["resolved"])
    if provenance is not None:
        counts.update(provenance.counts)
    statuses = provenance.statuses if provenance is not None else {tp.canonical_finding_id(r["id"]): r.get("delta_status") or "NEW" for r in reference["open"]}
    flagged = reissued(reference, baseline, statuses)
    counts["reused-id"] = len(flagged)
    counts.update(likelihood_counts(text, statuses))
    calibration = calibration_advisory(counts) if baseline is not None else None
    advisories = [] if calibration is None else [{"code": "likelihood-calibration", "detail": calibration}]
    warnings: List[Dict[str, str]] = []
    for dsp, record in sorted(data.records.items()):
        if record["origin"] == "coverage-gap" and record["status"] == "unrecovered":
            warnings.append(tp.record_warning("coverage-gap:unrecovered:%s" % record["reason"], "%s, component %s" % (dsp, _safe(record["scope"]["components"][0], 120))))
    open_ids = [tp.canonical_finding_id(row["id"]) for row in reference["open"]]
    correlation = tachi_parsers.parse_correlation_groups(text, open_ids)
    for detail in section_6_mismatches(text, reference, correlation["groups"]):
        warnings.append(tp.record_warning("section6:mismatch", detail))
    if flagged:
        warnings.append(tp.record_warning("id:reissued", "%d NEW finding%s reuse%s an ID of the baseline or sit%s at or below its high-water mark; %s" % (
            len(flagged), "" if len(flagged) == 1 else "s", "s" if len(flagged) == 1 else "", "s" if len(flagged) == 1 else "", ", ".join(flagged[:MAX_LISTED]) + (
                "" if len(flagged) <= MAX_LISTED else ", and %d more" % (len(flagged) - MAX_LISTED)))))
    if correlation["repeated"]:
        repeated = [item["id"] for item in correlation["repeated"]]
        warnings.append(tp.record_warning("correlation-member-repeated", "%d finding%s listed by two or more correlation groups; %s" % (
            len(repeated), "" if len(repeated) == 1 else "s", ", ".join(repeated[:MAX_LISTED]) + ("" if len(repeated) <= MAX_LISTED else ", and %d more" % (len(repeated) - MAX_LISTED)))))
    link_warnings, link_notes = link_events(run_dir, plan_id, text) if baseline is not None else ([], [])
    warnings += link_warnings   # ahead of the pass's, in the closed list's order
    if "reassess_checked" in pinned:
        warnings += pass_warnings(run_dir, os.path.dirname(baseline_path), pinned["reassess_plan"], pinned["reassess_checked"])
        if pinned["reassess_plan"]["facts"]["state"] == "unchanged" and any(s == "NEW" and not f.startswith("AGP-") for f, s in statuses.items()):
            advisories.append({"code": "architecture:unchanged", "detail": UNCHANGED_NOTE})
        advisories += pass_notes(text, baseline_text, pinned["reassess_checked"])
    advisories += link_notes
    if data.inventory is not None:
        warnings += label_warnings(text, data.inventory)
    error = _first_error(data, reference, provenance, planned, unpinned)
    document = {"schema": tp.HANDOFF_SCHEMA, "check": "provenance", "plan_id": plan_id,
                "status": "fail" if error else ("warn" if warnings else "pass"), "counts": counts,
                "batches": batch_counts(data.records), "warnings": warnings[:1000], "error": None}
    if error is not None:
        error["message"] = tp.shorten("%s: %s" % (STAGE, error["message"]), 2000)
        document["error"] = error
    if advisories:
        document["advisories"] = advisories
    tp.validate_check_handoff(document)
    try:
        os.makedirs(handoff, exist_ok=True)
        tp.atomic_write(os.path.join(handoff, "provenance.json"), tp.dump_json(document))
    except OSError as exc:
        raise _stop(2, "checks/provenance.json could not be written (%s)" % (exc.strerror or "error"), "re-run the command") from None
    sys.stdout.write(tp.dump_json({"status": document["status"], "counts": counts, "batches": document["batches"], "warnings": document["warnings"],
                                   "advisories": advisories, "error": document["error"]}))
    if error is not None:
        raise _stop(4, error["message"][len(STAGE) + 2:], error["remedy"])
    for warning in warnings:
        sys.stderr.write("WARNING %s: %s\n" % (warning["code"], warning["detail"]))
    for advisory in advisories:
        sys.stderr.write("NOTE %s: %s\n" % (advisory["code"], advisory["detail"]))
    return 5 if warnings else 0


def _run(args: argparse.Namespace) -> int:
    run_dir = tp.directory_argument(STAGE, args.run_dir, option="--run-dir", code=2)   # cli.md gives this check no exit 1
    tp.plan_id_argument(STAGE, args.plan)
    handoff = _handoff_directory(run_dir, args.plan)
    return _check(run_dir, args.plan, handoff, None if args.no_baseline else os.path.abspath(args.baseline))


def _build_parser() -> argparse.ArgumentParser:
    parser = tp.build_parser(RENDERER, "Check a compiled threat model's provenance and completeness, its Section 6 and its IDs (F-374, ADR-050 D12).",
                             out=False, plan=False)
    parser.add_argument("--run-dir", required=True, help="the run's output directory; everything is read from it, and the hand-off is written under it")
    parser.add_argument("--plan", required=True, help="the run-level plan ID, for the check's hand-off file")
    baseline = parser.add_mutually_exclusive_group(required=True)
    baseline.add_argument("--baseline", help="the baseline run's threats.md")
    baseline.add_argument("--no-baseline", action="store_true", help="a stateless run: no baseline")
    return parser


def main(argv: Optional[List[str]] = None) -> int:
    return tp.run_entry(STAGE, RENDERER, _build_parser().parse_args(argv), _run, option="--run-dir")


if __name__ == "__main__":  # pragma: no cover  (a process alone shows it: test_threat_model_checks.py's last test)
    sys.exit(main())
