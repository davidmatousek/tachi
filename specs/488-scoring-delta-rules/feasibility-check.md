---
artifact: feasibility-check
feature_id: 488
owner: team-lead
date: 2026-12-21
prd_number: 488
status: draft
estimate:
  planning_days: 6.5
  floor_days: 4.0
  ceiling_days: 11.5
---

# Team-Lead Feasibility Check: Feature 488, Scoring and Delta Rules

**STATUS: APPROVED_WITH_CONCERNS**

- **Verdict:** FEASIBLE WITH MODIFICATIONS.
- **Estimate:** planning **6.5** · floor **4.0** · ceiling **11.5** eng-days, branch to merge, for both PRs. Bottom-up effort is 14.6 / 9.7 / 25.4.
- **Confidence:** MEDIUM for Scoring, LOW–MEDIUM for Detection.
- **OQ-6:** two PRs, both titled `fix(488): …`. Scoring (FR-1 to FR-9) merges first, at about 2.55 days. Detection (FR-10 to FR-20) merges at about 6.5. FR-12 to FR-16 are built last and can move to a third PR as one unit.
- **Scope reviewed:** PRD-488 v1.1 against `main` at `83b1cf2d` (v4.48.7). Decisions D-1 to D-7 are taken as given.
- **Later PRD edits:** v1.2 folds in the ten concerns below. v1.3 changes M-4's meaning to "a re-assessment can end a finding"; the SV-2b amendment became a PM ruling. The estimate wasn't re-run for v1.3.
- **Vetoes:** neither is exercised.
- **Concerns:** 10 (1 HIGH, 7 MEDIUM, 2 LOW), in §8. All can be settled in the PRD text or at the plan stage.

---

## 1. Verdict

**Why it is feasible**
- Every item except N9's skew has a known cause in a known file, and the PRD doesn't claim to fix the skew.
- #374 built most of the ground: one planner/renderer partition, a closed flag vocabulary, a joiner that copies carried rows from the baseline, a post-run check with a warning channel, and a synthetic baseline-aware fixture.
- v1.1 settles the design questions that were open in v1.0: what happens to carried findings, where patterns are assigned, and what the re-assessment pass reads and writes.

**Where the risk sits**
- **Scoring:** carried findings (FR-5). Two baseline forms, three rules and one flag for each kind and field.
- **Detection:** three items change the same joiner, part contracts and orchestrator file, so they can't run side by side.
- **Live behavior:** the re-assessment pass is a new kind of agent work, and only a live run shows whether it holds.

**Changes needed before `/aod.tasks`**
1. Separate the build order from the deferral order, and keep FR-12 to FR-16 together (C-1).
2. Say who fills the layer cells outside the finding rows (C-2).
3. Cover a baseline that has no architecture snapshot (C-3).

---

## 2. Estimate

**Unit.** An eng-day is an attention-day at the agent-orchestrated pace, from branch to merge, idle gaps excluded. The #373, #391 and #374 checks used the same unit.

### 2.1 Bands

| Band | Days | PR 1 merges | Conditions |
|---|---|---|---|
| **floor** | **4.0** | 1.65 | The plan rules everything in one pass, and M-1 to M-4 stand. Each CI cycle and live run passes first time. No fix wave. |
| **planning** | **6.5** | 2.55 | Full scope. One CI fix-forward for each PR. One priced fix wave and one re-run after Detection's live runs. |
| **ceiling** | **11.5** | 4.5 | Legacy baselines need extra detection logic. The verdict contract or the join order needs a second design. Two live rows need a second attempt. A maintainer point is overruled after work has started. |

### 2.2 Bottom-up effort (eng-days)

