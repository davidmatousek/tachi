# W5′ gate, PR 2: TW-L1 to TW-L3, TW-CTX, TW-W, TW-D, the claims and the bound (T133, M5b)

**Date:** 2026-12-20. **Lane:** G, from the records alone: no agent, no live session, no test run. **Base:** the lane at `bedfff5c`; the final build is `81d1b475` (FX‴, T177). **Inputs:** T133 (v1.6, v1.7 and v1.8 clauses); tasks.md's TW-L1, TW-L2, TW-L3, TW-CTX, TW-W, TW-D, TW-ESC, PM-fallback and bound rows; session one's `live-threat-model-default.md`, `-default-a2.md`, `-max.md` and `live-security-report.md`; session two's `live-watch-demo.md`, `live-planted-truncation.md`, `typed-agent-stop-pr2.md`, `fx2-pr2.md` and `bound-pr2.md` (T175); session three's `live-threat-model-postcure-default.md` and `-a2.md`, `fx3-pr2.md`, `bound-pr2.md` (T179), `live-threat-model-max-fx3-a1.md` and `-a2.md`, `r27-smoke-pr2.md`; the architect's S1P-A163 to S1P-A181 and the PM's S1P-PM29 to S1P-PM49 (private); the earlier rulings.

## Result: M5b PASSES. Nothing returns to T134, and nothing blocks W6′

**Every trip-wire is clear or disposed by a ruling. R-28 ships unmet and unclaimed (S1P-PM45). The freeze diff is empty. PR 2 stands at about T0 + 7.0 measured, 3.2 under the re-trip point.**

| Item | Verdict |
|---|---|
| TW-L1 | Clear in all runs: longest 66.5 min, one usage window, no usage-limit message (section 1) |
| TW-L2 | Default: 2 of 2 used (T176). Max: 2 of 2 used (T131 part 1). No third attempt at either level. T130's two attempts and session one's max-flag draw count against neither (S1P-PM25). Agent departures recorded and disposed (section 2) |
| TW-L3 | Clear: 512, 474 and 488 open findings, over the 200 floor. The fixture was never adjusted (section 3) |
| TW-CTX | Default: passes, 595,340 and 647,632, under 800k, no overflow, no compaction. Max: overflow on 2 of 2 (949,908; 965,864), a design limit (S1P-A176), disposed by S1P-PM45 (section 4) |
| TW-W | (a) stands. T161 didn't fire (section 5) |
| TW-D | Clear. Longest Phase 2 dispatch 1,120 s against a 45 min line; no `timed_out` record in any real run. T162's 90 min threshold holds (section 6) |
| Fallback (ruling 2) | Highest 1.0% (report, T176 attempt 1). None above 10%, so no follow-up on rate and nothing to the PM (section 8) |
| US-1b #1 | **Claimed** on T176 attempt 2 (`81d1b475`), attempt 1 as corroboration (S1P-PM40) |
| Report grounding | **Claimed for the attack-tree summaries only** (T176 attempt 2 and T132b; T131 not reached) (S1P-PM41, PM47) |
| SC-3, US-4 #6, R-28 | **Not claimed** (section 7) |
| R-27 | PASS at T132b's first attempt, on the final build |
| Freeze (S1P-PM42, PM47) | `git diff --stat 81d1b475 HEAD -- scripts .claude adapters templates schemas` is **empty** (section 11). T138 repeats it on the merge head |
| Bound | About T0 + 7.0 measured (band 7.0 to 7.3) against the re-trip point T0 + 10.2 and the bound T0 + 15.0. Nothing fires (section 10) |

## 1. TW-L1, wall clock and windows

| Run | Wall time | Usage window |
|---|---|---|
| T130 attempt 1 (pre-cure, default) | 14 min 45 s | one; weekly 23% to 24% |
| T130 attempt 2 (pre-cure, default) | 62.6 min (15.4 min of it one harness stall in Phase 4) | one; 24% to 26% |
| T131 session one (max flag only, pre-cure) | 50 min 7 s | one; 26% to 28% |
| T131 PDF run | 2 min 19 s | one |
| T160 runs 1 and 2 | Run 2's failure printed 17 min after submit | one each |
| T176 attempt 1 (post-cure, default) | 32.6 min | one |
| T176 attempt 2 (`81d1b475`, default) | 31.7 min | one; 33% to 35% |
| T131 part 1 attempt 1 (max, `81d1b475`) | 64.5 min | one; 35% to 37% |
| T131 part 1 attempt 2 (max, `81d1b475`) | 66.5 min | one; 37% to 40% |
| T132b | 10 min 27 s of turns in all | one; 40% to 41% |

