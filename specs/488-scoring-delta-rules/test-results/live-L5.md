# L5: the threat model after the rubric (T076, SC-5, RK-8)

**Result: recorded, 2 of 2 runs complete on the first attempt.** HIGH likelihood rose from L0's 14.7 to 17.1% to 47.0 to 54.8%, and MEDIUM fell from 68.6 to 73.5% to 27.4 to 30.3%. This is described, not judged (RK-8). The layers are identical in the two runs. No finding in either run has an agentic pattern, and neither run generated an `AGP-` finding. One LOW finding, in text that PR 2 did not change.

## Setup

| Item | Value |
|---|---|
| tachi | PR 2's candidate at `1a6092ff`, installed by `install.sh` from a clone, which reports `v4.48.8-14-g1a6092ff`. The stage records say `tachi_version` 4.48.8 |
| Input | `examples/mermaid-agentic-app/input.md` as `docs/security/architecture.md`, SHA-256 `ae80e265836b5376f74a61d123e2df3132cb98e5bbd3f75c10782898e027a227`, the same as L0's |
| Command | `/tachi.threat-model docs/security/architecture.md --skip-report`, once in each of two separate empty adopter projects, so neither run had a baseline |
| Session | Claude Code 2.1.357 (L0: 2.1.356), `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Date | 2026-12-23 |

## Runs

**The main session ran on a different model from L0's:** `claude-opus-5-5` here, `claude-opus-5-6` in L0. The orchestrator and the typed agents ran on the same model as L0's, `claude-sonnet-5-6`.

| | Run 1 | Run 2 |
|---|---|---|
| Model, main session | `claude-opus-5-5` | `claude-opus-5-5` |
| Model, orchestrator and typed agents | `claude-sonnet-5-6` | `claude-sonnet-5-6` |
| Effort, every response (main / agents) | medium (9 / 84) | medium (8 / 77) |
| Stop reasons | 92 `tool_use`, 1 `end_turn`, 0 `max_tokens` | 84 `tool_use`, 1 `end_turn`, 0 `max_tokens` |
| Orchestrator peak context | 291,813 tokens | 249,344 tokens |
| Compaction | none | none |
| Wall time (`duration_ms`) | 517 s | 434 s |
| Run status | `success` in both stages, no warnings, no advisories | `success` in both stages, no warnings, no advisories |
| Batches (threat model) | 14 of 14 done, none retried | 14 of 14 done, none retried |

Each run started the orchestrator and 14 threat agents, and no built-in agent. All 14 threat agents in each run read `severity-bands-shared.md`, which holds the Likelihood Rubric. The calibration advisory can't fire without a baseline.

## Likelihood

All findings are NEW, so "NEW" and "all" are the same distribution. Counted from the Likelihood cells of Sections 3 and 4. The totals match each stage record's `likelihood_new_*` counts.

| | HIGH | MEDIUM | LOW | Total |
|---|---|---|---|---|
| L0 run 1 | 12 (17.1%) | 48 (68.6%) | 10 (14.3%) | 70 |
| L0 run 2 | 10 (14.7%) | 50 (73.5%) | 8 (11.8%) | 68 |
| L5 run 1 | 40 (54.8%) | 20 (27.4%) | 13 (17.8%) | 73 |
| L5 run 2 | 31 (47.0%) | 20 (30.3%) | 15 (22.7%) | 66 |

By category (HIGH / MEDIUM / LOW):

| Prefix | L0 run 1 | L0 run 2 | L5 run 1 | L5 run 2 |
|---|---|---|---|---|
| S | 1 / 5 / 1 | 1 / 5 / 1 | 3 / 2 / 3 | 2 / 1 / 4 |
| T | 1 / 6 / 4 | 1 / 5 / 2 | 4 / 3 / 4 | 2 / 1 / 5 |
| R | 2 / 3 / 1 | 2 / 3 / 1 | 4 / 1 / 0 | 3 / 2 / 1 |
| I | 2 / 5 / 1 | 1 / 5 / 2 | 4 / 2 / 3 | 1 / 5 / 2 |
| D | 1 / 5 / 1 | 1 / 5 / 1 | 5 / 2 / 0 | 5 / 2 / 0 |
| E | 1 / 3 / 1 | 1 / 4 / 0 | 3 / 1 / 2 | 3 / 1 / 2 |
| AG | 2 / 11 / 0 | 1 / 13 / 0 | 10 / 5 / 1 | 9 / 4 / 1 |
| AGP | none | 0 / 1 / 0 | none | none |
| LLM | 2 / 10 / 1 | 2 / 9 / 1 | 7 / 4 / 0 | 6 / 4 / 0 |

HIGH rose in every category that both sets of runs have, except I in run 2, which stayed at 1.

## Component layers

Read from each run's `.tachi-build/phase1/layers.json`. Section 1 of `threats.md` shows the same values. Identical in both runs.

| Component | Layer | Decided by (keyword) | L0 |
|---|---|---|---|
| User | L7 — Agent Ecosystem | name (`user`) | L7 |
| LLM Agent Orchestrator | L3 — Agent Framework | name (`orchestrator`) | L1 |
| MCP Tool Server | L3 — Agent Framework | name (`tool server`) | L3 |
| Knowledge Base | L2 — Data Operations | name (`knowledge base`) | L2 |
| External API | Unclassified | nothing: no keyword in name, type or description | Unclassified |

- **Name-decided: four components**, the first four. Each has `"rule": "name"` in both `layers.json` files. Applying `assign_layer` from the candidate's `tachi_maestro_rules.py` to each run's `inventory.json` gives the same result. All four have the same layer in both runs.
- **Decided by type or description: none.** External API is the only component whose name decides nothing. The type and description step matched no keyword, so it is `"rule": "none"`. Its layer is the same in both runs, although the two inventories word its description differently.
- The Orchestrator moved from L1 to L3 against L0. The code gives this: in a name, the keyword that ends last wins, so `orchestrator` beats `llm`.

## Agentic patterns (Section 7's cells)

| Pattern | L0 run 1 | L0 run 2 | L5 run 1 | L5 run 2 |
|---|---|---|---|---|
| none (shown as `—`) | 70 | 46 | 73 | 66 |
| `trust_exploitation` | 0 | 20 | 0 | 0 |
| `agent_collusion` | 0 | 1 | 0 | 0 |
| `emergent_behavior` | 0 | 1 | 0 | 0 |
| `AGP-` findings generated | 0 | 1 | 0 | 0 |

**Matching:** no one-to-one matching of findings was needed. Every finding in both runs has `—`, including the findings that have no counterpart in the other run (73 against 66), so any matching gives no difference.

**Why:** the multi-agent test fails on both inventories (`multi_agent`: `passed=False`, one agent, the LLM Agent Orchestrator; "no condition holds"; no persistent state). MCP Tool Server is a tool server, so it doesn't count as an agent. Code then gives `none` to every finding. Both `agp.json` files have empty `new`, `kept` and `resolved` lists.

## Findings

| ID | Severity | Where | What happened | Smallest fix |
|---|---|---|---|---|
| L5-1 | LOW (confirmed; not from PR 2) | `.claude/commands/tachi.threat-model.md`, Step 3, "Risk Summary" (the `Critical: {count}` line, about line 413). PR 2 didn't change this block since v4.48.7 | The template doesn't say which count to print. Run 2's closing summary printed raw counts (Critical 13, High 31, Medium 21, Low 1) with no label, while Section 6 of its `threats.md` reports 5, 10, 13 and 0 deduplicated (13, 31, 21 and 1 raw). Run 1 printed deduplicated counts with raw counts in brackets, matching its Section 6 | Say in Step 3 to print Section 6's counts as that table shows them, deduplicated with raw in brackets |

## Limits

- This input has one agent, so the pattern rules never ran past the multi-agent test. These runs don't show the pattern variance of an input that passes it.
- Only one component is left to type and description, and neither run's text for it held a layer keyword.
- Two runs on one input.

## For T081

SC-5's published variance, from these two runs on `mermaid-agentic-app`:

- Components decided by type or description whose layer differs between the runs: **0**
- Findings whose agentic pattern differs between the runs: **0**
