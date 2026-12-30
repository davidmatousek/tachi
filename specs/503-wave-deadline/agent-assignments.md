# Agent Assignments: A Stuck Threat Agent Can't Hold a Run (Feature 503)

**Source**: [tasks.md](tasks.md), read with the team-lead's findings TL-20 to TL-27 folded in. **tasks.md wins on any conflict**, and the [contract](contracts/wave-wait.md) wins over both.
**Scope**: 31 tasks, one PR (`fix(503):`, #521). 0.88 eng-days to merge-ready, of which 0.12 (50 minutes) is the plan stage and 0.76 (325 minutes) is left.
**Names**: from `.claude/agents/_README.md` only. `team-lead` assigns and is never an assignee. The `tachi-*` agents are under test in the live runs and are never assignees.

## Rules for every lane

- **Tester override.** The `tester` lanes (F, L and T029's reader) write pytest or a markdown record, and never Gherkin. This replaces the tester agent's default.
- **One writer for each file**, as the Lanes table of tasks.md says. Each lane has its own worktree, `~/.tachi/wt/503-<lane>`. Nobody commits while another agent writes in the same tree. A lane that needs a change in a file that it doesn't own reports it to G.
- **G alone writes `test-results/gates.md`.** X and B report the pre-state and the file sizes to G.
- **No pytest in the shared checkout** (#365). Use the lane's worktree or a scratch clone.
- **Nothing is pushed between lanes.** Hand-offs are local commits. The PR's branch is pushed only in T021, T028 (if a shipped file, a test or the workflow changed) and T030.
- **One integration commit** holds `test_wave_wait.py` (lane A) and its workflow entries (lane C), because the workflow file asks for both in the same commit.
- **No gate list or other local test run beside a live run.**

## Assignment matrix

Effort is in minutes of elapsed agent time. An eng-day is 426 minutes. For a live run, the lane's own work is in brackets.

| Task | Agent | Lane | Wave | Effort |
|---|---|---|---|---|
| T001 | devops | X | W0 | 20 (worktrees in the first 4) |
| T002 | architect | ADR | W0 | 14 |
| T003 | senior-backend-engineer | A | W1 | 12 |
| T004 | senior-backend-engineer | A | W1 | 8 |
| T005 | senior-backend-engineer | A | W1 | 26 |
| T006 | senior-backend-engineer | B | W1 | 20 |
| T007 | senior-backend-engineer | B | W1 | 12 |
| T008 | senior-backend-engineer | B | W1 | 6 |
| T009 | senior-backend-engineer | B | W1 | 4 |
| T010 | senior-backend-engineer | B | W1 | 5 |
| T011 | senior-backend-engineer | C | W1 | 12 |
| T012 | senior-backend-engineer | C | W1 | 8 |
| T013 | senior-backend-engineer | C | W1 | 14 |
| T014 | product-manager | PM | W1 | 10 |
| T015 | tester | F | W0 to W1 | 35 |
| T016 | orchestrator | G | W2 | 17 |
| T017 | architect | ADR | W2 | 10 |
| T018 | code-reviewer | REV | W2 | 12 |
| T019 | security-analyst | SEC | W2 | 10 |
| T020 | senior-backend-engineer in the lane that owns the file; orchestrator integrates | A, B, C; G | W2 | 8 |
| T021 | devops; debugger only for an unclear red run | X | W2 to W3 | 2, then about 45 of CI |
| T022 | tester [MANUAL] | L | W3 | 45 (15, with the installs) |
| T023 | tester [MANUAL] | L | W3 | 19 (10) |
| T024 | tester [MANUAL] | L | W3 | 55 (12) |
| T025 | tester [MANUAL] | L | W3 | 46 (8) |
| T026 | tester [MANUAL] | L | W3 | 15 (5) |
| T027 | product-manager | PM | W3 | 10 |
| T028 | senior-backend-engineer (fix), code-reviewer (its diff), orchestrator (gates), tester (repeats), devops (push) | A, B, C; REV; G; L; X | W4 | 70 |
| T029 | product-manager; tester (fresh) reads the notes | PM | W5 | 25 |
| T030 | devops | X | after ready | 15, then about 45 of CI |
| T031 | devops; architect for the ADR status, tester for the reader run | X | after ready | 25 |

## Waves

**W0 and W1: setup and build (70).** T001 makes the worktrees first. At minute 4, T002, T003, T006, T011, T012, T014 and T015 start together. Lanes A, B and C work from the contract and wait for no other lane. If the pre-state is red, G stops the lanes that it affects.
- **Ends, if nothing slips**: ADR 18, X 20, PM 14, C 38, F 39, A 50, B 51. The other 19 minutes are reserve.
- **Gate**: each lane's own tests pass in its tree, on Python 3.11, and on 3.9 for a changed script. The pre-state is green. The stand-ins and the reader work on the probes' transcripts.
- **Trip-wires**: TW-PLANT (T015), TW-515.

**W2: integration and reviews (40).** T016, with the lanes in the order A, B, C. T017, T018 and T019 start together when T016's changed modules pass. They don't wait for the slowest gate list. Then T020, then T021, whose CI (run 1) goes on beside W3.
- **Gate**: all gate lists pass, with at least 80% coverage on new code. No HIGH finding is open.
- **Trip-wires**: TW-CI (T021), TW-515.

**W3: live runs (120).** At most four sessions at once. The runs take about 65 minutes, and set-up, reading and T027 the rest.

| Minute | Starts | When | Running |
|---|---|---|---|
| 0 | R1, O1, O3 | T020's commit is installed in all eight projects, and TW-PLANT has passed | 3 |
| 10 | R3 | R1's first wave timed out correctly, and O1 and O3 are through Phase 2 with no early report | 4 |
| 14 | O2 | O3 has ended | 4 |
| 19 | R2b | O1 has ended | 4 |
| 45 | R2 | R1's process has ended | 4 |
| 49 | R4 | R2b has ended | 4 |

- If minute 10's condition fails, nothing more starts. T027 rules at once, T028 repairs, and the runs start again from T022.
- **Gate**: SC-1 to SC-4 and SC-7 pass, SC-5 and SC-6 are recorded, the product manager has ruled on every miss, and CI run 1 is green.
- **Trip-wires**: TW-DESIGN (T022, T025), TW-ORD (T023, and T024 for O2), TW-FALSE and TW-CTX (T024, R3), TW-LARGE (T024, O2), TW-L (every run), TW-515 (T027).

**W4: the fix wave (70).** T028, only if T027 names a fix: the repair and its review 15, gates 5, the repeated runs 45 with CI run 2 beside them, the ruling 5. A repair to the watch script or the slice also repeats R3, R2 and R4, which adds about 25 minutes.
- **Gate and trip-wires**: as W2 and W3. A required metric that still misses after one repair goes to the maintainer.

**W5: ready (25).** T029. "Ready" doesn't wait for the maintainer's answers. **Trip-wire**: TW-515.

**After "ready".** T030 when the maintainer says to merge: push the records (the last CI run), wait for green, merge, then merge the release PR. Then T031.

## The projection (TW-0, TW-515)

Spent plus remaining, in eng-days. **TW-0, read on 2026-12-30: 0.88 (375 minutes; floor 0.49, ceiling 1.81), limit 1.25. It doesn't fire.** TW-515 goes to the maintainer above 1.6, or if not ready by 2027-01-08. Expected at the end of each wave: 0.88 in all, with 0.28 spent after W1, 0.38 after W2, 0.66 after W3, 0.82 after W4 and 0.88 after W5.

## Load per lane

The lane's own minutes, and the share of the wave's elapsed time. No lane is above 80%.

| Lane | W0 and W1 (70) | W2 (40) | W3 (120) | W4 (70) | W5 (25) |
|---|---|---|---|---|---|
| X | 20 (29%) | 2 (5%) | | 2 (3%) | |
| ADR | 14 (20%) | 10 (25%) | | | |
| A | 46 (66%) | T020: 8 (20%) at most | | 10 (14%) at most | |
| B | 47 (67%) | T020: 8 (20%) at most | | 10 (14%) at most | |
| C | 34 (49%) | T020: 8 (20%) at most | | 10 (14%) at most | |
| F, L (`tester`) | 35 (50%) | | 50 (42%) | 20 (29%) | 5 (20%) |
| G | | 22 (55%) | | 8 (11%) | |
| REV, SEC | | 12 (30%), 10 (25%) | | 5 (7%), none | |
| PM | 10 (14%) | | 10 (8%) | 5 (7%) | 18 (72%) |

**Critical path**: T001's worktrees → T006 → T007 → T008 → T009 → T010 → T016 → T018 → T020 → T022's first wave → T024 (R3) → T027 → T028 → T029. Lane A ends one minute before lane B, so a slip in either moves the date.

**Only the maintainer** can confirm R1's record and the release notes, decide on the lines for the old releases, say when to merge, and rule if TW-515 or the one-repair limit fires. Claude drives every [MANUAL] run.
