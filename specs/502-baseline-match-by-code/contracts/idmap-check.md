# Contract: the ID map check

Governs FR-1 and FR-3 to FR-9. Where an earlier contract words the same thing differently, it is amended in place (section 8). ADR-050 holds the reasons.

## 1. The map

`{out}/.tachi-build/idmap.json` keeps its schema, `tachi.idmap/1`, and its loader's grammar. An entry is now valid only as a plain finding ID.

The loader still **reads** an entry led by `=`, `~` or `>`. Rule 1 then refuses it by name, with its dispatch and position. A loader error could only say that the file is invalid.

## 2. The rules

One function in `scripts/tachi_parts.py` applies the rules. `tachi-stage.py` and `check-threat-model.py` both call it, so they can't disagree.

```
idmap_problems(records, counts, carried, planned, opened) -> [problem]
```

| Argument | Holds |
|---|---|
| `records` | the map's `records` |
| `counts` | `{dispatch ID: count}` for each record whose status is `complete` |
| `carried` | `{ID: resolved?}`: the keys of `checked.json`'s `outcomes`, each with whether its outcome starts with `resolved:`. Empty without a baseline |
| `planned` | the IDs of `agp.json`'s `new` |
| `opened` | the open finding IDs: the manifest's `open` in the planner, and the reference set's open IDs of the joined `threats.md` in the check |

Every ID is compared in its canonical form (`canonical_finding_id`). The function reads no file and never raises on a loaded map.

| Rule (FR-4) | `rule` | Reported when | `value` | `dispatch` | `position` |
|---|---|---|---|---|---|
| 1 | `not-plain` | an entry starts with `=`, `~` or `>` | the entry as written | yes | yes |
| 2 | `missing-list` | a `complete` record has no list | the record's `count` | yes | null |
| 2 | `extra-list` | a list names no `complete` record | the list's length | yes | null |
| 2 | `list-length` | a list isn't as long as the record's `count` | `<length> of <count>` | yes | null |
| 2 | `repeated-id` | a plain ID appeared earlier in the map | the ID | yes | yes |
| 3 | `carried-id` | a plain ID is a key of `carried` | the ID | yes | yes |
| 4 | `missing-from-open` | an ID that should be open isn't in `opened` | the ID | when it comes from the map | the same |
| 4 | `only-in-open` | an ID in `opened` has no source | the ID | null | null |
| - | `map-missing`, `map-invalid` | the map isn't there, or its loader refuses it | null | null | null |

- **The set that rule 4 expects** is the map's plain IDs, the carried IDs that aren't resolved, and `planned`.
- **One mistake gives one problem where it can.** An ID that rule 3 refuses isn't reported by rule 4 too. A `not-plain` entry adds nothing to the expected set. A repeated ID counts once in it.
- **An extra list's entries aren't checked further,** and they add nothing to the expected set.
- **Positions count from 1.** Dispatches are walked in ID order, so "the first finding keeps a repeated ID" means the first in that order.
- **Order of the list:** by dispatch, then position, then the problems without a dispatch in ID order.
- **Safe to print.** Each value is an entry or an ID that matched the loader's closed pattern, or a number.

## 3. The planner

`tachi-stage.py plan --stage threats-md` checks in this order, and writes nothing until all of it passes:

1. the manifest, then the pinned files, as today (exit 1 or 2);
2. the dispatch records: each `.json` file in `records/`, through the existing loader. One that is missing its directory, has a name that isn't a dispatch ID, or fails its loader is exit 2, because repairing the map can't mend it;
3. the map, by section 2.

**On a problem: exit 3.** Stdout is one JSON object with exactly these keys:

```json
{
  "problems": [
    {"dispatch": "dsp-003", "position": 2, "rule": "not-plain", "value": "=S-2"},
    {"dispatch": null, "position": null, "rule": "only-in-open", "value": "S-41"}
  ],
  "status": "refused"
}
```

- Every problem is listed. There is no cap: a run holds at most a few hundred findings.
- Stderr is one line: `TACHI THREATS-MD: the ID map was refused (N problems). Repair it and plan again.` It isn't the failure banner, because the run goes on.
- No plan directory, no pointer and no batch input is written, and an earlier plan's files don't change.
- A plan's own object has no `status` key, so the two can't be confused.

