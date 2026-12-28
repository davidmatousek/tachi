# Quickstart: Verify Feature 511

## Offline

Run in a scratch clone, never in the shared checkout (#365). The gate runner and its environments are #502's (`~/.tachi/runs/502/gate.py`, `venv311`, `venv39`).

```bash
python -m pytest -q tests/scripts/test_repeat_links.py            # the stage, the rules, SC-5
python -m pytest -q tests/scripts/test_links_change_nothing.py    # SC-4
~/.tachi/tools/511/pre.sh <tag>                               # the four gate lists, side by side
```

## The measurement

```bash
python3 specs/511-link-repeated-findings/test-results/spike/recount.py
```

It prints SC-1 to SC-3 for each run from the committed verdicts. A new scoring run is needed only when the agent file, the prompt line or contract sections 1 to 3 change (TW-RESCORE).

## Live (L1 to L3)

Install the branch into scratch projects with `~/.tachi/tools/511/mkproj.sh`, from a clone of the stacked tip. Run `~/.tachi/runs/502/run.sh`, which sets both effort settings and `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.

| Run | Input | Passes when |
|---|---|---|
| L1 | `examples/agentic-app`, its shipped report as the baseline | **The report:** links were proposed (no total failure), the split line adds up to the NEW count, and every table row is a valid link. The threat report shows both. `may-repeat` is on exactly the linked results. Each return file equals its agent's reply. **SC-6:** no finding text in the main session's or the orchestrator's context for linking. The main session's added tokens, the agents' tokens and the wall-clock of the step are recorded. **SC-7:** every link is read blind, and the record gives the wrong links as a share of all links, with the partial overlaps beside it. A link is wrong when the reader judges the pair DIFFERENT. Above 10%, the PM decides before the merge |
| L2 | The same, with L1's report as the baseline | The baseline loads, no link of L1 is carried, and the split line adds up. Its counts are recorded |
| L3 | The same, with no baseline | No line, no table, no property, no link agent |

A run counts only when its `threats.md` was joined and its record is closed. Each record holds the Claude Code version, the model and the effort, and goes into both features' `test-results/`. L1 and L3 run side by side, then L2. No run gets a third attempt (TW-L).

L1, L2 and L3 are also #502's repeats of R1, R2 and R4, so each must pass that run's row in section 7 of #502's plan too: every returned finding has a row of its own under a new ID, each record's `count` equals the agent's reply, no map is refused, and there is no `id:reissued` warning. The results go into #502's `live-R1.md`, `live-R2.md` and `live-R4.md` as a dated section. SC-2b's reading and R3 aren't repeated, because `orchestrator.md` and the ID-map check don't change (PM, 2026-12-28).
