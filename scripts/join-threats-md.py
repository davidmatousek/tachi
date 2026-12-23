#!/usr/bin/env python3
"""Join the ``threats-md`` parts into ``threats.md`` (F-374; ADR-050 D3, D4, D6 item O-beta, D15).

The orchestrator compiles the threat model in its own context (C-7), writes a section manifest after Phase 4 and then writes the model's rows, one
table to a part, and this script lays the whole file out around them. It runs once, after ``tachi-stage.py reconcile`` exits 0 for the ``threats-md``
stage:

    python3 scripts/join-threats-md.py --out DIR --plan ID --plan-digest HEX

The order is D4's. It checks the plan (its pointer and digest, every input and batch input, and that every batch is ``done``), reads the manifest at
its fixed path, ``{out}/.tachi-build/sections.json``, and re-validates it, then re-validates every part it joins against its batch input's units. It
refuses a plan whose batches don't cover exactly the rows and findings that the manifest names. It writes the file to ``<plan_id>/staged/``, reads it
back from disk and checks it, and only when every check passes does it move the file onto ``{out}/threats.md`` with ``os.replace``. It then writes the
``threats-md`` stage record. A check that fails leaves the canonical file as it was.

**What the model writes, and what is written here (item O-beta).** A part holds the rows of one table, under the table's closed keys, and nothing in it
is markdown. This script writes everything that isn't a row: the frontmatter (from the manifest, in the template's shape, ``schema_version`` 1.4), the
title, every heading, header and separator row, the fixed tables (Section 3's and Section 4's prefix tables, the 3x3 risk matrix of Sections 3 and 6)
and the notes that the contract lists, each printed only in its state. It writes no other prose of the model's, and nothing of Phase 3.5's outcome record, the
populator's block or the two body lines (FR-E.18's carrier and the ID mark): their scripts upsert those after the join. Section 7's rows are sorted by
risk level, Critical first, then in the order the findings appear in Sections 3 and 4, and its Category cell is a function of the ID. IDs are written
as the manifest spells them and compared in canonical form.

**What code decides here (Feature 488; pr2 §2, §3, §4, §7, §7a).** A run with a baseline also pins the pass's ``reassess/plan.json`` and
``reassess/checked.json`` (``reassess_plan``, ``reassess_checked``), and ``checked.json`` decides each carried finding's fate. Parts that disagree with it
(an item's status, the manifest's open or resolved set, the new ``AGP-`` findings) are exit 2. Over the carried rows this script writes the updated fields,
with the risk level from the matrix, and the component's name; in Section 4c it writes each reason; and in Section 8, the findings carried without being
re-assessed and each updated one. With neither pass file pinned, ``agp.json`` alone decides the ``AGP-`` findings, and no other is checked. The plan pins ``phase1/layers.json``, ``phase1/inventory.json`` and
``phase1/agp.json`` (``layers``, ``inventory``, ``agp_plan``). From them this script writes each MAESTRO Layer cell, classifies every finding's agentic
pattern over its joined text (an ``AGP-`` row's is the planned or the carried one), and writes Section 4b, Risk by MAESTRO Layer and Finding Lifecycle,
which no part holds. A planned ``AGP-`` finding's cells are held to the plan's (exit 2), and only then is its ``Related:`` line appended.

**Escaping (D3).** Every cell takes the cell sink, and every ``#`` in it is also written ``&#35;``, in the same pass, so that a cell that quotes
``## 7. Recommended Actions`` can't stand in for the heading that the reference-set reader finds by substring. Each row is written ``| cell | ... |``
with a space on each side of every delimiter, so a cell that ends in a backslash can't escape the pipe that closes it (S1P-A21: Section 7's readers
read GitHub's ``\\|`` as a pipe in a cell). A character that ``tachi_parts.forbidden_character`` returns never reaches a cell: the manifest's strings
and every part's values are refused at intake with exit 2 (S1P-A18), and the staged file is checked for one again.

**What is checked from disk (exit 4).** The staged file, read back through ``tachi_parsers.parse_reference_set``, must give exactly the manifest's open
IDs, each once and spelled as the manifest spells it, and exactly its resolved IDs (none when the run has no baseline), each with the values that its
item holds, under the reader's own normalization. Those values are compared with the validated items, the sources, and never with a second read of the
file by the same reader (P1-4, KB 22). The file must also hold no forbidden character, and end with this script's provenance stamp. Heading order and
the headers are constants, which a drift test pins against the template, so they are not checked at run time.

Exit codes are ``contracts/cli.md``'s: 0 done, 1 the plan, the manifest or a part is missing (or ``--out`` is no directory), 2 a validation or guard
failure (a digest or pointer mismatch, a batch that isn't done, a manifest or part that fails re-validation, a plan that doesn't match the manifest, a
forbidden character in an input), 4 a check on the staged file failed or a file could not be written. A failure prints D4's four-line message on stderr.
Stdout is one JSON object, ``{"record", "counts"}``.

**Carried rows (C-1; ADR-050 rev. 4, S1P-A147, S1P-PM20).** An ``UNCHANGED`` or ``UPDATED`` item of a category table or Section 7, and a Section 4c item, may be in the reference form
(``tachi_parts.THREATS_MD_REFERENCE_KEYS``). Its other cells are copied here from the baseline ``threats.md`` that the plan pins (``BASELINE_INPUT``, a
digest-checked input), from the row of the same ID in the same kind of table, read through ``parse_markdown_table`` and ``parse_reference_set`` and so
under the reader's normalization and no other: no cell is re-scored, re-worded, trimmed or re-derived. The rows are read by ``tachi_parts.baseline_rows``,
the one reader that ``reconcile`` and ``baseline-index`` use too. ``reconcile`` has already marked a part ``invalid`` for an item with no usable baseline row
(and retried it in the full form), so an ID with no usable row here (or a plan with no baseline) is a backstop: exit 2, naming the item and "no baseline row".
The exit-4 check adds a clause: every carried cell of an ``UNCHANGED`` or ``UPDATED`` item that has a baseline row, in either form, is read back from the staged
file and equals the baseline's, except the cells that ``checked.json`` writes over it (``tachi_parts.overlaid_keys``).

Nothing here reads the clock except the stage record's ``finished_utc``. The input digest of the stamp covers the digest of every pinned input, by the
plan's name for it, the plan's parameters and the accepted parts' items in plan order, and never the plan ID, so the file is byte-stable across plans
(NFR-2). Standard library plus the shared helpers, and Python 3.9 syntax.
"""
from __future__ import annotations

import sys

if sys.version_info < (3, 9):  # the floor, checked before any other import (ADR-050 D4, S-11)
    sys.stderr.write("join-threats-md.py needs Python 3.9 or later (found %d.%d.%d)\n" % tuple(sys.version_info[:3]))
    sys.exit(2)

import argparse
import json
import os
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

sys.dont_write_bytecode = True  # no bytecode cache for the local imports below (ADR-049 D8)
SCRIPTS_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, SCRIPTS_DIR)

import tachi_maestro_rules as rules  # noqa: E402
import tachi_parsers  # noqa: E402
import tachi_parts as tp  # noqa: E402

