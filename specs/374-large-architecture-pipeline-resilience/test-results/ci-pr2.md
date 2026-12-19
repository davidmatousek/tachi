# T127: re-merge, D16 coverage and the E3 ratchet (PR 2)

**Date:** 2026-12-19, wave W4′, lane X (devops). **Branch:** `374-pipeline-resilience-track-o` (draft PR #425). **Commit read:** `d7a4ee2a`.

**Result:** pass. The re-merge is clean and at parity. D16's gate reads 98.14% against 80. The ratchet reads 85.9% against 44.9, with no missed line in PR 2's new parser functions. No run failed, and no new skip appeared. Nothing was pushed.

Every run used a scratch clone (`git clone --shared`, detached at `d7a4ee2a`), never the worktree or the main checkout (H1, H6). The clone stayed clean.

## Re-merge and parity

The orchestrator did the merge. This lane recorded it and re-ran the check.

| Item | Result |
|---|---|
| `origin/main` | Moved from `47a4f95` to `38398ae` (#467, an AOD-kit template update, 134 files) |
| Merge | `d7a4ee2a`, a plain merge. Parents are `19251a07` and `38398ae`. No marker, no conflict |
| `origin/main` is an ancestor of HEAD | Yes |
| Conflict markers in `scripts`, `specs`, `docs`, `.github` | None |
| Paths: `git diff --name-only 47a4f95 19251a07` against `git diff --name-only origin/main d7a4ee2a` | The same 384 paths |
| `--numstat` added and deleted lines, per path | Equal for all 384 paths |
| Paths that differ between `19251a07` and `d7a4ee2a` | 0, so all 384 are byte-identical |
| Worktree `git status` | Clean at the start of this lane |

All list comparisons ran in Python, because zsh doesn't word-split (KB 18). The merge changed none of PR 2's own paths. Its only effect is that #467's files now sit in the branch's base, so GitHub's diff against `origin/main` is still PR 2's alone.

## Coverage (D16) and the ratchet (E3)

**Interpreter:** Python 3.11.13, the CI job's version. The 3.12-only deep-JSON failure in `test_tachi_parsers.py` didn't come up, because 3.12 wasn't run.

**Command:** the `f374-offline` job's gate step, copied from the workflow: `--cov --cov-config=tests/scripts/coverage-f374.ini --cov-report=term-missing`, then its 16 modules, plus `test_sarif_common_affected_assets.py`.

**Gate:** TOTAL 9,173 statements, 171 missed, **98.14%**. The floor is 80%, and the gate reported "Required test coverage of 80.0% reached". The entry total was 96.37%, over the 6 modules W1 to W3 had wired.

| Gated script | Stmts | Miss | Cover | Missed lines |
|---|---|---|---|---|
| `assemble-report.py` (PR 2) | 775 | 2 | 99.74% | 44-45 |
| `attack-chains.py` (PR 2) | 568 | 2 | 99.65% | 98-99 |
| `check-threat-model.py` (PR 2) | 586 | 26 | 95.56% | 47-48, 245-247, 249-250, 292-293, 316, 340, 378-379, 412, 429, 450, 555, 571-572, 583, 636-637, 650-651, 667, 731 |
| `generate-threats-sarif.py` (PR 2) | 163 | 3 | 98.16% | 41-42, 205 |
| `join-threats-md.py` (PR 2) | 242 | 2 | 99.17% | 50-51 |
| `render-compensating-controls.py` | 1021 | 59 | 94.22% | 59 lines, listed in the gate's output |
| `render-risk-scores.py` | 952 | 51 | 94.64% | 51 lines, listed in the gate's output |
| `sarif_common.py` | 639 | 15 | 97.65% | 103-117 |
| `tachi-stage.py` | 1236 | 0 | 100.00% | none |
| `tachi_parts.py` | 1968 | 11 | 99.44% | 699, 701-702, 1032, 1139, 1812, 1814, 1826, 2004, 2053, 2853 |
| `tachi_scoring.py` | 180 | 0 | 100.00% | none |
| `tachi_scoring_rules.py` | 843 | 0 | 100.00% | none |

- **PR 2's five gated modules** are the first five rows. The lowest is `check-threat-model.py` at 95.56%. Each is far above 80%, so no module has a shortfall and no owning lane has anything to close (D1).
- **Lines 41-51 and 98-99** in four of the five are the same shape, a short block near the top of each script. The one I opened (`generate-threats-sarif.py` 41-42) is the Python 3.9 floor guard, which no supported interpreter reaches.

**The ratchet (E3):** `python3 -m pytest --cov=scripts --cov-report= tests/scripts/test_tachi_parsers.py`, then `coverage report --include=scripts/tachi_parsers.py --precision=1 --show-missing --fail-under=44.9`.

| | Result |
|---|---|
| Tests | 1,161 passed (733 at the entry) |
| `tachi_parsers.py` | 1,581 statements, 223 missed, **85.9%** against the floor of 44.9. The entry read 83.6% |
| Exit | 0 |

**PR 2's new parser functions.** `git diff -U0 38398ae d7a4ee2a -- scripts/tachi_parsers.py` adds 214 lines, 77 of them statements. I matched them against the coverage data by line. **Missed lines among them: none.**

| Function | Lines | Added statements | Missed |
|---|---|---|---|
| `_fence_roles` | 285-306 | 6 | 0 |
| `_unfenced_lines` | 309-314 | 2 | 0 |
| `detect_artifacts` (edit) | 873-948 | 3 | 0 |
| `parse_attack_chains` (edit) | 2983-3069 | 1 | 0 |
| `parse_chain_outcome` | 3186-3244 | 20 | 0 |
| `read_chain_outcome` | 3252-3262 | 6 | 0 |
| `chain_outcome_text` | 3265-3275 | 4 | 0 |
| `attack_tree_source` | 3288-3343 | 28 | 0 |

The 223 missed lines are all legacy code, outside PR 2's added lines. The ranges are 405-1040, 1086, 1304-1357, 2405-2547, 2656, 2732, 2770, 2815, 3004, 3134-3141 and 3394-3482. The floor ratchet needs no action.

## Local suite totals

These are the other jobs, each with the workflow's own module list and command, in a scratch clone. The entry column is `w2-entry-pr2.md`'s "Totals at the entry commit". A job's total rose because PR 2's W2′ and W3′ tests landed after the entry. No node that passed at the entry fails now, as far as the totals show.

| Job | Interpreter | Now | Entry | Reading |
|---|---|---|---|---|
| f374-offline, with D16's gate | 3.11.13 | 10,636 passed, 1 skipped (157 s) | 6,014 passed, 20 skipped | Up 4,622. Skips fell from 20 to 1, none new. The one skip is `test_contract_text_374.py:1841`, "the legacy rule map is retired with the old generators" |
| The `tachi_parsers.py` ratchet | 3.11.13 | 1,161 passed, 85.9% | 733 passed, 83.6% | Up |
| f374-py39-floor (no coverage) | 3.9.6 | 10,606 passed, 1 skipped (126 s) | 5,984 passed, 20 skipped | Up 4,622. Same single skip |
| extraction-fidelity | 3.11.13 | 1,455 passed | 1,064 for the three jobs together | See the note below |
| extraction-fidelity | 3.9.6 | 1,455 passed | 1,063 passed, 1 skipped | Same |
| report-posture (`TACHI_REQUIRE_TYPST=1`, Typst on PATH) | 3.11.13 and 3.9.6 | 134 passed on both | in the 1,064 | Same |
| manifest-completeness | 3.11.13 / 3.9.6 | 17 passed / 16 passed, 1 skipped | in the 1,064 | The skip is 3.9 only and is the entry's skip |
| f374-macos (`test_sarif_identity.py`, run on macOS) | 3.11.13 | 735 passed | not recorded | Passes. It also passed on 3.9.6 |

- **The 3.11 offline total gap.** 3.11 and 3.9 both ran 4,622 more than at the entry. The two interpreters differ by 30 tests, which is `test_sarif_common_affected_assets.py` (30 tests collected, and only offline runs it).
- **Note on the extraction row.** The entry gave one figure for extraction-fidelity, report-posture and manifest-completeness together: 1,064. The three now sum to 1,455 + 134 + 17 = 1,606 on 3.11. `test_tachi_parsers.py` is in the first and also in the offline job, so the sum counts it twice. The comparison is of totals only, with no gate dropping.
- **Not run:** the full `tests/scripts` and `tests/schemas` census. It covers the 34 failures and errors that sit outside every gated job (`w2-entry-pr2.md`). Nothing here read it.
- **Not run:** a run on a fresh CI runner. A local result can differ from CI's, so the push's CI is the gate that counts.

## Push and TW-CI

W4′ pushed once: `05d87d08..d6770d00`. The push holds the re-merge (`d7a4ee2a`), the lane records, the architect's W4′ rulings (`cc5fe49e`), the fix pass (`cf0eacf2`, S1P-A118 to S1P-A121, S1P-A124, S1P-A134) with its record, and the task marks. The fix pass's own scratch-clone run at `cf0eacf2`: f374-offline 10,642 passed, 1 skipped, 1 failed (the known deep-JSON case, which fails on Python 3.12 only); gated coverage 98.14%; the ratchet 85.9% (`w4-fixes-pr2.md`).

**CI at `d6770d00`:** green, 14 of 14 checks in 7 workflows, all bound to the head SHA:
- tachi install fidelity: f374-offline (with the coverage gate and the ratchet), f374-py39-floor, f374-macos, extraction-fidelity, manifest-completeness and report-posture;
- tachi pytest: the init.sh suite on ubuntu-latest and macos-latest;
- gitleaks (the app check and the full-repo scan), tachi maestro coverage, tachi catalog-drift, tachi permissions-verify, and tachi mmdc preflight.

**TW-CI:** does not fire. No gated job is red, so there are no two consecutive red pushes, and T071 does not run. Both f374 legs are green against the entry's totals: no node that passed at the entry fails, and no gate total dropped.
