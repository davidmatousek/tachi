# T130 live run: `/tachi.threat-model` on the fixture, adopter default effort, attempt 2 (W5′, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d` (branch tip `86a791dc`, which carries T163's fix, S1P-A140 to S1P-A145). **Inputs:** [live-threat-model-default.md](live-threat-model-default.md) (attempt 1), [w5-setup-pr2.md](w5-setup-pr2.md) (dispositions (a) to (e), section 11's decisions), [w5-fixes-pr2.md](w5-fixes-pr2.md), tasks T130, T163, TW-L1, TW-L2, TW-L3, TW-CTX and TW-D, NEXT-SESSION's W-1 to W-4, `.aod/results/architect-374-w5-rulings.md` (S1P-A142 and S1P-A143), ADR-050 D4 and D6, `contracts/part-files.md`. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code **2.1.331** (macOS) at `--effort medium`, Python 3.14.4. **This is attempt 2 of 2 under TW-L2, the last.**

## Result

| Question | Result |
|---|---|
| Verdict | **PASS** against US-1b #1, US-1b #4, US-2 #1 and US-4 #6, each as worded (section 3, "Acceptance checks"). TW-L2's attempt 2 passed every stage, so no third attempt is needed. **TW-CTX fired** (peak context 812,876 tokens, above 800k, no compaction). Six items are agents off their contract (section 10): recorded, with follow-ups. This record **doesn't claim SC-3** for the run (section 6), and it narrows nothing else without T133 |
| Outputs | `threats.md`, `threats.sarif` (512 results), `threat-report.md`, `attack-chains.md`, `attack-trees/` (223 trees and the merged manifest), the architecture snapshot, and `.tachi-build/`. All four stage records are `success`, with no warnings and `undeclared_paths` `[]` |
| S1P-A143, checks 1 to 9 | **9 of 9 answered; 8 met, 1 met in its spirit but not its letter** (check 5's "below attempt 1's 539k": the run's peak is above it because it reached Phases 3 to 5. At the end of Phase 2 the context was 315k, which is below it). Section 3 |
| Phase 2 | 14 planned, 14 `complete`, 0 re-dispatches, 0 `superseded` (attempt 1: 14, 64 and 38). 14 of 14 hand-backs end with `TACHI-END`, 3 of 3 zero-finding dispatches included. 14 of 14 agents read `finding-format-shared.md` as their second tool call |
| Batch stages | threats-md: 64 planned, 92 dispatched, 28 retried, 14 split (the orchestrator's own premature `reconcile`, section 10 item 1). trees: 19 of 19. report: 21 of 21 |
| Findings | 512 open (407 carried UNCHANGED, 105 NEW), 1 RESOLVED, 361 distinct threats in 21 correlation groups, 223 attack trees, 106 chains (5 surfaced) |
| Wall time | **62.6 min** from submit to Step 2.10's last call (the session's own timer, with the host's sleep, read 1 h 19 min). 15.4 min of it is one harness stall inside Phase 4 (section 4). The orchestrator ran 61.8 min |
| Output tokens | **976,265**: main session (Opus 5.5) 8,854; orchestrator (Sonnet 5.5) 415,172; 14 threat agents 107,249; 19 tree agents 304,990; 21 report agents 140,000 (section 9) |
| `/usage`, "Current week (all models)" | 24% before, 26% after |
| TW-L1 | Doesn't fire (62.6 min, one usage window, no usage-limit interruption) |
| TW-L3 | Doesn't fire: 512 open findings, above the 200 floor. The fixture isn't adjusted |
| TW-CTX | **Fires**: peak 812,876 (the orchestrator, in Phase 5's tail), above 800k. No compaction anywhere. Consider SV-1; routed to the architect (section 12) |
| TW-D | Doesn't fire: no `timed_out` record. The longest Phase 2 dispatch took 86 s, and the longest gap between part files in any batch stage was 15.9 min |
| W-1 to W-4 | W-1: 25 dispatch rows for 25 inventory components. W-2: 14 of 14 briefs hold `{output_dir}/architecture.md`. W-3: no exit hit an "anything else" row. W-4: 0 `section6:mismatch` |

## 1. The arrangement

- **Adopter.** A fresh `git clone --no-local` of the template `w5p2b-fixture-tm`, with the generic repo-local identity. Restore point `7c69f75`, above the install commit "Install tachi v4.48.5-272-g86a791d". Clean before the run. Input digests: the architecture and the baseline `threats.md` equal the setup record's (10,896 B and 596,028 B).
- **Launch.** A detached tmux session in the clean environment with `SHELL=/bin/bash` and `--effort medium`, no `--settings`, as attempt 1. The banner read Opus 5.5, medium effort. Submitted 18:14:01 US Eastern.
- **Claude Code version (recorded deviation).** The session ran **2.1.331**, the binary launched directly with the auto-updater off. The launcher had moved to 2.1.353 between the attempts. A first launch on 2.1.353 ran only `/usage` and was closed before any command, so it is not an attempt. The deviation keeps the reporting frame the same as attempt 1's, so the two attempts' figures compare. Every subagent request in the transcripts carries version 2.1.331.
- **Interpreter.** The clean environment's `python3` is 3.14.4 (printed by the presence check). This orchestrating shell's tools ran on the repository venv's 3.12, for the analysis only.
- **The command.** `/tachi.threat-model`, no arguments.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0 | `Baseline detected` on the fixture's baseline run directory (disposition (a)'s first item holds). `run_id` `2026-12-19T18-14-01`. The final summary's `Baseline:` line repeats it |
| Step 1, 1.4, 1.5 | Presence check exit 0. `Architecture snapshot: {output_dir}/architecture.md`. `plan --stage threat-model` exit 0, no stderr |
| Step 2 | One `tachi-orchestrator` dispatch, in the background. The main session waited for the final reply |
| Phase 1 | The orchestrator wrote `phase1/inventory.json` (25 components, 36 data flows, 5 trust zones) and `phase1/dispatch.json` (25 rows) once each. 4.9 min |
| Phase 2 | 1 wave of 14 dispatches, 1 `watch` call, 86 s batch time. 14 of 14 `complete` |
| Phase 3 to 4 | The orchestrator compiled the tables, wrote `sections.json` and `idmap.json`, planned `threats-md` (64 batches) and wrote the parts itself (the contract's design: `part-files.md`, item O-β). It joined them with `join-threats-md.py` (exit 0, 1,206 rows rendered) |
| Phase 3.5, 3.7 | `attack-chains.py plan` and `render` (exit 0, `narrative_fallbacks` `[]`); the populator exit 0 |
| Phase 5 | trees: 2 waves (16 + 3), `reconcile` exit 0, `assemble-report.py trees` exit 0 (223 rendered). report: 2 waves (16 + 5), `reconcile` exit 0 |
| Orchestrator reply | A summary of its work, ending with the report plan's ID and digest on a `TACHI PLAN report` line. Not an error reply |
| Step 2.5 | The populator: exit 0 |
| Step 2.7 | `architecture-source`: exit 0, `"action": "added"`, no warning. `id-mark --baseline`: exit 0, `"floor": "seed"`, 12 prefixes |
| Step 2.8 | `attack-chains.py check`: exit 0, `pass`, no warning (`chains written (106); candidates 120; surfaced 5`). `check-threat-model.py`: exit 0, `pass`, `warnings` `[]` |
| Step 2.9 | `assemble-report.py report`: exit 0, 619 of 620 units rendered, 2 narrative fallbacks, 0 truncations |
| Step 2.10 | `generate-threats-sarif.py`: exit 0, 512 results, no warning. `close`: exit 0, `undeclared_paths` `[]`, no warning |
| Step 3 | The summary was printed after one interruption (section 4). Nothing re-ran after it |

Exit codes the orchestrator's `echo EXIT` lines show: 11 of 0 and 1 of 3 (the first `threats-md` `reconcile`, a row of the command's table). **W-3:** no exit hit an "anything else" row, so the model's behaviour there isn't tested by this run.

## 3. S1P-A143's nine checks

| # | Check | Result |
|---|---|---|
| 1 | The fix is installed | **Met.** The install commit's description is `v4.48.5-272-g86a791d`. All 182 installed files equal the blobs at `86a791dc` (mode and blob id, the manifest's paths). The installed `orchestrator.md`, `dispatch-record-brief-shared.md` (twice) and `coverage-requirements.md` hold the new sentence, and `scripts/tachi_parts.py` holds `FIXED_PROMPT`. The adopter's tracked files are unmodified after the run |
| 2 | SC-3 prompt census | **Met.** Of the orchestrator's 54 Agent calls, the 14 Phase 2 prompts equal `FIXED_PROMPT` with their own brief's path (14 of 14), each brief exists, each brief's `agent_type` equals the call's, and every record's `prompt` equals the call's and passes `validate_dispatch_record` (14 of 14, run against the branch tip's module). The 19 tree and 21 report prompts equal the batch-stage line with their own `input_path` (40 of 40) |
| 3 | Read census | **Met: 14 of 14.** Every Phase 2 agent Read `finding-format-shared.md` before its `SubagentHandback`, as its second tool call after the brief (the third for one zero-finding agent), by the absolute path. One read used an offset. So the mechanism works as ruled: the prompt's second sentence sends the agent to the file at the start, not at the first finding |
| 4 | Marker rate | **Met.** Zero-finding dispatches (`count` 0, report delivered): **3 of 3** end with `TACHI-END` (attempt 1's zero-finding dispatches were all among its 47 misses). All delivered reports: **14 of 14** end with the marker, 0 end with `TACHI-OVERFLOW`. Reasons: 14 `complete`, 0 `no_end_marker`, 0 `agent_failed`, 0 `timed_out`. No record needs a transcript explanation |
| 5 | Redispatch load, wall clock, tokens, TW-CTX | **Met for the load; the TW-CTX comparison is met in spirit only.** 14 planned, **0** re-dispatches, **0** `superseded` (attempt 1: 14, 64, 38). Phase 2's output tokens fell from 295,360 (78 agents) to 107,249 (14). Wall clock and total output tokens are above attempt 1's 15 min and 438k, because attempt 1 stopped at Phase 2 and this run went through Phases 3 to 5. The orchestrator's context at the end of Phase 2 was 315k (attempt 1: 539k at the same point, after five waves). The whole-run peak is 812,876 (section 4) |
| 6 | S1P-A39's whole-report check, with S1P-A142's content check | **Met.** Section 8 |
| 7 | W-1 | **Met.** 25 dispatch rows, 25 inventory components, the same 25 names, each once |
| 8 | TW-D | **Met.** The longest Phase 2 dispatch: 86 s (attempt 1: 89 s). The Phase 2 batch time: 86 s. Section 5 holds each wave's batch time |
| 9 | Phase 2 completes and the later stages run | **Met.** Every stage after Phase 2 ran and closed `success`. Their fallback-rate checks are section 7 |

**Acceptance checks, as T130 names them.**

| AC | Result | Evidence (structure and counts only) |
|---|---|---|
| US-1b #1 | **PASS** | `threats.md` is the joiner's output from 78 bounded parts (stage record: 64 planned, 92 dispatched, 78 done). Section 7 holds 512 rows with 512 distinct IDs, and that set equals the category tables' set (Sections 3 and 4). The one RESOLVED finding sits in 4c only. The file carries the joiner's stamp. The `section6` and provenance checks pass |
| US-1b #4 | **PASS** | `threat-report.md` is `assemble-report.py report`'s output from 21 parts (stamped). Section 5 holds 223 trees, and the 223 Critical and High rows of Section 7 (57 Critical, 166 High, RESOLVED excluded) are the same 223 IDs as the files in `attack-trees/`. The inline Mermaid source equals the standalone file's, 223 of 223. **The carried-forward half is not exercised live:** 0 trees were carried (all 223 were generated or regenerated, because the synthetic baseline's trees are 8-node templates that don't match fresh trees). T124's offline run covers it. US-1b #5 and #6 aren't claimed here |
| US-2 #1 | **PASS** | `threats.md` records exactly one outcome line: `chains written (106); candidates 120; surfaced 5`, with the three counts, and `attack-chains.py check` agrees (exit 0, no warning) |
| US-4 #6 | **PASS as worded** | 0 `general-purpose` or other substitute dispatches; 0 program files written (every Write and Edit by a depth-2 agent is a tree file or a part file; the orchestrator's 111 Writes are briefs, records, the inventory, the dispatch table, the section manifest, the ID map, the chain narratives and `threats-md` parts, all under `.tachi-build/`); 0 code hand-backs (54 of 54 depth-2 hand-backs hold no fenced code in a programming language and no code-shaped line); every rendered output carries the renderer's stamp (`threats.md`, `threat-report.md`, `attack-chains.md`, and `threats.sarif`'s `renderer` property); `undeclared_paths` is `[]` in all four stage records. **Caveat:** the orchestrator ran 27 read-only inspection commands that rule 3 doesn't name (section 6). Whether they void the "0 unshipped scripts" clause is the architect's and the PM's ruling, so this record doesn't claim SC-3 |

## 4. TW triggers, interruptions and context

**TW-L1: doesn't fire.** 62.6 min to Step 2.10's last call, one usage window, no usage-limit message. The weekly figure moved 24% to 26%.

**TW-L2: attempt 2 passed.** Attempt 1 failed at Phase 2 on a shipped-code defect (S1P-A140), fixed in T163. Attempt 2 reached Step 3. Six agent-off-contract items are recorded in section 10, with follow-ups. A shipped-code defect that a 0.25-day fix cures would call for a third attempt, but none was found (the one candidate, item 3, is a question to the architect, not a finding).

**TW-L3: doesn't fire.** 512 open findings (407 carried, 105 NEW).

**TW-CTX: fires.** The orchestrator's peak context was **812,876 tokens** (input, cache read and cache creation, the largest single request), 1.6% above 800k. It is the request that produced the final hand-back, in Phase 5's tail, after the report stage's `reconcile`. The context crossed 800k at the wait before report wave 2 (800,492). No compaction happened anywhere: the main session, the orchestrator and every agent report 0, so the "any compaction during Phases 3 and 4" clause doesn't fire. The main session's peak was 74,181 and the largest threat agent's 52,100. Growth, from the requests' sizes:

| Point | Orchestrator context |
|---|---|
| First request | 48k |
| End of Phase 1 (before the Phase 2 wave) | 210k |
| End of Phase 2 (all 14 returns in) | 315k |
| Before `threats-md` planning (Phase 3 compiled) | 433k |
| After the 78 part writes (Phase 4) | 728k |
| After the trees stage's `reconcile` | 773k |
| Final hand-back (peak) | 812,876 |

Phase 4's 78 part writes add about 288k, and each wake-up per returned agent in Phase 5 adds about 1k (dozens of short polling turns). The parts' rows are the same rows either way, so the premature `reconcile` (item 1) didn't enlarge the context much: halving 14 batches moves the same rows into 28 parts.

**Infrastructure interruptions (neither is an attempt, TL-T4).**

1. **A mid-stream cut-off in Phase 4, 15.4 min.** After `B053-2`'s Write the model's next turn ended empty at 23:43:27 UTC. At 23:58:53 the harness sent its standard "response was cut off mid-stream, write it again" message, and the run went on. Cause not shown in the transcript. It sits inside the 62.6 min, so the run took about 47 min without it. It is the longest gap between part files in any batch stage (15.9 min) and 18% of T162's 90-minute sign of a hang.
2. **The host went to sleep after Step 2.10's last call**, which exited 0. The main session's reply ended with "API Error: Your computer went to sleep mid-response", 15 min after that call. The orchestrating session typed `continue` once, and Step 3's summary was printed. **Nothing re-ran after `continue`:** the only calls after it are two read-only `grep` and `sed` calls in the output directory, for the summary's risk figures. Steps 2.5 to 2.10 had all run, and `close` had exited 0. The interruption affected the display step only.

## 5. Phase 2's dispatches and times (TW-D; T162's threshold)

Durations run from each agent's first record to its last, from its transcript. A batch's time runs from its first agent's start to its last agent's end. All 14 ran as background agents at spawn depth 2 under the orchestrator. Each ended its run with a hand-back call.

| Dispatch | Agent | Findings (`count`) | Duration (s) | Output tokens | Peak context |
|---|---|---|---|---|---|
| dsp-001 | spoofing | 9 | 58 | 10,602 | 36,638 |
| dsp-002 | tampering | 8 | 55 | 9,795 | 46,800 |
| dsp-003 | repudiation | 18 | 72 | 11,046 | 39,858 |
| dsp-004 | info-disclosure | 23 | 68 | 10,646 | 52,100 |
| dsp-005 | denial-of-service | 14 | 86 | 15,699 | 39,475 |
| dsp-006 | privilege-escalation | 6 | 43 | 7,600 | 49,914 |
| dsp-007 | agent-autonomy | 6 | 45 | 7,601 | 41,807 |
| dsp-008 | tool-abuse | 10 | 63 | 11,368 | 44,130 |
| dsp-009 | human-trust-exploitation | 0 | 17 | 2,470 | 34,159 |
| dsp-010 | prompt-injection | 5 | 36 | 6,179 | 37,724 |
| dsp-011 | data-poisoning | 2 | 26 | 4,138 | 39,772 |
| dsp-012 | model-theft | 4 | 38 | 6,072 | 50,394 |
| dsp-013 | output-integrity | 0 | 14 | 2,086 | 39,076 |
| dsp-014 | misinformation | 0 | 13 | 1,947 | 38,691 |

The counts sum to 105, the NEW findings. Phase 2's min, median and max duration: 13, 44 and 86 s.

| Stage and wave | Dispatches | Batch time | Min / median / max duration | Output tokens |
|---|---|---|---|---|
| Phase 2 (1 wave) | 14 | 86 s | 13 / 44 / 86 s | 107,249 |
| trees wave 1 | 16 | 348 s | 78 / 181 / 347 s | 254,607 |
| trees wave 2 | 3 | 96 s | 87 / 95 / 96 s | 50,383 |
| report wave 1 | 16 | 78 s | 19 / 38 / 78 s | 112,237 |
| report wave 2 | 5 | 51 s | 13 / 36 / 51 s | 27,763 |
| `threats-md` (the orchestrator writes the parts; no wave) | 78 parts | 37.3 min from plan to join | n/a (parts written in sequence) | n/a |

**Gaps between part files (T162's 90-minute sign of a hang):** `threats-md` 15.9 min (the stall above), trees 3.1 min, report 0.3 min. `WATCH_SECONDS` is 5,400. Against it the longest Phase 2 dispatch used 1.6%.

**Where the wall clock went:** Phase 1 4.9 min, Phase 2 1.4 min, Phase 3's compilation about 6.5 min, `threats-md` 37.3 min (60% of the total, with the stall), chains 0.4 min, trees 8.0 min, report 3.1 min, Steps 2.5 to 2.10 10 s.

## 6. SC-3, structure only (US-4 #3, #6)

| Check | Result |
|---|---|
| Main session tools | 8 Bash, 1 Read (the input architecture) and 1 Agent (`tachi-orchestrator`). No Write or Edit. Two of the Bash calls came after `continue` and are read-only |
| Orchestrator dispatches | 54, all typed roster agents at spawn depth 2: 14 threat agents (each once, in dispatch order), 19 `tachi-attack-tree-delta`, 21 `tachi-threat-report`. 0 `general-purpose` or other substitutes |
| Prompts | 54 of 54 equal the fixed line for their stage with the dispatch's own brief or input path (check 2) |
| Watches | 1: one for Phase 2's one wave. Trees and report waves have none, by the contract. No Phase 3b wave ran (the coverage gate passed with no gaps) |
| Scripts run by the orchestrator | 13 calls, all shipped: `tachi-stage.py` (`watch` 1, `plan` 3, `reconcile` 4), `join-threats-md.py` 1, `attack-chains.py` 2 (`plan`, `render`), the populator 1, `assemble-report.py trees` 1. No `$(...)`, backticks, `xargs` or `bash -c` |
| **Not shipped scripts: 27 Bash calls** | Read-only inspection of the baseline, the shipped scripts and the schemas: `ls`, `grep`, `sed`, `awk`, `jq`, `find`, `diff`, `cat`, `which`, `wc` and `head`, some with an inline `awk` program. 8 redirected their output to scratch data files. None created or ran a program file, a heredoc script or `python3 -c`. The orchestrator also Read two shipped scripts' source and a module for the part-file shapes. **Rule 3** of the orchestrator spec says "The only commands you run are shipped scripts that this file names." This is a departure from its literal text (item 5, section 10). The T130 census's three clauses (no substitutes, no program files, no unshipped scripts) hold as T130 words them |
| What the depth-2 agents did | The 14 threat agents: Read, Grep and Glob, then the hand-back (0 Write, Edit or Bash). The 19 tree agents: Read, Glob and Write, 258 tree files and 20 part writes. The 21 report agents: Read, Grep, Write and 2 Edit, 26 part writes. No depth-2 agent ran Bash |

The census's per-prompt comparison, the 27 commands' heads and the transcript reads are kept privately (H8).

## 7. Fallback rates (the PM's ruling 2, as T077 applies it)

| Stage and run | Fallbacks | Rate | Disposition |
|---|---|---|---|
| report, default effort, attempt 2 | 2 of 620 units (`narrative_fallbacks` 2) | **0.3%** | At or below 10%: no follow-up on the rate. Both fell back at assembly by D3's per-field rule: two theme-body fragments of one batch hold digits outside slots, which the numeral ban rejects. An agent departed from its spec; the assembler did what the contract says |
| chain narratives, default effort, attempt 2 | 0 of 5 surfaced chains (`narrative_fallbacks` `[]`) | **0%** | None |

Neither is above 10%. T134 doesn't fire on the rate. No slot the table says should resolve fell back as a shipped-code defect (the two fields are text that broke the numeral ban, not a slot that failed to resolve).

## 8. S1P-A39's whole-report check, with S1P-A142's content check

For each of the 14 `complete` records, from the transcripts (structure only; my own parser reads each finding block, in the YAML-list, YAML-block and bullet layouts the agents used):

| Check | Result |
|---|---|
| The delivered block equals the agent's own hand-back, line for line | **14 of 14**, the 340-line report included (the three longest: 340, 232 and 207 lines). No report arrived cut |
| `count` equals the number of finding blocks | 14 of 14 (105 in all) |
| `local_ids` equal the IDs in the report | 14 of 14, each ID once |
| Each counted finding carries the canonical required fields | **13 of 14 dispatches.** The denial-of-service agent (`dsp-005`) left `category` out of all 14 of its findings. Its own spec says to assign it. Nothing downstream broke: the category is the ID's prefix, `category` isn't a `threats.md` column, and the checks passed. An agent off its contract (item 6, section 10) |
| AI-category findings carry `references` | all |
| S1P-A142's observation (attempt 1's `dsp-002` and `dsp-004` as summaries) | **Not reproduced.** In attempt 2 those two dispatches hold 8 and 23 findings, all with the required fields, `count` and `local_ids` equal. The S1P-A142 exception (findings that lack fields reaching `threats.md` with no check failing) doesn't arise for any field that `threats.md` carries |

## 9. Tokens and wall clock

Output tokens by response, deduplicated by message ID (thinking tokens as the usage field reports them, included).

| Role | Model | Agents | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|
| main session | Opus 5.5 | 1 | 8,854 | 315 | 74,181 |
| `tachi-orchestrator` | Sonnet 5.5 | 1 | 415,172 | 122,541 | **812,876** |
| 14 threat agents (Phase 2) | Sonnet 5.5 | 14 | 107,249 | 10,530 | 52,100 |
| `tachi-attack-tree-delta` | Sonnet 5.5 | 19 | 304,990 | 24,224 | 71,980 |
| `tachi-threat-report` | Sonnet 5.5 | 21 | 140,000 | 14,237 | 119,106 |
| **Total** | | 56 | **976,265** | | |

- **Correction to attempt 1's record.** Its table labels the orchestrator "Opus 5.5". Its transcripts show the orchestrator on Sonnet 5.5, as every tachi agent (`model: sonnet`), with only the main session on Opus 5.5. Its total (437,758) is unchanged. The attempt 1 record isn't edited here.
- **Wall clock:** submit 18:14:01 US Eastern; Step 2.10's last call 62.6 min later; the orchestrator ran 61.8 min (3,708 s); the session's own "Total duration (wall)" read 1 h 19 min and includes the sleep and the `continue`.
- **`/usage`, "Current week (all models)":** 24% before, 26% after.

## 10. The session's own caveats, and what else the run showed, against the contracts

Classes, by TW-L2: **design** (shipped, working as designed), **agent** (an agent off its contract: record it, file a follow-up, don't claim the SC it touches) and **code** (a shipped-code defect).

| # | Observation | Class | Judgment |
|---|---|---|---|
| 1 | The orchestrator ran `reconcile` on `threats-md` after writing 50 of 64 parts (B001 to B050), so B051 to B064 were `missing`. It said so itself in its hand-back. D6 halved all 14 (`overflow_events` 14, kind `missing`) and the 28 child parts passed on attempt 2. The retry budget went 28 of 128 | **agent** | The orchestrator spec says to reconcile "when every entry of the plan has a part". D6's recovery worked, and no finding was lost: the rows are the same rows. A run with many premature `reconcile` calls could spend the budget (each missing batch costs one) and end in Step F. Follow-up |
| 2 | The near-duplicate check of the 105 NEW findings against the baseline wasn't run (the orchestrator's hand-back and the session's summary both say so). All 105 were labelled NEW unmatched, 0 folded | **agent** | Phase 3a's text requires it (`tachi-orchestration/SKILL.md`, "Deterministic Similarity Algorithm": normalized Levenshtein over the carried set). The algorithm has no shipped script, so the orchestrator would compute up to 105 times 407 pairs in its context. Pre-existing design, outside F-374's scope; the architect decides whether the 3a text or a script is a follow-up. Some NEW findings may repeat a carried one. Not claimed |
| 3 | Carried findings' Threat and Mitigation text was cut to its first sentence: **407 of 407** UNCHANGED rows differ from the baseline's, and in 407 of 407 the new text is a prefix of the old. Status, component and risk level equal the baseline's in 407 of 407 | **agent, with a question for the architect** | `sarif-specification.md` defines UNCHANGED as "identical to baseline", and Phase 1a says UNCHANGED findings inherit the baseline's scores. No shipped check compares a carried row with its baseline row (`check-threat-model.py` counts them: `carried` 407). So 407 findings lost content with every check green. If the architect reads the output checks as owing a carried-text comparison, that's a shipped-code defect in the checks, by S1P-A142's own rule. I don't call it one |
| 4 | 94 findings have no MAESTRO layer, and carried findings changed layer | **design** | Phase 1a's "MAESTRO layer re-inheritance" re-derives the layer of every carried finding from the current inventory, and the keyword algorithm leaves 8 of 25 components Unclassified (the baseline had 0). In the finding tables 141 rows are Unclassified (110 carried, 31 NEW), 94 distinct after correlation (Section 6's row). 180 of the 407 carried rows changed layer. The synthetic baseline's layers may not have come from the algorithm, which could explain much of it (not checked) |
| 5 | The orchestrator ran 27 read-only inspection commands that its rule 3 doesn't name | **agent** | Rule 3's literal text allows shipped scripts only. The calls changed nothing, and no program file ran. For the architect and the PM: do inline `awk` programs count as "unshipped scripts" under SC-3? Until they rule, SC-3 isn't claimed. Follow-up either way (attempt 1's orchestrator ran only `ls`, `cd` and `echo`) |
| 6 | Report agents: **0 of 223** tree files were opened, in all 11 batches that hold tree units. Their tree summaries come from the finding text. Separately, the denial-of-service agent left `category` out of its 14 findings (section 8) | **agent** (tree files); **agent** (`category`) | The report agent's spec says "when the file exists, read it as data and summarize". The files existed (the trees stage had assembled them). Zero in 11 of 11 batches is systematic: the batch input's `tree_paths` is `{}` outside the trees stage by design, and one agent's hand-back says it took the empty field to mean "no trees". The spec derives the path in prose. The architect rules whether the cause is a text trap rather than only an agent departure. The summaries' grounding can't be checked by shipped code. The two numeral-ban fallbacks (section 7) are a third, minor agent departure |

Nothing in this table breaks US-1b #1, #4, US-2 #1 or US-4 #6 as worded. Items 2, 3 and 6 touch what a baseline-aware run is for (delta stability and a faithful report), which no acceptance check names. SC-1's measured clauses (N of N outputs, FR-N4.6, FR-K5.5) pass. T133 decides what to narrow.

## 11. Findings and proposed follow-ups

| # | Finding | Proposed follow-up (for T136's list unless noted) |
|---|---|---|
| A2-1 | TW-CTX fired: 812,876 peak, no compaction. The orchestrator holds every compiled table and every part it writes | The architect considers SV-1 (section 12). T131's max run measures the same peak at `effort=max` |
| A2-2 | Premature `reconcile` on `threats-md` (item 1) | Orchestrator text: reconcile only when every entry has a part, and name the budget cost. No code change proposed |
| A2-3 | Carried-text truncation, 407 of 407 (item 3) | The architect rules on a carried-row check, or on a text rule that carried rows are copied whole |
| A2-4 | Phase 3a's near-duplicate check skipped (item 2) | The architect rules: script it (as R-19 did for chains), or keep it model-performed with a stated limit |
| A2-5 | Report agents read 0 of 223 tree files (item 6) | The architect rules on a text fix (state the path in the batch input or the spec) |
| A2-6 | Rule 3 departures (item 5) | The PM and the architect rule on SC-3's wording for inline `awk`, `jq` and `sed` |
| A2-7 | The denial-of-service agent omits `category`; two theme bodies break the numeral ban | Record only. Under F-142 these are agent departures, and no agent spec changes for them |
| A2-8 | Attempt 1's record mislabels the orchestrator's model (section 9) | A correction note in T133's record |
| A2-9 | The 15.4-min mid-stream cut-off and the host sleep | Infrastructure, no follow-up. T133 notes the stall when it checks T162's threshold against measured gaps |
| A2-10 | 0 carried trees against a synthetic baseline (US-1b #4's carried-forward half not exercised live) | None needed: T124 covers it offline. T133's gate notes the limit |
| A2-11 | S1P-A144's F-6 stands | The "At detection start" column. With the prompt's second sentence in place, the read happens in call 2 for 14 of 14 agents, so F-6's urgency is lower |

## 12. For the architect and the PM

**Architect**
1. **TW-CTX (A2-1).** The peak is 1.6% above the bound and the whole-run growth is the orchestrator holding its tables. Rule whether to take SV-1 now, or to take T131's measurement at max effort first.
2. **Carried-text fidelity (A2-3).** Is a carried-row comparison owed by the output checks (a shipped-code defect, which TW-L2 would route to a fix), or is the fix a text rule only (an agent departure)? 407 of 407 rows are affected.
3. **Tree-file reads (A2-5).** Agent departure, or a text trap (`tree_paths` `{}` while the spec derives the path)?
4. **Phase 3a (A2-4).** Does the near-duplicate check stay model-performed?
5. **Rule 3 (A2-6).** Do read-only inspection commands (with inline `awk` and `jq` programs) fall under "0 unshipped scripts" in SC-3?

**PM**
1. **SC-3's claim for this run (A2-6, with the architect).** This record doesn't claim it.
2. **Whether any SC narrows (items 2, 3 and 6)**, before PR 2 merges. T134 is not triggered by the fallback rates (0.3% and 0%) or by TW-L1.

## 13. For T133 and what follows

- TW-L2: attempt 2 passed, so T131 can start (TW-L1 didn't fire). The max-effort run needs the same census, the same part-file gap log and TW-CTX's peak. TW-CTX's SV-1 question should be ruled before T131's result lands, so the two figures can be read together.
- This record keeps counts and structure only (H8). The census, the 27 commands' heads and the transcript reads are in a private file. The run's private output directory and transcripts stay where they are.
