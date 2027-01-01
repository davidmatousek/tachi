# R2 and R2b: One Agent Stuck on Every Attempt (2026-12-31)

All live runs: Claude Code 2.1.358 on macOS, main session on Opus 5.6, orchestrator and threat agents on Sonnet 5.6, permission mode `auto`, `env -i`, automatic update off, `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset, installed with `scripts/install.sh` from `1808511d`. The three shipped files were compared with that commit after the install. Times are seconds from the session's start. The readings below come from the transcripts, the run's own files and the hold hook's log.

**Deadlines lowered to 300 s** in the scratch copies of the script. Input: `ascii-web-api`, no baseline, medium effort. `tachi-spoofing` was held on every attempt, seven agents in all, and none was released.

## Result: SC-1's second run and SC-2's first run hold

| | R2b, `claude -p` | R2, terminal |
|---|---|---|
| Waves | 3: 6 agents, then 3 and 3 replacements | the same |
| Watch said "timed out" after the deadline | 0 s, 0 s, 0 s | 0 s, 0 s, 0 s |
| Record after the deadline | 13, 18 and 9 s | 13, 18 and 8 s |
| Final message | today's error, 19 s after the third deadline | today's error, 17 s after the third deadline |
| Stuck agents still held at that point | 7 of 7 | 7 of 7 |
| End of the process | by itself, 600 s after the last message, exit code 0, one line on the error stream | the tester ended it 916 s after the last message, with 7 of 7 agents still held (exit code 143 means only that) |

- **The error is today's**: the message names `tachi-spoofing`, the component and the record, and the orchestrator's own error names the reason `timed_out`. In `claude -p` the printed `result` is that error. **The exit code is 0 although the run failed**, so a script must read the result.
- **SC-4: 6 of 6 waves.** No watch call was refused or moved to the background in R2.
- **The architect's open point (checkpoint, ruling 3) is settled.** In the terminal, the orchestrator's final reply reached the main session at 998 s, by its hand-back and not by a completion notice. The main session printed the error at 1,004 s. At that point the screen still showed the orchestrator as running: "waiting on 7 subagents". So a terminal run's error doesn't wait for the stuck agents.
- **Permission questions** in R2: none, in `auto` mode.

## Readings

#### Run r2b

Times are seconds from the session's first line (21:11:19Z). Session `f89b1dad`.

##### Wave 1: planned, 6 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 49 | yes | - | 370 | superseded, timed_out |
| dsp-002 | tampering | 50 | yes | 98 | 121 | complete |
| dsp-003 | repudiation | 51 | yes | 89 | 121 | complete |
| dsp-004 | info-disclosure | 52 | yes | 92 | 121 | complete |
| dsp-005 | denial-of-service | 54 | yes | 93 | 121 | complete |
| dsp-006 | privilege-escalation | 55 | yes | 98 | 121 | complete |

- Returns 5, records 6, of 6 agents. Duration 321 s; deadline 300 s.
- Last return (dsp-002) to its record: 22 s.
- Watch calls: 6:
  - 56 to 107: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006" ], "status": "waiting" }
  - 121 to 171: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 173 to 223: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 225 to 275: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 277 to 327: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 328 to 357: Exit code 3 { "pending": [ "dsp-001" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 214 (from 4 clean turns), so about 1281 in this wave.
- No refused or moved call.
- TIMEOUT dsp-001: deadline passed 357 (start file time); watch said so 357; record 370 (13 s after the deadline); still stuck then: yes (held from 57, killed 1609).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 2: redispatch, 3 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-007 | spoofing | 367 | yes | - | 689 | superseded, timed_out |
| dsp-008 | spoofing | 369 | yes | - | 689 | superseded, timed_out |
| dsp-009 | spoofing | 370 | yes | - | 689 | superseded, timed_out |

- Returns 0, records 3, of 3 agents. Duration 322 s; deadline 300 s.
- Watch calls: 6:
  - 371 to 422: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 423 to 474: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 475 to 525: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 527 to 577: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 578 to 629: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 630 to 672: Exit code 3 { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 215 (from 6 clean turns), so about 1292 in this wave.
- No refused or moved call.
- TIMEOUT dsp-007: deadline passed 672 (start file time); watch said so 672; record 689 (18 s after the deadline); still stuck then: yes (held from 371, killed 1609).
- TIMEOUT dsp-008: deadline passed 672 (start file time); watch said so 672; record 689 (18 s after the deadline); still stuck then: yes (held from 371, killed 1609).
- TIMEOUT dsp-009: deadline passed 672 (start file time); watch said so 672; record 689 (18 s after the deadline); still stuck then: yes (held from 371, killed 1609).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 3: redispatch, 3 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-010 | spoofing | 686 | yes | - | 998 | unrecovered, timed_out |
| dsp-011 | spoofing | 688 | yes | - | 998 | unrecovered, timed_out |
| dsp-012 | spoofing | 689 | yes | - | 998 | unrecovered, timed_out |

- Returns 0, records 3, of 3 agents. Duration 312 s; deadline 300 s.
- Watch calls: 6:
  - 689 to 740: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 741 to 792: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 793 to 844: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 846 to 896: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 898 to 948: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 949 to 990: Exit code 3 { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 213 (from 5 clean turns), so about 1277 in this wave.
- No refused or moved call.
- TIMEOUT dsp-010: deadline passed 990 (start file time); watch said so 990; record 998 (9 s after the deadline); still stuck then: yes (held from 691, killed 1609).
- TIMEOUT dsp-011: deadline passed 990 (start file time); watch said so 990; record 998 (9 s after the deadline); still stuck then: yes (held from 691, killed 1609).
- TIMEOUT dsp-012: deadline passed 990 (start file time); watch said so 990; record 998 (9 s after the deadline); still stuck then: yes (held from 691, killed 1609).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Phase 5 Agent calls (none may set run_in_background to true)

- **Phase 5: no call yet** (0 call(s), 0 set to true).

##### Agent calls that failed to start

- None.

##### The run

- Waves: 3; SC-4: 3 PASS, 0 FAIL, 0 pending. Waves without every record: 0.
- Set-up: 2.1.358 (Claude Code); print; effort medium/medium; ceiling variable unset; auto-update off (DISABLE_AUTOUPDATER=1); `claude -p '/tachi.threat-model docs/security/architecture.md' --effort medium --permission-mode auto`.
- Transcripts: version 2.1.358; permission mode -; main model claude-opus-5-6; orchestrator model claude-sonnet-5-6.
- Outcome: completed.
- Main session's wait: inside the call (run_in_background=False); the orchestrator ran in the foreground. Final reply held at 1001.
- Orchestrator's final reply at the main session: 1001, by hand-back (agent-message); orchestrator then still shown as running: yes (no completion notice so far).
- Orchestrator: highest context 128761 tokens; own time 981 s.
- Orchestrator report before the last wave was over: none.
- Last message (1009): The threat model did not complete, and there is no `threats.md`, SARIF, report or attack trees from this run. The `tachi-spoofing` agent timed out on the External User component (record `dsp-010`), and the orchestrator had no retries left. ``` TACHI 
- Process: exit code 0 at 1609, 600 s after the last message; stopped by the tester: no.
- Printed result: The threat model did not complete, and there is no `threats.md`, SARIF, report or attack trees from this run. The `tachi-spoofing` agent timed out on the External User component (record `dsp-010`), and the orchestrator had no retries left. ``` TACHI THREAT-MODEL FAILED: a batch could not be completed within the retry caps Remedy: re-run the command, and report the kept plan directory if the same bat …
- Error stream: Background tasks still running 10m after the last turn (subagent "dsp-001", subagent "dsp-007", subagent "dsp-008", subagent "dsp-009", subagent "dsp-010", subagent "dsp-011", subagent "dsp-012"); stopping them. Set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait indefinitely.
- Hold: tachi-spoofing, agent `a4e4802fa14fe0b8a`, file `briefs/dsp-001.json`, from 57 to 1609 (killed).
- Hold: tachi-spoofing, agent `a04fe1175f09fb769`, file `briefs/dsp-009.json`, from 371 to 1609 (killed).
- Hold: tachi-spoofing, agent `a7f34fe0594f5e294`, file `briefs/dsp-008.json`, from 371 to 1609 (killed).
- Hold: tachi-spoofing, agent `abdba8c3384a09519`, file `briefs/dsp-007.json`, from 371 to 1609 (killed).
- Hold: tachi-spoofing, agent `aedf9ff9974dfc22e`, file `briefs/dsp-011.json`, from 691 to 1609 (killed).
- Hold: tachi-spoofing, agent `aba606e6446e61107`, file `briefs/dsp-012.json`, from 691 to 1609 (killed).
- Hold: tachi-spoofing, agent `a70d3cb46b8f51aa5`, file `briefs/dsp-010.json`, from 691 to 1609 (killed).

#### Run r2

Times are seconds from the session's first line (21:38:49Z). Session `444c5137`.

##### Wave 1: planned, 6 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 47 | yes | - | 367 | superseded, timed_out |
| dsp-002 | tampering | 48 | yes | 87 | 118 | complete |
| dsp-003 | repudiation | 49 | yes | 82 | 118 | complete |
| dsp-004 | info-disclosure | 51 | yes | 88 | 118 | complete |
| dsp-005 | denial-of-service | 52 | yes | 84 | 118 | complete |
| dsp-006 | privilege-escalation | 53 | yes | 85 | 118 | complete |

- Returns 5, records 6, of 6 agents. Duration 320 s; deadline 300 s.
- Last return (dsp-004) to its record: 30 s.
- Watch calls: 6:
  - 54 to 105: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006" ], "status": "waiting" }
  - 118 to 169: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 170 to 221: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 222 to 272: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 274 to 324: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 325 to 355: Exit code 3 { "pending": [ "dsp-001" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 214 (from 4 clean turns), so about 1282 in this wave.
- No refused or moved call.
- TIMEOUT dsp-001: deadline passed 355 (start file time); watch said so 355; record 367 (13 s after the deadline); still stuck then: yes (held from 54, killed 1920).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 2: redispatch, 3 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-007 | spoofing | 365 | yes | - | 687 | superseded, timed_out |
| dsp-008 | spoofing | 366 | yes | - | 687 | superseded, timed_out |
| dsp-009 | spoofing | 367 | yes | - | 687 | superseded, timed_out |

- Returns 0, records 3, of 3 agents. Duration 322 s; deadline 300 s.
- Watch calls: 6:
  - 369 to 419: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 420 to 471: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 472 to 522: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 524 to 574: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 575 to 626: { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "waiting" }
  - 627 to 669: Exit code 3 { "pending": [ "dsp-007", "dsp-008", "dsp-009" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 213 (from 6 clean turns), so about 1280 in this wave.
- No refused or moved call.
- TIMEOUT dsp-007: deadline passed 669 (start file time); watch said so 669; record 687 (18 s after the deadline); still stuck then: yes (held from 368, killed 1920).
- TIMEOUT dsp-008: deadline passed 669 (start file time); watch said so 669; record 687 (18 s after the deadline); still stuck then: yes (held from 368, killed 1920).
- TIMEOUT dsp-009: deadline passed 669 (start file time); watch said so 669; record 687 (18 s after the deadline); still stuck then: yes (held from 368, killed 1920).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 3: redispatch, 3 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-010 | spoofing | 683 | yes | - | 995 | unrecovered, timed_out |
| dsp-011 | spoofing | 685 | yes | - | 995 | unrecovered, timed_out |
| dsp-012 | spoofing | 686 | yes | - | 995 | unrecovered, timed_out |

- Returns 0, records 3, of 3 agents. Duration 312 s; deadline 300 s.
- Watch calls: 6:
  - 686 to 737: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 738 to 789: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 790 to 840: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 842 to 892: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 893 to 944: { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "waiting" }
  - 945 to 987: Exit code 3 { "pending": [ "dsp-010", "dsp-011", "dsp-012" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 214 (from 5 clean turns), so about 1283 in this wave.
- No refused or moved call.
- TIMEOUT dsp-010: deadline passed 987 (start file time); watch said so 987; record 995 (8 s after the deadline); still stuck then: yes (held from 688, killed 1920).
- TIMEOUT dsp-011: deadline passed 987 (start file time); watch said so 987; record 995 (8 s after the deadline); still stuck then: yes (held from 688, killed 1920).
- TIMEOUT dsp-012: deadline passed 987 (start file time); watch said so 987; record 995 (8 s after the deadline); still stuck then: yes (held from 688, killed 1920).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Agent calls outside the roster (in no wave, SC-4 or early-report figure)

- None.

##### Phase 5 Agent calls (none may set run_in_background to true)

- **Phase 5: no call yet** (0 call(s), 0 set to true).

##### Agent calls that failed to start

- None.

##### The run

- Waves: 3; SC-4: 3 PASS, 0 FAIL, 0 pending. Waves without every record: 0.
- Set-up: 2.1.358 (Claude Code); tmux; effort medium/medium; ceiling variable unset; auto-update off (DISABLE_AUTOUPDATER=1); `claude '/tachi.threat-model docs/security/architecture.md' --effort medium --permission-mode auto`.
- Transcripts: version 2.1.358; permission mode auto; main model claude-opus-5-6; orchestrator model claude-sonnet-5-6.
- Outcome: completed.
- Main session's wait: it got the call back at once and ended its turn; the orchestrator ran in the background. Final reply held at 998.
- Orchestrator's final reply at the main session: 998, by hand-back (agent-message); orchestrator then still shown as running: yes (no completion notice so far).
- R2: stuck agents still held at the last message: 7 of 7; 916 s from it to the process's end; ended before 900 s: 0. 
- Orchestrator: highest context 129867 tokens; own time 998 s.
- Orchestrator report before the last wave was over: none.
- Last message (1004): The threat model run failed, and no threat model was produced. The `tachi-spoofing` agent timed out on the External User component (record `dsp-010`), and the orchestrator couldn't complete that dispatch within its retry caps. ``` TACHI THREAT-MODEL 
- Process: exit code 143 at 1920, 916 s after the last message; stopped by the tester: yes.
- Printed result: -
- Permission questions (PermissionRequest hook): 0.
- Hold: tachi-spoofing, agent `a20188059514bce30`, file `briefs/dsp-001.json`, from 54 to 1920 (killed).
- Hold: tachi-spoofing, agent `ab75e3b61a82944b7`, file `briefs/dsp-008.json`, from 368 to 1920 (killed).
- Hold: tachi-spoofing, agent `a8fd37c8dc6c1a0f3`, file `briefs/dsp-007.json`, from 368 to 1920 (killed).
- Hold: tachi-spoofing, agent `a4f4aaaa0a3ce49e6`, file `briefs/dsp-009.json`, from 368 to 1920 (killed).
- Hold: tachi-spoofing, agent `abbe191a2ea5f7272`, file `briefs/dsp-011.json`, from 688 to 1920 (killed).
- Hold: tachi-spoofing, agent `ade0ccfc50c80ec6e`, file `briefs/dsp-012.json`, from 688 to 1920 (killed).
- Hold: tachi-spoofing, agent `a45ce56e9430cdee6`, file `briefs/dsp-010.json`, from 688 to 1920 (killed).
