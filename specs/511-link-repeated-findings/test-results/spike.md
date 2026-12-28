# The measurement: go

**Result, 2026-12-28: the frozen text meets SC-1, SC-2 and SC-3 on the held-out runs, with room to spare.** No second freeze was needed, and none is allowed.

| Target (B1 and C, held out) | Limit | Run 1 | Run 2 | Run 3 | **Median** |
|---|---|---|---|---|---|
| SC-1, wrong links among all links | 10% | 0 of 181 | 0 of 184 | 0 of 180 | **0%** (95% interval 0 to 2.1) |
| SC-2, repeats with no right link | 30% | 2 of 137 | 1 of 137 | 1 of 137 | **0.7%** (0.1 to 4.0) |
| SC-3, non-repeats with a wrong link | 10% | 0 of 57 | 0 of 57 | 0 of 57 | **0%** (0 to 6.3) |

**SC-3 rests on the blind reading.** Of the 57, 27 had been judged against one filed target only, not against their whole group. In the three runs, 18, 17 and 17 of these got a link to another carried finding. The blind reader called 14 of them the same threat in every run, and the others partial overlaps, so they count as right. About 40 of the 57 got no link at all: 0 of 40 is 0%, with an interval of 0 to 8.8. SC-3 would be missed if six of those verdicts were wrong. SC-1 would still be at its limit, 10.0% in the median run, if all of them were.

On all three runs together (367 findings): 0 of 253, 251 and 248 links wrong; 2, 1 and 1 of 179 repeats missed; 0 of 83 non-repeats wrongly linked. No finding was left unchecked, and no link broke a rule.

## With PARTIAL counted the other way

| Reading | B1 and C | All three |
|---|---|---|
| A link to a partial overlap counts as wrong | 16.7% to 18.5% of links | 22.6% to 24.5% |
| An unlinked partial overlap counts as a miss | 14.8% to 16.8% | 17.3% to 18.7% |

So about one link in four on all three runs points at a finding that overlaps only in part. That is allowed (M-3), and it is why FR-5's line tells the reader to read both.

## How it was done

[`spike/protocol.md`](spike/protocol.md) has the rules, committed (`5a539b31`) before the text was drafted.

| Step | Record |
|---|---|
| Text | Version 1, written before the tuning session had read any finding. Two runs on B2 gave 0 wrong links, 0 misses and 0 wrong links on non-repeats, so nothing was tuned. 2 of the 8 allowed runs were used |
| Freeze | Commit `01c3e95d`. Agent file `e950c70a…c9f3`, prompt `f284a6fc…633d`, contract `79919ccb…943e` ([`FROZEN.json`](spike/FROZEN.json)). The text is [`repeat-linker.frozen.md`](spike/repeat-linker.frozen.md) |
| Runs | 9 sessions (3 runs on each of B1, B2 and C), 33 dispatches of the typed agent on `claude-sonnet-5-6`, Claude Code 2.1.358, medium effort. Every dispatch made one Read, of its own input |
| Cost and time | $3.57 for the 9 sessions. 6 to 22 seconds for a run's 3 or 4 agents side by side. The largest single response was 3,711 tokens |
| Spread | 18 of 367 findings had a different link, or none, in one of the runs (B1 9, B2 7, C 2) |
| Blind reading | 20 links (B1 3, B2 1, C 16) pointed at a target that no reader had judged for that finding. The reader found 15 the same threat, 5 partial overlaps and 0 different. Prompt `4ac4048a…7cce`, `claude-opus-5-6` as in #502 |
| Second reader (OQ-5) | Before the blind reading, the first run had 3 disagreements with the labels on B1 and C, all of them repeats without a link to the named target. The second reader called 1 the same threat and 2 partial overlaps. The first is no miss: its link went to another target, which the blind reader called the same threat. The two that are misses are the two partial overlaps, so both may be the label's fault. Prompt `41ccc0e2…11ea`, verdicts in [`second-reader.json`](spike/second-reader.json) |
| Judged files | Hashes unchanged after the runs |

[`spike/results.json`](spike/results.json) holds every finding's label and its link in each run, by ID and with no finding text. `python3 spike/recount.py` prints every figure from it.

## Was it too easy?

A score of zero errors was checked before the freeze and again after it.

- **The scorer tells good from bad.** On B2, linking every finding to its group's first carried finding gives 21 of 88 links wrong, 12 of 42 repeats missed and 21 of 26 non-repeats linked. The closest by shared words gives 21 of 90, 8 of 42 and 21 of 26.
- **The labels didn't leak.** Every agent's transcript shows one Read, of its own input. The inputs hold no verdict and no trace of what v4.48.9 did with a finding.
- **The held-out data stayed held out.** The tuning session's transcript shows no read of B1, C or #502's records. The harness refuses those runs before the freeze.
- **The scale has a soft middle.** A borderline pair is labelled PARTIAL, and linking it or not both count as right. That makes the three targets easier than the words suggest. The table above, with PARTIAL counted the other way, shows the size of it.

## What this doesn't show

- One example architecture, one reader a run, and only within a group (RK-4).
- The readers and the linker are both Claude models, so they may share blind spots. A person hasn't checked the labels.
- The judged texts of the filed findings are the agents' own replies. The shipped step reads the rows that the orchestrator wrote. Live run L1 covers that.

## Deviations

1. The tuning session opened B2's label file once, to compare its two runs. It was told not to. B2 is the development set, the text was already written, and it is unchanged from version 1 (same hash).
2. The harness records Claude Code's `duration_ms`, which is far too low for a session with background agents. The times above come from the transcripts.
3. A set of B2 dispatches ran twice while tuning (t1 and t2). They aren't among the three scoring runs.
4. The two readers ran as `claude -p` sessions in empty folders, not as subagents as in #502, so that they saw no project context.
