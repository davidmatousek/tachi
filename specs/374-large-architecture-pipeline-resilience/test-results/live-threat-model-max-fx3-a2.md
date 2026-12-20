# T131 live run (part 1): `/tachi.threat-model` on the fixture, `--effort max`, FX‴ build, attempt 2 of 2 (W5′, session three, PR 2)

**Date:** 2026-12-20. **Install:** `v4.48.5-297-g81d1b475` (the same build as attempt 1). **Method and inputs:** as [live-threat-model-max-fx3-a1.md](live-threat-model-max-fx3-a1.md) (called "a1" below), whose section numbering this record keeps. Where a measure is identical to a1's, this record cites a1 and gives the figure only. **Run:** one live `/tachi.threat-model`, baseline-aware, Claude Code **2.1.331** (macOS), `--effort max` and `CLAUDE_CODE_EFFORT_LEVEL=max`. **Attempt 2 of 2 at max on the post-cure build, and the last (S1P-A160, S1P-PM25).**

## Result

| Question | Result |
|---|---|
| Verdict | **FAIL: the orchestrator overflowed in Phase 4, again.** The API refused its request after 59 of 69 `threats-md` parts were written ("Prompt is too long"), before `reconcile` and the join. Step F ran with `check-failed` and ended the run. No `threats.md`, SARIF, report, chains or trees exist; the run directory holds only the snapshot and `.tachi-build/` (14 briefs, 14 records, `phase1/`, `idmap.json`, `sections.json`, both plans, 59 parts); baseline and tracked files unchanged |
| TW-CTX | **Fires, and the context ran out.** Last accepted request **965,864** (the peak); 800k crossed at the part-writing request that issued part 26 of 59; the refused request is estimated at about **975k**. No compaction anywhere |
| S1P-A160's ten checks | Met: 1, 2, 4, 7 (check 7 live: the run-level `fail` closed the `threats-md` stage in the same second; the session's summary said otherwise, section 7). Phase 2: 14 of 14 `complete`, 177 NEW findings; 546 carried items staged by reference, 0 in full. Answered, not met: 3. Answered: 5. Staged part only: 6. Not reached: 8, 9 (Phase 2 part met), 10. Section 3 |
| S1P-PM21 | **Overflow on both max attempts.** The outcome is "to the PM before merge, with both trajectories": section 12 |
| Wall time | **66.5 min** from submit to the session's last record (the session printed 1 h 6 m 33 s). The orchestrator ran 63.7 min. No stall: the longest gap is 369 s |
| Output tokens | **2,034,658**: main session (Opus 5.5) 20,436; orchestrator (Sonnet 5.5) 532,460; 14 threat agents 1,481,762. 1,281,245 of the agents' tokens and 317,872 of the orchestrator's are thinking |
| `/usage`, "Current week (all models)" | 37% before, 40% after |
| TW-L1, TW-D, TL-T4 | None fires. 66.5 min, one window; longest Phase 2 dispatch 1,120 s against TW-D's 45 min; no infrastructure interruption |
| SC-3 | **Not claimable.** Computation 0 of the orchestrator's 5 Bash calls, but the run stopped before the join and Phases 3.5 to 5 (section 6) |

## 1. The arrangement