STAGE = "threats-md"
RENDERER = "join-threats-md.py"  # the stamp's name: the installed file name, as a literal (contracts/cli.md)
MD = "threats.md"
MANIFEST = "sections.json"
SCHEMA_VERSION = "1.4"  # D15: threats.md stays 1.4
TITLE = "# Threat Model Report"
BASELINE_INPUT = "baseline_threats"  # the name of the plan's digest-checked input that holds the baseline threats.md (tachi-stage.py plan --stage threats-md)

# The eight tables of Sections 3 and 4, in order: a finding is placed in one by its prefix, and Section 7's Category cell is the table's title.
FINDING_TABLES = [section for section in tp.THREATS_MD_SECTIONS if section.keyed == "prefixes"]
CATEGORY_TITLES = {"spoofing": "Spoofing", "tampering": "Tampering", "repudiation": "Repudiation", "information_disclosure": "Information Disclosure",
                   "denial_of_service": "Denial of Service", "elevation_of_privilege": "Elevation of Privilege", "agentic": "Agentic", "llm": "LLM"}
TABLE_OF_PREFIX = {prefix: (index, section.key) for index, section in enumerate(FINDING_TABLES) for prefix in section.prefixes}
CARRIED_TABLES = [section.key for section in FINDING_TABLES] + ["actions"]  # the tables whose items can be carried by reference

# The template's fixed text (part-files.md, "The joiner's layout"). The notes are printed only in their state.
PREFIX_LABEL = "**ID prefix convention:**"
MATRIX_LABEL = "**Risk level computation (OWASP 3x3 matrix):**"
MATRIX = ("| | LOW Likelihood | MEDIUM Likelihood | HIGH Likelihood |", "|---|---|---|---|", "| **HIGH Impact** | Medium | High | Critical |",
          "| **MEDIUM Impact** | Low | Medium | High |", "| **LOW Impact** | Note | Low | Medium |")
STRIDE_PREFIXES = ("| Prefix | Category |", "|--------|----------|", "| S | Spoofing |", "| T | Tampering |", "| R | Repudiation |",
                   "| I | Information Disclosure |", "| D | Denial of Service |", "| E | Elevation of Privilege |")
AI_PREFIXES = ("| Prefix | Category |", "|--------|----------|", "| AG | Agentic Threats |", "| LLM | LLM Threats |")
CALIBRATION_HEADING = "### Risk Calibration Matrix"
NOTE_NO_BOUNDARIES = "No trust boundaries were identified in the architecture input."  # the contract names the state; these words are trust-boundaries.md's
NOTE_NO_AI = "No AI threat findings were recorded."
NOTE_NO_CORRELATIONS = "> No cross-agent correlations detected."
NOTE_NO_RESOLVED = "No baseline findings were resolved in this run."
NOTE_FOOTNOTE = "Counts reflect deduplicated findings: each correlation group counts once."
NOTE_GATE_PASSED = "Coverage gate passed \u2014 all required threat categories evaluated for every component."
SECTION_6_SENTENCE = ("Risk summary counts below reflect deduplicated findings. When correlation groups exist, correlated findings count as one "
                      "unique threat per group rather than individually.")
DASH = "\u2014"  # Section 7's Pattern cell for a finding with no pattern
UNCLASSIFIED = "Unclassified"
# Risk by MAESTRO Layer's two zero-finding tokens (ADR-047 D1): a component has the layer, or none does.
CLEAN_LAYER = "Analyzed \u2014 no findings this scan"
NA_LAYER = "Not applicable \u2014 no components map to this layer"
# Section 8's Finding Lifecycle (pr2 §7): each status with its description, in the table's order, then the total's.
LIFECYCLE = (("NEW", "Findings discovered in this run that match no finding carried from the baseline"),
             ("UNCHANGED", "Findings carried from the baseline with the same threat, likelihood, impact and mitigation"),
             ("UPDATED", "Findings whose threat, likelihood, impact or mitigation changed since the baseline"),
             ("RESOLVED", "Baseline findings that no longer apply (see Section 4c for details)"))
LIFECYCLE_TOTAL = "Sum of all findings (active and resolved)"
# Section 4c's reasons that code writes (pr2 §7): a removed component's, then a carried AGP- finding's by its cause.
REMOVED_REASON = "Resolved because the component is no longer in the architecture."
TOOL_EXAMPLE = " (for example, tool and MCP servers no longer count as agents)"
AGP_UNCHANGED = ("Resolved because %s no longer holds under tachi's current pattern rules. The architecture file is unchanged, so this isn't a change in the "
                 "system: either tachi's rule changed" + TOOL_EXAMPLE + ", or this run described the components differently.")
AGP_UNKNOWN = ("Resolved because %s no longer holds under tachi's current pattern rules" + TOOL_EXAMPLE + ". The architecture file couldn't be compared, so "
               "tachi can't tell whether the system changed too.")
AGP_CHANGED = ("Resolved because %s no longer holds. The architecture file has changed since the baseline%s. If that change doesn't explain it, the cause "
               "is tachi's current pattern rules" + TOOL_EXAMPLE + ", or a different description of the components in this run.")
AGP_CONDITION_WORDS = {
    "multi-agent-test": "the multi-agent test (at least two agents, a data flow between two agents, or a multi-agent keyword)",
    "inter-agent-flow": "the pattern's condition (a data flow between two agents)",
    "persistent-state": "the pattern's condition (a component that keeps state, such as agent memory or a learning loop)",
    "two-agents": "the pattern's condition (at least two agents)",
    "inter-agent-channel": "the pattern's condition (a channel shared by at least two agents)"}

RECORD_REMEDY = "re-run the plan step: the plan and the section manifest must agree"
RUN_REMEDY = "re-run /tachi.threat-model: the parts and the run's Phase 1 files must agree"
PROBLEM_LIMIT = 20  # a staged file that fails many ways reports the first few


# =============================================================================
# The plan and the manifest (ADR-050 D3, D6 item O-beta)
# =============================================================================

def _same_file(first: str, second: str) -> bool:
    try:
        return os.path.samefile(first, second)
    except OSError:
        return False


def _read_manifest(out: str, plan: Mapping[str, Any], kept: str) -> Dict[str, Any]:
    """The re-validated section manifest.

    The plan trusts the manifest through that digest alone, and ``trusted_plan`` has already checked the file against it. The manifest is read at its
    fixed path, so the plan must record exactly that file. Reading it once more here (``entry_document`` is the strict loader of D3) then compares the
    digest again, so the version that was validated is the version the plan pinned.
    """
    path = os.path.join(out, tp.BUILD_DIR, MANIFEST)
    recorded = [entry for entry in plan["inputs"].values() if _same_file(entry["path"], path)]
    if len(recorded) != 1:
        raise tp.StageFailure(2, STAGE, "the plan does not record the section manifest at its fixed path", RECORD_REMEDY, kept=kept)
    manifest = tp.entry_document(STAGE, path, out, tp.SECTIONS_SCHEMA, "the section manifest", kept)
    if tp.file_digest(path) != recorded[0]["sha256"]:
        raise tp.StageFailure(2, STAGE, "the section manifest changed since plan", RECORD_REMEDY, kept=kept)
    if manifest["resolved"] is None and manifest["rows"]["baseline_reference"]:
        raise tp.StageFailure(2, STAGE, "the section manifest counts rows for Section 8, and a run with no baseline has no Section 8",
                              "regenerate the manifest: Section 8 belongs to a run with a baseline", kept=kept)
    return manifest


