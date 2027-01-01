# Plan-Stage Probes PB-1 to PB-3 (2026-12-30)

Claude Code 2.1.358, macOS, clean environment, medium effort, `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset. The main session ran on the default model (Opus 5.6), and the probe agents on Sonnet 5.6. A stand-in orchestrator starts one wave in the background and waits with a foreground watch in slices. It carries the new wait's rules in short form, and the stand-in command carries FR-10's and FR-11's. Record and exit times are seconds from the start of the process. Message times come from the transcript, whose clock starts one or two seconds later.

**The stuck agent** in PB-1 and PB-3 calls a tool of a small local server, which answers only when the tester creates a file. The threat agents' own tools can't be made to hang any more (Claude Code 2.1.332).

## PB-1. `claude -p` (OQ-4, FR-10, FR-11)

| Probe | Deadline | The stuck agent | Timed out at | Final message | Process ended | Exit | Printed result |
|---|---|---|---|---|---|---|---|
| y1 | 150 s | never returns | 159.5 | about 161 | **764.0, by itself** | 0 | the run's own summary |
| y2 | 150 s | never returns | 159.9 | about 162 | **763.9, by itself** | 0 | the run's own summary |
| z | 150 s | returns 60 s after its record | 159.7 | about 161, and again after the late report | 224.4 | 0 | the run's own summary |
| x | 690 s, 14 slices | never returns | 699.3 | 699.0 | **1,302.5, by itself** | 0 | the run's own summary |
| m50 | 150 s | returns 30 s after its record; a third agent reports at about 74 s, in the middle of a slice | 157.9 | 159.9, and again at 191.4 | 192.8 | 0 | the run's own summary |

- **FR-10 holds at default settings** (x). The main session waited inside the orchestrator's call for 696 s, past the 10-minute limit, and nothing was stopped. The stuck agent, started in the background by the orchestrator, was still held at that point too: the limit counts from the main session's last message.
- **OQ-4 is answered, 3 of 3** (y1, y2, x). The process ends by itself 10 minutes after the last message. Claude Code writes to the error stream: "Background tasks still running 10m after the last turn (subagent "dsp-002"); stopping them. Set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait indefinitely." The exit code is 0.
- **FR-11's wording works, 2 of 2** (z, m50). The late report made the main session answer once more, and it printed the summary again. In the define-stage probes, without that wording, the late report replaced the result 3 of 3 times.
- **A return in the middle of a slice** is delivered when the slice ends (m50, t50).

## PB-2. The stand-in holds for 60 minutes

One agent, in `claude -p`, started in the foreground and released by the tester after 61 minutes.

| Stand-in | How it blocks | Held |
|---|---|---|
| Server | a tool of a local server that doesn't answer | **30 minutes, then lost.** Claude Code aborts such a call: "sent no response or progress for 1800s; aborting" |
| Server, with `timeout` set to 7,200,000 in its configuration | the same | **61 minutes, until it was released.** The spare method |
| Hook | a `PreToolUse` hook on Read, with a `timeout` of 7,200, that waits for the release file when the agent is the planted one | **61 minutes, until it was released.** The agent then read its file and replied as usual |

- **PB-2 passes with the hook** (Claude Code 2.1.358), so TW-PLANT is met. It was shown for an agent in the foreground. A stuck agent in the background was held for 21 minutes in PB-1 (x), by the server tool.
- **A tool of an MCP server can't hold an agent for ever by default,** because of that 30-minute limit. The threat agents have no such tool.
- **The hook needs no stand-in definition.** It sees the agent's type and the file that it reads, so it can hold a real threat agent on a chosen brief or re-assessment input.

## PB-3. A terminal (RK-5)

An interactive session in tmux, with three agents: one reports at once, one at about 74 s, and one is released 40 s after it is timed out. Deadline 150 s.

| Probe | Slice | What happened |
|---|---|---|
| t50 | 50 s | No slice was moved. Records at 63 and 118, timeout at 162, final message at 165. **Bounded** |
| t110 | 110 s | The first slice **was moved to the background at 70.7 s**, when the second agent reported. The orchestrator recorded what it had and called the watch again. Timeout at 162. **Bounded** |

- **The slice stays under 60 seconds.** A longer one is moved in an ordinary terminal session. The changelog names only some set-ups. The recovery works, but it costs a call.
- **The terminal ignores the request to wait inside the call.** Both main sessions asked for it, and both orchestrators ran in the background. The main session said so, ended its turn and went on at the final reply. No harm, 2 of 2.
- **The late report** went to the orchestrator, which did nothing with it, and the main session printed its summary once more.

## Two faults of the probes, not of the design

- An allowlist that named the watch by its relative path refused the absolute one in a smoke test. The shipped command is always written as the text gives it.
- In m50 the orchestrator first tried to write a record with a shell command, which was refused, so the record came a slice later. tachi's orchestrator writes its records with the Write tool.

## The clock

Found while the contract was written, not by a session. A deadline that is kept across processes needs a clock that they share. In two processes, one second apart:

| Python | `time.monotonic()` | `CLOCK_UPTIME_RAW` |
|---|---|---|
| 3.9.6 (macOS's own) | 0.033, then 0.019 | 1138166.0, then 1138167.1 |
| 3.14.4 | 1138168.2, then 1138169.2 | the same |

On Python 3.9 on macOS `time.monotonic()` starts at zero in every process, so the deadline would never pass. The contract therefore uses `CLOCK_UPTIME_RAW` there.

## Not shown

A wave of 14 to 16 agents with long reports, a deadline of 90 minutes, VS Code, the desktop app and the SDK.

The probe kit is kept privately, outside the repository.