| # | Work package | PR | Central | Floor | Ceiling | Main driver |
|---|---|---|---|---|---|---|
| 1 | Plan stage: spec, plan, tasks, sign-offs, four ADR amendments | both | 0.80 | 0.50 | 1.20 | 25 FRs; verdict-file and layer-source contracts |
| 2 | Pre-state and control runs | both | 0.20 | 0.15 | 0.30 | controls must exist before the rubric lands |
| 3 | **N13**: FR-1, FR-2 | 1 | 0.35 | 0.25 | 0.60 | flag on every fresh finding, counted on its own line |
| 4 | **N17(c)**: FR-3, FR-4 | 1 | 0.40 | 0.30 | 0.70 | the router change is small; the peer path has the widest tests |
| 5 | **Carried findings**: FR-5 | 1 | 0.70 | 0.50 | 1.30 | two baseline forms, three rules, flag collisions, retired `unchecked` flags |
| 6 | **N17(b) and #414**: FR-6 to FR-8 | 1 | 1.00 | 0.70 | 1.60 | one resolver with stems and negation; the flow-based raise; scorer reference text |
| 7 | **N9 rubric**: FR-10 | 2 | 0.45 | 0.30 | 0.70 | the rubric, 14 small agent edits, the schema and a drift test |
| 8 | **N9 check**: FR-11 | 2 | 0.30 | 0.20 | 0.45 | one new warning code in `check-threat-model.py` |
| 9 | **N10 rule and candidates**: FR-12, FR-13 | 2 | 0.70 | 0.50 | 1.20 | snapshot comparison, structured facts, rename handling |
| 10 | **N10 pass**: FR-14 to FR-16 | 2 | 1.60 | 1.10 | 2.90 | planner step, input and verdict files, validator, UPDATED rows in the joiner, orchestrator text |
| 11 | **N11 rules**: FR-17, FR-18 | 2 | 0.80 | 0.60 | 1.30 | one importable module that replaces the tests' own copy |
| 12 | **N11 wiring**: FR-19 | 2 | 1.30 | 0.90 | 2.30 | layers after Phase 1, patterns and Section 4b in the joiner, changed item forms |
| 13 | **N11 `AGP-` rules**: FR-20 | 2 | 0.40 | 0.30 | 0.80 | IDs above the high-water mark; no duplicates across runs |
| 14 | Sweep and fixture oracle: FR-23 | both | 0.80 | 0.55 | 1.40 | the generator has its own clamp and candidate logic |
| 15 | Goldens and attribution: FR-24 | both | 0.70 | 0.50 | 1.30 | peer, bound and seeded-error cases; new variants beside the pinned base set |
| 16 | Docs, ADR texts, manifest, permissions | both | 0.55 | 0.40 | 0.90 | new commands in the orchestrator's allowed list and the isolated-operation guide |
| 17 | CI wiring, CI cycles, handoffs | both | 0.45 | 0.30 | 0.80 | about 40 minutes a push |
| 18 | Offline end-to-end runs | both | 0.30 | 0.20 | 0.50 | |
| 19 | Live runs | both | 1.10 | 0.70 | 2.00 | §5 |
| 20 | Fix wave after the live runs | 2 | 0.60 | 0.00 | 1.40 | priced up front, from #374's lesson |
| 21 | Checkpoints, code review, security scan | both | 0.60 | 0.40 | 1.00 | carried text goes into agent prompts |
| 22 | Deliver, twice: FR-25 | both | 0.50 | 0.35 | 0.75 | binding release notes, split across two releases |
| | **Effort** | | **14.60** | **9.70** | **25.40** | PR 1 about 5.15, PR 2 about 9.45 (central) |
| | **Duration** | | **6.5** | **4.0** | **11.5** | |

### 2.3 Duration by wave

| Step | Floor | Central | Ceiling |
|---|---|---|---|
| Plan | 0.40 | 0.65 | 1.00 |
| PR 1: W0 / W1 / W2 / W3 | 0.10 / 0.70 / 0.30 / 0.15 | 0.15 / 1.00 / 0.50 / 0.25 | 0.30 / 1.80 / 1.00 / 0.40 |
| **PR 1 merges** | **1.65** | **2.55** | **4.50** |
| Rebase onto `main` | 0.15 | 0.25 | 0.30 |
| PR 2: W1′ / W2′ / W3′ | 0.65 / 0.75 / 0.25 | 1.00 / 1.10 / 0.40 | 1.70 / 2.00 / 0.70 |
| PR 2: W4′ live / fix wave / W5′ | 0.40 / 0.00 / 0.15 | 0.60 / 0.40 / 0.20 | 1.20 / 0.80 / 0.30 |
| **PR 2 merges** | **4.0** | **6.5** | **11.5** |

