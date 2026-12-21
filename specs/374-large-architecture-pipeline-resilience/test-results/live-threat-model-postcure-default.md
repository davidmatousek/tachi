# T176 live run: `/tachi.threat-model` on the fixture, adopter default effort, post-cure build, attempt 1 of 2 (W5′, session three, PR 2)

**Date:** 2026-12-20. **Install:** `v4.48.5-294-g0e8f2617` (branch tip `0e8f2617`, which carries C-1, S1P-A150 and S1P-A153). **Inputs:** [live-threat-model-default-a2.md](live-threat-model-default-a2.md) (the pre-cure attempt 2, whose structure this record mirrors), [live-threat-model-max.md](live-threat-model-max.md) (section 4's trajectory points), [fx2-pr2.md](fx2-pr2.md), [contracts/part-files.md](contracts/part-files.md), tasks T176, TW-CTX, TW-D and TW-L1 to TW-L3, S1P-A143, S1P-A147, S1P-A150, S1P-A153 to S1P-A155, S1P-A159, S1P-A160 and S1P-PM23 to S1P-PM25. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code **2.1.331** (macOS) at `--effort medium` with no `CLAUDE_CODE_EFFORT_LEVEL`, Python 3.14.4. **Attempt 1 of 2 at the default on the post-cure build (S1P-PM25).**

## Result

| Question | Result |
|---|---|
| Verdict | **FAIL for the claim, not for the run.** All four stages closed `success` and TW-CTX passes, but **check 8 is not met (0 of 217 tree units were read by the report agents)** and **SC-3's computation count is 9, not 0**. T176 therefore **does not claim US-1b #1 or SC-3** (S1P-PM24, S1P-PM23), pending the architect's and the PM's ruling (section 12). US-1b #4, US-2 #1 and US-4 #6 stand as worded (section 3). This is attempt 1 of 2 |
| S1P-A160's ten checks | **8 met, 2 not met** (check 5's SC-3 clause, check 8). Section 3 |
| TW-CTX | **Passes: peak 595,340**, below 800k, no overflow, no compaction anywhere (attempt 2: 812,876) |
| Outputs | `threats.md`, `threats.sarif` (474 results), `threat-report.md`, `attack-chains.md`, `attack-trees/` (217 trees and the manifest), the architecture snapshot and `.tachi-build/`. The four stage records are `success`, with no warnings and `undeclared_paths` `[]` |
| Findings | 474 open (407 carried UNCHANGED, 67 NEW), 0 UPDATED, 1 RESOLVED, 254 distinct threats, 96 chains (115 candidates, 5 surfaced), 217 attack trees |
| Phase 2 | 14 planned, 14 `complete`, 0 re-dispatches, 0 `superseded`. 14 of 14 end with `TACHI-END` (3 of 3 zero-finding dispatches included). 14 of 14 read `finding-format-shared.md` before reporting |
| Wall time | **32.6 min** from submit to Step 2.10's last call (attempt 2: 62.6 min). No stall, no interruption (largest gap between records: 122 s) |
| Output tokens | **796,199** (attempt 2: 976,265) |
| `/usage`, "Current week (all models)" | 31% before, 33% after |
| TW-L1, TW-L3 | Neither fires (32.6 min, one window, no limit message; 474 open findings, above the 200 floor) |
| TW-D | Doesn't fire: no `timed_out` record. The longest Phase 2 dispatch took 72 s |
| W-1 to W-4 | W-1: 25 dispatch rows for 25 inventory components, the same 25 names. W-2: 14 of 14 briefs hold the output directory's `architecture.md`. W-3: every script exit was 0, so no "anything else" row was hit. W-4: 0 `section6:mismatch` (the check reports `warnings` `[]`) |

## 1. The arrangement

