# Session continuation: Feature 488, PR 2 from W1′ to W2′

**Generated:** 2026-12-23, at the close of W1′ (T049b to T063, T088b, T071a).
**Branch:** `488-detection`, draft PR #500 ("Closes #488"). 76 of 99 tasks are done.
**W2′'s base:** the records commit on top of `dbe0177a`, the integration commit, which is green on every suite. Three commits aren't pushed; they go up with W2′'s push (H5).
**TW-ESC:** not fired. V3 isn't needed, so the full scope stands.

## Next Actions (W2′)

1. **Cut a worktree for each lane** from the branch tip: D4, D1, O3 (backend) and X (devops).
2. **Run the lanes** in this order:
   - D4: T064 → T067. T064's `reassess/` pins come first and are committed at once, for D1's T065.
   - D1: T065 (it reads T064's pins last) → T066. Hand T066's moved orchestrator lines to O3 for T087.
   - O3: T068 → T069 → T087 (after T066).
   - X: T070.
3. **T071:** integrate as one green commit, run the gate, and push once, for W1′ and W2′ together. This is the first push since W0′.

After W2′ comes W3′: T072 to T075.

## What the lanes need to know

- **The contract governs.** `contracts/pr2-detection.md` now has the W1′ rulings (29 to 42), after the W0′ ones. §8a is new.
- **`tasks.md` names what W1′ left to each task,** as "from W1′ (T071a)" bullets in T064, T065, T066, T068 and T070.
- **D4, T064:** `_renames_and_removed`, `_baseline_open`, `_baseline_file`, `_architecture_copy` and `_phase1_pins` in `tachi-stage.py` are there to reuse. The return, retry, timeout and watch cases of contract §10 are still to write.
- **D4, T067:** the advisory channel exists. `check-threat-model.py` builds `advisories` in `_check`, and `calibration_advisory` is its model.
- **D1, T065:** a reference-form Section 4c item is refused today, on purpose. `tp.item_keys(section)` gives an item's keys without those that the joiner fills.
- **D1, T066, and O3, T087:** the orchestrator lines to change, with the pin that holds each:

| In `orchestrator.md` | What T066 changes | Pin in `test_contract_text_374.py` |
|---|---|---|
| Phase 1a, step 3 and the edge cases | FR-12 by pointer to `baseline-correlation.md` | `test_phase_1a_…` |
| The end of Phase 2 | The pass's steps: `reassess-plan`, the dispatches, the watch, the returns, `reassess-check` | `ORCHESTRATOR_RUNS`, and the test that `run_in_background` appears once |
| Typed dispatch rule 3 | The new subcommands | `test_typed_dispatch_rule_3_…` |
| Phase 3a | Match only carried findings that stay open | `test_phase_1a_…` |
| Planned AGP Findings, second bullet | Outcomes come from `reassess-check` | `test_code_assigns_the_layers_…` |
| Write the Parts: by reference, in full, RESOLVED | UPDATED and Section 4c items by reference | `test_phase_4_writes_…`, `test_a_resolved_finding_…` |

- **O3, T068:** check `output-schemas.md` for text that still gives the layer, pattern or lifecycle cells to the orchestrator. F-374's `part-files.md` still describes the `/1` item forms.
- **X, T070:** two modules are still to wire, `test_likelihood_rubric.py` and `test_reassessment_pass.py`. Until then CI doesn't run them, and the F-374 coverage is lower than it was.
- **T074's reviewers:** `generate-threats-sarif.py` and `render-compensating-controls.py` still read Section 1's layer beside `parse_finding_layers`. It is redundant, not wrong.

## Running the gate

- Run the four suites at once, each in its own worktree of the commit, with `GATE_SLOTS=6`. It took 13.5 minutes. The gated list's init tests take up to 4 minutes each, so start it as soon as the commit exists.
- Derive the module lists from the workflows again first, because T070 changes them.

## Later

- **T081 (release notes)** has the PM's sentences from W0′ and W1′. Show the maintainer ruling 36 as well: a high-stakes finding can now rate lower.
- **PRD-488's FR-15** says that the warning names each finding; it now counts them, and Section 8 lists them.
- **L5** must use L0's setup exactly, `--skip-report` included.
- **When PR 2 merges:** don't name #397 in the squash body. release-please turns "Refs" into "closes".
