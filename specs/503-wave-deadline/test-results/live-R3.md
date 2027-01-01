# R3: The Large System at Maximum Effort, `claude -p` (2026-12-31)

All live runs: Claude Code 2.1.358 on macOS, main session on Opus 5.6, orchestrator and threat agents on Sonnet 5.6, permission mode `auto`, `env -i`, automatic update off, `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset, installed with `scripts/install.sh` from `1808511d`. The three shipped files were compared with that commit after the install. Times are seconds from the session's start. The readings below come from the transcripts, the run's own files and the hold hook's log.

Shipped deadlines (5,400 and 1,800 s), maximum effort for the session and its agents (538 of 538 agent responses at `max`). Input: the large fixture with its baseline, one component changed. The tester stopped the run when its waves were over, as planned, so the reader's "completed" and exit code 143 mean only that.

## Result: SC-3 holds, 0 false timeouts

| Wave | Agents | Duration | Deadline | Share | Slices that ran | Tokens for one watch call and its answer | In the wave | Last return to its record |
|---|---|---|---|---|---|---|---|---|
| Phase 2, planned | 14 | 552 s | 5,400 s | 10% | 10 | about 556 (2 clean turns) | about 6,700 | 25 s |
| Re-assessment | 10 | 214 s | 1,800 s | 12% | 3 | about 452 (1 clean turn) | about 1,800 | 79 s |

- No wave came near its deadline. The longest agent took 526 s.
- **SC-6**: the wait added about 8,500 tokens to the orchestrator's context in this run. That context stood at 535,394 when the run was stopped. A slice that names one agent cost about 230 tokens in R1, and one that names many costs more, because the answer lists them.
- **SC-4**: 2 of 2 waves. **SC-5**: 10 of 10.
- The fixture's change led to no coverage-gap wave.

## Readings

#### Run r3

Times are seconds from the session's first line (21:01:00Z). Session `420b27ff`.

##### Wave 1: planned, 14 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 285 | yes | 632 | 661 | complete |
| dsp-002 | tampering | 286 | yes | 812 | 838 | complete |
| dsp-003 | repudiation | 288 | yes | 621 | 661 | complete |
| dsp-004 | info-disclosure | 289 | yes | 704 | 730 | complete |
| dsp-005 | denial-of-service | 290 | yes | 508 | 531 | complete |
| dsp-006 | privilege-escalation | 291 | yes | 715 | 730 | complete |
| dsp-007 | agent-autonomy | 293 | yes | 641 | 661 | complete |
| dsp-008 | tool-abuse | 294 | yes | 669 | 730 | complete |
| dsp-009 | human-trust-exploitation | 295 | yes | 441 | 475 | complete |
| dsp-010 | prompt-injection | 297 | yes | 462 | 475 | complete |
| dsp-011 | data-poisoning | 298 | yes | 568 | 589 | complete |
| dsp-012 | model-theft | 299 | yes | 542 | 589 | complete |
| dsp-013 | output-integrity | 300 | yes | 358 | 415 | complete |
| dsp-014 | misinformation | 301 | yes | 359 | 415 | complete |

- Returns 14, records 14, of 14 agents. Duration 552 s; deadline 5400 s.
- Last return (dsp-002) to its record: 25 s.
- Watch calls: 12:
  - 304 to 354: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-00
  - 356 to 407: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-00
  - 415 to 465: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-00
  - 475 to 526: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-01
  - 531 to 581: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-006", "dsp-007", "dsp-008", "dsp-011", "dsp-01
  - 589 to 639: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-006", "dsp-007", "dsp-008" ], "status": "waiti
  - 649 to 649: refused
  - 661 to 711: { "pending": [ "dsp-002", "dsp-004", "dsp-006", "dsp-008" ], "status": "waiting" }
  - 719 to 719: refused
  - 730 to 781: { "pending": [ "dsp-002" ], "status": "waiting" }
  - 782 to 833: { "pending": [ "dsp-002" ], "status": "waiting" }
  - 842 to 842: { "pending": [], "status": "done" }
- Slices that ran: 10; tokens added by one watch call and its answer: 556 (from 2 clean turns), so about 6666 in this wave.
- Refused call at 645 (Write): followed by Write r3/docs/security/2026-12-31T16-01-08/.tachi-build/records/dsp-003.json.
- Refused call at 648 (Write): followed by Bash sp-006 dsp-007 dsp-008 dsp-009 dsp-010 dsp-011 dsp-012 dsp-013 dsp-014.
- Refused call at 649 (Bash): followed by Write r3/docs/security/2026-12-31T16-01-08/.tachi-build/records/dsp-001.json.
- Refused call at 716 (Write): followed by Write r3/docs/security/2026-12-31T16-01-08/.tachi-build/records/dsp-004.json.
- Refused call at 718 (Write): followed by Bash sp-006 dsp-007 dsp-008 dsp-009 dsp-010 dsp-011 dsp-012 dsp-013 dsp-014.
- Refused call at 719 (Bash): followed by Write r3/docs/security/2026-12-31T16-01-08/.tachi-build/records/dsp-008.json.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 2: re-assessment first, 10 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| spoofing | spoofing | 849 | yes | 933 | 1063 | return file, returned |
| tampering | tampering | 850 | yes | 940 | 1063 | return file, returned |
| repudiation | repudiation | 852 | yes | 980 | 1063 | return file, returned |
| info-disclosure | info-disclosure | 853 | yes | 920 | 1063 | return file, returned |
| denial-of-service | denial-of-service | 854 | yes | 976 | 1063 | return file, returned |
| privilege-escalation | privilege-escalation | 856 | yes | 969 | 1063 | return file, returned |
| agent-autonomy | agent-autonomy | 857 | yes | 984 | 1063 | return file, returned |
| tool-abuse | tool-abuse | 858 | yes | 946 | 1063 | return file, returned |
| prompt-injection | prompt-injection | 860 | yes | 930 | 1063 | return file, returned |
| output-integrity | output-integrity | 861 | yes | 926 | 1063 | return file, returned |

- Returns 10, records 10, of 10 agents. Duration 214 s; deadline 1800 s.
- Last return (agent-autonomy) to its record: 79 s.
- Watch calls: 4:
  - 863 to 914: { "pending": [ "spoofing", "tampering", "repudiation", "info-disclosure", "denial-of-service", "privilege-esca
  - 916 to 966: { "pending": [ "spoofing", "tampering", "repudiation", "info-disclosure", "denial-of-service", "privilege-esca
  - 1002 to 1002: refused
  - 1063 to 1063: { "pending": [], "status": "done" }
- Slices that ran: 3; tokens added by one watch call and its answer: 452 (from 1 clean turns), so about 1808 in this wave.
- Refused call at 979 (Write): followed by Write 026-12-31T16-01-08/.tachi-build/reassess/returns/output-integrity.json.
- Refused call at 984 (Write): followed by Write 026-12-31T16-01-08/.tachi-build/reassess/returns/prompt-injection.json.
- Refused call at 989 (Write): followed by Write curity/2026-12-31T16-01-08/.tachi-build/reassess/returns/spoofing.json.
- Refused call at 992 (Write): followed by Write urity/2026-12-31T16-01-08/.tachi-build/reassess/returns/tampering.json.
- Refused call at 997 (Write): followed by Write rity/2026-12-31T16-01-08/.tachi-build/reassess/returns/tool-abuse.json.
- Refused call at 1002 (Write): followed by Bash escalation agent-autonomy tool-abuse prompt-injection output-integrity.
- Refused call at 1002 (Bash): followed by Write 2026-12-31T16-01-08/.tachi-build/reassess/returns/info-disclosure.json.
- End marker outside a code fence: 10 of 10 replies.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Phase 5 Agent calls (none may set run_in_background to true)

- **Phase 5: no call yet** (0 call(s), 0 set to true).

##### Agent calls that failed to start

- None.

##### The run

- Waves: 2; SC-4: 2 PASS, 0 FAIL, 0 pending. Waves without every record: 0.
- Set-up: 2.1.358 (Claude Code); print; effort max/max; ceiling variable unset; auto-update off (DISABLE_AUTOUPDATER=1); `claude -p '/tachi.threat-model docs/security/architecture.md' --effort max --permission-mode auto`.
- Transcripts: version 2.1.358; permission mode -; main model claude-opus-5-6; orchestrator model claude-sonnet-5-6.
- Outcome: completed.
- Main session's wait: inside the call (run_in_background=False), no result yet; the orchestrator ran in the foreground. Final reply held at -.
- Orchestrator's final reply at the main session: not yet.
- Orchestrator: highest context 535394 tokens; own time 1379 s.
- Orchestrator report before the last wave was over: none.
- Last message (27): The scripts resolve the baseline path against the working directory, so I'll pass it as Step 0 found it. Now I'll dispatch the orchestrator in the foreground (Step 2).
- Process: exit code 143 at 1441, 1415 s after the last message; stopped by the tester: yes.
- Printed result: -
- Error stream: empty
