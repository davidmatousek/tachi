# Why no wave deadline applies (#503): diagnosis, 2026-12-29

**Result.** The watch is refused because the orchestrator's Agent calls block. In `claude -p`, the Agent SDK, the desktop app and VS Code, an agent's own Agent calls run in the foreground unless the call says otherwise, and our text doesn't say. The fix that #503 proposes, starting the watch first, starts the watch but doesn't bound the wave. A design that does bound it worked in 3 of 3 small probes. Two more faults sit one layer up, in the main session (section 3).

## 1. Past runs

Source: the orchestrator transcripts of the live runs of Features 374, N3, 488, 502 and 511. Counted: each message that holds a wave's Agent calls and its watch call. 38 waves in 28 runs.

| Claude Code | Agent calls set `run_in_background` | Agent calls | Waves | The watch call |
|---|---|---|---|---|
| 2.1.331 | none, some or all | returned at once | 12 | started, 12 of 12 |
| 2.1.353 | all | returned at once | 1 | started |
| 2.1.353 | none | blocked until the agents finished | 1 | refused |
| 2.1.356 | none | blocked | 2 | refused |
| 2.1.356 | some | blocked | 1 | ran in the foreground, after the agents had finished |
| 2.1.357 | none | blocked | 5 | refused |
| 2.1.358 | none | blocked | 16 | refused |

- **24 of 24 waves with the flag unset and blocking calls had their watch refused**, with "This call has not run, because a message for you came first". Where a later call ran, every agent had already returned.
- **13 of 13 waves whose agents ran in the background got their watch.**
- **The launch differs, not only the version.** The seven 2.1.331 runs whose entry point was read were started in an interactive terminal (`cli`). Every run from 2.1.353 on was started with `claude -p` (`sdk-cli`).
- Claude Code's changelog, 2.1.302: "a subagent's own Agent calls in `claude -p`, the Agent SDK, the desktop app and VS Code now run in the foreground by default". So Feature 374's demonstration (T160, in a terminal) was right for the terminal, and didn't cover the other ways to start a session.
- **No agent hung in any of these runs**, so nothing was lost.

Longest Phase 2 dispatch: 97 s in the runs from 2.1.353 on (14 to 18 dispatches a run, `examples/agentic-app` and similar), and 1,120 s on the large fixture at max effort (Feature 374). The deadline is 5,400 s. Longest re-assessment dispatch: 25.5 s against 1,800 s (Feature 488, L6).

## 2. Probes

Claude Code 2.1.358, `claude -p`, Sonnet 5.6. A stand-in orchestrator starts one wave of two agents: one replies at once, and the other runs a 75-second script. The stand-in watch has a 20-second deadline. Times are seconds from the session's start.

| Probe | Design | Result |
|---|---|---|
| P1, twice | The watch first, in the background, then Agent calls as today (#503's fix) | The watch ran and exited 3 at its deadline. The orchestrator acted on nothing until the slow agent returned, at 84 s and 86 s. **Not bounded, 2 of 2** |
| P2 | Agents and watch in the background, then end the turn to wait | Claude Code told the orchestrator "Your report has not been delivered. Call SubagentHandback now", and it reported early, with nothing recorded. **Wave lost** |
| P3 | P2, plus tachi's own rule not to hand back while a dispatch is pending | The orchestrator answered "Waiting." each time, was nudged again, and its run ended before any record was written. **Wave lost** |
| P4, three times | Agents in the background. The watch in the foreground, in short slices, called again until every record is there or the deadline passes. The deadline is kept across slices | The slow agent was timed out at 26 to 28 s, both statuses were right, and the main session gave the right answer at 30 to 31 s while the slow agent ran on. **The wave is bounded, 3 of 3.** The session then stayed open until 83 to 84 s, and its last message was about the late agent (section 3) |

- P4's first watch call was refused in all three tries, because the fast agent's report had arrived. The refusal delivered that report. The orchestrator called the watch again at once and recorded the report only one slice later, 3 of 3. The text has to say: record first, then call again.
- The nudge in P2 and P3 is not only a probe effect. It appears in the one real run whose agents ran in the background (2.1.353). That orchestrator declined it, waited in the foreground on its own (`sleep 90`), received all 14 reports together when that command ended, and kept its wave. So the P3 design works sometimes. None of the seven terminal runs that were checked has the nudge.

## 3. The main session

**The 10-minute limit.** By default `claude -p` stops background agents after 10 minutes (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`). `/tachi.threat-model` doesn't say how to start the orchestrator, so the model chooses. In 21 `claude -p` runs:

| The orchestrator's Agent call | Runs | What the main session did |
|---|---|---|
| `run_in_background` false | 12 | waited inside the call |
| flag unset | 9 | the orchestrator ran in the background, under the limit |

One of the 9, Feature 502's run B1, was stopped at the limit and wrote no `threats.md`. No agent was stuck, and its printed result was "The threat analysis is running in the background...", which reads as a success. The Feature 502 and 511 runs after it lifted the limit. In six of the nine the orchestrator then worked for 11.7 to 17.9 minutes. **So 7 of the 21 runs would have been lost at default settings.** The other two background runs took 7.0 and 9.2 minutes. This counts our own runs, not a rate for adopters. One run that waited inside the call, Feature 488's L6, had the limit at its default and finished after 12 min 51 s.

**The late reply.** In all three P4 probes the slow agent outlived the orchestrator, and its report went to the main session. The printed `result` of `claude -p` was then a comment on that report. The wave's answer was left under `earlier_results`.

## 4. Not shown

- VS Code, the desktop app and the Agent SDK weren't tested. The changelog groups them with `claude -p`.
- The terminal wasn't tested on 2.1.358, and P4 wasn't tried there.
- The probes use two agents and short times. They don't show how P4 behaves with 14 to 16 long reports, or over a 90-minute deadline.
- No agent that truly never returns was planted. The slow agent returned after 75 s. Feature 374's plant, a read of a named pipe, no longer hangs: since Claude Code 2.1.332 that read fails after 20 s.
- In a terminal, Claude Code can move a foreground command of more than a minute to the background when an agent reports (changelog 2.1.352, for some set-ups). A `claude -p` probe can't show it.
- No probe shows a report arriving in the middle of a slice.

The probe files and transcript readers are kept privately, outside the repository.
