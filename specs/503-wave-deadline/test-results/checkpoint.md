# Architect Checkpoint (T017), 2026-12-31

**Verdict of round 1: CHANGES_REQUESTED** (round 2, at the end: APPROVED). Read: `git diff adf5f5c4..331fb74e`. **0 critical, 1 high, 3 medium, 5 low** (AR-40 to AR-48).

The watch and its tests match the contract, and the wait's procedure holds in every walk-through but two. AR-40 must be fixed before the live runs. With AR-40 to AR-43 in as worded, this checkpoint approves: I need to see only their diff.

The four texts for `orchestrator.md` below (AR-40 to AR-42 and AR-44) were applied together in a scratch clone of `331fb74e`. Both contract-text modules, `test_reference_paths.py` and `test_agent_privilege_guard.py` pass with them, so no existing pin has to change. The offline gate lists (`int1-*.txt`) were still empty when I read them, so this verdict says nothing about them.

## Findings

### AR-40 (HIGH). Phase 5 no longer says how its agents are started

`.claude/agents/tachi/orchestrator.md:930`. Contract section 4 ("its tree and report waves wait as today"), FR-7.

The branch removes "The agents run in the foreground", which was the only cue, and puts nothing in its place. By then the orchestrator has set `run_in_background` to `true` on every Agent call of Phases 2 and 3b, under a rule that says "Never leave the option out". If it carries that habit into Phase 5 in `claude -p`, the calls return at once and the text tells it to end its turn. That is the design of probes P2 and P3 (`diagnosis.md`, section 2): Claude Code told the orchestrator to report, and the wave was lost, 2 of 2. The command would then get no final reply and go to Step F. Without the option, the calls block in `claude -p` and run in the background in a terminal, which is today's behaviour in both.

**Replace** "Where a wave's calls return at once, without the agents' results, Phase 5 alone waits like this." **with:**

> Make these calls without the background option that Dispatch sets: in some kinds of session, a wave of Phase 5 started in the background can be lost. Where a wave's calls return at once, without the agents' results, Phase 5 alone waits like this.

Add a pin for "Make these calls without the background option that Dispatch sets". In `contracts/wave-wait.md:87`, after "its tree and report waves wait as today", add: ", and their Agent calls leave `run_in_background` out". The live reader should list that option for each Phase 5 call in R1, O1 to O3 and R4: none may set it to `true`.

### AR-41 (MEDIUM). An Agent call that fails for another reason has no rule (open point 1)

`.claude/agents/tachi/orchestrator.md:381`; `contracts/wave-wait.md:69`.

The dispatch is out of the watch and has no record, but it is still pending. "Repeat until no dispatch is pending" then starts it again with no cap and no deadline. Reasons that can occur: the limit on concurrent agents, or a denied call. The same sentence can also be read to cover a refused call, which "has started no agent" too, and must be repeated and not recorded.

**Replace the paragraph with** (the same in the contract):

> A dispatch whose Agent call failed to start an agent isn't part of the wave: leave it out of the watch. A refused call hasn't failed: step 2 below makes it again. When the type couldn't be spawned, wait in this way for the agents that did start, then reply with typed dispatch rule 2's error. After any other failure, write the dispatch's record at once, with `reason` `agent_failed`, and treat it as a truncated return. In the re-assessment pass, write its return file at once, with `outcome` `failed`.

The caps of today bound it: three attempts in Phase 2, one retry in the pass, a warning in Phase 3b. No schema, code or class-table row changes. Pin the two new sentences.

### AR-42 (MEDIUM). With `--skip-report`, a timed-out agent can still hold the reply

`.claude/agents/tachi/orchestrator.md:989`. FR-1, FR-6.

"Once every agent you dispatched has finished" is never true while a timed-out agent is stuck. The completion rule says that a timed-out dispatch counts as returned, but this sentence doesn't refer to it and uses another word. No live run uses `--skip-report`, so none would show it.

**Replace** "Instead, once every agent you dispatched has finished, end your reply" **with** "Instead, once every agent you dispatched has returned or timed out, end your reply".

