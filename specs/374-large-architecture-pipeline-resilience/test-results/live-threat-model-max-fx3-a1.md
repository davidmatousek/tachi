# T131 live run (part 1): `/tachi.threat-model` on the fixture, `--effort max`, FX‴ build, attempt 1 of 2 (W5′, session three, PR 2)

**Date:** 2026-12-20. **Install:** `v4.48.5-297-g81d1b475` (branch tip `81d1b475`, which carries C-1, S1P-A150, S1P-A153, S1P-A163's `tree_source` and S1P-A164's rule-3 text). **Inputs:** [live-threat-model-postcure-default-a2.md](live-threat-model-postcure-default-a2.md) (the default comparison, whose structure this record mirrors), [live-threat-model-max.md](live-threat-model-max.md) (section 4's trajectory points; the session-one max draw), [live-threat-model-default-a2.md](live-threat-model-default-a2.md) (the section numbering), [fx3-pr2.md](fx3-pr2.md), [contracts/part-files.md](contracts/part-files.md), tasks T131, T176, TW-CTX, TW-D and TW-L1 to TW-L3, S1P-A143, S1P-A150, S1P-A155, S1P-A159, S1P-A160, S1P-A163 to S1P-A175 and S1P-PM21, S1P-PM25, S1P-PM29 to S1P-PM44. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code **2.1.331** (macOS) with `--effort max` and `CLAUDE_CODE_EFFORT_LEVEL=max`, Python 3.14.4. **Attempt 1 of 2 at max on the post-cure build (S1P-A160, S1P-PM25).**

## Result

| Question | Result |
|---|---|
| Verdict | **FAIL: the orchestrator overflowed in Phase 4.** The API refused its request after the last three of 67 `threats-md` parts were written ("Prompt is too long"), before `reconcile` and the join. Step F ran with `check-failed` and ended the run. No `threats.md`, SARIF, report, chains or trees exist. This is attempt 1 of 2 at max on this build, and the first real max draw (every role at max) |
| Outputs | None. The run directory holds the architecture snapshot and `.tachi-build/` (briefs, 14 dispatch records, `phase1/`, `idmap.json`, `sections.json`, the run-level and `threats-md` plans, 67 part files). Baseline and adopter tracked files unchanged |
| TW-CTX | **Fires, and the context ran out.** The orchestrator's last accepted request was **949,908** tokens (the peak); it crossed 800k at the 40th part write; the refused request is estimated at about 966k. No compaction anywhere |
| S1P-A160's ten checks | Answered: 1, 2, 3, 4, 5, 7. Not reached (the run stopped before the join, chains, trees and report): 6 (staged part only), 8, 9 (Phase 2 only), 10. Met: 1, 2, 4, 5, 7. Not met: 3. Section 3 |
| Check 7 (S1P-A150), live | **Met.** The run-level `fail` closed the open `threats-md` stage: its record exists, `failed`, written in the same second as the run record. The session's own summary said the stage had no record; that came from a listing taken before `fail` ran (section 7) |
| Phase 2 | 14 planned, 14 `complete`, 0 re-dispatches, 0 `superseded`. 14 of 14 end with `TACHI-END` (3 of 3 zero-finding dispatches included). 14 of 14 read `finding-format-shared.md` before reporting. 171 findings returned, 163 survive as NEW (8 merged) |
| Carried rows | 816 of 816 UNCHANGED items staged in the **reference form**, 0 in the full form. Not joined, so the joiner's exit-4 clause wasn't reached |
| Wall time | **64.5 min** from submit to the orchestrator's last record (the main session's own timer: 1 h 6 m 11 s, to the end of Step F). The orchestrator ran 62.7 min. No stall: the longest gap in its transcript is 369 s, a 60k-token reasoning turn |
| Output tokens | **2,014,797**: main session (Opus 5.5) 24,934; orchestrator (Sonnet 5.5) 539,172; 14 threat agents 1,450,691. 1,253,201 of the agents' tokens and 282,337 of the orchestrator's are thinking |
| `/usage`, "Current week (all models)" | 35% before, 37% after |
| TW-L1, TW-D, TL-T4 | None fires. 66 min, one window; the longest Phase 2 dispatch took 1,040 s against TW-D's 45 min; no infrastructure interruption |
| SC-3 | **Not claimable.** Computation 0 of the orchestrator's 3 Bash calls, but the run stopped before the join and Phases 3.5 to 5, so it says nothing about them (section 6) |

