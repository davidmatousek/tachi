---
artifact: feasibility-check
feature_id: 503
owner: team-lead
date: 2026-12-29
prd_number: 503
status: draft
estimate:
  planning_days: 0.96
  floor_days: 0.52
  ceiling_days: 2.00
---

# Team-Lead Feasibility Check: PRD-503 v1.1, A Stuck Threat Agent Can't Hold a Run

**STATUS: APPROVED_WITH_CONCERNS** · 2026-12-29 · `main` at `c909611a`

> **Round 2.** PRD v1.1 closes all 11 findings of round 1 (section 7). FR-10, FR-11, SC-7 and the second terminal run add work, so planning moves from 0.75 to 0.96 eng-days and the ceiling from 1.60 to 2.00. Merge-ready moves from Mon 2027-01-04 to Tue 2027-01-05. M-5's limits stay. There are 7 new findings: 3 MEDIUM and 4 LOW, all wording. This file replaces round 1 and stands alone.
>
> **After round 2.** SC-7 now asks for a large ordinary run that completes (PM-18), so O2 is the large fixture at default effort. The estimate and the dates don't move. TL-14 gains a line for O2, and TL-18 (LOW) is new.

**Estimate, branch to merge-ready: floor 0.52 · planning 0.96 · ceiling 2.00 eng-days**

- **Verdict:** FEASIBLE. One PR, `fix(503): …`.
- **Confidence:** HIGH for the code. MEDIUM for the live behavior, because a model has to keep to a new waiting loop, and every ordinary `claude -p` run changes with it.
- **Live runs:** eight, after three probes. PRD v1.1 needs seven. The eighth closes TL-13 and adds no waiting time.
- **Vetoes:** neither is used.

---

## 1. Estimate

**Unit.** An eng-day is 426 minutes of agent time on the critical path, from branch to merge-ready. Waiting for a live run counts, and idle gaps don't. That is the unit of the #502 and #511 checks. The define stage, the merge, the release and the closure aren't in it.

| Wave | Work | Floor | Planning | Ceiling | Round 1 |
|---|---|---|---|---|---|
| Plan | spec, plan, tasks, sign-offs, the ADR-050 D6 amendment, probes PB-1 to PB-3 | 60 | 85 | 130 | 65 |
| W0 | branch, draft PR, pre-state gates, stand-ins started | 5 | 10 | 20 | 10 |
| W1 | `watch` with its start file, the orchestrator's wait, the main session's two rules, FR-8's documents, tests | 40 | 60 | 120 | 45 |
| W2 | integration, offline gates, three reviews and their fixes, one push | 25 | 40 | 75 | 35 |
| W3 | eight live runs and their reading | 80 | 120 | 230 | 90 |
| W4 | one fix wave, gates, the runs it affects again | 0 | 70 | 230 | 55 |
| W5 | release notes, ready record | 10 | 25 | 45 | 20 |
| **Minutes** | | **220** | **410** | **850** | 320 |
| **Eng-days** | | **0.52** | **0.96** | **2.00** | 0.75 |

In eng-days, the planning column is 0.20, 0.02, 0.14, 0.09, 0.28, 0.16 and 0.06. These add up to 0.95 because of rounding.

- **Floor:** the first text works, and every review, gate and live run passes the first time.
- **Planning:** full scope, with one fix wave and one set of repeated runs.
- **Ceiling:** the wait needs a second design, or the live set has to be repeated twice.

**What moved since round 1**
- **Plan, +20:** a third probe (the design in a terminal), and two rules for the main session.
- **W1, +15:** `/tachi.threat-model`, the start file with its guards, and a longer document list.
- **W3, +30:** five more runs. They run side by side, so most of the increase is the large run, which now has a re-assessment pass, and the reading.
- **W4, +15:** a repair to the wait's text means repeating the ordinary runs too (TL-14).
- **O2 on the large fixture, 0:** it runs beside R3, which is longer. When it is repeated in W4, it runs beside R1, which is about as long. The same script reads every run.

