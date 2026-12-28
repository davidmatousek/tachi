# Feature 502, T033: rulings on the live runs and the reviews' open findings

**Date:** 2026-12-27. **By:** product manager, with the architect's T033 input (the last section of `checkpoint.md`) for the repair and the cut tool output.
**Read:** `spec.md` (SC-1 to SC-5, SC-2b, FR-1 to FR-13, S-7), `plan.md` §7 and §8, `tasks.md` (T026a, T033 to T038, the trip-wires), `feasibility-check.md` §7, and in `test-results/`: `live-R1.md` to `live-R4.md`, `reading-R1.md`, `checkpoint.md`, `code-review.md`, `security-review.md`, `w1-rulings.md`, `gates.md`, and `release-notes.md`. Where a record left a point unstated, the run's own `threats.md` and check output were read, and that is said below.

**Overall: APPROVED.** Every success criterion is met. No trip-wire fired. T034 is skipped: no fix is needed, and the one candidate sentence (item 4) doesn't justify re-running three live runs. Three follow-up issues are filed at delivery, and two existing issues get evidence (item 11).

## 1. Success criteria

| SC | Ruling | Evidence |
|---|---|---|
| SC-1 | **Met** | R1: 0 of 128 new findings filed under or merged into a carried ID (the baseline was 172 of 377 and 88 of 267). 0 maps refused. No `id:reissued` warning in R1, R2, R3 or R4: each run's check output lists none |
| SC-2a | **Met** | R1: 0 of 128 returned findings without a row of their own (the baseline was 263 of 644). All 14 records' `count` equal the agent's reply and the map's list |
| SC-2b | **Recorded: no loss** | The blind reading of R1 found 128 SAME, 0 LOST DETAIL and 0 DIFFERENT THREAT. The script's cross-check agrees: 127 of 128 rows hold the agent's threat text word for word, and the 128th (AG-37) differs only by a cross-reference renumbered from the agent's ID (TE-2) to the report's (AG-36). No row goes to NG-6 under the SC-2b trigger. See item 11 for what R3 and R4 showed outside SC-2b |
| SC-3 | **Met** | Refusal half: one test for each rule, and the mixed-problem cases, are green at `0e24e3d6` (`gates.md`; the architect checked contract §2 row by row). Valid-map half: R4, with no baseline, planned on the first call with no refusal, and all 121 returned findings have their own row |
| SC-4 | **Met** | R2, over R1's report: 0 of 126 filed or merged, 0 without a row, all counts equal their replies, 0 maps refused, no `id:reissued`. The growth is recorded: open findings 216 to 342 (126 NEW), SARIF results 216 to 342, deduplicated total 101 to 155. R2's record doesn't state the definition of NEW; R2's `threats.md` prints it word for word in its NEW row (126), so plan §7's "the same as R1" holds |
| SC-5 | **Met** | R3: 100 entries refused (48 `~`, 33 `>`, 19 `=`), all `not-plain`. One correction repaired every one. Every repaired list is as long as the agent's reply (125 of 125), the run finished, every finding has its own row under a new ID, and there is no `id:reissued` |

## 2. Trip-wires and the S-7 question

| Item | Ruling |
|---|---|
| TW-REPAIR (an unforced repair in R1, R2 or R4) | **Not fired.** Each of the three planned on its first call, with 0 refusals |
| A run that failed on a record's `count` | **None.** In all four runs, all 14 records are complete and each `count` equals the reply and the map's list |
| `id:reissued` (S-7) | **None in any run.** So the map check doesn't get a fifth rule. S-7's four-rule decision stands |
| TW-READ (SC-2b) | **Not fired.** 0 rows that no longer state their agent's threat |
| TW-L (a second failed attempt) | **Not fired.** Each run passed on its first attempt. Three installs that failed before any session started, and left empty directories, aren't attempts |

## 3. R3's repair renumbered 24 entries that weren't refused

**Accept as an observation. No fix and no issue.** The repair text says to give a refused entry a new ID and that the first holder keeps a repeated ID. The orchestrator instead rewrote the whole map in order, so 24 already-plain entries moved. That is harmless by construction: a refused plan writes nothing, so no row, SARIF result or alert existed under any of this run's numbers when they moved. The next plan and the check after the join enforce every property a renumbering could break, and R3 passed both. It only happens when nearly every list is refused, which the shipped text didn't produce in three runs. Record it in the delivery notes. If the repair text is edited for another reason, the architect's optional clause ("Entries that weren't refused may keep their IDs") may go in with it.

## 4. R3's cut tool output (86 of 100 problems shown)

**Follow-up issue, not T034.** The script printed every problem, as the contract requires, and the count was on the stderr line the session saw. The cut is the host's display limit. It can only cost a repair round on a very large refusal, which only a text defect produces, and the two-repair budget would still have covered R3. T034 doesn't otherwise edit `orchestrator.md`, so this sentence alone doesn't open the fix wave. Re-running R1, R2 and R4 for one sentence about a defect-only case isn't worth it. File the architect's sentence as a follow-up issue (item 11), for `orchestrator.md` "Repair a Refused ID Map" and `idmap-check.md` §4, with a contract-text test beside `WRONG_COUNT_RULE`. It can ride with #503, which edits the same file after this merge.