- **Adopter.** A fresh clone of the fixture template (`<adopter w5p4-t131-max-a2>`), generic repo-local identity, restore point "Add the fixture architecture and its synthetic baseline run directory (restore point, session three, FX‴ build)" above the install commit "Install tachi v4.48.5-297-g81d1b475". Clean before the run.
- **Build and launch.** `<install clone>` detached at `81d1b475`; the install commit's 182 paths equal the tree at that SHA (mode and blob id). Launch as a1 (clean `env -i`, `CLAUDE_CODE_EFFORT_LEVEL=max` inside it, `--effort max`, no `--settings`); banner "Opus 5.5 with max effort". Submitted 13:32:47 US Eastern (18:32:47Z).
- **The command.** `/tachi.threat-model`, no arguments. The main session ran 14 Bash calls, 1 Read and 1 Agent call, no Write or Edit. Nine of the 14 Bash calls came before the dispatch (look-only `ls`, `grep`, `head`, `find`; one `plan`, one `cp`) and five after, outside SC-3's census.
- **Role tool lists (from `prompt_snapshot`, S1P-A173).** Orchestrator: `Read`, `Agent`, `Bash`, `Write`, `SubagentHandback`; no Grep or Glob (S1P-A170). The 14 threat agents: `Read`, `Glob`, `Grep`, `SubagentHandback` (14 of 14).

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0 to 2 | Baseline detected; `plan --stage threat-model` exit 0 (stage started 13:33:13); one background `tachi-orchestrator` dispatch at 13:33:47 |
| Phase 0 and 1 | Two `ls -la … \| head` calls in the first request (orientation), `baseline-index` once (its 106 KB printout was Read whole), 11 ranged Reads of the baseline, Reads of references, schemas and the template. `inventory.json` (25 components, 36 flows, 5 zones) and `dispatch.json` (25 rows). **10.9 min** (a1 13.0; default a2 3.2) |
| Phase 2 | 1 wave of 14, 1 `watch` (exit 0). Agents' batch time 18.7 min (first start to last end). 14 of 14 `complete` |
| Phase 3 | `idmap.json` (177 entries, all NEW) and `sections.json`. The orchestrator Read `join-threats-md.py` and 140 lines of `check-threat-model.py` (shipped-script source). `plan --stage threats-md`: **69 batches**, 1,352 units, `full_form` false. **10.7 min** (a1 1.6): three reasoning turns of 22k, 18k and 67k tokens |
| Phase 4 | **59 of 69 parts written, all first attempts**, in 23 requests (20.1 min). B058 to B067 (the last ten Section 7 action parts) were never written. B068 and B069 (summary parts) were written early. The next request was refused. `reconcile`, the join and every later stage never ran |
| Step F | `fail --stage threat-model … --reason check-failed`: exit 0, printed `TACHI THREAT-MODEL FAILED` with the remedy and the kept plan directory |

Exit codes: `plan` 0, `watch` 0, `fail` 0 (**W-3:** none hit an "anything else" row).

## 3. S1P-A160's ten checks (as S1P-A173 amends them)