**Calibration**

| Feature | Define (floor / planning / ceiling) | Tasks stage | Actual |
|---|---|---|---|
| #502 | 1.0 / 1.5 / 3.0 | 1.65 | 2 calendar days; attention not recorded |
| #511 | 1.25 / 2.1 / 3.7 | 0.70 | about 0.49 (208 minutes: 60 plan, 148 build) |

- #511's define figure was about four times its actual, so each wave here is priced from #511's minutes and not from its define-stage prices.
- The build is smaller than #511's: no new stage, agent, schema or renderer, and no spike.
- The live session is much larger. #511's W3 took 36 minutes for two or three short runs. Here W3 and W4 are 190 of the 325 minutes outside the plan stage.

---

## 2. Live runs

**Probes, in the plan stage.** They cost little and run by themselves.

| Probe | Question | Time |
|---|---|---|
| PB-1 | OQ-4: with an agent that never returns and the limit at its default, when does the `claude -p` process exit, with what code and what printed result? And does an orchestrator that is waited for inside the call outlive the 10-minute limit? | about 15 min |
| PB-2 | Does the new stand-in stay blocked for 60 minutes on the current version (TL-15)? | 60 min, unattended |
| PB-3 | Does the sliced wait work in a terminal, and is a slice moved to the background when an agent reports (RK-5)? | about 10 min |

**The runs.** `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` stays unset in all of them.

| # | Run | Proves | Elapsed |
|---|---|---|---|
| R1 | `claude -p`, `arch-change` fixture, both deadlines at 300 s, stuck agents in all three kinds of wave | SC-1, SC-4, SC-5 | about 45 min |
| R2 | Terminal, `ascii-web-api`, 300 s, one agent stuck on every attempt | SC-2 (first half), SC-4 | about 20 min |
| R2b | R2's input in `claude -p` | the failed half of US-1's third scenario (TL-13), SC-4 | about 30 min |
| R3 | `claude -p`, large fixture with its baseline and one changed component, shipped deadlines, maximum effort; stopped when the waves are over | SC-3, SC-6, SC-4, and FR-10 over a long wait | about 55 min |
| R4 | Terminal, `ascii-web-api`, no stuck agent, through trees and report | SC-2 (second half), SC-4 | about 15 min |
| O1 | `claude -p`, `agentic-app` with its shipped baseline | SC-7 (a second run longer than 10 minutes), SC-4 | 12 to 19 min |
| O2 | `claude -p`, R3's input (large fixture, its baseline, one changed component), default effort, through the report | SC-7 (the large run, and longer than 10 minutes), SC-4, SC-5, SC-6 at default effort | about 40 min |
| O3 | `claude -p`, `arch-change`, no stuck agent | SC-7, SC-4, SC-5 | about 14 min |

**Which runs serve two metrics**
- **Every run serves SC-4.** It needs no run of its own.
- **SC-5 comes free from every run with a re-assessment pass:** R1, R3, O2 and O3. In R1 one of the eight routes is planted, so O3 is the one that shows all eight.
- **SC-6 comes from R3,** the run with the long waits. O2 adds the same figures at default effort, which is what most adopters use and what #515's plan needs.
- **O2 is both of SC-7's special runs:** the large one, and the one whose orchestrator needs more than 10 minutes (30.8 minutes in #374).
- **O1 also serves FR-10:** its orchestrator normally needs more than 10 minutes too. If O2 fails for a reason of its own, O1 still shows that.
- **O2 and R3 share one scratch input,** so only the effort differs.
- **O3 is also R1's control:** same input, no plants.

**Which can't be merged**
- **R2 and R4:** one must fail, and the other must reach the report.
- **R1 and SC-7:** SC-7 excludes planted agents and lowered deadlines.
- **R3 and O2:** R3 has the long waits but doesn't finish (#469). O2 finishes, but its waves are short (71 s in #374).
- **R4 and SC-7:** R4 is in a terminal.

