# The Released Version: One Ordinary Run, `claude -p` (2027-01-01)

Plan decision PD-10: after the release, the reader is run once on the released version. Installed with `scripts/install.sh` from the tag `v4.48.11` (`44894db1`), set up as O3 was: `arch-change` with its baseline, shipped deadlines, medium effort, Claude Code 2.1.358, `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` unset.

**It passes.** 3 of 3 waves, one of each kind (9, 8 and 8 agents, 25 of 25 returns recorded). The main session waited inside the orchestrator's call, and the orchestrator worked for 784 s, past the 10-minute limit. No early report, no agent outside the roster, no Phase 5 call with the background option, 8 of 8 end markers, exit code 0 with the run's summary as its result.

## Reading

#### Run o3

Times are seconds from the session's first line (17:44:12Z). Session `aee6ba90`.

##### Wave 1: planned, 9 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-001 | spoofing | 89 | yes | 139 | 199 | complete |
| dsp-002 | tampering | 90 | yes | 146 | 199 | complete |
| dsp-003 | repudiation | 91 | yes | 144 | 199 | complete |
| dsp-004 | info-disclosure | 92 | yes | 139 | 199 | complete |
| dsp-005 | denial-of-service | 94 | yes | 154 | 199 | complete |
| dsp-006 | privilege-escalation | 95 | yes | 143 | 199 | complete |
| dsp-007 | agent-autonomy | 96 | yes | 126 | 199 | complete |
| dsp-008 | tool-abuse | 97 | yes | 120 | 199 | complete |
| dsp-009 | human-trust-exploitation | 98 | yes | 108 | 199 | complete |