### 2.4 Calibration

| Feature | Define-stage estimate (floor / planning / ceiling) | Actual | Duration ÷ effort |
|---|---|---|---|
| #373 | 2.5 / 4.5 / 7.0 | 4 active days (13 calendar days) | 0.48 |
| #391 | 2.0 / 4.0 / 7.5 | 5 calendar days | 0.65 |
| #374 | 6.5 / 9.5 / 17.5 | about 7.0 measured (30 calendar days) | about 0.29 on the define-stage effort of 24.1 |

**What #374 says about this estimate:**
- **It overpriced code and text.** PR 1 merged at 2.74 days against a planned 10.05. The whole feature took about 7.0 measured days against a tasks-stage plan of about 14.
- **It left live fallout unpriced.** Two unplanned fix waves followed the final live runs. This check prices one fix wave and one re-run.
- **It ran on two bases.** A trip-wire fired on the plan basis and had to be ruled away, because the measured basis was far lower. Here the measured basis governs from the start.

**How 6.5 was reached:**
- The plan-basis wave model (each wave is its longest lane × 1.25) gives about 8.5 days. I corrected it by about 0.77, between #374's 0.5 and #373's roughly 0.9.
- The resulting ratio is 0.45. At #391's ratio the central would be about 9.5 days, and at #374's about 4.2. Both fall inside the band.

**Why confidence isn't higher:** the ratios of the three precedents differ by more than a factor of two. Scoring has pinned arithmetic and dense tests. Detection depends on model behavior and on one long serial lane.

**Calendar.** Eng-days aren't dates. #374's seven measured days took thirty calendar days.

---

## 3. File ownership and the PR ruling (OQ-6)

### 3.1 Who edits what

| Surface | Scoring (FR-1 to FR-9) | Detection (FR-10 to FR-20) | Shared |
|---|---|---|---|
| `render-risk-scores.py`, `tachi_scoring_rules.py`, `tachi_scoring.py` | yes | imports the trust resolver only | no |
| `.claude/skills/tachi-risk-scoring/**`, `risk-scorer.md` and its adapter copy, `/tachi.risk-score` | yes | — | no |
| `schemas/risk-scoring.yaml`, `templates/tachi/output-schemas/risk-scores.{md,sarif}` | yes | — | no |
| `orchestrator.md`, `/tachi.threat-model`, the 14 threat agents | — | yes | no |
| `join-threats-md.py`, `check-threat-model.py`, `attack-chains.py`, the new rules module | — | yes | no |
| `maestro-*-shared.md`, `severity-bands-shared.md`, `dispatch-record-brief-shared.md`, `schemas/finding.yaml` | — | yes | no |
| **`tachi_parts.py`** | flag vocabulary, stage counts | item forms, inventory schema, input and verdict schemas | **yes** |
| **`tachi-stage.py`** | the planner's use of the partition | candidate step, layer command | **yes** |
| **`tachi_parsers.py`** | flow and zone readers, if extended | section readers, if extended | **possible** |
| **`baseline-correlation.md`** | one cell ("Score fresh with bounds") | the delta rule | **yes** |
| **`dispatch-rules.md`, `templates/…/threats.md`** | the "same issue" wording | layer and pattern steps | **yes** |
| **ADR-018, ADR-050** | bound, peers, flags | delta rule, SV-2b, the pass | **yes** |
| **`generate_large_arch_fixture.py` and its fixtures** | the scoring oracle | layers, patterns, seeded architecture changes | **yes** |
| **`test_contract_text_374.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_fixture_374.py`** | yes | yes | **yes** |
| **Both CI workflows, `INSTALL_MANIFEST.md`** | test wiring | test wiring, new files | **yes** |

- **Between the halves,** the core production files don't overlap. The shared files are support modules, contract text, tests and wiring, and the edits sit in different sections. The overlap is wider than the architect's review says, but one PR after the other handles it.
- **Inside Detection,** N10 and N11 collide in four files: `join-threats-md.py`, `tachi_parts.py`, `tachi-stage.py` and `orchestrator.md`. They need one owner, in sequence.

### 3.2 Ruling: two PRs, Scoring first