**What O2 no longer covers.** It replaces a run without a baseline. R2, R2b and R4 have none either, but R2 and R2b fail in Phase 2, so R4 is the only one that completes, and it runs in a terminal. I accept that. A run without a baseline uses the same Phase 2 wait and skips the re-assessment pass, so O1 to O3 cover more than it would.

**Order**
1. R1, O1 and O3 start together.
2. O2 and R3 start when R1's first wave has been timed out correctly and O1 and O3 are through Phase 2 with no early report, after about 10 minutes. They cost the most, about 2 and 3 points of the weekly limit in #374, so they shouldn't run on a text that is about to change.
3. R2, R2b and R4 start as O1 and O3 finish.

That is about 70 minutes of elapsed time, with reading beside it and after it. R3 sets that length, and O2 ends before it. Earlier runs of the small systems cost $5 to $14 each.

**R1's plants (OQ-3).** On 2026-12-23 this fixture produced all three kinds of wave in one run (#488, L6): 9 planned agents, 8 re-assessment agents and 9 coverage-gap agents.

| Wave | Stand-in | Hangs when | Released |
|---|---|---|---|
| Phase 2 | `tachi-spoofing` | its brief has two or more targets, so the retries clear it | never |
| Re-assessment | `tachi-tampering` | its prompt names the re-assessment input, on both attempts. The run still goes on | after the orchestrator's reply |
| Coverage gap | `tachi-denial-of-service` | its brief has exactly one target. In Phase 2 it returns nothing for Batch Archiver, so the gate finds a gap | never |

- **Use a different agent for each.** A Phase 2 timeout splits a brief into one-target briefs, which would set off the coverage-gap plant early.
- **A script does the release.** It has to come after the orchestrator's reply and before the process exits, which PB-1 times.
- **The model judges the coverage gate.** If no gap wave starts, R1 still counts for the other two kinds, and the gap gets a run of its own.
- **At most four agents are stuck at once,** so the 16-agent limit holds.

**R3's change** is one component's line in the scratch copy of the architecture. The committed fixture isn't touched.

---

## 3. Waves and owners

One writer for each file, each lane in its own worktree, and nobody commits while another agent writes in the same tree.

| Wave | Owner | Work |
|---|---|---|
| Plan | `product-manager`, `architect`, `team-lead`; `tester` for the probes | The start file's contract, the slice, D6 |
| W0 | `devops` | Branch `503-…`, draft PR titled `fix(503): …`, pre-state gates in scratch clones |
| W1 | A: `senior-backend-engineer` | `tachi-stage.py`, `tachi_parts.py` (the new file must be a declared run file, or `close` reports it), `test_tachi_stage.py`, `test_reassessment_pass.py` |
| | B: `senior-backend-engineer` | `orchestrator.md`, `tachi.threat-model.md`, the shared and coverage references, both contract-text tests |
| | C: `architect` | ADR-050, the contracts of #374 and #488, the guide, the system design page with its mirror |
| | F: `tester` | Stand-ins, release script, scratch projects, and the reader that times each wave and counts its calls |
| W2 | `tester`; `architect`, `code-reviewer`, `security-analyst` in parallel | Gates, reviews, fixes, one push |
| W3 | `tester`; `product-manager` rules | Section 2 |
| W4 | the lane that owns the file; `tester` | Fix wave |
| W5 | `product-manager`, `devops` | Release notes, ready record |

- **Critical path:** PB-1 → plan → lane A's command form → lane B's text → R1's first wave → R3 → fix wave → ready.
- **Load:** the longest lane is B, at about 45 of W1's 60 minutes (75%). Lane C takes the documents, so B stays under 80%.
- **Pins to watch:** two tests require that the word "foreground" doesn't appear in the scoring and controls commands. One test expects `run_in_background` once in `orchestrator.md`, on the watch, and has to turn over.