## 1. The arrangement

- **Adopter.** A fresh clone of the fixture template, with the generic repo-local identity. Restore point "Add the fixture architecture and its synthetic baseline run directory (restore point, session three, FX‴ build)", above the install commit "Install tachi v4.48.5-297-g81d1b475". Clean before the run.
- **Build.** `<install clone>` detached at `81d1b475`. 182 of 182 installed files equal the blobs at that SHA (`fx3-pr2.md` G-4), and I re-checked the install commit's 182 paths against the install clone's tree at that SHA: 182 of 182 equal (mode and blob id).
- **Launch.** Claude Code 2.1.331 run directly, `DISABLE_AUTOUPDATER=1`, clean `env -i`, `SHELL=/bin/bash`, `CLAUDE_CODE_EFFORT_LEVEL=max` inside the `env -i` line and `--effort max`, no `--settings` (S1P-A159). The banner read "Opus 5.5 with max effort". Submitted 12:25:38 US Eastern (17:25:38Z). Every one of the 2,132 transcript records carries version 2.1.331.
- **The command.** `/tachi.threat-model`, no arguments. The main session ran 13 Bash calls, 2 Reads and 1 Agent call, and no Write or Edit.
- **Role tool lists (from `api-request-shape`, S1P-A173).** Orchestrator: `Read`, `Agent`, `Bash`, `Write`, `SubagentHandback` (and the harness's `advisor`): **no Grep, no Glob**, as S1P-A170 expects. The 14 threat agents: `Read`, `Glob`, `Grep`, `SubagentHandback`. The orchestrator made no refused Grep and no look-only shell command.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0, 1, 1.4, 1.5 | Baseline detected (the fixture's run directory). Presence check ok. `plan --stage threat-model` exit 0, `waves: []`, run-level plan `…dcd4388f3e48` |
| Step 2 | One `tachi-orchestrator` dispatch, in the background, at 12:27:26. The main session waited |
| Phase 0 and 1 | `baseline-index` (1 call; its 102 KB printout was kept in a file and Read in 3 ranges), 7 ranged Reads of the baseline, 14 Reads of the architecture, reference files, schemas and the output template. `phase1/inventory.json` (25 components, 36 data flows, 5 trust zones) and `phase1/dispatch.json` (25 rows) written once each. **13.0 min** (default attempt 2: 3.2 min) |
| Phase 2 | 1 wave of 14 dispatches, 1 `watch` (exit 0, `pending: []`). The agents ran 17.3 min batch time (first start to last end). The orchestrator wrote the last record 6.4 min after the last return, because one reasoning turn produced about 60k tokens first. 14 of 14 `complete` |
| Phase 3 | `idmap.json` (171 entries: 163 kept, 8 merged with `>`, 0 `=` or `~` matches to carried) and `sections.json`. `plan --stage threats-md`: **67 batches**, 1,324 units, `full_form` false. Its printout (57 KB) was kept in a file and Read in 3 ranges |
| Phase 4 | The orchestrator wrote **67 of 67 parts, all first attempts**, in 15 requests (22.8 min), then its next request was refused. It never ran `reconcile`, the join or any later stage |
| Step 2 routing | The orchestrator returned no text reply. The command's routing table sends "any other reply" to Step F with `--reason check-failed` |
| Step F | `fail --stage threat-model … --reason check-failed`: exit 0. It printed `TACHI THREAT-MODEL FAILED` with the remedy and the kept plan directory. The main session added the "orchestrator returned nothing" line, as the command says |

Exit codes seen: `plan` 0, `watch` 0, `fail` 0. **W-3:** no exit hit an "anything else" row, so the model's behaviour there isn't tested.

## 3. S1P-A160's ten checks (as S1P-A173 amends them)