def _baseline_of(held: Mapping[str, bytes]) -> Optional[bytes]:
    """The pinned baseline ``threats.md``'s bytes, or ``None`` for a plan with no baseline run.

    The one place that reads the plan's pointer: ``trusted_plan`` has already checked the file against the digest that the plan records, so these are the
    bytes of the version that plan pinned.
    """
    return held.get(BASELINE_INPUT)


def _carry(item: Dict[str, Any], table: str, rows: Mapping[str, Mapping[str, Mapping[str, str]]], batch: str, label: str, kept: str) -> Dict[str, Any]:
    """An item in the reference form, with its carried cells copied from the baseline's row (``tachi_parts.baseline_item``). Any other item comes back as
    it is.

    ``reconcile`` has already held every part to the pinned baseline, so a reference-form item with no usable row can't reach here after a clean one: this is
    the backstop, exit 2 with the part's own wording, ``invalid``, naming the item and "no baseline row". The run is over by then, so its remedy says so.
    """
    if table not in tp.THREATS_MD_REFERENCE_KEYS or all(key in item for key in tp.item_keys(tp.THREATS_MD_BY_KEY[table])):
        return item
    copied, why = tp.baseline_item(item, table, rows)
    if copied is None:
        raise tp.StageFailure(2, STAGE, "the part of batch %s is invalid (%s %s)" % (batch, item["finding_id"], why),
                              "re-run /tachi.threat-model: reconcile should have refused this part, so the plan, the baseline or the part changed since", batch=(batch, label), kept=kept)
    return copied


def _expected_units(manifest: Mapping[str, Any]) -> Dict[str, List[Any]]:
    """What the manifest says each table holds, in the order the file shows it: the row numbers of a table that no finding keys, the canonical IDs of
    a finding table in S-2 order, and nothing for a table that this script writes whole. Section 7 holds every open ID and Section 4c every resolved one, so one Section 7 row per ID and Section 4c's set hold
    by construction (the manifest refuses an ID that is in both)."""
    opened = sorted((tp.canonical_finding_id(value) for value in manifest["open"]), key=tp.finding_sort_key)
    resolved = sorted((tp.canonical_finding_id(value) for value in manifest["resolved"] or ()), key=tp.finding_sort_key)
    expected: Dict[str, List[Any]] = {}
    for section in tp.THREATS_MD_SECTIONS:
        if section.keyed == "code":
            expected[section.key] = []
        elif section.keyed == "row":
            expected[section.key] = list(range(1, manifest["rows"][section.key] + 1))
        elif section.keyed == "prefixes":
            expected[section.key] = [value for value in opened if value.partition("-")[0] in section.prefixes]
        else:
            expected[section.key] = list(opened if section.keyed == "open" else resolved)
    return expected


def _batch_label(entry: Mapping[str, Any], units: Sequence[Mapping[str, Any]]) -> str:
    """The ``Batch`` line of D4's message: the batch's findings, or for a table that no finding keys, its rows."""
    if entry["finding_ids"]:
        return ", ".join(entry["finding_ids"])
    rows = [unit["row"] for unit in units if isinstance(unit, dict) and type(unit.get("row")) is int]
    section = units[0].get("section") if units and isinstance(units[0], dict) else None
    return "rows %d to %d of %s" % (min(rows), max(rows), section) if rows and isinstance(section, str) else "no finding"


def _collect(out: str, plan: Mapping[str, Any], rows: Mapping[str, Mapping[str, Mapping[str, str]]],
             kept: str) -> Tuple[Dict[str, Dict[Any, Dict[str, Any]]], List[Dict[str, Any]]]:
    """Every ``done`` batch's part, re-validated against its batch input: ``(items by table and unit, the accepted items in plan order)``.

    An ``UNCHANGED`` item in the reference form is filled from ``rows``, the baseline's (``_carry``). A unit is a row number, or a canonical finding ID. The plan lists a halved batch's children next to it, so plan order is unit order. A halved parent
    holds no part of its own, and ``trusted_plan`` has already refused a batch that is still ``pending`` or ``failed``. A part that no longer validates
    is exit 1 if it is missing and exit 2 otherwise, and names its batch.
    """
    found: Dict[str, Dict[Any, Dict[str, Any]]] = {}
    accepted: List[Dict[str, Any]] = []
    plan_id = plan["plan_id"]
    for entry in plan["batches"]:
        if entry["state"] != "done":
            continue
        batch_id = entry["batch_id"]
        batch = tp.entry_document(STAGE, tp.input_path(out, STAGE, plan_id, batch_id), out, tp.BATCH_INPUT_SCHEMA, "the batch input %s" % batch_id, kept)
        units = batch["units"]
        result = tp.read_part(tp.part_path(out, STAGE, plan_id, batch_id, entry["attempt"]), out, plan_id, batch_id, STAGE, plan["agent_type"],
                              entry["finding_ids"], units)
        if result.state != "done":
            raise tp.StageFailure(1 if result.state == "missing" else 2, STAGE, "the part of batch %s is %s (%s)" % (batch_id, result.state, result.detail),
                                  "re-run the command: only a part that validates counts", batch=(batch_id, _batch_label(entry, units)), kept=kept)
        items = [_carry(item, units[0]["section"], rows, batch_id, _batch_label(entry, units), kept) if "finding_id" in item else item
                 for item in result.part["items"]]
        table = found.setdefault(units[0]["section"], {})
        unit_keys = [unit["row"] for unit in units] if "row" in units[0] else [item["finding_id"] for item in items]
        for unit_key, item in zip(unit_keys, items):
            if unit_key in table:
                raise tp.StageFailure(2, STAGE, "two batches carry the same unit of %s" % units[0]["section"], RECORD_REMEDY,
                                      batch=(batch_id, _batch_label(entry, units)), kept=kept)
            table[unit_key] = item
        accepted.extend(items)
    return found, accepted


def _tables(expected: Mapping[str, List[Any]], found: Mapping[str, Mapping[Any, Dict[str, Any]]], kept: str) -> Dict[str, List[Dict[str, Any]]]:
    """Each table's items in the order the file shows them, once the plan is proven to cover exactly what the manifest names (exit 2 if it doesn't). The
    items are copies, so that what is filled in afterwards stays out of the accepted items. Section 7's order is ``_fill``'s, once its risk levels are
    final.
    """
    for key in list(expected) + [name for name in found if name not in expected]:
        if set(found.get(key, {})) != set(expected.get(key, [])):
            raise tp.StageFailure(2, STAGE, "the plan's batches do not cover the rows that the section manifest names for %s" % key, RECORD_REMEDY, kept=kept)
    tables = {key: [dict(found[key][unit]) for unit in units] for key, units in expected.items() if units}
    return {section.key: tables.get(section.key, []) for section in tp.THREATS_MD_SECTIONS}


def _prefix(finding_id: str) -> str:
    return tp.canonical_finding_id(finding_id).partition("-")[0]