---

## 4. Milestones

| Date | Milestone |
|---|---|
| Wed 2026-12-30 | M-1 to M-6 confirmed. PB-1 to PB-3 done. Spec, plan and tasks signed off. W0 |
| Thu 2026-12-31 (New Year's Eve, half a day planned) | W1 and W2, first push |
| Fri 2027-01-01 (holiday), Sat and Sun 01-02 and 01-03 | Nothing planned |
| Mon 2027-01-04 | W3: the eight runs and their reading. W4 starts |
| **Tue 2027-01-05** | W4 and W5. **Merge-ready (planning)** |
| Wed 2027-01-06 | Merge and patch release. #515 starts its branch |
| **Fri 2027-01-08** | Merge-ready at the ceiling, and M-5's date |

The earliest case is the evening of Thu 2026-12-31. #502 and #511 were both built over a Sunday and a Monday, so weekend work is possible, but I don't plan on it.

**M-5's limits stay at 1.6 eng-days and 2027-01-08.** The ceiling is now above 1.6, and that is intended. A limit at the ceiling would fire only when the time is already gone. At 1.6 the maintainer is asked while about a fifth of the worst case is still ahead.

**Text for PRD section 8** (in place of `@@TIMELINE@@`):

> **Planning 0.96 eng-days (floor 0.52, ceiling 2.00),** from branch to merge-ready, idle gaps excluded. One PR, `fix(503):`. The merge and the release follow. The wave table and the dates are those of the team-lead's check, sections 1 and 4. The projection is read after every wave against M-5's limits.

---

## 5. New findings

### TL-12 (MEDIUM): SC-7's 10 minutes should be the orchestrator's own time

- The limit acts on the orchestrator, not on the session. Run B1's orchestrator was stopped at 10.0 minutes.
- An ordinary session can last over 10 minutes while its orchestrator doesn't: in #511's L3 the session took 10.0 minutes and the orchestrator 9.2. Such a run would pass SC-7 and show nothing about FR-10.
- O1's input fits: in 9 of 10 completed baseline runs of `agentic-app`, the orchestrator took more than 10 minutes (11.2 to 17.9).

**Change SC-7's target to:** "**all, in at least 3 runs**. In one of them the orchestrator itself runs for more than 10 minutes." Use the same words in US-2's third scenario: "whose orchestrator takes longer than 10 minutes".

### TL-13 (MEDIUM): no metric covers a failed run in `claude -p`

- US-1's third scenario covers a run that "finished or failed". SC-1's run finishes. The only run that fails, SC-2's, is in a terminal, where the late report goes to the orchestrator and not to the main session.
- A script that starts tachi needs the error most in this case.

**Add to SC-1:** "A second `claude -p` run, with an agent stuck on every attempt of Phase 2, ends with today's error as its printed result." That is R2b. It runs beside the others and adds no time to the critical path.

### TL-14 (MEDIUM): the merge rule doesn't say what a repair repeats

"One repair" can change the text that every earlier run relied on. Without a rule, the PR either ships on old evidence or repeats everything.

**Add under the metrics table:** "After a repair, a run counts only if what it tested didn't change. A change to the orchestrator's wait repeats SC-1's and SC-7's runs, and SC-2's too if it touches the slice or a moved call. A change to the watch script or the slice length also repeats SC-3's. A change to the main session's text repeats SC-1's and one SC-7 run."

**Add for the large ordinary run:** "The large ordinary run is repeated when the orchestrator's wait, the watch script or the slice changes, or the sentence with which the main session starts the orchestrator. For any other change to the main session's text, a small SC-7 run is enough."

As a row of the PRD's table, in place of "The main session's text": "The main session's text → SC-1's runs and one SC-7 run: the large one if the change is to how the orchestrator is started, otherwise a small one".

### TL-15 (LOW): 30 minutes is too short for the stand-in

R1's Phase 2 plant is stuck from about minute 3 until the process exits, about 45 minutes. **Change section 7, "The stuck agent":** 30 minutes to 60.

### TL-16 (LOW): the release notes should say how the deadline was tested

No live run waits for a real 90-minute deadline. **Add to FR-9:** "They say that the timeouts were tested with lowered deadlines, and give the longest wave that ran under the shipped ones." Also say whether "correct the v4.48.6 and v4.48.9 notes" means editing the published releases or a correction in the new notes. I recommend a correction in the new notes, plus one line on each old release, added by `devops` after the maintainer agrees.

### TL-17 (LOW): the maintainer should know that the hang we could reproduce is gone

#374's hang, a read of a named pipe, has failed after 20 seconds since Claude Code 2.1.332. It was the only one we could reproduce with a threat agent's own tools. That weakens the case for the deadline and strengthens the case for M-6, because the 10-minute stop has hit a real run. **Add to M-5 or M-6:** "The one hang we could reproduce was fixed in Claude Code 2.1.332. The 10-minute stop has hit one recorded run." It doesn't change my view of the order.

### TL-18 (LOW): SC-7 doesn't say what an overflow in the large run means

- SC-3 excuses a later context overflow as #469. SC-7 doesn't, and it blocks the merge.
- The last large run at default effort peaked at 647,632 tokens, against a limit near 970,000. That was before #488, #502 and #511, and no large run has been made since. The wait itself should add only a few thousand tokens there, by the architect's estimate for each slice.
- So an overflow is unlikely. If one happens, the wait is probably not the cause, and the PRD should say who decides.

**Add under the metrics table:** "If the large ordinary run overflows its context, SC-6's figures show how much of it the wait added. If the run would have overflowed without the wait, the product manager rules, and it goes to #469."

---

## 6. Dependencies, cuts and trip-wires

**Dependencies**

| Item | Rule |
|---|---|
| **#515** | `/aod.define 515` may run now. Its branch starts from this merge, because both edit `orchestrator.md`, ADR-050 and the contract-text tests. Its plan takes SC-6's figure (#469), and its own live runs will exercise the new wait again |
| **#468** | Stays out. The scoring and controls commands' completion rule doesn't change |
| **#396** (draft PR) | Shares `tachi.threat-model.md`. It merges `main` in later, as already planned |
| **CI** | Two pushes planned. The last 14 green `tachi pytest` runs took 38 to 56 minutes, and every push runs it. The limit is time and not minutes: the repository is public, and GitHub doesn't charge those for standard runners (general policy; I didn't check the account). A fourth run goes to the team-lead |
| **Release** | In #488, release-please turned "Refs" into "closes". Name #468, #469 and #515 without a keyword, and check afterwards that they are open |
| **Plants** | Their commit gets a neutral message. In #374 the main session read it and saw that a test was planted |