**The map isn't pinned in the plan.** The check after the join applies the same rules to the final map and the final file, so a map that changes in between is still caught.

**Exit 3 keeps one meaning for each subcommand** (F-374's `cli.md`): for `plan --stage threats-md` it means "the ID map was refused". No other stage's `plan` returns it.

## 4. The repair

The orchestrator repairs from the findings that it still holds, and never by reading a working file back.

| `rule` | Repair |
|---|---|
| `not-plain`, `repeated-id`, `carried-id` | Give the finding its own next unused ID (below), and add its row. The first finding keeps a repeated ID |
| `missing-list`, `extra-list`, `list-length` | Write that list again from the agent's reply, one ID for each finding. Remove an extra list |
| `missing-from-open`, `only-in-open` | Correct the file that is wrong: the map or `sections.json` |
| `map-missing`, `map-invalid` | Write the map again |

- **The next unused ID** has a prefix that the finding's agent may use. Its number is above every ID that this run has given and, in a baseline run, above the baseline's high-water mark. A reused number takes over the old finding's code-scanning alert.
- A repair never uses `=`, `~` or `>`, and never leaves a finding out.
- Then update Sections 4a to 7, write `idmap.json` and `sections.json` again, each in one Write call, and plan again.
- These two files may be written again for this case only. Every other working file keeps the write-once rule.
- **Two repairs at most.** After the third refusal, wait for the agents still running, and reply with this error. There is no plan to `fail`:

  ```text
  TACHI THREAT MODEL FAILED: check-failed
  Stage: threats-md
  Script: tachi-stage.py plan, exit 3. The ID map was refused three times: <each rule in the last refusal, with its count>
  Remedy: re-run the command in a fresh output directory, and report the refused ID map if it fails again
  Kept for diagnosis: {out}/.tachi-build
  ```

  The command already routes this first line to Step F with `check-failed`.

## 5. The check after the join

`check-threat-model.py` calls the same function with the reference set's open IDs as `opened`. Any problem is a `provenance` error, exit 4, in the place in the error order where the map's keys and lengths are checked today. The message names the rules that broke, and then the dispatches or findings involved, in today's form.

- A missing or invalid map stays an `envelope` error, exit 4, as today.
- **A pinned file that can't be taken** stays ahead of the map's rules, as today, because rules 3 and 4 read it.
- The prefix check, the one-entry-per-finding check and the `id:reissued` warning don't change.
- The `renumbered` and `folded` counts don't change. They count IDs that differ from the agent's own, such as an `OI-` finding numbered as `LLM-`. Nothing is dropped there.

## 6. The baseline listing

`baseline-index` prints nine keys for each finding: today's ten without `location_key`. The other keys, their order and the exit codes don't change.

## 7. What users read

**NEW**, in every copy: `Findings discovered in this run. Some may repeat findings carried from the baseline`.

**The note** has the code `architecture:unchanged` and this detail:

> The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from a fresh reading, and many may repeat carried findings.

- It is given when `reassess/plan.json`'s `facts.state` is `unchanged` and at least one open finding is NEW without the prefix `AGP-`.
- It comes after `likelihood-calibration` and before the pass's notes.
- It joins the closed list `ADVISORY_CODES`. It changes no count, status or exit code.

## 8. Contracts and ADRs amended in place

| File | What changes |
|---|---|
| F-374 `cli.md` | The exit table's row 3, `plan`'s codes for `threats-md`, `baseline-index`'s keys, the check |
| F-374 `threat-model-records.md` | The map's grammar line, and the protocol's write-once step |
| F-374 `part-files.md` | The planner's reads, and the note codes |
| F-374 `module-signatures.md` | `idmap_problems`, and the note codes |
| F-488 `pr2-detection.md` | The definition of NEW, the note codes, the NEW row of the delta rule |
| ADR-018 | Phase 3's match and its tie-breaking are withdrawn for new findings |
| ADR-050 | D4 row 3, D6's projection, D7's Phase 3 bullets, D11's dispositions and write-once rule, D12's targets and notes, the Known limitations |
