---
description: "Task list for Feature 503: a stuck threat agent can't hold a run"
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "Every story, FR, SC and ruling has a task, with no scope creep, and the cut order is the PRD's. 0 high, 4 medium, 5 low (PM-21 to PM-29), all folded in. TW-0 read at 0.88: nothing is cut. Full review: .aod/results/pm-503-tasks.md"
  architect_signoff:
    agent: architect
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "0 critical, 0 high, 2 medium, 6 low (AR-32 to AR-39), all folded in. AR-32 and AR-33 were two pins that would have turned CI red with no task. Every pin of the old wait has one owner. Full review: .aod/results/architect-503-tasks.md"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "0.88 eng-days in all (floor 0.49, ceiling 1.81). TW-0 doesn't fire. 0 high, 6 medium, 2 low (TL-20 to TL-27), all folded in: at most four live sessions at once, and a way forward when an early run fails. Full review: .aod/results/team-lead-503-tasks.md"
---

# Tasks: A Stuck Threat Agent Can't Hold a Run

**Input**: Design documents from `specs/503-wave-deadline/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/wave-wait.md, quickstart.md, and the plan-stage probes ([`test-results/probes.md`](test-results/probes.md))

**Tests**: required (constitution VI). A test that pins new behavior is written first and seen to fail. A pinned text changes in the same commit as its pins.

**Organization**: by user story. The wave in each task says when it runs. "Contract" means [`contracts/wave-wait.md`](contracts/wave-wait.md), and it governs where a task words something differently.

> **Definition of Done** (canonical bar = constitution VII):
> 1. ✅ Pushed to Production: the patch release that holds this fix is published.
> 2. ✅ Tested: all automated tests pass, with at least 80% coverage on new code. SC-1, SC-2, SC-3, SC-4 and SC-7 pass in live runs. If one still misses after one repair, the fix isn't released and the maintainer decides. SC-5 (unless it was cut) and SC-6 are recorded, and the product manager has ruled on them.
> 3. ✅ User Validated: the maintainer reads the release notes and R1's record, and confirms them. No agent can give this confirmation.

<!-- DOD-ACK -->

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run beside the other [P] tasks of its wave (different files, nothing unfinished to wait for)
- **[Story]**: US1 (a stuck agent doesn't hold my run), US2 (a slow agent isn't mistaken for a stuck one, and a normal run still works), US3 (I know what is bounded)
- **[MANUAL]**: a live Claude Code session. Claude drives it

## Lanes

One writer for each file. One exception: T004 edits section 9 of `test_contract_text_374.py` (the key-set families, and their lines in the module's docstring), and lane B doesn't touch that section. Each lane works in its own worktree, ADR and PM too, and nobody commits while another agent is writing in the same tree. T011 and T012 go to one agent, one after the other, or each to a worktree of its own.

| Lane | Agent | Owns |
|---|---|---|
| X | `devops` | worktrees, pushes, the PR, the merge, the release, issues |
| ADR | `architect` | ADR-050, the checkpoint |
| A | `senior-backend-engineer` | `scripts/tachi_parts.py`, `scripts/tachi-stage.py`, `tests/scripts/test_wave_wait.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_reassessment_pass.py` |
| B | `senior-backend-engineer` | `orchestrator.md`, `tachi.threat-model.md`, the shared and coverage references, `test_contract_text_374.py`, `test_contract_text_488.py` |
| C | `senior-backend-engineer` | the contracts of Features 374 and 488, the guide, `CLAUDE_PERMISSIONS.md`, the architecture pages with the mirror, the workflow, two docstrings in `test_sarif_identity.py`, and `test_agent_privilege_guard.py` only if its lists need the new path |
| F | `tester` | the stand-ins, scratch projects, release script and transcript reader, all outside the repository in `~/.tachi/tools/503/` |
| G | `orchestrator` | wave integration, and `test-results/gates.md` as its only writer |
| L | `tester` | the live runs and their records |
| REV, SEC | `code-reviewer`, `security-analyst` | their review records |
| PM | `product-manager` | rulings and release notes |

The `tester` lanes write pytest or a markdown record, and never Gherkin. A lane that needs a change in a file that it doesn't own reports it to G, and doesn't make it.

---

## Phase 1: Setup (W0)

- [ ] T001 [P] Create the lane worktrees under `~/.tachi/wt/503-*` at once, so that the other lanes can start. Copy #511's lane scripts, `pre.sh`, `mkproj.sh` and `lane-brief.md` to `~/.tachi/tools/503/`, and change every `511` and `502` in them: the worktrees, the refs, the commit prefix and trailer, the brief's sources and the clone that `mkproj.sh` installs from. Copy `gate.py`, `derive-mods.py`, `times.json`, `counts.json` and the module lists from `~/.tachi/runs/511/` to `~/.tachi/runs/503/`, change the paths in them, make its `gates`, `lanes` and `work.noindex` directories, and link its two Python environments there. Run one small module through `gate.py` before the lanes start their tests. Then run the offline gate lists on the branch's tip, side by side in scratch clones, and report the pre-state to G (X)
- [ ] T002 [P] Amend `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` in F-511's form: a dated note beside the text it changes, marked `Proposed (Feature 503)`, a clause in the status line, a References bullet and a Revision History row. D3: `waves/` in the run directory's layout. D6: the watch (start files, slices, the `waiting` answer, the clock), its pass mode, the note that says the Agent tool has no foreground option (it now says which kinds of session run them in the foreground by default), the sentences that say the watch writes nothing, resumes its caller and exits as soon as its wave is recorded, and the cost (under D6 and again under Consequences). D16: `f374-macos` also runs `test_wave_wait.py`. D6 also records the one exception to "no agent outlives the layer that dispatched it": a watch that failed (contract section 4, step 3). The completion rule's four quoted sentences stay word for word (ADR)

**Checkpoint**: the pre-state is green, and the amendments stand. Lanes A and F may start beside both.

---

## Phase 2: Foundational (W1, lane A)

These block the live runs and nothing else: lanes B and C work from the contract.

- [ ] T003 Write `tests/scripts/test_wave_wait.py` with contract section 6's rules 1 to 10, for both kinds of wave. Rule 8 starts two real processes on a scratch copy with lowered constants, ends in under 5 seconds, and on macOS also runs under `/usr/bin/python3` when that is 3.9 or later. Rule 7 covers the three rows of the clock table by replacing the platform, the version and the constant. See them fail (A)
- [ ] T004 Add the `tachi.wave-start/1` schema to `scripts/tachi_parts.py` (key set, size cap, validator, `_DOCUMENTS` entry, the counts in its docstrings) and the `waves/` clause of the run grammar with its docstring. Pin them in `tests/scripts/test_tachi_parts.py`: the key-set table, the document list with its cap, the declared and undeclared paths. **In the same commit**, give `tests/scripts/test_contract_text_374.py` a family of key sets for this feature, parsed from the table in section 2 of `contracts/wave-wait.md`, and count it in the test that keeps the names whole (A, after T003)
- [ ] T005 Change the watch in `scripts/tachi-stage.py` as contract sections 1 to 3 say: `_system_clock`, the start files, the slice and its `waiting` answer in `_wait` for `watch` and `watch_reassess`, `slice_seconds` as a function argument alone, and the header, docstrings, comments and `--help`. **In the same commit** move the pins: in `tests/scripts/test_tachi_stage.py` the shared helper makes a run-level plan, the fake clock replaces `_system_clock`, the cases that ran to 5,400 s in one call make calls until the deadline, and "writes nothing" becomes "writes the starts and nothing else"; in `tests/scripts/test_reassessment_pass.py` the same for the pass's cases (A, after T004)

**Checkpoint**: T003's tests pass, under Python 3.9 too.

---

## Phase 3: User Story 1, a stuck threat agent doesn't hold my run (Priority: P1) 🎯 MVP

**Goal**: an agent that never returns is timed out at its wave's deadline, and the run ends with a report or a clear error.

**Independent Test**: R1 of [quickstart.md](quickstart.md).

- [ ] T006 [US1] Replace the wait in `.claude/agents/tachi/orchestrator.md` with contract section 4: the Dispatch section's watch paragraph and exits, the rule for a return and a timeout in the same resume, the completion rule's two sentences, When a Lineage Is Exhausted, and the places that name the watch (the workflow's step 4, parallel and sequential mode, the re-dispatch paragraph). Turn the pins over in `tests/scripts/test_contract_text_374.py` in the same commit, by contract section 6's rule 11: `run_in_background` on the Agent calls, the order of the steps, and the one exit that doesn't wait (S-7) among them. Report the file's size before and after to G (B, W1)
- [ ] T007 [US1] Do the same for the re-assessment pass and Phase 3b in `.claude/agents/tachi/orchestrator.md`, and for `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md`, `.claude/skills/tachi-shared/references/part-file-contract-shared.md` (its first sentence on how a dispatcher waits, and no other, and in the same commit its `tachi-reference-check` line, with the value that `test_reference_paths.py` prints) and `.claude/skills/tachi-orchestration/references/coverage-requirements.md`, with their pins in both contract-text modules. Run `test_reference_paths.py` too (B, after T006)
- [ ] T008 [US1] Add the rule on late agents to `.claude/commands/tachi.threat-model.md` (contract section 5), with references to it in Step F and the final summary, and pin its bold words (B, after T007)

---

## Phase 4: User Story 2, a slow agent isn't mistaken for a stuck one, and a normal run still works (Priority: P1)

**Goal**: ordinary runs complete in `claude -p` at default settings, and no working agent is timed out.

**Independent Test**: O1, O2 and O3 of [quickstart.md](quickstart.md).

- [ ] T009 [US2] Say in Step 2 of `.claude/commands/tachi.threat-model.md` how the orchestrator is started and what to do when the call returns at once (contract section 5), and pin it (B, after T008)
- [ ] T010 [US2] Pin what must not change, in `tests/scripts/test_contract_text_374.py`: Phase 5 waits by ending its turn and has no watch, the completion rule is still one text in its four files, and the scoring and controls commands don't change. Give Phase 5's section in `.claude/agents/tachi/orchestrator.md` its own waiting sentence (B, after T009)

---

## Phase 5: User Story 3, I know what is bounded (Priority: P2)

**Goal**: every document says what has a deadline, and the release notes hold FR-9's eight points.

**Independent Test**: a reader who has only the notes and the guide answers US-3's questions.

- [ ] T011 [P] [US3] Amend the earlier contracts with dated notes that point to `wave-wait.md`: `specs/374-large-architecture-pipeline-resilience/contracts/threat-model-records.md` ("The watch" and the order of writes), `cli.md` (the watch's row and its exits), `module-signatures.md`, `part-files.md` (the run grammar), and `specs/488-scoring-delta-rules/contracts/pr2-detection.md` sections 5 and 12. `threat-model-records.md` also says which kinds of session run agents in the foreground by default (C, W1)
- [ ] T012 [P] [US3] Correct `docs/guides/ISOLATED_OPERATION_TACHI.md` ("A stage that has hung": all three kinds of wave are bounded, both deadlines, about 4.5 hours for an agent that hangs on every attempt, the stages that still have no deadline with today's remedy, and a `claude -p` process that can stay open for 10 minutes after its last message; which kinds of session run a subagent's agents in the foreground by default; the path table; the plan's note on Manual mode) and `docs/standards/CLAUDE_PERMISSIONS.md` section 8 (the Writes cells of the orchestrator and of `/tachi.threat-model`, the paragraphs on Writes and on stage directories, and the path rows, which say that the orchestrator's `watch` call writes `waves/`) in one commit, because a test compares them (C, W1)
- [ ] T013 [US3] Update the architecture pages: `docs/architecture/01_system_design/README.md` (the watch's row, and a Feature 503 entry from the plan's Components, Data Flow and Tech Stack) with its mirror `tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md` in one commit, made by `tests/fixtures/regenerate-baseline.sh` and not by copying, with no other file of the mirror changed, and the known-limit sentences in `docs/architecture/README.md` and `docs/architecture/00_Tech_Stack/README.md`. Add `test_wave_wait.py` to `.github/workflows/tachi-install-fidelity.yml`: `paths:`, `f374-offline`, `f374-py39-floor` and `f374-macos` (correct the comments and the step's name there, and the two docstrings in `tests/scripts/test_sarif_identity.py`, which say that this job runs one module alone), with `contracts/wave-wait.md` in `paths:` (C, after T011 and T012)
- [ ] T014 [P] [US3] Draft `specs/503-wave-deadline/release-notes.md` with FR-9's eight points and the plan's three further ones, and gaps for the measured figures. Check Claude Code's words at their source (PM, W1)

---

## Phase 6: Gates and reviews (W1 to W2)

- [ ] T015 [P] Build the live kit in `~/.tachi/tools/503/`: the three plants, by a method that PB-2 showed to hold for 60 minutes (never a server tool at its default timeout, which lets go after 30), the release script, a version of `mkproj.sh` that makes the scratch project for each of the eight runs, and the reader that prints quickstart's "What is read from each run" from the transcripts. Try the reader on the plan stage's probes and on one #511 run. PB-2 passed with the hook, so use it first, and try it once on a background agent inside the orchestrator (F, W0 to W1)
- [ ] T016 Integrate the lanes. Search the live documents for the old wait's phrases, as FR-8's acceptance says, and record what remains and why. Derive the gate's module lists again from the integrated workflow. Run every changed module on the integrated tree, then the offline gate lists side by side in scratch clones, with the 80% coverage gate, and `test_wave_wait.py` on macOS. Record it in `test-results/gates.md`, with the pre-state, the orchestrator file's size and the projection for W1 (G, after W1)
- [ ] T017 [P] Architect checkpoint on the integrated branch against the contract and the ADR amendments, in `test-results/checkpoint.md` (ADR, after T016)
- [ ] T018 [P] Code review, in `test-results/code-review.md` (REV, after T016)
- [ ] T019 [P] Security review, in `test-results/security-review.md`: a late agent's text on its way into the main session, the start files' guards, the `waves/` path and the orchestrator's privileges (SEC, after T016)
- [ ] T020 Fix what the reviews need, each in the lane that owns the file. The reviewer who raised a finding closes it. Run the gates that the fixes affect. Read the projection for W2 (A, B, C, with G, after T017 to T019)
- [ ] T021 Push once, when T020's gates pass, and check that CI is green on that head. It runs beside the live runs. A red run with no clear cause goes to `debugger` before another push. This is CI run 1 (X, after T020)

**Checkpoint**: no open HIGH finding.

---

## Phase 7: Live runs (W3)

Set-up, order and conditions are in [quickstart.md](quickstart.md). At most four sessions run at once, and no gate list or other local test runs beside them. Before T022, read the account's five-hour and weekly usage and write both down. If less than 15 points of the weekly limit are left (an estimate for eight runs and one set of repeats), ask the maintainer before R3 and O2 start. A run that a usage limit interrupts isn't an attempt: repeat it after the reset.

A run that has failed twice gets no third attempt (TW-L). Repeating a run because a repair changed what it tested isn't a failed attempt. **If a wave of R1 isn't bounded, or if O1 to O3 show an early report, a return that isn't recorded or a main session that doesn't wait inside the call (TW-DESIGN, TW-ORD), start no further run, and stop O2 and R3.** T027 then rules at once on what there is, T028 makes the repair, and the runs start again in quickstart's order. That is the metric's one repair: if it misses again, the maintainer decides. Once the first live run has started, any change to a shipped file falls under the PRD's repeat table, a fix for T021's CI included.

- [ ] T022 [P] [MANUAL] [US1] R1: `claude -p`, stuck agents in all three kinds of wave. First install all eight scratch projects from T020's commit, and check in each that the watch, `orchestrator.md` and `tachi.threat-model.md` are that commit's, apart from the two lowered deadlines. Record it in `test-results/live-R1.md` (L, after T015 and T020)
- [ ] T023 [P] [MANUAL] [US2] O1 and O3: ordinary runs in `claude -p`. Record them in `test-results/live-O.md` (L, beside T022)
- [ ] T024 [MANUAL] [US2] R3 and O2: the large system at maximum and at default effort. R3 starts when R1's first wave was timed out correctly and O1 and O3 are through Phase 2 with no early report. O2 starts when O3 has also ended. Record them in `test-results/live-O.md` and `test-results/live-R3.md`, with SC-6's figures (L)
- [ ] T025 [MANUAL] [US1] R2 (terminal) and R2b (`claude -p`): one agent stuck on every attempt. Record them in `test-results/live-R2.md` (L: R2b when O1 has ended, R2 when R1's process has ended)
- [ ] T026 [MANUAL] [US2] R4: a terminal run with no stuck agent, through the trees and the report. Record it in `test-results/live-R4.md` (L, when R2b has ended)
- [ ] T027 Rule on the live runs in `test-results/rulings.md`: SC-1 to SC-7, any event, any deviation, and what the fix wave holds. Read the projection for W3 (PM, after T022 to T026, or at once when a run stops the wave)

---

## Phase 8: Fix wave and ready (W4, W5)

- [ ] T028 Fix what T027 lists, each in the lane that owns the file, and have the reviewer read the fix's own diff. G integrates the fix and runs the gates. Then push (CI run 2) if a shipped file, a test or the workflow changed since T021, and beside it repeat the live runs that the PRD's table names for that kind of repair. T027 rules on every repeated run. Check that CI is green on that head. Read the projection for W4. If a required metric still misses after one repair, stop: the maintainer decides (A, B, C, G, REV, L, X)
- [ ] T029 [US3] Fill the gaps in `specs/503-wave-deadline/release-notes.md` from the live runs. A fresh reader who has only the notes and the guide answers US-3's questions. Check the merge conditions point by point in `test-results/ready.md`. Then give the maintainer R1's record and the notes, and ask for three things: their confirmation, whether the published notes of v4.48.6 and v4.48.9 get the line that you propose for each, word for word, and the merge. Read the projection for W5 (PM, `tester` as the reader, after T028)
- [ ] T030 When the maintainer says to merge: push what isn't pushed yet (the live records, the rulings, the notes, `ready.md`, and any correction of the guide from T029), the last CI run, about 45 minutes, and check that CI is green on that head. Replace the first acceptance criterion on #503 with M-1's wording and a link to the PRD. Mark PR #521 ready, and merge it with a squash subject that starts with `fix(503):` and a body that names no other issue with a closing word. Merge the release PR. **Publish `release-notes.md` in full as the release's text,** word for word as the maintainer confirmed it. If they agreed, add the lines to the notes of v4.48.6 and v4.48.9. Check that the release holds the fix, and that #468, #469, #515 and #364 are still open (X, after T029)
- [ ] T031 Close out: the ADR amendments' status with the merge SHA; comments on #468 (the 10-minute limit, which may also stop a long scoring or controls batch; the wait's design; stopping a stuck agent) and on #515 (SC-6's figures, and that its live runs are read with this feature's reader, PD-10); the backup branch deleted; the reader run on one `claude -p` run of the released version (plan PD-10); `docs/devops/CI_CD_GUIDE.md` (the new module, the macOS job) with its mirror; follow-ups from T027; then `/aod.deliver 503` (X, with `architect` and `tester`)

---

## Dependencies

```
T001 (worktrees) → T002, T003, T006, T011, T012, T014, T015
T003 → T004 → T005                                   (lane A)
T006 → T007 → T008 → T009 → T010                     (lane B)
T011, T012 → T013                                    (lane C)
all of W1 → T016 → T017, T018, T019 → T020 → T021 (beside W3)
T015, T020 → T022, T023 → T024, T025, T026 → T027 → T028 → T029 → T030 → T031
TW-DESIGN or TW-ORD fires → T027 → T028 → T022 to T026 again, without waiting for the rest of W3
```

- **Critical path**: T006 → T007 → T008 → T009 → T010 → T016 → T018 → T020 → T022 → T024 → T027 → T028 → T029.
- **Story order**: US1 and US2 edit the same two files and ship together. US3 describes them.

## Parallel Examples

- **W0**: T001, and as soon as it has made the worktrees, T002, T003, T006, T011, T012, T014 and T015.
- **W1**: lanes A, B, C, F and PM, each in its own worktree.
- **W2**: the gate lists side by side, then T017, T018 and T019 together. T021 follows T020, beside W3.
- **W3**: T022 and T023 together (three runs), then R3, O2, R2b, R2 and R4, each as a place comes free. Never more than four.

## Implementation Strategy

- **MVP**: US1 with US2 (T001 to T010). US3 makes it fit to ship. All go in one PR.
- **If it runs long**, the product manager decides, in this order: SC-5 as a metric; R2b in T025; the planted re-assessment retry in T022. If R2b is cut, SC-1 is judged on R1, and the release notes say that a failed `claude -p` run wasn't tested live. If the re-assessment retry is cut, they say that its deadline was shown by automated tests only. FR-1 to FR-6, FR-10, FR-11, R1 with all three kinds of wave, R2, R3 and SC-7's three runs are never cut.
- **Pushes**: T021, T028 if a shipped file, a test or the workflow changed, and T030 for the records. That is two or three CI runs. A fourth goes to the team-lead first. From the first lane commit on, the PR's diff holds paths that the workflows watch, so every push runs the full matrix, records included. Until T021, nothing is pushed to this PR's branch. A backup goes to a branch with no PR (`git push origin HEAD:refs/heads/503-backup`), which T031 deletes.

## Estimate

In minutes of elapsed agent time (an eng-day is 426 minutes). The define stage's planning figure was 0.96 eng-days (floor 0.52, ceiling 2.00).

| Wave | Tasks | Floor | Planning | Ceiling |
|---|---|---|---|---|
| Plan | spent | 50 | 50 | 50 |
| W0 and W1 | T001 to T015 | 45 | 70 | 140 |
| W2 | T016 to T021 | 25 | 40 | 75 |
| W3 | T022 to T027 | 80 | 120 | 230 |
| W4 | T028 | 0 | 70 | 230 |
| W5 | T029 | 10 | 25 | 45 |
| **Sum** | | **210 (0.49)** | **375 (0.88)** | **770 (1.81)** |

The ceiling passes M-5's 1.6 on purpose, so that the maintainer is asked before the time is gone. **Dates**: W0 to W2 on 2026-12-31, W3 and the start of W4 on 2027-01-04, ready on 2027-01-05, merge and release on 2027-01-06.

T030 and T031 follow "ready" and aren't in it. The effort for each task is in [agent-assignments.md](agent-assignments.md).

## Trip-Wires

From the feasibility check, section 6. TW-M is met (M-1 to M-6 confirmed on 2026-12-30). TW-PB, TW-TERM and TW-PLANT passed at the plan stage (PB-2: 61 minutes with the hook). TW-0 was read on 2026-12-30: 0.88, limit 1.25, so it doesn't fire. Still to read: **TW-DESIGN** in T022 and T025; **TW-ORD** in T023, and in T024 for O2; **TW-FALSE** and **TW-CTX** in T024 for R3; **TW-LARGE** in T024 for O2; **TW-L** in T022 to T026 and T028; **TW-CI** in T021, T028 and T030; and **TW-515** at the end of every wave, in T016 (for W1), T020, T027, T028 and T029: a projection above 1.6 eng-days, or not ready by 2027-01-08, goes to the maintainer, who decides whether #515 goes first (M-5). G writes each reading in `test-results/gates.md`.

## Coverage

| Requirement | Tasks |
|---|---|
| FR-1 | T003, T005, T006, T007, T022, T025 |
| FR-2 | T006, T007 |
| FR-3 | T003, T004, T005 |
| FR-4 | T006, T007, T022 |
| FR-5 | T003, T006, T007 |
| FR-6, S-7 | T006, T022 to T026 |
| FR-7 | T005, T010, T026 |
| FR-8 | T002, T007, T011, T012, T013, T016 |
| FR-9 | T014, T029, T030 |
| FR-10, S-1 | T009, T023, T024 |
| FR-11 | T008, T022, T025 |
| SC-1 | T022, T025 |
| SC-2 | T025, T026 |
| SC-3 | T024 |
| SC-4 | T015, T022 to T026 |
| SC-5 | T022, T023, T024, T027 |
| SC-6 | T024, T031 |
| SC-7 | T023, T024 |
| S-2, S-3 | T003, T005 |
| S-4 | T022, T025, T029 |
| S-5 | T031 |
| S-6 | T006, T007 (one procedure for every wave) |
| PD-10 | T015, T031 |
| AR-20 to AR-29 | T002, T003, T005, T006, T008, T009, T012 |
| PM-11 to PM-20 | T008, T009, T012, T014, T015, T022 to T027, T029, T031 |
| AR-32 to AR-39 | T001, T002, T004, T006, T007, T011, T012, T013, T031 |
| PM-21 to PM-29 | T002, T006, T011, T012, T027 to T031, Phase 7's rules |
| TL-20 to TL-27 | T001, T006, T015, T016, T020, T022 to T030 |