| # | Check | Result |
|---|---|---|
| 1 | Install | **Met.** Build `v4.48.5-297-g81d1b475`, 182 of 182 files equal. The installed `orchestrator.md` holds the reference form (the "when to write an item in full" rule) and names `baseline-index` and S1P-A164's rule 3; `tachi-stage.py` holds the `baseline-index` subcommand and the run-level sweep (`_close_open_batch_stages`); `join-threats-md.py` is byte-equal to the blob. `git status` after the run: only the new run directory, untracked; `git diff HEAD` empty |
| 2 | Per-role effort | **Met, N of N max** (read from `effort` on every assistant response, deduplicated by message ID). Main session 18 of 18; orchestrator 64 of 64 (the 65th record is the harness's synthetic overflow message, which carries none); the 14 Phase 2 agents 189 of 189 (7 to 22 responses each); 0 other values. Models: main Opus 5.5, every other agent Sonnet 5.5. No tree or report agent ran |
| 3 | TW-CTX | **Not met.** Peak **949,908** (orchestrator), above 800k, and a request was refused with "Prompt is too long": 1 overflow, 0 compactions (0 `compact_boundary` or summary records in all 16 transcripts). Section 4 |
| 4 | Baseline reads | **Met.** Orchestrator: 7 Reads of the baseline `threats.md`, each with `offset` or `limit` (limits 40, 110, 130, 120, 80, 6 and 1; 486 distinct lines of 1,652, 29%). One Phase 2 agent (info-disclosure) read it twice, ranged (1 to 150 and 294 to 347), and ran 3 Greps on it; 5 agents ran a Glob on its directory. **0 whole-file Reads by any agent.** The shipped projection `baseline-index`: **1 call** |
| 5 | Census | **Answered.** Orchestrator Bash calls: 3 of 3 shipped-script (`baseline-index`, `watch`, `plan --stage threats-md`), **0 orientation, 0 computation**. 14 Agent calls, all typed roster agents, 0 substitutes; 0 program files written; 0 code hand-backs of 14. SC-3 isn't claimable from a failed run (section 6) |
| 6 | Carried fidelity | **Staged part only.** 816 of 816 UNCHANGED items in the reference form, 0 in the full form (section 8). The joiner's exit-4 clause and my comparison of the rendered rows were **not reached** (no `threats.md`) |
| 7 | S1P-A150, run-level `fail` closes open batch stages | **Met, live.** Section 7 |
| 8 | Report grounding (tree-bearing dispatches, S1P-A171) | **Not reached.** No tree or report dispatch ran |
| 9 | Attempt 2's record | **Phase 2 part met; the rest not reached.** S1P-A143's checks 2 to 4, 6 to 8: met for Phase 2 (sections 3 and 5). Check 9 (every stage after Phase 2 ran): not met, the run stopped in Phase 4. US-1b #1, #4, US-2 #1 and the fallback rates: not reached. US-4 #6 (S1P-A172's boundary, recorded only): 0 substitutes, 0 program files, 0 code hand-backs, 0 unshipped commands by the orchestrator |
| 10 | Phase 3a's similarity step | **Not recorded.** No `=` or `~` entry in `idmap.json`, and no `similarity step skipped` line in any artifact or transcript text. The orchestrator never produced its reply, which is where attempt 2 disclosed the skip. F-7 stands |

**S1P-A143's nine checks, for what ran.** Check 2: the 14 Phase 2 prompts equal `FIXED_PROMPT` with their own brief's path (14 of 14, checked against the installed module); each brief's and each record's `agent_type` equals the call's, each record's `prompt` equals the call's, and all 14 records pass `validate_dispatch_record`. Check 3: `finding-format-shared.md` was Read by all 14 before the hand-back, as the second tool call for 9, the third for 4 and the fourth for 1. Check 4: 14 of 14 `TACHI-END`, 0 `TACHI-OVERFLOW`; reasons 14 `complete`, 0 `no_end_marker`, 0 `agent_failed`, 0 `timed_out`. Check 7 (W-1): 25 dispatch rows for 25 inventory components, the same 25 names, each once. Check 8 (TW-D): longest dispatch 1,040 s, batch time 1,040 s. **W-2:** 14 of 14 briefs hold the output directory's `architecture.md`. **W-4:** not reached (the checks never ran).

## 4. TW-CTX: the trajectory and the overflow

Context is the request's input plus cache read plus cache creation, from the orchestrator's transcript, one value per request. "At a part write" is the context of the request that issued the write.

| Point | This run (FX‴, max) | T176 attempt 2 (FX‴, default) | T131 session one (pre-cure, max flag only) |
|---|---|---|---|
| First request | 49,423 | 49,557 | 48,430 |
| End of Phase 1 (the request that dispatches Phase 2's first wave) | 349,501 | 218,656 | 250,221 |
| End of Phase 2 (last dispatch record written) | 520,571 | 304,988 | 426,834 |
| End of Phase 3 (the `plan --stage threats-md` request) | 617,515 | 357,891 | 600,656 |
| First part write | 650,611 | 389,347 | 616,164 |
| Part writes, tenth by tenth | 7: 670,784 | 6: 389,347 | 6: 626,971 |
| | 14: 691,529 | 12: 405,680 | 13: 664,894 |
| | 20: 709,128 | 18: 425,670 | 18: 696,388 |
| | 27: 744,903 | 24: 436,092 | 24: 739,399 |
| | 34: 764,900 | 30: 450,900 | 31: 793,732 |
| | 40: **807,013** (first above 800k) | 36: 468,405 | 36: 829,035 |
| | 47: 831,426 | 42: 482,613 | 42: 872,051 |
| | 54: 862,344 | 48: 482,613 | 50: 883,635 |
| | 60: 911,755 | 54: 524,751 | 54: 923,779 |
| | 67: **949,908** (the peak) | 60: 543,485 | 60: 968,569 (peak) |
| After the part writes | **refused** | 556,475 | refused |
| Phases 3.5 to 5, to the end | not reached | 647,632 (the peak) | not reached |

Several part writes share one request (parts 1 to 5, 6 to 13, 14 to 17 and so on), so the ordinal shown is the first of its decile.

**The overflow.** The refused request followed the writes of the last three parts (B063 to B065), at 18:30:07Z. It would have carried about 949.9k plus that request's own 16.4k output, so about **966k**: 2k below the request the API accepted in session one (968,569). The limit therefore isn't a fixed count of these usage tokens. The refused request came before `reconcile`, so no part was checked.

**What finishing would have needed (an estimate, not a measurement).** Attempt 2 at the default added 91k after the join request (the join, chains, trees and report) for 488 findings. This run has 571. Scaled by findings that is about 107k, putting the peak near **1.07M**, about 10% above where it stopped. A fix has to remove roughly 110k or more from the orchestrator's context for this draw, plus headroom.

**Growth by phase** (orchestrator, requests as the table's points; output and thinking are the orchestrator's own tokens):

| Phase | This run: context | Output / thinking | T176 a2: context | Output / thinking |
|---|---|---|---|---|
| 1 (first request to the dispatch) | +300,078 | 131,799 / 107,586 | +169,099 | 32,720 / 11,601 |
| 2 (dispatch to the last record) | +171,070 | 21,812 / 8,916 | +86,332 | 12,254 / 724 |
| 3 (last record to the `plan` request) | +96,944 | 76,066 / 69,946 | +52,903 | 36,273 / 31,590 |
| 4 setup (`plan` to the first part write) | +33,096 | 2,474 / 1,712 | +31,456 | 2,881 / 1,122 |
| 4 parts (first to last part-writing request) | +299,297 | 290,573 / 93,936 | +154,138 | 146,409 / 31,769 |

**What the transcript shows behind each row** (apportioned only where it measures):
- **Phase 1** is +131k over T176's. The orchestrator's own output was 131.8k tokens, 107.6k of it thinking (T176: 32.7k, 11.6k); the tool results it read were 386 KB of text (reference files, ranged baseline reads and the persisted `baseline-index` printout). T176's reads are not re-measured here.
- **Phase 2** is +85k over T176's. The 14 hand-backs entered the orchestrator's context verbatim (14 of 14, checked by string match) and total 348 KB of text (the largest 45 KB), for 171 findings against 80.
- **Phase 3** held one turn of about 60k thinking tokens at 17:57:50 to 18:04:12 (the 369 s gap), before the last dispatch record was written. Phase 3's thinking was 69,946 tokens against T176's 31,590.
- **Phase 4** grew **4.5k tokens per part** (first to last part-writing request, over 66 parts), against 2.6k at the default and 6.2k in session one. In these 14 requests the context grew by 299k and the orchestrator's output was 291k, so almost all the growth is the parts and the reasoning that wrote them. Each part-writing request produced 14k to 30k output tokens, 0.2k to 12.6k of it thinking.
- **Part bytes.** 67 parts hold **526,096 bytes** (average 7,852; largest 28,202; smallest 456), against 278,269 in 60 parts (average 4,638) at the default. By item class (compact JSON length, same method on both runs): NEW items 374,119 bytes for 326 items (T176: 140,200 for 160); UNCHANGED items 88,314 for 816 (T176: 92,382 for 816); everything else 35,631 for 182 (T176: 38,880). **The whole increase is NEW items**: 2.0 times as many, and 1.3 times as long each. The reference form held the carried rows to the same size as at the default.

**Infrastructure interruptions (TL-T4):** none. No host sleep, no mid-stream cut-off, no prompt.

## 5. Phase 2's dispatches and times (TW-D)

Durations run from each agent's first record to its last, from its transcript. All 14 ran as background agents at spawn depth 2. Each ended with a hand-back call.

| Dispatch | Agent | Findings | Duration (s) | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 20 | 892 | 131,255 | 112,084 | 192,403 |
| dsp-002 | tampering | 19 | 984 | 144,698 | 124,945 | 241,119 |
| dsp-003 | repudiation | 20 | 696 | 104,158 | 87,943 | 128,853 |
| dsp-004 | info-disclosure | 21 | 1,040 | 149,712 | 129,271 | 244,568 |
| dsp-005 | denial-of-service | 26 | 664 | 103,790 | 84,546 | 77,305 |
| dsp-006 | privilege-escalation | 18 | 916 | 133,442 | 115,141 | 158,661 |
| dsp-007 | agent-autonomy | 12 | 1,013 | 147,630 | 130,891 | 241,871 |
| dsp-008 | tool-abuse | 14 | 950 | 140,828 | 123,199 | 213,099 |
| dsp-009 | human-trust-exploitation | 0 | 488 | 69,853 | 63,134 | 124,140 |
| dsp-010 | prompt-injection | 6 | 594 | 86,790 | 74,916 | 130,034 |
| dsp-011 | data-poisoning | 5 | 658 | 94,575 | 85,744 | 152,981 |
| dsp-012 | model-theft | 10 | 681 | 99,132 | 86,383 | 165,406 |
| dsp-013 | output-integrity | 0 | 185 | 27,546 | 22,501 | 75,215 |
| dsp-014 | misinformation | 0 | 119 | 17,282 | 12,503 | 63,517 |

The counts sum to 171 (124 STRIDE, 47 AI). Duration min, median and max: 119, 689 and 1,040 s (default attempt 2: 12, 46 and 71 s). Phase 2's output tokens: **1,450,691** (default: 87,142), 86% of them thinking. **TW-D doesn't fire:** no `timed_out` record; the longest dispatch was 17.3 min against TW-D's 45 min and 19% of `WATCH_SECONDS` (5,400 s). The largest depth-2 context was 244,568 (default: 56,375).

**Where the wall clock went:** Phase 1 13.0 min, Phase 2 23.8 min (17.3 min of it the agents' batch time, the rest the orchestrator's records and the 60k-token turn), Phase 3 1.6 min, the setup before the first part 1.5 min, part writing 22.8 min (to the refusal).

## 6. SC-3, structure only (US-4 #3, #6; S1P-A155's two classes)

| Check | Result |
|---|---|
| Orchestrator dispatches | 14, all typed roster agents at spawn depth 2, each once, in dispatch order. 0 `general-purpose` or other substitutes |
| Prompts | 14 of 14 equal their fixed line with the dispatch's own brief path |
| Watches | 1, for Phase 2's one wave |
| Program files written | 0. The orchestrator's 99 Writes are all `.json` under `.tachi-build/`: 14 briefs, 14 records, the inventory, the dispatch table, the ID map, the section manifest and 67 parts |
| Code hand-backs | 0 of 14. The only fences are `yaml` finding blocks (171 pairs) |
| **Orchestrator Bash calls: 3** | **Shipped-script 3** (`baseline-index`, `watch`, `plan`), **orientation 0, computation 0.** No redirect, pipe, filter, substitution or inline program. Default attempt 2 ran 24 (14 shipped, 9 orientation, 1 computation) |
| What the orchestrator didn't need | No Grep, Glob or look-only command: it inspected with ranged Reads of the baseline and of the persisted printouts, as rule 3 now says |
| Claim | **Not claimable.** The census is clean for what ran, but the run failed before `reconcile`, the join, `attack-chains.py`, the populator, `assemble-report.py` and every later script, so the 3 calls are only the start of a run (default attempt 2 ran 14 shipped scripts). A failed run isn't evidence for the claim. The main session's own Bash calls (13) are not the orchestrator's and are outside SC-3's census |

## 7. Check 7 (S1P-A150) live, and the fallback rates

**Fallback rates:** not reached (no chains or report).

**Did the run-level `fail` close the open `threats-md` stage?** Yes. Evidence, structure only:

| Item | State after the run |
|---|---|
| `.tachi-build/threat-model/current.json` and the run-level plan | Present. The run-level stage record exists: `failed`, error code `check-failed`, `finished_utc` 18:31:04Z, `outputs` `[]`, `undeclared_paths` `[]`, `warnings` `[]` |
| `.tachi-build/threats-md/current.json` | Present, naming plan `…c6822ba82866` (left in place for diagnosis, as the plan directory is) |
| `.tachi-build/threats-md/<plan>/stage-record.json` | **Present.** `failed`, error code `check-failed`, `finished_utc` **18:31:04Z (the same second as the run record)**, `counts` `{units: 1324}`, `batches` planned 67, dispatched 67, done 0, retried 0, split 0, exhausted 0, `outputs` `[]`, `warnings` `[]`. File mtimes of the two records are equal to the second |
| `trees` and `report` stages | No pointer exists, so the sweep had nothing to close |
| Parts and inputs of the `threats-md` plan | 67 parts, 67 inputs kept; `preimage` empty (a batch stage takes no snapshot) |

**How the shipped code finds open stages** (install clone, `scripts/tachi-stage.py`): `fail_stage` for the run-level stage calls `_close_open_batch_stages`, which visits `threats-md`, `trees` and `report` in turn. For each it reads the stage's `current.json` pointer under the run; if there is no pointer, or the plan already has a stage record, it skips it. Otherwise it computes the plan's digest from the plan file, holds the plan to `trusted_plan`'s checks (inputs and batch inputs unchanged), and writes the stage's `failed` record as `fail --stage <it>` would. A plan that fails the checks is refused with the warning `open-stage-not-closed:<stage>`, and the sweep goes on. This run produced no such warning.

**Why the session said otherwise.** Its summary read "the plan for the `threats.md` step has no failure record of its own... the command's failure step only closes the report stage and the whole run". It had listed the plan directory at 18:30:56Z, **before** `fail` ran at 18:31:04Z (no record then), and it didn't list it again. The command's Step F text does say only that item 1 ends the report stage and item 2 ends the run, and the `fail` printout names only the run record (`moved`, `restored`, `record`); neither mentions the sweep. So the sweep is invisible to a main session that goes by the command text and the printout.

**Classification: the expected design, working as S1P-A150 intended; not a shipped defect.** One small contract gap, for the architect: Step F's text doesn't say that item 2 also closes open batch stages, and `fail`'s printout doesn't list the stages it swept, so the main session's report of the run's state was wrong while the disk state was right. Both are text or print changes, not behaviour.

**What the record's counts show.** `done` is 0 and `dispatched` is 67 because only `reconcile` marks a part done, and it never ran, although all 67 part files exist. The record's counts are the plan's, as designed.

## 8. Carried rows staged, and the Phase 2 whole-report check

**Carried rows, as staged (check 6, the part that can be answered).**

| Measure | Result |
|---|---|
| UNCHANGED items in the reference form | **816 of 816** (408 category-table items and 408 Section 7 items) |
| UNCHANGED items in the full form | **0** (`full_form` was false for all 67 batches) |
| NEW items | 326 (163 per table), all in the full form |
| UPDATED, RESOLVED | 0 of each |
| Independent check (my parser of the baseline's tables, finding IDs compared in their canonical spelling, `AGP-01` as `AGP-1`) | The staged UNCHANGED IDs equal the baseline's: **408 of 408** in the category tables and 408 of 408 in Section 7 |
| MAESTRO layer against the baseline | **181 of 408** carried rows hold a layer different from the baseline's, **111** of them `Unclassified` (8 of the 25 components are Unclassified in the inventory). The category table and Section 7 agree for 408 of 408. T176 attempt 2 carried the baseline's layers (0 of 408 different); T130 attempt 2 and session one did not (180 of 407). Recorded as the orchestrator's behaviour (Phase 1a's re-inheritance), not a defect |
| Rendered rows, the exit-4 clause | **Not reached.** The cells the joiner copies were never rendered |

**The Phase 2 whole-report check, for the 14 `complete` records** (my parser, in the YAML layout the agents used):

| Check | Result |
|---|---|
| The delivered block equals the agent's own hand-back, character for character | **14 of 14**, the 44,892-character one included. No report arrived cut |
| `count` equals the number of finding blocks | 14 of 14 (171 in all) |
| `local_ids` equal the IDs in the report, in order | 14 of 14, each ID once |
| Each counted finding carries the canonical required fields (`id`, `category`, `component`, `threat`, `likelihood`, `impact`, `risk_level`, `mitigation`) | **171 of 171** (default attempt 2: 13 of 14 dispatches) |
| AI-category findings carry `references` | all 47. STRIDE findings carry them too (124 of 124) |
| Every report ends with `TACHI-END` | 14 of 14 |

## 9. Tokens and wall clock

Output tokens by response, deduplicated by message ID (thinking as the usage field reports it, included).

| Role | Model | Agents | Responses | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|---|
| main session | Opus 5.5 | 1 | 18 | 24,934 | 14,051 | 99,481 |
| `tachi-orchestrator` | Sonnet 5.5 | 1 | 64 | 539,172 | 282,337 | **949,908** |
| 14 threat agents (Phase 2) | Sonnet 5.5 | 14 | 189 | 1,450,691 | 1,253,201 | 244,568 |
| **Total** | | 16 | 271 | **2,014,797** | 1,549,589 | |

For comparison, the default run on the same build (T176 attempt 2) had an orchestrator at 260,413 output tokens (79,345 thinking) over 129 requests, and 814,530 output tokens in all. The max run's orchestrator took half the requests and 2.1 times the output.

- **Wall clock:** submit 12:25:38 ET; the orchestrator's records run from 12:27:26 to 13:30:07 (3,761 s); Step F ended 13:31:44; the main session's last record is at 13:32:17. The session printed "Brewed for 1h 6m 11s".
- **`/usage`, "Current week (all models)":** 35% before, 37% after.

## 10. The session's own caveats, and what else the run showed

| # | Observation | Class | Judgment |
|---|---|---|---|
| 1 | The main session's final summary says the `threats-md` stage "has no failure record". It does (section 7) | **session** (a report error, not a run error) | The orchestrating session's pre-read repeated it. The disk shows the record. No follow-up on the shipped code; the text gap is item A1-3 |
| 2 | Response counts differ from the pre-read's (main 47, orchestrator 114, Phase 2 agents 26 to 89 each) | **method** | Those count transcript records. Streaming writes several records per response. This record counts responses by message ID (main 18, orchestrator 64, agents 7 to 22) and every one of them is max |
| 3 | One Phase 2 agent (info-disclosure) Read the baseline twice (ranged) and Grepped it 3 times; 5 agents Globbed its directory | **design** | Not an SC-3 matter and not a whole-file read. The briefs don't name the baseline's path; recorded for F-18's non-tree reads |
| 4 | The 171 findings became 163: 8 are `>` merges in `idmap.json` (7 agent-autonomy, 1 model-theft) | **design** | The orchestrator merged them in Phase 3. No `=` or `~` entry exists, so Phase 3a matched none to the carried set |
| 5 | The orchestrator wrote all 67 parts before checking any | **design** | The contract has it write them and then `reconcile` once (item O-β). Nothing in the context was checked, so no part is known to validate. This record doesn't claim they would |
| 6 | The orchestrator's Phase 3 contained one reasoning turn of about 60k tokens | **agent** | It is 11% of the orchestrator's output tokens and 21% of its thinking. It happened between the last Phase 2 return and the last record write |

Nothing in this table breaks a claimed acceptance check: none is claimed.

## 11. Findings and proposed follow-ups

| # | Finding | Proposed follow-up |
|---|---|---|
| A1-1 | TW-CTX fires and the context runs out at max: peak 949,908 and a refusal at about 966k. The orchestrator holds the Phase 2 hand-backs verbatim (348 KB), its own reasoning (282k tokens of thinking) and every NEW part it writes (526 KB across 67 parts; the carried rows are by reference and cost 88 KB). The run would have needed about 1.07M | For the architect and PM (section 12). SV-1 and the other levers are theirs. Attempt 2 is running and decides S1P-PM21's outcome |
| A1-2 | Growth is in **NEW findings and thinking**, not in carried rows: UNCHANGED part bytes equal the default's (88k against 92k), while NEW part bytes are 2.7 times larger (374k against 140k) and Phase 1's own output is 4 times larger | Put the same measure on attempt 2, and on T176's: whether the NEW count (163 against 80) or the effort drives the gap can't be separated from one draw each |
| A1-3 | Step F's text doesn't say that item 2's `fail` also closes the open batch stages, and `fail`'s printout lists no swept stage | A text line in Step F, and optionally a `swept` list in the printout. No behaviour change. The session's wrong summary came from this |
| A1-4 | S1P-A150 works as designed on a live run | None. Close the live gap on the offline-only note |
| A1-5 | The carried MAESTRO layers changed again (181 of 408; T176 attempt 2 carried them) | Recorded for T133 with T176's difference. Not a defect by the earlier ruling |
| A1-6 | A 6.4 min Phase 3 reasoning turn (about 60k tokens) after the last Phase 2 return | Informational |

## 12. For the architect and the PM

**Architect**
1. **The overflow's cause.** NEW findings written in full, plus max-effort thinking in Phase 1 (+131k over the default) and Phase 3. Rule whether a change on the orchestrator's side (what it holds in context, or how NEW items are staged) is wanted before attempt 2's result, or after.
2. **Step F's text and `fail`'s printout (A1-3).** Say that item 2 also closes the open batch stages.
3. **The refused size.** The API refused at about 966k, below the 968,569 it accepted in session one. If a design depends on a fixed limit, don't take 968k as it.

**PM**
1. **S1P-PM21's pre-set outcomes.** This attempt is an overflow with no compaction. R-28 isn't claimed here. A pass on attempt 2 with no overflow claims R-28; a pass above 800k still claims it; **overflow or compaction on both max attempts goes to the PM before merge, with both trajectories**, and this record holds the first. Attempt 2 is running in its own clone and is untouched by this analysis.
2. **The budget.** Attempt 1 of 2 at max on the post-cure build is used (S1P-A160, S1P-PM25). TW-L1 doesn't fire (66 min, one window); TL-T4 saw no interruption.

## 13. For T133

- Record TW-CTX at max (overflow, attempt 1, peak 949,908), TW-D (clear), TW-L1 (clear) and the weekly usage figures, with attempt 2's result.
- Check 7 is now met live (section 7), so the offline-only note can go.
- This record keeps counts and structure only (H8). The census (every orchestrator call, the 14 agents' tool counts and each part write's context) is in a private file. The run's output directory and transcripts stay where they are.
