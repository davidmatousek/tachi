---
artifact: feasibility-check
feature_id: 511
owner: team-lead
date: 2026-12-28
prd_number: 511
status: draft
estimate:
  planning_days: 2.1
  floor_days: 1.25
  ceiling_days: 3.7
---

# Team-Lead Feasibility Check: Feature 511, Link a NEW Finding That May Repeat a Carried One

**STATUS: APPROVED_WITH_CONCERNS**

- **Verdict:** FEASIBLE WITH MODIFICATIONS. The design holds. The changes are to the branch plan, the definition of "ready", and the spike's method, not to the requirements.
- **Estimate:** planning **2.1** · floor **1.25** · ceiling **3.7** eng-days, from branch to merge-ready. Bottom-up effort is 2.94 / 1.75 / 5.20.
- **The 3-eng-day test (M-5):** the planning figure passes it, with 0.9 to spare. The ceiling fails it. TW-PROJ reads the projection at the end of every wave, so a miss shows up when it happens and doesn't wait until 2027-01-03.
- **2027-01-03:** reachable at the planning figure if the spike's go/no-go lands by the end of 2026-12-29 and W1 starts by 2026-12-30. It isn't reachable at the ceiling. Six calendar days include 2026-12-31 and 2027-01-01, and 2027-01-03 is a Sunday.
- **Confidence:** MEDIUM. The code is HIGH, because it reuses the joiner, the renderers and the part-file pattern of #374 and #502. The spike's outcome is LOW to MEDIUM: whether a linker clears SC-1 to SC-3 together on labels from one reader per run is the question it exists to answer.
- **PRs:** one, `fix(511): …` (M-1 as recommended), stacked on #502's branch (TL-1).
- **Scope reviewed:** PRD-511 v1.0 and the constitution, against `main` at `3fb2b1b6` and #502's branch at `446802a4` (PR #512, draft, held). Calibrated on #502's feasibility check, tasks, agent assignments, gate records and run directory.
- **Vetoes:** neither is exercised.
- **Concerns:** 12 (2 HIGH, 4 MEDIUM, 6 LOW), in §8. None blocks the spike. TL-1 and TL-5 must be settled before W1.

---

## 1. Verdict

**Why it is feasible**
- **Every surface is script-rendered.** Section 8's Finding Lifecycle comes from `join-threats-md.py`. The threat report's delta section comes from `assemble-report.py`. `threats.sarif` comes from `generate-threats-sarif.py`, which reads the joined `threats.md` (ADR-050 D4). So FR-5 to FR-8 are code against an existing pattern. Once the joined file carries the links, the SARIF property and the report copy fall out of it.
- **The spike's inputs exist and can be read by a machine.** `~/.tachi/runs/502/` holds `{b,b2,c}-kept.json` (item, component, text, candidates), `{b,b2,c}-kept-verdicts.json` (item, verdict, candidate) and `{b,b2,c}-pairs{,-verdicts}.json`. Scoring can be scripted. The kept sets hold only 8 to 11 groups a run, so the spike makes tens of dispatches, not hundreds.
- **The safety property is cheap to pin.** FR-10 and SC-4 are one equivalence test: the same parts joined with and without links, diffed outside the new table, the split line and the property.
- **The calibration is recent.** #502 planned 1.65 at the tasks stage and went from W0 to W3 in about one long day, with three reviews, four live runs and a blind reading.

**Where the risk sits**
- **The measure, not the code.** SC-1 (precision ≥ 90%), SC-2 (recall ≥ 70%) and SC-3 (≤ 8 of 83 non-repeats linked) pull against each other. One AI reader a run drew a SAME/PARTIAL/NEW line that the PRD itself calls inconsistent across runs (M-3(b)). A miss is a real possibility, and M-5 handles it. The spike runs first for exactly this reason.
- **More new machinery than #502.** #502 added no stage, agent, schema or shipped file. #511 adds an agent text, a dispatch stage, a part file, a link check, three renderers and a SARIF property key (TL-6).
- **The calendar, not the effort.** 2.1 attention-days in 6 calendar days that span a holiday.

---

## 2. Estimate

**Unit.** An eng-day is an attention-day at the agent-orchestrated pace, from branch to merge-ready, with idle gaps excluded: the unit of the #374, #488 and #502 checks, about 7.1 hours. The define stage is excluded, and so are the merges, the release and the closure, which come after "ready" (TL-5).

### 2.1 Bands

