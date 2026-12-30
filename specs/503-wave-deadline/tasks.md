# Tasks: A Stuck Threat Agent Can't Hold a Run

**Input**: Design documents from `specs/503-wave-deadline/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/wave-wait.md, quickstart.md, and the plan-stage probes ([`test-results/probes.md`](test-results/probes.md))

**Tests**: required (constitution VI). A test that pins new behavior is written first and seen to fail. A pinned text changes in the same commit as its pins.

**Organization**: by user story. The wave in each task says when it runs. "Contract" means [`contracts/wave-wait.md`](contracts/wave-wait.md), and it governs where a task words something differently.

> **Definition of Done** (canonical bar = constitution VII):
> 1. ✅ Pushed to Production: the patch release that holds this fix is published.
> 2. ✅ Tested: all automated tests pass, with at least 80% coverage on new code. SC-1, SC-2, SC-3, SC-4 and SC-7 pass in live runs, SC-5 and SC-6 are recorded, and the product manager has ruled on any miss before the merge.
> 3. ✅ User Validated: the maintainer reads the release notes and R1's record, and confirms them. No agent can give this confirmation.

<!-- DOD-ACK -->

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run beside the other [P] tasks of its wave (different files, nothing unfinished to wait for)
- **[Story]**: US1 (a stuck agent doesn't hold my run), US2 (a slow agent isn't mistaken for a stuck one, and a normal run still works), US3 (I know what is bounded)
- **[MANUAL]**: a live Claude Code session. Claude drives it

## Lanes

One writer for each file. Each lane works in its own worktree, and nobody commits while another agent is writing in the same tree.

| Lane | Agent | Owns |
|---|---|---|
| X | `devops` | worktrees, pushes, the PR, the merge, the release, issues |
| ADR | `architect` | ADR-050, the checkpoint |
| A | `senior-backend-engineer` | `scripts/tachi_parts.py`, `scripts/tachi-stage.py`, `tests/scripts/test_wave_wait.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_reassessment_pass.py` |
| B | `senior-backend-engineer` | `orchestrator.md`, `tachi.threat-model.md`, the shared and coverage references, `test_contract_text_374.py`, `test_contract_text_488.py` |
| C | `senior-backend-engineer` | the contracts of Features 374 and 488, the guide, `CLAUDE_PERMISSIONS.md`, the architecture pages with the mirror, the workflow, and `test_agent_privilege_guard.py` only if its lists need the new path |
| F | `tester` | the stand-ins, scratch projects, release script and transcript reader, all outside the repository in `~/.tachi/tools/503/` |
| G | `orchestrator` | wave integration and the gate records |
| L | `tester` | the live runs and their records |
| REV, SEC | `code-reviewer`, `security-analyst` | their review records |
| PM | `product-manager` | rulings and release notes |

The `tester` lanes write pytest or a markdown record, and never Gherkin. A lane that needs a change in a file that it doesn't own reports it to G, and doesn't make it.

---

## Phase 1: Setup (W0)

- [ ] T001 [P] Create the lane worktrees under `~/.tachi/wt/503-*` at once, so that the other lanes can start. Copy #511's lane scripts, `pre.sh`, `mkproj.sh` and `lane-brief.md` to `~/.tachi/tools/503/`, and change every `511` and `502` in them: the worktrees, the refs, the commit prefix and trailer, the brief's sources and the clone that `mkproj.sh` installs from. Then run the offline gate lists on the branch's tip, side by side in scratch clones, and record the pre-state in `test-results/gates.md` (X)
- [ ] T002 [P] Amend `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` in F-511's form: a dated note beside the text it changes, marked `Proposed (Feature 503)`, a clause in the status line, a References bullet and a Revision History row. D3: `waves/` in the run directory's layout. D6: the watch (start files, slices, the `waiting` answer, the clock), its pass mode, the note that says the Agent tool has no foreground option, the sentences that say the watch writes nothing, resumes its caller and exits as soon as its wave is recorded, and the cost. D6 also records the one exception to "no agent outlives the layer that dispatched it": a watch that failed (contract section 4, step 3). The completion rule's four quoted sentences stay word for word (ADR)

**Checkpoint**: the pre-state is green, and the amendments stand. Lanes A and F may start beside both.

---

## Phase 2: Foundational (W1, lane A)

These block the live runs and nothing else: lanes B and C work from the contract.

- [ ] T003 Write `tests/scripts/test_wave_wait.py` with contract section 6's rules 1 to 10, for both kinds of wave. Rule 8 starts two real processes on a scratch copy with lowered constants, ends in under 5 seconds, and on macOS also runs under `/usr/bin/python3` when that is 3.9 or later. Rule 7 covers the three rows of the clock table by replacing the platform, the version and the constant. See them fail (A)
- [ ] T004 Add the `tachi.wave-start/1` schema to `scripts/tachi_parts.py` (key set, size cap, validator, `_DOCUMENTS` entry, the counts in its docstrings) and the `waves/` clause of the run grammar with its docstring. Pin them in `tests/scripts/test_tachi_parts.py`: the key-set table, the declared and undeclared paths (A, after T003)
- [ ] T005 Change the watch in `scripts/tachi-stage.py` as contract sections 1 to 3 say: `_system_clock`, the start files, the slice and its `waiting` answer in `_wait` for `watch` and `watch_reassess`, `slice_seconds` as a function argument alone, and the header, docstrings, comments and `--help`. **In the same commit** move the pins: in `tests/scripts/test_tachi_stage.py` the shared helper makes a run-level plan, the fake clock replaces `_system_clock`, the cases that ran to 5,400 s in one call make calls until the deadline, and "writes nothing" becomes "writes the starts and nothing else"; in `tests/scripts/test_reassessment_pass.py` the same for the pass's cases (A, after T004)

**Checkpoint**: T003's tests pass, under Python 3.9 too.

---

## Phase 3: User Story 1, a stuck threat agent doesn't hold my run (Priority: P1) 🎯 MVP

**Goal**: an agent that never returns is timed out at its wave's deadline, and the run ends with a report or a clear error.

**Independent Test**: R1 of [quickstart.md](quickstart.md).

- [ ] T006 [US1] Replace the wait in `.claude/agents/tachi/orchestrator.md` with contract section 4: the Dispatch section's watch paragraph and exits, the rule for a return and a timeout in the same resume, the completion rule's two sentences, When a Lineage Is Exhausted, and the places that name the watch (the workflow's step 4, parallel and sequential mode, the re-dispatch paragraph). Turn the pins over in `tests/scripts/test_contract_text_374.py` in the same commit, `run_in_background` on the Agent calls and the order of the steps among them. Record the file's size before and after in `test-results/gates.md` (B, W1)
- [ ] T007 [US1] Do the same for the re-assessment pass and Phase 3b in `.claude/agents/tachi/orchestrator.md`, and for `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md`, `.claude/skills/tachi-shared/references/part-file-contract-shared.md` (its first sentence on how a dispatcher waits, and no other) and `.claude/skills/tachi-orchestration/references/coverage-requirements.md`, with their pins in both contract-text modules (B, after T006)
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

- [ ] T011 [P] [US3] Amend the earlier contracts with dated notes that point to `wave-wait.md`: `specs/374-large-architecture-pipeline-resilience/contracts/threat-model-records.md` ("The watch" and the order of writes), `cli.md` (the watch's row and its exits), `module-signatures.md`, `part-files.md` (the run grammar), and `specs/488-scoring-delta-rules/contracts/pr2-detection.md` section 5 (C, W1)
- [ ] T012 [P] [US3] Correct `docs/guides/ISOLATED_OPERATION_TACHI.md` ("A stage that has hung", the path table, the plan's note on Manual mode) and `docs/standards/CLAUDE_PERMISSIONS.md` section 8 (the orchestrator's Writes cell and the path rows) in one commit, because a test compares them (C, W1)
- [ ] T013 [US3] Update the architecture pages: `docs/architecture/01_system_design/README.md` (the watch's row, and a Feature 503 entry from the plan's Components, Data Flow and Tech Stack) with its mirror `tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md` in one commit, and the known-limit sentences in `docs/architecture/README.md` and `docs/architecture/00_Tech_Stack/README.md`. Add `test_wave_wait.py` to `.github/workflows/tachi-install-fidelity.yml`: `paths:`, `f374-offline`, `f374-py39-floor` and `f374-macos`, with `contracts/wave-wait.md` in `paths:` (C, after T011 and T012)
- [ ] T014 [P] [US3] Draft `specs/503-wave-deadline/release-notes.md` with FR-9's eight points and the plan's three further ones, and gaps for the measured figures. Check Claude Code's words at their source (PM, W1)

---

## Phase 6: Gates and reviews (W1 to W2)

- [ ] T015 [P] Build the live kit in `~/.tachi/tools/503/`: the three stand-ins under their roster names with the probes' blocking tool, the release script, the scratch projects for the eight runs, and the reader that prints quickstart's "What is read from each run" from the transcripts. Try the reader on the plan stage's probes and on one #511 run (F, W0 to W1)
- [ ] T016 Integrate the lanes. Search the live documents for the old wait's phrases, as FR-8's acceptance says, and record what remains and why. Derive the gate's module lists again from the integrated workflow. Run every changed module on the integrated tree, then the offline gate lists side by side in scratch clones, with the 80% coverage gate, and `test_wave_wait.py` on macOS. Record it in `test-results/gates.md` (G, after W1)
- [ ] T017 [P] Architect checkpoint on the integrated branch against the contract and the ADR amendments, in `test-results/checkpoint.md` (ADR, after T016)
- [ ] T018 [P] Code review, in `test-results/code-review.md` (REV, after T016)
- [ ] T019 [P] Security review, in `test-results/security-review.md`: a late agent's text on its way into the main session, the start files' guards, the `waves/` path and the orchestrator's privileges (SEC, after T016)
- [ ] T020 Fix what the reviews need, each in the lane that owns the file. The reviewer who raised a finding closes it. Run the gates that the fixes affect (A, B, C, after T017 to T019)
- [ ] T021 Push once, when T020's gates pass, and check that CI is green on that head. It runs beside the live runs. A red run with no clear cause goes to `debugger` before another push. This is CI run 1 (X, after T020)

**Checkpoint**: no open HIGH finding.

---

## Phase 7: Live runs (W3)

Set-up, order and conditions are in [quickstart.md](quickstart.md). A run gets at most two attempts (TW-L).

- [ ] T022 [P] [MANUAL] [US1] R1: `claude -p`, stuck agents in all three kinds of wave. Record it in `test-results/live-R1.md` (L, after T015 and T020)
- [ ] T023 [P] [MANUAL] [US2] O1 and O3: ordinary runs in `claude -p`. Record them in `test-results/live-O.md` (L, beside T022)
- [ ] T024 [MANUAL] [US2] O2 and R3 side by side: the large system at default and at maximum effort. They start when R1's first wave was timed out correctly and O1 and O3 are through Phase 2 with no early report. Record them in `test-results/live-O.md` and `test-results/live-R3.md`, with SC-6's figures (L)
- [ ] T025 [MANUAL] [US1] R2 (terminal) and R2b (`claude -p`): one agent stuck on every attempt. Record them in `test-results/live-R2.md` (L, as T023's runs finish)
- [ ] T026 [MANUAL] [US2] R4: a terminal run with no stuck agent, through the trees and the report. Record it in `test-results/live-R4.md` (L, beside T025)
- [ ] T027 Rule on the live runs in `test-results/rulings.md`: SC-1 to SC-7, any event, any deviation, and what the fix wave holds. Read the projection for W3 (PM, after T022 to T026)

---

## Phase 8: Fix wave and ready (W4, W5)

- [ ] T028 Fix what T027 lists, each in the lane that owns the file, and have the reviewer read the fix's own diff. Run the gates, and repeat the live runs that the PRD's table names for that kind of repair. T027 rules on every repeated run. Push once more (CI run 2) if a shipped file, a test or the workflow changed since T021, and check that CI is green on that head. If a required metric still misses after one repair, stop: the maintainer decides (A, B, C, L, X)
- [ ] T029 [US3] Fill the gaps in `specs/503-wave-deadline/release-notes.md` from the live runs. A fresh reader who has only the notes and the guide answers US-3's questions. Check the merge conditions point by point in `test-results/ready.md`. Then give the maintainer R1's record and the notes, and ask for three things: their confirmation, whether the published notes of v4.48.6 and v4.48.9 get a line each, and the merge (PM, `tester` as the reader, after T028)
- [ ] T030 When the maintainer says to merge: mark PR #521 ready, merge it with a squash subject that starts with `fix(503):` and a body that names no other issue with a closing word, and merge the release PR. Check that the release holds the fix, and that #468, #469, #515 and #364 are still open (X, after T029)
- [ ] T031 Close out: the ADR amendments' status with the merge SHA; comments on #468 (the 10-minute limit, the wait's design, stopping a stuck agent) and on #515 (SC-6's figures); the reader run on one `claude -p` run of the released version (plan PD-10); follow-ups from T027; then `/aod.deliver 503` (X, with `architect` and `tester`)

---

## Dependencies

```
T001 (worktrees) → T003, T006, T011, T012, T015
T003 → T004 → T005                                   (lane A)
T006 → T007 → T008 → T009 → T010                     (lane B)
T011, T012 → T013                                    (lane C)
T002, T014                                           (wait for nothing)
all of W1 → T016 → T017, T018, T019 → T020 → T021 (beside W3)
T015, T020 → T022, T023 → T024, T025, T026 → T027 → T028 → T029 → T030 → T031
```

- **Critical path**: T006 → T007 → T008 → T009 → T010 → T016 → T018 → T020 → T022 → T024 → T027 → T028 → T029.
- **Story order**: US1 and US2 edit the same two files and ship together. US3 describes them.

## Parallel Examples

- **W0**: T001, and as soon as it has made the worktrees, T002, T003, T006, T011, T012, T014 and T015.
- **W1**: lanes A, B, C, F and PM, each in its own worktree.
- **W2**: the gate lists side by side, then T017, T018 and T019 together. T021 follows T020, beside W3.
- **W3**: T022 and T023 together (three runs), then T024 (two), T025 and T026 (three).

## Implementation Strategy

- **MVP**: US1 with US2 (T001 to T010). US3 makes it fit to ship. All go in one PR.
- **If it runs long**, the product manager decides, in this order: SC-5 as a metric; R2b in T025; the planted re-assessment retry in T022. FR-1 to FR-6, FR-10, FR-11, R1 with all three kinds of wave, R2, R3 and SC-7's three runs are never cut.
- **Pushes**: T021, and T028 if a shipped file, a test or the workflow changed. From the first lane commit on, the PR's diff holds paths that the workflows watch, so every push runs the full matrix, records included. Until T021, nothing is pushed to this PR's branch. A backup goes to a branch with no PR (`git push origin HEAD:refs/heads/503-backup`), which T031 deletes.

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

T030 and T031 follow "ready" and aren't in it. The effort for each task is in [agent-assignments.md](agent-assignments.md).

## Trip-Wires

From the feasibility check, section 6. TW-M is met (M-1 to M-6 confirmed on 2026-12-30). TW-PB and TW-TERM passed at the plan stage. TW-PLANT is read when PB-2 ends, and no live run starts before it has passed. Still to come: TW-0 (this file's review), TW-DESIGN and TW-ORD (T022, T023), TW-FALSE and TW-CTX (R3), TW-LARGE (O2), TW-L (a second failed attempt), TW-CI (a red run with no cause), and **TW-515, read at every gate**: a projection above 1.6 eng-days, or not ready by 2027-01-08, goes to the maintainer, who decides whether #515 goes first (M-5). G writes each reading in `test-results/gates.md`.

## Coverage

| Requirement | Tasks |
|---|---|
| FR-1 | T003, T005, T006, T007, T022, T025 |
| FR-2 | T006, T007 |
| FR-3 | T003, T004, T005 |
| FR-4 | T006, T007, T022 |
| FR-5 | T003, T006, T007 |
| FR-6, S-7 | T006, T023 |
| FR-7 | T005, T010, T026 |
| FR-8 | T002, T007, T011, T012, T013, T016 |
| FR-9 | T014, T029 |
| FR-10, S-1 | T009, T023, T024 |
| FR-11 | T008, T022, T025 |
| SC-1 | T022, T025 |
| SC-2 | T025, T026 |
| SC-3 | T024 |
| SC-4 | T015, T022 to T026 |
| SC-5 | T022, T023, T024 |
| SC-6 | T024, T031 |
| SC-7 | T023, T024 |
| S-2, S-3 | T003, T005 |
| S-4 | T022, T029 |
| S-5 | T031 |
| PD-10 | T015, T031 |
| AR-20 to AR-29 | T002, T003, T005, T006, T008, T009, T012 |
| PM-11 to PM-20 | T008, T009, T012, T014, T015, T022 to T027, T029, T031 |
