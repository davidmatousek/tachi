---
artifact: feasibility-check
feature_id: 502
owner: team-lead
date: 2026-12-27
prd_number: 502
status: draft
estimate:
  planning_days: 1.5
  floor_days: 1.0
  ceiling_days: 3.0
---

# Team-Lead Feasibility Check: Feature 502, No New Finding Is Filed Under an Old One

**STATUS: APPROVED_WITH_CONCERNS**

- **Verdict:** FEASIBLE WITH MODIFICATIONS. The changes are to PRD wording, not to the design.
- **Estimate:** planning **1.5** · floor **1.0** · ceiling **3.0** eng-days, branch to merge and close-out. Bottom-up effort is 2.21 / 1.39 / 4.20. The numbers didn't move for v1.1.
- **Confidence:** MEDIUM-HIGH for the code, MEDIUM for the live runs.
- **PRs:** one, titled `fix(502): …`. The repeats follow-up (NG-2) is a second PR with its own estimate.
- **The hold:** workable if the *merge* waits for NG-2, not if only the *release* does (§9).
- **Scope reviewed:** PRD-502 v1.1 and the architect's ruling, against `main` at `3fb2b1b6` (v4.48.9).
- **Vetoes:** neither is exercised.
- **Concerns:** 4 open (1 HIGH, 1 MEDIUM, 2 LOW), in §9, each with proposed PRD wording. The eight on v1.0 are closed.

---

## 1. Verdict

**Why it is feasible**
- The design removes a decision from the model and adds no new stage, agent, schema or shipped file.
- The parts exist. `plan --stage threats-md` already loads the run's pinned files, `check-threat-model.py` already holds the joined text and each finding's status, and the note channel shipped with #488.
- No large-architecture live run is needed (architect). The checks add nothing to the orchestrator's context, and the extra rows add up to about 28,000 tokens on the example. The large runs already filed nothing under carried findings.

**Where the risk sits**
- **Test work, not production code.** The `threats-md` planning tests and fixtures have no ID map today, and every one that plans will need one. 12 of the 61 entries in the two large fixture maps are matches or merges, which are now refused.
- **Live behavior.** Only a live run shows that the model stops matching and merging, and that the repair works.
- **The maintainer's points.** M-1 to M-4 change what the lead issue asked for. A different answer discards most of the build.

---

## 2. Estimate

**Unit.** An eng-day is an attention-day at the agent-orchestrated pace, from branch to merge, idle gaps excluded. It is the unit of the #374 and #488 checks. #488's records count about 7.1 hours to a day.

### 2.1 Bands

| Band | Days | Conditions |
|---|---|---|
| **floor** | **1.0** | Every review, CI cycle and live run passes first time. No fix wave |
| **planning** | **1.5** | Full scope. One priced fix wave, with a re-run after it |
| **ceiling** | **3.0** | The repair needs a second design, or the model keeps matching after the text is corrected. Two live runs need a second attempt. The fixture work doubles |

### 2.2 Bottom-up effort (eng-days)

