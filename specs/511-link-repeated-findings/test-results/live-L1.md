# Live run L1: the shipped sample as the baseline (T030)

**Verdict: L1 passes, and SC-6 is met.** The run proposed 73 links for 122 NEW findings, and every one passed the rules. The blind reading of the links (SC-7) is in [`reading-L1.md`](reading-L1.md). L1 also passes as Feature 502's repeat of R1.

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-28, 18:51 to 19:08 UTC |
| Claude Code | 2.1.358 |
| Model and effort | `claude-opus-5-6` for the session, `claude-sonnet-5-6` for the agents, medium for all of them |
| tachi | `64a92821`, the commit that T028 left, installed by `scripts/install.sh` in a scratch project. The installed `repeat-linker.md` equals the repository's |
| Input | `examples/agentic-app/architecture.md` |
| Baseline | `examples/agentic-app/sample-report/threats.md` |
| Flags | None (with the report and the attack trees) |
| Sessions | One, with no permission denial. $13.96 |

## The links

| Condition | Result |
|---|---|
| Links were proposed | Yes, on the first attempt: 3 batches of 39, 40 and 37 NEW findings (61 groups), no retry |
| The split line adds up | "Of the 122 NEW findings, 73 may repeat a carried finding and 49 have no link." 73 + 49 = 122, none unchecked |
| Every table row is a valid link | 73 of 73, worked out from the category tables and not with tachi's own code. Component and category are right in each |
| Dropped answers | 0 |
| The threat report shows both | The same line and the same table |
| `may-repeat` | On exactly the 73 linked results, each with the table's target |
| Each return file equals its agent's reply | 3 of 3, byte for byte |
| Run record | `success` for the run, the join, the trees and the report. No warning, no undeclared path. The check gives `pass`, with the note `architecture:unchanged` and no link event |

The links name 61 different carried findings, 11 of them more than once.

## SC-6: context, tokens and time

| Item | Result |
|---|---|
| Finding text in the main session's or the orchestrator's context for linking | **None** |
| Finding text in the main session after the join, for anything else | Once: at the very end, after `close`, the session printed the risk summary and the first rows of Section 7 for its closing message. That isn't part of the link step |
| Added to the main session's context by the step | 14,450 tokens (51,202 before, 65,652 after), with 5,484 tokens of output |
| The link agents | 9,727 tokens of output in all; each read one input, a file of 23 to 28 KB, and wrote about 17,000 tokens to its cache for everything it was given |
| Wall-clock of the step | 55 seconds, from `link-plan`'s call to the end of `link-apply`. The agents ran side by side for 18 to 21 of them |

The main session's part is mostly the three replies, which it receives and writes to files: IDs only.

## As Feature 502's R1

All 14 dispatch records are complete. The map was accepted in one `plan --stage threats-md` call, with 0 refusals and no `id:reissued`. Each of the 120 returned findings has a row of its own under a new ID. **No row keeps its agent's threat text word for word: 0 of 120** (Feature 502's R1 kept 127 of 128). The orchestrator shortened them, so the replies were read against their rows once more ([`reading-rows-L1.md`](reading-rows-L1.md)). The 122 NEW findings are these 120 and `AGP-2` and `AGP-3`, which code adds by rule. The 86 open findings of the baseline are carried. `threats.md` and `threat-report.md` print the definition of NEW word for word, and the closing message shows the note about the unchanged architecture.

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 12 | 12 | 12 |
| dsp-002 | tampering | 13 | 13 | 13 |
| dsp-003 | repudiation | 9 | 9 | 9 |
| dsp-004 | info-disclosure | 14 | 14 | 14 |
| dsp-005 | denial-of-service | 14 | 14 | 14 |
| dsp-006 | privilege-escalation | 10 | 10 | 10 |
| dsp-007 | agent-autonomy | 8 | 8 | 8 |
| dsp-008 | tool-abuse | 10 | 10 | 10 |
| dsp-009 | human-trust-exploitation | 3 | 3 | 3 |
| dsp-010 | prompt-injection | 9 | 9 | 9 |
| dsp-011 | data-poisoning | 6 | 6 | 6 |
| dsp-012 | model-theft | 6 | 6 | 6 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 6 | 6 | 6 |
| **Total** | | **120** | **120** | **120** |
