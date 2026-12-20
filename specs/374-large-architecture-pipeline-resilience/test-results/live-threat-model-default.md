# T130 live run: `/tachi.threat-model` on the fixture, adopter default effort, attempt 1 (W5′, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-265-gc9d088c` (branch tip `c9d088c3`; installed paths equal `d6770d0`'s). **Inputs:** [w5-setup-pr2.md](w5-setup-pr2.md) (the arrangement, dispositions (a) to (e), and section 11's decisions), tasks T130, ADR-050 D4 and D6, `contracts/part-files.md`. **Run:** one live `/tachi.threat-model`, baseline-aware, on Claude Code 2.1.331 (macOS) at `--effort medium`.

## Result

| Question | Result |
|---|---|
| Verdict | **FAIL: Step F with `unrecoverable-batch` at Phase 2.** Attempt 1 of 2 under TW-L2. Cause: a shipped-text defect in PR 2's end-marker contract (section 4), sent to the architect for a ruling before attempt 2 |
| Outputs | None under a canonical name: no `threats.md`, `threats.sarif`, `threat-report.md`, `attack-chains.md` or `attack-trees/`. The run directory holds the snapshot and `.tachi-build/` only |
| Step F | Worked as designed: `fail` ran with `--reason unrecoverable-batch`, the pre-images had nothing to restore (a fresh directory), the plan directory is kept for diagnosis, the stage record's status is `failed`, and the baseline run directory is untouched. The final reply named the failing dispatch, the remedy, the kept plan directory and the fresh-directory re-run rule |
| Phase 2 | 78 dispatches in 5 waves: 14 planned, 64 re-dispatches. 31 `complete`, 38 `superseded`, 9 `unrecovered`. Every reason on a record that isn't complete is `no_end_marker` (47). 0 `agent_failed`, 0 `timed_out`, 0 overflow |
| Output tokens | **437,758**: main session (Opus 5.5) 7,872; orchestrator (Sonnet 5.5, its pinned `sonnet`) 134,526; 78 threat agents (Sonnet 5.5) 295,360 |
| Wall time | **14 min 45 s** from submit to the final reply (the session's own timer). The orchestrator ran 13 min 51 s |
| `/usage`, "Current week (all models)" | 23% before, 24% after |
| TW-L1 | Doesn't fire (15 min, one usage window) |
| TW-L3 | Not evaluable: no `threats.md` was written. Attempt 2 evaluates it |
| TW-CTX | Doesn't fire: the orchestrator's peak context was 538,882 tokens, the main session's 71,739, with no compaction anywhere |
| TW-D | Doesn't fire: no `timed_out` record, and the longest Phase 2 dispatch took 89 s (section 3) |

## 1. The arrangement

- **Adopter.** A fresh `git clone --no-local` of `<adopter w5p2-fixture-tm>` (restore point `f809730`), with the generic repo-local identity. It was clean before the run. Input digests: the architecture `5ee33b33...` and the baseline `threats.md` `44694eb5...`, equal to the setup record's.
- **Launch (D-L2, with section 11's shell).** A detached tmux session (200 x 50), cwd the clone, in the clean environment with `SHELL=/bin/bash`, running `claude --effort medium`. No `--settings`. The banner read Opus 5.5 with medium effort. The folder-trust dialog was answered "Yes, I trust this folder". The launcher had downloaded a newer Claude Code before the launch, and the session still ran 2.1.331 (the banner).
- **Interpreter.** The clean environment's `python3` is 3.14.4. Section 10's offline run passed on it before this launch.
- **The command.** `/tachi.threat-model`, no arguments, submitted at 15:57:31 US Eastern.

## 2. What the run did, step by step

| Step | Result |
|---|---|
| Step 0 | `Baseline detected` on the fixture's baseline run directory (disposition (a)'s first item holds). `run_id` `2026-12-19T15-57-32` |
| Step 1 | Presence check exit 0 |
| Step 1.4 | `Architecture snapshot: {output_dir}/architecture.md`, byte-identical to the input |
| Step 1.5 | `plan --stage threat-model` exit 0, no stderr |
| Step 2 | One `tachi-orchestrator` dispatch, in the background. The main session waited for the final reply |
| Phase 1 | The orchestrator wrote `phase1/inventory.json` and `phase1/dispatch.json` once each. The first dispatches cover 25 components: W-1's expected count |
| Phase 2 | 5 waves. Each wave is one `tachi-stage.py watch` call (5 in all, so SC-3's one-watch-per-wave count holds) |
| Orchestrator reply | `TACHI THREAT MODEL FAILED: a Phase 2 dispatch could not be completed within the retry caps` |
| Step F | `fail --reason unrecoverable-batch`. The command routed the reply by its table's row, not by an "anything else" row (W-3) |

The orchestrator's own writes: 78 briefs, 78 records, the inventory and the dispatch table, all under `.tachi-build/`. It ran only the shipped `tachi-stage.py watch` and `ls`/`cd`/`echo`. No program file was written and no unshipped script ran.

## 3. Phase 2's dispatches and times (TW-D; T162's threshold)

| Wave | Dispatches | Batch time | Dispatch duration min / median / max | Output tokens |
|---|---|---|---|---|
| 1 (planned) | 14 | 90 s | 11 / 50 / 89 s | 104,397 |
| 2 | 16 | 16 s | 8 / 11 / 16 s | 21,025 |
| 3 | 16 | 35 s | 8 / 21 / 35 s | 42,628 |
| 4 | 16 | 51 s | 14 / 31 / 50 s | 78,271 |
| 5 | 16 | 41 s | 8 / 24 / 41 s | 49,039 |

- Durations run from each agent's first record to its last, from its transcript. A batch's time runs from its first agent's start to its last agent's end.
- Every agent ran as a background agent at spawn depth 2, under the orchestrator. Every one of the 78 ended its run with a hand-back call, so 78 reports reached the orchestrator.
- The threat agents' peak context was 74,095 tokens.

## 4. Why the batch failed: the end marker

**The finding.** A hand-back's last line is `TACHI-END` if and only if its agent read `finding-format-shared.md`. 31 of the 78 agents read it, and all 31 end with the marker. 47 didn't, and none of the 47 does. There are no exceptions, and the counts equal the records': 31 `end_marker: true`, 47 `no_end_marker`.

- **Who skipped the file.** Mostly the dispatches with few or no findings. The AI-category agents on components with no model in them end in a closing sentence of prose, such as a note that no files were written. 4 of the 9 unrecovered lineages are the misinformation agent's, 3 are the output-integrity agent's and 2 are the privilege-escalation agent's.
- **Where the ending lives.** The `TACHI-END` and `TACHI-OVERFLOW` lines are written only in `finding-format-shared.md`'s "Ending Your Report", which tells an agent to end with `TACHI-END` "too when you found nothing". The End Marker section of `dispatch-record-brief-shared.md` says that every threat agent reads that file, and that no agent spec names either line. Each threat agent's spec lists the file in its reference table "At detection start", but on this run about three in five agents opened it only when they had findings to format. The brief (`tachi.brief/1`) and the fixed dispatch line (`Read and follow the brief at <path>.`, 78 of 78) carry no ending instruction.
- **What the detector did.** It judged each report correctly by the contract: a report with any other last line is `no_end_marker`, and is re-dispatched. The re-dispatches got the same brief and the same line, so the same agents skipped the same file again, and 9 lineages ran out of attempts.
- **Classification (proposed; the architect rules).** A shipped-text defect, not an agent off its contract: the contract hangs a hard requirement of the detector on a read that the agents' own lazy-load tables don't force, and nothing on the dispatch path carries it. The fix can't edit a threat-agent spec (the F-142 invariant, KB 6). The architect's ruling and the fix are recorded with attempt 2.

**A second observation (the orchestrator's own diagnosis, not checked).** Two of the planned STRIDE dispatches ended with the marker but delivered a summary rather than each finding's full text. S1P-A39's whole-report check runs on attempt 2, where reports reach Phase 3.

## 5. SC-3, structure only (US-4 #3)

| Check | Result |
|---|---|
| Main session tools | 5 Bash and 1 Agent (`tachi-orchestrator`). No Write or Edit |
| Orchestrator dispatches | 78, all typed roster agents at spawn depth 2. 0 `general-purpose` or other substitutes |
| Prompts | 78 of 78 equal the fixed line with the dispatch's own brief path, and each brief exists |
| Watches | 5, one per Phase 2 wave |
| What the agents did | Read and Grep only, then the hand-back. No agent wrote a file, ran Bash or handed back code |

The census's per-prompt comparison and transcript reads are kept privately (H8).

## 6. For attempt 2

- Attempt 2 runs on a fresh clone of the same template, after the ruled fix is committed and installed, with a fresh install of the fixed build (W5′'s re-install is recorded in the setup record).
- It re-checks every row of this record, and adds what attempt 1 couldn't reach: TW-L3's finding count, the post-orchestrator steps (2.5 to 2.10), S1P-A39's whole-report check, W-4's `section6:mismatch` count and W-2's `inputs.architecture` path in the briefs.
- It also checks the end-marker rate on zero-finding dispatches, as the ruling sets.