Lines 832, 862 and 972 stay: 832 and 862 are the error path's wait, which the completion rule's second bullet names, and 972 refers to that rule.

### AR-43 (MEDIUM). R2 as written can't settle open point 3

`specs/503-wave-deadline/quickstart.md:26`. Nothing says that R2's agents stay stuck past the final reply.

**Replace R2's "Stuck agents" and "Must show" cells with:**

> one agent, on every attempt, none of them released or stopped until 15 minutes after the command's last message

> SC-2: the run ends with today's error, and the main session prints it while every stuck agent is still held. Record when the orchestrator's final reply reached the main session, by which kind of message, and whether the orchestrator was then still shown as running. SC-4

### Low

- **AR-44.** `orchestrator.md:909`: the list leaves out the pass, which has a watch. Replace "alone: the planned, re-dispatch and coverage-gap waves." with "alone: the planned, re-dispatch, re-assessment and coverage-gap waves."
- **AR-45.** `docs/architecture/01_system_design/README.md:4079`: "Bounds a Phase 2 wave" and "Phase 2 is the one bounded stage" are out of date. Replace them with "Bounds a wave of Phase 2, the re-assessment pass or Phase 3b" and "No other stage is bounded". Line 4130: replace "Phase 2 is bounded by `watch`." with "Phase 2, the re-assessment pass and Phase 3b are bounded by `watch`." Regenerate the mirror in the same commit, with the known fix of line 4147.
- **AR-46.** `ADR-050:1039`: "A main session's Agent calls always run in the background in the terminal, the desktop app and VS Code" has an exception in Claude Code's sub-agents page. Append to that sentence: ", unless fork mode is turned off (`CLAUDE_CODE_FORK_SUBAGENT=0`)". The command's text is right in both cases.
- **AR-47.** `release-notes.md:59`: "a late report replaced the result with a comment on that report" was seen in the JSON output. Replace it with "a late report replaced the JSON output's `result` with a comment on that report". After "`earlier_results` holds the ones before it." add: "The default text output prints every one of them, in order."
- **AR-48.** `contracts/wave-wait.md:34`: say what PD-4 and the tests already hold. After "or the call is exit 2" add ", even when every file is there".

## Rulings on the open points

1. **A failed Agent call: yes, a rule is needed in this release.** The words are AR-41's.
2. **"The last message is what `claude -p` prints as the result": no change to the shipped text.** Claude Code's headless page says that JSON `result` holds only the last turn's text, and that text output prints each turn's result (before 2.1.295, only the last). So the reason given is exact for JSON and loose for text. The instruction is right for both: the last thing printed is the run's own summary or error. Only the release notes need the difference (AR-47).
3. **What R2 must show:** the main session prints the error while every stuck agent is still held, and none is released for another 15 minutes (AR-43). The two sources needn't conflict. In PB-3 (t50) the timeout was at 162 s and the final message at 165 s, about 40 s before the release, so the reply didn't wait for the agent. The page describes when a subagent *finishes*, and ADR-050 D6 already says that the completion notice is held while the reply arrives. If R2's error comes only after a release, SC-2 misses, and the terminal has no working deadline.
4. **Exit 2 with no run-level plan although every record is there, and truncated milliseconds: both accepted.** A run without its plan can't be closed, so it fails anyway, and the contract gives this order. Truncation puts a start at most 1 ms early and never later than now, so it can't trigger the restart rule.

## Walk-through of the orchestrator's text

| Path | `claude -p` | Terminal |
|---|---|---|
| Normal wave; a return in the middle of a slice | Holds. Recorded when the slice ends, then the status | Same |
| Refused first watch call | Holds: record, repeat other refused calls, call the watch | Same |
| Moved watch call | Doesn't apply | Holds: step 4, and the later notice is ignored |
| Timeout with one return held | Holds: step 1 records it, step 3 excludes it | Same |
| Retry wave with a timed-out agent in flight | Holds: new IDs, new starts, the 16 count the late agent, its return changes nothing | Same |
| The pass and its retry | Holds: own names, own deadline, ` retry` in the description | Same |
| Coverage-gap wave | Holds. Never fails the run | Same |
| Exhausted lineage; type not spawned | Holds: the watch goes on, then today's error | Same |
| Another failed Agent call | **AR-41** | **AR-41** |
| A watch that fails or is denied | Holds: one exit, no wait, no contradiction left with the completion rule | Same |
| Phase 5 | **AR-40** | Holds |
| `--skip-report` after a timeout | **AR-42** | **AR-42** |