| Band | Days | Conditions |
|---|---|---|
| **floor** | **1.25** | The spike passes on its first frozen text. The shipped text equals the spike's. Every review, gate, CI run and live run passes the first time. No fix wave |
| **planning** | **2.1** | Full scope. Two or three text iterations on B2. One blind reading of the unjudged links. One priced fix wave with its re-run. Three CI runs |
| **ceiling** | **3.7** | Four or more spike iterations, or a second blind reader for disputes. The architect places the stage before the join (a new part type through the joiner). The shipped text changes after the spike, so the scored measurement runs again. A full fix wave. One live run needs a second attempt. Four CI runs |

### 2.2 Bottom-up effort (eng-days)

| # | Work item | Central | Floor | Ceiling | Main driver |
|---|---|---|---|---|---|
| 1 | **Spike:** rebuild each group from the baselines (the pairs files hold only the pair), draft the agent text, iterate on B2, freeze and hash it, score all 367, blind-read the links whose targets aren't judged, record (FR-13) | 0.45 | 0.30 | 0.80 | B2's labels are thin (TL-3). The blind reading sits inside the loop |
| 2 | Plan stage: spec, plan, tasks, three sign-offs. Amendments to ADR-050 (D6, D7, D15) and ADR-018. Contracts for the link part, the FR-3 rules and the SARIF key | 0.35 | 0.25 | 0.55 | Review rounds. A new stage touches more of ADR-050 than #502 did |
| 3 | W0: stack on #502 (TL-1), environments (reuse #502's `gate.py`, venvs and slots), pre-state gates, draft PR | 0.05 | 0.05 | 0.10 | |
| 4 | Link stage: plan the groups from this run's own rows (not `baseline-index`, RK-6), dispatch records, batching (ADR-050 D6), the part file | 0.20 | 0.12 | 0.35 | The architect's after-join or before-join choice (OQ-1) |
| 5 | FR-3 check, FR-4 failure path, counted warnings | 0.12 | 0.08 | 0.20 | Four rules, a repair round or a drop |
| 6 | Renderers: Section 8 table and split line (`join-threats-md.py`), the report copy (`assemble-report.py`), the SARIF property and its closed key list (`generate-threats-sarif.py`, S1P-A28), FR-9's baseline that ignores links | 0.20 | 0.12 | 0.35 | Contract-text and golden pins |
| 7 | Agent and instruction texts: the agent file, `orchestrator.md`, `tachi.threat-model.md`, `INSTALL_MANIFEST.md`, the system design page and its init-baseline mirror | 0.15 | 0.10 | 0.25 | A new shipped agent pulls in the install-fidelity and write-confinement suites (TL-6) |
| 8 | Tests and fixtures: each FR-3 rule, FR-4, the FR-10 equivalence test (SC-4), FR-9, coverage ≥ 80% on new code | 0.30 | 0.20 | 0.50 | The fixtures need groups that have links |
| 9 | Offline gates (four lists, about 12 to 15 min each, side by side) and CI | 0.15 | 0.10 | 0.30 | Three runs planned (TL-2) |
| 10 | Architect checkpoint, code review, security review, and their fixes | 0.22 | 0.08 | 0.32 | Security covers model-written text reaching a code-checked part |
| 11 | Score the shipped text again if it differs from the frozen one | 0.05 | 0.00 | 0.15 | Scripted, plus a blind reading of any new unjudged links |
| 12 | W3 live session on the combined branch: SC-7 on R1's input, #502's R2 and R4 re-runs (TL-7), SC-6's token and wall-clock record, a blind reading of every link | 0.30 | 0.20 | 0.50 | Reading about 50 to 80 links |
| 13 | Fix wave and re-run | 0.20 | 0.00 | 0.50 | Priced up front, as in #374, #488 and #502 |
| 14 | Release notes version B with the figures. Merge-ready hand-off: the rebase-and-merge plan and the maintainer's question | 0.15 | 0.10 | 0.25 | |
| | **Effort** | **2.94** | **1.75** | **5.20** | |

### 2.3 Duration by wave