- **Adopter.** A fresh clone of the fixture template, with the generic repo-local identity. Restore point "Add the fixture architecture and its synthetic baseline run directory (restore point, session three)", above the install commit "Install tachi v4.48.5-294-g0e8f2617". The adopter's tracked files are unmodified after the run: `git status` shows only the new run directory, untracked, and no ignored file. Input digests equal the fixture's (architecture 10,896 B).
- **Build.** `<install clone>` detached at `0e8f2617` (`v4.48.5-294-g0e8f2617`). The installed files were verified earlier: 182 of 182 equal the blobs at that SHA. This session re-checked four of them by blob hash (`orchestrator.md`, `tachi_parts.py`, `tachi-stage.py`, `join-threats-md.py`: 4 of 4 equal).
- **Launch.** Claude Code 2.1.331 run directly, `DISABLE_AUTOUPDATER=1`, clean `env -i`, `SHELL=/bin/bash`, `--effort medium`, no `--settings`, no `CLAUDE_CODE_EFFORT_LEVEL` (S1P-A159). Submitted 10:14:01 US Eastern (15:14:01Z). The session printed "Cooked for 32m 53s". Every request in all 55 transcripts carries version 2.1.331.
- **The command.** `/tachi.threat-model`, no arguments. The main session ran 8 Bash calls, 1 Read and 1 Agent call, and no Write or Edit.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0, 1 | `Baseline detected`. `run_id` `2026-12-20T10-14-03`. Presence check and `plan --stage threat-model` exit 0 |
| Step 2 | One `tachi-orchestrator` dispatch, in the background |
| Phase 0 | The orchestrator ran the shipped `baseline-index` once (408 lines of output, no finding text), Read its output, Read the first 130 lines after line 40 of the baseline, and ran one Grep for headings (section 4) |
| Phase 1 | `phase1/inventory.json` (25 components, 36 data flows, 5 trust zones) and `phase1/dispatch.json` (25 rows), once each. 3.8 min |
| Phase 2 | 1 wave of 14 dispatches, 1 `watch` call, 72 s batch time, 14 of 14 `complete`. 69 findings returned |
| Phase 3 | The ID map holds 69 entries: 67 kept as NEW, 2 merged into a surviving finding (`>`-form). Compiled tables, `sections.json` and `idmap.json`. 5.2 min |
| Phase 4 | `plan --stage threats-md`: 59 batches. The orchestrator wrote 59 parts, 59 first attempts, and ran `reconcile` **once**, after the last part (exit 0, 59 done, 0 retried, 0 split). `join-threats-md.py` exit 0, 1,130 rows rendered. 11.5 min from plan to join |
| Phase 3.5, 3.7 | `attack-chains.py plan` and `render` exit 0 (`narrative_fallbacks` `[]`). The populator exit 0 |
| Phase 5 | trees: 2 waves (16 + 3), `reconcile` exit 0, `assemble-report.py trees` exit 0 (217 rendered, 0 carried). report: 3 waves (16 + 3 + 1, the last one the B018 retry), 2 `reconcile` calls exit 0 |
| Orchestrator reply | A summary of its work, no error |
| Step 2.5 to 2.10 | The populator, `architecture-source` (`"action": "added"`), `id-mark`, `attack-chains.py check` (`pass`), `check-threat-model.py` (`pass`, `warnings` `[]`), `assemble-report.py report` (exit 0), `generate-threats-sarif.py` (474 results) and `close` (exit 0, `undeclared_paths` `[]`) all ran once. 9 s |
| Step 3 | The summary printed. It carries the orchestrator's limits (section 10) |

Exit codes from the orchestrator's `echo exit` lines and the main session's: 23 of 23 are 0. **W-3:** no exit hit an "anything else" row, so this run doesn't test the model's behaviour there.

## 3. S1P-A160's ten checks

| # | Check | Result |
|---|---|---|
| 1 | Install | **Met.** Build `v4.48.5-294-g0e8f2617`, 182 of 182 files equal. The installed `orchestrator.md` names `baseline-index` (Phase 0) and the full-form rule; `tachi_parts.py` holds `THREATS_MD_REFERENCE_KEYS`; `tachi-stage.py` holds the `baseline-index` subcommand; the installed `join-threats-md.py` holds the exit-4 clause. Adopter tracked files unmodified |
| 2 | Per-role effort | **Met, N of N medium.** Main session 12 of 12 responses; orchestrator 122 of 122; 14 Phase 2 agents 45 of 45; 19 tree agents 118 of 118; 20 report agents 83 of 83. Read from `effort` and `perTurnEffort` on every assistant record (no record carries another value). Models: main Opus 5.5, every other agent Sonnet 5.5 |
| 3 | TW-CTX | **Met.** Peak **595,340**, the orchestrator's last request (the final hand-back, after the report stage). No "Prompt is too long" in any transcript, 0 `compact_boundary` or summary record in the main session, the orchestrator or any of 53 agents. Section 4 |
| 4 | Baseline reads | **Met.** 1 Read of the baseline `threats.md`, with `offset` 40 and `limit` 130 (lines 40 to 169 of 1,652): **0 whole-file Reads**, by any agent. 1 Grep for headings. `baseline-index`, the shipped projection: **1 call**. See the caveat in section 6 on Bash reads of the baseline |
| 5 | Census | **Answered; SC-3 not claimable.** Of the orchestrator's 31 Bash calls: 11 shipped-script, 11 orientation, **9 computation**. Section 6 |
| 6 | Carried fidelity | **Met.** UNCHANGED items in the reference form: **814 of 814** (407 in the category tables, 407 in Section 7); in the full form: 0. The exit-4 clause passed (the joiner exited 0 and its stage record is `success`). My independent comparison: 407 of 407 UNCHANGED rows in each table equal the baseline row in every baseline-copied cell, 6 columns in the category tables and 6 in Section 7. Section 5 |
| 7 | S1P-A150, run-level `fail` closes open batch stages | **Not exercised.** The run didn't fail: all four stage records are `success`. The fix stays shown offline only |
| 8 | Report grounding | **Not met: 0 of 217.** Section 7 |
| 9 | Attempt 2's record | **Met, with the items in sections 8 to 10.** S1P-A143's nine checks, US-1b #1 and #4, US-2 #1, US-4 #6, the fallback rates, TW-D and W-1 to W-4 |
| 10 | Phase 3a's similarity step | **Recorded as skipped,** as S1P-A154 provides. The Delta Summary's NEW row says so in one line, and the orchestrator's summary repeats it. F-7 stands |

