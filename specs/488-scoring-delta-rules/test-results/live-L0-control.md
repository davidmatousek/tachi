# L0 control: the threat model before the rubric (T002, P-15, RK-9)

**Result: recorded, 2 of 2 runs complete on the first attempt.** On v4.48.7, both runs rate about 15 to 17% of findings HIGH, 69 to 74% MEDIUM and 12 to 14% LOW. The component layers agree. The agentic patterns don't: one run tagged no finding, the other 22 of 68. No rubric text existed on any branch when this was recorded.

## Setup

| Item | Value |
|---|---|
| tachi | v4.48.7, installed by `install.sh` from a clone at the tag; `tachi-stage.py --version` reads 4.48.7 |
| Input | `examples/mermaid-agentic-app/input.md` as `docs/security/architecture.md`, SHA-256 `ae80e265836b5376f74a61d123e2df3132cb98e5bbd3f75c10782898e027a227` |
| Command | `/tachi.threat-model docs/security/architecture.md --skip-report`, once in each of two separate empty adopter projects, so neither run had a baseline |
| Session | Claude Code 2.1.356, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Date | 2026-12-22 |

`--skip-report` leaves out the narrative report and the attack trees, which run after `threats.md` is final and don't touch what this row records. **L5 must use the same flag, input and effort, and the same model if it is still available.**

## Runs

| | Run 1 | Run 2 |
|---|---|---|
| Model, main session | `claude-opus-5-6` | `claude-opus-5-6` |
| Model, orchestrator and typed agents | `claude-sonnet-5-6` | `claude-sonnet-5-6` |
| Effort, every response (main / agents) | medium (6 / 58) | medium (7 / 61) |
| Stop reasons | 63 `tool_use`, 1 `end_turn`, 0 `max_tokens` | 66 `tool_use`, 2 `end_turn`, 0 `max_tokens` |
| Orchestrator peak context | 274,722 tokens | 272,567 tokens |
| Wall time | 442 s | 453 s |
| Run status | clean, no warnings | clean, no warnings |

Run 2's orchestrator also started one built-in `Explore` agent, described as a placeholder check. It wrote nothing that the run used.

## Likelihood

All findings are NEW, because there is no baseline. So "NEW" and "all" are the same distribution, and there is no carried group.

| | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|
| Run 1 | 12 (17.1%) | 48 (68.6%) | 10 (14.3%) | 70 |
| Run 2 | 10 (14.7%) | 50 (73.5%) | 8 (11.8%) | 68 |

By category (HIGH / MEDIUM / LOW):

| Prefix | Run 1 | Run 2 |
|---|---|---|
| S | 1 / 5 / 1 | 1 / 5 / 1 |
| T | 1 / 6 / 4 | 1 / 5 / 2 |
| R | 2 / 3 / 1 | 2 / 3 / 1 |
| I | 2 / 5 / 1 | 1 / 5 / 2 |
| D | 1 / 5 / 1 | 1 / 5 / 1 |
| E | 1 / 3 / 1 | 1 / 4 / 0 |
| AG | 2 / 11 / 0 | 1 / 13 / 0 |
| AGP | none | 0 / 1 / 0 |
| LLM | 2 / 10 / 1 | 2 / 9 / 1 |

## Component layers

Identical in both runs:

| Component | Layer |
|---|---|
| User | L7 — Agent Ecosystem |
| LLM Agent Orchestrator | L1 — Foundation Model |
| MCP Tool Server | L3 — Agent Framework |
| Knowledge Base | L2 — Data Operations |
| External API | Unclassified |

## Agentic patterns (Section 7's cells)

| Pattern | Run 1 | Run 2 |
|---|---|---|
| none | 70 | 46 |
| `trust_exploitation` | 0 | 20 |
| `agent_collusion` | 0 | 1 |
| `emergent_behavior` | 0 | 1 |
| `AGP-` findings generated | 0 | 1 |

The same input gave no pattern in one run and a pattern block in the other. That is the behavior FR-17 to FR-20 replace with code.
