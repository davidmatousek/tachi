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


## T178's gates

**Scope:** G-2, G-3 and the surface diffs, run on fix commit `81d1b475` in a fresh detached scratch clone (repo venv, Python 3.12.11). G-1, G-4 and G-5 are not in this section. Nothing was committed, and the main tree and the feature worktree were only read.

### G-2: PASS
- Command: `pytest -q` on `test_tachi_stage`, `test_tachi_parts`, `test_report_assembly`, `test_threats_md_join`, `test_runtime_floor_374`, `test_fixture_374`, `test_contract_text_374`, `test_threat_model_checks`, `test_write_confinement` and `test_install_manifest_completeness` (the list in fx3-pr2.md).
- **6,968 passed, 1 skipped, 0 failed** (93.7 s). The skip is the retired legacy rule map (`test_contract_text_374.py:1859`).
- These counts match fx3-pr2.md exactly. The new tests, the `tree_source` fixture check and the `INSPECTION_RULE` and tree-summary pins are inside them.
- `git status` was clean afterwards. No extractor or PNG test was run.

### G-3 (real-data dry run): PASS, with one input-side note
- Data: a copy of T176's run directory (`<T176 run copy>`). The original was not touched.
- The copied `.tachi-build/report/` (the T176 plan) was moved aside in the copy, so the planner made a fresh plan.
- Command, the orchestrator's rule form (`orchestrator.md` Phase 5), against the copy: `python3 scripts/tachi-stage.py plan --stage report --out <T176 run copy> --date 2026-12-20 --threats <T176 run copy>/threats.md --trees-plan <T176 trees plan id> --trees-plan-digest <digest>`. It exited 0.
- **Note on the input:** the first plan attempt exited 2: "the trees plan ... can't be used: the input threats changed". T176's final `threats.md` is the post-Step-2.8 rewrite (699,445 B, sha `6dcbb9c8`). The trees plan pins the pre-rewrite digest (699,282 B, `6d11a2f3`), which the original report plan also saw.
- In the scratch copy only, I replaced that one sha and byte count in the trees `plan.json` and passed the recomputed digest. The original and the pre-rewrite bytes were not otherwise changed. The re-plan therefore reads the final `threats.md`, with the same 507 units and 19 batches, B001 to B019, as T176's plan.
- My own check script (not the test suite) read the 19 inputs:

| Check | Result |
|---|---|
| Tree units with `tree_source` equal to `attack_tree_source(<file bytes>)` | **217 of 217** |
| Non-tree units (290) that carry the key | **0 of 290** |
| Inputs accepted by `validate_batch_input` | 19 of 19 |
| Largest tree-bearing batch input | **79,061 B (B010)** |
| Smallest tree-bearing batch input | 70,481 B (B013) |
| 80 KiB rule (81,920 B) | under it; headroom 2,859 B (3.5%) |
| B010 before the fix | 45,336 B |

- Ten batches are tree-bearing (the ten `threat_analysis` batches). The ruling's estimate was 70 to 75 KB, and B010 measures 79,061 B, a little above it. **No `REPORT_SIZES["threat_analysis"]` change is triggered**, but the margin is thin: a larger tree set would need the 16 setting.
- The largest input of any kind is B017, `remediation_roadmap` (370,537 B; 370,564 B before the fix). It carries no trees, so the 80 KiB rule does not apply to it.

### Surface diffs vs `0e8f2617`: PASS
`git diff 0e8f2617 81d1b475` is 22 files, and four of them are code or agent text. In `scripts/` there are five hunks, and none is in `watch`, the dispatch-record path or the end-marker predicate.
- **Unchanged:** the `watch` subcommand, the dispatch-record validation and brief code in `tachi_parts`, and the end-marker predicate. So T160, T145 and T132a stand.
- **Risk-score and compensating-controls inputs unchanged:** `_write_batch_input` and `_write_plan` change behavior only when `stage == REPORT` (`sources` is `None` otherwise). The validator's new check is a no-op for any non-report input without the key. No risk-score or compensating-controls fixture or planner path appears in the diff.
- Files changed:
  - `scripts/tachi-stage.py`: `_tree_source`, `_tree_sources`, and the report-only `tree_source` in `_write_batch_input`. `_write_plan` reads the trees before it writes anything.
  - `scripts/tachi_parts.py`: `validate_batch_input` requires `tree_source` on tree units of a report and refuses it elsewhere.
  - `.claude/agents/tachi/threat-report.md`: step 1 and the tree-summary paragraph name `tree_source` (S1P-A163).
  - `.claude/agents/tachi/orchestrator.md`: rule 3 takes S1P-A164's inspection text.
  - `contracts/part-files.md` §3 and ADR-050: the `tree_source` key, plus the amendment row.
  - Fixtures, regenerated in the same commit (`pr2-runs/report`): B004 input, plan.json (its digest) and expected-outcomes.json (the plan digest).
  - `tests/scripts/generate_large_arch_fixture.py`: fills `tree_source` through the shipped parser.
  - Tests: `test_tachi_stage`, `test_tachi_parts`, `test_fixture_374`, `test_contract_text_374`, `test_report_assembly`.
  - Records and docs (from `8bba39ce` and T177): `fx3-pr2.md`, `bound-pr2.md`, `fx2-pr2.md`, T176 attempt 1's record, `NEXT-SESSION.md`, `agent-assignments.md` and `tasks.md`.

### Left for T178's other gates
G-1 (CI), G-4 (install check) and G-5 (the Claude Code 2.1.331 persisted-output probe). The report agents' peak against the ~80k estimate is a live-run measure, not an offline one.

### G-1, G-4 and G-5 (the orchestrating session)

- **G-1: PASS.** CI on the pushed fix commit `81d1b475`: 7 of 7 workflows green (`tachi pytest` on macOS and Ubuntu, install fidelity, catalog-drift, permissions-verify, MAESTRO coverage, mmdc preflight, gitleaks). Pushed 11:22 EST, all complete by 11:49 EST.
- **G-4: PASS.** A fresh install clone detached at `81d1b475` (`v4.48.5-297-g81d1b475`) and two fresh templates, `<adopter w5p4-fixture-tm>` and `<adopter w5p4-r27>`: each install exited 0 with 50 items copied and empty stderr, and 182 of 182 installed files equal the commit's blobs and modes. Against the previous final-build templates, exactly four installed files differ: `orchestrator.md`, `threat-report.md`, `tachi-stage.py` and `tachi_parts.py`. The fixture's inputs (`docs/security` tree `aa48bfbb`) and R-27's (`r27-target` tree `fb3cfb11`) are unchanged. The offline Steps 0 to 1.5 pass in a throwaway clone (baseline detected, snapshot byte-identical, `plan` exit 0).
- **G-5: PASS.** On Claude Code 2.1.331 (clean environment, `--effort medium`, a scratch directory with no tachi), a plain Bash printout of 106.3 KB in the main session, and one of 164.9 KB in a depth-1 subagent, each came back as a short preview plus a notice naming a `tool-results/*.txt` file that holds the whole printout. So S1P-A164's rule-3 text stands as written, with no fallback to naming `plan.json` on disk.
- **G-6:** T179, APPROVED (`bound-pr2.md`, "FX‴'s pricing gate").
- **Watch item for the live runs (G-3):** the largest tree-bearing report input on T176's data is 79,061 B, 3.5% under S1P-A163's 80 KiB rule, so `REPORT_SIZES["threat_analysis"]` stays at 22. A live run's input that crosses the rule goes to the architect and the PM (the team-lead prices the cure at about 0.25 d).