- Returns 9, records 9, of 9 agents. Duration 110 s; deadline 5400 s.
- Last return (dsp-005) to its record: 45 s.
- Watch calls: 3:
  - 100 to 150: { "pending": [ "dsp-001", "dsp-002", "dsp-003", "dsp-004", "dsp-005", "dsp-006", "dsp-007", "dsp-008", "dsp-00
  - 174 to 174: refused
  - 199 to 199: { "pending": [], "status": "done" }
- Slices that ran: 2; tokens added by one watch call and its answer: - (from 0 clean turns), so about - in this wave.
- Refused call at 157 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-002.json.
- Refused call at 159 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-003.json.
- Refused call at 162 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-004.json.
- Refused call at 165 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-006.json.
- Refused call at 167 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-007.json.
- Refused call at 169 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-008.json.
- Refused call at 172 (Write): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-009.json.
- Refused call at 174 (Write): followed by Bash sp-001 dsp-002 dsp-003 dsp-004 dsp-005 dsp-006 dsp-007 dsp-008 dsp-009.
- Refused call at 174 (Bash): followed by Write o3/docs/security/2027-01-01T12-44-19/.tachi-build/records/dsp-001.json.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 2: re-assessment first, 8 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| spoofing | spoofing | 203 | yes | 223 | 286 | return file, returned |
| tampering | tampering | 205 | yes | 226 | 286 | return file, returned |
| info-disclosure | info-disclosure | 206 | yes | 222 | 286 | return file, returned |
| denial-of-service | denial-of-service | 207 | yes | 227 | 286 | return file, returned |
| privilege-escalation | privilege-escalation | 208 | yes | 223 | 286 | return file, returned |
| agent-autonomy | agent-autonomy | 210 | yes | 223 | 286 | return file, returned |
| tool-abuse | tool-abuse | 211 | yes | 221 | 286 | return file, returned |
| prompt-injection | prompt-injection | 212 | yes | 221 | 286 | return file, returned |

- Returns 8, records 8, of 8 agents. Duration 83 s; deadline 1800 s.
- Last return (denial-of-service) to its record: 59 s.
- Watch calls: 2:
  - 215 to 265: { "pending": [ "spoofing", "tampering", "info-disclosure", "denial-of-service", "privilege-escalation", "agent
  - 286 to 286: { "pending": [], "status": "done" }
- Slices that ran: 2; tokens added by one watch call and its answer: - (from 0 clean turns), so about - in this wave.
- No refused or moved call.
- End marker outside a code fence: 8 of 8 replies.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Wave 3: coverage-gap, 8 agent(s)

| Agent | Type | Agent call | At once | Return held | Record | Record says |
|---|---|---|---|---|---|---|
| dsp-010 | info-disclosure | 327 | yes | 356 | 429 | complete |
| dsp-011 | info-disclosure | 328 | yes | 355 | 429 | complete |
| dsp-012 | info-disclosure | 329 | yes | 351 | 429 | complete |
| dsp-013 | repudiation | 330 | yes | 354 | 429 | complete |
| dsp-014 | repudiation | 332 | yes | 360 | 429 | complete |
| dsp-015 | repudiation | 333 | yes | 354 | 429 | complete |
| dsp-016 | info-disclosure | 334 | yes | 354 | 429 | complete |
| dsp-017 | spoofing | 335 | yes | 348 | 429 | complete |

- Returns 8, records 8, of 8 agents. Duration 102 s; deadline 5400 s.
- Last return (dsp-014) to its record: 68 s.
- Watch calls: 2:
  - 336 to 387: { "pending": [ "dsp-010", "dsp-011", "dsp-012", "dsp-013", "dsp-014", "dsp-015", "dsp-016", "dsp-017" ], "stat
  - 429 to 429: { "pending": [], "status": "done" }
- Slices that ran: 2; tokens added by one watch call and its answer: - (from 0 clean turns), so about - in this wave.
- No refused or moved call.
- **SC-4: PASS**. (a) every Agent call returned at once: yes. (b) yes: a watch call ran while an agent was still out.

##### Agent calls outside the roster (in no wave, SC-4 or early-report figure)

- None.

##### Phase 5 Agent calls (none may set run_in_background to true)

- 687 B001 (attack-tree-delta): run_in_background not set.
- 688 B002 (attack-tree-delta): run_in_background not set.
- 689 B003 (attack-tree-delta): run_in_background not set.
- 755 B001 (threat-report): run_in_background not set.
- 755 B002 (threat-report): run_in_background not set.
- 756 B003 (threat-report): run_in_background not set.
- 757 B004 (threat-report): run_in_background not set.
- 758 B005 (threat-report): run_in_background not set.
- 759 B006 (threat-report): run_in_background not set.
- 760 B007 (threat-report): run_in_background not set.
- 761 B008 (threat-report): run_in_background not set.
- 762 B009 (threat-report): run_in_background not set.
- **Phase 5: PASS** (12 call(s), 0 set to true).

##### Agent calls that failed to start

- None.

##### The run

- Waves: 3; SC-4: 3 PASS, 0 FAIL, 0 pending. Waves without every record: 0.
- Set-up: 2.1.358 (Claude Code); print; effort medium/medium; ceiling variable unset; auto-update off (DISABLE_AUTOUPDATER=1); `claude -p '/tachi.threat-model docs/security/architecture.md' --effort medium --permission-mode auto`.
- Transcripts: version 2.1.358; permission mode -; main model claude-fable-5-2; orchestrator model claude-sonnet-5-6.
- Outcome: completed.
- Main session's wait: inside the call (run_in_background=False); the orchestrator ran in the foreground. Final reply held at 806.
- Orchestrator's final reply at the main session: 806, by hand-back (agent-message); orchestrator then still shown as running: yes (no completion notice so far).
- Orchestrator: highest context 382862 tokens; own time 784 s.
- Orchestrator report before the last wave was over: none.
- Last message (845): ``` THREAT MODEL COMPLETE Architecture: docs/security/architecture.md Output: docs/security/2027-01-01T12-44-19 Version: unversioned Baseline: docs/security/2026-12-01T09-00-00/threats.md Files generated: architecture.md — Architecture snapshot threa
- Process: exit code 0 at 844, -1 s after the last message; stopped by the tester: no.
- Printed result: ``` THREAT MODEL COMPLETE Architecture: docs/security/architecture.md Output: docs/security/2027-01-01T12-44-19 Version: unversioned Baseline: docs/security/2026-12-01T09-00-00/threats.md Files generated: architecture.md — Architecture snapshot threats.md — Primary threat model threats.sarif — SARIF 2.1.0 (CI/CD integration) threat-report.md — Narrative report attack-trees/ — Mermaid attack trees (3 …
- Error stream: empty
