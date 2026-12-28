---
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "Covers FR-1 to FR-13. The live runs' pass conditions match the SCs, the hold and the closing duties are explicit, and a failed run names the refused rules to the user. PM-10 to PM-15 folded in as worded, and INFO PM-16 to PM-18 too. Full review: .aod/results/pm-502-plan.md"
  architect_signoff:
    agent: architect
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "0 CRITICAL, 1 HIGH, 5 MEDIUM, 5 LOW, all folded in; no new round needed. PD-1 to PD-11 approved. AR-1 (HIGH): the list-length repair could have dropped a finding and passed every rule, so a wrong record count now fails the run. The rules gave no false refusal on nine saved runs. The ADR amendments belong in W0. Full review: .aod/results/architect-502-plan.md"
  techlead_signoff: null  # signed on tasks.md
---

# Implementation Plan: No New Finding Is Filed Under an Old One

**Branch**: `502-baseline-match-by-code` | **Date**: 2026-12-27 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/502-baseline-match-by-code/spec.md`

## Summary

On a baseline run, tachi drops a new finding when its restarting counter and component happen to equal an old finding's. This plan removes the match from the instructions, and adds one check in code: the run's ID map must give every returned finding its own ID. The planner applies the check before any part of `threats.md` is written, when the orchestrator can still repair the map. The threat-model check applies it again after the join.

Three things make it small:
- the planner already loads every file that the rules need, except the map and the records, and loaders exist for both;
- exit 3 already means "not failed, more work to do", and notes already have a channel to the user;
- nothing is added to the pipeline: no stage, agent, schema version or shipped file.

Most of the work is in the tests. About 150 tests plan a `threats.md` with no map, or with one that the new rules refuse.

## Technical Context

**Language/Version**: Python 3.9+ for shipped scripts; Markdown for agent text
**Primary Dependencies**: None beyond the standard library
**Storage**: Files under `{out}/.tachi-build/`, with their current schemas
**Testing**: pytest, in `tachi-install-fidelity.yml` (`f374-offline` with the 80% coverage gate, and `f374-py39-floor`)
**Target Platform**: macOS and Linux, inside Claude Code
**Project Type**: Single project: scripts, agent instructions and their tests
**Performance Goals**: The check is linear in the number of findings. It adds no agent call and nothing to the orchestrator's context on a run that needs no repair
**Constraints**: Patch release. Python 3.9 floor. Closed key sets. No test run in the shared checkout (#365). The PR waits unmerged for #511
**Scale/Scope**: 13 FRs. Five scripts, four instruction files that teach the match, eight more texts with a few lines each, two templates, one schema file, two ADRs, five earlier contracts, and eleven test modules

## Constitution Check

*GATE: evaluated before Phase 0 and after the Phase 1 design. **PASS**, with no violations.*

- **I. General-Purpose.** The rules are generic over findings and IDs. PASS.
- **II. API-First.** There is no API. The interface is [`contracts/idmap-check.md`](contracts/idmap-check.md), written before the code. PASS.
- **III. Backward Compatibility.** Earlier baselines load unchanged (FR-12). `baseline-index` loses one key, which only Phase 3a read. Users see more NEW findings on a baseline run. That is deliberate, disclosed in the release notes (FR-13), and held until #511 can link the repeats (M-3). PASS.
- **IV, V.** Not applicable as written. The equivalents hold: the map and the records are untrusted input, read through the strict loaders, and nothing leaves the run directory. PASS.
- **VI. Testing Excellence.** Each rule has a test that fails before its code exists. New code has at least 80% line coverage: the changed scripts are in `coverage-f374.ini` already. PASS.
- **VII. Definition of Done.** Offline gates, four live runs and a review of each. `tasks.md` carries the DoD block. PASS.
- **VIII. Observability.** A refusal names every problem. A failed run names the rules that broke. A KB entry is written at delivery. PASS.
- **IX. Git Workflow.** Feature branch, one draft PR titled `fix(502):`. PASS.
- **X. Product-Spec Alignment.** Every FR traces to the PRD. The PM's nine spec findings are folded in. PASS.
- **XI. Triad.** PRD and spec are signed. This plan needs the PM and the architect. PASS.

**After the design:** PASS. No dependency, agent tool or new write location was added.

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Shipped scripts | Python 3.9+, standard library | No new file, so `INSTALL_MANIFEST.md` doesn't change |
| Instructions | Markdown | Agents keep their tools |
| Run files | JSON with closed, versioned keys | `tachi.idmap/1` keeps its version |
| Tests and CI | pytest, GitHub Actions | Existing jobs. No new module, so no change to the module lists |

## Components

| Component | Change |
|---|---|
| `scripts/tachi_parts.py` | `idmap_problems`, the one function that holds the rules (contract §2); `architecture:unchanged` joins `ADVISORY_CODES`; the docstring of `validate_idmap` |
| `scripts/tachi-stage.py` | `plan --stage threats-md` reads the records and the map, and refuses with exit 3 (§3); `baseline-index` drops `location_key` (§6) |
| `scripts/check-threat-model.py` | The same rules after the join (§5); FR-9's note (§7) |
| `scripts/join-threats-md.py`, `scripts/assemble-report.py` | The definition of NEW |
| `.claude/agents/tachi/orchestrator.md` | Phase 3a becomes numbering only; the ID map; the numbering rules; plan's exit 3 with the repair and the reply after a third refusal; the write-once exception; Phase 0's projection line |
| `baseline-correlation.md`, `tachi-orchestration/SKILL.md`, `dispatch-record-brief-shared.md` | The match, the similarity step, the location key and the old entry forms go |
| `coverage-requirements.md`, `sarif-specification.md`, `dispatch-rules.md`, `finding-format-shared.md`, `output-schemas.md`, `validation-checklist.md` | A few lines each: merging, numbering from 1 (`finding-format-shared.md` 75 and 94, `output-schemas.md` 105 and 298, `validation-checklist.md` 35), and NEW as "not present in baseline" |
| `.claude/commands/tachi.threat-model.md` | The new note, and the refused rules in Step F's `--detail` |
| `README.md` | Two sentences: findings aren't deduplicated, and a NEW finding may repeat a carried one |
| `templates/tachi/output-schemas/threats.md` and `threat-report.md`, `schemas/finding.yaml` | The definition of NEW |
| Architecture pages: system design (with its mirror), tech stack, the index | The old match, and #502 as a known limit |
| `docs/guides/ISOLATED_OPERATION_TACHI.md`, `docs/standards/CLAUDE_PERMISSIONS.md` | One line each: `sections.json` is no longer "written once" (AR-17) |
| ADR-018, ADR-050, and five contracts of F-374 and F-488 | Dated amendments (contract §8) |

## Data Flow

```mermaid
flowchart TB
  P2["Phase 2: typed agents return findings"] --> REC["records/: one per dispatch, with its count"]
  P2 --> P3["Phase 3: every returned finding gets its own ID"]
  RC["reassess/checked.json: each carried finding's outcome"] --> P3
  P3 --> MAP["idmap.json"]
  P3 --> SEC["sections.json: the open list"]
  MAP --> PLAN{"plan --stage threats-md: four rules"}
  REC --> PLAN
  SEC --> PLAN
  RC --> PLAN
  AGP["phase1/agp.json: planned AGP- findings"] --> PLAN
  PLAN -->|"exit 3: every problem listed"| FIX["Repair, at most twice"]
  FIX --> MAP
  FIX --> SEC
  PLAN -->|"exit 0"| PARTS["Parts, then the join: threats.md"]
  PARTS --> CHK{"check-threat-model.py: the same rules"}
  MAP --> CHK
  CHK -->|"exit 4"| FAIL["The run fails"]
  CHK -->|"exit 0 or 5, with FR-9's note"| DONE["Report and SARIF"]