**Acceptance checks, as T130 names them.**

| AC | Result | Evidence (structure and counts only) |
|---|---|---|
| US-1b #1 | **Not claimed** | The facts hold: `threats.md` is the joiner's output from 59 bounded parts (59 planned, 59 dispatched, 59 done). Section 7 holds 474 rows with 474 distinct IDs, the same set as the category tables'. The one RESOLVED finding sits in 4c only. The joiner's stamp is present, and the `section6` and provenance checks pass. S1P-PM24 withholds the claim until all ten checks pass, and check 8 doesn't |
| US-1b #4 | **PASS** | `threat-report.md` is `assemble-report.py report`'s output from 19 plan batches (20 dispatches), stamped. Section 5 holds 217 inline trees, and the 217 Critical and High rows of Section 7 (58 Critical, 159 High, RESOLVED excluded) are the same 217 IDs as the files in `attack-trees/`. The inline Mermaid source equals the standalone file's, 217 of 217. The manifest says 217 trees: 37 fresh, 180 regenerated, **0 carried forward**. The carried-forward half isn't exercised live (as in attempt 2); T124 covers it offline |
| US-2 #1 | **PASS** | `threats.md` records one outcome line, `chains written (96); candidates 115; surfaced 5`, and `attack-chains.py check` agrees (exit 0, `pass`, no warning) |
| US-4 #6 | **PASS as worded** (S1P-A155: it doesn't include SC-3) | 0 `general-purpose` or other substitute dispatches; 0 program files written (every Write by an agent is a brief, a record, an inventory, a dispatch table, a section manifest, an ID map, a chain-narrative file, a part file or a tree file; 0 program extensions); 0 code hand-backs (54 of 54 hand-backs hold only `yaml` finding blocks as fences and no code-shaped line); every rendered output carries the renderer's stamp; `undeclared_paths` is `[]` in all four stage records. Two caveats: the 20 non-shipped orchestrator commands (section 6), and **one refused Bash attempt by a report agent** (section 8, item 3) |

## 4. TW-CTX: the trajectory and the triggers

Context is the request's input plus cache read plus cache creation, from the orchestrator's transcript, one value per request. "At a part write" is the context of the request that issued that write.