| # | Check | Result |
|---|---|---|
| 1 | Install | **Met.** 182 of 182. The installed `orchestrator.md` holds the reference-form rule ("An UNCHANGED finding is written by reference", "When to write an item in full") and names `baseline-index` (3 mentions) and the new rule 3; `tachi-stage.py` holds `baseline_index` and `_close_open_batch_stages`; `join-threats-md.py` documents the exit-4 carried-cell clause. `git status` after the run: only the new run directory, untracked; `git diff HEAD` empty |
| 2 | Per-role effort | **Met, N of N max** (every assistant response, by message ID). Main 17 of 17; orchestrator 74 of 74 (the 75th record is the harness's synthetic overflow message, which has none); 14 Phase 2 agents 184 of 184 (5 to 24 each); 0 other values. Main Opus 5.5, every other agent Sonnet 5.5 |
| 3 | TW-CTX | **Not met.** Peak **965,864**, above 800k, and a request refused: 1 overflow, 0 compactions (0 `compact_boundary` or summary records in all 16 transcripts). Section 4 |
| 4 | Baseline reads | **Met.** Orchestrator: 11 Reads of the baseline `threats.md`, all with `offset` and `limit` (408 distinct lines of 1,652, 25%). Two Phase 2 agents Read it, ranged (info-disclosure 5 times, tampering 4) and Grepped it (4 in all); 9 agents Globbed its directory. **0 whole-file Reads.** `baseline-index`: **1 call** |
| 5 | Census | **Answered.** Orchestrator Bash 5: **3 shipped-script, 2 orientation, 0 computation.** 14 Agent calls, all typed roster agents, 0 substitutes; 0 program files; 0 code hand-backs. Section 6 |
| 6 | Carried fidelity | **Staged part only.** 546 UNCHANGED items in the reference form, 0 in the full form (section 8). Joiner exit-4 clause and rendered-row comparison **not reached** |
| 7 | S1P-A150 | **Met, live.** Section 7 |
| 8 | Report grounding | **Not reached.** No tree or report dispatch |
| 9 | Attempt 2's record | **Phase 2 part met; the rest not reached.** S1P-A143's checks 2 to 4, 6 to 8 met for Phase 2; check 9 not met (stopped in Phase 4). US-1b #1, #4, US-2 #1, fallback rates: not reached. US-4 #6 (recorded only): 0 substitutes, 0 program files, 0 code hand-backs |
| 10 | Phase 3a similarity step | **Not recorded.** `idmap.json` holds no `=` or `~` entry and no line says `similarity step skipped`; the orchestrator never replied. F-7 stands |

**S1P-A143's checks, for what ran.** Check 2: 14 of 14 prompts equal `FIXED_PROMPT` with their own brief path (checked against the installed module), each record's `agent_type` and `prompt` equal the call's. Check 3: `finding-format-shared.md` Read before the hand-back by 14 of 14 (second tool call for 11, third for 3). Check 4: 14 of 14 `TACHI-END`; reasons 14 `complete`. Check 7 (W-1): 25 dispatch rows, the same 25 names as the 25 inventory components, each once. Check 8: longest dispatch 1,120 s. **W-2:** 14 of 14 briefs hold the output directory's `architecture.md`. **W-4:** not reached.

## 4. TW-CTX: the trajectory and the overflow

Method as a1 section 4. The a1, T176 and session-one columns are a1's table (I recomputed a1's from its transcript and it agrees).

| Point | **This run (a2)** | a1 (FX‴, max) | T176 a2 (FX‴, default) | T131 session one (pre-cure, max flag) |
|---|---|---|---|---|
| First request | 49,388 | 49,423 | 49,557 | 48,430 |
| End of Phase 1 (dispatch of the first wave) | 330,948 | 349,501 | 218,656 | 250,221 |
| End of Phase 2 (last dispatch record) | 514,491 | 520,571 | 304,988 | 426,834 |
| End of Phase 3 (`plan --stage threats-md` request) | 648,520 | 617,515 | 357,891 | 600,656 |
| First part write | 692,564 | 650,611 | 389,347 | 616,164 |
| Part writes (selected tenths) | 6: 709,636 | 7: 670,784 | 6: 389,347 | 6: 626,971 |
| | 18: 764,345 | 20: 709,128 | 18: 425,670 | 18: 696,388 |
| | 30: 817,690 (**first above 800k**: the request issuing parts 26 and 27, at 804,919) | 34: 764,900 | 30: 450,900 | 31: 793,732 |
| | 36: 871,428 | 40: 807,013 (first above 800k) | 36: 468,405 | 36: 829,035 |
| | 48: 910,361 | 54: 862,344 | 48: 482,613 | 50: 883,635 |
| | 59 (last): **965,864** (the peak) | 67: 949,908 (peak) | 60: 543,485 | 60: 968,569 (peak) |
| After the part writes | not reached (10 parts unwritten) | refused | 556,475 | refused |
| Phases 3.5 to 5 | not reached | not reached | 647,632 (peak) | not reached |

Part ordinals are in write order. a2's 800k crossing came 14 parts earlier than a1's (part 26 of 59 against 40 of 67) because it began part writing 42k higher (692,564 against 650,611).

**The overflow.** The refused request followed the write of B057 (request 73, 9,326 output tokens), at 14:38:03 ET. It would have carried 965,864 + 9,326 + about 0.2k of results, so about **975k**. The three refusals/acceptances so far sit close together: accepted 968,569 (session one), refused at an estimated 966k (a1) and 975k (a2). The limit is therefore near 0.97M in these usage counts and isn't a fixed number. Minute-watcher's last sample (951,577 at 14:37:58) predates the last request; the figure here is from the transcript.

