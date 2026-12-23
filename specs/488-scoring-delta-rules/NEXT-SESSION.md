# Session continuation: Feature 488, PR 2 from W0′ to W1′

**Generated:** 2026-12-23, at the close of W0′ (T044a to T049a, T086, T088).
**Branch:** `488-detection`, draft PR #500 ("Closes #488"). 58 of 99 tasks are done.
**W1′'s base:** `752dff07`, the integration commit, or the records commit on top of it. It is green on every suite.
**PR 1** is released as v4.48.8.

## Next Actions (W1′)

1. **Check first:** #500's CI on W0′'s push. A red job goes to `debugger` before W1′'s push (TW-CI). W1′'s lanes don't wait for it.
2. **Cut a worktree for each lane** from the branch tip: D1, D2, D3, D4, O3 (backend, at the cap of five) and F (tester).
3. **Run the lanes** in `agent-assignments.md`'s order:
   - D1: T049b → T059a → T059. Commit T049b as soon as it is done, for D4. T059a and T059 are one commit.
   - D2: T055 → T056 → T057. Commit T056's `component_layers` first, for D3 and D4.
   - D3: T052 → T050 → T051 → T054 → T053.
   - D4: T058 → T062 → T063.
   - O3: T060.
   - F: T061 (commit it for D4's T062) → T088b.
4. **T071a:** integrate them as one green commit, and don't push (H5). Evaluate TW-ESC, and record it in `gates.md`. If it fires, the PM rules on V3 before W2′.

**TW-ESC:** a lane more than 50% over, or more than 4.0 days left. D4 paces, with its line at 1.94 days. If T058 isn't committed by 0.75 days, give T062 to O3.

## What the lanes need to know

- **The contract governs.** `contracts/pr2-detection.md` was amended on 2026-12-23. Its "W0′ rulings" come first, §11 has every key set and limit, and §12 the commands. Where `tasks.md` words an interface differently, the contract wins.
- **D1:** T049b also builds `LAYER_NAMES`, `line_list` and `load_json_text`. `validate_layers` refuses duplicate names, and `validate_agp_plan` refuses an ID that repeats.
- **D2, T055:** when the reference has the new words, remove the temporary word map from `test_maestro_rules.py` (`REFERENCE_WORDS`, `ADDED_WORDS`), or the drift test fails.
- **D2, T056:** until `component_layers` lands, a finding with a blank Section 7 layer drops out of the chains, even if Section 1 has its component's layer. T056 restores it. A file with no layer column in Section 1 keeps its findings' own layers (ruling 13).
- **D3, T052:** take the sets and expected results from `test-results/p12-thresholds.md`. L0's second run is 10 of 67.
- **D3, T053:** it replaces `_component_layers` in `check-threat-model.py`, and its test moves with it. The advisory's `NOTE:` goes to stderr.
- **D4, T058:** it also carries the rename match, `removed` and both architecture reads. It is the least certain estimate.
- **O3, T060:** `threat-model-records.md` still shows inventory `/1` in "Persisted Phase 1 tables".
- **F, T088b:** the generator still writes `maestro_layer` into the `threats-md` item forms. After T053, replace the six zero counts in the expected outcomes.
- **W2′, T064:** `stage_record()` is unchanged, so `close_stage` sets `advisories` on the record that it returns.

## Later

- **T081 (release notes)** has the PM's additions from T046. PRD-488's FR-15 says that the warning names each finding; it now counts them, and Section 8 lists them.
- **L5** must use L0's setup exactly, `--skip-report` included.
- **When PR 2 merges:** don't name #397 in the squash body. release-please turns "Refs" into "closes".
