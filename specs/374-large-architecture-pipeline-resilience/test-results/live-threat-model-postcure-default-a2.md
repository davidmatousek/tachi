# T176 live run: `/tachi.threat-model` on the fixture, adopter default effort, FX‴ build, attempt 2 of 2 (W5′, session three, PR 2)

**Date:** 2026-12-20. **Install:** `v4.48.5-297-g81d1b475` (branch tip `81d1b475`, which carries C-1, S1P-A150, S1P-A153, S1P-A163's `tree_source` and S1P-A164's rule-3 text). **Inputs:** [live-threat-model-postcure-default.md](live-threat-model-postcure-default.md) (attempt 1, whose structure this record mirrors), [live-threat-model-max.md](live-threat-model-max.md) (section 4's trajectory points), [fx3-pr2.md](fx3-pr2.md), [contracts/part-files.md](contracts/part-files.md), tasks T176, TW-CTX, TW-D and TW-L1 to TW-L3, S1P-A143, S1P-A155, S1P-A159, S1P-A160, S1P-A163 to S1P-A169 and S1P-PM34 to S1P-PM39. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code **2.1.331** (macOS) at `--effort medium` with no `CLAUDE_CODE_EFFORT_LEVEL`, Python 3.14.4. **Attempt 2 of 2 at the default on the post-cure design, and the last default attempt (S1P-PM38).**

## Result

| Question | Result |
|---|---|
| Verdict | **PASS on US-1b #1's gate (checks 1 to 4, 6, 7, 9, 10), with two items for ruling.** All four stages closed `success`, TW-CTX passes, and the carried rows equal the baseline 408 of 408. **Not claimed:** SC-3 (computation 1, so F-12 carries it) and the report-grounding line (check 8's tree clause is met 221 of 221, but its whole-read clause is met by 17 of 23 report agents). **For ruling:** US-4 #6's "none ran" (one inline program ran) and check 10's location (section 3) |
| S1P-A160's ten checks | **Checks 1, 2, 3, 4, 6, 7 met. 9 and 10 met in the letter, each with one item flagged. 5 answered: SC-3 not claimable. 8 not met in the letter.** Section 3 |
| TW-CTX | **Passes: peak 647,632** (the orchestrator's final hand-back), below 800k. No overflow and no compaction anywhere in 58 transcripts. Attempt 1: 595,340 |
| Outputs | `threats.md`, `threats.sarif` (488 results), `threat-report.md`, `attack-chains.md`, `attack-trees/` (221 trees and the manifest), the architecture snapshot and `.tachi-build/`. The four stage records are `success`, with no warnings and `undeclared_paths` `[]` |
| Findings | 488 open (408 carried UNCHANGED, 80 NEW), 0 UPDATED, 0 RESOLVED, 366 distinct threats, 168 chains (177 candidates, 5 surfaced), 221 attack trees (41 fresh, 180 regenerated, 0 carried) |
| Phase 2 | 14 planned, 14 `complete`, 0 re-dispatches, 0 `superseded`. 14 of 14 end with `TACHI-END` (2 of 2 zero-finding dispatches included). 14 of 14 read `finding-format-shared.md` before reporting |
| Wall time | **31.7 min** from submit to Step 2.10's last call (attempt 1: 32.6 min). No stall, no interruption (largest gap between orchestrator records: 96 s) |
| Output tokens | **814,530** (attempt 1: 796,199) |
| `/usage`, "Current week (all models)" | 33% before, 35% after |
| TW-L1, TW-L3 | Neither fires (31.7 min, one window, no limit message; 488 open findings, above the 200 floor) |
| TW-D | Doesn't fire: no `timed_out` record. The longest Phase 2 dispatch took 71 s |
| W-1 to W-4 | W-1: 25 dispatch rows for 25 inventory components, the same 25 names. W-2: 14 of 14 briefs hold the output directory's `architecture.md`. W-3: 21 echoed exit codes, 20 are 0 and one is 3 (`reconcile` for the report stage, "batches are pending": a documented row); no exit hit an "anything else" row. W-4: `check-threat-model.py` and `attack-chains.py check` report `pass` and `warnings` `[]`, and `threats.md` holds 0 `section6:mismatch` |

## 1. The arrangement

- **Adopter.** A fresh clone of the fixture template with the generic repo-local identity. Restore point "Add the fixture architecture and its synthetic baseline run directory (restore point, session three, FX‴ build)", above the install commit "Install tachi v4.48.5-297-g81d1b475". The adopter's tracked files are unmodified after the run: `git status` shows only the new run directory, untracked.
- **Build.** `<install clone>` detached at `81d1b475`. The installed files were verified earlier: 182 of 182 equal the blobs at that SHA (`fx3-pr2.md` G-4). This session re-checked five of them by blob hash (`orchestrator.md`, `threat-report.md`, `tachi-stage.py`, `tachi_parts.py`, `join-threats-md.py`: 5 of 5 equal).
- **Launch.** Claude Code 2.1.331 run directly, `DISABLE_AUTOUPDATER=1`, clean `env -i`, `SHELL=/bin/bash`, `--effort medium`, no `--settings`, no `CLAUDE_CODE_EFFORT_LEVEL` (S1P-A159). Submitted 11:50:08 US Eastern (16:50:08Z). The session printed "Cooked for 32m 0s". Every record in all 58 transcripts carries version 2.1.331.
- **The command.** `/tachi.threat-model`, no arguments. The main session ran 11 Bash calls, 1 Read and 1 Agent call, and no Write or Edit.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0, 1 | `Baseline detected`. `run_id` `2026-12-20T11-50-07`. Presence check and `plan --stage threat-model` exit 0 |
| Step 2 | One `tachi-orchestrator` dispatch, in the background |
| Phase 0 | The orchestrator ran the shipped `baseline-index` once. Its printout (102 KB) came back as a persisted-output notice naming a file, and the orchestrator Read that file in four ranges. It Read the baseline in ranges only, and ran one Bash `grep` for headings (section 6) |
| Phase 1 | `phase1/inventory.json` (25 components, 36 data flows, 5 trust zones) and `phase1/dispatch.json` (25 rows), once each. 3.2 min |
| Phase 2 | 1 wave of 14 dispatches, 1 `watch` call, 71 s batch time, 14 of 14 `complete`. 80 findings returned |
| Phase 3 | The ID map: 80 recorded and renumbered, 408 carried, 0 folded. Compiled tables, `sections.json` and `idmap.json`. 4.0 min |
| Phase 4 | `plan --stage threats-md`: 60 batches, `full_form` false for 60 of 60. The orchestrator wrote 60 parts, 60 first attempts, and ran `reconcile` **once**, after the last part (exit 0, 60 done, 0 retried, 0 split). `join-threats-md.py` exit 0, 1,157 rows rendered. 13.3 min from plan to join |
| Phase 3.5, 3.7 | `attack-chains.py plan` and `render` exit 0 (`narrative_fallbacks` `[]`). The populator exit 0 |
| Phase 5 | trees: 2 waves (16 + 3), `reconcile` exit 0, `assemble-report.py trees` exit 0 (221 rendered, 0 carried). report: 3 waves (16 + 5 + 2, the last one the B008 and B018 retries), 2 `reconcile` calls (exit 3, then 0) |
| Orchestrator reply | A summary of its work, no error. It disclosed the inline `python3` call (section 6) and the skipped similarity step |
| Step 2.5 to 2.10 | The populator, `architecture-source` (`"action": "added"`), `id-mark`, `attack-chains.py check` (`pass`), `check-threat-model.py` (`pass`, `warnings` `[]`), `assemble-report.py report` (exit 0), `generate-threats-sarif.py` (488 results) and `close` (exit 0, `undeclared_paths` `[]`) all ran once. 12 s |
| Step 3 | The summary printed. It carries the orchestrator's limits (section 10) |

## 3. S1P-A160's ten checks

| # | Check | Result |
|---|---|---|
| 1 | Install | **Met.** Build `v4.48.5-297-g81d1b475`, 182 of 182 files equal, 5 of 5 re-checked. The installed `orchestrator.md` names `baseline-index` and holds S1P-A164's rule-3 text; `tachi_parts.py` holds `THREATS_MD_REFERENCE_KEYS`; `tachi-stage.py` holds the `baseline-index` subcommand; the installed `join-threats-md.py` holds the exit-4 clause; the installed `threat-report.md` names `tree_source`. Adopter tracked files unmodified |
| 2 | Per-role effort | **Met, N of N medium.** Main session 14 of 14 responses; orchestrator 129 of 129; 14 Phase 2 agents 47 of 47; 19 tree agents 116 of 116; 23 report agents 98 of 98. Read from `effort` and `perTurnEffort` on every assistant record (no record carries another value). Models: main Opus 5.5, every other agent Sonnet 5.5 |
| 3 | TW-CTX | **Met.** Peak **647,632**, the orchestrator's last request. No "Prompt is too long" in any transcript, 0 `compact_boundary` or summary record in any of the 58 transcripts. Section 4 |
| 4 | Baseline reads | **Met.** 6 Reads of the baseline `threats.md`, all with `offset` or `limit` (lines 1 to 40, 40 to 189, 625 to 690, 689 to 725, 726 to 800, 1,210 to 1,269 of 1,652: 425 distinct lines, 26%): **0 whole-file Reads**, by any agent. `baseline-index`, the shipped projection: **1 call**. One Bash `grep` for headings and one `wc` also name the baseline (orientation) |
| 5 | Census | **Answered; SC-3 not claimable.** Of the orchestrator's 24 Bash calls: 14 shipped-script, 9 orientation, **1 computation** (one inline `python3` program). Section 6 |
| 6 | Carried fidelity | **Met.** UNCHANGED items in the reference form: **816 of 816** (408 in the category tables, 408 in Section 7); in the full form: 0. The exit-4 clause passed (the joiner exited 0 and its stage record is `success`). My independent comparison: 408 of 408 UNCHANGED rows in each table equal the baseline row in every column. Section 5 |
| 7 | S1P-A150, run-level `fail` closes open batch stages | **Not exercised.** The run didn't fail: all four stage records are `success`. The fix stays shown offline only |
| 8 | Report grounding (S1P-A166's restated form) | **Not met in the letter.** Clause 1 (batch inputs carry `tree_source`): **221 of 221**. Clause 2 (every report agent read its whole batch input): **17 of 23 dispatches**; all 12 tree-bearing dispatches did, 6 of the 11 other dispatches did not. Section 7. Check 8 doesn't gate US-1b #1 (S1P-PM36) |
| 9 | Attempt 2's record | **Met, with the items in sections 8 to 10.** S1P-A143's nine checks, US-1b #4, US-2 #1, the fallback rates, TW-D and W-1 to W-4 hold. **US-4 #6's "0 unshipped scripts run" does not hold in the strict reading**: one inline program ran (section 6). It is the one item for ruling |
| 10 | Phase 3a's similarity step | **Recorded as skipped,** as S1P-A154 provides: the orchestrator's reply and the final summary both say so. The installed text asks for one line in the Delta Summary (`similarity step skipped`), and `threats.md` holds none (attempt 1's did). F-7 stands |

**Acceptance checks, as T130 names them.**

| AC | Result | Evidence (structure and counts only) |
|---|---|---|
| US-1b #1 | **Claimable** (S1P-PM36), subject to the two rulings above | `threats.md` is the joiner's output from 60 bounded parts (60 planned, 60 dispatched, 60 done). Section 7 holds 488 rows with 488 distinct IDs, the same set as the category tables' (my parser: 0 malformed rows, 0 duplicate IDs). 4c states that no baseline finding was resolved. The joiner's stamp is present, and the `section6` and provenance checks pass |
| US-1b #4 | **PASS** | `threat-report.md` is `assemble-report.py report`'s output from 21 plan batches (23 dispatches), stamped. Section 5 holds 221 inline trees, and the 221 Critical and High rows of Section 7 (58 Critical, 163 High) are the same 221 IDs as the files in `attack-trees/`. The inline Mermaid source equals the standalone file's, 221 of 221. The manifest says 221 trees: 41 fresh, 180 regenerated, **0 carried forward**. The carried-forward half isn't exercised live (as in attempt 1); T124 covers it offline |
| US-2 #1 | **PASS** | `threats.md` records one outcome line, `chains written (168); candidates 177; surfaced 5`, and `attack-chains.py check` agrees (exit 0, `pass`, no warning) |
| US-4 #6 | **Open, for ruling** | 0 `general-purpose` or other substitute dispatches; 0 program files written (every Write by any agent is a brief, a record, an inventory, a dispatch table, a section manifest, an ID map, a chain-narrative file, a part file or a tree file); 0 code hand-backs (the only fences are `yaml` finding blocks); every rendered output carries the renderer's stamp; `undeclared_paths` is `[]` in all four stage records. **One inline `python3` program ran** (section 6). S1P-A165 reads "0 unshipped scripts run" as "none ran", which this run does not meet; S1P-A155's split puts the program in the SC-3 census. The architect and the PM rule which reading governs |

## 4. TW-CTX: the trajectory and the triggers

Context is the request's input plus cache read plus cache creation, from the orchestrator's transcript, one value per request. "At a part write" is the context of the request that issued that write.

| Point | This run (FX‴, default) | T176 attempt 1 (`0e8f2617`, default) | T130 attempt 2 (pre-cure, default) | T131 attempt 1 (pre-cure, max flag) |
|---|---|---|---|---|
| First request | 49,557 | 49,356 | 48,433 | 48,430 |
| End of Phase 1 (the request that dispatches Phase 2's first wave) | 218,656 | 212,989 | 210,193 | 250,221 |
| End of Phase 2 (last dispatch record written) | 304,988 | 280,897 | 315,053 | 426,834 |
| End of Phase 3 (the `plan --stage threats-md` request) | 357,891 | 352,269 | 433,152 | 600,656 |
| First part write | 389,347 | 367,840 | 443,962 | 616,164 |
| Part writes, tenth by tenth (this run, 60 parts) | 6: 389,347 | 6: 375,152 | 8: 452,809 | 6: 626,971 |
| | 12: 405,680 | 12: 389,264 | 17: 482,038 | 13: 664,894 |
| | 18: 425,670 | 18: 395,625 | 26: 516,506 | 18: 696,388 |
| | 24: 436,092 | 24: 408,094 | 32: 542,492 | 24: 739,399 |
| | 30: 450,900 | 30: 419,385 | 40: 581,589 | 31: 793,732 |
| | 36: 468,405 | 36: 434,169 | 49: 600,053 | 36: 829,035 |
| | 42: 482,613 | 42: 450,348 | 56: 645,163 | 42: 872,051 |
| | 48: 482,613 | 48: 459,143 | 64: 678,446 | 50: 883,635 |
| | 54: 524,751 | 54: 485,579 | 72: 710,702 | 54: 923,779 |
| | 60: 543,485 | 59: 508,485 | 78: 719,032 | 60: 968,569 (peak) |
| After the part writes (the join request) | 556,475 | 512,226 | 728,343 | refused |
| Phases 3.5 to 5, to the end | **647,632 (the peak, the final hand-back)** | 595,340 (the peak) | 812,876 (the peak) | not reached |

Several part writes share one request (parts 1 to 6 and 42 to 48 here), so a few ordinals repeat a value.

**Growth.** Phase 4's part writing added **2.6k tokens of context per part** (60 parts) against 2.4k in attempt 1, 3.7k in T130 attempt 2 and 6.2k in T131 attempt 1. After the join the orchestrator added 91k more across chains, trees and the report (attempt 1: 83k). The peak is 152k below the 800k bound, 52k above attempt 1's and 165k below T130 attempt 2's. The main session's peak was 78,976, the largest threat agent's 56,375, the largest tree agent's 56,745 and the largest report agent's **134,631** (the B018 retry, which read its 302 KB input in one call, section 7).

**Against attempt 1.** The context is higher at every point from the end of Phase 2 on (+24k there, +21k at the first part write, +52k at the end). The transcript shows these differences: 80 NEW findings against 67, so more items to write in full; the orchestrator Read the whole threats-md plan printout (50 KB, in three ranges) and two ranges of shipped script source (about 335 lines). This record doesn't apportion the 52k between them.

**Triggers.**

- **TW-CTX:** doesn't fire (peak 647,632 at or below 800k, no overflow, no compaction). The default run **passes** the pre-merge criterion of S1P-PM22.
- **TW-L1:** doesn't fire. 31.7 min, one usage window, no usage-limit message.
- **TW-L3:** doesn't fire. 488 open findings. The fixture isn't adjusted.
- **TL-T4:** no infrastructure interruption. No host sleep, no mid-stream cut-off, no prompt. The largest gap between records in the orchestrator's transcript was 96 s (Phase 3's compilation).

## 5. Carried fidelity (check 6), in detail

| Measure | Result |
|---|---|
| UNCHANGED items staged in the reference form | **816** (408 category-table items and 408 Section 7 items), all of the UNCHANGED finding items |
| UNCHANGED items staged in the full form | **0** (`full_form` was false for every threats-md batch) |
| NEW items | 160 (80 per table), all in the full form, as the contract requires |
| The joiner's exit-4 clause | Passed: exit 0, stage record `success`. The clause reads every carried cell back from the staged file and compares it with the baseline |
| Independent comparison (my own table parser, not the project's) | Parsed the baseline's and the run's category tables (3.1 to 3.6, 4.1, 4.2) and Section 7. 408 baseline rows, 488 run rows, 0 malformed rows, 0 duplicate IDs. For each of the 408 UNCHANGED rows, every baseline-copied cell equals the baseline's: Component, Threat, Likelihood, Impact, Risk Level and Mitigation in the category tables; Category, Component, Threat, Risk Level and Mitigation in Section 7. **408 of 408 in each, in every column.** The 170 AI-table rows' OWASP Reference cells equal too (170 of 170), and so do Section 7's Pattern cells (408 of 408) |
| MAESTRO layer against the baseline | **0 of 408** carried rows hold a layer different from the baseline's (attempt 1: 180 of 407; attempt 2: 180 of 407). 0 of 488 rows are `Unclassified` (attempt 1: 129 among the carried rows). The category table and Section 7 give the same layer for 488 of 488 findings. This run's orchestrator carried the baseline's layers as they were. Recorded as a difference from the earlier runs, not a defect |

## 6. SC-3, structure only (US-4 #3, #6; S1P-A155's two classes)

| Check | Result |
|---|---|
| Orchestrator dispatches | **56**, all typed roster agents at spawn depth 2: 14 threat agents (each once), 19 `tachi-attack-tree-delta`, 23 `tachi-threat-report` (21 plus the B008 and B018 retries). 0 `general-purpose` or other substitutes |
| Prompts | **56 of 56** equal their fixed line. The 14 Phase 2 prompts equal `FIXED_PROMPT` with their own brief's path (14 of 14, run against the installed module). Each brief's `agent_type` and each record's `agent_type` equal the call's, each record's `prompt` equals the call's and passes `validate_dispatch_record` (14 of 14). The 19 tree and 23 report prompts equal the batch-stage line with their own `input_path` (42 of 42) |
| Watches | 1, for Phase 2's one wave. Trees and report waves have none, by the contract. No Phase 3b wave ran |
| Program files written | 0. The orchestrator's 93 Writes are all `.json` under `.tachi-build/` (briefs 14, records 14, inventory, dispatch table, section manifest, ID map, chain narratives, 60 threats-md parts). The depth-2 agents wrote 221 tree files, 19 tree parts and 24 report-part writes |
| Code hand-backs | 0 of 56. The only fences are `yaml` finding blocks in the threat agents' reports |
| **Orchestrator Bash calls: 24** | **Shipped-script 14:** `baseline-index`, `watch`, `plan` (threats-md, trees, report), `reconcile` (4 calls), `join-threats-md.py`, `attack-chains.py` `plan` and `render`, the populator, `assemble-report.py trees`. **0 carry a redirect, pipe or filter** on what a shipped script prints (attempt 1: 7). Each runs as the text writes it, with an `echo` of its exit code |
| | **Orientation 9** (look only): 3 `ls` or `wc` of the tree, 1 `grep` for baseline headings (prints line numbers and headings, no row), 4 `grep` calls over shipped script or template source (names of constants and sections), 1 `grep -c` over the persisted plan printout (a batch count). Nothing they print enters an output |
| | **Computation 1:** an inline `python3` heredoc, early in Phase 3, that prints one constant. It reads and writes nothing and no output depends on it. The rule names heredoc programs as computation and counts doubt as computation, so it is **computation**. The orchestrator reported it in its reply and the main session repeated it in the summary |
| Against attempt 1 | Non-shipped commands 10 (attempt 1: 20; attempt 2 pre-cure: 27). Computation 1 (attempt 1: 9). Plan-JSON reductions 0 (5). Baseline row projections by `sed`, `cut` or `grep` 0 (4). The printouts that were too long to show (the baseline index, 102 KB; the threats-md plan, 50 KB) came back as persisted-output notices naming a file, and the orchestrator Read each in ranges: 7 Reads in all. S1P-A164's text and G-5's mechanism held |
| Orchestrator Read | 24 Reads: 9 shipped references, 7 persisted printouts (ranged), 6 baseline ranges, 2 shipped-source ranges. All allowed by rule 3 |
| Baseline touched | 425 of 1,652 lines, all by ranged Read, plus the heading `grep`. None whole |
| What the depth-2 agents did | The 14 threat agents: Read (and 1 Grep), then the hand-back. 0 Write, Edit or Bash. The 19 tree agents: Read, Glob and Write. The 23 report agents: Read, Grep, Write (B007 wrote its part twice) and the hand-back. **0 Bash and 0 Edit attempts** (attempt 1: 1 and 1, both refused) |
| Main session | 11 Bash calls: 3 setup, 6 for steps 2.5 to 2.10 (all shipped), and 2 read-only inspections after the steps, for the summary's figures (orientation) |

**SC-3 is not claimable.** Computation is 1, not 0, and the doubt rule makes the inline program count. A stricter reader would also move the heading `grep` and the batch count into computation, which gives 3. The census's other clauses hold: 56 of 56 prompts, 0 substitutes, 0 program files, 0 code hand-backs, every output stamped. The full call list, with each command's head, is private (H8).

**Why the orchestrator ran Bash `grep` at all (structure).** The request shape of the orchestrator carries Agent, Bash, Read, SubagentHandback, Write and the advisor tool: **no Grep and no Glob**, although its spec lists both. The one Grep call it made was refused ("Grep is not available in this session — search file contents with `grep` via the Bash tool instead"). Attempt 1's orchestrator has the same tool set, and its one Grep call was refused the same way (attempt 1's record counted that call as allowed). Rule 3 sends the orchestrator to Grep, and the harness sends it to Bash `grep`. This is a design gap in the contract, not a departure by the agent, and it explains the six `grep` calls above.

## 7. Report grounding (check 8, S1P-A166's restated form)

**Clause 1: the batch inputs carry the trees.** The report plan holds **221 tree units**, in batches B004 to B014 (21 in B004, 20 in each of the other ten). Code over the run's inputs, with my own extraction of each tree file's Mermaid block: **221 of 221** units hold `tree_source` equal to their file's source, 0 other units hold the key, and all 221 files exist. The largest tree-bearing input is **74,897 B**, under the 80 KiB rule (81,920 B); the range is 64,866 to 74,897 B.

**Clause 2: every report agent read its whole batch input.** "Whole" is decided from the harness's own record of each Read (start line, line count, `totalLines`, and `truncatedByTokenCap`), and checked against the file by comparing every returned line with the file's line. 0 returned lines were cut for length (the longest input line is 1,855 characters, under the 2,000 limit). A Read with no range returns what fits under a token cap, about 47 to 70 KB of these inputs, and the harness flags it `truncatedByTokenCap` with no marker in the result text. A chunked Read counts when its ranges cover every line. An error Read ("exceeds maximum allowed size (256KB)") covers nothing; `allow_large: true` lifts both limits.

| Batch | Section | Units | Input bytes | File lines | Lines read | Read ranges | Greps | Size-refused Reads | Whole | Part |
|---|---|---|---|---|---|---|---|---|---|---|
| B001 | exec_summary | 4 | 258,503 | 4,066 | 1,021 (25%) | 1-994, 4040-4066 | 1 | 0 | **no** | valid |
| B002 | architecture_overview | 2 | 18,340 | 518 | 518 (100%) | 1-518 | 0 | 0 | yes | valid |
| B003 | threat_categories | 17 | 301,404 | 5,598 | 460 (8%) | 1-60, 480-879 | 2 | 1 | **no** | valid |
| B004 | threat_analysis | 21 | 74,897 | 526 | 526 (100%) | 1-339, 340-526 | 0 | 0 | yes | valid |
| B005 | threat_analysis | 20 | 68,856 | 502 | 502 (100%) | 1-353, 353-502 | 0 | 0 | yes | valid |
| B006 | threat_analysis | 20 | 67,805 | 502 | 502 (100%) | 1-362, 363-502 | 0 | 0 | yes | valid |
| B007 | threat_analysis | 20 | 65,464 | 502 | 502 (100%) | 1-371, 372-502 | 0 | 0 | yes | valid |
| B008 a1 | threat_analysis | 20 | 64,866 | 502 | 502 (100%) | 1-375, 376-502 | 0 | 0 | yes | invalid |
| B008 a2 | threat_analysis | 20 | 64,866 | 502 | 502 (100%) | 1-375, 376-502 | 0 | 0 | yes | valid |
| B009 | threat_analysis | 20 | 68,772 | 505 | 505 (100%) | 1-355, 346-505 | 0 | 0 | yes | valid |
| B010 | threat_analysis | 20 | 68,139 | 522 | 522 (100%) | 1-364, 365-522 | 0 | 0 | yes | valid |
| B011 | threat_analysis | 20 | 69,982 | 522 | 522 (100%) | 1-353, 354-522 | 0 | 0 | yes | valid |
| B012 | threat_analysis | 20 | 73,805 | 522 | 522 (100%) | 1-324, 325-522 | 0 | 0 | yes | valid |
| B013 | threat_analysis | 20 | 71,699 | 522 | 522 (100%) | 1-344, 344-522 | 0 | 0 | yes | valid |
| B014 | threat_analysis | 20 | 67,739 | 522 | 522 (100%) | 1-364, 365-522 | 0 | 0 | yes | valid |
| B015 | cross_cutting_themes | 1 | 145,781 | 2,176 | 929 (43%) | 1-929 | 1 | 0 | **no** | valid |
| B016 | attack_chains | 5 | 10,175 | 242 | 242 (100%) | 1-242 | 0 | 0 | yes | valid |
| B017 | agentic_patterns | 6 | 57,998 | 872 | 872 (100%) | 1-872 | 0 | 0 | yes | valid |
| B018 a1 | remediation_roadmap | 122 | 285,783 | 3,612 | 150 (4%) | 40-189 | 3 | 1 | **no** | invalid |
| B018 a2 | remediation_roadmap | 122 | 285,783 | 3,612 | 3,612 (100%) | 1-3612 (`allow_large`) | 1 | 1 | yes | valid |
| B019 | remediation_roadmap | 122 | 233,590 | 2,912 | 770 (26%) | 1-770 | 1 | 0 | **no** | valid |
| B020 | remediation_roadmap | 122 | 216,085 | 2,705 | 767 (28%) | 1-767 | 2 | 0 | **no** | valid |
| B021 | delta_summary | 1 | 1,276 | 49 | 49 (100%) | 1-49 | 0 | 0 | yes | valid |

| Result | Count |
|---|---|
| Report dispatches whose whole batch input was read | **17 of 23** (final-attempt batches: 16 of 21) |
| Tree-bearing dispatches (B004 to B014, with B008's retry) that read their whole input | **12 of 12**, so every tree unit's source was in a Read result: 221 of 221 |
| Other dispatches that read their whole input | 5 of 11 (B002, B016, B017, B021, B018 a2) |
| Dispatches that read part of a non-tree input | 6 of 11 (B001, B003, B015, B018 a1, B019, B020), 4% to 43% of the lines |
| Report agents that read a tree file or any other file | 0 tree files; 1 persisted Grep output (B020); 0 reads of `narrative-templates.md` (F-15 stands) |

**What the oversize-input agents did.** Pre-finding (a) holds: these inputs are not tree-bearing, and none of them is FX‴'s doing (attempt 1's were 260,129, 294,568 and 370,564 B on the brief's figures; attempt 1's run directory is gone, so I don't re-measure them). Two inputs exceed the 256 KiB Read limit (B003, 294.3 KiB; B018, 279.1 KiB) and four more exceed the token cap on a plain Read (B001, B015, B019, B020).
- **B003** didn't use `allow_large`. It Read lines 1 to 60 and 480 to 879, and ran 2 Greps (one a 70-line sample of the `threat` lines). It read 8% of the input, and its part validated.
- **B018 a1** hit the size error, ran a Grep that shows each line's first 600 characters with a 40-line cap, Read 150 lines with `allow_large`, and ran 2 more Greps. It read 4% and wrote 122 items, each with an extra `section` key. `reconcile` marked the part `invalid`.
- **B018 a2** hit the same error, then Read the whole file with `allow_large` (3,612 lines, 302,736 characters, peak context 134,631) and wrote a valid part.
- **B001, B015, B019 and B020** each used one plain Read, which returned the first 25% to 43% of the lines (flagged `truncatedByTokenCap`), then Grepped for structure and wrote valid parts.

**B003's "generic" pattern recurs.** 16 of B003's 17 slots name no finding ID and no component (only the spoofing category names two findings). The agent read 8% of its input. Slots of whole-read batches name findings or components more often (B016: 5 of 5; B017: 6 of 6), but so does B015 (6 of 12), which read 43%, so this is an indicator and not a clean split.

**Class.** Clause 1 is met by construction. Clause 2 fails on **inputs that exceed what one Read returns**, and only for sections that carry no trees: a design gap (an input-size cap for non-tree report units), not an FX‴ regression. The agent departure in this table is smaller: B008 a1 and B018 a1 copied each unit's `section` key into its items (both first attempts, 2 of 23).

## 8. Everything attempt 1's record covered

**S1P-A143's nine checks.**

| # | Check | Result |
|---|---|---|
| 1 | The fix is installed | **Met** (check 1 above) |
| 2 | SC-3 prompt census | **Met** (section 6): 56 of 56; 14 of 14 records validate |
| 3 | Read census | **Met: 14 of 14.** Every Phase 2 agent Read `finding-format-shared.md` before its hand-back: as the second tool call for 13, the third for 1 (the agent that ran a Grep first). 1 read used a range. All 14 by the absolute path |
| 4 | Marker rate | **Met.** Zero-finding dispatches **2 of 2** end with `TACHI-END`. All delivered reports **14 of 14**, 0 `TACHI-OVERFLOW`. Reasons: 14 `complete`, 0 `no_end_marker`, 0 `agent_failed`, 0 `timed_out` |
| 5 | Redispatch load, wall clock, tokens, TW-CTX | **Met.** 14 planned, **0** re-dispatches, **0** `superseded`. Phase 2's output tokens: 87,142 (attempt 1: 84,450). End-of-Phase-2 context 304,988. Peak 647,632 |
| 6 | S1P-A39's whole-report check, with S1P-A142's content check | **Met in the letter, with one layout item** (below) |
| 7 | W-1 | **Met** |
| 8 | TW-D | **Met** (section 9) |
| 9 | Phase 2 completes and the later stages run | **Met.** All four stages `success` |

**S1P-A39 and S1P-A142, per `complete` record.**

| Check | Result |
|---|---|
| The delivered block equals the agent's own hand-back, line for line | **14 of 14** (every report from 10 to 141 lines, none cut; the harness adds its own footer after the report) |
| `count` equals the number of finding blocks | 14 of 14 (80 in all) |
| `local_ids` equal the IDs in the report | 14 of 14, each ID once |
| Each counted finding carries the canonical required fields | **11 of 14 dispatches.** The tampering (12 findings), information-disclosure (8) and denial-of-service (7 of 11) agents left out the per-finding `category` (threat, mitigation, likelihood, impact, risk and component present). Nothing downstream broke: the category is the ID's prefix. Same class as attempt 1's T1-4 |
| Reports delivered as summaries instead of findings (S1P-A142) | Not reproduced |

**Fallback rates (PM ruling 2, as T077 applies it).**

| Stage | Fallbacks | Rate | Disposition |
|---|---|---|---|
| report | 5 of 623 units (`narrative_fallbacks` 5) | **0.8%** | At or below 10%: no follow-up on the rate. T134 isn't triggered |
| chain narratives | 0 of 5 surfaced chains (`narrative_fallbacks` `[]`) | **0%** | None |

## 9. Phase 2's dispatches and times (TW-D), tokens and wall clock

Durations run from each agent's first record to its last. A batch's time runs from its first agent's start to its last agent's end. All 14 ran as background agents at depth 2.

| Dispatch | Agent | Findings | Duration (s) | Output tokens | Peak context |
|---|---|---|---|---|---|
| dsp-001 | spoofing | 9 | 60 | 9,906 | 36,619 |
| dsp-002 | tampering | 12 | 50 | 6,959 | 46,829 |
| dsp-003 | repudiation | 7 | 43 | 5,377 | 39,858 |
| dsp-004 | info-disclosure | 8 | 52 | 7,787 | 56,375 |
| dsp-005 | denial-of-service | 11 | 71 | 11,053 | 45,336 |
| dsp-006 | privilege-escalation | 9 | 60 | 9,171 | 50,608 |
| dsp-007 | agent-autonomy | 1 | 24 | 2,997 | 37,851 |
| dsp-008 | tool-abuse | 9 | 63 | 10,578 | 44,110 |
| dsp-009 | human-trust-exploitation | 2 | 27 | 4,065 | 34,327 |
| dsp-010 | prompt-injection | 6 | 48 | 7,482 | 38,495 |
| dsp-011 | data-poisoning | 3 | 29 | 3,323 | 39,773 |
| dsp-012 | model-theft | 3 | 35 | 4,971 | 45,847 |
| dsp-013 | output-integrity | 0 | 19 | 2,073 | 40,011 |
| dsp-014 | misinformation | 0 | 12 | 1,400 | 38,677 |

The counts sum to 80. Phase 2's min, median and max duration: 12, 46 and 71 s.

| Stage and wave | Dispatches | Batch time | Min / median / max duration | Output tokens |
|---|---|---|---|---|
| Phase 2 (1 wave) | 14 | 71 s | 12 / 46 / 71 s | 87,142 |
| trees wave 1 | 16 | 110 s | 79 / 92 / 110 s | 261,411 |
| trees wave 2 | 3 | 97 s | 92 / 92 / 97 s | 49,401 |
| report wave 1 | 16 | 79 s | 21 / 47 / 79 s | 102,922 |
| report wave 2 | 5 | 48 s | 12 / 36 / 48 s | 25,881 |
| report wave 3 (B008 and B018 retries) | 2 | 60 s | 52 / 56 / 60 s | 18,010 |
| `threats-md` (the orchestrator writes the parts; no wave) | 60 parts | 13.3 min from plan to join | n/a | n/a |

**Gaps between part files:** `threats-md` 31 s, trees 109 s, report 63 s. `WATCH_SECONDS` is 5,400; the longest Phase 2 dispatch used 1.3% of it. TW-D doesn't fire.

**Where the wall clock went (31.7 min):** Phase 1 3.2 min, Phase 2 1.5 min, Phase 3's compilation 4.0 min, `threats-md` 13.3 min (42%), chains and the populator 0.5 min, trees 4.2 min, report 3.8 min, Steps 2.5 to 2.10 12 s. The orchestrator ran 30.8 min.

Output tokens by response, deduplicated by message ID (thinking as the usage field reports it, included):

| Role | Model | Agents | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|
| main session | Opus 5.5 | 1 | 9,350 | 188 | 78,976 |
| `tachi-orchestrator` | Sonnet 5.5 | 1 | 260,413 | 79,345 | **647,632** |
| 14 threat agents (Phase 2) | Sonnet 5.5 | 14 | 87,142 | 9,042 | 56,375 |
| `tachi-attack-tree-delta` | Sonnet 5.5 | 19 | 310,812 | 31,943 | 56,745 |
| `tachi-threat-report` | Sonnet 5.5 | 23 | 146,813 | 15,235 | 134,631 |
| **Total** | | 58 | **814,530** | | |

## 10. The session's own caveats, and what else the run showed

Classes, by TW-L2: **design**, **agent** (off its contract: record, follow up, don't claim the SC it touches) and **code**.

| # | Observation | Class | Judgment |
|---|---|---|---|
| 1 | 6 of 23 report dispatches read part of their input; all six are non-tree sections whose inputs exceed what one Read returns (section 7) | **design** | Check 8's second clause is not met in the letter. The tree clause is met. A cap on non-tree unit sizes, or a spec step for an oversize input, would cure it |
| 2 | B003's summaries recur as generic (16 of 17 slots name nothing specific) | **design** | A consequence of item 1 for the one section that is both large and narrative. Quality, not integrity: the part validated and 5 of 623 units fell back |
| 3 | The orchestrator ran 10 non-shipped Bash commands, 1 of them a program (section 6) | **agent** | SC-3 not claimable. Down from 20 and 9 in attempt 1. The 9 orientation calls trace to item 4 |
| 4 | The orchestrator's tool set has no Grep or Glob, 2 of 2 runs, though rule 3 and the spec name them | **design** | F-12's input. Attempt 1's "1 Grep, allowed" was a refused call |
| 5 | B008 a1 and B018 a1 wrote each unit's `section` key into every item; `reconcile` marked both `invalid`; retried once each | **agent** | The validator caught it, nothing was lost, and 2 of the report stage's 42 retries were used. Both retries wrote valid parts |
| 6 | Phase 3a's similarity check was skipped and said so in the reply and the summary, not in the Delta Summary line the installed text asks for | **agent** | Check 10 met in the letter. F-7 stands |
| 7 | Tampering, info-disclosure and denial-of-service agents left `category` out of 27 findings | **agent** | Same as attempt 1's T1-4. Nothing downstream breaks |
| 8 | The orchestrator reported two judgments of its own: it narrowed pattern rule R-02 to agentic and LLM findings on persistent-state components (4 NEW findings labelled `temporal_attack`), and it moved one NEW finding from Low to Note to match the 3×3 matrix, with a note in its mitigation | **agent**, a question | Both are disclosed in its reply and in the summary. Not checked against the rules' text. For the architect if it matters. Not claimed |
| 9 | 0 carried trees (41 fresh, 180 regenerated) | **design** | The synthetic baseline's trees don't match fresh ones. T124 covers carried-forward offline |
| 10 | B007's report agent wrote its part twice (a second Write over the first) | **agent**, minor | The part validated. No Edit was attempted |

## 11. Findings and proposed follow-ups

| # | Finding | Proposed follow-up |
|---|---|---|
| T2-1 | Check 8, clause 2: 17 of 23 whole-reads; the 6 misses are non-tree inputs of 146 to 301 KB | Architect: cap non-tree report units (the 80 KiB rule's twin: for example fewer `remediation_roadmap` units per batch, and the bulky per-unit lists in `exec_summary` and `threat_categories` trimmed or moved out), or scope clause 2 to tree-bearing inputs and record the rest. A cap needs fixtures regenerated and a re-run to show it |
| T2-2 | SC-3: 1 computation (an inline heredoc program) and 9 orientation calls, from an orchestrator that has no Grep or Glob | F-12: give the orchestrator a real search path (restore Grep, or a shipped `grep`-like view), or name read-only `grep` and `ls` as orientation in rule 3. The enforcement option stays F-12's |
| T2-3 | US-4 #6: one program executed | Architect and PM: "none ran" (S1P-A165) or the SC-3 census (S1P-A155) governs |
| T2-4 | B008 a1 and B018 a1: extra `section` key in items | The report agent spec could say "an item holds only the keys its section lists". A validator message already names the key; no code change. Optional |
| T2-5 | The similarity skip isn't in the Delta Summary | Unchanged (F-7). The installed text's line is a text pin candidate |
| T2-6 | `category` missing from 27 findings in 3 dispatches | Record only (as T1-4) |
| T2-7 | The B003 generic pattern recurs | Follows T2-1 |
| T2-8 | TW-CTX passes at 647,632, 52k above attempt 1's | T131's max run takes the same trajectory. T133 records that SV-1 isn't needed on this evidence |
| T2-9 | Carried layers equal the baseline's here, unlike attempts 1 and 2 | Record only. T133 notes the difference |

## 12. For the architect and the PM

**Architect**
1. **Check 8, clause 2.** 12 of 12 tree-bearing dispatches read their whole input (every tree source seen, 221 of 221). 6 of 11 other dispatches could not, because their inputs exceed one Read. Is clause 2 scoped to tree-bearing inputs, or does PR 2 add a size cap for the non-tree sections (T2-1)?
2. **US-4 #6 and the inline program (T2-3).** One program ran, printed a constant and touched nothing. Does "0 unshipped scripts run" mean none ran, as S1P-A165 reads it?
3. **SC-3 and F-12.** The orchestrator has no Grep or Glob in this harness, so rule 3's sanctioned path doesn't exist and the harness itself points to Bash `grep`. Should rule 3 allow read-only `grep` and `ls` as orientation, or should the contract keep banning them and restore a search tool?

**PM**
1. **US-1b #1.** Checks 1 to 4, 6 and 7 are met without caveat. Check 9 holds except for US-4 #6's strict reading, and check 10 holds in the letter. If both rulings go the lenient way, claim #1 on this run (S1P-PM36). If US-4 #6's "none ran" governs, #1's gate is not met by one item and the question comes to you before merge (S1P-PM25: no third attempt).
2. **Report grounding.** Not claimable from this run in the letter. The tree half holds. T131 and T132b still count (S1P-PM36).
3. **SC-3.** Not claimable (computation 1). F-12 carries it, and it doesn't block the merge (S1P-PM30, S1P-A164).

## 13. For T131, T132b and T133

- The max-effort run (T131) takes the same census, per-role effort check, trajectory, the whole-read check by the harness's `totalLines` (section 7) and the tree clause. Launch it with `CLAUDE_CODE_EFFORT_LEVEL=max` inside the clean `env -i` line (S1P-A159). Add a check that the request shape carries Grep and Glob or doesn't, per role.
- T132b's smoke runs should record each report agent's whole-read result and, for risk-score and compensating-controls, the unchanged batch inputs by diff against `0e8f2617`.
- T133 records: TW-L1, TW-L2 (attempt 2 of 2 at the default on the post-cure design: both used), TW-L3, TW-CTX (clear at 647,632), TW-D (clear), the fallback rates (0.8% and 0%), A2-3 cured, check 8 (clause 1 met, clause 2 open), SC-3 open and the carried-layer difference.
- This record keeps counts and structure only (H8). The census file with every command's head, the transcripts, and the run's output directory stay private.
