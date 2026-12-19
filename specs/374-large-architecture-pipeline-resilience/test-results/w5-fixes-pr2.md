# F-374 PR 2, W5': the fix pass for T130's attempt 1 (S1P-A140 to S1P-A145)

**Date:** 2026-12-19. **Code commit:** `86526732` (on `5d3c2bed`). **Ruling:** `.aod/results/architect-374-w5-rulings.md`. Nothing outside S1P-A141's list changed.
**Method:** edits in the worktree, one commit, then every suite in `git clone --no-hardlinks` scratch clones of that commit, run under the repository venv's Python 3.12.11 (and `/usr/bin/python3` 3.9.6 where stated). Nothing ran in the main checkout.

## Rulings applied

| Ruling | What changed |
|---|---|
| S1P-A140 | Classified as a shipped-code defect (T130 attempt 1 counts as TW-L2 attempt 1). No code change of its own. |
| S1P-A141 | The fixed prompt gains a second sentence that sends the agent to the section "Ending Your Report" of `finding-format-shared.md` before it reports, even if it found nothing. It names neither marker line, holds no quote and no backtick. `tachi_parts.FIXED_PROMPT` holds it once. |
| S1P-A142 | No change. The check of dsp-002 and dsp-004 stays with the orchestrator and attempt 2 (section 4 of the ruling). |
| S1P-A143 | No change. It is the checklist for attempt 2. |
| S1P-A144 | No change. F-6 is a follow-up for T136's list. |
| S1P-A145 | No change. It is the margin note: attempt 2 is the last. |

## Files and pins changed

| File | Change |
|---|---|
| `scripts/tachi_parts.py` | New constant `FIXED_PROMPT` next to `BRIEF_SCHEMA`; `validate_dispatch_record` compares against `FIXED_PROMPT % brief`. The error text is unchanged. |
| `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md` | The record example's `prompt`; the Fixed Prompt block, plus the paragraph on why the second sentence exists; End Marker's "which every threat agent reads" now reads "which the fixed prompt tells every threat agent to read before it reports". "No agent spec names either line." stays. |
| `.claude/agents/tachi/orchestrator.md` (Dispatch) | The inline prompt, with `<brief path>`. |
| `.claude/skills/tachi-orchestration/references/coverage-requirements.md` (Re-Analysis Dispatch, item 4) | The line, with `{brief_path}`. |
| `specs/374-.../contracts/threat-model-records.md` | The record line; the "which every threat agent reads" sentence; one "ruled at W5'" bullet naming S1P-A140 and S1P-A141 (placed before "Drift fails loudly", in the End Marker section, since the file has no W4' readings section). |
| `docs/architecture/02_ADRs/ADR-050-...md` | D11's prompt bullet (with the amendment note), D11's "Where the text lives" sentence, and a Revision History row for S1P-A140 to S1P-A145. No decision changed, no new ADR. |
| `tests/scripts/test_contract_text_374.py` | The literal oracle for `fixed_prompt()` (kept as a literal); the message at the marker's-words pin; new `test_the_fixed_prompt_sends_every_agent_to_the_ending` (constant equals the reference's line; the file named exists and equals `FINDING_FORMAT`; the heading `### Ending Your Report` exists; no marker token, no `"`, no backtick). |
| `tests/scripts/test_tachi_parts.py` | `valid_record`, `with_brief` and the three negative cases now derive from `FIXED_PROMPT` (no full stop = the line minus its last character; another brief; an extra line). |
| `tests/scripts/test_threat_model_checks.py` | Three prompt builds use `tp.FIXED_PROMPT`. |
| `tests/scripts/test_fixture_374.py` | The records check compares with `tachi_parts.FIXED_PROMPT`. |
| `tests/scripts/generate_large_arch_fixture.py` | Uses `tachi_parts.FIXED_PROMPT % brief`. **The ruling said the generator already imports `tachi_parts`; it didn't** (it was stdlib only). It now adds `scripts/` to `sys.path` and imports it, and its docstring says so. |
| `tests/scripts/fixtures/large_arch/pr2-runs/{forms,reissue-mark,reissue-no-mark,truncation}/run/tachi-build/records/*.json` | Regenerated with `generate_large_arch_fixture.py --out tests/scripts/fixtures/large_arch`. 66 files changed, all `records/dsp-*.json`; no other fixture file changed. |

