# T131 live run (part 1): `/tachi.threat-model` on the fixture, `--effort max`, attempt 1 (W5′, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d`, the build of T130's passing attempt 2. **Inputs:** [live-threat-model-default-a2.md](live-threat-model-default-a2.md) (the comparison throughout), [live-threat-model-default.md](live-threat-model-default.md), [w5-setup-pr2.md](w5-setup-pr2.md) (sections 8 and 11), tasks T131, TW-L1, TW-L2, TW-CTX, TW-D, R-28 and H8, `.aod/results/architect-374-w5-rulings.md` (S1P-A143), ADR-050 D6 (item O-β), `contracts/part-files.md` and `contracts/cli.md`. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code **2.1.331** (macOS, the binary launched directly, auto-updater off), `--effort max`, `SHELL=/bin/bash`, the clean environment, Python 3.14.4. This orchestrating shell's analysis ran on the repository venv's 3.12. **Part 1 of T131:** the PDF run (`live-security-report.md`) is a separate record.

## Result

| Question | Result |
|---|---|
| Verdict | **FAIL: Step F with `check-failed` in Phase 4.** Attempt 1 of 2 under TW-L2 for this stage at this effort level. The orchestrator's context filled while it wrote `threats-md` parts: 60 of 64 written, then the API refused its next request with "Prompt is too long". Classification (section 10): the large-architecture context limit that PR 2 targets (TW-CTX), not a shipped-code defect that a 0.25 d fix cures. Three contributors are agent departures, and the launch form didn't carry max to the agents (item 1 of section 10) |
| Outputs | None. No `threats.md`, `threats.sarif`, `threat-report.md`, `attack-chains.md` or `attack-trees/`. The run directory holds the snapshot and `.tachi-build/` only |
| R-28 | **Not covered.** The max run was to cover the report, and it died before Phase 3.5. No trees, no chain narratives, no report part was dispatched |
| Phase 2 | Finished. 31 dispatches (14 planned, 17 re-dispatches) across 14 agent types: 30 `complete`, 1 `superseded` (`no_end_marker`), 142 new findings. The superseded dispatch's cause is in section 5 |
| Context | Orchestrator peak **968,569** (Sonnet 5.5), no compaction, no hand-back. T130 attempt 2's peak was 812,876. Section 4 |
| TW-CTX | **Fires**, harder than in attempt 2: peak above 800k, and the context ran out |
| TW-L1 | Doesn't fire (50 min 7 s wall, one usage window, no usage-limit message) |
| TW-D | Doesn't fire: no `timed_out` record, the longest Phase 2 dispatch took 76 s |
| Step F | Ran as the command text says and ended the run, but left the `threats-md` stage with no record (section 8) |
| Output tokens | **696,059** in all: main session (Opus 5.5) 29,915; orchestrator (Sonnet 5.5) 490,963; 31 threat dispatches (Sonnet 5.5) 175,181 (section 9) |
| `/usage`, "Current week (all models)" | 26% before, 28% after |
| Census | S1P-A143's checks 2, 3, 4, 7 and 8 are met (section 3). SC-3 is not claimed (section 6) |

## 1. The arrangement