- No run is over 6 h or crossed a window, and no run met a usage limit or an infrastructure interruption (TL-T4). One first launch on a newer client closed before any command (T130 attempt 2), so it is not an attempt. **TW-L1 doesn't fire anywhere.**

## 2. TW-L2, attempts per stage and effort (S1P-PM25)

| Cell | Attempt 1 | Attempt 2 | Class | Earns |
|---|---|---|---|---|
| Threat model, default, pre-cure (T130) | FAIL at Phase 2: missing end marker, 64 re-dispatches (`no_end_marker` 47). Orchestrator on Sonnet 5.5 (section 12) | PASS after T163's fix (`8652673`), TW-CTX fired at 812,876 | a1: shipped-text defect, cured. a2: six agent departures, recorded | Evidence about the pre-cure build only. Counts against neither budget (S1P-PM25) |
| Threat model, default, post-cure (T176) | On `0e8f2617`: stages `success`, peak 595,340, 407 of 407 carried rows exact. Check 8 not met (0 of 217 trees read), SC-3 not met (9 computation calls) | On `81d1b475` (FX‴): all ten checks per section 7, peak 647,632, 408 of 408 carried rows exact | a1: shipped design (S1P-A163), cured by FX‴. a2: agent departures (US-4 #6's inline program, check 8's non-tree reads) | **Default budget: 2 of 2 used.** US-1b #1 claimed on a2 |
| Threat model, max, session one | The flag set only the main session; orchestrator and agents ran medium on every response (S1P-A146). Overflow at Phase 4, 60 of 64 parts | Not run | Arrangement deviation (section 12): a default-effort draw, not a max attempt | Max count stays 0 of 2 after it |
| Threat model, max, post-cure (T131 part 1) | Every role at max (S1P-A159 form). Overflow after 67 of 67 parts, peak 949,908 | Same form. Overflow after 59 of 69 parts, peak 965,864 | Design limit of the orchestrator-authored parts (S1P-A176), not a shipped-code defect a 0.25 d fix cures; a2's extra Reads and `ls` calls are orientation or design (S1P-A170, S1P-PM45 (a)) | **Max budget: 2 of 2 used.** No third draw (S1P-A181 item 3) |
| PDF (T131 part 2) | PASS: 448 pages, Attack Chain Analysis page present | n/a | None | FR-K4.4 and US-2 #6 claimed (section 7) |
| Watch (T160), planted truncation (T145), typed-agent stop (T132a), R-27 (T132b) | One each, PASS | n/a | None | TW-W (a); US-1b #6; US-4 #1; R-27 |

- **Effort checks.** T130, T160, T145, T132a, T176 and T132b record `effort: medium` on every response of main, orchestrator and agents. T131 part 1 records max on N of N responses in both attempts (a2: main 17 of 17, orchestrator 74 of 74, agents 184 of 184). The launch form put `CLAUDE_CODE_EFFORT_LEVEL=max` inside the clean-environment line (S1P-A159).
- **Agent departures still open** (each recorded, with a follow-up and the claim withheld, none a shipped-code defect): the report agents skipping MANDATORY reads (F-15); the orchestrator's one inline `python3` heredoc and its look-only `grep` calls (F-12, F-17); six non-tree report dispatches reading part of an input larger than one Read (F-18); the omitted Total row in T132b (section 9).
- **G-1.** T176 attempt 2's Phase 2 had 14 of 14 `complete`, 0 re-dispatches, 14 of 14 reading the finding format. The cure for attempt 1 of T130 (S1P-A141's fixed prompt) held on every later run.

## 3. TW-L3

| Run | Open findings | Carried | NEW |
|---|---|---|---|
| T130 attempt 2 | 512 | 407 | 105 |
| T176 attempt 1 | 474 | 407 | about 67 |
| T176 attempt 2 | 488 | 408 | 80 |
| T131 attempts 1 and 2 | not joined (overflow) | 816 and 546 staged | 163 and 177 |