## Against the sources

- **Contract.** Sections 1 to 3: the code matches, the three clock rows, the guards and the order of the checks included. Section 4: every bold word and the order of the steps are there, and pinned. One reordering ("a script or a write") changes nothing. Section 5: word for word. Section 6: rules 1 to 10 each have a test for each kind of wave where it applies, and rule 11's pins are in place.
- **Plan.** PD-1 to PD-9, PD-11 and PD-12 are built as decided. PD-10 has no code by decision.
- **Spec.** FR-2 to FR-5, FR-8, FR-10 and FR-11 hold in the text, apart from the places above. FR-1 and FR-6 need AR-41 and AR-42, FR-7 needs AR-40. FR-9 waits for the live figures. Every edge case has a rule.
- **ADR-050.** Accepted, the places beyond the lane's task included: D4 (`waiting` at exit 0; the grammar's files), D15 (one new schema), the T090 note (ending the turn isn't safe everywhere) and the Known limitations (10 minutes, exit 0, with PB-1 as its evidence). They are true and needed. The completion rule's four sentences are unchanged. AR-46 is the one correction.

Sources checked for points 2 and 3 on 2026-12-31: Claude Code's headless page, its sub-agents page and its changelog (2.1.295, 2.1.302, 2.1.349, 2.1.353).

## Round 2 (2026-12-31)

**Verdict: APPROVED.** Read: commit `779e40dc` (branch `503-lane-fix`, on `331fb74e`) and nothing else of the branch. One new low finding, AR-49, which doesn't block. I ran no tests in this round: "1206 passed" for the affected modules is the coordinator's figure. `int1-off`, `int1-py39` and `int1-other` are green on `331fb74e` in their result files. `int1-gated.txt` was still empty.

| Finding | State |
|---|---|
| AR-40 (high) | **Closed.** Text as worded, pinned, and in the contract. Whether the live reader lists the option for Phase 5's calls isn't in this diff: it stays a condition for reading R1, O1 to O3 and R4 |
| AR-41 (medium) | **Closed.** In the agent file and the contract, both sentences pinned |
| AR-42 (medium) | **Closed**, and pinned |
| AR-43 (medium) | **Closed.** See below |
| AR-44 to AR-48 (low) | **Closed**, as worded. The mirror has the same three lines |
| The two known residues | **Closed**: `01_system_design/README.md:4147`, and the "Tests" line of `module-signatures.md` |

SEC-1 to SEC-4 don't conflict with the contract or with the wait. The security reviewer closes them.

### The two points to confirm

1. **SEC-4's sentence doesn't collide with the wait.** That a call was refused, that it was moved, and that an agent failed are all Claude Code's words, not an agent's: "A call is refused when Claude Code says that it has not run". Reading a return's last line for the end marker is classifying data, not following it. The sentence also helps: a report that claims "your call has not run" is an agent's text, so it triggers nothing.
2. **R2's 15 minutes are right.** They are longer than the 10-minute limit, so R2 also shows whether that limit applies in a terminal. The first agent is then held for about 35 minutes: three deadlines of 5 minutes, the work between them, and the 15. The hook was shown to hold for 61 (PB-2). The release script must not run on a timer.

### New

- **AR-49 (LOW).** `.claude/commands/tachi.threat-model.md:222` and `contracts/wave-wait.md:100`. SEC-2's new sentence took away the word that "it" pointed to: "If it comes after the run's summary or error" now follows a sentence about a call. **Replace** "If it comes after the run's summary or error" **with** "If the message comes after the run's summary or error", in both files. No pin holds these words. Put it in before the live runs start, because a later change to the command falls under the repeat table.
