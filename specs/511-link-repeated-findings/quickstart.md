# Quickstart: Verify Feature 511

## Offline

Run in a scratch clone, never in the shared checkout (#365). The gate runner and its environments are #502's (`~/.tachi/runs/502/gate.py`, `venv311`, `venv39`).

```bash
python -m pytest -q tests/scripts/test_repeat_links.py        # the stage, the rules, SC-4 and SC-5
~/.tachi/tools/502/pre.sh <tag>                               # the four gate lists, side by side
```

## The measurement

```bash
python3 specs/511-link-repeated-findings/test-results/spike/recount.py
```

It prints SC-1 to SC-3 for each run from the committed verdicts. A new scoring run is needed only when the agent file, the prompt line or contract sections 1 to 3 change (TW-RESCORE).

## Live (L1 to L3)

Install the branch into scratch projects with `~/.tachi/tools/502/mkproj.sh`, from a clone of the stacked tip. Run `~/.tachi/runs/502/run.sh`, which sets both effort settings and `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.

| Run | Input | Look for |
|---|---|---|
| L1 | `examples/agentic-app`, its shipped report as the baseline | The split line adds up. Every table row is a valid link. The threat report shows both. `may-repeat` is on exactly the linked results. Each return file equals its agent's reply. No finding text in the main session or the orchestrator for linking. Every link is read blind |
| L2 | The same, with L1's report as the baseline | The baseline loads, and no link of L1 is carried |
| L3 | The same, with no baseline | No line, no table, no property, no link agent |

L1 and L3 run side by side, then L2.