- **Adopter.** A fresh `git clone --no-local` of the template `w5p2b-fixture-tm`, with the generic repo-local identity. Restore point `7c69f75`, build `v4.48.5-272-g86a791d`. The baseline run directory is the setup record's.
- **Launch.** A detached tmux session in the clean environment, `--effort max`, no `--settings`. Submitted 19:34:28 US Eastern. The main session ended at about 20:20. The orchestrator ran 2,527 s (42.1 min).
- **The effort that reached each role (a launch-form fact).** The session records its effort on every response. The main session ran **max on 22 of 22** responses. The orchestrator ran **medium on 94 of 94** and the 31 threat agents **medium on 110 of 110**, the same as T130's attempt 2 (medium on every orchestrator response). This is the form of T073's attempt 1 (`--effort max`, no `CLAUDE_CODE_EFFORT_LEVEL`), where "the session's effort did not reach the agents". T073's attempt 2 added the variable to carry max to the agents. Setup section 7 proposed the flag alone, and section 11 didn't change it. So this run exercised max on the main session, which wrote 30k output tokens, and nothing else. What it measured is a second run of the same build at the orchestrator's default effort, on a different draw. Section 10 draws the consequence.
- **The command.** `/tachi.threat-model`, no arguments.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0, 1, 1.4, 1.5 | `Baseline detected` on the baseline run directory. `run_id` `2026-12-19T19-35-06`. Presence check exit 0, snapshot written, run-level `plan --stage threat-model` exit 0 |
| Step 2 | One `tachi-orchestrator` dispatch in the background. The main session waited for the reply |
| Phase 1 | `phase1/inventory.json` (25 components, 36 data flows, 5 trust zones) and `phase1/dispatch.json` (25 rows). 5.3 min |
| Phase 2 | 3 waves (14, 16 and 1 dispatches), 3 `watch` calls, each answered by its wave. 4.4 min. 30 `complete`, 1 `superseded` |
| Phase 3 | Compilation from the returns and the baseline, `idmap.json` and `sections.json` written. 4.9 min |
| Phase 4 | `plan --stage threats-md`: **64 batches over 1,283 units** (550 open findings, 2 rows each in the category tables and Section 7, plus 183 row-section rows). The orchestrator wrote 60 parts (B001 to B058, B063, B064) in 27.3 min, then died. B059 to B062 (39 units each) were never written. No `reconcile`, no joiner run. The plan's retry budget is 0 of 128 used |
| Orchestrator end | The API refused the next request. The harness synthesized a "Prompt is too long" message as its last output. No `TACHI PLAN report` line, no `TACHI THREAT MODEL FAILED` error: no reply |
| Step 2.4 and F | Section 8 |
| Steps 2.5 to 2.10, Step 3 | Not reached |

## 3. S1P-A143's checks (the ones this run can answer)

| # | Check | Result |
|---|---|---|
| 2 | SC-3 prompt census | **Met for Phase 2.** All 31 Agent calls are typed roster agents run in the background at spawn depth 2, and 31 of 31 prompts equal `FIXED_PROMPT` with the call's own brief path. 0 `general-purpose` or other substitutes. The trees and report prompts don't exist (the run never reached them) |
| 3 | Read census | **Met: 31 of 31.** Every Phase 2 agent Read `finding-format-shared.md` before its `SubagentHandback`, within its first three tool calls, by the absolute path (attempt 2: 14 of 14) |
| 4 | Marker rate | **Met on the record, with one miss in the hand-back.** Zero-finding dispatches (`count` 0, report delivered): **3 of 3** end with `TACHI-END`. Of the 31 delivered hand-backs, **30 end with the marker as their last line**, 0 end with `TACHI-OVERFLOW`. The 31st (`dsp-006`) delivered a one-sentence hand-back, and its report never reached the dispatcher (section 5). Reasons: 30 `complete`, 1 `no_end_marker`, 0 `agent_failed`, 0 `timed_out` |
| 7 | W-1 | **Met.** 25 dispatch rows for 25 inventory components, the same 25 names, each once |
| 8 | TW-D | **Met.** The longest Phase 2 dispatch: 76 s. Batch times: 76 s (14), 39 s (16), 31 s (1). Section 5 |
| 1, 5, 6, 9 | Not answered here | Check 1 (the install) is the setup's. Check 5's load is below (17 re-dispatches, 1 `superseded`, against attempt 1's 64 and 38 and attempt 2's 0). Check 6 (whole-report parity) was not run: the run's outputs are absent and the question is the stage's, not this failure's. Check 9 fails by definition: later stages didn't run |

## 4. Context trajectory (TW-CTX)

Context is the request's input plus cache read plus cache creation, from the orchestrator's transcript, one value per request. "At a part write" is the context of the request that issued that write (it excludes the write itself).