**What finishing would have needed (an estimate, not a measurement).** Ten parts (B058 to B067: 389 Section 7 items, 121 NEW and 268 carried) were unwritten. At the Section 7 item sizes the written parts show (NEW 1,086 bytes, reference 111 bytes), they hold about 161 KB; at this run's 2.45 bytes per non-thinking output token that is about 66k tokens (up to 107k if thinking returned to its earlier share). Writing them brings the context to about **1.04M to 1.08M**. The step after the parts (reconcile, join, chains, trees, report) added 91k at T176 attempt 2 for 488 findings; this run has 585 (177 NEW, 407 carried, 1 RESOLVED), so about 109k. **Estimated peak: about 1.15M (range 1.15M to 1.19M)**, 19% to 23% above the 0.97M the API took, so about 180k to 220k has to come out of the orchestrator's context. a1's equivalent (same method) is about 1.07M, 100k above.

**Growth by phase** (orchestrator; output and thinking are its own tokens; method as a1 section 4):

| Phase | a2 context | a2 output / thinking | a1 context | a1 output / thinking | T176 a2 context | T176 a2 output / thinking |
|---|---|---|---|---|---|---|
| 1 (first request to the dispatch) | +281,560 | 109,607 / 84,730 | +300,078 | 131,799 / 107,586 | +169,099 | 32,720 / 11,601 |
| 2 (dispatch to last record) | +183,543 | 25,029 / 11,269 | +171,070 | 21,812 / 8,916 | +86,332 | 12,254 / 724 |
| 3 (last record to `plan`) | +134,029 | 114,489 / 108,050 | +96,944 | 76,066 / 69,946 | +52,903 | 36,273 / 31,590 |
| 4 setup (`plan` to first part) | +44,044 | 8,737 / 7,729 | +33,096 | 2,474 / 1,712 | +31,456 | 2,881 / 1,122 |
| 4 parts (first to last part request) | +273,300 | 265,272 / 104,357 | +299,297 | 290,573 / 93,936 | +154,138 | 146,409 / 31,769 |

**Where the context went** (a2 against a1 and T176 a2):
- **At the peak, a2 is 54% the orchestrator's own output** (523k tokens before the peak, 316k of it thinking), **41% tool results and hand-backs** (393k) and 5% the starting prompt. a1 at its peak: 55% output (523k; 282k thinking), 40% results (378k). T176 a2 at its own peak: 40% output (259k; 79k thinking), 52% results (339k). **Against the default, the extra is output, and thinking is 90% of it** (+237k thinking of +264k output); results grew by 39k to 54k.
- **Phase 2 hand-backs** entered the context verbatim: 14 reports, 367 KB (largest 53 KB) for 177 findings (a1: 348 KB, 171). 13 arrived whole in the message, checked against each agent's own hand-back (whitespace-insensitive). The largest arrived as a 2.9 KB preview and the orchestrator Read the persisted file whole (56.6 KB). Phase 1's reads were 387 KB (a1: 386 KB); three whole-file Reads of persisted printouts (baseline-index 106 KB, plan 55 KB, one report 57 KB) and two shipped-script sources (46 KB) make up 264 KB of the 564 KB of Read results; the plan Read hit the harness cap (27,061 tokens, 1,547 of 1,971 lines) and needed a second, ranged Read.
- **Phase 3** is the biggest change from a1: +37k context and +38k thinking (108k against 70k): a 22k-token turn, an 18k-token turn and a 67k-token turn (the ID map's write).
- **Phase 4** grew **4.7k per part** (first to last part-writing request, over 58 parts), a1 4.5k, T176 2.6k, session one 6.2k.
- **Part bytes.** 59 parts hold **412,943 bytes** (average 6,999; largest 22,233; smallest 456) against 526,096 in 67 (a1) and 278,269 in 60 (T176). By class (same method as a1): NEW 287,614 bytes for 233 items (**1,234 per item**; a1 1,148, T176 876); UNCHANGED 57,836 for 546 (106 per item; a1 108, T176 113); other 44,742 for 184. **All 354 NEW items (177 findings, each in a category table and again in Section 7) would hold about 419 KB, 73% of the parts; the carried rows about 88 KB, 15%** (a1: 71% and 17%; T176: 50% and 33%).

**The main session's guess (the baseline's size) does not hold:** the baseline costs this orchestrator its 387 KB of Phase 1 reads (same as a1 and at the default) and 88 KB of reference rows; the growth is NEW findings and thinking.