| # | Work item | Central | Floor | Ceiling | Main driver |
|---|---|---|---|---|---|
| 1 | Plan stage: spec, plan, tasks, sign-offs, the ADR-018 and ADR-050 amendments | 0.30 | 0.20 | 0.50 | review rounds; six places in ADR-050 |
| 2 | Pre-state, branch and draft PR | 0.05 | 0.05 | 0.10 | |
| 3 | The map check in `plan` (FR-4, FR-5), and `location_key` out of `baseline-index` (FR-3) | 0.20 | 0.12 | 0.35 | four exact rules, both modes, exit 3 with a JSON refusal |
| 4 | The same rules after the join (FR-6) | 0.10 | 0.07 | 0.20 | shared with item 3; the similarity note is gone |
| 5 | The unchanged-architecture note (FR-9) | 0.05 | 0.03 | 0.10 | one note code, three states |
| 6 | Instruction texts (FR-1, FR-2, FR-7, FR-10) | 0.15 | 0.10 | 0.30 | matches, merges and the similarity step leave five files that must agree |
| 6a | The definition of NEW (FR-8) | 0.04 | 0.03 | 0.08 | two scripts, two templates, one schema file, two tests that pin it |
| 7 | Tests and fixtures | 0.30 | 0.20 | 0.60 | ID maps for the planning fixtures; the `forms` and `truncation` scenarios; the contract-text pins |
| 8 | System design page with its mirror; CI wiring | 0.05 | 0.03 | 0.10 | same commit |
| 9 | Offline gates and CI cycles | 0.15 | 0.10 | 0.30 | about 42 minutes a push |
| 10 | Architect checkpoint, code review, security review | 0.12 | 0.08 | 0.22 | no comparison over model-written text any more |
| 11 | Live runs and their reading | 0.30 | 0.23 | 0.50 | §6; SC-2b reads about 130 replies against their rows |
| 12 | Fix wave and re-run | 0.20 | 0.00 | 0.55 | priced up front (Entry 28) |
| 13 | Release notes, merge, release check, closure, follow-ups | 0.20 | 0.15 | 0.30 | FR-13; #502's criterion and #475's closing comment; #503's evidence |
| | **Effort** | **2.21** | **1.39** | **4.20** | |

### 2.3 Duration by wave

| Wave | Floor | Central | Ceiling |
|---|---|---|---|
| Plan | 0.20 | 0.30 | 0.50 |
| W0: pre-state, branch | 0.05 | 0.05 | 0.10 |
| W1: build | 0.20 | 0.35 | 0.65 |
| W2: gates, reviews, first CI | 0.10 | 0.15 | 0.35 |
| W3: live runs and reading | 0.25 | 0.25 | 0.50 |
| W4: fix wave and re-run | 0.00 | 0.20 | 0.55 |
| W5: merge, release, closure | 0.20 | 0.20 | 0.35 |
| **Total** | **1.0** | **1.5** | **3.0** |

### 2.4 Calibration

| Feature | Define-stage estimate (floor / planning / ceiling) | Actual |
|---|---|---|
| #374 | 6.5 / 9.5 / 17.5 | about 7.0 measured, 30 calendar days |
| #488 | 4.0 / 6.5 / 11.5 | 5 calendar days. The plan stage and PR 1 measured 1.0 against 3.8 planned. PR 2's attention-days weren't recorded |

- **Both checks overpriced code and text.** #488's build lanes ran 4 to 52 minutes each, against 0.2 to 1.4 planned effort-days. Its commit times suggest 1.7 to 2.3 active days in all, which is my reading and a lower bound. So items 3 to 8 are priced at the measured pace here, not at #488's define-stage pace.
- **Fixed costs don't shrink with scope.** Plan reviews, CI, live runs and closure are about 60% of the effort. That is why this feature isn't a tenth of #488.
- **The ratio of duration to effort is 0.68,** against 0.45 in #488's check, because the work is mostly one chain.
- **Late live findings are the pattern.** #374 needed two unplanned fix waves, and #488's PR 2 needed one after its live runs. This check prices one.

The wait for NG-2 isn't in these numbers. Eng-days aren't dates.

---

## 3. One PR

**Ruling: one PR** for FR-1 to FR-13.
- FR-1 to FR-6 can't be separated. Correcting the text without the check trusts the model, and the check without the text makes every baseline run start with a refusal.
- FR-7 to FR-9 edit the same scripts and paragraphs. A second PR for them would add a CI cycle and a review to save about 0.1 days.
- NG-2 stays separate, as the PM rules. It is new agent work with its own measurement, and it could miss its target.
- The PR closes #502 and #475. In #488, release-please turned "Refs" in the squash body into "closes". So name #503 and #364 without a closing or "Refs" keyword, and check after the release that both are still open.

---

## 4. Build order and lanes

One writer for each file. Each lane has its own worktree, and nobody commits while another agent is writing in the same tree.