**Cut first**

| Step | Cut | Saves | Cost |
|---|---|---|---|
| 1 | SC-5 as a metric | about 5 min of reading | none for this fix |
| 2 | R2b (TL-13) | about 5 min of reading | a failed run in `claude -p` rests on PB-1 and a text test, and the notes say so |
| 3 | The re-assessment retry in R1's plant | about 5 min | its deadline is shown by automated tests only |
| 4 | M-6 with FR-10, as its own issue | about 15 min | not recommended: the fix then doesn't work in `claude -p` at default settings |

**Never cut:** FR-1 to FR-6, FR-11, R1 with all three kinds of wave, R2, R3, SC-7's three runs, PB-1 and PB-2.

**Trip-wires**

| ID | When | Trigger | Action |
|---|---|---|---|
| TW-M | before W1 | one of M-1 to M-6 isn't confirmed | W1 doesn't start |
| TW-PB | plan stage | PB-1: the orchestrator is still stopped at 10 minutes, or the process doesn't exit by itself | back to the architect. FR-10 or US-1's third scenario changes before tasks |
| TW-PLANT | plan stage | PB-2: no stand-in holds for 60 minutes | no live runs until one does |
| TW-TERM | plan stage | PB-3: the wait fails in a terminal | the text isn't fixed until the architect rules |
| TW-0 | `/aod.tasks` | projection above 1.25 | the product manager rules on cuts |
| TW-DESIGN | R1 | a wave isn't bounded after one repair | the PRD's merge rule: not released, the maintainer decides |
| TW-ORD | O1 to O3 | an early report, a return that isn't recorded, or a main session that doesn't wait inside the orchestrator's call | stop O2 and R3, repair once, repeat by TL-14's rule |
| TW-FALSE | R3 | any `timed_out` record | no merge until it is explained |
| TW-LARGE | O2 | the orchestrator passes 800,000 tokens, or the run overflows | the product manager rules by TL-18, with SC-6's figures |
| TW-CTX | R3 | the orchestrator's context overflows before its waves are over | SC-3 isn't judged. The product manager rules, with O2's waves as the evidence at default effort |
| TW-L | any live run | a second failed attempt | no third attempt |
| TW-515 | end of each wave | projection above 1.6, or not ready by 2027-01-08 | the maintainer decides whether #515 goes first (M-5) |
| TW-CI | any push | a red run with no clear cause | `debugger` finds the cause before the next push |