- **PR 1, Scoring:** FR-1 to FR-9. Covers SC-1, SC-2, SC-3, SC-8, SC-9 and SC-10.
- **PR 2, Detection:** FR-10 to FR-20. Covers SC-4 to SC-7.
- FR-21 to FR-25 apply to each PR for its own part.

**Reasons**
- **Risk isolation.** Scoring holds the defect that #488 rates high (N17(c)) and needs no orchestrator run. Detection's live risk shouldn't hold it back.
- **Attribution.** Scores move in one release, and labels and statuses in the next.
- **Dependency in one direction only.** N10's trust-level comparison uses the resolver from FR-6. Nothing in Scoring needs Detection.

**Cost:** about 0.4 day for a second CI cycle, review and deliver.

**Cut line:** PR 1's merge. PR 2's module work can start earlier on its own branch. Retarget PR 2 to `main` before PR 1's branch is deleted, because deleting the base branch closes a stacked PR. PR 1 says "Refs #488", and the last PR closes it.

### 3.3 Correction to the PRD's split order

The table in PRD §8 is right about value and FR-1 with FR-3. It isn't the build order, and one unit is missing:

1. **Build order in PR 2:** FR-10, then FR-17 to FR-20, then FR-12 to FR-16. FR-11 runs beside them. N11 changes the item forms and shrinks what the orchestrator writes, and N10's UPDATED rows then build on those forms. The reverse order writes the joiner twice.
2. **FR-12 to FR-16 are one unit.** The new delta rule without the pass would leave real changes UNCHANGED with nobody to re-rate them, which is worse than today.
3. **The useful cut changes with time.** Before PR 2's first build wave, deferring FR-17 to FR-20 saves most. After that wave they are largely built, and the cut that saves time is moving FR-12 to FR-16 to a third PR.

---

## 4. Lanes and waves

One writer for each file in each wave. Each lane works in its own worktree and commits only when it has finished.

| Wave | Lanes and owners | Central window (days) |
|---|---|---|
| **Plan** | `product-manager`, `architect`, `team-lead`: contracts, ADR amendments, M-1 to M-4 | 0.65 |
| **W0** | `devops`: pre-state in a scratch clone. `tester`: control runs | 0.15 |
| **W1** | `senior-backend-engineer` S1: rules and router (`tachi_scoring_rules.py`, `tachi_parts.py`, `tachi-stage.py`). S2: `render-risk-scores.py`. S3: references, schema, templates and sweep. D2: the layer and pattern module, new files only. `tester`: goldens and the fixture oracle, tests first | 1.00 |
| **W2** | `tester`: offline end-to-end run, then PR 1's live runs. `architect`, `code-reviewer`, `security-analyst`: checkpoint and review | 0.50 |
| **W3** | `product-manager`: release notes. `devops`: CI, merge, release check | 0.25 |
| **W1′** | D1: item forms, inventory schema, joiner (FR-19, FR-20). D2: finish the module and its drift tests. D3: rubric, 14 agent edits, calibration check. D4: candidate comparison as new code (FR-13). `tester`: seeded-change fixtures | 1.00 |
| **W2′** | D1: verdict contract, joiner's UPDATED rows and `orchestrator.md`. D4: planner step and validator, handed to D1 where they touch D1's files. D3: reference text and sweep. `devops`: manifest, permissions and CI | 1.10 |
| **W3′** | `tester`: offline end-to-end run. `architect`, `code-reviewer`, `security-analyst`: checkpoint | 0.40 |
| **W4′** | `tester`: live runs. `product-manager`: trip-wire rulings. Then the fix wave (0.40) | 0.60 + 0.40 |
| **W5′** | `product-manager`, `devops`, `architect`: release notes, ADR status, merge, follow-ups | 0.20 |

