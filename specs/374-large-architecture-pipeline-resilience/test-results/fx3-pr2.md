# FX‴ (PR 2): S1P-A163's data cure and S1P-A164's rule-3 text, one lane (T177)

**Date:** 2026-12-20. **Inputs:** the architect's S1P-A163 and S1P-A164 (`architect-374-w5-rulings-3.md`), tasks v1.8 (T177), S1P-PM38. **Base:** `8bba39ce`.

## What changed, by part of T177

1. **The planner** (`scripts/tachi-stage.py`). `_tree_source` reads a finding's finished tree through `path_guard_problem`, `read_capped(…, MAX_PART_BYTES)` and `tachi_parsers.attack_tree_source`. A missing file is exit 1 naming the finding, and any other problem is exit 2 naming the finding and the check, never quoting the file. `_tree_sources` reads every tree-bearing unit of the plan, and `_write_plan` calls it **before** `_prepare_directories`, so neither exit leaves a file (the plan directory included). `_write_batch_input` puts `tree_source` into each `threat_analysis` unit whose `tree` is true. A unit that already holds its source (a retry's, copied from its parent's input) keeps it, so a retry reads no file and cannot fail on one. `tree_paths` is unchanged.
2. **The validator** (`tachi_parts.validate_batch_input`). Each unit with `tree` true in a `report` batch holds a non-empty string `tree_source`. No other unit of any stage holds the key. `tree_paths` rules are as they were.
3. **`threat-report.md`.** Step 1 of Writing Your Part names `tree_source`. The tree-summary paragraph is S1P-A163's sentence word for word, and the "when it doesn't exist" branch is gone. Step 2's "an attack tree file" became "a `tree_source`", since the agent no longer reads a tree file.
4. **`orchestrator.md` rule 3.** The last two sentences are replaced by S1P-A164's text, verbatim. No `adapters/` or `templates/` copy of either agent file exists (grep for both sentences found only the two agent files and their pins).
5. **Contract and ADR.** `contracts/part-files.md` §3 gains the `tree_source` unit key, its planner/validator/agent bullets, and a cross-reference from the `tree_paths` row. ADR-050 gains an amendment row (not a numbered revision) after rev. 4's row: "units carry the tree's source; the agent reads only its batch input", with S1P-A164's text as a D5 item.
6. **Tests and fixtures** (below).

## Tests

New: `test_tachi_stage.py` (3 test functions, 4 cases): a report plan over real tree files gives every tree unit a `tree_source` equal to `attack_tree_source(file)` (2 of 2) and no other unit the key; a missing tree is exit 1 and a forbidden character or a missing block is exit 2 (parametrized), each naming the finding and the check, never quoting the file, and with `.tachi-build/report` absent. `test_tachi_parts.py` (5 cases): the validator refuses a missing key, a stray key, a blank source and a non-text source, and a `threats-md` unit holding the key. `test_fixture_374.py` (1): every tree-bearing unit of the committed report fixture equals `attack_tree_source` of its committed tree, N of N (17 of 17 in B004), and no other unit holds the key. `test_contract_text_374.py`: the old `tree_paths`-read pin is replaced by a pin for the tree-summary sentence (and the removed phrases), a new pin for the step 1 sentence, and the rule-3 pin (`INSPECTION_RULE`) takes S1P-A164's text.

Existing helpers updated: `valid_report_batch_input` (`test_tachi_parts.py`) and the report world in `test_report_assembly.py` fill `tree_source` for tree units. In the world, a unit whose planned tree has no file (`drop_units`, a plan the shipped planner now refuses) holds a stand-in source, so the assembler's own exit 4 is still what that test meets.

Run (offline, targeted, no extractors, no PNG tests): `test_tachi_stage`, `test_tachi_parts`, `test_report_assembly`, `test_threats_md_join`, `test_runtime_floor_374`, `test_fixture_374`, `test_contract_text_374`, `test_threat_model_checks`, `test_write_confinement`, `test_install_manifest_completeness`: **6,968 passed, 1 skipped, 0 failed.** `test_tachi_parsers.py` and `test_chain_script.py` also run: one failure, `test_text_that_is_not_json_raises_value_error_and_never_echoes_it` (deeply nested JSON input), which fails the same way with this change stashed, so it predates T177. `git status` after the runs: no tracked PNG or example artifact changed.

## Fixtures regenerated (same commit as the code, #345)

`generate_large_arch_fixture.py` (`pr2r_report_specs`) fills `tree_source` from `attack_tree_source` of the committed finished tree, through the shipped parser. A full regeneration into scratch differed from the committed copy in exactly three files, which were copied in: `pr2-runs/report/.../inputs/B004.json` (17 units gain `tree_source`), `pr2-runs/report/.../plan.json` (B004's `input_sha256`) and `pr2-runs/report/expected-outcomes.json` (the plan digest). No other fixture or byte-identity baseline holds a report batch input.

## G-3 size measure, and `REPORT_SIZES`

The largest tree-bearing input at fixture scale is B004, **32,697 bytes** (17 trees of about 1.2 KB), far under 80 KiB. So `REPORT_SIZES["threat_analysis"]` stays 22. On T176's own scale (40 to 45 KB plus 22 trees averaging 1,712 B) the ruling's estimate is 70 to 75 KB, also under 80 KiB, but G-3 should measure it on the real inputs.

## Deviations from the ruling

None in behavior. Two choices the ruling left open: the pre-write read sits in `_write_plan`, ahead of `_prepare_directories`, because the plan directory is made there and "nothing written" has to include it; and a unit already holding `tree_source` is not re-read on a retry or a halving.

## For T178's gates to watch

- G-1: the gated suite runs on the pushed commit. This commit is not pushed.
- G-3: measure the real tree-bearing inputs against 80 KiB, and the report agents' peak against the ~80k estimate.
- G-5: confirm that Claude Code 2.1.331 keeps a long Bash printout in a file and names it, as rule 3's new text assumes.
- A real run's report plan now exits 1 or 2 on a tree that `assemble-report.py trees` should have guaranteed. That is the intended fail-loud.