| Wave | Lane and owner | Work |
|---|---|---|
| **Plan** | `product-manager`, `architect`, `team-lead` | Spec, plan and tasks. The ADR amendments, and the contract for the map check: rules, refusal JSON, exit code, note code |
| **W0** | `devops` | Pre-state in a scratch clone, branch, draft PR |
| **W1** | A: `senior-backend-engineer` | `tachi_parts.py` first (the four rules and the note code, which B needs), then `tachi-stage.py` and their tests |
| | B: `senior-backend-engineer` | `check-threat-model.py` and its tests (FR-6, FR-9). Then the definition of NEW in both scripts, both templates and the schema file (FR-8) |
| | C: `senior-backend-engineer` | `orchestrator.md`, `baseline-correlation.md`, `SKILL.md`, `dispatch-record-brief-shared.md`, `tachi.threat-model.md`, the system design page with its mirror, and the contract-text tests |
| | F: `tester` | The fixture generator, the ID maps, `test_fixture_374.py`. It starts first, because lane A's planning tests need the maps |
| **W2** | `tester`; `architect`, `code-reviewer`, `security-analyst` in parallel | Integration, offline gates, one push, reviews |
| **W3** | `tester`; a second `tester` that saw no hypothesis reads for SC-2b; `product-manager` rules on what is found | Live runs on the pushed commit (§6) |
| **W4** | `senior-backend-engineer`, `tester` | Fix wave, one push, re-run of what it affects |
| **W5** | `product-manager`, `devops`, `architect` | Release notes. After the wait for NG-2: merge, release check, ADR status, closure, follow-ups |

- **Critical path:** plan → F's maps and A's rules → integration → live run 1 → live run 2 → fix wave → merge.
- **In parallel:** the four W1 lanes, the three reviews, and live runs 1, 3 and 4. CI can run beside the first live runs.
- **Load:** the longest W1 lane is A, at about 0.27 of a 0.35-day window. No lane is above 80%.
- **Lane C can't be split.** The five files teach one rule, and #502 came from three texts that taught it differently.

---

## 5. Dependencies and collisions

| Item | Interaction | Rule |
|---|---|---|
| **M-1 to M-4** | They replace the lead issue's acceptance criterion | Confirmed before W1 (PRD §8) |
| **NG-2** (linking repeats) | Released together with this patch | This PR waits, ready and unmerged, until NG-2's is ready (R-1) |
| **#364** (re-key the examples) | Blocks the next minor release | The title is `fix(502):` from the draft PR on. Don't edit `examples/` |
| **#503** (wave watch) | Edits the same `orchestrator.md` | Not in parallel. It starts from `main` after this merge, so it waits for NG-2 as well |
| **#396** (open draft PR) | Shares `tachi.threat-model.md` and the gated test workflow | It already waits for #364, and merges `main` in afterwards |
| **#365** | Local test runs rewrite tracked images | Tests run only in scratch clones |
| **CI** | The last 13 green runs of the gated matrix took 31 to 53 minutes, with a median of 42. Every push runs it | Three pushes planned: W0, W2 and W4, and one more if `main` moves during the hold |
| **`f374-offline`'s 10-minute limit** | It hit the limit once on `main` after #488, on a slow runner, and passed on a re-run | Re-run once before looking for a cause |
| **Init-baseline mirror** | The system design page is mirrored in the test tree | Regenerate it in the same commit |
| **Fix train, step 6** | The clean re-run waits for the joint release | See §9 for the escape |

---

## 6. Live runs

Each run takes about 12 to 15 minutes.

| # | Run | Needs | Shows |
|---|---|---|---|
| R1 | The reproduction's input: `examples/agentic-app` with its shipped report as the baseline | the release candidate | SC-1, SC-2a, SC-2b, FR-9 |
| R2 | A second generation, with R1's output as its baseline | R1 | SC-4 |
| R3 | A forced repair: v4.48.9's matching text with the new scripts, in a throwaway install | the release candidate | SC-5 |
| R4 | The same architecture without a baseline | the release candidate | SC-3's valid map, live: a first run needs no repair |