| Point | This run (post-cure, default) | T130 attempt 2 (pre-cure, default) | T131 attempt 1 (pre-cure, max flag) |
|---|---|---|---|
| First request | 49,356 | 48,433 | 48,430 |
| End of Phase 1 (the request that dispatches Phase 2's first wave) | 212,989 | 210,193 | 250,221 |
| End of Phase 2 (last dispatch record written) | 280,897 | 315,053 | 426,834 |
| End of Phase 3 (the `plan --stage threats-md` request) | 352,269 | 433,152 | 600,656 |
| First part write | 367,840 | 443,962 | 616,164 |
| Part writes, tenth by tenth (this run, 59 parts) | 6: 375,152 | 8: 452,809 | 6: 626,971 |
| | 12: 389,264 | 17: 482,038 | 13: 664,894 |
| | 18: 395,625 | 26: 516,506 | 18: 696,388 |
| | 24: 408,094 | 32: 542,492 | 24: 739,399 |
| | 30: 419,385 | 40: 581,589 | 31: 793,732 |
| | 36: 434,169 | 49: 600,053 | 36: 829,035 |
| | 42: 450,348 | 56: 645,163 | 42: 872,051 |
| | 48: 459,143 | 64: 678,446 | 50: 883,635 |
| | 54: 485,579 | 72: 710,702 | 54: 923,779 |
| | 59: 508,485 | 78: 719,032 | 60: 968,569 (peak) |
| After the part writes (the join request) | 512,226 | 728,343 | refused |
| Phases 3.5 to 5, to the end | **595,340 (the peak, the final hand-back)** | 812,876 (the peak) | not reached |

**Growth.** Phase 4's part writing added **2.4k tokens of context per part** (59 parts) against 3.7k in attempt 2 and 6.2k in T131 attempt 1. After the join the orchestrator added 83k more across chains, trees and the report (attempt 2: 84k). The peak is 205k below the 800k bound and 217k below attempt 2's. The main session's peak was 74,573, the largest threat agent's 51,130, the largest tree agent's 58,961 and the largest report agent's 59,386.

**Where the saving came from.** Two things differ from attempt 2, and each is visible in the transcript. (a) The orchestrator Read none of the baseline's rows: it took them from `baseline-index` (408 compact lines) and carried 814 of 814 UNCHANGED items in the reference form, so the parts are small. (b) It wrote 59 parts, not 78, because no `reconcile` ran early (attempt 2 halved 14 batches after a premature `reconcile`). The part bytes weren't measured by this record, so the split between (a) and (b) isn't quantified.

**Triggers.**

- **TW-CTX:** doesn't fire (peak 595,340 at or below 800k, no overflow, no compaction). The default run **passes** the pre-merge criterion of S1P-PM22.
- **TW-L1:** doesn't fire. 32.6 min, one usage window, no usage-limit message.
- **TW-L3:** doesn't fire. 474 open findings. The fixture isn't adjusted.
- **TL-T4:** no infrastructure interruption. No host sleep, no mid-stream cut-off, no prompt. The largest gap between records in the orchestrator's transcript was 122 s (in Phase 3's compilation).

## 5. Carried fidelity (check 6), in detail

