# Agent Assignments: Link a NEW Finding That May Repeat a Carried One (Feature 511)

**Source**: [tasks.md](tasks.md). In force: tasks.md was triple-signed on 2026-12-28, with TL-13 to TL-20 folded in. **tasks.md wins on any conflict**, and the [contract](contracts/links.md) wins over both.
**Scope**: 38 tasks, one PR (`fix(511):`, #513), stacked on #502's branch. 0.70 eng-days in all, of which about 0.15 is spent and 0.55 (235 minutes) is left.
**Names**: from `.claude/agents/_README.md` only. `team-lead` assigns and is never an assignee. The `tachi-*` agents are under test in the live runs and are never assignees.

## Rules for every lane

- **Tester override.** The `tester` lanes (F, L, RD, and T019's reader) write pytest or a markdown record, and never Gherkin: no `.feature` file and no step definitions. This replaces the tester agent's default.
- **One writer for each file**, as the Lanes table of tasks.md says. Each lane has its own worktree, `~/.tachi/wt/511-<lane>`. Nobody commits while another agent writes in the same tree. A lane that needs a change in a file that it doesn't own reports it to G.
- **No pytest in the shared checkout** (#365). Use the lane's worktree or a scratch clone.
- **Nothing is pushed between lanes.** Hand-offs are local commits. The PR's branch is pushed only in T024, T035 and T037, because every push runs the full CI matrix.
- **The measured parts don't change**: the agent file, the prompt line, contract sections 1 to 3, and the bytes of an input. A lane that thinks one of them must change stops and reports it (TW-RESCORE).

## Assignment matrix

Effort is in minutes of elapsed agent time, at the pace of #502's build. An eng-day is 426 minutes. A second agent is named only where the task itself names one.

| Task | Agent | Lane | Wave | Effort |
|---|---|---|---|---|
| T001 | devops | X | W0 | 20 |
| T002 | architect | ADR | W0 | 12 |
| T003 | senior-backend-engineer | A | W0 to W1 | 8 |
| T004 | senior-backend-engineer | A | W1 | 8 |
| T005 | senior-backend-engineer | A | W1 | 8 |
| T006 | senior-backend-engineer | A | W1 | 4 |
| T007 | senior-backend-engineer | A | W1 | 8 |
| T008 | senior-backend-engineer | A | W1 | 5 |
| T009 | senior-backend-engineer | A | W1 | 8 |
| T010 | senior-backend-engineer | B | W1 | 7 |
| T011 | senior-backend-engineer | B | W1 | 6 |
| T012 | senior-backend-engineer | B | W1 | 3 |
| T013 | senior-backend-engineer | C | W0 to W1 | 10 |
| T014 | senior-backend-engineer | C | W1 | 10 |
| T015 | senior-backend-engineer | C | W1 | 4 |
| T016 | tester | F | W1 | 10 |
| T017 | senior-backend-engineer | B | W1 | 10 |
| T018 | senior-backend-engineer | C | W1 | 4 |
| T019 | product-manager; tester (fresh) reads the notes | PM | W1 | 8 |
| T020 | senior-backend-engineer | A | W1 | 1 |
| T021 | senior-backend-engineer | C | W1 | 7 |
| T022 | senior-backend-engineer | D | W1 | 7 |
| T023 | orchestrator | G | W2 | 17 |
| T024 | devops; debugger only for an unclear red job | X | W2 to W3 | 2, then 45 of CI |
| T025 | architect | ADR | W2 | 10 |
| T026 | code-reviewer | REV | W2 | 12 |
| T027 | security-analyst | SEC | W2 | 10 |
| T028 | orchestrator (fixes go to the lane that owns the file) | G | W2 | 6 |
| T029 | tester | L | W1 to W2 | 10 |
| T030 | tester [MANUAL] | L | W3 | 22 |
| T031 | tester [MANUAL] | L | W3 | 12 |
| T032 | tester [MANUAL] | L | W3 | 20 |
| T033 | tester (fresh, blind) | RD | W3 | 5 |
| T034 | product-manager | PM | W3 | 8 |
| T035 | orchestrator (fixes go to the lane that owns the file) | G | W4 | 45 |
| T036 | product-manager | PM | W5 | 10, plus the wait for CI run 2 |
| T037 | devops | X | after ready | 20, then 45 of CI |
| T038 | devops; architect for the ADR status | X | after ready | 15 |

The tasks up to T036 add up to about 350 minutes of work in 235 of elapsed time, because lanes run side by side.

## Waves

Times in brackets are minutes from the start of W0, if nothing slips.

### W0 and W1: setup and build (60)

- **Start together**: T001, T019 and T029, and T002, T003, T013 and T022 as soon as T001 has made the worktrees.
- Lane A doesn't wait for the pre-state or for T002. If the pre-state is red, G stops the lanes that it affects.

| Lane | Order | Ends |
|---|---|---|
| X, ADR | T001; T002 | 20; 12 |
| A | T003, T004, T005, T006, T007, T008, T009, T020 | 50 |
| B | (from 16) T010, T011, T012, T017 | 42 |
| C | T013, T015, (from 24) T014, T018, T021 | 45 |
| D | T022 | 7 |
| F | (from 16) T016, its SARIF part from 29, its check part from 42 | 44 |
| PM, L | T019; T029, at any time | |

**Hand-offs**, each a local commit that the receiver takes into its worktree:

1. T004 to lanes B and F, as soon as T003's tests pass (16). Both wait for it, so A doesn't hold it for T005.
2. T005 to lanes B and C (24). B needs it for T017, and C for T014 and T021.
3. T013 to lane A, before T020 (10).
4. T011 to lane F, for the SARIF part of T016 (29), and T017 for its threat-model check part (42).
5. T002 to lane C, before T021 (12).

**Gate**: each lane's own tests pass in its tree, on 3.11 and once on 3.9 for a changed script. Each lane lists the drift tests that need another lane. The pre-state is green and in `gates.md`. The architect has accepted T002. T019's reader answers FR-11's points from the notes alone.
**Trip-wires**:
- **TW-CAL**: W1 hasn't started by the end of 2026-12-30. The maintainer is told that 2027-01-03 is unlikely.
- **TW-ESC**: a lane is more than 50% over its time, or W1 isn't integrated 2 hours after its start. The team-lead prices the rest again, and the product manager rules on the cuts, in tasks.md's order: FR-8, then FR-7, then `links:mismatch`.

### W2: integration and reviews (35)

1. T023: the lanes in the order A, B, C, D, F. The integrated tree is committed before the gates run. The module lists are derived again from the branch's workflows, and both new modules are in them.
2. T025, T026 and T027 together, after T023's modules pass. They don't wait for the slowest gate list.
3. T028, after the three reviews. Each reviewer closes the findings that it raised.
4. T024 pushes T028's commit. This is CI run 1 of 3, and it runs beside W3.

**Gate**: all four lists pass, with at least 80% coverage on new code. No CRITICAL or HIGH finding is open. If an image test of `test_extract_report_data.py` times out, run that module alone before looking for a cause.
**Trip-wires**:
- **TW-RESCORE**: one of the three frozen hashes, or an input's bytes, differs from the measurement. The product manager rules before anything is scored again.
- **TW-CI**: a red job with no clear cause goes to `debugger` before the next push. A fourth CI run goes to the team-lead first.

### W3: live runs (50)

1. T030 (L1) and T031 (L3) together, on T028's commit. Check first that both projects were installed from that commit and hold `repeat-linker.md`.
2. T032 (L2) and T033 (the blind reading) together, when L1's run has closed. They don't wait for L1's record. T033's reader gets pairs of texts and the measurement's instructions, and nothing else: no ID, not tasks.md, the spec, this file or lane L's records.
3. T034, when all four records are in.

**Gate**: L1 to L3 pass as `quickstart.md` says, and SC-6 and SC-7 are recorded. The product manager has ruled on any miss. T024's CI run is green.
**Trip-wires**:
- **TW-SC7**: more than 10% of L1's links are wrong. The product manager rules before the merge.
- **TW-CTX**: finding text in the main session's or the orchestrator's context for linking. Back to the architect before the merge (#469).
- **TW-L**: after a second failed attempt there is no third. Record it, and rule on the claim.

### W4: the fix wave (45)

- T035 only, and only if T034 names a fix. A repeated L1 also repeats T033 with a new blind reader, and L2 if the fix can affect it.
- **Gate**: as W2 and W3. A push only if a shipped file changed since T024 (CI run 2). TW-RESCORE, TW-CI, TW-SC7 and TW-L apply again.

### W5: ready (45, of which about 35 is the wait for CI run 2)

- T036 checks M-5's points and records "ready" with its date. It doesn't wait for the maintainer's answers.
- **Gate to "ready"**: the spike and the shipped text meet SC-1 to SC-3 (the hashes are equal). SC-4 to SC-6 pass. SC-7 is read. CI is green on the stacked tip. Version B carries the figures.

### After "ready": merge and closure

- T037, then T038. Merge the release PR last.
- **Gate to merge**: the maintainer has said to merge, and has confirmed L1's report and the release notes, and #502's (its T035). After `main` is taken in, the gates and CI run 3 are green.

### At the end of every wave

**TW-PROJ**: spent plus remaining, in eng-days. Above 3.0, M-5 fires at once. It also fires if #511 isn't ready on 2027-01-03. The maintainer then rules. By default #502 merges and releases alone with version A of its notes.

| End of | Expected reading, spent plus remaining | Expected date |
|---|---|---|
| W1 | 0.70 (0.29 spent) | 2026-12-28 to 29 |
| W2 | 0.70 (0.37 spent) | 2026-12-29 |
| W3 | 0.70 (0.49 spent) | 2026-12-29 |
| W4, W5 | 0.70 | 2026-12-30 |

## Live sessions, and what only the maintainer can do

- **[MANUAL]**: T030, T031 and T032 are live Claude Code sessions. **Claude drives them**, started as `quickstart.md` says. So are the repeats in T035. None of them waits for the maintainer.
- **Only the maintainer** can confirm L1's report and the release notes (T036), confirm #502's R1 report and notes (its T035, still open), say when to merge (T037), and rule if M-5 fires. Ask early: the dates run over a holiday.

## Load per lane

Minutes, and the share of the wave's elapsed time.

| Lane | W0 and W1 (60) | W2 (35) | W3 (50) | W4 (45) | W5 (45) | Sum |
|---|---|---|---|---|---|---|
| X | 20 (33%) | 2 (6%) | | | | 22 |
| ADR | 12 (20%) | 10 (29%) | | | | 22 |
| A | 50 (83%) | | | | | 50 |
| B | 26 (43%) | | | | | 26 |
| C | 35 (58%) | | | | | 35 |
| D | 7 (12%) | | | | | 7 |
| F | 10 (17%) | | | | | 10 |
| G | | 23 (66%) | | 45 | | 68 |
| L | 10 (17%) | | 54 (two runs side by side) | | | 64 |
| RD | | | 5 (10%) | | | 5 |
| REV, SEC | | 12 (34%), 10 (29%) | | | | 22 |
| PM | 8 (13%) | | 8 (16%) | | 10 (22%) | 26 |

- **Lane A is the critical path**, and just over the 80% guideline. It isn't split: its tasks share three files, and each needs the one before.
- **Lane L's** 54 minutes are mostly waiting for sessions that run by themselves.
- **G's W4 figure** is the whole wave, and most of it is work that G hands to the lanes.

**Critical path**: T003 → T004 → T005 → T006 → T007 → T008 → T009 → T020 → T023 → T026 → T028 → T030 → T032 → T034 → T035 → T036.