**Critical path:** plan → S2 (the renderer, after S1's interfaces) → PR 1 merge → D1 (joiner, then the pass and the orchestrator) → fixture threat-model run → fix wave and re-run → PR 2 merge.

**The bottleneck is D1.** It owns four files that both N10 and N11 change. Adding agents doesn't shorten it. Agree its contracts at the plan stage, so D2, D3 and D4 can work against them.

**Load:** the pacing lanes (S2, D1) sit at 80% of their wave on the plan basis. No lane is above that.

---

## 5. Live runs

| # | Run | Stage | PR | Runs | Proves |
|---|---|---|---|---|---|
| L0 | Control on the pre-change build, one public example | threat model | before PR 2 | 2 (a complete recorded v4.48.7 run can replace one) | RK-8, RK-9 |
| L1 | Fresh scorings of the committed `ascii-web-api` `threats.md` | risk score | 1 | 3 | FR-9, SC-3's live record |
| L2 | Baseline-aware scorings of the fixture | risk score | 1 | 3 | FR-9, SC-1, SC-9, PR 1's release candidate |
| L3 | `mermaid-agentic-app`, cross-category peers routed | risk score | 1 | 1 | SC-2, RK-4's cost |
| L4 | Controls stage on L2's output | controls | 1 | 1 | new flags are read downstream |
| L5 | After the rubric, same input as L0 | threat model | 2 | 2 | RK-8, SC-5's layer claim |
| L6 | Fixture with a baseline and seeded architecture changes | threat model, then risk score | 2 | 1 of each | SC-4(c), FR-16, SC-7, PR 2's release candidate |

- **Planned: 14 runs.** Five threat-model, eight risk-score and one controls run.
- **Contingent: 3.** A re-run of L6 after the fix wave (priced), and one retry for each PR.
- **The scarce ones are the threat-model runs.** #374's last fixture run took 31.7 minutes and about 815,000 output tokens. Its fixture risk-score run took under 3 minutes, before cross-category peers went to the scorer.
- **At most two attempts for each row.** After that, record the limit and file a follow-up.
- **No max-effort threat-model run,** and no claim there (#469).
- SC-4(a), SC-4(b), SC-5's code half, SC-6 and SC-10 are offline and need no model.

---

## 6. Trip-wires and the split valve

### 6.1 Trip-wires

All are read on the measured basis. A plan-basis figure is recorded only.

| ID | When | Trigger | Action |
|---|---|---|---|
| **TW-0** | `/aod.tasks` | calibrated projection above 7.5 days | the product manager asks the maintainer about V1 and V2 before any PR 2 wave starts |
| **TW-ADR** | before each PR's first build wave | a contract or a maintainer point for that PR isn't settled (M-1 for PR 1; M-2 to M-4 for PR 2) | that wave doesn't start on the affected files |
| **TW-ESC** | end of W1′ | a lane more than 50% over budget, or more than 4.0 days left | V3: FR-12 to FR-16 become a third PR |
| **TW-CTX** | L6 | peak context above 800,000 tokens, or any compaction | stop; back to the architect and the product manager. Lower the candidate cap first, then V3 |
| **TW-L** | any live row | a second failed attempt | no third attempt; record it and rule on the claim |

### 6.2 What may drop, in this order

| Step | When | Drops | Saves (duration) | Who decides |
|---|---|---|---|---|
| **V1** | at `/aod.tasks` | FR-11, the calibration check | almost nothing: it isn't on the critical path | the maintainer (D-3) |
| **V2** | before W1′ | FR-17 to FR-20 (N11), to their own issue | about 1.0 day | the maintainer (D-7) |
| **V3** | after W1′ | FR-12 to FR-16 (N10), to a third PR under #488 | about 1.0 day on PR 2; about 0.4 day added overall | product manager for the timing; the maintainer if it leaves #488 |

V2 and V3 are alternatives. Doing both would leave PR 2 with only the rubric and the check.

### 6.3 What may never drop

- FR-1 and FR-3 in the same release, with FR-5. New scores next to unexplained old ones is the defect itself.
- FR-6 to FR-8, including the warning for unmatched flow data.
- FR-10, once any re-rating ships.
- FR-14's floor inside the N10 unit: a candidate that wasn't re-assessed is named, never reported as plain UNCHANGED.
- FR-21 to FR-25, SC-9 and the release-candidate live run for each PR.

---

## 7. Dependencies and collisions

| Item | Interaction | Rule |
|---|---|---|
| **#364** (examples re-key, blocks the next minor) | It regenerates the examples that these rules re-score | It runs after the last #488 PR, as FR-24 says. The PRs ship as patches, so #364 doesn't block them |
| **#365** (PDF byte-identity reds) | Six known failures outside the gated list. Local test runs rewrite tracked PNGs | No test run in a working checkout. Use scratch clones, and stage explicit paths |
| **#396** (open draft PR) | Shares `output-schemas.md`, `sarif-specification.md`, `/tachi.threat-model`, `templates/…/threats.md`, `generate-threats-sarif.py`, `INSTALL_MANIFEST.md`, `CLAUDE_PERMISSIONS.md` and `tachi-pytest.yml`, almost all with PR 2 | It already waits for #364, so it merges `main` in after #488 |
| **#424** | FR-3 covers the cross-category part of P3, and FR-7 covers P2's direct flows | Comment at delivery. It stays open |
| **#469** (max-effort context limit) | Same files as D1. FR-19 takes layer and pattern cells out of the orchestrator's output, which helps it; the pass adds context back | #488 first. If TW-CTX fires, #469's first step (Section 7 by reference, about 0.5 day there) is a candidate cure, and the product manager rules |
| **Gated pytest matrix** | The last 30 green runs took 24 to 46 minutes, with a median of 39. Path filters see the whole PR diff, so every push to either PR runs it | One push for each wave gate. Plan for 4 to 5 pushes in PR 1 and 6 to 8 in PR 2 |
| **Reference check lines** | A batch whose reference files don't match is refused. PR 1 edits `trust-zones.md`, `cvss-vectors.md`, `reachability-analysis.md` and possibly `part-file-contract-shared.md`. PR 2 edits `maestro-agentic-patterns-shared.md` and possibly the part contract | One writer for each file. Recompute the line in the same commit, and after any merge conflict |
| **Init-baseline targets** | `docs/architecture/01_system_design/README.md` describes the ±1.0 bound in three places and is mirrored in the init-baseline tree. `docs/INSTITUTIONAL_KNOWLEDGE.md` is mirrored too | Regenerate the mirror in the same commit as the edit |
| **Fixture digests** | The base set and #374's variants are pinned by digest | Add new variants beside them. Move pinned bytes only where a decision changes them, with attribution |

---

## 8. Concerns

Full PRD wording for each is in the team-lead's review record.

| ID | Severity | Concern | Resolves in |
|---|---|---|---|
| **C-1** | HIGH | The PRD's split order reads as a build order. It puts N10 before N11, though both rewrite the same joiner and item forms, and it doesn't say that FR-12 to FR-16 are one unit | PRD §8 |
| **C-2** | MEDIUM | FR-19 says the orchestrator authors no layer cell, but it still writes the layer in the components table and the counts of the Risk by MAESTRO Layer table | PRD; plan |
| **C-3** | MEDIUM | FR-13 doesn't cover a baseline with no architecture snapshot. The large fixture's baseline has none, so SC-4 can't be shown on it as it stands | PRD; fixture |
| **C-4** | MEDIUM | M-1 to M-4 have no deadline. A late overrule reopens finished work | PRD §2 |
| **C-5** | MEDIUM | No risk covers defects that only the last live run finds, which is what overran #374 | PRD §9 |
| **C-6** | MEDIUM | FR-15 doesn't say who turns a verdict into an UPDATED row, or what bounds a hung agent | PRD |
| **C-7** | MEDIUM | The order with #396 isn't stated | PRD §7 |
| **C-8** | MEDIUM | The Definition of Done and FR-25 assume one release | PRD §4, §11 |
| **C-9** | LOW | FR-11 leaves out two agreed details: `AGP-` findings are excluded, and whether the warning changes the run's status | PRD |
| **C-10** | LOW | §7 doesn't mention the init-baseline mirror, the push budget or a re-install for each release | PRD |

---

## 9. Recommendations

1. Fold C-1 to C-10 into the PRD. None reopens a decision.
2. Get the maintainer's answer on M-1 before PR 1's build, and on M-2 to M-4 before PR 2's.
3. Record the L0 control before any rubric text lands.
4. Write the contracts for item forms, the layer source and the verdict file at the plan stage. They decide how long D1 takes.
5. Read the before-and-after ratings as descriptive. Two runs a side can't show that the rubric changed anything, given the spread the PRD already reports.