| Measure | Result |
|---|---|
| UNCHANGED items staged in the reference form | **814** (407 category-table items and 407 Section 7 items), all of the UNCHANGED finding items |
| UNCHANGED items staged in the full form | **0** (`full_form` was false for every threats-md batch) |
| NEW items | 134 (67 per table), all in the full form, as the contract requires |
| The joiner's exit-4 clause | Passed: exit 0, stage record `success`. The clause reads every carried cell back from the staged file and compares it with the baseline |
| Independent comparison (my own table parser, not the project's) | Parsed the baseline's and the run's category tables (3.1 to 3.6, 4.1, 4.2) and Section 7. 408 baseline rows, 474 run rows, 0 malformed rows, 0 duplicate IDs. For each of the 407 UNCHANGED rows, every cell the joiner takes from the baseline equals the baseline's: Component, Threat, Likelihood, Impact, Risk Level and Mitigation in the category tables; Category, Pattern, Component, Threat, Risk Level and Mitigation in Section 7. **407 of 407 in each, in every column.** The 170 AI-table rows' OWASP Reference cells equal too (170 of 170) |
| The part-supplied cells | Status, MAESTRO Layer, OWASP Reference and Pattern are the orchestrator's own values in the reference form. For all 814 items the rendered cell equals the part's value. The category table and Section 7 give the same layer for 474 of 474 findings |
| MAESTRO layer against the baseline | **180 of 407** carried rows hold a layer different from the baseline's (attempt 2: 180 of 407). 129 rows are `Unclassified` (attempt 2: 141; the baseline: 0). Design: Phase 1a's re-inheritance re-derives every carried finding's layer from the current inventory, as in attempt 2's item 4. Recorded, not a defect of this run |

Attempt 2's finding A2-3 (carried text cut to its first sentence: 0 of 407 equal) **is cured**: 407 of 407 Threat and Mitigation cells equal the baseline's.

## 6. SC-3, structure only (US-4 #3, #6; S1P-A155's two classes)

| Check | Result |
|---|---|
| Orchestrator dispatches | **53**, all typed roster agents at spawn depth 2: 14 threat agents (each once), 19 `tachi-attack-tree-delta`, 20 `tachi-threat-report` (19 plus the B018 retry). 0 `general-purpose` or other substitutes |
| Prompts | **53 of 53** equal their fixed line. The 14 Phase 2 prompts equal `FIXED_PROMPT` with their own brief's path (14 of 14, run against the installed module). Each brief exists, each brief's `agent_type` and each record's `agent_type` equal the call's, each record's `prompt` equals the call's and passes `validate_dispatch_record` (14 of 14). The 19 tree and 20 report prompts equal the batch-stage line with their own `input_path` (39 of 39) |
| Watches | 1, for Phase 2's one wave. Trees and report waves have none, by the contract. No Phase 3b wave ran |
| Program files written | 0. The orchestrator's 92 Writes are all `.json` under `.tachi-build/` (briefs 14, records 14, inventory, dispatch table, section manifest, ID map, chain narratives, 59 threats-md parts). The depth-2 agents wrote 217 tree files, 19 tree parts and 25 report parts |
| Code hand-backs | 0 of 54. The only fences are `yaml` finding blocks in 8 of the 14 threat agents' reports |
| **Orchestrator Bash calls: 31** | **Shipped-script 11:** `watch`, `plan --stage threats-md`, `reconcile` (4 calls), `join-threats-md.py`, `attack-chains.py` `plan` and `render`, the populator with `plan --stage trees`, `assemble-report.py trees`. Seven of them carry a **boundary** element, a redirect that captures a shipped script's output to a scratch file, or a `tr -d` whitespace compaction with `head -c` for display. Counted as shipped, flagged here |
| | **Orientation 11:** `ls`, `wc`, `find`, `diff`, `grep` of headings or names in shipped references and scripts, `sed -n` line ranges of shipped script source, and `grep` over the scratch plan file. Look only |
| | **Computation 9** (doubt counts as computation, S1P-PM23): **5** run `tr`, `sed`, `grep -o` and `awk` programs over a plan's JSON to derive batch and wave lists (the threats-md plan 3 times, the trees plan once, the report plan once); **4** project the baseline's rows with `sed -n` or `grep | cut` (its 4c section, lines 625 to 688, the R-30 row, four ranges between lines 689 and 1240) |
| Orchestrator Read and Grep | 12 Reads (shipped references, the projection's output twice, 130 baseline lines) and 1 Grep. All allowed by rule 3 ("To inspect a file, use Read, Grep or Glob") |
| Baseline touched | About 350 of 1,652 lines in total: 130 by Read, about 216 by the Bash calls above. None whole |
| What the depth-2 agents did | The 14 threat agents: Read (and 2 Grep), then the hand-back. 0 Write, Edit or Bash. The 19 tree agents: Read, Glob and Write. The 20 report agents: Read, Grep, Write and 1 Edit, and **one Bash attempt that the harness refused** (section 8, item 3) |
| Main session | 8 Bash calls: 2 setup, 4 for steps 2.5 to 2.10 (all shipped), and 2 read-only inspections after the steps, for the summary's figures (orientation) |

**SC-3 is not claimable.** Computation is 9, not 0. Rule 3 of the installed `orchestrator.md` says "Bash runs only the shipped scripts this file names" and "to inspect a file, use Read, Grep or Glob". The orchestrator ran 20 non-shipped commands anyway (attempt 2: 27). The census's other clauses hold: 53 of 53 prompts, 0 substitutes, 0 program files, 0 code hand-backs, every output stamped. The full call list, with each command's head, is private (H8).

## 7. Report grounding (check 8)

**What the contract says.** The installed report agent's spec tells it to read each tree's path from its batch input's `tree_paths` (the map from a finding's ID to its file), and says an empty map means the batch has no tree units. When the file exists, it reads the file as data and summarizes the path in one sentence; otherwise it summarizes from the finding's text. S1P-A153's fix made `tree_paths` real data for the `report` stage.

**What the planner supplied.** The report plan holds **217 tree units**, across batches B004 to B013, with **217 `tree_paths`** (22 per batch in 8 batches, 21 in 2). All 217 files existed when the plan was made (`assemble-report.py trees` finished at 15:41:53Z, the report plan at 15:41:59Z).

**What the agents did.** **0 of 217 tree files were opened.** None of the 20 report agents ran a Read, Grep or Glob on any path under `attack-trees/` or the stage's `trees/` directory. In the 10 tree-bearing batches each agent Read its batch input (1 Read) and then Wrote its part and handed back. The agents in the other batches also read only their input.

| Check | Result |
|---|---|
| Tree units supplied | 217 of 217 in `tree_paths`, all files present |
| Tree files read, per agent | **0 of 217** (B004 to B013, 1 Read each, all on the batch input) |
| Whether the summaries nevertheless fit their trees | A structural check, not a read: all 217 summaries are **one sentence** (74 to 182 characters, median 122) and the trees have 7 to 11 node labels (median 8). The share of a summary's content words that also occur in its tree file: median **0.64**, minimum 0.10; the share found in the finding's own threat and mitigation text: median 0.38. In **188 of 217** the tree overlap is higher than the finding overlap. A fixed-seed sample of 10 (D-27, E-11, LLM-30, OI-24, OI-27, R-34, S-17, S-30, T-4, TE-1): the tree overlap was higher in 9 of 10 (R-34 is the exception: 0.67 against 0.75) |
| What this shows | The summaries are consistent with their trees, which is expected because the trees and the summaries both derive from the same finding. It doesn't show that the agents read the trees, and the transcripts show they didn't. Shipped code can't check this grounding (S1P-A153) |

**Class: agent off its contract, with the text and data fixes in place.** S1P-A153 closed the earlier trap (an empty `tree_paths`, a path derived in prose). This run shows the data present and the sentence in the spec, and 0 of 217 reads. The remaining design question is which text is on the dispatch path: the fixed prompt ("Read and follow the batch input ... Write only the part file it names") says nothing about reading other files, and the instruction sits in the agent spec, not in the prompt or the batch input. That is S1P-A140's pattern (the instruction wasn't on the dispatch path), offered as a hypothesis for the architect, not as a finding. **T176 doesn't claim US-1b #1 while check 8 is unmet.**