```

## Project Structure

### Documentation (this feature)

```
specs/502-baseline-match-by-code/
├── spec.md                     # PM-approved
├── research.md                 # findings and the impact map
├── plan.md                     # this file
├── data-model.md
├── quickstart.md               # how to verify, offline and live
├── contracts/idmap-check.md    # rules, refusal, repair, note
├── feasibility-check.md        # team-lead, define stage
├── test-results/               # reproduction, then gates and live runs
└── tasks.md                    # /aod.tasks
```

### Source code (repository root)

```
scripts/tachi_parts.py, tachi-stage.py, check-threat-model.py, join-threats-md.py, assemble-report.py
.claude/agents/tachi/orchestrator.md
.claude/skills/tachi-orchestration/{SKILL.md,references/}
.claude/skills/tachi-shared/references/
.claude/commands/tachi.threat-model.md
templates/tachi/output-schemas/, schemas/finding.yaml
docs/architecture/
tests/scripts/          # eleven existing modules, the generator and its fixtures
```

**Structure Decision**: the existing layout. No new shipped file and no new test module.

## Phase 0: Plan-Stage Decisions

| ID | Decision | Why | Not chosen |
|---|---|---|---|
| PD-1 | One pure function in `tachi_parts.py` holds the rules, and both scripts call it | The planner and the check can't disagree. It is tested without a run directory | Two copies. Or the check importing from `tachi-stage.py`, whose name can't be imported normally |
| PD-2 | The planner reads the records itself, through `read_document`, with `_require_phase2`'s way of listing them | Rule 2 needs each `complete` record's `count`. The code exists | Moving `check-threat-model.py`'s `Records` class to the shared module: it also checks briefs, prompts and snapshots, which the planner doesn't need |
| PD-3 | A bad record, or none at all, is exit 2, and a bad map is exit 3 | Exit 3 promises that a repair can work. Rewriting the map can't mend a record. Such a run fails today too, after the join | Exit 3 for both |
| PD-4 | A refusal has its own printed object and one stderr line, and isn't a `StageError` | A `StageError` prints a failure banner on stderr and nothing on stdout. The run hasn't failed | A new exception type in the shared entry code |
| PD-5 | The loader still reads the old entry forms | It lets rule 1 name the entry, its dispatch and its position (ruled at define). The schema version stays | Narrowing the pattern: every old entry becomes "invalid map", with no hint which finding to repair |
| PD-6 | The map isn't pinned in the plan | The check after the join applies every rule to the final map and file. A pin would change the plan's closed inputs, their contract and their tests, and catch nothing more | Pinning it as an input |
| PD-7 | After the join, rule 4 reads the open findings of `threats.md` | The joiner refuses a file whose Section 7 differs from the manifest's `open` (S-6) | Reading the manifest again |
| PD-8 | The number of refusals is counted by the orchestrator, and nothing is stored | It matches the other bounded retries (S-4). A counter on disk would be a new run file with a schema | A counter file |
| PD-9 | A third refusal is reported as `check-failed`, with no `fail` call for the stage. So is a record whose `count` is wrong, at once | There is no plan to fail. The command already sends this reply to its own failure step, and passes the refused rules to the run-level `fail` as `--detail` (S-5). A record can't be rewritten, and cutting the list to fit it would drop a finding | A new reason code |
| PD-10 | In the check, one call to the shared function replaces today's tests of the map's keys, lengths and targets. The prefix test stays, with the plain entries | Today's target test accepts `=`, `~` and `>`, which no longer exist | Adding the rules beside the old tests, which would leave dead code |
| PD-11 | Earlier contracts, the code that they describe and the tests that read them reach the branch in one push. Each lane commits its own files, and the drift tests run on the integrated tree. No push happens between lanes | The drift tests compare one lane's contracts with another lane's code, so no lane can be green alone | One commit for all of it, which would join three lanes' work |

**Constraint for #511.** It needs to know which findings are NEW and which are carried, from the joined file. This plan keeps both statuses and both ID sets as they are, so #511 builds on the joined `threats.md` and needs nothing from here.

## Technical Approach

### 1. The rules (contract §2)

`idmap_problems(records, counts, carried, planned, opened)` returns the list of problems. It walks the dispatches in ID order and each list in its own order. The tests are a table: one row for each `rule`, one for each edge case in the spec, and two for the valid maps.

### 2. The planner (§3)

`_plan_threats_md` keeps its order: the manifest, then the pinned files. The check comes after them and before the plan is written. The pins' documents are already loaded in `_run_pins`, which today returns only their digests, so it hands back the two that the check needs.

`_run_plan` prints either the plan or the refusal, and returns 0 or 3. `plan_stage` stays the one function behind it, and its other stages can't return a refusal.

### 3. The check after the join (§5)

`Provenance` gets its map problems from the shared function. `_first_error` reports them as `provenance`, in the place where the map's keys and lengths are reported today. The counts that go to the record don't change.

### 4. The note (§7)

`check-threat-model.py` already holds the re-assessment plan's `facts` and each finding's status. The note needs one condition over both.

### 5. The instructions

- **Phase 3a** keeps its place and its name, because other texts refer to it, and says only this: in a baseline run, every finding is NEW, with the next number above the high-water mark of its prefix. Nothing is matched and nothing is merged.
- **The STRIDE and AI table steps** say "starting at 1". They get the baseline case.
- **The ID map** has one entry form.
- **The planning step** gets the exit-3 row and the repair table, in the contract's words, and the reply after a third refusal.
- **The write-once rule** names its three exceptions, the existing one included, and lines 601, 663 and 731 agree with it, as does `dispatch-record-brief-shared.md:179`.

One writer edits all of these. #502 came from three texts that taught one rule in different ways.

### 6. The tests

The order matters, because most failures would otherwise hide the few that count:

1. **Fixtures first.** The generator writes plain IDs for `forms` and `truncation`, and adds records and a map to `threats-md` and `threats-md-legacy`. The returns that were filed or merged leave their records, so no `threats.md` changes and the diff stays readable.
2. **One helper in each harness** builds the records and the map for the manifest's `open` IDs, less the carried and the planned ones (AR-16), so the roughly 60 planning tests in `test_tachi_stage.py` and `test_reassessment_pass.py` get valid ones from one place. `test_threat_model_checks.py`'s `World` takes its manifest's `open` and its carried outcomes from its own `threats.md`.
3. **New tests for the rules,** which fail until the code exists. One test lists and plans over the baselines that the suite already holds (FR-12). FR-3's unchanged SARIF is proved once, in a scratch clone, against v4.48.9's generator (AR-21).
4. **Pins.** The contract-text pins move with the texts. A new search test holds FR-2 over every file that `install.sh` installs and the maintained architecture pages. It looks for the match, the three entry forms, the similarity step, numbering from 1 without the baseline case, and any description of NEW that says or implies "not in the baseline". It lists its exceptions by file and reason, such as the attack trees' own similarity rule.

### 7. Live runs

| Run | Passes when |
|---|---|
| R1: the reproduction's input, without `--skip-report` | The run finishes with its report. No refusal is needed. Each record's `count` equals the number of findings in the agent's reply, and every returned finding has a row of its own under a new ID. There is no `id:reissued` warning. The note is shown, and both `threats.md` and `threat-report.md` print the new definition of NEW. SC-2b is read on this run |
| R2: a second generation, over R1 | The same, except for the report and SC-2b. The growth in findings is recorded |
| R3: v4.48.9's matching text with the new scripts | At least one entry is refused. Every refused entry is repaired in at most two corrections, each repaired list is as long as the agent's reply, the run finishes, and every returned finding has a row of its own under a new ID. There is no `id:reissued` warning. The number of refused entries is recorded |
| R4: no baseline | It finishes with no refusal, and every returned finding has a row of its own |

Each run records its Claude Code version and its number of refused maps. R2 to R4 may use `--skip-report`. One `id:reissued` warning in any run goes to the product manager before the merge (S-7). The trip-wires are in section 7 of the feasibility check. No saved baseline run has a valid map, so R1 is the first proof that a good one is accepted.

In R3 only the matching text is v4.48.9's: Phase 3a and the ID map in `orchestrator.md`, and the same parts of the three reference files. The planning step and its repair text are new ([quickstart.md](quickstart.md)).

Refusals are counted from the session's transcript. R1, R3 and R4 run side by side. The analysis scripts in `~/.tachi/runs/502/` count findings against rows, and need their fold logic removed.

### 8. The hold and the closure

- **The hold.** When W4 is done, the PR is ready and stays unmerged until #511 is ready. The maintainer decides whether to merge this patch alone if #511 misses its measure, if its estimate passes 3 eng-days, if it needs a minor release that #364 blocks, or once 7 calendar days have passed since this PR was ready (TW-HOLD).
- **Before the merge.** The branch takes `main` in, and repeats the live runs that a changed shipped file affects, with at most two attempts for each. This branch and #511's are tested together, and any live run here that used a file which #511 changes is repeated on the combined branch. This PR merges first, then #511's, and one release holds both.
- **Release notes.** The GitHub release's text states FR-13's four points with the measured figures, and FR-10's sentence word for word. If #511 is in the release, point 4 describes the links.
- **Before #502 closes.** Its second acceptance criterion is replaced on the issue with M-1 and M-2 and a link to the PRD. #475 is closed with the evidence. #503 has the new evidence. The follow-up for NG-3 is filed, and one for NG-6 if SC-2b finds a loss.
- **If the work runs long,** FR-9 goes first. FR-1 to FR-6 are never cut.

## Build Order

| Wave | Work | Gate |
|---|---|---|
| W0 | Pre-state; the gate runner's environments, which went with F-488's run directory; the ADR amendments; the fixture lane starts | The architect accepts the amendments |
| W1 | Lane A: the rules, the planner, their tests. Lane B: the check, the note, the definition of NEW. Lane C: the instructions, pages, contracts and text pins. Lane F: fixtures. Beside them, the release notes and the analysis scripts | Each lane's own tests pass in its tree, except the drift tests that need another lane, which the lane lists. All eleven modules pass on the integrated tree, before the push |
| W2 | The four offline lists side by side, one push, three reviews side by side, and the fixes that they need | No open HIGH finding; CI green |
| W3 | R1 to R4, and SC-2b's reading | The PM rules on what is found |
| W4 | One fix wave and the runs that it affects | As W2 and W3 |
| W5 | The maintainer's confirmation, then the wait for #511, `main` taken in, the combined test, merge, release, closure | The hold ends (M-3) |

Lane B needs lane A's function, so A commits it first. Lane B's tests need lane F's maps.

## Risks

| Risk | Answer |
|---|---|
| The model keeps matching | The text is gone, the planner refuses, and the check stands behind it. A refusal in R1, R2 or R4 is a text defect and trips TW-REPAIR |
| A repair cuts a list to fit a wrong count, which would drop a finding and pass every rule | The repair text forbids it, and the run fails instead (contract §4). R3 compares each repaired list with the agent's reply |
| A repair fixes the map and forgets the tables | Rule 4 compares the map with the manifest. The joiner compares the manifest with the file |
| A repair reuses a number | The text states the high-water rule, and `id:reissued` in any live run goes to the PM (S-7) |
| The fixture change hides a regression | The generator changes in its own commit, and its diff is read before any code lands on it |
| The search test for FR-2 is too strict or too loose | It lists its exceptions by file and reason |
| `main` moves during the hold | The branch takes it in before the merge, and repeats the runs that a changed shipped file affects |

## Complexity Tracking

No constitution violation to justify.