- All joined runs are above 200. T130 attempt 1 wrote no `threats.md`, so it was not evaluable, and attempt 2 settled it. **TW-L3 doesn't fire, and the fixture was never adjusted.** T132b's example (26 findings) is a smoke run, outside TW-L3.

## 4. TW-CTX under the 800k criterion (S1P-A151, S1P-PM22)

| Run | Peak (the orchestrator's largest request) | Overflow | Compaction | Outcome |
|---|---|---|---|---|
| T130 attempt 1 | 538,882 (stopped at Phase 2) | No | No | Clear |
| T130 attempt 2 (pre-cure) | 812,876, in Phase 5's tail | No | No | Fired, 1.6% over; led to C-1 (T134, Path A) |
| T131 session one (default draw) | 968,569 | **Yes**, Phase 4 | No | Pre-cure; recorded (S1P-PM24) |
| T176 attempt 1 | **595,340** | No | No | **Passes** |
| T176 attempt 2 | **647,632** | No | No | **Passes** (the criterion's run) |
| T131 max attempt 1 | 949,908 (refused request about 966k) | **Yes**, Phase 4 | No | Design limit |
| T131 max attempt 2 | 965,864 (refused request about 975k) | **Yes**, Phase 4 | No | Design limit |

- **Default:** both post-cure attempts are under 800k with room (205k and 152k), so the criterion before merge is met. Neither is an attempt "above 800k" under S1P-PM25.
- **Max (S1P-PM45 to PM49):** overflow on 2 of 2 and no compaction, both in Phase 4 while the `threats-md` parts are written, before `reconcile`. The limit is about 0.97M, and finishing would have needed about 1.07M (a1) and 1.15M (a2). Causes: the orchestrator's own output and thinking (54% of its context at the peak), each NEW finding written in full twice (71% to 73% of part bytes), and the Phase 2 hand-backs held verbatim (350 to 370 KB). Carried rows are about 15% of part bytes, so C-1 did its job. Max also returns about twice the NEW findings (163 and 177 against 80 at the default).
- **Classified a design limit, not a departure** (S1P-A176; a1 overflowed without a2's extras). S1P-PM21's pre-set escalation was met and ruled by the PM: **R-28 not met, not claimed, a known limitation and no merge blocker** (S1P-PM45). The follow-up carries it as F-19 (section 9). Nothing in PR 2's code or command text was changed for it (S1P-A177).
- **Corrections to the pre-read and the sessions** (S1P-PM49): the pre-read's "67 of 67 parts" holds for a1 only (a2 wrote 59 of 69); the main session's summary said the `threats-md` stage had no record in both runs (A1-3, A2-4), and it had (check 7); a2's hypothesis about the baseline's size (A2-3) is wrong, since carried rows are about 15% of part bytes; T176 attempt 1's record counted one refused Grep call as allowed (S1P-PM44), which is corrected here: it was refused (S1P-A170).
- **Check 7 (S1P-A150), live:** the run-level `fail` closed the open `threats-md` stage in the same second, on both max runs. Check 7 is therefore met live twice, and the "shown offline only" note goes from T135.

## 5. TW-W, from T160 (ADR-050 D6)

- **Disposition: (a) stands.** Both runs pass every D6 check. Run 1: the watch exited 3 naming exactly the two planned dispatches that returned nothing, 302 s after the wave's last Agent call; six `complete` replacements; the late returns were kept out; nothing changed after them. Run 2: three watch timeouts (302, 301, 302 s), the lineage `unrecovered` with `timed_out` throughout, D4's Phase 2 error, Step F with `unrecoverable-batch`, the run-level record `failed`, printed 17 min after submit.
- **Routing:** T161 doesn't fire (it was released at T160). T135's item 2 names the new stop. No later run in the final build shows a watch event, and FX‴ left the `watch` code, the dispatch-record validation and the end-marker predicate unchanged (T178's surface diff), so T160, T145 and T132a stand on the final build.

## 6. TW-D and T162's threshold

| Run | Longest Phase 2 dispatch | Phase 2 batch time | Longest gap between part files (any batch stage) |
|---|---|---|---|
| T130 attempt 1 | 89 s | 90 s | n/a |
| T130 attempt 2 | 86 s | 86 s | 15.9 min (one harness cut-off stall) |
| T131 session one | 76 s | 76 s | 369 s |
| T176 attempt 1 | 72 s | 72 s | 110 s |
| T176 attempt 2 | 71 s | 71 s | 109 s |
| T131 max attempt 1 | **1,040 s** | 17.3 min | 369 s |
| T131 max attempt 2 | **1,120 s** | 18.7 min | 369 s |

- **TW-D doesn't fire.** No real run has a `timed_out` record (T160's run 2 planted them), and the longest working dispatch, 18.7 min at max, is under the 45 min line. A false timeout would also be a TW-L2 event, and none occurred.
- **T162's threshold against the measured times.** `WATCH_SECONDS` is 5,400 s (90 min). The longest dispatch used 1.3% of it at the default and 20.7% at max, and the longest gap between part files was 15.9 min, a harness stall, 17.6% of it. No re-amend is needed. T137's runbook can keep T162's 90 min sign of a hang. The max figures say a max-effort dispatch can run about 18 min, so the notes' "sign of a hang" should name the 90 min, not a tighter figure.

## 7. The claims ledger

| Claim | State | Basis |
|---|---|---|
| **US-1b #1** | **Claimed** on T176 attempt 2 (`81d1b475`); attempt 1 (`0e8f2617`) corroborates | S1P-PM40: checks 1 to 4, 6, 7, 9 and 10 met. `threats.md` joined by the shipped joiner from 60 of 60 parts; 488 of 488 rows exact once; 408 of 408 UNCHANGED rows equal the baseline cell for cell (the exit-4 clause and an independent parser); peak 647,632 with no overflow or compaction. Attempt 1: 59 parts, 474 findings, 407 of 407, peak 595,340. The PR body wording is S1P-PM40's |
| **US-1b #4** | **Stands, no regression** | T176 attempt 2: 221 inline trees equal the 221 Critical and High rows and the files in `attack-trees/`; T132b: trees 20 of 20, report 69 units, 0 fallbacks, 0 truncations. T131 never reached the report (not a miss) |
| **US-2 #1** | **Stands** | T176 attempt 2: one outcome line, `chains written (168); candidates 177; surfaced 5`; `attack-chains.py check` agrees. T132b: 4 consolidated from 5 candidates, 3 surfaced, check exit 0 |
| **FR-K4.4 and US-2 #6** | **Claimed** | T131 part 2's PDF (T130 attempt 2's run, 106 chains, 223 trees): 448 pages with the Attack Chain Analysis page. Page count by the file's page objects. PyYAML was a prerequisite for the attestation page (T135 and T137) |
| **Report grounding** | **Claimed for the attack-tree summaries only** (S1P-PM41, PM47) | Clause 1 (`tree_source` on each tree unit, checked by code): T176 attempt 2 221 of 221 and 12 of 12 tree-bearing dispatches reading their whole input; T132b 20 of 20 and 2 of 2. T131 "not reached", read as no evidence and not a miss (S1P-PM47). Not claimed: full report grounding (clause 2's non-tree half, 17 of 23 at T176 attempt 2, F-18) |
| **US-1b #6** (planted truncation) | Claimed | T145: part 1 cleared by 3 per-component replacements, part 2 failed loudly with `unrecoverable-batch`; S-8's limits held |
| **US-4 #1** | Claimed | T132a: `TACHI THREAT MODEL FAILED: agent not spawned`, 0 substitutes |
| **US-4 #6** | **Not met in the letter; not claimed** (S1P-A172, S1P-PM40) | T176 attempt 2: one inline `python3` heredoc ran in the orchestrator. It printed one constant, read and wrote nothing and fed no output. T132b: one `python3 -c` in the main session (0 in the orchestrator). T131: 0 programs, 0 program files, 0 code hand-backs on a run that stopped at Phase 4, recorded and not claimable. N4's "no improvised scripts" isn't ticked on #397 |
| **SC-3** | **Not claimed** (S1P-PM30) | Computation: T176 attempt 1 9; T176 attempt 2 1; T131 0 on a run that stopped before the join; T132b 0 in the orchestrator. F-12 carries it, and it closes when a later fixture run shows 0 computation and 0 programs |
| **R-28** | **Not met, not claimed** (S1P-PM45) | Neither max attempt reached Phase 3.5 or 5. A known limitation with F-19 as its acceptance. PRD-374's R-28 row isn't edited in PR 2; T139's completion report states it unmet |
| **R-27** | **Claimed** | T132b: PASS, 23 transcripts, 0 prompts, 0 denials, 0 tool errors; every write inside section 5 of the runbook |

- **S1P-PM36's three fix-build runs for the tree line:** T176 attempt 2 and T132b meet it; T131 didn't reach the report, so the claim rests on two draws. S1P-PM47 ruled that sufficient, because clause 1 is a code-checked property of the planner's data.
- **Check 8's non-tree half:** the six partial reads were 4% to 43% of the executive summary, threat categories, cross-cutting themes and remediation roadmap inputs. The PR body states clause 1 as 221 of 221 and clause 2 as 17 of 23 at T176 attempt 2, as S1P-PM41 words it.

## 8. Fallback rates (PM ruling 2, as T077 applies it)

| Run | Report | Chain narratives |
|---|---|---|
| T130 attempt 1 | not reached | not reached |
| T130 attempt 2 | 2 of 620 units, 0.3% | 0 of 5, 0% |
| T131 session one, max attempts 1 and 2 | not reached | not reached |
| T176 attempt 1 | 5 of 507 units, **1.0%** | 0 of 5, 0% |
| T176 attempt 2 | 5 of 623 units, 0.8% | 0 of 5, 0% |
| T132b | 0 of 69 units, 0% | 0 of 3, 0% |

- **The highest is 1.0%.** None is above 10%, so no follow-up on rate and no link owed in the notes; none is above 25%, so nothing goes to T134. The fallbacks are numeral-ban fragments (digits outside slots), which the records class as an agent departure and not a slot the table says should resolve, so ruling 2's defect clause doesn't apply. No max run reached the report, so there is no max rate.

## 9. S1P-A39's whole-report check, A2-8 and the arrangement deviation

- **S1P-A39 and S1P-A142's content check (Phase 2 reports).** Met on every run that reached it. T130 attempt 2: 14 of 14 blocks equal their hand-backs line for line (the 340-line report included); `count` and `local_ids` 14 of 14; the required fields 13 of 14 (one agent left `category` off all 14 findings, which no output uses). T176 attempts 1 and 2: met in the letter, with one layout item recorded. T131 max a2: 14 of 14 `TACHI-END`, `count` and `local_ids` 14 of 14, 177 of 177 findings carrying the eight required fields, 13 of 14 whole-in-message and the 14th read whole from its persisted file. No report arrived cut on any run. Attempt 1 of T130's summary-style reports were not reproduced.
- **A2-8's correction note.** T130 attempt 1's record labelled the orchestrator "Opus 5.5". The transcripts show the orchestrator on Sonnet 5.5, as every tachi agent (`model: sonnet`), with only the main session on Opus 5.5. The total (437,758) is unchanged. The record was corrected after attempt 2 (commit `16e5078f`), and this note closes A2-8.
- **T131 session one's arrangement deviation (S1P-A146, S1P-PM28).** The launch form set `--effort max` on the main session only. The orchestrator and the threat agents ran medium on every response, so the run is an unplanned default-effort draw and not a max attempt. It overflowed in Phase 4 at a peak of 968,569 on the pre-cure build; its whole-file baseline Reads followed the contract then in force. Its max count stays 0 of 2, and S1P-A159's form (the variable inside the clean-environment line, a per-role effort check first) came from it.
- **Other corrections (S1P-PM49 and S1P-PM44):** the sessions' two wrong summaries of check 7 (A1-3, A2-4) go under F-11; a2's two `ls ... | head` calls, its Reads of shipped-script source and its whole printout Reads are orientation or design (S1P-A155, S1P-A170); A2-3's baseline hypothesis is corrected (section 4).

## 10. The bound: wall clock, both bases and the S1P-PM19 audit

**S1P-PM19's audit, W4′'s close to T129's first record.** W4′ closed at 13:52 (`c9d088c3`, 2026-12-19). The PM's session-one count starts at 15:30, so the unaccounted window is 13:52 to 15:30, 98 min, which is 0.20 eng-days at 8 h and the ceiling S1P-PM15 allows (at most +0.2).
- **Evidence of work in the window: none.** The branch has no commit between `c9d088c3` (13:52) and `5d2cb9bd` (15:41, T129 done), no record or setup file predates 15:33 (the earliest adopter, clone and profile directories were created 15:33 to 15:37), and no live run has a start before the T130 submission at 15:57. So the audit **adds 0.0 on evidence**, and the +0.2 stays the upper bound for work that left no trace (thinking, reading, the orchestrating session's own setup). The re-projection below carries both figures.

| Basis | Figure | Fires? |
|---|---|---|
| **Measured, through T179 (the team-lead's)** | about T0 + 5.7 at about 13:00 on 2026-12-20, with session three's first 3.0 h (0.375 eng-days) in it, so about 5.325 before session three | n/a |
| Session three, actual (about 10:00 to about 15:10, 5.2 h at 8 h per eng-day, nothing excluded inside it) | 0.65 eng-days | n/a |
| **Measured, closing session three** | about T0 + 6.0 | n/a |
| Plus W6′ (T135 to T139, 0.75) and coordination (0.15), as T179 priced them | about T0 + 6.9 | n/a |
| Plus T133's own record (0.1) | about **T0 + 7.0** | No |
| Plus the audit's ceiling (+0.2) and S1P-A181's docs-only work in ADR-050, T135 and T137 (about 0.1) | about **T0 + 7.3**, the top of the band | **No** |
| Re-trip point (S1P-PM19) | T0 + 10.2 measured | Margin about 3.2 (2.9 at the top) |
| The bound | T0 + 15.0 | Margin about 8.0 (7.7 at the top) |
| Plan basis (S1P-PM13, recorded only) | about T0 + 19.55 (T179's 19.45 plus the 0.1 docs work) | Routes nothing (S1P-PM19) |

- **Against T179's re-projection (T0 + 7.3, band 7.2 to 8.3):** this lands about 0.3 below it at the center, because the max runs overflowed at about an hour each and neither needed the PDF or a re-dispatch, and T133's gathering ran inside the session's measured hours. The team-lead's figure governs at T138's pre-merge step (S1P-PM17); this is the gate's arithmetic, not a replacement for it. No T0 + X figure is a calendar date, and T135 states none.
- **Wall clock behind it (S1P-PM15, S1P-PM17).** Session one 15:30 to 21:10 (5.7 h, 0.71 eng-days, T0 + 4.9); session two and FX″ about 0.3 of their window against the 1.35 priced; session three about 5.2 h (10:00 to 15:10) with the live max runs (about 66 min each) and the two default attempts inside it. TW-ESC's 50% lane clause: FX 0.04× and X 0.83× at T179, and none fired later.
- **INFORM (S1P-PM38 item 6): align the bound row's wording with S1P-PM19.** T175's line and the bound row now read "above T0 + 10.2 measured, or above T0 + 15.0 on either basis". S1P-PM19, the later and more specific ruling, makes the re-trip point a **measured-basis** test, and the plan basis alone passing T0 + 15.0 trips nothing. Proposed replacement for T138's fold: "above T0 + 10.2 on the measured basis, or above T0 + 15.0 on the measured basis; the plan basis is recorded only". T138 must not read the plan basis's 19.55 as a trip. This record edits no row.

## 11. The freeze check (S1P-PM42, S1P-PM47)

- **Command:** `git diff --stat 81d1b475 HEAD -- scripts .claude adapters templates schemas`, run in the worktree at `bedfff5c`. **Result: empty.** No code, agent text, adapter, template or schema file changed after the final build.
- **So:** the `threats-md` path (the joiner, the planner's `threats-md` branch, the parts validator) and `orchestrator.md` (rule 3 and the `tools:` line included) are unchanged since `81d1b475`, and T176 attempt 2, T131's two attempts and T132b all ran on it. S1P-PM42's budget rule holds, so US-1b #1 stands on the final build without a third draw.
- **Step F's clause (S1P-PM46) was not taken.** No commit after `81d1b475` touches `tachi.threat-model.md`, so the adopter-facing remedy line is unchanged, and the "at the default effort" clause goes to F-11. The release notes and the runbook carry it (S1P-PM46's wording, S1P-A179's runbook sentence).
- **T138 repeats this diff on the merge head.** A commit after `81d1b475` under any of the five paths reopens the cells it reaches, and a change on the `threats-md` path or in `orchestrator.md` comes to the PM (S1P-PM40 (a)).

## 12. T132b's two additions, and the other findings

- **G-2. Section 6's Total row.** T132b's `section6:mismatch` is an agent omission on an under-stated contract: the reference and checklist carry the Total row, and `orchestrator.md`'s Phase 4 text and part-file table never say "write a Total row" for the Risk Summary. T176 attempt 2 and the PR 1 smoke run wrote it. The check worked (exit 5, a counted warning, nothing lost). Not a merge blocker. A cure of about 0.1 d, either the joiner appending the computed Total row or one sentence in Phase 4.
- **G-3. The `no-snapshot` scorer URI.** On a source not named `architecture.md`, both scorer commands warn `architecture-path:body-line:no-snapshot` and exit 5 on every run, because D7 item 4 fails closed and the resolver takes the default path. Their SARIF URI then names the default path, while `threats.sarif` names the renamed file; for an adopter whose only file is renamed, the URI points at a file that isn't there. The code did what D7 says. Not a PR 2 change: the runbook and notes say a renamed source needs `--architecture-path` on the two scorer commands.
- **G-4. Max cost.** A max attempt cost about 2.0M output tokens and about 66 min and ended in a failure (2% to 3% of a weekly window on the plan the runs used). The default run costs about 0.8M and 32 min.
- **G-5.** The largest tree-bearing report input on T176's data was 79,061 B against the 80 KiB rule (3.5% margin). `REPORT_SIZES["threat_analysis"]` stays at 22. No fix-build run's report stage crossed the rule.
- **G-6. MAESTRO layer at max.** 180 to 181 of about 407 staged carried rows held a MAESTRO layer different from the baseline's at max (110 `Unclassified`), against 0 at the default. It wasn't joined, so no adopter saw it. Recorded under F-13's first check.

## 13. Follow-ups for T136 (generic; the architect numbers them, and all are filed before T135 links them)

| F | Subject | Source |
|---|---|---|
| F-6 | Threat-agent specs say "At detection start" for the finding format, but load it only at "construct a finding": decide whether to mark it MANDATORY at detection start (F-142 process). Lower urgency | S1P-A142 |
| F-7 | Script Phase 3a's similarity step; until then record it as skipped in the Delta Summary line (a text-pin candidate) | S1P-A154, S1P-PM43 |
| F-8 | Command-layer dispatch for Phase 2. Its trigger has fired at max; the escalation beyond F-19b, P1, not next | RK-4, S1P-PM48 |
| F-9 | A cheaper Phase 2 re-dispatch (halves or a fan-out cap). A spec change | S1P-A158 |
| F-11, amended | `check-failed`'s wording for an orchestrator that returned nothing (an enum change); Step F's text that the run-level `fail` also closes open `threats-md`, `trees` and `report` stages; `fail` printing the stages it swept; Step F's remedy telling a max overflow to lower the effort. Three witnesses (session one, a1, a2). About 0.3 d; P2 | S1P-A179, S1P-PM48 |
| F-12, amended | The SC-3 census's two classes, rule-3 departures and the inline programs, with T176 attempt 2's census (1 computation, 9 orientation) and US-4 #6 withheld; shipped views for the plan and baseline rows as alternatives. Closes when a later fixture run shows 0 computation and 0 programs | S1P-A164, S1P-PM43 |
| F-13 | MAESTRO re-derivation on carried findings; check first whether the baseline's layers came from the keyword algorithm; add G-6's max observation | S1P-PM48 |
| F-14 | Section 7 derived from the category rows. **Closed into F-19a** | S1P-A180 |
| F-15 | Report agents skip the MANDATORY reference reads (`narrative-templates.md` and the conditional ones): 0 reads of it across 35 agents on two builds | S1P-A168 |
| F-16 | Carry RESOLVED rows by reference (the joiner copies `component` and `threat`; the orchestrator writes `finding_id`, `last_risk_level`, `resolution_reason`); about 0.2 d. One RESOLVED row was paraphrased at T176 attempt 1, and one ended RESOLVED unvalidated at max a2 | S1P-A167, S1P-PM39 |
| F-17 | The orchestrator's tools don't match its contract: Claude Code 2.1.331 grants it no Grep or Glob (2 of 2 runs, plus a1 and a2 at max), though its spec and rule 3 name both, and the harness points to Bash `grep`. Needs a static or install-time declared-versus-granted tool check. Designed with F-12, before F-12's enforcement option | S1P-A170, S1P-PM43 |
| F-18 | Report inputs larger than one Read: 6 of 23 non-tree dispatches read 4% to 43% of their input. Roadmap duplicate `category_row` and `REPORT_SIZES` about 64 (0.15 d), section-unit projections (0.5 d), a planner guard at 80 KiB (0.1 d); about 0.75 d. Acceptance: 23 of 23 report agents read their whole input, which claims full report grounding | S1P-A171, S1P-PM43 |
| F-19a | Section 7 by intra-run reference, about 0.5 d plus live runs; absorbs F-14. First | S1P-A180 |
| F-19b | Phase 2 reports as writer-agent parts, NEW text cells by reference, about 3 to 4 d; absorbs F-10. Needs the PM's scope ruling (NG8, SV-2b) and a security review of the Write grant. The durable cure; P1 | S1P-A180, S1P-PM48 |
| F-10 | A hand-back that carries no report. **Closed into F-19b** | S1P-A180 |
| T132b, 1 | The Section 6 Total row (G-2); about 0.1 d | T132b section 10 |
| T132b, 2 | The `no-snapshot` scorer URI on a renamed source (G-3): accept a body line whose basename's snapshot is `architecture.md` when `samefile` or a digest equals the line's target, or have the scorer commands pass the line's path after their own check | T132b section 10 |

- **F-19's acceptance** (S1P-PM48): a real max run (every role at max on N of N responses) completes with no overflow and no compaction on the fixture, meets US-1b #1's gate and reaches the report, which claims R-28; the default run still meets the 800k criterion. A peak above 800k at max is recorded only. F-19b's guardrails: F-14 comes to the PM and stays acceptable only if Section 7's content is unchanged for adopters, and any bound on the orchestrator's own effort leaves the threat agents at the adopter's chosen effort.
- **Record only:** A2-3 cured (T1-5); the orchestrator's pattern-rule and Low-to-Note judgments at T176 (the architect checks them against the rules' text; if either departs, a clause joins the US-4 notes line); T2-6 (`category` missing; add it to F-15 if T131 showed it again, which it didn't reach).
- **Notes and runbook items from the rulings, not follow-ups:** the max limitation (S1P-PM46's wording, with the remedy "run again at the default effort in a new session with no override, into a fresh output directory"); the SC-3 and US-4 #6 limitation; the report narrative limitation; PyYAML as a PDF prerequisite; a renamed-source note for the scorers; T137's check of whether the kept `.tachi-build/` must be removed before the re-run.

## 14. Routing, and what W6′ takes from this gate

- **Nothing routes.** PM ruling 2 isn't triggered (highest rate 1.0%), so nothing returns to T134. TW-W (a), TW-D, TW-L1, TW-L3 and the default TW-CTX are clear. Every TW-L2 departure, US-4 #6, SC-3, check 8's non-tree half and R-28 is disposed by a PM ruling (S1P-PM40 to S1P-PM47) and carried by a follow-up. T161 doesn't fire. T134 already ruled (S1P-PM18, Path A) and has no open item. The bound is inside the re-trip point, so the PM gets an INFORM only (section 10's wording alignment).
- **T136** files section 13's follow-ups first (PM-T6), the architect numbering them. **T135** takes the PM's wording: US-1b #1's line (S1P-PM40), the tree-summary claim and the report-narrative limitation (S1P-PM41), the SC-3 and US-4 #6 limitation, the max limitation (S1P-PM46), S1P-PM26's limitations (the verified scale, near-duplicates, PyYAML), and S1P-A141's fixed-prompt line. #374's closing comment is one line: R-28 is open under F-19, and the max limitation is in the notes. **T137** takes the runbook entries (section 13), R-27's "Last validated" line from T132b, and T162's threshold. **T138** repeats section 11's freeze diff on the merge head and re-checks the bound under S1P-PM19's wording. **T139's** completion report states R-28 unmet with F-19's link, and the PRD-374 R-28 row isn't edited in PR 2.
- **Merge conditions under S1P-PM18 condition 3 and S1P-PM47:** T132b PASS (met); T133 records every check met or disposed (this record); the architect's S1P-A176 onward didn't reverse S1P-PM45 (a) to (c); the freeze (met); Step F's clause not taken, so no CI cycle owed to it.

## Hygiene

H1: no pytest or extractor ran, and no agent was dispatched; only file reads and two read-only git commands (`git log`, `git diff --stat`) in the worktree. Nothing outside this record was written, and nothing was committed. The one uncommitted change in the worktree, `tasks.md`, predates this record. H8: structure only; no path, real name or private value; adopters, clones and profiles appear as generic names, and the ruling files are named by their numbers.
