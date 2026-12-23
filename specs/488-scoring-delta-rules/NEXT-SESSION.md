# Session continuation: Feature 488, PR 2 from W2′ to W3′

**Generated:** 2026-12-23, at the close of W2′ (T064 to T070, T087, T071).
**Branch:** `488-detection`, draft PR #500 ("Closes #488"). 84 of 99 tasks are done; T071 waits for one CI job.
**W3′'s base:** the records commit on top of `a54e731a`, a diagnostic CI change on top of `5a39ca8a`, the integration commit. `5a39ca8a` is green on every local suite and pushed, with W1′. In CI, every job passed but one: `f374-py39-floor` hit its 10-minute limit twice, with no log (TW-CI fired; `test-results/gates.md`, W2′). `a54e731a` and the records commit aren't pushed.

## Next Actions (W3′)

0. **Close TW-CI first.** The debugger found no hanging test locally, and `a54e731a` bounds the 3.9 job so that its next run keeps a log. Push the branch; the maintainer decides whether a diagnostic-only push may go now or waits for W3′'s first push. Watch that job's live log in the web UI: if the runner dies again, its last line is the only lead. If a test hangs, the log names it, and the debugger fixes it before T072's results count. When the job is green, mark T071 done in `tasks.md` and record it in `gates.md`.
1. **Run T072 to T075 beside each other,** each in its own scratch clone or worktree of the tip (H1, H9). None of them commits, and each writes its own record.
   - **T072 (tester, E2E):** offline end-to-end. SC-4(a), SC-4(c), SC-5's code half, SC-6 and SC-7. A PR 1-written baseline loads (S-17). Coverage of at least 80%. Pre-state failures are unchanged. Record: `test-results/offline-pr2.md`.
   - **T073 (architect):** checkpoint P1′, PR 2's diff against the contract. Record: `test-results/checkpoint-pr2.md`.
   - **T074 (code-reviewer):** review of PR 2's diff. Record: `test-results/review-pr2.md`.
   - **T075 (security-analyst):** the return files and verdicts as untrusted input, `carried_data` marking, path guards, caps and forbidden characters (FR-22, RK-7). Record: `test-results/security-pr2.md`.
2. **L-10:** a HIGH from T072 to T075 is fixed by FX in the files it names, before T076 and T077 start, with one push. Other findings wait for T079.
3. Then W4′: T076 (L5) beside T077 (L6), T078's rulings, and T079's fix wave.

PR 2's diff is `main...5a39ca8a`. W2′ alone is `1cba2a39..5a39ca8a`.

## What W3′ needs to know

- **The contract has eight more rulings (43 to 50),** after W1′'s. A run with no `threats-md` plan is a provenance error (43). `reassess-check` also reads `phase1/inventory.json` (44). A full-form Section 4c item is held to a usable baseline row (48).
- **The fixture's checked outcomes aren't a replay of the pass.** `pr2-runs/threats-md`'s `checked.json` is built for the planner and the joiner. Its three resolved findings are verdicts, although two of their components are gone. Against the legacy baseline, a real pass might give no verdict. SC-4 is the `arch-change` fixture's, not these.
- **An edge case the architect left alone:** a finding resolved by `component-removed` or `agp-conditions` isn't filtered for row usability. If its row has no usable `last_risk_level`, the full-form rewrite can't satisfy the item loader, and the batch fails. Ruling 30 found such rows only in one old test output.
- **The joiner's V3 branch** (a baseline run with neither pass file pinned) is reachable only if V3 fires, because `plan --stage threats-md` now requires both files on a baseline run.
- **`orchestrator.md`'s pass text has had no live run.** L6 (T077) is its first.
- **For T074's reviewers,** as before: `generate-threats-sarif.py` and `render-compensating-controls.py` still read Section 1's layer beside `parse_finding_layers`. It is redundant, not wrong.
- **Pre-existing, outside CI:** `test_llm10_unbounded_consumption_enrichment.py`'s two line-count caps fail on `1cba2a39` too.
- **Rendering under load:** two image tests of `test_extract_report_data.py` time out when the four suites run at once. Re-run the module alone before calling it red.

## Running the gate

- Derive the module lists first: the run directory's `derive-mods.py <tree>` prints them against the stored ones, and `--write` stores them.
- Run the four suites at once, each in its own worktree of the commit, with `GATE_SLOTS=6`. It took about 15 minutes at `5a39ca8a`.

## Later

- **T081 (release notes)** has the PM's sentences from W0′ and W1′. Show the maintainer ruling 36 as well: a high-stakes finding can now rate lower.
- **PRD-488's FR-15** says that the warning names each finding. It now counts them, and Section 8 lists them.
- **L5** must use L0's setup exactly, `--skip-report` included.
- **When PR 2 merges:** don't name #397 in the squash body. release-please turns "Refs" into "closes".
