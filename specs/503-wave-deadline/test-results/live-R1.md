# R1: Stuck Agents in Every Kind of Wave, `claude -p` (2026-12-31)

All live runs: Claude Code 2.1.358 on macOS, main session on Opus 5.6, orchestrator and threat agents on Sonnet 5.6, permission mode `auto`, `env -i`, automatic update off, `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset, installed with `scripts/install.sh` from `1808511d`. The three shipped files were compared with that commit after the install. Times are seconds from the session's start. The readings below come from the transcripts, the run's own files and the hold hook's log.

**Deadlines lowered to 300 s** (six slices) in the scratch copy of the script. Input: `arch-change` with its baseline, medium effort.

## Result: SC-1 holds for 3 of 3 kinds of wave

| Wave | Stuck agent | Watch said "timed out" after the deadline | Record after the deadline | Still stuck then |
|---|---|---|---|---|
| Phase 2, planned (9 agents) | `tachi-spoofing`, never released | 0 s | 29 s | yes |
| Phase 2, retry (13 agents) | none | not reached | | |
| Re-assessment (8 agents) | `tachi-tampering` | 0 s | 4 s | yes |
| Re-assessment, retry (1 agent) | `tachi-tampering` again | 0 s | 3 s | yes |
| Coverage gap (11 agents) | `tachi-denial-of-service`, twice, never released | 0 s | **53 s** | yes |

- **The run went on by today's rules each time**: the timed-out planned agent was replaced by one agent for each component; the re-assessment was tried once more, and its 5 findings stayed UNCHANGED with a warning; the two coverage gaps were reported as unresolved.
- **The coverage-gap records came 53 s after the deadline**, 3 s more than one slice. The watch reported on time. The orchestrator then took one turn of 44 s, in which it wrote both records together with the ID map. For the product manager to rule on.
- **Late agents (FR-11).** The two held `tachi-tampering` agents were released 30 s after the orchestrator's final reply, and both reported to the main session after its summary. It printed the run's summary again each time, word for word, and nothing else. The printed `result` is that summary, and `earlier_results` holds the two before it.
- **The process ended by itself** 600 s after the last message, with exit code 0, while three agents were still stuck. The error stream has Claude Code's one line about it.
- **SC-4**: 5 of 5 waves. **SC-5**: all 9 re-assessment replies, the two late ones included, ended with the end marker outside a code fence.

## Readings

#### Run r1

Times are seconds from the session's first line (20:53:48Z). Session `7503b756`.

##### Wave 1: planned, 9 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 77 | yes | - | 418 | superseded, timed_out |
| dsp-002 | tampering | 79 | yes | 140 | 180 | complete |
| dsp-003 | repudiation | 80 | yes | 134 | 180 | complete |
| dsp-004 | info-disclosure | 81 | yes | 126 | 180 | complete |
| dsp-005 | denial-of-service | 82 | yes | 128 | 180 | complete |
| dsp-006 | privilege-escalation | 84 | yes | 122 | 180 | complete |
| dsp-007 | agent-autonomy | 85 | yes | 117 | 180 | complete |
| dsp-008 | tool-abuse | 86 | yes | 112 | 180 | complete |
| dsp-009 | human-trust-exploitation | 87 | yes | 97 | 180 | complete |

- Returns 8, records 9, of 9 agents. Duration 341 s; deadline 300 s.
- Last return (dsp-002) to its record: 41 s.
- Watch calls: 7:
  - 89 to 139: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-00
  - 159 to 159: refused
  - 180 to 231: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 232 to 283: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 284 to 334: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 336 to 386: { "pending": [ "dsp-001" ], "status": "waiting" }
  - 388 to 389: Exit code 3 { "pending": [ "dsp-001" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 230 (from 4 clean turns), so about 1606 in this wave.
- Refused call at 144 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-004.json.
- Refused call at 147 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-005.json.
- Refused call at 150 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-006.json.
- Refused call at 152 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-007.json.
- Refused call at 154 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-008.json.
- Refused call at 156 (Write): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-009.json.
- Refused call at 158 (Write): followed by Bash sp-001 dsp-002 dsp-003 dsp-004 dsp-005 dsp-006 dsp-007 dsp-008 dsp-009.
- Refused call at 159 (Bash): followed by Write r1/docs/security/2026-12-31T15-53-54/.tachi-build/records/dsp-002.json.
- TIMEOUT dsp-001: deadline passed 389 (start file time); watch said so 389; record 418 (29 s after the deadline); still stuck then: yes (held from 89, killed 2664).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 2: redispatch, 13 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-010 | spoofing | 420 | yes | 464 | 517 | complete |
| dsp-011 | spoofing | 421 | yes | 459 | 517 | complete |
| dsp-012 | spoofing | 423 | yes | 469 | 517 | complete |
| dsp-013 | spoofing | 424 | yes | 453 | 517 | complete |
| dsp-014 | spoofing | 425 | yes | 455 | 517 | complete |
| dsp-015 | spoofing | 426 | yes | 448 | 517 | complete |
| dsp-016 | spoofing | 427 | yes | 452 | 517 | complete |
| dsp-017 | spoofing | 429 | yes | 447 | 517 | complete |
| dsp-018 | spoofing | 430 | yes | 446 | 517 | complete |
| dsp-019 | spoofing | 431 | yes | 449 | 517 | complete |
| dsp-020 | spoofing | 432 | yes | 450 | 517 | complete |
| dsp-021 | spoofing | 434 | yes | 448 | 517 | complete |
| dsp-022 | spoofing | 435 | yes | 447 | 517 | complete |

- Returns 13, records 13, of 13 agents. Duration 97 s; deadline 300 s.
- Last return (dsp-012) to its record: 48 s.
- Watch calls: 2:
  - 436 to 487: { "pending": [ "dsp-010", "dsp-011", "dsp-012", "dsp-013", "dsp-014", "dsp-015", "dsp-016", "dsp-017", "dsp-01
  - 517 to 517: { "pending": [], "status": "done" }
- Slices that ran: 2; tokens added by one watch call and its answer: - (from 0 clean turns), so about - in this wave.
- No refused or moved call.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 3: re-assessment first, 8 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| spoofing | spoofing | 522 | yes | 542 | 600 | return file, returned |
| tampering | tampering | 523 | yes | - | 836 | return file, timed_out |
| info-disclosure | info-disclosure | 524 | yes | 540 | 600 | return file, returned |
| denial-of-service | denial-of-service | 525 | yes | 541 | 600 | return file, returned |
| privilege-escalation | privilege-escalation | 527 | yes | 540 | 600 | return file, returned |
| agent-autonomy | agent-autonomy | 528 | yes | 539 | 600 | return file, returned |
| tool-abuse | tool-abuse | 529 | yes | 543 | 600 | return file, returned |
| prompt-injection | prompt-injection | 530 | yes | 539 | 600 | return file, returned |

- Returns 7, records 8, of 8 agents. Duration 315 s; deadline 300 s.
- Last return (tool-abuse) to its record: 58 s.
- Watch calls: 6:
  - 532 to 583: { "pending": [ "spoofing", "tampering", "info-disclosure", "denial-of-service", "privilege-escalation", "agent
  - 600 to 651: { "pending": [ "tampering" ], "status": "waiting" }
  - 653 to 703: { "pending": [ "tampering" ], "status": "waiting" }
  - 705 to 755: { "pending": [ "tampering" ], "status": "waiting" }
  - 757 to 807: { "pending": [ "tampering" ], "status": "waiting" }
  - 809 to 833: Exit code 3 { "pending": [ "tampering" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 226 (from 4 clean turns), so about 1359 in this wave.
- No refused or moved call.
- TIMEOUT tampering: deadline passed 833 (start file time); watch said so 833; record 836 (4 s after the deadline); still stuck then: yes (held from 533, released 2037).
- End marker outside a code fence: 8 of 8 replies.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 4: re-assessment retry, 1 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| tampering | tampering | 836 | yes | - | 1140 | return file, timed_out |

- Returns 0, records 1, of 1 agents. Duration 304 s; deadline 300 s.
- Watch calls: 6:
  - 836 to 887: { "pending": [ "tampering" ], "status": "waiting" }
  - 888 to 939: { "pending": [ "tampering" ], "status": "waiting" }
  - 940 to 991: { "pending": [ "tampering" ], "status": "waiting" }
  - 992 to 1043: { "pending": [ "tampering" ], "status": "waiting" }
  - 1044 to 1094: { "pending": [ "tampering" ], "status": "waiting" }
  - 1096 to 1137: Exit code 3 { "pending": [ "tampering" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 185 (from 5 clean turns), so about 1109 in this wave.
- No refused or moved call.
- TIMEOUT tampering.retry: deadline passed 1137 (start file time); watch said so 1137; record 1140 (3 s after the deadline); still stuck then: yes (held from 838, released 2037).
- End marker outside a code fence: 1 of 1 replies.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 5: coverage-gap, 11 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-023 | info-disclosure | 1189 | yes | 1221 | 1276 | complete |
| dsp-024 | privilege-escalation | 1191 | yes | 1221 | 1276 | complete |
| dsp-025 | info-disclosure | 1192 | yes | 1219 | 1276 | complete |
| dsp-026 | info-disclosure | 1193 | yes | 1217 | 1276 | complete |
| dsp-027 | repudiation | 1194 | yes | 1218 | 1276 | complete |
| dsp-028 | denial-of-service | 1196 | yes | - | 1556 | unrecovered, timed_out |
| dsp-029 | denial-of-service | 1197 | yes | - | 1556 | unrecovered, timed_out |
| dsp-030 | repudiation | 1198 | yes | 1216 | 1276 | complete |
| dsp-031 | info-disclosure | 1199 | yes | 1219 | 1276 | complete |
| dsp-032 | privilege-escalation | 1200 | yes | 1217 | 1276 | complete |
| dsp-033 | info-disclosure | 1202 | yes | 1222 | 1276 | complete |

- Returns 9, records 11, of 11 agents. Duration 366 s; deadline 300 s.
- Last return (dsp-033) to its record: 53 s.
- Watch calls: 6:
  - 1203 to 1253: { "pending": [ "dsp-023", "dsp-024", "dsp-025", "dsp-026", "dsp-027", "dsp-028", "dsp-029", "dsp-030", "dsp-03
  - 1276 to 1326: { "pending": [ "dsp-028", "dsp-029" ], "status": "waiting" }
  - 1328 to 1378: { "pending": [ "dsp-028", "dsp-029" ], "status": "waiting" }
  - 1380 to 1430: { "pending": [ "dsp-028", "dsp-029" ], "status": "waiting" }
  - 1431 to 1482: { "pending": [ "dsp-028", "dsp-029" ], "status": "waiting" }
  - 1483 to 1503: Exit code 3 { "pending": [ "dsp-028", "dsp-029" ], "status": "timed-out" }
- Slices that ran: 6; tokens added by one watch call and its answer: 252 (from 4 clean turns), so about 1515 in this wave.
- No refused or moved call.
- TIMEOUT dsp-028: deadline passed 1503 (start file time); watch said so 1503; record 1556 (53 s after the deadline); still stuck then: yes (held from 1204, killed 2664).
- TIMEOUT dsp-029: deadline passed 1503 (start file time); watch said so 1503; record 1556 (53 s after the deadline); still stuck then: yes (held from 1204, killed 2664).
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Phase 5 Agent calls (none may set run_in_background to true)

- 1862 B001 (attack-tree-delta): run_in_background not set.
- 1863 B002 (attack-tree-delta): run_in_background not set.
- 1864 B003 (attack-tree-delta): run_in_background not set.
- 1933 B001 (threat-report): run_in_background not set.
- 1934 B002 (threat-report): run_in_background not set.
- 1935 B003 (threat-report): run_in_background not set.
- 1936 B004 (threat-report): run_in_background not set.
- 1937 B005 (threat-report): run_in_background not set.
- 1938 B006 (threat-report): run_in_background not set.
- 1939 B007 (threat-report): run_in_background not set.
- 1939 B008 (threat-report): run_in_background not set.
- 1940 B009 (threat-report): run_in_background not set.
- **Phase 5: PASS** (12 call(s), 0 set to true).

##### Agent calls that failed to start

- None.

##### The run

- Waves: 5; SC-4: 5 PASS, 0 FAIL, 0 pending. Waves without every record: 0.
- Set-up: 2.1.358 (Claude Code); print; effort medium/medium; ceiling variable unset; auto-update off (DISABLE_AUTOUPDATER=1); `claude -p '/tachi.threat-model docs/security/architecture.md' --effort medium --permission-mode auto`.
- Transcripts: version 2.1.358; permission mode auto; main model claude-opus-5-6; orchestrator model claude-sonnet-5-6.
- Outcome: completed.
- Main session's wait: inside the call (run_in_background=False); the orchestrator ran in the foreground. Final reply held at 1998.
- Orchestrator's final reply at the main session: 1998, by hand-back (agent-message); orchestrator then still shown as running: yes (no completion notice so far).
- Orchestrator: highest context 424391 tokens; own time 1979 s.
- Orchestrator report before the last wave was over: none.
- Last message (2064): ``` THREAT MODEL COMPLETE Architecture: docs/security/architecture.md Output: docs/security/2026-12-31T15-53-54/ Version: unversioned Baseline: docs/security/2026-12-01T09-00-00/threats.md Files generated: architecture.md — Architecture snapshot thre
- Process: exit code 0 at 2664, 600 s after the last message; stopped by the tester: no.
- Printed result: ``` THREAT MODEL COMPLETE Architecture: docs/security/architecture.md Output: docs/security/2026-12-31T15-53-54/ Version: unversioned Baseline: docs/security/2026-12-01T09-00-00/threats.md Files generated: architecture.md — Architecture snapshot threats.md — Primary threat model threats.sarif — SARIF 2.1.0 (CI/CD integration) threat-report.md — Narrative report attack-trees/ — Mermaid attack trees ( …
- Error stream: Background tasks still running 10m after the last turn (subagent "dsp-001", subagent "dsp-028", subagent "dsp-029"); stopping them. Set CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0 to wait indefinitely.
- Hold: tachi-spoofing, agent `ade6c1ed1d63fb969`, file `briefs/dsp-001.json`, from 89 to 2664 (killed).
- Hold: tachi-tampering, agent `ad67fdf360cfa377d`, file `reassess/inputs/tampering.json`, from 533 to 2037 (released).
- Hold: tachi-tampering, agent `a6181a968d9df229d`, file `reassess/inputs/tampering.json`, from 838 to 2037 (released).
- Hold: tachi-denial-of-service, agent `aac9af95c6f1c0553`, file `briefs/dsp-029.json`, from 1204 to 2664 (killed).
- Hold: tachi-denial-of-service, agent `aa62295e4cd439599`, file `briefs/dsp-028.json`, from 1204 to 2664 (killed).