---

## 7. Round 1 findings

All closed in v1.1.

| ID | Subject | Closed by |
|---|---|---|
| TL-1 HIGH | `claude -p`'s 10-minute limit and the process's exit | Section 1, FR-10, FR-11, SC-1, FR-9, OQ-4. Runs at the default limit are better than the 0 I proposed |
| TL-2 HIGH | #374's planted hang no longer works | Section 7, "The stuck agent" (the time: TL-15) |
| TL-3 MEDIUM | SC-3 at default effort barely tests the wait | SC-3 at maximum effort, judged when the waves are over; US-2 |
| TL-4 MEDIUM | SC-4 could fail on a healthy run | SC-4 |
| TL-5 MEDIUM | Limits on the slice | OQ-2, section 7, SC-1 (three slices), RK-5 |
| TL-6 MEDIUM | A limit for the order with #515 | M-5, section 7, SC-6 |
| TL-7 MEDIUM | Files missing from FR-8 | FR-8, "Pinned text" |
| TL-8 LOW | The run that fails had no metric | SC-2 (in a terminal; `claude -p`: TL-13) |
| TL-9 LOW | A return that is read late | Automated test, section 6 |
| TL-10 LOW | CI | Section 7 |
| TL-11 LOW | Two traps for the build | Not PRD matters. Kept in section 6 here, for the tasks |

---

## 8. Evidence

- **Orchestrator and session times:** measured from the transcripts of the 28 runs listed in `~/.tachi/tools/503/tl.txt`.
- **Actuals:** `delivery.md` and `test-results/gates.md` of #511; `delivery.md` and `test-results/reproduction.md` of #502.
- **Three kinds of wave in one run:** #488's `test-results/live-L6.md`.
- **Large run at default effort:** #374's `live-threat-model-postcure-default-a2.md` (31.7 minutes, 647,632 tokens at the peak, no overflow).
- **Large run at maximum effort:** #374's `live-threat-model-max-fx3-a2.md`. Its orchestrator ran 63.7 minutes, with 648,520 tokens of context at the end of Phase 3 and a limit near 970,000.
- **Other reviews:** `.aod/results/architect-503-prd.md` and `.aod/results/product-manager-503-prd.md`, for their rulings and the runs they asked for.
- **Estimated and not measured:** R1's, R2b's and O2's times, and what happens with an agent that never returns.
- **Not done:** no tests, live sessions or probes were run for this check.