# =============================================================================
# Who decides a baseline finding's fate (pr2 §7a): checked.json's outcomes, the refusals and what is written over the carried rows
# =============================================================================

def _disagreement(what: str, kept: str) -> tp.StageFailure:
    return tp.StageFailure(2, STAGE, "the parts disagree with the checked outcomes: %s" % what, RUN_REMEDY, kept=kept)


def _outcomes(held: Mapping[str, bytes], manifest: Mapping[str, Any], agp: Mapping[str, Any],
              kept: str) -> Tuple[Dict[str, Dict[str, Any]], List[str], bool]:
    """``(each baseline finding's outcome by canonical ID, the unassessed IDs, whether the outcomes are complete)``.

    With the pass's two files pinned they are ``checked.json``'s. A run with no baseline has none, so every finding is NEW. A run with a baseline and
    neither file (no pass: pr2 §7a item 3) decides the ``AGP-`` findings alone, from ``agp.json``'s resolved and kept lists.
    """
    if "reassess_plan" in held or "reassess_checked" in held:
        _pinned(held, "reassess_plan", tp.validate_reassess_plan, kept)
        checked = _pinned(held, "reassess_checked", tp.validate_reassess_checked, kept)
        return checked["outcomes"], [entry["finding_id"] for entry in checked["unassessed"]], True
    if manifest["resolved"] is None:
        return {}, [], True
    facts = agp["facts"]
    outcomes = {entry["id"]: {"outcome": "resolved:agp-conditions", "cause": {"kind": entry["cause"], "condition": entry["condition"],
                                                                              "state": facts["state"], "lines": facts["changed_lines"]}}
                for entry in agp["resolved"]}
    outcomes.update((finding_id, {"outcome": "unchanged"}) for finding_id in agp["kept"])
    return outcomes, [], False


def _check_sets(manifest: Mapping[str, Any], agp: Mapping[str, Any], outcomes: Mapping[str, Mapping[str, Any]], complete: bool, kept: str) -> None:
    """The manifest's sets against the outcomes (exit 2): ``resolved`` holds the resolved ones and no other, ``open`` every other one, and the open
    ``AGP-`` IDs that have none are exactly ``agp.json``'s new ones. Where the outcomes aren't ``complete``, the ``AGP-`` IDs alone are held."""
    opened, resolved = ({finding_id for finding_id in map(tp.canonical_finding_id, manifest[name] or ()) if complete or _prefix(finding_id) == "AGP"}
                        for name in ("open", "resolved"))
    gone = {finding_id for finding_id, entry in outcomes.items() if entry["outcome"].startswith("resolved:")}
    carried = set(outcomes) - gone
    new = {finding_id for finding_id in opened - carried if _prefix(finding_id) == "AGP"}
    for what, wrong in (("the manifest's resolved set differs", resolved ^ gone), ("the manifest's open set lacks", carried - opened),
                        ("the new AGP- findings differ from agp.json's", new ^ {entry["id"] for entry in agp["new"]})):
        if wrong:
            at = "" if what.endswith("lacks") else " at"
            raise _disagreement("%s%s %s" % (what, at, _ids(sorted(wrong, key=tp.finding_sort_key))), kept)


def _check_statuses(found: Mapping[str, Mapping[Any, Mapping[str, Any]]], outcomes: Mapping[str, Mapping[str, Any]], complete: bool,
                    kept: str) -> None:
    """Each open item's status against its outcome (exit 2): ``UPDATED`` for ``updated``, ``UNCHANGED`` for ``unchanged``, and ``NEW`` with none. Where
    the outcomes aren't ``complete``, the ``AGP-`` items alone are held."""
    wrong = set()
    for key in CARRIED_TABLES:
        for item in found.get(key, {}).values():
            finding_id = item["finding_id"]
            if not complete and _prefix(finding_id) != "AGP":
                continue
            entry = outcomes.get(finding_id)
            if item["status"] != ("NEW" if entry is None else "UPDATED" if entry["outcome"] == "updated" else "UNCHANGED"):
                wrong.add(finding_id)
    if wrong:
        raise _disagreement("the status of %s differs" % _ids(sorted(wrong, key=tp.finding_sort_key)), kept)


def _plain(value: str) -> str:
    return tachi_parsers.strip_bold(value).strip()


def _overlay(tables: Mapping[str, Sequence[Dict[str, Any]]], outcomes: Mapping[str, Mapping[str, Any]],
             rows: Mapping[str, Mapping[str, Mapping[str, str]]]) -> Dict[str, str]:
    """Write what ``checked.json`` decided over the carried items: the component's name, and for an updated finding its changed fields and the risk level
    that the matrix gives. Returns, for each updated finding, what changed and why (Section 8's line).

    What a finding was is its baseline row's, or with none (the full form) its item's own. An em dash from ``checked.json`` is never written.
    """
    updates: Dict[str, str] = {}
    levels: Dict[str, str] = {}
    for section in FINDING_TABLES + [tp.THREATS_MD_BY_KEY["actions"]]:  # Section 7 last: it takes the category tables' risk levels
        for item in tables[section.key]:
            finding_id = item["finding_id"]
            entry = outcomes.get(finding_id)
            if entry is None:
                continue
            component = entry.get("component", DASH).strip()
            if component != DASH:
                item["component"] = component
            if entry["outcome"] != "updated":
                continue
            fields = entry["fields"]
            before = dict(item, **rows[section.key].get(finding_id, {}))
            item.update((key, value.strip()) for key, value in fields.items() if key in item)
            if section.key == "actions":
                item["risk_level"] = levels[finding_id]
                continue
            item["risk_level"] = levels[finding_id] = tp.risk_level(item["likelihood"], item["impact"])
            changes = ["%s %s to %s" % (key, before[key], item[key]) for key in ("likelihood", "impact") if key in fields and before[key] != item[key]]
            if before["risk_level"] != item["risk_level"]:
                changes.append("risk %s to %s" % (before["risk_level"], item["risk_level"]))
            changes += ["%s changed" % key for key in ("threat", "mitigation") if key in fields and _plain(before[key]) != _plain(item[key])]
            updates[finding_id] = ". ".join(part for part in (", ".join(changes), entry["reason"].strip()) if part)
    return updates


def _reason(entry: Mapping[str, Any]) -> str:
    """A resolved finding's Section 4c reason, from its outcome (pr2 §7)."""
    if entry["outcome"] == "resolved:component-removed":
        return REMOVED_REASON
    cause = entry["cause"]
    lines = tp.line_list(cause["lines"])
    if entry["outcome"] == "resolved:verdict":
        note = cause.get("note", "").strip()
        return "%s Cause: %s" % (entry["reason"].strip(), "%s. %s" % (lines, note) if lines and note else note or lines + ".")
    condition = AGP_CONDITION_WORDS[cause["condition"]]
    if cause["kind"] == "architecture-change":
        return AGP_CHANGED % (condition, ", including " + lines if lines else "")
    return (AGP_UNCHANGED if cause["state"] == "unchanged" else AGP_UNKNOWN) % condition


