# Agent Assignments: Scoring and Delta Rules (Feature 488)

**Source**: [tasks.md](tasks.md), triple-signed (PM 2026-12-21, Architect 2026-12-22, Team-Lead 2026-12-21). **tasks.md wins on any conflict** with this file.
**Scope**: 99 tasks, 25.75 effort-days (re-priced 2026-12-23, after T046) on the plan basis, two PRs (`fix(488):`): PR 1 Scoring (W0 to W3, draft #489, "Refs #488") and PR 2 Detection (W0′ to W5′, "Closes #488").
**Registry**: names from `.claude/agents/_README.md` only. `team-lead` assigns and is never an assignee. `tachi-*` agents are subjects under test and are never assignees. Gates and wave integration go to `orchestrator`.

## TW-0: answered

TW-0 fired at the tasks review (8.6 d central against 7.5). The maintainer answered on **2026-12-22**: **keep full scope (FR-1 to FR-25); neither V1 nor V2 is taken.** V3 (FR-12 to FR-16 as a third PR) stays the build-time valve, ruled at T071a under TW-ESC. T005a is closed; T043, T044 and every PR 2 wave are not held by TW-0. T003a's cut set is still written as a record but no longer feeds a question. T048 records the answer and re-checks TW-0 on PR 1's actuals: on 2026-12-23 it doesn't fire (6.1 d central).

## Binding tester override

The `tester` lanes (F, L, L′, E2E) write **pytest under `tests/scripts/` or a markdown record under `specs/488-scoring-delta-rules/test-results/` only**. Never Gherkin, never `.feature` files, never `tests/features/`. This overrides the tester agent's default BDD behavior for every task below. `[MANUAL-ONLY]` rows are live runs in a scratch adopter project, driven by `tester` in a Claude Code session, under H13 (both `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium`; model, effort and stop reasons recorded; at most two attempts per row).

## Agent Assignment Matrix

Effort is eng-days on the plan basis. "Off" = off-branch. Every task has exactly one agent.

| Task | Agent | Lane | Wave | Effort |
|---|---|---|---|---|
| T001 | devops | X | W0 | 0.15 |
| T002 | tester (MANUAL-ONLY, L0) | L | W0 | 0.30 |
| T003 | architect | ADR | W0 | 0.30 |
| T004 | architect | ADR | W0 | 0.15 |
| T003a | architect | ADR | W0 | 0.05 |
| T005 | orchestrator (TW-ADR) | G | W0 | 0.05 |
| T005a | product-manager (done 2026-12-22) | PM | W0 | 0.05 |
| T006 | senior-backend-engineer | T | W1 | 0.20 |
| T007 | senior-backend-engineer | T | W1 | 0.55 |
| T008 | tester | F | W1 | 0.60 |
| T009 | senior-backend-engineer | T | W1 | 0.10 |
| T010 | senior-backend-engineer | S1 | W1 | 0.10 |
| T011 | senior-backend-engineer | S1 | W1 | 0.45 |
| T012 | senior-backend-engineer | S4 | W1 | 0.15 |
| T013 | senior-backend-engineer | S1 | W1 | 0.35 |
| T014 | senior-backend-engineer | T | W1 | 0.15 |
| T015 | senior-backend-engineer | S2 | W1 | 0.20 |
| T016 | senior-backend-engineer | S1 | W1 | 0.20 |
| T017 | senior-backend-engineer | S2 | W1 | 0.15 |
| T018 | senior-backend-engineer | S3 | W1 | 0.20 |
| T019 | senior-backend-engineer | S2 | W1 | 0.45 |
| T020 | senior-backend-engineer | S3 | W1 | 0.30 |
| T021 | senior-backend-engineer | S1 | W1 | 0.40 |
| T022 | senior-backend-engineer | S4 | W1 | 0.30 |
| T023 | senior-backend-engineer | S4 | W1 | 0.15 |
| T024a | senior-backend-engineer | S2 | W1 | 0.30 |
| T024b | senior-backend-engineer | S2 | W1 | 0.30 |
| T025 | senior-backend-engineer | T | W1 | 0.35 |
| T026 | senior-backend-engineer | S3 | W1 | 0.25 |
| T027 | senior-backend-engineer | S3 | W1 | 0.40 |
| T028 | senior-backend-engineer | S3 | W1 | 0.25 |
| T085 | senior-backend-engineer | S3 | W1 | 0.20 |
| T029 | devops | X | W1 | 0.10 |
| T030 | orchestrator (integrate, G-0) | G | W1 | 0.25 |
| T043 | senior-backend-engineer | D2 | W1–W3 off | 0.40 |
| T044 | senior-backend-engineer | D2 | W1–W3 off | 0.60 |
| T031 | tester (G-1) | E2E | W2 | 0.25 |
| T032 | tester (MANUAL-ONLY, L2, TW-SC9) | L | W2 | 0.30 |
| T033 | tester (MANUAL-ONLY, L1) | L′ | W2 | 0.25 |
| T034 | tester (MANUAL-ONLY, L3) | L′ | W2 | 0.15 |
| T035 | tester (MANUAL-ONLY, L4) | L | W2 | 0.10 |
| T036 | architect (checkpoint P1) | ADR | W2 | 0.15 |
| T037 | code-reviewer | REV | W2 | 0.15 |
| T038 | security-analyst | SEC | W2 | 0.10 |
| T039 | senior-backend-engineer (conditional, priced) | FX | W2 | 0.30 |
| T040 | product-manager | PM | W2 | 0.10 |
| T046 | architect (own worktree off PR 1 tip) | ADR | W2–W3 | 0.45 |
| T041 | product-manager (drafted in W2) | PM | W3 | 0.25 |
| T042 | devops (merge PR 1) | X | W3 | 0.20 |
| T048 | orchestrator (TW-ADR, TW-0 re-check) | G | W0′ start | 0.05 |
| T045 | devops | X | W0′ | 0.25 |
| T044a | senior-backend-engineer | D2 | W0′ | 0.20 |
| T047 | product-manager | PM | W0′ | 0.10 |
| T049 | senior-backend-engineer | D1 | W0′ | 0.50 |
| T049a | senior-backend-engineer | D4 | W0′ | 0.20 |
| T086 | senior-backend-engineer | O3 | W0′ | 0.35 |
| T088 | tester | F | W0′ | 0.20 |
| T048a | orchestrator (integrate, push) | G | W0′ end | 0.10 |
| T049b | senior-backend-engineer | D1 | W1′ | 0.40 |
| T050 | senior-backend-engineer | D3 | W1′ | 0.15 |
| T051 | senior-backend-engineer | D3 | W1′ | 0.25 |
| T052 | senior-backend-engineer | D3 | W1′ | 0.20 |
| T053 | senior-backend-engineer | D3 | W1′ | 0.27 |
| T054 | senior-backend-engineer | D3 | W1′ | 0.15 |
| T055 | senior-backend-engineer | D2 | W1′ | 0.25 |
| T056 | senior-backend-engineer | D2 | W1′ | 0.55 |
| T057 | senior-backend-engineer | D2 | W1′ | 0.25 |
| T058 | senior-backend-engineer | D4 | W1′ | 0.50 |
| T059a | senior-backend-engineer | D1 | W1′ | 0.25 |
| T059 | senior-backend-engineer | D1 | W1′ | 0.50 |
| T060 | senior-backend-engineer | O3 | W1′ | 0.43 |
| T061 | tester | F | W1′ | 0.40 |
| T088b | tester | F | W1′ | 0.10 |
| T062 | senior-backend-engineer | D4 | W1′ | 0.40 |
| T063 | senior-backend-engineer | D4 | W1′ | 0.50 |
| T071a | orchestrator (integrate, TW-ESC) | G | W1′ exit | 0.10 |
| T064 | senior-backend-engineer | D4 | W2′ | 0.50 |
| T065 | senior-backend-engineer | D1 | W2′ | 0.70 |
| T066 | senior-backend-engineer | D1 | W2′ | 0.35 |
| T067 | senior-backend-engineer | D4 | W2′ | 0.30 |
| T068 | senior-backend-engineer | O3 | W2′ | 0.45 |
| T069 | senior-backend-engineer | O3 | W2′ | 0.20 |
| T087 | senior-backend-engineer | O3 | W2′ | 0.10 |
| T070 | devops | X | W2′ | 0.20 |
| T071 | orchestrator (integrate, push) | G | W2′ | 0.15 |
| T072 | tester (G-3) | E2E | W3′ | 0.30 |
| T073 | architect (checkpoint P1′) | ADR | W3′ | 0.15 |
| T074 | code-reviewer | REV | W3′ | 0.15 |
| T075 | security-analyst | SEC | W3′ | 0.15 |
| T076 | tester (MANUAL-ONLY, L5) | L′ | W4′ | 0.30 |
| T077 | tester (MANUAL-ONLY, L6, TW-CTX) | L | W4′ | 0.50 |
| T078 | product-manager (rulings) | PM | W4′ | 0.10 |
| T079 | senior-backend-engineer (priced fix wave) | FX | W4′ | 0.40 |
| T079a | architect | ADR | W4′ | 0.05 |
| T080 | tester (MANUAL-ONLY, L6 attempt 2, contingent) | L | W4′ | 0.30 |
| T081 | product-manager (drafted in W4′) | PM | W5′ | 0.25 |
| T083 | devops (merge PR 2) | X | W5′ | 0.15 |
| T084 | devops (follow-ups, H11) | X | W5′ | 0.15 |
| T082 | architect (on `main` after T083) | ADR | W5′ | 0.05 |

**Unassigned tasks: none.** On-call, no task ID: `debugger` for TW-CI (a red push with an unclear cause is root-caused before the next push).

### Workload by agent (plan basis)

| Agent | Tasks | Effort (d) | Peak parallel instances | Notes |
|---|---|---|---|---|
| senior-backend-engineer | 54 | 17.05 | 5 (W1, W1′) | Lanes S1 1.50, S2 1.40, S3 1.60, S4 0.60, T 1.35, D2 2.25 (1.00 off-branch + 0.20 W0′ + 1.05 W1′), D1 2.70, D3 1.02, D4 2.40, O3 1.53, FX 0.70 |
| tester | 14 | 4.05 | 3 (W2: L, L′, E2E) | Live rows L0 to L6 plus fixtures (F) and offline E2E |
| architect | 8 | 1.35 | 1 (second session in W0) | T046 is float, off the path |
| devops | 7 | 1.20 | 1 | Pushes, merges, releases, wiring |
| product-manager | 6 | 0.85 | 1 | T040, T041, T081 drafted early (float) |
| orchestrator | 6 | 0.70 | 1 | Every gate and every wave integration |
| code-reviewer | 2 | 0.30 | 1 | |
| security-analyst | 2 | 0.25 | 1 | |
| **Total** | **99** | **25.75** | | |

No single lane carries more than D1's 2.70 d, and no wave runs more than five `senior-backend-engineer` lanes. The named bottlenecks (S2 in W1, D1 in W0′ and W2′, D4 in W1′) are structural: neither S2 nor D1 can be split by file.

## Parallel Execution Waves

**Rules for every wave** (tasks.md hygiene, binding): one writer per file per wave (sole in-wave exception: `tests/scripts/test_runtime_floor_374.py`, X's T045 then D4's T049a in W0′); each lane in its own worktree off the wave's base (H9); agents never commit, the orchestrator commits once all lanes return or commits a hand-off slice on that lane's branch (H4); explicit staging only (H2); one push per wave and no records-only push (H5); no gated run in the shared checkout and `git status` checked after each agent returns (H1); public text only (H8).

### PR 1

| Wave | Window (d) | Lanes (agent) | SBE in flight | Sequence |
|---|---|---|---|---|
| W0 | 0.35 | X, L, ADR (two architect sessions), G, PM | 0 | T003 → T005 (TW-ADR). Second architect session: T004 → T003a. Beside: T001, T002 (L0 must land before any rubric text exists), T005a (answered) |
| W1 | 1.52 | S1, S2, S3, S4, T (SBE); F (tester); X; G. D2 off-branch | 5 | S1: T010 → T011 → T013 → T016 → T021. S2 from T011's commit: T019 → T015 → T024a → T017 → T024b (binding chain). S3: T018, T020, T026, T027, T028, T085. S4: T012, then T023 → T022. T: T006 → T014 → T007 (decision-table cases first) → T025 → T009. F: T008. X: T029. Then T030 |
| W1–W3 off | (float, ~1 d) | D2 (SBE) | counts toward 5 | D2 starts only when S4 returns: T043 → T044, off-branch, cherry-picked by T045 |
| W2 | 1.05 | E2E, L, L′ (tester); ADR; REV; SEC; FX; PM. ADR also drafts T046 in its own worktree | ≤ 2 (FX, D2) | T031 → T032 (L2, TW-SC9) → T035 (L4) → T039 → T040. L′: T033, T034. Beside: T036, T037, T038. T041 drafted |
| W3 | 0.25 | PM, X; ADR (T046), D2 off-branch | ≤ 1 | T041 → T042 (merge, release, #397 and #414) |

Hand-offs in W1 (H4): T011, T013, T016, T021 from S1 to S2 and S4; T007's decision-table cases from T to S1; T011 (and T016, if the oracle calls `route_scorer_units`) to F's T008. T012 and T085 land in one commit through T030 (H6).

### PR 2

| Wave | Window (d) | Lanes (agent) | SBE in flight | Sequence |
|---|---|---|---|---|
| W0′ | 0.60 | G, X, D1, D2, D4, O3 (SBE), F (tester), PM | 4 | T048 (TW-ADR) first. X: T045 (commits `REQUIRED_NOW` first). D1: T049 (paces, 0.50). D2: T044a (beside T045, on `refs/488/d2`). D4: T049a (its floor-test edit only on T045's commit). O3: T086. F: T088. PM: T047. Then T048a: one green commit, pushed once |
| W1′ | 1.38 | D1, D2, D3, D4, O3 (SBE), F (tester), G | 5 (at cap) | D4: T058 → T062 (after T061 and T049b) → T063 (late slots after T056 and T059) (paces, 1.40). D1: T049b → T059a → T059 (one commit). D2: T055 → T056 → T057. D3: T052 → T050 → T051 → T054 → T053 (after T056's `component_layers`). O3: T060. F: T061 → T088b (after T059). Then T071a (commit, no push; TW-ESC) |
| W2′ | 1.20 | D1, D4, O3 (SBE), X, G | 3 | D4: T064 (pins committed first) → T067. D1: T065 (reads T064's pins last) → T066. O3: T068 → T069, then T087 after T066's hand-off. X: T070. Then T071 (one push for W1′ and W2′) |
| W3′ | 0.40 | E2E, ADR, REV, SEC; FX only for a HIGH | ≤ 1 | T072, with T073, T074, T075 beside. A HIGH is fixed by FX before T076 and T077, with one push (L-10) |
| W4′ | 1.30 | L, L′ (tester), PM, FX, ADR | 1 | T077 (L6) → T078 (PM rulings) → T079 (fix wave, push once with T079a) → T080 (contingent attempt 2). L′: T076 (L5). T081 drafted |
| W5′ | 0.20 | PM, X, ADR | 0 | T081 → T083 (merge, release) → T084. T082 follows T083 on `main` in the deliver-stage docs commit |

Hand-offs in W1′ and W2′ (H4): T049b (D1 to D4's T062, T063); T056's `component_layers` and `parse_finding_layers` (D2 to D3's T053 and D4's T063 slot); T059a + T059's commit (D1 to D4's T063 slot and F's T088b); T061 (F to D4's T062); T064's `threats-md` pins (D4 to D1's T065); T066's moved orchestrator lines (D1 to O3's T087).

File ownership across waves (one writer per wave): `check-threat-model.py` D4 (W0′) → D3 (W1′) → D4 (W2′); `test_contract_text_374.py` S3 (W1) → O3 (W0′, W1′, W2′); `test_runtime_floor_374.py` X then D4 (W0′) → D1 (W1′); `orchestrator.md` O3 (W0′, W1′) → D1 (W2′); `tachi_parts.py` D1 throughout PR 2.

## Quality Gates

| Gate | Wave | Task(s) | Owner | Pass condition | On fail |
|---|---|---|---|---|---|
| TW-ADR (PR 1) | W0 | T005 | orchestrator | T003 and T004 Accepted; M-1 confirmed | W1 doesn't start on the affected files |
| G-0 | W1 exit | T030 | orchestrator | W1 integrated as one commit, pushed once, CI green | TW-CI: `debugger` before the next push |
| G-1 Offline PR 1 | W2 | T031 | tester (E2E) | F-374 jobs green with new modules; coverage ≥ 80%; SC-1, SC-2, SC-3 offline, SC-9, SC-10 pass; pre-state failures unchanged | T039 (FX) fixes, one re-run |
| G-2 Live PR 1 | W2 | T032 to T035 | tester (L, L′) | L1 to L4 recorded with model, effort and stop reasons | TW-L, TW-SC9 |
| TW-SC9 | W2 | T032 | orchestrator records | SC-9's second run moves no carried score | Stop PR 1's merge; architect ruling |
| Review set PR 1 | W2 | T036, T037, T038 | architect, code-reviewer, security-analyst | Checkpoint P1; review; FR-22 scan | T039 |
| G-5 (PR 1) | W3 | T041, T042 | product-manager, devops | Release notes meet the per-PR table and G-5's additions; title `fix(488):`; release-please PR opens | Marker commit |
| TW-ADR (PR 2) + TW-0 re-check | W0′ start | T048 | orchestrator | T046 Accepted; M-2 to M-4 confirmed; T005a recorded; TW-0 re-checked on PR 1's actuals | W0′ build tasks don't start |
| W0′ integration | W0′ end | T048a | orchestrator | One green commit (no known-red set), pushed once; T047's thresholds recorded | TW-CI |
| TW-ESC | W1′ exit | T071a | orchestrator; PM rules | No W1′ lane > 50% over; ≤ 4.0 d left | V3 ruled by the PM before any W2′ lane |
| W2′ integration | W2′ | T071 | orchestrator | Green; one push for W1′ and W2′ | TW-CI |
| G-3 Offline PR 2 | W3′ | T072 (+ T073 to T075) | tester (E2E) | SC-4(a), SC-4(c), SC-5 code half, SC-6, SC-7; PR 1 baseline loads; coverage ≥ 80% | HIGH fixed by FX before W4′ |
| G-4 Live PR 2 | W4′ | T076, T077 (T080) | tester (L, L′) | L5 and L6 recorded; SC-4(b), SC-4(d) recorded | T078 rulings, T079 fix wave |
| TW-CTX | W4′ | T077 | tester records; architect + PM rule | L6 peak context ≤ 800,000 tokens and no compaction | Stop; lower P-7's cap first, then V3 |
| TW-L | every live row | T002, T032 to T035, T076, T077, T080 | tester; PM rules (T078) | No second failed attempt | No third attempt; record and rule |
| TW-CI | every push | T030, T042, T045, T048a, T071, T079, T083 | orchestrator; `debugger` | Red push cause is clear | `debugger` root-causes before the next push |
| G-5 (PR 2) | W5′ | T081, T083, T084 | product-manager, devops | Release notes with T076's and T077's numbers; release-please PR opens; #397 ticked | Marker commit |

## Time Estimates (central, measured basis)

| PR | Wave | Window (d) | Plan-basis chain (d) | Effort in wave (d) |
|---|---|---|---|---|
| 1 | W0 | 0.35 | 0.35 | 1.05 |
| 1 | W1 | 1.52 | 2.20 | 7.40 (+1.00 D2 off-branch) |
| 1 | W2 | 1.05 | 1.05 | 1.85 (+0.45 T046) |
| 1 | W3 | 0.25 | — | 0.45 |
| 2 | W0′ | 0.60 | 0.65 | 1.95 |
| 2 | W1′ | 1.38 | 1.50 | 5.65 |
| 2 | W2′ | 1.20 | 1.30 | 2.95 |
| 2 | W3′ | 0.40 | — | 0.75 |
| 2 | W4′ | 1.30 | 1.30 | 1.65 |
| 2 | W5′ | 0.20 | — | 0.60 |
| | **Sum** | **8.25** | | **25.75** |

Plus the 0.65-day plan stage, that is 8.90 on planned figures. **On the actuals of the plan stage and PR 1 (1.0 day): 6.1 central** (2026-12-23).

| | Floor | Central | Ceiling |
|---|---|---|---|
| **Projection (2026-12-23, on PR 1's actuals)** | **3.9** | **6.1** | **9.5** |
| Projection at the tasks stage | 4.9 | 8.6 | 14.3 |
| PR 1 merges at (plan stage + W0 to W3) | 2.2 | 3.8 | 6.4 |

The ceiling carries two second attempts and a second fix wave. T039, T079 (priced fix lanes) and T080 (contingent re-run) are inside the central, on the path.

**Critical path** (tasks.md): T003 → T005 → T010 → T011 → T019 → T015 → T024a → T017 → T024b → T030 → T031 → T032 → T035 → T039 → T040 → T041 → T042 → T048 → T049 → T048a → T061 → T062 → T063 → T071a → T065 → T066 → T087 → T071 → T072 → T077 → T078 → T079 → T080 → T081 → T083 (→ T082 on `main`).

**Float, off the path**: D2 in W1 to W3 (about 1 d, now that V2 is not taken); T046 (architect, W2 to W3); T040, T041, T081 (PM, drafted early).

## Handoff to Orchestrator

- **Feasibility**: APPROVED (tasks.md Round 3), TW-0 answered: full scope.
- **Start**: W0 now. PR 1's W1 starts at T005. D2 may start in W1 once S4 returns (T005a no longer holds it).
- **Integration points**: T030, T048a, T071a, T071 (every base commit green); pushes only at T030, T042, T048a, T071, T079 (and a W3′ HIGH fix), T083.
- **Report back**: per-wave actuals against the windows above, each trip-wire's evaluation in `test-results/gates.md`, and blockers, for team-lead sign-off at each PR's close-out.
