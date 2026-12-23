# L4: the controls stage reads PR 1's scores (T035)

**Result: passed on the first attempt.** `/tachi.compensating-controls` read both of L2's outputs without an error, and used every new score as its inherent risk.

## Setup

| Item | Value |
|---|---|
| tachi | PR 1's release candidate at `5c219799`, installed by `install.sh` from a clone into a new empty adopter project for each run. `--version` reads 4.48.7, because the version changes only at release |
| Session | Claude Code 2.1.356, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Models | main session `claude-opus-5-6`; every scorer agent `claude-sonnet-5-6` |
| Effort | medium on every response, main and agents |
| Date | 2026-12-22 |
| Command | `/tachi.compensating-controls docs/security/run --target stub`, on a copy of the fixture's stub codebase |

| | L2 run 1 | Upgrade pair, run 1 |
|---|---|---|
| New flags in the scores it read | 37 `category-default`, 346 `rule-not-applied`, 63 `borrowed-primary` | `bound-removed`, `trust-rule`, `rule-change` (2) and `category-default` |
| Findings assessed | 408 of 408 | 5 of 5 |
| Inherent risk that isn't the composite in `risk-scores.md` | 0 of 408 | 0 of 5 |
| `risk-scores.md` after the run | byte-identical | byte-identical |
| Agents | 38 | 1 |
| Status | success with 2 warnings | success with 2 warnings |

- **Agents:** the main session ran on `claude-opus-5-6` and the analyzers on `claude-sonnet-5-6`, all at medium effort. No response stopped at `max_tokens`, and no tool call was denied.
- **Parse errors:** 0 in the large run's stage record.
- **The two warnings come from the test setup:** the fixture has no architecture-source line, and the baseline folder that it names isn't at that path in the adopter.
- **The report doesn't repeat the scorer's flags.** Its integrity section holds the controls stage's own flags (here 41 `reused-id`).