def _delta_notes(updates: Mapping[str, str], unassessed: Sequence[str], spelling: Mapping[str, str]) -> List[List[str]]:
    """The blocks under Section 8's Finding Lifecycle table, each only when it has an entry (pr2 §7)."""
    blocks: List[List[str]] = []
    if unassessed:
        ids = ", ".join(spelling[finding_id] for finding_id in sorted(unassessed, key=tp.finding_sort_key))
        blocks.append(["**Carried, not re-assessed**: %d (%s)" % (len(unassessed), ids)])
    if updates:
        blocks.append(["**Updated in this run**:"])
        blocks.append(["- %s: %s" % (spelling[finding_id], _cell(updates[finding_id])) for finding_id in sorted(updates, key=tp.finding_sort_key)])
    return blocks


# =============================================================================
# What code decides: layers, patterns, the planned AGP- findings and the three tables that no part holds (pr2 §2, §3, §7)
# =============================================================================

def _pinned(held: Mapping[str, bytes], name: str, validate: Any, kept: str) -> Dict[str, Any]:
    """The pinned input ``name``, validated. ``trusted_plan`` has read it and held it to the digest that the plan records, so these are the pinned bytes."""
    if name not in held:
        raise tp.StageFailure(2, STAGE, "the plan does not pin the run's %s" % name, RECORD_REMEDY, kept=kept)
    try:
        return validate(tp.load_json_text(held[name].decode("utf-8")))
    except UnicodeDecodeError:
        detail = "it is not strict UTF-8"
    except tp.PartError as exc:
        detail = exc.detail
    raise tp.StageFailure(2, STAGE, "the pinned %s does not load (%s)" % (name, detail), RUN_REMEDY, kept=kept)


def _phase1(held: Mapping[str, bytes], kept: str) -> Tuple[Dict[str, Any], Dict[str, Any], Dict[str, Any]]:
    """``(inventory, layers, AGP- plan)``, with a layer for each of the inventory's components and none besides, in its order (pr2 §2)."""
    inventory = _pinned(held, "inventory", tp.validate_phase1_inventory, kept)
    layers = _pinned(held, "layers", tp.validate_layers, kept)
    agp = _pinned(held, "agp_plan", tp.validate_agp_plan, kept)
    if [component["name"] for component in layers["components"]] != [component["name"] for component in inventory["components"]]:
        raise tp.StageFailure(2, STAGE, "the pinned layers do not list the inventory's components, one each and in its order", RUN_REMEDY, kept=kept)
    return inventory, layers, agp


def _name_key(cell: str) -> str:
    """A component cell as it is matched to a name: its bold markers dropped, as every reader drops them, casefolded, with whitespace collapsed."""
    return " ".join(tachi_parsers.strip_bold(cell).casefold().split())


def _baseline_patterns(raw: Optional[bytes]) -> Dict[str, str]:
    """The pattern of each open ``AGP-`` finding of the pinned baseline, by canonical ID, from the reader that ``layers`` uses (pr2 §2, ruling 42)."""
    try:
        return tachi_parsers.carried_agp_patterns((raw or b"").decode("utf-8"))
    except UnicodeDecodeError:
        return {}


def _layers_by_name(layers: Mapping[str, Any]) -> Dict[str, str]:
    return {_name_key(component["name"]): component["layer"] for component in layers["components"]}


def _layer_cell(layer: str) -> str:
    return layer if layer == UNCLASSIFIED else "%s %s %s" % (layer, DASH, tp.LAYER_NAMES[tp.LAYERS.index(layer)])


def _patterns(tables: Mapping[str, Sequence[Mapping[str, Any]]], inventory: Mapping[str, Any], agp: Mapping[str, Any],
              carried: Mapping[str, str]) -> Dict[str, str]:
    """Each open finding's Pattern cell, by canonical ID. An ``AGP-`` row is never classified: its pattern is the planned one, else the one that the
    baseline gives it (``carried``). Every other finding is classified over its category table's Threat cell."""
    components = [rules.Component(c["name"], c["dfd_type"], c["description"]) for c in inventory["components"]]
    flows = [rules.Flow(f["source"], f["destination"], f["data"], f["protocol"]) for f in inventory["data_flows"]]
    gate = rules.multi_agent(components, flows)
    by_name = {_name_key(component.name): component for component in components}
    planned = {entry["id"]: entry["pattern"] for entry in agp["new"]}
    found = {}
    for section in FINDING_TABLES:
        for item in tables[section.key]:
            finding_id = item["finding_id"]
            if _prefix(finding_id) == "AGP":
                pattern = planned.get(finding_id) or carried.get(finding_id, "none")
            else:
                name = tachi_parsers.strip_bold(item["component"])
                component = by_name.get(_name_key(name), rules.Component(name, "", ""))
                threat = tachi_parsers.strip_bold(item["threat"])
                pattern = rules.classify_pattern(rules.FindingText(finding_id, threat), gate, component, flows)
            found[finding_id] = DASH if pattern == "none" else pattern
    return found


def _relate_agp(tables: Mapping[str, Sequence[Dict[str, Any]]], agp: Mapping[str, Any], patterns: Mapping[str, str],
                spelling: Mapping[str, str], kept: str) -> None:
    """Hold each planned ``AGP-`` finding's rows to the plan's cells (pr2 §7a, exit 2), then append its ``Related:`` line to both Threat cells: the other
    open findings of its pattern (pr2 §3)."""
    agentic, actions = ({item["finding_id"]: item for item in tables[key]} for key in ("agentic", "actions"))
    cell_keys = tp.KEY_SETS["agp-cells"][0]
    wrong = []
    for finding_id, cells in agp["cells"].items():
        for where, rows, keys in (("the agentic table", agentic, cell_keys),
                                  ("Section 7", actions, ("component", "threat", "risk_level", "mitigation"))):
            if finding_id in rows:
                wrong += ["%s's %s in %s" % (finding_id, key, where) for key in keys if rows[finding_id][key] != cells[key].strip()]
    if wrong:
        raise tp.StageFailure(2, STAGE, "the parts disagree with the checked outcomes: %s differs from agp.json" % _ids(wrong), RUN_REMEDY, kept=kept)
    for finding_id in agp["cells"]:
        if finding_id not in actions:
            continue
        peers = sorted((other for other, pattern in patterns.items() if other != finding_id and pattern == patterns[finding_id]), key=tp.finding_sort_key)
        if peers:
            for rows in (agentic, actions):
                rows[finding_id]["threat"] += " Related: " + _ids([spelling[other] for other in peers])


def _pattern_rows(patterns: Mapping[str, str], spelling: Mapping[str, str]) -> List[Dict[str, str]]:
    """Section 4b: one row for each pattern that an open finding has, the most findings first, then in ``finding.yaml``'s order."""
    found: Dict[str, List[str]] = {}
    for finding_id in sorted(patterns, key=tp.finding_sort_key):
        if patterns[finding_id] != DASH:
            found.setdefault(patterns[finding_id], []).append(spelling[finding_id])
    order = tp.REPORT_PATTERNS + ("multiple",)
    return [{"pattern": pattern, "count": str(len(ids)), "findings": ", ".join(ids)}
            for pattern, ids in sorted(found.items(), key=lambda entry: (-len(entry[1]), order.index(entry[0])))]