## 5. `baseline-index` leaves out nine carried findings

**Out of scope (NG-3). File the follow-up at delivery, as planned.** The nine are LLM-5, OI-1 to OI-4, MI-1 to MI-3 and AGP-1, the same 9 of 86 the define stage found on v4.48.9. This feature already guards against it: rule 3 reads the checked outcomes, not the listing, so a missing listing row can't let a map entry take a carried ID. What remains is the cost R3 shows: the orchestrator writes those carried rows from the baseline by hand. The issue uses R3's nine IDs as its reproduction.

## 6. R2's `section6:mismatch` warning

**Not caused by this feature. No fix here, and no new issue: add R2 as evidence to #479.** The orchestrator wrote Section 6's risk table without its Total row. The check's comparison, the Section 6 instruction and the part format are unchanged by this feature, and run C on v4.48.9 had the same code for a rounding. #479 already describes this exact defect: Phase 4's text never asks for the Total row, and the joiner is the preferred fix. The check did its job: a counted warning, nothing lost. R2 still meets SC-4, because plan §7 doesn't ask a run to close without warnings. R2's deduplicated total (155), which the release notes cite, is the check's own recomputation, not the orchestrator's table, so the missing row doesn't affect the figure.

## 7. The correlation grouping (one group per component)

**Accept. Pre-existing, and no action from this feature.** "One correlation group per component, regardless of how many rules triggered" was the written rule before this feature, and every run compared (two before the feature, R1, R3 and R4) has the same six component groups. This feature didn't change the correlation text. One indirect effect is possible: more rows per component make the groups bigger, not more numerous. No run isolates it. Note for #511, in T035's comment: the deduplicated totals come from per-component groups (deduplicated = raw − members + 6 in every run), so they are no measure of repeats.

## 8. Review findings left open, and the T026a deviation

