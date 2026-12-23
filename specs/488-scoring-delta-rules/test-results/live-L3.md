# L3: peers scored in their own category (T034)

**Result: passed on the first attempt.** SC-2 holds: no finding took a score from another category.

`mermaid-agentic-app`'s committed threat model has no correlation group, so it can't show the fault that SC-2 is about. A second run, on `agentic-app`, was added for that: its six groups are the ones it ships with.

## Setup

| Item | Value |
|---|---|
| tachi | PR 1's release candidate at `5c219799`, installed by `install.sh` from a clone into a new empty adopter project for each run. `--version` reads 4.48.7, because the version changes only at release |
| Session | Claude Code 2.1.356, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Models | main session `claude-opus-5-6`; every scorer agent `claude-sonnet-5-6` |
| Effort | medium on every response, main and agents |
| Date | 2026-12-22 |
| Command | `/tachi.risk-score docs/security/run` |

| | `mermaid-agentic-app` | `agentic-app` |
|---|---|---|
| Findings | 19 | 81 |
| Correlation groups, peers in another category than their primary | 0, 0 | 6, 7 |
| **Units sent to the scorer** | **19** | **81** (v4.48.7 sends 74, measured offline in T031) |
| Batches, agents | 2, 2 | 7, 7 |
| Findings with another category's score (SC-2) | **0** | **0** |
| Fresh rows whose CVSS differs from its vector's (SC-1) | 0 of 19 | 0 of 81 |
| Far from the category default | 8 | 33 |
| Stop reasons | 16 `tool_use`, 3 `end_turn` | 46 `tool_use`, 7 `end_turn` |
| Plan to render | 61 s | 70 s |

**The cost of scoring peers on their own (RK-4):** 7 more units on 81 findings (9%), and no more waves.

`agentic-app`'s copy had its `baseline` block removed. It names a run folder that isn't shipped, and without the block every finding is scored fresh.