def _layer_rows(tables: Mapping[str, Sequence[Mapping[str, str]]], layers: Mapping[str, Any]) -> List[Dict[str, str]]:
    """Risk by MAESTRO Layer: L1 to L7, then ``Unclassified`` when it counts a finding. The counts are deduplicated as ``check-threat-model.py``'s Section 6
    check does them: a correlation group is one unit, at the group's own risk level, in the layer of the group's component (else its primary's)."""
    layer_of = _layers_by_name(layers)
    findings = {item["finding_id"]: (item["risk_level"], layer_of.get(_name_key(item["component"]), UNCLASSIFIED)) for item in tables["actions"]}
    section = tp.THREATS_MD_BY_KEY["correlated"]
    table = "\n".join([section.headings[-1], ""] + _table(section, tables["correlated"], {}))
    groups = tachi_parsers.parse_correlation_groups(table, findings)["groups"]
    group_of = {member: group for group in groups for member in group["members"]}
    group_rows = {tachi_parsers.strip_bold(row["group"]).strip(): row for row in reversed(tables["correlated"])}  # the first row of an ID wins
    levels = {level.casefold(): level for level in tp.RISK_LEVELS}
    units: List[Tuple[str, str]] = []
    done = set()
    for finding_id in sorted(findings, key=tp.finding_sort_key):
        group = group_of.get(finding_id)
        if group is None:
            units.append(findings[finding_id])
        elif group["group_id"] not in done:
            done.add(group["group_id"])
            row = group_rows[group["group_id"]]
            risk = levels.get(" ".join(tachi_parsers.strip_bold(row["risk_level"]).split()).casefold())
            layer = layer_of.get(_name_key(row["component"]), UNCLASSIFIED)
            units.append((risk or min((findings[member][0] for member in group["members"]), key=tp.RISK_LEVELS.index),
                          findings[group["primary"]][1] if layer == UNCLASSIFIED else layer))
    present = {component["layer"] for component in layers["components"]}
    rows = []
    for layer in tp.LAYERS + (UNCLASSIFIED,):
        risks = [risk for risk, where in units if where == layer]
        if layer == UNCLASSIFIED and not risks:
            continue
        highest = min(risks, key=tp.RISK_LEVELS.index) if risks else CLEAN_LAYER if layer in present else NA_LAYER
        rows.append({"maestro_layer": _layer_cell(layer), "finding_count": str(len(risks)), "highest_severity": highest})
    return rows


def _lifecycle_rows(tables: Mapping[str, Sequence[Mapping[str, str]]], resolved: int) -> List[Dict[str, str]]:
    """Section 8's Finding Lifecycle: the open findings by status, the resolved ones and the total."""
    statuses = [item["status"] for item in tables["actions"]]
    counts = [resolved if status == "RESOLVED" else statuses.count(status) for status, _ in LIFECYCLE]
    rows = [{"status": status, "count": str(count), "description": description} for (status, description), count in zip(LIFECYCLE, counts)]
    return rows + [{"status": "**Total**", "count": str(sum(counts)), "description": LIFECYCLE_TOTAL}]


def _fill(tables: Dict[str, List[Dict[str, Any]]], manifest: Mapping[str, Any], inventory: Mapping[str, Any], layers: Mapping[str, Any],
          agp: Mapping[str, Any], outcomes: Mapping[str, Mapping[str, Any]], rows: Mapping[str, Mapping[str, Mapping[str, str]]],
          carried: Mapping[str, str], spelling: Mapping[str, str], kept: str) -> Dict[str, str]:
    """Write into ``tables`` everything that code decides: what ``checked.json`` writes over the carried rows, Section 4c's reasons, the filled cells, the
    ``Related:`` lines and the three whole tables. Returns Section 8's line for each updated finding.

    Section 7 is sorted by risk level, Critical first, then in the order the findings appear in Sections 3 and 4: the eight tables in order, and S-2
    order within each.
    """
    updates = _overlay(tables, outcomes, rows)
    tables["actions"].sort(key=lambda item: (tp.RISK_LEVELS.index(item["risk_level"]), TABLE_OF_PREFIX[_prefix(item["finding_id"])][0],
                                             tp.finding_sort_key(item["finding_id"])))
    for item in tables["resolved"]:
        if item["finding_id"] in outcomes:  # all of them, but for a run with no pass file, where agp.json's findings alone have a code reason
            item["resolution_reason"] = _reason(outcomes[item["finding_id"]])
    layer_of = _layers_by_name(layers)
    for section in tp.THREATS_MD_SECTIONS:
        if "maestro_layer" in section.filled:
            for item in tables[section.key]:
                item["maestro_layer"] = _layer_cell(layer_of.get(_name_key(item["component"]), UNCLASSIFIED))
    patterns = _patterns(tables, inventory, agp, carried)
    for item in tables["actions"]:
        item["pattern"] = patterns[item["finding_id"]]
    _relate_agp(tables, agp, patterns, spelling, kept)
    tables["patterns"] = _pattern_rows(patterns, spelling)
    tables["risk_by_layer"] = _layer_rows(tables, layers)
    tables["lifecycle"] = _lifecycle_rows(tables, len(manifest["resolved"] or ()))
    return updates


# =============================================================================
# The layout (part-files.md, "The joiner's layout")
# =============================================================================

def _cell(text: str) -> str:
    """D3's cell sink, and every ``#`` written ``&#35;`` in the same pass, so that a reference the sink writes (``&#124;`` holds a ``#``) is never escaped
    twice. A ``{{`` can't span a ``#``, so each piece is escaped alone."""
    return "&#35;".join(tp.escape_cell(piece) for piece in text.split("#"))


def _row_line(cells: Sequence[str]) -> str:
    """``| cell | cell |``: a space on each side of every delimiter, so a cell that ends in a backslash can't escape the pipe after it (S1P-A21)."""
    return "| " + " | ".join(cells) + " |"


def _table(section: Any, items: Sequence[Mapping[str, Any]], spelling: Mapping[str, str]) -> List[str]:
    header = list(section.header)
    lines = [_row_line(header), "|" + "|".join("-" * (len(cell) + 2) for cell in header) + "|"]
    for item in items:
        values = [spelling[item["finding_id"]] if key == "finding_id" else item[key] for key in section.keys]
        if section.key == "actions":  # the joiner's one cell: the prefix's table title, after Status
            values.insert(header.index("Category"), CATEGORY_TITLES[TABLE_OF_PREFIX[_prefix(item["finding_id"])][1]])
        lines.append(_row_line([_cell(value) for value in values]))
    return lines


