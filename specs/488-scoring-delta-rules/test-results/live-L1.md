# L1: three fresh scorings of `ascii-web-api` (T033)

**Result: passed on the first attempt, three runs of three.** SC-1 and SC-3 hold on every run. No finding changed band between runs.

## Setup

| Item | Value |
|---|---|
| tachi | PR 1's release candidate at `5c219799`, installed by `install.sh` from a clone into a new empty adopter project for each run. `--version` reads 4.48.7, because the version changes only at release |
| Session | Claude Code 2.1.356, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Models | main session `claude-opus-5-6`; every scorer agent `claude-sonnet-5-6` |
| Effort | medium on every response, main and agents |
| Date | 2026-12-22 |
| Input | `examples/ascii-web-api/threats.md`, 11 findings, SHA-256 `4e5f000b…45cfbc` as committed. The command adds the empty Affected Assets block before it scores, and the scored file is `086781fd…ca97343` on all three runs |
| Command | `/tachi.risk-score docs/security/run` |

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| Batches, agents | 1, 1 | 1, 1 | 1, 1 |
| Stop reasons | 11 `tool_use`, 2 `end_turn` | the same | the same |
| Plan to render | 59 s | 52 s | 56 s |
| Far from the category default | 3 | 3 | 4 |

No response stopped at `max_tokens`, and no tool call was denied.

## SC-1: a fresh score is its vector's

33 fresh rows checked over the three runs, against a separate CVSS 3.1 calculation: **0 differ**. The input has no asset tags, so no modifier applied.

## SC-3: the gateway

| | Run 1 | Run 2 | Run 3 |
|---|---|---|---|
| API Gateway (S-1, D-1, R-2) | 5.0 | 5.0 | 5.0 |
| External User | 9.5 | 9.5 | 9.5 |
| Auth Service, User Database | 2.0 | 2.0 | 2.0 |

The target is at least 4.0, with a reason. Each gateway finding prints:

> **Trust**: Raised to Semi-Trusted: receives "Login credentials (username, password)" from External User (Untrusted)

**Unmatched flow endpoints: 0** on every run (no `flows-unmatched` or `flows-missing` warning).

## SC-8: observed range

| Finding | Runs | CVSS min | CVSS max | Composite min | Composite max | Bands |
|---------|------|----------|----------|---------------|---------------|-------|
| S-1 | 3 | 7.4 | 7.4 | 6.7 | 6.8 | Medium |
| S-2 | 3 | 8.2 | 8.2 | 8.7 | 8.7 | High |
| T-1 | 3 | 9.4 | 9.4 | 7.1 | 7.3 | High |
| T-2 | 3 | 5.9 | 6.8 | 5.0 | 5.2 | Medium |
| R-1 | 3 | 4.3 | 4.3 | 4.6 | 4.7 | Medium |
| R-2 | 3 | 4.3 | 4.3 | 5.2 | 5.2 | Medium |
| I-1 | 3 | 7.5 | 7.5 | 6.2 | 6.4 | Medium |
| I-2 | 3 | 5.3 | 5.3 | 6.1 | 6.1 | Medium |
| D-1 | 3 | 7.5 | 7.5 | 7.1 | 7.2 | High |
| D-2 | 3 | 6.5 | 6.5 | 5.5 | 5.6 | Medium |
| E-1 | 3 | 8.1 | 8.1 | 6.4 | 6.6 | Medium |

Findings that changed band: **0 of 11**. Largest range: 0.9 on CVSS (T-2) and 0.2 on the composite.

## After T039 (`36489ea5`)

One more fresh run on the build with the review fixes, in a new adopter project, with the same models and effort. It isn't part of the range above.
- 11 fresh rows, 0 whose CVSS differs from its vector's. The same bands: 3 High, 8 Medium.
- The gateway scores 5.0 again on all three findings, with the same reason line.
- The report no longer mentions a temperature.