| Point | This run (max flag) | Attempt 2 (default) | Difference |
|---|---|---|---|
| First request | 48,430 | 48,433 | 0 |
| End of Phase 1 (the request that dispatches Phase 2's first wave) | 250,221 | 210,193 | +40,028 |
| End of Phase 2 (last dispatch record written) | 426,834 | 315,053 | +111,781 |
| End of Phase 3 (the `plan --stage threats-md` request) | 600,656 | 433,152 | +167,504 |
| First part write | 616,164 | 443,962 | +172,202 |
| Part writes, tenth by tenth (the context at the request that wrote part N) | 6: 626,971 | 8: 452,809 | |
| | 13: 664,894 | 17: 482,038 | |
| | 18: 696,388 | 26: 516,506 | |
| | 24: 739,399 | 32: 542,492 | |
| | 31: 793,732 | 40: 581,589 | |
| | 36: 829,035 | 49: 600,053 | |
| | 42: 872,051 | 56: 645,163 | |
| | 50: 883,635 | 64: 678,446 | |
| | 54: 923,779 | 72: 710,702 | |
| | 60 (B058's request): **968,569, the peak** | 78: 719,032 | |
| After the part writes | refused | 728,343 | |
| Phases 3.5 to 5, to the end | not reached | 812,876 (the peak) | |

**Growth.** Phase 4's part-writing segment added **6.2k tokens of context per part** here (60 parts, 33 requests) against **3.7k** in attempt 2 (78 parts, 35 requests). This run crossed 800k at about the 31st part write. Attempt 2 never crossed 800k before Phase 5.

**What the next request needed.** The refused request would have carried about 968.6k plus B058's write, near 975k. The context limit is therefore below that figure. The harness did not compact the subagent's context, as in attempt 2.

**What finishing would have needed (an estimate, not a measurement).** B058 and B059 to B062 add about 5 parts at 6.2k, near 31k, so the context would sit near 1.0M when the parts end. Attempt 2 added about 94k between its last part write and its peak (the join, chains, the trees and report stages). That puts this run's peak near **1.09M**, about 12% above the limit it hit. A fix has to take at least about 115k out of the orchestrator's context to finish this fixture, and more for headroom.

**Where the +167k before Phase 4 came from (section 10 holds the readings):**

| Phase | This run | Attempt 2 | Difference | Cause visible in the transcript |
|---|---|---|---|---|
| Phase 1 | +202k | +162k | +40k | A longer exploration of the shipped scripts and the baseline before the first dispatch. The transcript doesn't split it further |
| Phase 2 | +177k | +105k | +72k | Wave 1 cost +95k (attempt 2: +104k). The wave of 16 re-dispatches after `dsp-006` cost **+81k** (16 briefs, 16 records, 16 returns and one more dispatch) |
| Phase 3 | +174k | +118k | +56k | The orchestrator Read the baseline's `threats.md` **11 times** (10 chunks, +137k of context in 2 minutes) and then wrote `idmap.json` and `sections.json`. Attempt 2 never Read it: it projected columns with `awk` and `cut` |

**Where Phase 4 spent more.** The part-writing segment cost 354,844 output tokens (55,219 of them thinking) for 60 parts, against 272,616 (38,529) for 78 parts in attempt 2. Part bytes are the cause: the 60 parts hold **818,248 characters** (avg 13.6k) against **585,288** for attempt 2's 78 (avg 7.5k). For the 50 batch IDs the two runs share, this run's first-attempt parts hold 671,315 characters against 339,134: **1.98 times as many**. Of the 408 distinct UNCHANGED findings in the parts written, 332 have their Threat text verbatim in the baseline (339 their Mitigation). Attempt 2 had 0 of 407 identical (item A2-3). So this run copied carried rows whole, which costs about twice the bytes, and attempt 2 cut them. That is the more faithful behaviour (A2-3's ask) and the larger context.

**What max did not spend.** The orchestrator's thinking was 129,731 tokens against attempt 2's 122,541 (+6%), consistent with both running at medium (section 1). Output was 490,963 against 415,172 (+18%), all from part bytes (above), not from thinking. The unit count is 1,283 here, against 1,206 rows the joiner rendered in attempt 2 (its plan's unit count isn't in that record, and the two figures agree in structure). That is +6% and explains little. 550 open findings here, against 512, because this draw's Phase 2 found 142 new findings against 105.

## 5. Phase 2's dispatches and times (TW-D)

Durations run from each agent's first record to its last, from its transcript. A wave's time runs from its first agent's start to its last agent's end. All 31 ran as background agents at depth 2 under the orchestrator and each ended with a hand-back call.

| Wave | Dispatches | Batch time | Min / median / max (s) | Output tokens |
|---|---|---|---|---|
| 1 (the 14 planned) | 14 | 76 s | 11 / 42 / 76 | 98,471 |
| 2 (re-dispatches of `dsp-006`, one component each) | 16 | 39 s | 16 / 27 / 39 | 71,028 |
| 3 (the last re-dispatch) | 1 | 31 s | 31 | 5,682 |

`WATCH_SECONDS` is 5,400, and the longest dispatch used 1.4% of it. No `timed_out` record: TW-D doesn't fire. The per-dispatch table is kept privately (H8).

**The superseded dispatch (`dsp-006`, `tachi-privilege-escalation`, all 17 Process components in one scope).** It read its brief, the finding format (its second call), its detection reference, the architecture and the inventory, then **wrote its whole report as a plain text turn** (13k characters, 9 findings, `TACHI-END` as the last line) and **then called `SubagentHandback` with a one-sentence message** that points at "the report above" and says it ends with the marker. The dispatcher received that sentence and nothing else. The predicate read it as no marker as the last line, correctly, and the record is `no_end_marker`, `count` 0. The orchestrator then re-dispatched the scope as 17 one-component dispatches (the D6 split, 16 in one wave and 1 after it), which returned 45 findings. This is a new failure mode (attempt 1's 47 misses were reports that omitted the marker; this one is a report that never travelled). It is an agent off its contract: the hand-back must carry the report. Its cost: 82,966 output tokens in the privilege-escalation dispatches (77,233 in the re-dispatches), against 7,600 for attempt 2's single dispatch, and **81k of the orchestrator's context** (section 4). The shipped code did what the contract says.

## 6. SC-3, structure only (US-4 #3, #6)

| Check | Result |
|---|---|
| Main session tools | 16 Bash, 4 Read, 1 Agent (`tachi-orchestrator`). No Write or Edit |
| Orchestrator dispatches | 31, all typed roster agents at depth 2 (14 planned, 17 re-dispatches). 0 substitutes |
| Orchestrator Bash | 18 calls. **4 shipped:** `tachi-stage.py watch` 3 and `plan` 1. **14 not shipped:** 13 read-only inspection commands (`ls`, `head`, `wc`, `cat`, `find`, `cut`, `grep`, `sed`, `awk`) and **1 inline Python program in a heredoc** (it compared the architecture's component lines with the baseline's component table, read-only, no file written) |
| Orchestrator Write | 126: 60 `threats-md` parts, 31 briefs, 31 records, `phase1` 2, `idmap.json` 1, `sections.json` 1. No program file |
| What the depth-2 agents did | Read 154, Grep 6, Glob 5 and the 31 hand-backs. No Write, Edit or Bash. 0 hand-backs with a fenced block in a programming language |
| Exits | No `reconcile`, joiner or later script ran, so no exit code hit an "anything else" row: W-3's model behaviour isn't tested by this run |

**SC-3 isn't claimed.** The stage didn't finish, and the inline program is a plainer departure from rule 3 of the orchestrator spec ("The only commands you run are shipped scripts that this file names") than attempt 2's `awk` and `jq` one-liners were. It is the first live inline program in a PR 2 orchestrator run. It sharpens A2-6 (item 5, section 10).

## 7. Fallback rates

None to report. The report stage and the chain narratives didn't run (R-28).

## 8. Step F, and the open `threats-md` stage

**What the main session did.** At 20:18 it found the orchestrator's last message was a "Prompt is too long" error with no `TACHI PLAN report` line and no `TACHI THREAT MODEL FAILED` error. It checked the run folder, then ran the run-level `fail` once with `--reason check-failed`, as Step 2, item 4's last row says ("any other reply: it is no result. Go to Step F with `--reason check-failed`"; `contracts/cli.md`'s S1P-A113 keeps "a reply that is no final reply goes to `check-failed`"). `fail` exited 0. Its output: the run-level stage record is `failed`, `error.code` `check-failed`, `warnings` `[]`, `undeclared_paths` `[]`; `moved` and `restored` are empty (a fresh directory, no pre-image to restore, no canonical file written); the baseline run is untouched; the plan directory is kept. The final text printed the fixed `TACHI THREAT-MODEL FAILED` error and the remedy lines, as Step F item 3 says. **Step F worked as designed.** Item 1 (the report stage's `fail`) correctly didn't run, because Step 2.9 didn't send the run there.

**Two things the output got wrong or left thin, both text-level:**
1. The fixed `check-failed` wording, "a completeness or parity check failed", is false for a dead orchestrator: no check ran. The main session said so itself in its summary ("No check actually failed"). The adopter reads the error first.
2. The run-level record's `batches` are all 0 and its `counts` empty. Nothing in it says Phase 4 got to 60 of 64 parts. That's in the kept plan directory only.

**The open stage.** The `threats-md` plan (its own plan ID and pointer exist) has **no stage record**: it holds `plan.json`, the inputs, 60 parts and an empty pre-image, and no `stage-record.json`. The contract's text:

- `.claude/commands/tachi.threat-model.md`, Step F, ends **two** stages: the `report` stage (item 1, only when Step 2.9 sent the run there) and the run-level `threat-model` stage (item 2). It has no row for a batch stage that Phase 4 or Phase 5 opened.
- `contracts/cli.md` (S1P-A113, "Why") and ADR-050 D6's item O-β ("Failure and resume") put the other batch-stage `fail` on the orchestrator: "the orchestrator has already run its stage's `fail`", and the orchestrator spec says that in Phase 4 and Phase 5 it runs the stage's `fail` first and then makes the error its reply.
- A dead orchestrator can't do that. The contract names no path for it. Its own sentence on loss, "A lost context means a re-run in a fresh `{out}`", covers the data and not the record.

**Judgment: yes, a gap in the shipped contract and text, small in impact.** Impact is observability only: the stage owns no canonical file (its pre-image is empty), so nothing on disk is wrong, and the run-level record is `failed`. But a plan with no terminal record is the state that D6's records exist to prevent, and a consumer that reads stage records sees a run that failed with one stage that neither succeeded nor failed. Whether it's a shipped-code defect under TW-L2 (a 0.25 d fix) or a text item is the architect's call. A cure would let Step F end any batch stage whose pointer has no record. The call needs `--plan-digest`: the digest is the SHA-256 of the plan's text (`tachi-stage.py`'s `plan` return), so it may be recomputable from `plan.json` on disk, which the main session can read. I haven't verified that a recomputed digest passes `fail`'s check. The main session offered to run `fail --stage threats-md` itself and didn't, on the right grounds that the digest belongs to the orchestrator.

## 9. Tokens and wall clock

Output tokens by response, deduplicated by message ID, thinking as the usage field reports it.

| Role | Model | Dispatches | Output tokens | Of which thinking | Peak context |
|---|---|---|---|---|---|
| main session | Opus 5.5 (max, 22 of 22 responses) | 1 | 29,915 | 17,280 | 114,096 |
| `tachi-orchestrator` | Sonnet 5.5 (medium) | 1 | 490,963 | 129,731 | **968,569** |
| 13 threat agent types, planned (Phase 2) | Sonnet 5.5 (medium) | 13 | 92,215 | 11,786 | 56,675 |
| `tachi-privilege-escalation` | Sonnet 5.5 (medium) | 18 (1 planned, 17 re-dispatches) | 82,966 | 7,620 | 48,046 |
| trees, report and chain agents | none | 0 | 0 | 0 | not reached |
| **Total** | | 33 | **696,059** | 166,417 | |

- **Wall clock:** submit 19:34:28 US Eastern. The orchestrator ran 42.1 min: Phase 1 5.3, Phase 2 4.4, Phase 3 4.9, Phase 4 27.3 (60 parts, 27 s per part on average; attempt 2: 78 parts in 37.3 min with a 15.4-min stall, about 17 s per part without the stall). The session's own "Total duration (wall)" reads **50 min 7 s**, including the main session's wait and its Step F.
- **`/usage`, "Current week (all models)":** 26% before, 28% after. Attempt 2 used 2 points to reach Step 3 and a full run.
- **No stall.** The longest gap between part writes was about 94 s. Attempt 2's 15.4-min mid-stream cut-off didn't recur.

## 10. Classification (TW-L2) and what the run showed

**Class: the large-architecture context limit that PR 2 targets.** TW-L2's three classes are design, agent and code. The first-order cause is the design of item O-β: the orchestrator authors every `threats-md` part in one context (`part-files.md`; ADR-050 D6), and RK-4 anticipated this by naming "TW-CTX's peak" as the figure that would show it. Reasoning:

1. **Not the orchestrator off its contract.** It wrote the parts one after another, as the text says, ran no premature `reconcile` (attempt 2's item 1 didn't recur), and stopped only because the API refused the request. It did write about two parts per response where the spec says one per response, which is in line with attempt 2's 78 parts in 28 requests, and which doesn't change the context.
2. **Not a shipped-code defect that a 0.25 d fix cures.** The run needs about 115k fewer tokens in the orchestrator's context, and the two cheap levers don't reach that alone. The ADR's one named lever, deriving Section 7 from the category rows ("about a third of the part bytes"), would save about 270k characters, near 90k to 100k tokens by this run's measured ratio. That is less than the 115k needed, and it changes what users see (the PM's lever, SV-2b's carved scope). A text fix to Phase 3's baseline reads would save at most 137k but would bring back attempt 2's truncation of carried rows, which A2-3 calls a defect. What would reach the figure is a design change (the architect's options are below), each over 0.25 d.
3. **A real contribution from three agent departures** (follow-ups, no SC claimed): the `dsp-006` hand-back that carried no report (+81k context, section 5), the 11 whole-file Reads of the baseline (+137k), and the inline Python program (section 6). Without the first two, the run would have peaked near 750k at this point and near 0.87M at the end by the same estimate, under the limit. That is a reading, not a measurement, and it shows how little margin the design has: the same build, the same fixture and the same effective effort passed at 813k and failed at over 969k.
4. **The result isn't an effort effect.** Section 1: the orchestrator and every threat agent ran at medium. Attempt 2 and this run are two draws at the same effective effort, 813k and 969k+ (at least 1.09M by the estimate). The sample is two. The spread is what matters: attempt 2's pass wasn't a margin. It also fits the fidelity reading in section 4: attempt 2 cut carried rows (A2-3), which keeps its context lower, and this run copied them whole.

**Proposed disposition (the architect rules):** count this as attempt 1 of 2 at max under TW-L2. Don't spend attempt 2 on the unchanged build: a re-run draws from the same distribution, and the failing draw cost 0.8M to 1.1M. A second attempt is useful after the architect chooses a cure.

**Cure options, for the architect, with rough sizes (my estimates, unmeasured):**
- **(a) Carried rows by reference.** For an UNCHANGED finding the part carries its ID and the judgment fields, and the joiner copies the baseline's row text by ID. This cures A2-3 (the faithful text is by construction), removes the baseline reads (-137k) and most of the carried prose in the parts (a rough 200k). Estimate: peak near 0.75M. It extends the joiner and the part contract. About 1 to 2 d, over TW-L2's 0.25.
- **(b) Dispatch the `threats-md` parts to typed agents** in waves, as the trees and report stages are. The O-β design rejected this (the tables are the orchestrator's authored cells). It moves the 818KB out of the orchestrator's context. Largest change.
- **(c) Derive Section 7 from the category rows** (D6's own named lever). About -90k to -100k alone. It's the PM's call, because users see Section 7.
- **(d) The command-layer escalation** (S-16's follow-up, T080; spec non-goal at the line that names RK-4 and TW-CTX): the command, not the orchestrator, dispatches Phase 2, so Phase 2's 177k to 430k never enters the orchestrator.
- **(e) Cheaper re-dispatch.** D6's split of a lost scope into one dispatch per component cost 81k of orchestrator context here. Splitting in halves, or capping the split's fan-out, would cost less. Text and planner change, small.

**Other observations:**

| # | Observation | Class | Judgment |
|---|---|---|---|
| 1 | The launch carried max to the main session only (section 1) | arrangement | Setup section 7 repeated T073 attempt 1's form. T073 attempt 2's `CLAUDE_CODE_EFFORT_LEVEL=max` is the form that reaches the agents. The architect and the PM rule which one R-18's "max" means for T131. At agents-at-max, T073 attempt 2's agents spent 90% of their output tokens thinking, and a re-run in that form is, if anything, more likely to fail in Phase 4, not less (whether an orchestrator at max would think more is unmeasured) |
| 2 | `dsp-006` delivered a one-sentence hand-back (section 5) | agent | Follow-up. The marker predicate did its job: a report that never reached the dispatcher left no marker, and the 17-way re-dispatch recovered every finding (45) |
| 3 | The orchestrator Read the baseline's `threats.md` whole, in 10 chunks (section 4) | agent / design | The text names no limit on it. It's the faithful way to copy carried rows when code doesn't, so it ties to cure (a) |
| 4 | The orchestrator ran an inline Python program (section 6) | agent | Rule 3 departure. Sharpens A2-6 |
| 5 | `check-failed`'s wording is false for a dead orchestrator (section 8) | text | Follow-up |
| 6 | The `threats-md` stage left with no record (section 8) | contract gap | Architect rules |

## 11. Findings and proposed follow-ups

| # | Finding | Proposed follow-up (T136's list unless noted) |
|---|---|---|
| M-1 | TW-CTX fired, and the orchestrator's context ran out at 968,569 with 60 of 64 `threats-md` parts written. The estimated completion peak is near 1.09M | The architect picks a cure from (a) to (e) before any attempt 2. SV-1 is K4's carve and isn't the cure for this |
| M-2 | Attempt 2's pass and this failure are the same build at the same effective effort (813k against 969k+) | T133 records that attempt 2's margin was not a margin. Whether TW-CTX's 800k bound (a trigger to consider SV-1) should become a hard gate on the threat-model run is the PM's call |
| M-3 | Carried-row fidelity costs context: copied whole, parts are 1.98 times larger per batch (671k against 339k characters on shared batch IDs) | Ties to A2-3. Cure (a) removes the cost and the defect together |
| M-4 | `--effort max` didn't reach the orchestrator or the agents | The architect and the PM fix T131's launch form. A re-run at agents-at-max is a new attempt count question for TW-L2 |
| M-5 | `dsp-006`'s hand-back carried no report | Follow-up on the finding format's ending section: the hand-back's message is the report. No agent spec change under F-142 unless the architect rules it (the prompt's text sentence is the lever) |
| M-6 | The 17-way re-dispatch cost 81k of orchestrator context | Cure (e) |
| M-7 | Inline Python program by the orchestrator | A2-6, with this as the first instance |
| M-8 | An orchestrator that dies leaves its batch stage with no record | Contract gap, section 8. Architect rules: a Step F row, or a documented limit. Small either way |
| M-9 | `check-failed` text and a thin run-level record for a no-reply failure | Follow-up: a Step F sentence that says the orchestrator returned no result, and the open stage's progress in the run-level record |
| M-10 | R-28 isn't covered | Section 12 |
| M-11 | The orchestrator wrote two parts per response against "one part per response" | Record only. Same as attempt 2's pattern |

## 12. For the architect and the PM

**Architect**
1. **Classification (section 10).** Confirm: design limit (TW-CTX), not a shipped-code defect for a TW-L2 fix-and-rerun. If you read the open stage (M-8) or the missing part-size bound as a shipped-code defect, say which, and whether the fix is within 0.25 d.
2. **The cure** among (a) to (e), and whether it lands in PR 2. The rows: (a) carried rows by reference (my recommendation: it cures A2-3 and the context together, and it's the only option whose estimate clears the limit with room); (c) alone doesn't clear it.
3. **T131's launch form (M-4).** Which form is "max" under R-18?
4. **The open `threats-md` stage (M-8).** A Step F row, a `fail` that recomputes the digest, or a documented limit.
5. **A2-6** (read-only commands under SC-3), now with an inline program as an instance.

**PM**
1. **R-28.** The report's max coverage can't come from this run, and a re-run of the unchanged build is expected to fail the same way. Choices: (i) hold R-28 until the architect's cure lands and the threat model completes at max; (ii) narrow R-28: the report stage's max coverage is recorded as not obtained, with the default-effort report run (attempt 2, 2 of 620 units fell back) as the live evidence; (iii) cover the report stage at max through a run that the cure makes possible. T134 is the route if TW-L1's re-plan is wanted, and TW-L1 itself did not fire.
2. **TW-CTX's severity.** A bound that fired in both fixture runs, and failed one, is a bound the plan should either enforce or retire (M-2).
3. **The PDF run's input.** Setup section 11's decision 2 applies: this run wrote no `attack-chains.md`, so the PDF takes attempt 2's directory (106 chains, 5 surfaced). That is already the decision, and this record only confirms it.

## 13. For T133 and what follows

- TW-L2 for `/tachi.threat-model` at max: attempt 1 failed (design limit, section 10); attempt 2 waits for the architect's disposition. TW-CTX: fired in both runs. TW-D: doesn't fire in either. TW-L1: doesn't fire.
- This record keeps counts and structure only (H8). The per-dispatch table, the orchestrator's command heads, the carried-text comparison and the transcript reads are in a private file. The run's private output directory and transcripts stay where they are.
