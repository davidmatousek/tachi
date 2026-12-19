# F-374 PR 2, W4': the fix pass (S1P-A118, A119, A120, A121, A124, A134)

**Date:** 2026-12-19. **Code commit:** `cf0eacf2` (on `cc5fe49e`). **Rulings:** `.aod/results/architect-374-w4-rulings.md`. Nothing outside the six rulings changed.
**Method:** tests first (10 new or extended cases failed on `cc5fe49e` and pass on `cf0eacf2`), then the change. All runs in `--shared` scratch clones of `cf0eacf2`, never in the worktree.

## Per ruling

| Ruling | Change | Where | Test |
|---|---|---|---|
| S1P-A118 | Step 1.4 copies to `{output_dir}/architecture.md` and prints that path; `{architecture_filename}` gone; the "informational only" note is now a "load-bearing" note; the "skip the populator" sentence is gone from Step 2's prompt; the orchestrator's "Edge case: no architecture snapshot" paragraph is gone and the sentence after it no longer says "or skipped" | `.claude/commands/tachi.threat-model.md:118,122,126,182`; `.claude/agents/tachi/orchestrator.md:746` | `test_contract_text_374.py::test_step_1_4_copies_the_architecture_to_the_fixed_snapshot_name_and_nothing_says_the_snapshot_is_optional_s1p_a118` (neither file has the retired strings; the stop at `orchestrator.md:220` names `{out}/architecture.md`) |
| S1P-A119 | `layer_of` uses `_layer_number(cell)` whenever the cell is non-blank (so `Unclassified` gives 0), and the component's layer only when there is no cell | `scripts/check-threat-model.py:608-610` | `test_threat_model_checks.py::test_a_finding_whose_layer_cells_say_unclassified_is_counted_unclassified_s1p_a119` (truncation run, S-1 set to Unclassified, Section 6 corrected: no mismatch) and `..._is_a_mismatch_s1p_a119` (Section 6 left at L4: exit 5 with `section6:mismatch`) |
| S1P-A120 | The envelope also tests inventory minus rows: "an inventory component has no dispatch row" (exit 4, code `envelope`) | `scripts/check-threat-model.py:339-343` | `test_threat_model_checks.py::test_the_envelope_names_an_inventory_component_that_has_no_dispatch_row_s1p_a120` |
| S1P-A121 | Step 2.8 item 1: `anything else` runs the provenance check (item 2). Step 2.8 item 2 and Step 2.10 item 2: `anything else` goes to Step F with `--reason check-failed`. `SCRIPT_EXITS` gains `anything else` for `chains-check`, `provenance-check` and `close` | `.claude/commands/tachi.threat-model.md:314,331,378` | `test_contract_text_374.py::test_every_exit_table_of_steps_2_8_to_2_10_ends_with_an_anything_else_row_and_only_the_chain_checks_continues_s1p_a121`; the four existing per-step route tests were extended with the new row |
| S1P-A124 | The snapshot condition adds `os.path.basename(snapshot) != "architecture.md"`; message says "not `architecture.md`, a regular file directly in the run directory" | `scripts/check-threat-model.py:335-336` | `test_threat_model_checks.py::test_the_envelope_names_a_snapshot_that_is_a_regular_file_but_not_architecture_md_s1p_a124` (`threats.md` as snapshot: exit 4, `envelope`; the plain run still exits 0) |
| S1P-A134 | Step F item 3: "the four-line `TACHI THREAT-MODEL FAILED` error" is now "the `TACHI THREAT-MODEL FAILED` error". `tachi-stage.py`'s docstrings not opened (ruling: only if already in the file) | `.claude/commands/tachi.threat-model.md:436` | `test_contract_text_374.py::test_step_f_names_the_failed_error_without_counting_its_lines_s1p_a134` |

## S1P-A120's fixture check

Every committed `pr2-runs` fixture that has a Phase 1 table (`forms`, `reissue-mark`, `reissue-no-mark`, `truncation`) has one dispatch row per inventory component (10 and 10, no difference either way). `report` and `trees` have no Phase 1 files and the check never runs on them. No fixture changed, so T124's scenarios were not re-run.

## Results (scratch clones of `cf0eacf2`)

- `test_threat_model_checks.py` plus `test_contract_text_374.py`: 529 passed, 1 skipped (Python 3.12.11), and the same 529 passed, 1 skipped on `/usr/bin/python3` 3.9.6.
- f374-offline module list with the coverage gate (17 modules): 10642 passed, 1 skipped, 1 failed. The failure is the deep-JSON case in `test_tachi_parsers.py` (`test_text_that_is_not_json_raises_value_error_and_never_echoes_it`, nesting case), which fails on Python 3.12 only and did before this pass. Gated coverage 98.14% (9178 statements, 171 missed); the gate is 80%.
- `tachi_parsers.py` ratchet (`test_tachi_parsers.py` alone): 85.9%, floor 44.9%; the same one deep-JSON failure.
- extraction-fidelity list (9 modules): 1454 passed, 1 failed (the same deep-JSON case).

## Left

- The copies the tests compare (adapter copies, `tests/fixtures/init-baseline-tree/`, install manifests): `grep -rn architecture_filename` found `{architecture_filename}` only in the command (fixed) and in `specs/120-*` (an old spec, not compared by any test) and in `contracts/cli.md` (the ruling's own text). No adapter or baseline copy of the command or orchestrator carries it, so none was left out of sync.
- `tachi-stage.py`'s "up to four lines" docstrings (S1P-A134's optional part): left, the pass did not open that file.
- T128 re-projects the plan basis for this pass (about 0.12 d, bound-pr2.md INFORM 2). Follow-ups F-1 to F-5 are T136's.
