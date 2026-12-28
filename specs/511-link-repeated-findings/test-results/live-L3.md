# Live run L3: no baseline (T031)

**Verdict: L3 passes.** The run has no split line, no table, no `may-repeat` property and no link agent. It also passes as Feature 502's repeat of R4.

## Setup

| Item | Value |
|---|---|
| Date | 2026-12-28, 18:51 to 19:01 UTC |
| Claude Code | 2.1.358 |
| Model and effort | `claude-opus-5-6` for the session, `sonnet` (`claude-sonnet-5-6`) for the threat agents; medium for both |
| tachi | `64a92821`, the commit that T028 left, installed by `scripts/install.sh` in a scratch project. The installed `repeat-linker.md` equals the repository's |
| Input | `examples/agentic-app/architecture.md` |
| Baseline | None (first run) |
| Flags | `--skip-report` |
| Sessions | One, with no permission denial. $5.39 |

## The links

| Condition | Result |
|---|---|
| Split line, `### Possible Repeats` | None in `threats.md` |
| `may-repeat` | On none of the 131 results |
| Link agents | None. `link-plan` ran once and answered `no-baseline`. The command went on to Step 2.8 |
| Files under `links/` | `plan.json` only, as contract section 5 says. No input, return or `checked.json` |
| Link events | None |
| Run record | Closed with `success`, no warning, no undeclared path. The threat-model check gives `pass` |

`check-links.py --no-baseline`: 0 defects. `threat-report.md` wasn't written (`--skip-report`). That it has no line and no table without a baseline is pinned by a test (`test_report_assembly.py`).

## As Feature 502's R4

All 14 dispatch records are complete. The map was accepted in one `plan --stage threats-md` call, with 0 refusals and no `id:reissued`. Each of the 128 returned findings has a row of its own, and none keeps its agent's threat text word for word (0 of 128). `threats.md` has 131 open findings: these 128, and 3 agentic-pattern findings (`AGP-1` to `AGP-3`) that code adds by rule and no agent returns.

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 11 | 11 | 11 |
| dsp-002 | tampering | 15 | 15 | 15 |
| dsp-003 | repudiation | 11 | 11 | 11 |
| dsp-004 | info-disclosure | 11 | 11 | 11 |
| dsp-005 | denial-of-service | 13 | 13 | 13 |
| dsp-006 | privilege-escalation | 10 | 10 | 10 |
| dsp-007 | agent-autonomy | 11 | 11 | 11 |
| dsp-008 | tool-abuse | 13 | 13 | 13 |
| dsp-009 | human-trust-exploitation | 4 | 4 | 4 |
| dsp-010 | prompt-injection | 11 | 11 | 11 |
| dsp-011 | data-poisoning | 6 | 6 | 6 |
| dsp-012 | model-theft | 7 | 7 | 7 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 5 | 5 | 5 |
| **Total** | | **128** | **128** | **128** |