| Wave | Floor | Central | Ceiling |
|---|---|---|---|
| S0: spike, go/no-go | 0.30 | 0.40 | 0.75 |
| Plan (spec and plan beside the spike's second half; tasks after the go) | 0.15 | 0.25 | 0.40 |
| W0: stack on #502, pre-state, draft PR | 0.05 | 0.05 | 0.10 |
| W1: build, four lanes | 0.35 | 0.50 | 0.85 |
| W2: gates, scoring of the shipped text, reviews, one push | 0.15 | 0.25 | 0.45 |
| W3: combined live session and its blind reading | 0.20 | 0.30 | 0.50 |
| W4: fix wave and re-run | 0.00 | 0.20 | 0.45 |
| W5: release notes, merge-ready | 0.05 | 0.15 | 0.20 |
| **Total** | **1.25** | **2.1** | **3.7** |

Duration over effort is 0.71, close to #502's 0.68. The spike and the plan overlap, and so do the W1 lanes. Everything else is one chain.

### 2.4 Calibration

| Feature | Estimate (floor / planning / ceiling) | Actual |
|---|---|---|
| #374 | 6.5 / 9.5 / 17.5 | about 7.0 |
| #488 | 4.0 / 6.5 / 11.5 | plan and PR 1: 1.0 against 3.8 planned |
| #502 | define 1.0 / 1.5 / 3.0; tasks 1.1 / 1.65 / 3.1 | plan to W3 in about one long day. W5 isn't done, held for #511 |

- **The define-stage overpricing has shrunk.** #502 landed near its planning figure, not at a quarter of it, so this check applies no further discount.
- **#511 is #502 plus about 0.8.** The build is about 1.5 times #502's W1, because of the new stage, agent and renderers. The spike adds 0.4. The fixed costs (reviews, gates, CI, live session) are the same.
- **No large-architecture run.** The link stage reads one group at a time from disk, so its context doesn't grow with the system. SC-6 records the cost on the example. A large run is out of scope unless SC-6 shows the orchestrator's context growing (TW-CTX).

---

## 3. The spike first (S0)

**It is the go/no-go, and it needs none of #502's code.** It can start today, beside the plan stage.

| Step | Work | Owner |
|---|---|---|
| S0.1 | Rebuild each group: for the 202 kept items, from `candidates`. For the 165 filed items, from each run's baseline open rows on the same component and in the same category, because the pairs files hold only the pair. B2's 10 merged items are out, as the PRD says. Hash every judged file (FR-13) | `senior-backend-engineer` |
| S0.2 | Draft the linker's text in the form W1 will ship: one group from disk, at most one target, "may repeat" | `architect` (the input shape), `senior-backend-engineer` (the text) |
| S0.3 | Iterate on B2 only. At most three iterations at the planning figure | `senior-backend-engineer`, `tester` |
| S0.4 | Freeze and hash the text. Run B1, B2 and C. Score them by script against the reader's verdicts | `tester` |
| S0.5 | Blind-read every link whose target the reader didn't judge, by a reader that saw no hypothesis and no IDs | a second `tester` |
| S0.6 | Publish SC-1 to SC-3: held-out (B1 and C) and all three, each run on its own, and PARTIAL counted both ways. Go or no-go | `product-manager`, then the maintainer (M-5) |

- **No second freeze after the held-out score.** If B1 or C misses, the spike has failed. Tuning against the held-out runs would void RK-3's protection.
- **Cost:** tens of dispatches a run (8 to 11 kept groups, plus the filed items' groups), at most four rounds on B2 and one full scoring. That comes to tens of dollars, far below one live run's share of the budget.
- **What the plan may do before the go:** spec and plan, the ADR drafts and the contracts. `/aod.tasks` and its triple sign-off wait for the go, so that a no-go costs no task breakdown.

---

## 4. Waves and lanes

One writer for each file, each lane in its own worktree, and nobody commits in a tree where another agent is still writing.

| Wave | Lane and owner | Work |
|---|---|---|
| **S0** | `senior-backend-engineer`, `tester` ×2, `product-manager` | §3 |
| **Plan** | `product-manager`, `architect`, `team-lead` | Spec, plan, tasks. ADR-050 D6, D7 and D15 and ADR-018. The contracts for the link part, the FR-3 rules, the SARIF key and the split line's three states (links, no links, not proposed) |
| **W0** | `devops` | Stack on #502's tip, scratch clones, pre-state gates, a draft PR based on #502's branch (TL-1, TL-2) |
| **W1** | A: `senior-backend-engineer` | The link stage in `tachi-stage.py` and `tachi_parts.py`: group plan, dispatch, part file, FR-3 check, FR-4 path. A starts first, because B needs the part's shape |
| | B: `senior-backend-engineer` | The renderers: `join-threats-md.py`, `assemble-report.py`, `generate-threats-sarif.py`, FR-9 in the baseline reader |
| | C: `senior-backend-engineer` | The texts: the agent file (frozen from S0), `orchestrator.md`, `tachi.threat-model.md`, `INSTALL_MANIFEST.md`, the system design page and its mirror, the contract-text pins |
| | F: `tester` | Fixtures with linked groups. The FR-10 equivalence test (SC-4). The rule pins (SC-5) |
| **W2** | `orchestrator` integrates. `tester` runs the gates and re-scores the shipped text if it changed. `architect`, `code-reviewer` and `security-analyst` review in parallel | One push |
| **W3** | `tester` runs the live session. A second `tester` that saw no hypothesis reads every link. `product-manager` rules | §5 |
| **W4** | `senior-backend-engineer` in the lane that owns the file, and `tester` | Fix wave, gates, a push only if a shipped file changed, and a re-run of what the fix affects |
| **W5** | `product-manager`, `devops` | Release notes version B. The merge-ready record. The rebase-and-merge plan (TL-1) |

- **Critical path:** S0 → tasks → A's part shape → integration → W3 → W4 → ready.
- **Parallel:** the spike beside the spec and plan; the four W1 lanes; the three reviews; CI beside the first live run.
- **Load:** the longest W1 lane is A, at about 0.35 of a 0.50 window. No lane is above 80%.

---

## 5. The combined live session (W3)

Live runs cost about $6 to $14 each and take 10 to 25 minutes on the #502 pattern. The link stage adds dispatches, so allow up to about $18 and 30 minutes a run (RK-5).

| # | Run | Serves |
|---|---|---|
| L1 | `examples/agentic-app` with its shipped report as the baseline, on the stacked tip (#502 + #511) | SC-7, SC-6, and #502's R1 re-run |
| L2 | L1's output as the baseline | #502's R2 re-run (growth). FR-9 live: L1's links are ignored |
| L3 | No baseline | #502's R4 re-run. FR-1 live: no links, no table, no split line |

- **Elapsed:** about 30 to 45 minutes, with L1 and L3 side by side and L2 after L1. Reading every link blind adds about an hour.
- **Settings:** `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, `--effort medium` together with `CLAUDE_CODE_EFFORT_LEVEL=medium`, and the Claude Code version recorded. A run counts only when `threats.md` was joined.
- **FR-4's failure path is pinned offline (SC-5), not forced live.** A forced live failure would add a run and teach nothing that the test doesn't.

---

## 6. Dependencies and collisions

| Item | Interaction | Rule |
|---|---|---|
| **#502 (PR #512, draft, held)** | #511 edits the files that #502 changed: `orchestrator.md`, `tachi.threat-model.md`, `join-threats-md.py`, `check-threat-model.py`, ADR-050 | Stack on `446802a4` before W1 (TL-1). Testing the two together then needs no extra step |
| **Spike go/no-go** | Gates the tasks stage and W1 | §3. A no-go means M-5 fires: #502 releases alone with version A notes |
| **#364** | Blocks the next minor release | `fix(511):` from the draft PR on. Don't edit `examples/`. M-1(a) doesn't fit the hold (TL-8) |
| **#503** | Edits `orchestrator.md` | Starts after both merges |
| **#469** | Orchestrator context | No finding text enters the orchestrator for linking (SC-6). TW-CTX |
| **#365** | Local test runs rewrite tracked images | Tests and gates run only in scratch clones |
| **GitHub Actions minutes** | Every push to an open PR re-runs the full path-filtered matrix | Three CI runs planned, four at most (TL-2) |
| **Disk** | `~/.tachi/runs/502` is 36 GB, and 312 GB are free | Make no new clones per iteration. Reuse #502's slots |

---

## 7. Trip-wires

All are read on the measured basis.

| ID | When | Trigger | Action |
|---|---|---|---|
| **TW-M** | before W1 | One of M-1 to M-6 isn't confirmed | W1 doesn't start. The spike may run |
| **TW-GO** | end of S0 | SC-1, SC-2 or SC-3 missed, held-out or on all three | No second freeze. The maintainer rules (M-5). By default #502 releases alone |
| **TW-S** | during S0 | The spike passes 0.75 eng-days, or has no result by the end of 2026-12-30 | The maintainer is told at once that 2027-01-03 is out of reach |
| **TW-0** | `/aod.tasks` | The projection is above 2.6 | The product manager rules on cuts. Above 3.0, M-5 fires |
| **TW-PROJ** | end of every wave | Spent plus remaining is above 3.0 | M-5 fires then. Don't wait until 2027-01-03 |
| **TW-CAL** | 2026-12-30, end of day | W1 hasn't started | Tell the maintainer that 2027-01-03 is unlikely |
| **TW-RESCORE** | W2 | The shipped text's hash differs from the frozen one | Score it again. A miss is "missing its measure" (M-5) |
| **TW-CTX** | W3 | Finding text in the orchestrator's context for linking, or a large growth in its tokens | Back to the architect before the merge (#469) |
| **TW-SC7** | W3 | L1's wrong-link rate is above 10% | The product manager rules before the merge (SC-7) |
| **TW-L** | any live row | A second failed attempt | No third attempt. Record it and rule on the claim |
| **TW-CI** | any push | A red run with no clear cause, or a fifth CI run | `debugger` finds the cause before the next push. No blind re-push |

---

## 8. Findings

### TL-1 (HIGH): build #511 on #502's branch, not on `main`

**Problem.** The worktree is on `main` at `3fb2b1b6`. PRD §7 has two branches that are "tested together" late. #511 edits the same five shipped files as #502. Late combination means a conflict resolution and a second round of gates and CI, just before the deadline.

**PRD §7, Order**, replace the first two sentences with:

> **Order.** #502's PR is finished and held unmerged (maintainer, 2026-12-28). The spike needs none of #502's code. Before W1, #511's branch is rebased onto #502's branch tip, and #511's draft PR takes `502-baseline-match-by-code` as its base. So every gate, review and live run of #511 tests the two together. When both are ready, #511's PR is retargeted to `main` before #502 merges, and #502 merges without `--delete-branch`, because that closes PRs stacked on it. #511 is then rebased onto `main` and pushed once, and merges after green CI. One release holds both.

### TL-2 (HIGH): a push budget, because Actions minutes are short

The workflows run on `pull_request`, and the path filters see the whole PR diff. A PR based on `main` and stacked on #502 would run the full matrix on every push, records included. Based on #502's branch, docs-only pushes run nothing (gitleaks runs only for base `main`).

**Add to PRD §7:**

> **CI.** The four offline gate lists in scratch clones are the primary gate. CI runs at most three times: once at W2, once at W4 only if a shipped file changed, and once after the rebase onto `main`. A fourth run goes to the team-lead first.

### TL-3 (MEDIUM): B2 is thin as a development set

B2's kept set holds 1 SAME, 18 PARTIAL and 21 NEW. Its 74 filed findings were judged only against their filed target, so any link the agent draws to another target in the group has no label until a blind reader judges it. Two consequences:
- The spike must rebuild the filed items' groups from the baselines (priced in S0.1).
- Each B2 iteration either waits for a blind reading or scores only against named targets. **Recommend:** score each iteration against the named targets only, and blind-read once, after the freeze (S0.5). Record the choice in the spec before the spike starts, so it can't move.

### TL-4 (MEDIUM): the labels come from one reader a run

SC-3 allows 8 wrong links among 83 non-repeats. The PRD says the readers drew the SAME/PARTIAL line differently across runs. The two D-run readers agreed on all 88 of theirs, but they answered a different question. **Recommend:** the product manager decides before the spike whether a second blind reader reads a sample of the disagreements between agent and label. That reading is published beside the headline and doesn't replace it. The targets stay as set (§5). This tells the maintainer whether a miss is the linker's fault or the labels'. At the ceiling it costs about 0.1.

### TL-5 (MEDIUM): "ready" on 2027-01-03 has no definition

M-5's date needs a test that both sides read the same way. **Add to M-5:**

> **Ready** means: the spike met SC-1 to SC-3. The shipped text's score meets them too. SC-4 to SC-6 pass. SC-7 has run and its links have been read. CI is green on the stacked tip. Release notes version B carry the figures. The merges and the release follow "ready" and aren't part of it.

### TL-6 (MEDIUM): more new machinery than #502, and the architect should rule on it early

A new shipped agent file pulls in `INSTALL_MANIFEST.md`, the install-fidelity suite, the write-confinement and permission tests (F-391's profile), the agent's `model:` pin and the system design mirror. A stage placed before the join adds a part type to the joiner. Both are priced. The architect should rule on OQ-1 and on new agent versus brief by the end of the plan stage, because lane A's scope depends on both. After the join is the cheaper path (the issue's direction).

### TL-7 (LOW): count the combined live session once

#502's tasks keep 0.25 in its own W5 to re-run R1, R2 and R4 after #511 changes the orchestrator's text. L1 to L3 (§5) are those re-runs. Record them in both `test-results/` folders and charge them once, here. That takes about 0.2 off #502's remaining budget.

### TL-8 (LOW): M-1(a) can't fit the hold

#364 is unestimated and large: 47 files, a local-only PDF baseline regeneration, four baselines refreshed by hand. Choosing M-1(a) would trip M-5 on day one. **Add to M-1(a):** "This can't be done within M-5's limits, so choosing it releases #502 alone first."

### TL-9 (LOW): two dates for the hold

#502's TW-HOLD is 7 calendar days from T035 (2026-12-28), which is 2027-01-04. PRD-511 M-5 says 2027-01-03. **Recommend:** the maintainer's 2027-01-03 governs, and #502's `rulings.md` records that when this PRD is approved.

### TL-10 (LOW): §8's cuts save time on the calendar, not under the 3-day test

Dropping FR-8 saves about 0.10, and dropping FR-7 about 0.05. At the ceiling, 3.7 minus 0.15 is still above 3.0. The real levers are the number of spike iterations and the size of the fix wave. **Add to PRD §8:** "The cuts buy calendar time. They don't bring a projection above 3 eng-days under it."

### TL-11 (LOW): the calendar

| Date | Needed for 2027-01-03 at planning |
|---|---|
| 2026-12-28 | Spike starts (S0.1, S0.2). M-1 to M-6 go to the maintainer |
| 2026-12-29 | Go/no-go. Spec and plan approved |
| 2026-12-30 | Tasks signed off. W0 and W1 |
| 2026-12-31 to 2027-01-01 | W2 and W3, if the maintainer is available |
| 2027-01-02 | W4 and W5, ready |
| 2027-01-03 (Sunday) | Buffer, or the maintainer's re-decision |

That makes about 2.1 attention-days across five working calendar days, two of them holidays. It is workable, but one slipped day uses up the buffer.

### TL-12 (LOW): limit the re-scores

Each change to the agent's text after the freeze triggers a re-score (PRD §5) and a blind reading of any new unjudged links. **Recommend:** at most two re-scores (the W2 text and a W4 fix). A third goes to the product manager as a scope question.

---

## 9. What to cut first

| Step | Drops | Saves | Who decides |
|---|---|---|---|
| **V1** | FR-8, the SARIF property and its closed-key amendment | about 0.10 | product manager |
| **V2** | FR-7, the threat report's copy | about 0.05 | product manager |

**Never cut:** FR-1 to FR-6, FR-10, FR-13, the spike, the held-out scoring, the blind reading of unjudged links, SC-4, SC-5 and L1.

---

## 10. Text for PRD section 8

> **Planning 2.1 eng-days (floor 1.25, ceiling 3.7),** in attention-days from branch to merge-ready, with idle gaps excluded. One PR, `fix(511):`, stacked on #502's branch. The merges and the release follow "ready" (M-5).
>
> | Wave | Work | Days |
> |---|---|---|
> | S0 | Spike: develop on B2, freeze, score all 367, blind-read unjudged links. Go/no-go | 0.40 |
> | Plan | Spec and plan beside the spike. Tasks after the go | 0.25 |
> | W0 | Stack on #502, pre-state, draft PR | 0.05 |
> | W1 | Link stage, FR-3 check, renderers, texts, tests | 0.50 |
> | W2 | Gates, scoring of the shipped text, reviews, one push | 0.25 |
> | W3 | Combined live session (SC-6, SC-7, #502's re-runs) and blind reading | 0.30 |
> | W4 | One fix wave and re-run | 0.20 |
> | W5 | Release notes version B, merge-ready | 0.15 |
>
> The planning figure is within M-5's 3 eng-days and the ceiling isn't. The projection is read at the end of every wave, and a reading above 3.0 fires M-5 at once. 2027-01-03 is reachable if the go/no-go lands by 2026-12-29 and W1 starts by 2026-12-30. If the work runs long, FR-8's SARIF property goes first, then FR-7's copy. These cuts buy calendar time. They don't bring a projection above 3 eng-days under it. FR-1 to FR-6, FR-10 and the measurement are never cut. The trip-wires are in the [feasibility check](../../../specs/511-link-repeated-findings/feasibility-check.md).