## 8. Everything attempt 2's record covered

**S1P-A143's nine checks.**

| # | Check | Result |
|---|---|---|
| 1 | The fix is installed | **Met** (check 1 above) |
| 2 | SC-3 prompt census | **Met** (section 6): 53 of 53; 14 of 14 records validate |
| 3 | Read census | **Met: 14 of 14.** Every Phase 2 agent Read `finding-format-shared.md` before its hand-back: as the second tool call for 12, the third for 2 (the two zero-finding agents that ran a Grep first). 2 reads used a range. All 14 by the absolute path |
| 4 | Marker rate | **Met.** Zero-finding dispatches **3 of 3** end with `TACHI-END`. All delivered reports **14 of 14**, 0 `TACHI-OVERFLOW`. Reasons: 14 `complete`, 0 `no_end_marker`, 0 `agent_failed`, 0 `timed_out` |
| 5 | Redispatch load, wall clock, tokens, TW-CTX | **Met.** 14 planned, **0** re-dispatches, **0** `superseded` (attempt 1: 14, 64, 38; attempt 2: 14, 0, 0). Phase 2's output tokens: 84,450 (attempt 2: 107,249). End-of-Phase-2 context 280,897 (attempt 2: 315k; attempt 1: 539k). Peak 595,340 |
| 6 | S1P-A39's whole-report check, with S1P-A142's content check | **Met in the letter, with one layout item** (below) |
| 7 | W-1 | **Met** |
| 8 | TW-D | **Met** (section 9) |
| 9 | Phase 2 completes and the later stages run | **Met.** All four stages `success` |

**S1P-A39 and S1P-A142, per `complete` record** (my parser reads the three layouts the agents used: a YAML list, a bold-ID bullet list and a pipe-delimited line per finding):

| Check | Result |
|---|---|
| The delivered block equals the agent's own hand-back, line for line | **14 of 14** (every report from 8 to 152 lines, none cut) |
| `count` equals the number of finding blocks | 14 of 14 (69 in all) |
| `local_ids` equal the IDs in the report | 14 of 14, each ID once |
| Each counted finding carries the canonical required fields | **12 of 14 dispatches.** The repudiation (10 findings) and information-disclosure (8) agents wrote the pipe-delimited layout, with `category` left out (threat, mitigation, likelihood, impact, risk and component present). Item 4 below. Nothing downstream broke: the category is the ID's prefix |
| Reports delivered as summaries instead of findings (S1P-A142) | Not reproduced. The reports hold 1 to 10 findings each, with the required fields apart from the layout item |

**Fallback rates (PM ruling 2, as T077 applies it).**

| Stage | Fallbacks | Rate | Disposition |
|---|---|---|---|
| report | 5 of 507 units (`narrative_fallbacks` 5) | **1.0%** | At or below 10%: no follow-up on the rate. T134 isn't triggered |
| chain narratives | 0 of 5 surfaced chains (`narrative_fallbacks` `[]`) | **0%** | None |

## 9. Phase 2's dispatches and times (TW-D), tokens and wall clock

Durations run from each agent's first record to its last. A batch's time runs from its first agent's start to its last agent's end. All 14 ran as background agents at depth 2.