## 5. Phase 2's dispatches and times (TW-D)

All 14 ran as background agents at spawn depth 2; each ended with a hand-back call.

| Group | Agents | Findings | Duration (s) | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|---|
| STRIDE (spoofing, tampering, repudiation, info-disclosure, denial-of-service, privilege-escalation) | 6 | 132 | 778 to 1,120 | 799,853 | 678,619 | 259,840 |
| Agentic and LLM with findings (agent-autonomy, tool-abuse, human-trust, prompt-injection, data-poisoning, model-theft) | 6 | 45 | 465 to 984 | 637,567 | 565,840 | 233,595 |
| Zero-finding (output-integrity, misinformation) | 2 | 0 | 101 to 199 | 44,342 | 36,786 | 62,326 |

Sum 177 (STRIDE 132, AI 45). Duration min, median, max: 101, 781 and 1,120 s. Phase 2 output: **1,481,762** tokens, 86% thinking (a1: 1,450,691; default: 87,142). **TW-D doesn't fire** (1,120 s against 45 min; no `timed_out`). Largest depth-2 context 259,840.

## 6. SC-3, structure only (US-4 #3, #6; S1P-A155's two classes)

| Check | Result |
|---|---|
| Dispatches | 14, all typed roster agents at depth 2, each once. 0 substitutes. Prompts: 14 of 14 equal their fixed line with the dispatch's own brief path. 1 watch |
| Program files, code hand-backs | 0 and 0 of 14. The orchestrator's 91 Writes are all `.json` under `.tachi-build/` (14 briefs, 14 records, inventory, dispatch table, ID map, section manifest, 59 parts) |
| **Orchestrator Bash calls: 5** | **Shipped-script 3** (`baseline-index`, `watch`, `plan`), **orientation 2**, **computation 0.** The two orientation calls are `ls -la` piped to `head`, in the first request, before any shipped call. Rule 3's text names no `ls` and bans a pipe, so they are off the contract but not computation (S1P-A155: a look-only command). a1 ran none. No redirect, filter, substitution or inline program |
| Other off-contract inspection | Two Reads of shipped-script source (`join-threats-md.py`, `check-threat-model.py`), and three Reads of persisted printouts without `offset` or `limit` where rule 3 says "with `offset` and `limit` when it is large". Recorded, not computation |
| Claim | **Not claimable.** The census is clean of computation for what ran, but the run failed before `reconcile`, the join, `attack-chains.py`, the populator and `assemble-report.py` |

## 7. Check 7 (S1P-A150) live, and the fallback rates

**Fallback rates:** not reached. **Did the run-level `fail` close the open `threats-md` stage? Yes**, as in a1 (the code path is a1 section 7's; I re-read the install clone's `fail_stage`):

| Item | State after the run |
|---|---|
| Run-level stage record | `failed`, `check-failed`, `finished_utc` 19:38:45Z, `outputs` `[]`, `warnings` `[]` |
| `.tachi-build/threats-md/<plan>/stage-record.json` | **Present**, `failed`, `check-failed`, `finished_utc` **19:38:45Z, the same second**; mtimes of the two records equal to the second. `counts` `{units: 1352}`; `batches` planned 69, dispatched 69, done 0, retried 0, split 0, exhausted 0; `outputs` `[]` |
| Plan state | 69 of 69 entries `pending`, attempt 1; 59 part files; no `trees` or `report` pointer to sweep; retry budget used 0 of 138 |

