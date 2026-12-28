# Live run L2: L1's report as the baseline (T032)

**Verdict: L2 passes.** The linked baseline loads as any other, no link of L1 is carried, and the split line adds up. L2 also passes as Feature 502's repeat of R2.

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-28, 19:08 to 19:21 UTC |
| Claude Code | 2.1.358 |
| Model and effort | `claude-opus-5-6` for the session, `claude-sonnet-5-6` for the agents, medium for all of them |
| tachi | `64a92821`, as L1 |
| Input | `examples/agentic-app/architecture.md`, unchanged |
| Baseline | L1's `threats.md`, with its 73 links, and its architecture file |
| Flags | `--skip-report` |
| Sessions | One, with no permission denial. $6.82 |

## The links

| Condition | Result |
|---|---|
| The linked baseline loads | All 208 open findings of L1 are carried under their IDs, `UNCHANGED`. The next free IDs follow L1's |
| No link of L1 is carried | None of L1's 73 sources is a source in L2, and its table isn't in the report |
| The split line adds up | "Of the 129 NEW findings, 113 may repeat a carried finding and 16 have no link." 113 + 16 = 129, none unchecked |
| Every table row is a valid link | 113 of 113, worked out without tachi's own code |
| `may-repeat` | On exactly the 113 linked results |
| Batches | 4, of 39, 39, 35 and 16 NEW findings. No retry, no dropped answer. Each return file equals its agent's reply |
| Finding text in either context for linking | None |
| Cost of the step | 46 seconds. 19,013 tokens added to the main session's context, 9,462 tokens of output from the agents |
| Run record | `success`, no warning, no undeclared path. The check gives `pass`, with the note `architecture:unchanged` |

102 of the 113 links point at a finding that was NEW in L1. 62 of those targets had a link of their own in L1. No chain is drawn, as the spec says. The links of L2 weren't read blind, because SC-7 asks for L1's only.

`check-links.py` gives one line, that `threat-report.md` is missing: the run was made with `--skip-report`.

## As Feature 502's R2

All 14 dispatch records are complete. The map was accepted in one `plan --stage threats-md` call, with 0 refusals and no `id:reissued`. Each of the 129 returned findings has a row of its own under a new ID, none in its agent's own words (0 of 129). The report grows from 208 to 337 open findings, 129 more, in one run on an unchanged architecture. L1 grew by 122, from 86.

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 9 | 9 | 9 |
| dsp-002 | tampering | 14 | 14 | 14 |
| dsp-003 | repudiation | 12 | 12 | 12 |
| dsp-004 | info-disclosure | 13 | 13 | 13 |
| dsp-005 | denial-of-service | 13 | 13 | 13 |
| dsp-006 | privilege-escalation | 11 | 11 | 11 |
| dsp-007 | agent-autonomy | 9 | 9 | 9 |
| dsp-008 | tool-abuse | 11 | 11 | 11 |
| dsp-009 | human-trust-exploitation | 5 | 5 | 5 |
| dsp-010 | prompt-injection | 10 | 10 | 10 |
| dsp-011 | data-poisoning | 7 | 7 | 7 |
| dsp-012 | model-theft | 9 | 9 | 9 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 6 | 6 | 6 |
| **Total** | | **129** | **129** | **129** |