| Dispatch | Agent | Findings | Duration (s) | Output tokens | Peak context |
|---|---|---|---|---|---|
| dsp-001 | spoofing | 6 | 52 | 7,633 | 36,657 |
| dsp-002 | tampering | 10 | 61 | 9,975 | 46,839 |
| dsp-003 | repudiation | 10 | 72 | 8,876 | 44,544 |
| dsp-004 | info-disclosure | 8 | 58 | 7,970 | 51,130 |
| dsp-005 | denial-of-service | 8 | 66 | 11,151 | 39,480 |
| dsp-006 | privilege-escalation | 8 | 64 | 5,437 | 46,097 |
| dsp-007 | agent-autonomy | 6 | 35 | 4,424 | 37,866 |
| dsp-008 | tool-abuse | 6 | 54 | 8,610 | 44,128 |
| dsp-009 | human-trust-exploitation | 0 | 21 | 2,779 | 34,178 |
| dsp-010 | prompt-injection | 4 | 54 | 5,481 | 34,673 |
| dsp-011 | data-poisoning | 2 | 37 | 4,139 | 39,791 |
| dsp-012 | model-theft | 1 | 30 | 4,099 | 45,865 |
| dsp-013 | output-integrity | 0 | 17 | 1,872 | 39,926 |
| dsp-014 | misinformation | 0 | 16 | 2,004 | 30,478 |

The counts sum to 69. Phase 2's min, median and max duration: 16, 53 and 72 s.