def _frontmatter(manifest: Mapping[str, Any]) -> List[str]:
    """The template's YAML shape. The manifest has refused a quote, a backslash and any forbidden character in each string, so each is written as it is."""
    front = manifest["frontmatter"]
    baseline, gate = front["baseline"], front["coverage_gate"]

    def scalar(value: Optional[str]) -> str:
        return "null" if value is None else '"%s"' % value

    lines = ["---", 'schema_version: "%s"' % SCHEMA_VERSION, 'date: "%s"' % front["date"], 'input_format: "%s"' % front["input_format"],
             'classification: "%s"' % front["classification"], 'run_id: "%s"' % front["run_id"], "baseline:", "  source: %s" % scalar(baseline["source"]),
             "  date: %s" % scalar(baseline["date"]), "  finding_count: %s" % ("null" if baseline["finding_count"] is None else baseline["finding_count"]),
             "  run_id: %s" % scalar(baseline["run_id"]), "coverage_gate:", '  status: "%s"' % gate["status"]]
    if gate["gaps"]:
        lines.append("  gaps:")
        lines += ['    - { component: "%s", missing_category: "%s", resolution: "%s" }' % (gap["component"], gap["missing_category"], gap["resolution"])
                  for gap in gate["gaps"]]
    else:
        lines.append("  gaps: []")
    return lines + ["---"]


def _present(manifest: Mapping[str, Any], tables: Mapping[str, Sequence[Any]], key: str) -> bool:
    """Whether a table is in the file: 4b and the gap details only when they have rows, and 4c and Section 8 only when the run has a baseline."""
    if key in ("patterns", "gate_gaps"):
        return bool(tables[key])
    if key in ("resolved", "lifecycle", "baseline_reference"):
        return manifest["resolved"] is not None
    return True


def _after_heading(heading: str, tables: Mapping[str, Sequence[Any]]) -> List[List[str]]:
    """The fixed tables and notes that follow a heading, as blocks of lines."""
    if heading == "## 2. Trust Boundaries":
        return [[NOTE_NO_BOUNDARIES]] if not tables["trust_zones"] and not tables["boundary_crossings"] else []
    if heading == "## 3. STRIDE Tables":
        return [[PREFIX_LABEL], list(STRIDE_PREFIXES), [MATRIX_LABEL], list(MATRIX)]
    if heading == "## 4. AI Threat Tables":
        return [[PREFIX_LABEL], list(AI_PREFIXES)] + ([[NOTE_NO_AI]] if not tables["agentic"] and not tables["llm"] else [])
    if heading == "## 4a. Correlated Findings":
        return [[NOTE_NO_CORRELATIONS]] if not tables["correlated"] else []
    if heading == "## 4c. Resolved Findings":
        return [[NOTE_NO_RESOLVED]] if not tables["resolved"] else []
    if heading == "## 5a. Coverage Gate Results":
        return [[NOTE_GATE_PASSED]] if not tables["gate_gaps"] else []
    if heading == "## 6. Risk Summary":
        return [[CALIBRATION_HEADING], list(MATRIX)]
    return []


def _render(manifest: Mapping[str, Any], tables: Mapping[str, Sequence[Dict[str, Any]]], spelling: Mapping[str, str], digest: str,
            notes: Sequence[List[str]]) -> str:
    """The whole file: blocks of lines with one blank line between them, ending in the provenance stamp."""
    blocks: List[List[str]] = [_frontmatter(manifest), [TITLE]]
    for section in tp.THREATS_MD_SECTIONS:
        if not _present(manifest, tables, section.key):
            continue
        for heading in section.headings:
            blocks.append([heading])
            blocks.extend(_after_heading(heading, tables))
        if section.key == "risk_levels":
            blocks.append([SECTION_6_SENTENCE])
        blocks.append(_table(section, tables[section.key], spelling))
        if section.key == "coverage" and tables["correlated"]:
            blocks.append([NOTE_FOOTNOTE])
        if section.key == "lifecycle":
            blocks.extend(notes)
    return "\n\n".join("\n".join(block) for block in blocks) + "\n\n" + tp.stamp_comment(RENDERER, digest) + "\n"


# =============================================================================
# The checks on the staged file (ADR-050 D4 steps 5 and 6; KB 22; P1-4)
# =============================================================================

def _ids(values: Sequence[str]) -> str:
    return ", ".join(values[:5]) + (" and %d more" % (len(values) - 5) if len(values) > 5 else "")


def _expected_findings(tables: Mapping[str, Sequence[Mapping[str, Any]]], spelling: Mapping[str, str]) -> Dict[str, Dict[str, Dict[str, str]]]:
    """What the reference-set reader must give back for each finding: the values of its validated item, under the reader's own normalization.

    The reader strips a cell, drops its bold markers and decodes it, and the validated item holds the text before any of that, so the bold markers go
    here too. The reader normalizes the status and the pattern with its own functions, so those are applied to the item's value. These are the sources,
    never a second read of the file (P1-4).
    """
    bold = tachi_parsers.strip_bold
    opened = {}
    for item in tables["actions"]:
        opened[item["finding_id"]] = {
            "id": spelling[item["finding_id"]], "component": bold(item["component"]).strip(), "threat": bold(item["threat"]).strip(),
            "risk_level": bold(item["risk_level"]).strip(), "mitigation": bold(item["mitigation"]).strip(),
            "delta_status": tachi_parsers.normalize_delta_status(item["status"]), "agentic_pattern": tachi_parsers.parse_finding_pattern(item["pattern"])}
    resolved = {}
    for item in tables["resolved"]:
        resolved[item["finding_id"]] = {
            "id": spelling[item["finding_id"]], "component": bold(item["component"]).strip(), "threat": bold(item["threat"]).strip(),
            "risk_level": bold(item["last_risk_level"]).strip(), "resolution_reason": bold(item["resolution_reason"]).strip()}
    return {"open": opened, "resolved": resolved}


def _carried(tables: Mapping[str, Sequence[Mapping[str, Any]]], rows: Mapping[str, Mapping[str, Mapping[str, str]]],
             outcomes: Mapping[str, Mapping[str, Any]]) -> Dict[str, Dict[str, Dict[str, str]]]:
    """What the baseline holds for each ``UNCHANGED`` or ``UPDATED`` item that it has a row for, whichever form the item came in, less the cells that
    ``checked.json`` writes over it: the sources of the carried-cell clause."""
    wanted: Dict[str, Dict[str, Dict[str, str]]] = {}
    for key in CARRIED_TABLES:
        wanted[key] = {}
        for item in tables[key]:
            finding = tp.canonical_finding_id(item["finding_id"])
            held = item["status"] == "UNCHANGED" or (item["status"] == "UPDATED" and finding in outcomes)  # without an outcome, no one can say what changed
            cells = tp.carried_cells(key, rows[key].get(finding)) if held else None
            if cells is not None:
                exempt = tp.overlaid_keys(outcomes.get(finding), cells)
                wanted[key][finding] = {name: value for name, value in cells.items() if name not in exempt}
    return wanted


def _check_carried(text: str, carried: Mapping[str, Mapping[str, Mapping[str, str]]], by_id: Mapping[str, Mapping[str, Any]]) -> List[str]:
    """The carried-cell clause (S1P-A147, S1P-PM20 condition 2): each carried cell of the staged file, read back, equals the baseline's under the reader's
    normalization. ``by_id`` is Section 7's rows as the reference-set reader gave them, and the category tables are read here, each under its heading."""
    problems: List[str] = []
    for key, wanted in carried.items():
        section = tp.THREATS_MD_BY_KEY[key]
        read: Dict[str, Mapping[str, Any]] = {}
        if key == "actions":
            read = dict(by_id)
        else:
            names = {header: name for name, header in zip(section.keys, section.header)}
            for row in tachi_parsers.parse_markdown_table(text, section_header=section.headings[-1]):
                try:
                    read.setdefault(tp.canonical_finding_id(row.get(section.header[0], "")), {names[header]: cell for header, cell in row.items() if header in names})
                except ValueError:
                    pass
        for finding in sorted(wanted, key=tp.finding_sort_key):
            for field, value in wanted[finding].items():
                if finding not in read or read[finding].get(field) != value:
                    problems.append("%s's %s for %s differs from the baseline's" % ("Section 7" if key == "actions" else "the %s table" % key, field, finding))
    return problems