**Why the session said otherwise.** Its summary: the plan "has no stage record … Step F only ends the run-level plan, so I didn't touch it". It listed the output directory at 19:38:19 and 19:38:32, **before** `fail` ran at 19:38:43, and never listed it again. This is the second run with the same wrong summary, from the same two causes (a1 A1-3): Step F's text doesn't say that item 2 also closes open batch stages, and `fail`'s printout lists no swept stage (`moved`, `restored`, `record` only; the sweep's return value reaches the record's `warnings`, empty here). **Classification: the expected design, working; not a shipped defect.** The contract gap in a1 (A1-3) stands and now has two witnesses.

## 8. Carried rows staged, and the Phase 2 whole-report check

| Measure | Result |
|---|---|
| UNCHANGED items in the reference form | **546 of 546** (407 category-table items, 139 Section 7 items; 268 Section 7 items sit in the unwritten parts) |
| UNCHANGED items in the full form | **0** (`full_form` false for all 69 batches) |
| NEW items staged | 233 of 354 (all full form); UPDATED 0; RESOLVED 1 (a carried baseline finding the orchestrator ended; a1 had none), in full form |
| Independent check (exit-4 clause and rendered rows **not reached**; my parser of the baseline's tables, IDs in their canonical spelling) | Staged category-table UNCHANGED IDs: **407 of 407** are baseline rows; the one baseline row not staged is the RESOLVED one. Section 7: 139 of 139 are baseline rows |
| MAESTRO layer against the baseline | **180 of 407** carried rows hold a layer different from the baseline's, **110** of them `Unclassified`; category table and Section 7 agree for 139 of 139. The same as a1 (181 of 408) and T130 attempt 2 (180 of 407); T176 attempt 2 carried them (0). Recorded, not a defect by the earlier ruling |

**Phase 2 whole-report check (14 `complete` records, my parser):** every report ends with `TACHI-END` 14 of 14; `count` equals the number of finding blocks 14 of 14 (177 in all); `local_ids` equal the IDs in the report, in order, 14 of 14; every counted finding carries the eight canonical required fields **177 of 177**; the delivered text equals the agent's own hand-back 13 of 14 whole-in-message plus the 14th Read whole from its persisted file. No report arrived cut.

## 9. Tokens and wall clock

Output tokens by response, deduplicated by message ID (thinking included).

- Main session (Opus 5.5): 17 responses, 20,436 output tokens (10,288 thinking), peak context 99,697.
- `tachi-orchestrator` (Sonnet 5.5): 74 responses, 532,460 (317,872 thinking), peak **965,864**.
- 14 threat agents (Sonnet 5.5): 184 responses, 1,481,762 (1,281,245 thinking), peak 259,840.
- **Total 275 responses, 2,034,658 output tokens** (1,609,405 thinking).

a1: 2,014,797 in all; a2's orchestrator took 10 more responses than a1's for 1% fewer tokens, and wrote 59 parts to a1's 67.

- **Wall clock:** submit 13:32:47 ET; orchestrator records 13:34:20 to 14:38:03 (3,822 s); `fail` at 14:38:43; the main session's last record 14:39:15. "Baked for 1h 6m 33s".
- **`/usage`:** 37% before, 40% after (a1: 35% to 37%).

## 10. The session's own caveats, and what else the run showed

- **Method.** The pre-read said "all 67 batches (B001 to B067) had written part files". The plan has 69 batches and 59 parts exist (the main session's own summary says 59 of 69). The disk is the record.
- **Session.** The summary says the `threats-md` plan has no stage record. Section 7: it does.
- **Agent.** The orchestrator ran two `ls … | head` calls and Read shipped-script source and three printouts whole, which a1's orchestrator did not. Rule 3's text is identical in both runs, so this is draw-to-draw variation. About 264 KB of the Phase 1 to 3 context is these Reads (a1 read the baseline-index printout in ranges, the same bytes).
- **Agent.** Phase 3 held three reasoning turns of 22k, 18k and 67k tokens before the ID map: 34% of the orchestrator's thinking (a1: 25%), +38k over a1.
- **Design.** One carried finding was RESOLVED (a1: none); no check ran, so it is not validated.

## 11. Findings and proposed follow-ups

- **A2-1.** TW-CTX fires and the context runs out at max a second time: peak 965,864, refusal at about 975k with 10 of 69 parts unwritten; finishing needs about 1.15M. Section 12; the two runs together answer S1P-PM21.
- **A2-2.** Both max runs overflow in Phase 4 for one reason: NEW findings written twice in full (73% of part bytes) and max-effort thinking (a2: 316k of 523k output tokens held at the peak), on top of 370 KB of hand-backs. Carried rows are small by reference (15%).
- **A2-3.** Growth is not the baseline: UNCHANGED part bytes 58k written (about 88k in all) against NEW 288k (about 419k in all). Correct the session's hypothesis in T133.
- **A2-4.** Step F's text and `fail`'s printout still hide the batch-stage sweep and the session misreported the state twice. As a1's A1-3: a text line, optionally a `swept` list.

## 12. Both attempts, for the PM (S1P-PM21)

**The two trajectories, side by side** (orchestrator context, tokens):

| Measure | a1 | a2 |
|---|---|---|
| Phase 1 end / Phase 2 end / Phase 3 end | 349,501 / 520,571 / 617,515 | 330,948 / 514,491 / 648,520 |
| Above 800k at | part 40 of 67 | part 26 of 59 |
| Last accepted request (the peak) | 949,908, after 67 of 67 parts | 965,864, after 59 of 69 parts |
| Refused request (estimate) | about 966k | about 975k |
| Findings (NEW) / total at the join | 163 / 571 | 177 / 585 |
| NEW part bytes / all part bytes | 374,119 / 526,096 | 287,614 / 412,943 (59 parts) |
| Orchestrator output / thinking tokens | 539,172 / 282,337 | 532,460 / 317,872 |
| Estimated context to finish | about 1.07M | about 1.15M (1.15M to 1.19M) |
| Over the 0.97M the API took | about 100k | about 180k to 220k |

**The common cause.** Both runs hold a context of about 0.95M to 0.97M before the join, and the same three things make it: (1) the orchestrator's own output, which at max includes 280k to 320k tokens of thinking (T176 at the default held 79k), mostly in Phase 1 and Phase 3; (2) each NEW finding written in full twice, once in a category table and again in Section 7, which is 73% of part bytes (the second copy is a repeat of text already in the context from the agent's hand-back, so each NEW finding sits in the context three times); (3) the Phase 2 hand-backs, 350k to 370k bytes verbatim. Max effort doubles the NEW count (163 and 177 against 80) as well as the thinking, so the two scale together. The count of carried rows and the baseline's size are not drivers: they cost 88 KB by reference. a2's difference from a1 is Phase 3 (+38k thinking) and 14 more NEW findings.

**What the numbers say, not a recommendation.** A design that keeps both NEW copies and the thinking in one orchestrator context needs about 1.07M to 1.19M for this fixture at max; the window it has takes about 0.97M. Both estimates assume the post-parts step costs what it cost at the default, scaled by findings, which is untested at max. The architect owns the levers (what the orchestrator holds, how NEW items are staged, whether parts are written by a different agent). Per S1P-PM21 this goes to the PM before merge; no further max attempt is allowed on this build.

## 13. For T133

- Record TW-CTX at max (overflow on both: a1 949,908; a2 965,864), TW-D (clear, 1,120 s), TW-L1 (clear, 66.5 min), `/usage` 35% to 37% and 37% to 40%; correct the pre-read's "67 of 67 parts" and the session's "no stage record" in the run notes.
- Check 7 is met on two live runs (the offline-only note can go); Step F's text gap (A1-3, A2-4) stands.
- Counts and structure only (H8); the census (each orchestrator call, each request's context, each part write) is in a private file.