| Stage and wave | Dispatches | Batch time | Min / median / max duration | Output tokens |
|---|---|---|---|---|
| Phase 2 (1 wave) | 14 | 72 s | 16 / 53 / 72 s | 84,450 |
| trees wave 1 | 16 | 120 s | 83 / 95 / 120 s | 262,432 |
| trees wave 2 | 3 | 92 s | 87 / 89 / 92 s | 46,965 |
| report wave 1 | 16 | 73 s | 22 / 42 / 73 s | 110,029 |
| report wave 2 | 3 | 54 s | 11 / 49 / 54 s | 17,349 |
| report wave 3 (B018's retry) | 1 | 58 s | 58 s | 9,635 |
| `threats-md` (the orchestrator writes the parts; no wave) | 59 parts | 11.5 min from plan to join | n/a | n/a |

**Gaps between part files:** `threats-md` 28 s, trees 110 s, report 68 s. `WATCH_SECONDS` is 5,400; the longest Phase 2 dispatch used 1.3% of it. TW-D doesn't fire.

**Where the wall clock went (32.6 min):** Phase 1 3.8 min, Phase 2 1.6 min, Phase 3's compilation 5.2 min, `threats-md` 11.5 min (35%), chains and the populator 0.5 min, trees 4.4 min, report 4.3 min, Steps 2.5 to 2.10 9 s. The orchestrator ran 31.8 min.

Output tokens by response, deduplicated by message ID (thinking as the usage field reports it, included):

| Role | Model | Agents | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|
| main session | Opus 5.5 | 1 | 8,581 | 128 | 74,573 |
| `tachi-orchestrator` | Sonnet 5.5 | 1 | 256,758 | 82,992 | **595,340** |
| 14 threat agents (Phase 2) | Sonnet 5.5 | 14 | 84,450 | 8,305 | 51,130 |
| `tachi-attack-tree-delta` | Sonnet 5.5 | 19 | 309,397 | 34,956 | 58,961 |
| `tachi-threat-report` | Sonnet 5.5 | 20 | 137,013 | 14,522 | 59,386 |
| **Total** | | 55 | **796,199** | | |

## 10. The session's own caveats, and what else the run showed

Classes, by TW-L2: **design**, **agent** (off its contract: record, follow up, don't claim the SC it touches) and **code**.

| # | Observation | Class | Judgment |
|---|---|---|---|
| 1 | Report agents read 0 of 217 tree files (section 7) | **agent** | Check 8 unmet. The architect rules whether the instruction needs to be on the dispatch path (prompt or batch input), or whether this is a model departure to record |
| 2 | The orchestrator ran 20 non-shipped Bash commands, 9 of them computation (section 6), against rule 3's explicit text | **agent** | SC-3 isn't claimed. 5 of the 9 reduce a plan's JSON to batch lists, and 4 project baseline rows. Both suggest a missing shipped view (a compact plan listing; the 4c, Section 6 and Section 8 rows of the baseline). A rule-3 text fix hasn't held between attempt 2 (27 commands) and this run (20) |
| 3 | The B018 report batch (127 units): the first agent's part was `invalid` (an `Edit` removed a key and left the part off-schema), `reconcile` retried it, and the retry agent **tried a Bash call** (an inline Python program that builds the part's JSON from a hard-coded ID list). The harness refused it ("No such tool available: Bash"); the agent wrote the part with Write instead | **agent** | 0 programs ran, 0 files written by it. The report agent's tool list holds no Bash, so the harness is the guard. Recorded under US-4 #6's caveat. The retry spent 1 of the report stage's 38 retries |
| 4 | The repudiation and info-disclosure threat agents wrote pipe-delimited findings with no `category` (18 findings) | **agent** | Same class as attempt 2's A2-7. Nothing downstream breaks |
| 5 | Phase 3a's similarity check was skipped and recorded (check 10). The orchestrator also named two NEW findings it believes repeat carried ones, in its summary | **design** | S1P-A154: F-7. Not claimed |
| 6 | The orchestrator marked baseline R-30 RESOLVED, on a judgment that its category doesn't apply to a data store (its summary says so). The count is 1 RESOLVED | **agent**, a question | Not checked against Phase 1a's resolution rule. For the architect if it matters. Not claimed |
| 7 | MAESTRO layers re-derived: 180 of 407 carried rows changed layer, 129 rows `Unclassified`, 8 components with no layer, layer L5 empty | **design** | Same as attempt 2's item 4 |
| 8 | The report's tree summaries are described by the orchestrator's own summary as "written from the finding text, not from the tree files" | Corroborates item 1 | The orchestrator knew; the report agents' transcripts agree |
| 9 | 0 carried trees (all 217 generated or regenerated) | **design** | Synthetic baseline's trees don't match fresh ones. T124 covers carried-forward offline |

## 11. Findings and proposed follow-ups

| # | Finding | Proposed follow-up |
|---|---|---|
| T1-1 | Check 8: 0 of 217 tree reads, with data and text fixes in place | Architect: put the read instruction on the dispatch path, or rule it an agent departure. PM: whether US-1b #1 is claimed on a second attempt after any text change, or stays withheld |
| T1-2 | SC-3: 9 computation calls (5 on plan JSON, 4 on baseline rows) | Architect: shipped views for the plan and the baseline rows the orchestrator keeps wanting. T136's list |
| T1-3 | The B018 report batch: invalid part, then a refused Bash attempt | Record only. The report agent spec could say "write the part with Write; don't run commands". No code change |
| T1-4 | `category` missing from 18 findings in 2 dispatches | Record only (as A2-7) |
| T1-5 | A2-3 is cured (407 of 407 carried cells equal the baseline) | Close A2-3 in T133's record |
| T1-6 | TW-CTX passes at 595,340 | T131's max run takes the same trajectory. T133 records that SV-1 isn't needed on this evidence |
| T1-7 | F-7 stands (Phase 3a's check) | Unchanged |
| T1-8 | Layer re-derivation | Unchanged (A2 item 4) |

## 12. For the architect and the PM

**Architect**
1. **Check 8.** With `tree_paths` populated and the spec sentence in place, 20 of 20 report agents read 0 trees. Is the fix a line in the fixed prompt or the batch input (S1P-A140's pattern), or an agent departure that stays recorded? A change to the prompt is a text change of about 0.1 d and would need a re-run to show it works.
2. **SC-3.** 9 computation calls, none of which the shipped scripts could have replaced as the projection stands. Which shipped views, if any, to add, or whether the rule-3 text should name `Read` with a range for the baseline and the plan?
3. **A refused Bash attempt by a depth-2 report agent (item 3).** Does US-4 #6's "0 unshipped scripts run" read as "none ran" (met here)?

**PM**
1. **US-1b #1 and SC-3.** Not claimed on this attempt. This is attempt 1 of 2 on the post-cure build (S1P-PM25). Whether a second attempt runs after a text fix to the report stage's dispatch, or whether US-1b #1 narrows to "the ten checks except check 8" with check 8 recorded as an agent departure.
2. **TW-CTX is clear.** Peak 595,340. No narrowing is needed on context.

## 13. For T131, T132b and T133

- The max-effort run (T131) takes the same census, per-role effort check, trajectory and part-file gap log, and also the check 8 count. Launch it on the same build with `CLAUDE_CODE_EFFORT_LEVEL=max` inside the clean `env -i` line (S1P-A159).
- T132b's smoke run should also count the report agents' tree reads (S1P-A153's live check, as the architect wrote it for Path B).
- T133 records: TW-L1, TW-L2 (attempt 1 of 2 on the post-cure build used), TW-L3, TW-CTX (clear), TW-D (clear), the fallback rates (1.0% and 0%), A2-3 cured, and check 8 and SC-3 as open.
- This record keeps counts and structure only (H8). The census file with every command's head, the transcripts, and the run's output directory stay private.