def _compare(label: str, read: Sequence[Mapping[str, Any]], expected: Mapping[str, Mapping[str, str]], problems: List[str]) -> None:
    """One list of the reference set (``open`` for Section 7, ``resolved`` for Section 4c) against the manifest's IDs and the items' values."""
    by_id = {tp.canonical_finding_id(found["id"]): found for found in read}
    missing = sorted((key for key in expected if key not in by_id), key=tp.finding_sort_key)
    extra = sorted((key for key in by_id if key not in expected), key=tp.finding_sort_key)
    if missing:
        problems.append("%s has no row for %s" % (label, _ids(missing)))
    if extra:
        problems.append("%s has a row for %s, which the manifest does not name" % (label, _ids(extra)))
    for key in sorted((key for key in expected if key in by_id), key=tp.finding_sort_key):
        wanted, found = expected[key], by_id[key]
        if found["id"] != wanted["id"]:
            problems.append("%s spells %s as %s, and the manifest spells it %s" % (label, key, found["id"], wanted["id"]))
        for field in wanted:
            if field != "id" and found.get(field) != wanted[field]:
                problems.append("%s's %s for %s differs from the part's" % (label, field, key))


def _check_reference_set(text: str, expected: Mapping[str, Mapping[str, Mapping[str, str]]],
                         carried: Mapping[str, Mapping[str, Mapping[str, str]]]) -> List[str]:
    """Section 7 and Section 4c, read back through the reference-set reader that the next stage uses, against the manifest and the validated items."""
    problems: List[str] = []
    try:
        reference = tachi_parsers.parse_reference_set(text, MD)
    except tachi_parsers.ReferenceSetError as exc:
        return ["Section 7 can't be read back from the staged file: %s" % exc.reason]
    if reference["duplicates"]:
        problems.append("the staged file repeats %s: the reference set holds each finding once" % _ids(reference["duplicates"]))
    if reference["form"] != "table" or reference["lacking"]:
        needs = sorted({name for names in reference["lacking"].values() for name in names})
        problems.append("Section 7 lacks a column that a stage needs (%s)" % (", ".join(needs) or "the table form"))
    _compare("Section 7", reference["open"], expected["open"], problems)
    _compare("Section 4c", reference["resolved"], expected["resolved"], problems)
    problems += _check_carried(text, carried, {tp.canonical_finding_id(found["id"]): found for found in reference["open"]})
    return problems


def _check_staged(staged: Mapping[str, str], rendered: str, digest: str, expected: Mapping[str, Mapping[str, Mapping[str, str]]],
                  carried: Mapping[str, Mapping[str, Mapping[str, str]]]) -> List[str]:
    """Everything that can be wrong with the file as it now sits on disk. Empty when it is right."""
    text = staged[MD]
    problems: List[str] = []
    if text != rendered:
        problems.append("the staged %s is not the text that was rendered" % MD)
    forbidden = tp.forbidden_character(text)
    if forbidden is not None:
        problems.append("the staged %s holds the character U+%04X, which the part contract forbids, at line %d"
                        % (MD, ord(forbidden), text.count("\n", 0, text.find(forbidden)) + 1))
    stamp = tp.read_stamp(text)
    if stamp is None or (stamp["renderer"], stamp["version"], stamp["input_digest"]) != (RENDERER, tp.VERSION, digest):
        problems.append("the markdown's provenance stamp is missing or wrong")
    elif text.rstrip("\n").split("\n")[-1] != tp.stamp_comment(RENDERER, digest):
        problems.append("the provenance stamp is not the last line of the markdown")
    problems += _check_reference_set(text, expected, carried)
    return problems[:PROBLEM_LIMIT]


# =============================================================================
# The command line
# =============================================================================

def _build_parser() -> argparse.ArgumentParser:
    return tp.build_parser(RENDERER, "Join the threats-md parts into threats.md (F-374).")


def _run(args: argparse.Namespace) -> int:
    out = tp.entry_arguments(STAGE, args.out, args.plan, args.plan_digest)
    kept = tp.plan_dir(out, STAGE, args.plan)
    if not os.path.lexists(os.path.join(out, tp.BUILD_DIR, MANIFEST)):  # D4 puts a missing manifest at exit 1, ahead of the guard's exit 2 for an input that vanished
        raise tp.StageFailure(1, STAGE, "the section manifest is missing", "re-run the command: the orchestrator writes it after Phase 4")

    plan, held = tp.trusted_plan(STAGE, out, args.plan, args.plan_digest, complete=True, read_inputs=True, kept=True)
    manifest = _read_manifest(out, plan, kept)
    inventory, layers, agp = _phase1(held, kept)
    outcomes, unassessed, complete = _outcomes(held, manifest, agp, kept)
    _check_sets(manifest, agp, outcomes, complete, kept)
    expected = _expected_units(manifest)
    rows = tp.baseline_rows(tachi_parsers, _baseline_of(held))
    found, accepted = _collect(out, plan, rows, kept)
    _check_statuses(found, outcomes, complete, kept)
    tables = _tables(expected, found, kept)

    spelling = {tp.canonical_finding_id(value): value for value in list(manifest["open"]) + list(manifest["resolved"] or ())}
    sources = {name: entry["sha256"] for name, entry in plan["inputs"].items()}
    digest = tp.input_digest({"sources": sources, "params": plan["params"], "items": accepted, "fragments": []})
    joined = sum(len(items) for items in tables.values())  # the rows of the parts, before this script writes its own tables
    updates = _fill(tables, manifest, inventory, layers, agp, outcomes, rows, _baseline_patterns(_baseline_of(held)), spelling, kept)
    rendered = _render(manifest, tables, spelling, digest, _delta_notes(updates, unassessed, spelling))
    wanted = _expected_findings(tables, spelling)
    tp.stage_and_move(STAGE, out, args.plan, {MD: rendered}, lambda staged: _check_staged(staged, rendered, digest, wanted, _carried(tables, rows, outcomes)), kept)

    counts = {"units": plan["unit_count"], "open": len(manifest["open"]), "resolved": len(manifest["resolved"] or ()), "rendered": joined}
    record = tp.write_stage_record(STAGE, RENDERER, out, plan, digest, counts, tp.output_entries(out, [MD]), [], [], kept)
    print(json.dumps({"record": tp.stage_record_path(out, STAGE, args.plan), "counts": record["counts"]}, sort_keys=True))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    return tp.run_entry(stage=STAGE, renderer=RENDERER, args=_build_parser().parse_args(argv), run=_run)


if __name__ == "__main__":  # pragma: no cover  (a process alone shows it: test_runtime_floor_374.py)
    raise SystemExit(main())
