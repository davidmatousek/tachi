# Quickstart: Live Runs and Local Checks

## Local checks

Run in a scratch clone, never in the shared checkout (#365).

```bash
python3 -m pytest tests/scripts/test_wave_wait.py -q
/usr/bin/python3 --version   # on macOS: 3.9, the version whose clock the contract works around
```

## Set-up for every live run

1. Install tachi from the branch's tip into a scratch project with `scripts/install.sh`, and commit it there with a neutral message.
2. Start it in a clean environment. Leave `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset. Set both effort settings (the session's and the agents').
3. Write down: that variable's state, the Claude Code version, the model, the effort and how it was started.
4. For a lowered deadline, change `WATCH_SECONDS` and `WATCH_SECONDS_REASSESS` to 300 in the scratch project's script. That is six slices.
5. A stuck agent is held until the tester creates a release file, by a method that [`probes.md`](test-results/probes.md), PB-2, shows to hold for 60 minutes: a `PreToolUse` hook on Read, which leaves the real agent's definition as it is, or a stand-in under a roster name with a tool of a small local server whose `timeout` is raised. A server tool without that setting lets go after 30 minutes. It is stuck only when the table below says so.

## The runs

| # | Session | Input | Stuck agents | Must show |
|---|---|---|---|---|
| R1 | `claude -p`, 300 s | `arch-change` with its baseline | `tachi-spoofing` on a brief with two or more targets, never released. `tachi-tampering` on the re-assessment input, both attempts, released after the orchestrator's reply. `tachi-denial-of-service` on a brief with one target, never released | SC-1: each kind of wave timed out within one slice, while the agent is still stuck. The printed result is the run's summary. The process ends by itself. SC-4, SC-5 |
| R2b | `claude -p`, 300 s | `ascii-web-api` | one agent, on every attempt | SC-1's second run: today's error is the printed result. SC-4 |
| R2 | terminal, 300 s | `ascii-web-api` | one agent, on every attempt, none of them released or stopped until 15 minutes after the command's last message | SC-2: the run ends with today's error, and the main session prints it while every stuck agent is still held. Record when the orchestrator's final reply reached the main session, by which kind of message, and whether the orchestrator was then still shown as running. SC-4 |
| R4 | terminal | `ascii-web-api` | none | SC-2: through the trees and the report. SC-4 |
| R3 | `claude -p`, maximum effort | large fixture with its baseline, one component changed | none | SC-3: no `timed_out` record. SC-6. Stopped when the waves are over |
| O1 | `claude -p` | `agentic-app` with its baseline | none | SC-7, orchestrator over 10 minutes. SC-4 |
| O2 | `claude -p` | as R3, default effort | none | SC-7 on the large system. SC-4, SC-5, SC-6 |
| O3 | `claude -p` | as R1 | none | SC-7. SC-4, SC-5 |

**Order.** R1, O1 and O3 first. R3 when R1's first wave was timed out correctly and O1 and O3 are through Phase 2 with no early report. Then O2 when O3 has ended, R2b when O1 has ended, R2 when R1 has ended, and R4 when R2b has ended. At most four at once.

**Conditions.** No run starts before PB-2 has shown that the stand-in holds for 60 minutes. All eight run on one Claude Code version, with its automatic update off. If R1 starts no coverage-gap wave, R1 counts for the other two kinds, and the gap gets a run of its own.

## What is read from each run

For each wave: its kind, the number of agents, the time of the Agent calls and whether each returned at once, every watch call with its answer, every refused or moved call and what followed it, the time from the last return to its record, its duration and its deadline; for a timeout, when the deadline passed, when the record was written and whether the agent was still stuck; the number of returns and of records; and in the re-assessment pass, the replies that end with the end marker outside a code fence.

For each run: the permission mode, whether the run completed or its error, how the main session waited, the orchestrator's highest context, the orchestrator's own time, any report before the last wave was over, the last message, the time from it to the process's exit, the exit code and the printed result. For R3 and O2 also the slices of each wave and the tokens that the watch calls and their answers added. For R2 and R4 also the number of permission questions.

## Repeats after a repair

The PRD's table in section 5 decides which runs count again.
