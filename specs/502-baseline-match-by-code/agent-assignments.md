# Agent Assignments: No New Finding Is Filed Under an Old One (Feature 502)

**Source**: [tasks.md](tasks.md), triple-signed on 2026-12-27. **tasks.md wins on any conflict**, and the [contract](contracts/idmap-check.md) wins over both.
**Scope**: 39 tasks, one PR (`fix(502):`). 1.65 eng-days in all, of which 0.30 is spent and 1.35 is left.
**Names**: from `.claude/agents/_README.md` only. `team-lead` assigns and is never an assignee. The `tachi-*` agents are under test in the live runs and are never assignees.

## Rules for every lane

- **Tester override.** The `tester` lanes (F, L, RD, and T021's reader) write pytest or a markdown record, and never Gherkin: no `.feature` file and no step definitions. This replaces the tester agent's default.
- **One writer for each file**, as the Lanes table of tasks.md says. Each lane has its own worktree. Nobody commits while another agent writes in the same tree.
- **No pytest in the shared checkout** (#365). Use the lane's worktree or a scratch clone. **Nothing is pushed between lanes**: hand-offs are local commits.

## Assignment matrix

Effort is in eng-days, from the team-lead's tasks review. A second agent is named only where the task itself names one.

| Task | Agent | Lane | Wave | Effort |
|---|---|---|---|---|
| T001 | devops | X | W0 | 0.05 |
| T002 | architect | ADR | W0 | 0.05 |
| T003 | tester | F | W0 to W1 | 0.07 |
| T004 | senior-backend-engineer | A | W0 to W1 | 0.03 |
| T005 | senior-backend-engineer | A | W1 | 0.02 |
| T006 | senior-backend-engineer | A | W1 | 0.04 |
| T007 | senior-backend-engineer | A | W1 | 0.05 |
| T008 | senior-backend-engineer | A | W1 | 0.03 |
| T009 | senior-backend-engineer | A | W1 | 0.02 |
| T010 | senior-backend-engineer | B | W1 | 0.04 |
| T011 | senior-backend-engineer | B | W1 | 0.03 |
| T012 | senior-backend-engineer | B | W1 | 0.04 |
| T013 | senior-backend-engineer | C | W0 to W1 | 0.03 |
| T014 | senior-backend-engineer | C | W1 | 0.06 |
| T015 | senior-backend-engineer | C | W1 | 0.05 |
| T016 | senior-backend-engineer | C | W1 | 0.05 |
| T017 | senior-backend-engineer | C (A, if T015 is late) | W1 | 0.04 |
| T018 | senior-backend-engineer | B | W1 | 0.02 |
| T019 | senior-backend-engineer | B | W1 | 0.03 |
| T020 | senior-backend-engineer | C | W1 | 0.02 |
| T021 | product-manager; tester (fresh) reads the notes | PM | W1 | 0.03 |
| T022 | orchestrator | G | W2 | 0.06 |
| T023 | devops; debugger only for an unclear red job | X | W2 | 0.01 |
| T024 | architect | ADR | W2 | 0.04 |
| T025 | code-reviewer | REV | W2 | 0.04 |
| T026 | security-analyst | SEC | W2 | 0.03 |
| T026a | orchestrator (fixes go to the lane that owns the file) | G | W2 | 0.05 |
| T027 | tester | L | W1 | 0.04 |
| T028 | tester [MANUAL] | L | W3 | 0.05 |
| T029 | tester [MANUAL] | L | W3 | 0.04 |
| T030 | tester [MANUAL] | L | W3 | 0.02 |
| T031 | tester [MANUAL] | L | W3 | 0.04 |
| T032 | tester (fresh, blind) | RD | W3 | 0.08 |
| T033 | product-manager; architect for a repair | PM | W3 | 0.03 |
| T034 | orchestrator (fixes go to the lane that owns the file) | G | W4 | 0.20 |
| T035 | devops; product-manager puts the question | X | W5 | 0.02 |
| T036 | orchestrator | G | W5 | 0.10 |
| T037 | devops | X | W5 | 0.05 |
| T038 | devops; architect for the ADR status | X | W5 | 0.06 |

The efforts add up to 1.76. That is more than the 1.35 days left, because lanes run side by side. T021's reader and the checks that the reviews added to T009, T014 and T017 have no price of their own. W1's margin covers them.

## Waves

Times in brackets count from the start of W0, in eng-days, if nothing slips.

### W0: setup (0.05)

- **Start together**: T001, T002, T003, T004 and T013.
- **No W1 code starts before the architect accepts T002.** T003, T004 and T013 don't wait for it.
- **Gate**: the pre-state is green on all four lists and is in `gates.md`, and T002 is accepted. TW-0 was read at 1.65 and didn't fire. TW-M is met.

### W1: build (0.40)

| Lane | Order | Ends |
|---|---|---|
| F | T003 | 0.07 |
| A | T004, T005, T006, T007, T008, T009 | 0.21 |
| B | T010, T011, T012, T018, T019 | 0.23 |
| C | T013, T014, T015, T016, T017, T020 | 0.27 |
| PM, L | T021 and T027, at any time in W1 | |

**Hand-offs**, each a local commit that the receiver takes into its worktree:

1. T002 to lane C, before T014 (0.05).
2. T003 to lane B, before T010 (0.07), with the names of the five tests that break.
3. T005 to lane B, before T012 (0.07). Lane C takes it too: T014's test needs the rule names.
4. T001's `gates.md` to lane A, before T009, which adds to the same file.
5. T008 to lane B, as soon as it lands (0.19). Lane B then runs `test_threat_model_checks.py` and `test_threats_md_join.py` on the new planner. T011's `AGP-` test can't pass before that. In the architect's trial, the new planner broke most of the first module.
6. If T015 isn't committed when lane A finishes T009, lane A's writer takes T017. T020 then waits for both T016 and T017.

**Gate**: each lane's own tests pass in its tree. Each lane lists the drift tests that need another lane, T013's search test among them. T021's reader answers FR-13's four points from the notes alone.
**Trip-wire, TW-ESC**: a lane more than 50% over, or more than 1.1 days left (the plan leaves 0.90). The product manager then rules on cutting T019, before T022. Its traces in T005, T016, T020 and T028 go with it. Nothing else is cut.

### W2: integration and reviews (0.20)

1. T022: T003's commit first, then the lanes. The integrated tree is committed before the gates run.
2. T023, T024, T025 and T026 together, after T022.
3. T026a, after the three reviews. Each reviewer reads the fix to its own finding.

**Gate**: the eleven touched modules and all four lists pass, with at least 80% coverage on new code. No CRITICAL or HIGH finding is open. The live runs may start while CI runs. If an image test of `test_extract_report_data.py` times out, run that module alone before looking for a cause.
**Trip-wire, TW-CI**: a red job with no clear cause goes to `debugger` before the next push.

### W3: live runs (0.25)

1. T028 (R1), T029 (R3) and T030 (R4) together, on T026a's commit.
2. T031 (R2) and T032 (the blind reading) together, when R1's run has closed. They don't wait for T028's record. T032's reader gets R1's replies and rows, and nothing else: not tasks.md, the spec, this file or lane L's records.
3. T033, when all five records are in, T028's included.

**Gate**: SC-1, SC-2a, SC-3, SC-4 and SC-5 are met, or the product manager has ruled on the miss. SC-2b is recorded.
**Trip-wires**:
- **TW-REPAIR** (R1, R2, R4): a repair that wasn't forced gets one text fix. A second one goes back to the architect.
- **TW-READ** (T032): a row that no longer states its agent's threat goes to the product manager. So does one `id:reissued` warning in any run, before the merge.
- **TW-L** (any live run): after a second failed attempt there is no third. Record it, and rule on the claim.

### W4: the fix wave (0.20)

- T034 only, and only if T033 names a fix. A repeated R1 also repeats R2 and T032, with a new blind reader.
- **Gate**: as W2 and W3, with one push and green CI. T033 has ruled on each repeated run. TW-CI, TW-L, TW-REPAIR and TW-READ apply again.

### W5: hold, merge, closure (0.25, without the wait)

- T035, then the hold, then T036, T037 and T038 in that order. The answer that T035 records goes up with T036's push.
- **Gate to hold**: CI is green on the branch's last commit.
- **Gate to merge**: the maintainer's confirmation is recorded, the hold has ended, and T036's gates and CI are green.
- **Trip-wire, TW-HOLD**: #511 misses its measure, its estimate passes 3 eng-days, or 7 calendar days pass from T035. Plan section 8 adds a minor release that #364 blocks. The maintainer then decides. If #511's measurement hasn't started at T035, the maintainer is asked at once.

## Live sessions, and what only the maintainer can do

- **[MANUAL]**: T028, T029, T030 and T031 are live Claude Code sessions. **Claude drives them**, started as `quickstart.md` says. So are the repeats in T034 and T036. None of them waits for the maintainer.
- **Only the maintainer** can do two things, and no agent can answer for them: give **T035's confirmation** of R1's report and the release notes, which the merge needs, and make **the decision on the hold** (wait for #511, or merge and release this patch alone).

## Load per lane

Share of the wave's elapsed time. W0 and W1 count as one block of 0.45.

| Lane | W0 and W1 | W2 (0.20) | W3 (0.25) | W4 (0.20) | W5 (0.25) | Sum |
|---|---|---|---|---|---|---|
| X | 0.05 (11%) | 0.01 (5%) | | | 0.13 (52%) | 0.19 |
| ADR | 0.05 (11%) | 0.04 (20%) | | | in T038 | 0.09 |
| F | 0.07 (16%) | | | | | 0.07 |
| A | 0.19 (42%) | | | | | 0.19 |
| B | 0.16 (36%) | | | | | 0.16 |
| C | 0.25 (56%) | | | | | 0.25 |
| G | | 0.11 (55%) | | 0.20 | 0.10 (40%) | 0.41 |
| L | 0.04 (9%) | | 0.15 (60%) | | | 0.19 |
| RD | | | 0.08 (32%) | | | 0.08 |
| REV, SEC | | 0.04 (20%), 0.03 (15%) | | | | 0.07 |
| PM | 0.03 (7%) | | 0.03 (12%) | | in T035 | 0.06 |

No agent is above 80%. G's W4 figure is the whole wave, and most of it is work that G hands to the lanes. Lane C is the longest lane, and T017 is the only part that can leave it.
