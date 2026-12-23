# Session continuation: Feature 488, PR 2 from W3′ to W4′

**Generated:** 2026-12-23, at the close of W3′ (T072 to T075, with FX for one HIGH).
**Branch:** `488-detection`, draft PR #500 ("Closes #488"). 88 of 99 tasks are done; T071 waits for one CI job.
**W4′'s base:** the records commit on top of `d1ff46fa`. Pushed: up to `37fa103d`. **Not pushed:** `b94ebf5d` (SX-1's fix), `d1ff46fa` (TW-CI's fix) and the records. `d1ff46fa` is green on every local suite (`test-results/gates.md`, W3′).

## Next Actions (W4′)

0. **Push first, once, before L5 and L6 start (L-10).** The maintainer gives the go-ahead. That push carries SX-1's fix, so the live rows run on it, and TW-CI's fix. Bind the CI watch to the pushed head SHA. When `f374-py39-floor` is green, mark T071 done and record it in `gates.md`. If it hangs again, fetch the job's log, or note that none was kept, and stop: the cause in `gates.md` would then be wrong.
1. **T077 (L6) and T076 (L5),** in two tester sessions, on the pushed tip (H13: `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` inside the launch line; check one agent's effort early). L6 is the first live run of `orchestrator.md`'s pass text. Log the five first-run things that `checkpoint-pr2.md` lists ("What L6 should log"), TW-CTX, and each reassess dispatch's duration. L5 uses L0's setup exactly, `--skip-report` included.
2. **T078 (PM):** TW-CTX, TW-L, SC-4(b), any `WATCH_SECONDS_REASSESS` re-amend, the voided-attempt rule, **and the architect's proposed rulings 51, 52 and 56** (`checkpoint-pr2.md`, "Proposed rulings"), which users see. The PM writes `test-results/rulings-pr2.md`.
3. **T079 (FX), with T079a (architect) beside:** L5's and L6's findings, plus W3′'s, as `tasks.md` T079 lists them: EE-1 to EE-3, CK-1 to CK-7, RV-1 to RV-8, SX-2 to SX-6, and `parse_reference_set`'s quadratic fence. The architect folds rulings 51 to 56 into the contract (ruling 54 deletes the joiner's V3 branch unless L6 fired V3). Gate, then push once. T080 re-runs L6 only if needed.

## What W4′ needs to know

- **TW-CI's cause:** a 1 MB test ID that only 3.9's pytest prints whole, and GitHub's runner's quadratic secret masking (actions/runner#4798). `tests/conftest.py` now refuses an ID over 32,768 characters. A failing test whose full diff prints a very long line could still stall the runner. Keep long values out of assertion messages.
- **The MEDIUM findings:** CK-1 (the check doesn't hold `--baseline` to the pinned one; ruling 55), RV-1 (a comma in a component name makes a false trust-level candidate), EE-1 (an out-of-range baseline level fails the batch), SX-2 (name matching cost), SX-3 (baseline text outside `carried_data`), SX-4 (an edited `plan.json` or `checked.json` passes).
- **NEXT-SESSION's earlier edge case** (a resolved finding whose row has no usable level) needs a value outside the five levels. No shipped file reaches it (CK-6, EE-1).
- **For L6's reading:** only 2 of the `arch-change` fixture's 16 components get a layer, by the contract's word lists, so most are Unclassified. That isn't a defect.
- **Pre-existing, outside CI:** `test_llm10_unbounded_consumption_enrichment.py`'s two line-count caps.
- **Rendering under load:** two image tests of `test_extract_report_data.py` time out when the four suites run at once. Re-run the module alone before calling it red.

## Running the gate

- `derive-mods.py <tree>` in the run directory prints the module lists against the stored ones (its pattern now allows `python3 -u`); `--write` stores them.
- Run the four suites at once, each in its own worktree of the commit, with `GATE_SLOTS=6`: about 13 minutes at `d1ff46fa`.

## Later

- **T081 (release notes)** has the PM's sentences from W0′ and W1′. Show the maintainer ruling 36 as well: a high-stakes finding can now rate lower.
- **PRD-488's FR-15** says that the warning names each finding. It now counts them, and Section 8 lists them.
- **When PR 2 merges:** don't name #397 in the squash body. release-please turns "Refs" into "closes".
- **Worktrees from W3′** (`488-w3-*`, `488-g3-*`) are clean and can be removed with `git worktree remove`. Their tips are pinned as `refs/488/w3fx` and `refs/488/w3dbg`.