- **Elapsed:** about 30 minutes, with R1, R3 and R4 side by side and R2 after R1. Reading takes about an hour and a half more, with SC-2b. R3 may run longer than the others: on this input the old text matched 24 findings in one run and 81 in the next, and the repair writes a row for each.
- **Contingent:** after the fix wave, the runs that the fix affects. At most two attempts for each row.
- **Settings.** Set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`. Without it, `claude -p` stops background agents after 10 minutes, which cost one reproduction run its `threats.md`. Set both `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium`, because the flag alone doesn't reach the agents. Record the Claude Code version.
- **A run counts only when its `threats.md` was joined and its record is closed.**
- **Record each refused map.** R1 and R2 should need no repair. SC-1 can read 0 because code refused the map, which is a pass, but it also means that the text still teaches the match.

---

## 7. Trip-wires

All are read on the measured basis.

| ID | When | Trigger | Action |
|---|---|---|---|
| **TW-M** | before W1 | one of M-1 to M-4 isn't confirmed | W1 doesn't start |
| **TW-0** | `/aod.tasks` | the projection is above 2.0 days | the product manager rules before W1 |
| **TW-ESC** | end of W1 | a lane more than 50% over, or more than 1.1 days left | take V1, and the product manager rules on the rest |
| **TW-REPAIR** | R1, R2, R4 | any needs a repair that wasn't forced | one text fix. If a repair is needed again, back to the architect |
| **TW-READ** | SC-2b | a row no longer states its agent's threat | the product manager rules: fixed here only if this patch's text caused it (R-2) |
| **TW-HOLD** | this PR is ready | NG-2 has missed its measure, its estimate is above 3 eng-days, or 7 calendar days have passed | the maintainer decides whether to merge this patch alone |
| **TW-L** | any live row | a second failed attempt | no third attempt. Record it and rule on the claim |
| **TW-CI** | any push | a red run with no clear cause | `debugger` finds the cause before the next push |

---

## 8. What to cut first

| Step | Drops | Saves | Cost | Who decides |
|---|---|---|---|---|
| **V1** | FR-9, the unchanged-architecture note | about 0.05 | the printed definition of NEW and the release notes carry the explanation | product manager |

There is no second step. The similarity note was the only cut of any size, and v1.1 has taken it. If the work runs long, the answer is more time.

**Never cut:** FR-1 to FR-6, FR-8, FR-10, FR-13, SC-2a, and R1 to R4. Without R3 the repair would ship untested, because the corrected text should never trigger it.

---

## 9. Re-check for v1.1

### The estimate doesn't move

- **Out:** the similarity note, its comparison and its tests (about 0.13 effort).
- **In:** the exact fourth rule and the JSON refusal, no merges, the definition of NEW, and SC-2b's reading (about 0.17 effort).
- W1 gets shorter by 0.05 and W3 longer by 0.05. R4 was already priced. So the PRD's sentence that the estimate is "slightly high" no longer holds (R-3).

### Is the hold workable?

**Yes, if the merge waits. No, if this patch merges and only the release waits.**

| | Merge now, hold the release (v1.1) | Hold the merge (recommended) |
|---|---|---|
| **Who gets the unlinked repeats early** | Everyone who installs the documented way. The README and the developer guide clone `main`, update with `git pull` and run `install.sh` without a version. They would also get no release notes, so FR-13 would reach them late | Nobody |
| **Other fixes meanwhile** | Each waits, or releasing it releases this patch too. release-please keeps one release PR for everything on `main` | Each releases on its own |
| **If NG-2 misses** | The patch is already on `main`. Not shipping it means a revert | The maintainer merges it alone or not at all |
| **Cost** | None for this PR | `main` may move. The branch takes `main` in and pushes once more, and repeats the live runs that a changed shipped file affects |
| **#503** | Starts after this merge, but its release waits | Starts after both merges |

- **#486 isn't a precedent for a long hold.** That release PR stayed open for 72 minutes, while a second fix merged into it. The longest of the last three was about 10 hours. NG-2 can take 3 eng-days, and eng-days leave out idle time: #374 had an idle gap of 8.8 days.
- **What does carry over from #486** is the end of the plan: merge this patch, merge NG-2, then merge the one release PR.
- **My v1.0 wording,** that the follow-up doesn't hold this patch, meant its build. That stands: the build, the reviews and the live runs go ahead. The PM's aim, that users never get the longer list without links, is what makes the merge wait.
- **Learn early whether NG-2 works.** Its measurement uses the pairs already judged in B1, B2 and C, and needs none of this patch's code. Run it beside W1 to W3, so the answer may arrive before this PR is ready.
- **Calendar.** To the joint release: 1.5 eng-days here plus up to 3 for NG-2, and any idle time. The clean re-run waits for all of it.

### Concerns on v1.0

| ID | State |
|---|---|
| C-1, C-2, C-3, C-4, C-7, C-8 | Closed: folded in |
| C-5 | Closed: merges are refused |
| C-6 | Closed: the comparison is gone |

### Open concerns

#### R-1 (HIGH): holding only the release doesn't hold the change

**PRD §10, OQ-6**, replace the ruling with:

> Yes, as a separate PR, and the two are released together (PM). This patch is built, reviewed and live-tested without waiting, and its PR then stays ready and unmerged. The README's install takes `main`, so a merge would reach users before the release. When the follow-up is ready, this patch merges, the follow-up merges next, and one release holds both. The follow-up's measurement (NG-2) starts beside this patch's build. If it misses its measure, its estimate exceeds 3 eng-days, or 7 calendar days pass after this PR is ready, the maintainer decides whether to merge this patch alone and whether the re-run goes ahead

**PRD §7, Order**, replace with:

> - **Order.** This PR is finished and waits unmerged. When NG-2's follow-up is ready, both merge back to back, then one release holds both, then the clean re-run (M-3, OQ-6). Other fixes can merge and release meanwhile. Before it merges, this branch takes `main` in, and repeats the live runs that a changed shipped file affects. #503 edits the same orchestrator file, so it starts after both merges. #396 merges `main` in afterwards.

**PRD §2, M-3**, replace "**the release waits for the follow-up that links repeats** (NG-2)" with:

> **the merge and the release wait for the follow-up that links repeats** (NG-2)

and replace "(a) Release this patch alone:" with:

> (a) Merge and release this patch alone:

#### R-2 (MEDIUM): SC-2b's target tests something that the patch doesn't change

NG-6 puts the rewording of kept findings out of scope, but SC-2b sets a target of 0 for it. One old rewording would then look like a failure of this patch and use up the fix wave. **PRD §5, SC-2b**, replace the target with:

> n/a → recorded, with the rows that lost a detail. A row that no longer states its agent's threat goes to the product manager before the merge. It is fixed here if this patch's text caused it, and otherwise in NG-6's follow-up

#### R-3 (LOW): section 8's note on the estimate is out of date

Replace PRD §8 with §10 below.

#### R-4 (LOW): not every refusal has a dispatch and a position

A missing or invalid map has neither, and nor does an ID that breaks the fourth rule. **PRD FR-5**, replace "Stdout is one JSON object that lists every refused entry: its dispatch, position, value and rule." with:

> Stdout is one JSON object that lists every problem: its rule and value, and its dispatch and position when it has them. A missing or invalid map is one problem of its own.

---

## 10. Text for PRD section 8

> **Planning 1.5 eng-days (floor 1.0, ceiling 3.0),** in attention-days from branch to merge and close-out, idle gaps excluded. One PR. NG-2's follow-up and the wait for it aren't included. With the follow-up at its limit of 3 eng-days, the joint release is about 4.5 eng-days away.
>
> | Wave | Work | Days |
> |---|---|---|
> | Plan | Spec, plan, tasks, ADR amendments | 0.30 |
> | W0 | Pre-state, branch, draft PR | 0.05 |
> | W1 | The map check, the check after the join, the texts, the fixtures | 0.35 |
> | W2 | Offline gates, reviews, CI | 0.15 |
> | W3 | Four live runs and their reading | 0.25 |
> | W4 | One fix wave and re-run | 0.20 |
> | W5 | Release notes, then the merge, release and closure once NG-2 is ready | 0.20 |
>
> M-1 to M-4 are confirmed before the first build wave starts. If it runs long, FR-9's note goes first, and nothing else of any size can go. FR-1 to FR-6 are never cut. The trip-wires are in the [feasibility check](../../../specs/502-baseline-match-by-code/feasibility-check.md).