F-142 invariant: no threat-agent spec and no detection-pattern file changed.

## Not changed, and why

- **`specs/.../release-notes.md` (the ruling's item 14):** it holds only the PR 1 section ("PR 2 appends its own section below this one"), so there is no Track O section to add a line to. Left for the orchestrator to place.
- **`tasks.md` (item 13):** not edited, by the lane's instruction.
- **Adapter mirrors, `INSTALL_MANIFEST.md`, `tests/fixtures/init-baseline-tree/`:** none holds the fixed line or any changed file (`git grep` over each came back empty), so no mirror edit and no H4 regeneration applies.
- **ADR-050 line 785** ("The marker's final text, which T111 moves into `finding-format-shared.md`, where every threat agent reads it"): a PR 1 plan-time statement of intent, not the amended contract text. Left as written.
- `live-threat-model-default.md` line 63 quotes the old claim as attempt 1's evidence. Left.

## The grep

`git grep "Read and follow the brief at"` over the tree before the change: 66 fixture records, 19 other hits. After the change, every hit holds the full new line, except the following, left on purpose:

| Hit | Reason |
|---|---|
| `test_tachi_parts.py`, `test_threat_model_checks.py`, `test_fixture_374.py`, `generate_large_arch_fixture.py` | Changed to `FIXED_PROMPT`; no literal remains. |
| `test_contract_text_374.py` | Changed; the literal stays as the independent oracle (ruling). |
| `live-threat-model-default.md:63` | Quotes the old claim as evidence (see above). |
| Every other hit | Changed (the six shipped and spec files above, plus the 66 records). |

## Results (scratch clones of `86526732`)

- **f374-offline list (17 modules) with the coverage gate (`coverage-f374.ini`), Python 3.12.11:** 10,643 passed, 1 skipped, 1 failed. The failure is the known deep-JSON case in `test_tachi_parsers.py` (#442, Python 3.12 or later), not a gate item. **Coverage: 98.14% total** (gate 80%; `tachi_parts.py` 99.44%).
- **`tachi_parsers.py` ratchet (`test_tachi_parsers.py` alone):** **85.9%** (floor 44.9%), the same one deep-JSON failure.
- **Python 3.9.6 floor** (`test_tachi_parts.py`, `test_threat_model_checks.py`, `test_contract_text_374.py`, `test_fixture_374.py`): 4,840 passed, 1 skipped.
- **The tachi-pytest.yml gated subset (23 modules in the file):**
  - 17 modules passed: `test_asset_sensitivity_tags`, `test_affected_assets_wiring`, `test_owasp_2026_contract`, `test_install_sh_symlink_preflight`, `test_install_sh_ref_restore`, `test_isolated_profile_contract`, `test_agent_privilege_guard`, `test_gemini_key_env_only`, `test_cvss_category_defaults`, `test_baseline_owasp_rekey`: 795 passed. `test_template_substitute_unit`, `test_init_input_unit`, `test_substitute_shim_canary`, `test_template_config_load_unit`, `test_template_substitute_lint_no_eval`, `test_template_config_load_integration`, `test_template_git_clone_timeout`: 66 passed.
  - **6 modules did not finish:** `test_init_sh_substitution`, `test_init_sh_adversarial`, `test_init_sh_constitution`, `test_init_sh_self_delete`, `test_init_sh_defaults_env` and `test_init_precommit_matrix`. They run `scripts/init.sh`, which was far slower here than in CI (about 10 cases in 1 h 50 min, each `init.sh --precommit` taking minutes), so the run was stopped by hand. None of them touches a file this commit changed (no `init.sh`, no `template-*`, no `defaults.env`). CI's `tachi-pytest.yml` run on the pushed head is their gate.
