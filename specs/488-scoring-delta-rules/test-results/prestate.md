# Pre-state for PR 1 (T001)

**Result: every gated suite is green at `285a0d21`, and there are no known failures.** That is the branch tip before any code change; its code is v4.48.7 (`main` at `83b1cf2d`), because the branch adds documents only.

A later run is "unchanged" when no test that passes here fails there, and the only skips are the two named below or the platform skips in the CI row.

## Totals

| Suite | Modules | Python | Passed | Failed | Skipped | Where |
|---|---|---|---|---|---|---|
| `f374-offline` list, with coverage | 18 | 3.11.13 | 10,883 | 0 | 1 | scratch clone, macOS |
| `f374-py39-floor` list | 17 | 3.9.6 | 10,853 | 0 | 1 | scratch clone, macOS |
| `tachi-pytest.yml` gated list | 23 | 3.11.13 | 878 | 0 | 1 | scratch clone, macOS |
| `tachi-pytest.yml` gated list | 23 | 3.11.9 | 878 | 0 | 1 | CI, macos-latest, run 51086301384 at the same commit |
| `tachi-pytest.yml` gated list | 23 | 3.11.18 | 874 | 0 | 5 | CI, ubuntu-latest, same run |

Coverage over the gated set (`coverage-f374.ini`): **98.12%** (9,463 statements, 178 missed), against the 80% gate.

The F-374 jobs have no CI run at this commit, because their path filter doesn't match a documents-only branch. The first push of PR 1's code runs them.

## Skips

- `test_contract_text_374.py::test_the_legacy_rule_map_agrees_with_the_reference_on_the_stride_prefixes`: retired with the old generators (both F-374 lists).
- `test_init_precommit_matrix.py::test_tty_no_flag_default_y`: needs a real terminal (gated list).

## Per module, F-374 list (3.11)

| Module | Passed | Skipped |
|---|---|---|
| `test_tachi_parts.py` | 4,157 | 0 |
| `test_tachi_stage.py` | 1,049 | 0 |
| `test_tachi_scoring_rules.py` | 429 | 0 |
| `test_render_risk_scores.py` | 592 | 0 |
| `test_render_compensating_controls.py` | 301 | 0 |
| `test_threats_md_join.py` | 268 | 0 |
| `test_threats_sarif.py` | 224 | 0 |
| `test_chain_script.py` | 281 | 0 |
| `test_report_assembly.py` | 461 | 0 |
| `test_threat_model_checks.py` | 98 | 0 |
| `test_runtime_floor_374.py` | 89 | 0 |
| `test_tachi_parsers.py` | 1,161 | 0 |
| `test_sarif_identity.py` | 735 | 0 |
| `test_fixture_374.py` | 260 | 0 |
| `test_contract_text_374.py` | 447 | 1 |
| `test_reference_paths.py` | 53 | 0 |
| `test_cvss_category_defaults.py` | 248 | 0 |
| `test_sarif_common_affected_assets.py` (3.11 list only) | 30 | 0 |

Each suite ran as one pytest process in its own fresh clone, in a scrubbed environment, as CI runs it. The main checkout ran nothing (H1), and every clone's tree was clean afterwards.