| Finding | Ruling |
|---|---|
| CR-8 (test helpers hide setup and repeat the rules) | **Close as a suggestion. No issue.** No current test is affected, and it changes no shipped file |
| CR-9 (`_dispatch_records` repeats `_require_phase2`'s walk) | **Close as a suggestion. No issue.** Two instances are below the Rule of Three |
| SR-3 (the problem list has no cap) | **Accept.** The contract says "no cap" on purpose. Only a grossly wrong map hits it, the input caps bound it, and the run fails closed. A cap would also make item 4 worse |
| CR-5 to CR-7, fixed in T026a instead of T033 | **Confirm, no objection.** By T026a's letter, test-only findings go to T033. Fixing them early was the right trade: each was small, each fix was read and resolved by the reviewer who raised it, the gates were green after them, and they leave T034 with nothing to do. No shipped behaviour changed. Record it as a deviation from T026a's scope |

## 9. R3's setup deviation (a wider splice)

**Accept: it strengthens SC-5.** The splice reached the release candidate's lines that contradicted v4.48.9's match (`orchestrator.md` lines 59, 68, 92, 233, 507, 512, 514, 558 and 571, and the matching lines of the orchestration skill and the brief page). Without it, the model would have read two opposing instructions, and the forcing would have been weaker. Everything SC-5 tests stayed the release candidate's: the planner, the exit-3 row, the repair text and the write-once exceptions. 100 of 125 entries weren't plain, so the forcing took. The record keeps the architect's caveat: R3 shows the repair working for a model that still holds the old match in context, which is a harder case than a stray refusal under the shipped text.

## 10. The release notes' growth sentence

**Checked against `live-R2.md`: correct.** The notes say that a first run over the shipped report had 216 open findings, 130 of them NEW, and that a second run over the first run's report had 342 open findings (126 NEW), 342 code-scanning results instead of 216, and 155 findings after correlation instead of 101. Each figure matches R1's and R2's records. The wording differs from the sentence that `live-R2.md` proposed, but states the same figures. "155 findings after correlation" is the report's deduplicated total, which is the right term for a reader. FR-10's sentence is in the notes word for word. The notes rightly don't claim how many of R2's 126 are repeats.

## 11. The fix wave and the follow-ups

**T034 is skipped.** No CRITICAL or HIGH finding is open. No SC was missed, no trip-wire fired, and no shipped file needs a change. T026a's fixes and these records go up with T035's push, as T026a says.

**At delivery (T038), file these three follow-ups:**

1. **NG-3, as planned:** `baseline-index` leaves out carried findings of a split table. Reproduction: R3's nine IDs on the shipped `agentic-app` sample, the same 9 of 86 as the define stage on v4.48.9.
2. **A refusal's problem list can be cut in the session:** the architect's sentence for `orchestrator.md` ("Repair a Refused ID Map") and `idmap-check.md` §4, pinned by a contract-text test. Evidence: R3 saw 86 of 100. Priority low, and it can ride with #503.
3. **A row can shorten its agent's threat text (an idea, not a confirmed loss):** in R3 and R4, no row holds its agent's threat text word for word. In R4, under the release candidate's own text, the rows are a median of 43% of the reply's length (25% to 65%), and that run's closing message says it shortened the wording and dropped the reference lists. R1 and R2 kept the text (127 of 128, and 126 of 126). So it varies by run. This feature's text doesn't touch row wording, so it isn't caused here. SC-2b found no loss on R1, so NG-6's trigger didn't fire. File it in the discover stage, under NG-6's area, as "unread for loss": a reading of R4 decides whether it is a defect. It matters because the promise of this release is that a returned finding keeps its content.

**At delivery, add evidence to two existing issues:** R2's `section6:mismatch` (the missing Total row) to #479. The reproduction's watch evidence goes to #503, as already planned.

**Not filed:** R3's renumbering (item 3), the correlation grouping (item 7), CR-8, CR-9 and SR-3 (item 8).

## Maintainer confirmation (T035)

Given on 2026-12-28. See "T035: the maintainer" below.

## T035: the maintainer (2026-12-28)

CI is green on the branch's last code commit, `ec2d1c75`: every workflow passed (`gates.md`).

**The hold (TW-HOLD, plan section 8).** #511 is still at Discover, and its measurement hasn't started, so the maintainer was asked at once rather than after 7 days. **Decision, 2026-12-28: keep the hold.** This PR stays unmerged while #511 is defined, planned and built, and the two merge back to back into one release (M-3). If #511 isn't ready by 2027-01-03, 7 calendar days from today, the maintainer is asked again.

**The date (PRD-511 M-5, confirmed 2026-12-28).** 2027-01-03 governs over TW-HOLD's own date of 2027-01-04. The maintainer is also asked at once if #511's spike misses its measure, or its projection passes 3 eng-days. By default this PR then merges and releases alone, with version A notes.

**R1's report and the release notes (DoD 3).** Given to the maintainer on 2026-12-28: R1's `threats.md` and `threat-report.md`, and `release-notes.md`. **Confirmation: given on 2026-12-28**, see the next section.

**The confirmation (DoD 3), 2026-12-28: given.** The maintainer confirmed the live report and the release notes for this feature and for Feature 511 together, and said to merge both and not to wait for a fix to the rows that lose detail. The report was Feature 511's L1, which repeats R1 on both features' code, and the notes were version B. Details: Feature 511's [`rulings.md`](../../511-link-repeated-findings/test-results/rulings.md), W5.

## L1 and L3 of Feature 511, as repeats of R1 and R4 (PM, 2026-12-28)

**Both pass this feature's conditions** (plan section 7), on the stacked commit `64a92821`. Every returned finding has a row of its own under a new ID (120 of 120, and 128 of 128). Each `count` equals its agent's reply, no map was refused, and there was no `id:reissued` warning. L1 also shows the note and prints the definition of NEW in both files. L2, the repeat of R2, is ruled on when its record is in. Records: [`live-L1.md`](../../511-link-repeated-findings/test-results/live-L1.md), [`live-L3.md`](../../511-link-repeated-findings/test-results/live-L3.md).

**SC-2b is read again, on L1, before the merge.** No row of L1 or L3 keeps its agent's threat text, as in R3 and R4, while R1 kept 127 of 128. So R1's reading, which found no loss, doesn't cover a run that shortens its rows. The reading replaces the open question in item 11, number 3 ("unread for loss"). The PM rules on it before the merge. Details: item 4 of T034 in Feature 511's [`rulings.md`](../../511-link-repeated-findings/test-results/rulings.md).

**SC-2b's second reading: recorded, and it doesn't hold up the merge (PM, 2026-12-28).** On L1, 0 of 120 rows state another threat, and 76 lost a detail that could change the fix, mostly part of the mitigation ([`reading-rows-L1.md`](../../511-link-repeated-findings/test-results/reading-rows-L1.md)). R1's 0 of 128 stands for R1 only. v4.48.9's saved runs reworded nearly every row too, so this patch doesn't cause it (NG-6).
- **Item 11, number 3 is replaced:** it is a confirmed defect of high priority, not an idea for the discover stage. T038 files it, next in order after #503.
- **The release notes get a paragraph in section 1, in version A's case too.** If this patch is released alone, its T036 adds it. The text and the issue's wording are in Feature 511's [`rulings.md`](../../511-link-repeated-findings/test-results/rulings.md), "Item 4's reading".
- **The maintainer is told by name** when asked to confirm the notes.

**L2 passes as the repeat of R2 (PM, 2026-12-28).** All 129 returned findings have a row of their own under a new ID, with no refusal and no `id:reissued`. The report grew from 208 to 337 open findings ([`live-L2.md`](../../511-link-repeated-findings/test-results/live-L2.md)). It runs once more for a change to Feature 511's closing message, which touches nothing that this feature tests.
