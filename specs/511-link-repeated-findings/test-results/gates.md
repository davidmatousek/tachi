# Feature 511: offline gates

Runner: Feature 502's `gate.py`, re-homed to this feature's run directory (T001), with the same Python 3.11.13 and 3.9.6 environments. Two changes for speed, neither to what runs: shards are sized from measured times, and the light lists go first in the shared pool of six processes while the `init.sh` list keeps to two. Each list's sum over shards is still compared with its collect-only count. The first three lists ended after about 4 minutes, where Feature 502's took 5 to 12.

## Pre-state (T001): `fcac88e0`, 2026-12-28

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13127 | 0 | 1 | 0 | 13128 | 242 s |
| 3.9 floor | 13097 | 0 | 1 | 0 | 13098 | 254 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 1198 s |
| Other workflows (14) | 475 | 0 | 2 | 1 | 478 | 244 s |

Coverage gate (`coverage-f374.ini`): 98.39% in total, rc 0. Per script: `tachi-stage.py` 99.68%, `tachi_parts.py` 99.52%, `check-threat-model.py` 96.38%, `generate-threats-sarif.py` 98.16%, `join-threats-md.py` 99.01%, `assemble-report.py` 99.61%.

The one error is an image test of `test_extract_report_data.py` (`test_existing_image_flags_unchanged`, funnel), which timed out under load, as in Feature 502's gates. The module alone: 56 passed, 0 failed.

## Integrated tree (T023): `fa667114`, 2026-12-28

Every file that a lane owns equals that lane's version. The tree was committed before the gates ran. The module lists were derived again from the branch's workflow: both new modules are in the `f374-offline` and 3.9 lists, and nothing else changed.

Eighteen touched modules (`links_change_nothing`, `repeat_links`, `report_assembly`, `threats_sarif`, `sarif_identity`, `threat_model_checks`, `fixture_374`, `runtime_floor_374`, `contract_text_374`, `contract_text_488`, `reference_paths`, `tachi_parts`, `tachi_stage`, `threats_md_join`, `reassessment_pass`, `write_confinement`, `install_manifest_completeness`, `agent_privilege_guard`): 9963 passed, 0 failed, 1 skipped, 9964 collected, in 63 s.

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13491 | 1 | 1 | 0 | 13493 | 396 s |
| 3.9 floor | 13462 | 0 | 1 | 0 | 13463 | 394 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 1171 s |
| Other workflows (14) | 476 | 0 | 2 | 0 | 478 | 381 s |

Coverage gate: 98.45% in total, rc 0. `tachi-stage.py` 99.71%, `tachi_parts.py` 99.55%, `check-threat-model.py` 96.53%, `generate-threats-sarif.py` 98.24%, `join-threats-md.py` 99.01%.

The one failure is a clock limit: `test_tachi_parsers.py::test_a_hostile_file_at_the_cap_is_read_in_one_linear_pass` took 5.96 s against its 5 s, while the reviews and lanes shared the machine. This feature doesn't touch the parser or its test. Alone it takes 0.8 to 2.9 s, and the whole module passes: 1220 passed, 0 failed.

**US1's independent test, once with the real scripts** (Python 3.9.6, each a process of its own): `link-plan`, an invalid reply, `link-check` (exit 3), the retry, `link-check --final`, `link-apply`, a second `link-apply` (`unchanged`), the threat-model check (no link event) and the SARIF, on the fixture runs `forms` and `report`. 9 NEW findings, 5 linked and 4 without a link; removing the links gives the original bytes; `may-repeat` stands on exactly the five. The threat report's part is in `test_report_assembly.py`.

## After the review fixes (T028): `16078dbd` and `4f892d5c`, 2026-12-28

The three reviews found nothing HIGH. Fixed, each in the lane that owns the file and closed by the reviewer who raised it: AR-41 to AR-46 and AR-48, CR-1 to CR-9, SR-1, SR-2 and SR-6. SR-3 and SR-5 were there before this feature, and SR-4 fails safe; all three are accepted. No measured text and no input byte changed (the architect compared the inputs of three saved runs), so TW-RESCORE doesn't fire.

| List, at `16078dbd` | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13521 | 0 | 1 | 0 | 13522 | 316 s |
| 3.9 floor | 13491 | 0 | 1 | 0 | 13492 | 311 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 927 s |
| Other workflows (14) | 474 | 0 | 2 | 2 | 478 | 319 s |

The two errors are image tests of `test_extract_report_data.py` that timed out under load. The module alone: 56 passed, 0 failed.

`4f892d5c` (CR-9) changes the threat-model check by one condition. Its four modules (`threat_model_checks`, `links_change_nothing`, `fixture_374`, `runtime_floor_374`): 656 passed, 0 failed, on 3.11 and on 3.9. On the commit that was pushed, twelve more modules that read a changed file, `tachi-pytest.yml`'s light ones among them: all passed. The `init.sh` modules read no file that changed since the integrated tree's green run.

**T024:** pushed once as `c8746fac` (CI run 1 of 3). The live runs L1 and L3 install `64a92821`. What was pushed after it is records only.

**CI run 1** on `c8746fac`: install fidelity (the `f374-offline` and 3.9 jobs), maestro coverage, mmdc preflight and permissions-verify passed, and so did `tachi pytest` on Ubuntu and macOS. All five workflows are green. gitleaks runs only on a PR into `main`, so it comes with T037; it passed locally on every commit.

## The fix wave (T035): `4c20a012`, 2026-12-28

One change, after live run L2: Step 3 of the command prints the split line and makes no verdict of a link. One pin, seen to fail first. The code reviewer read the diff: APPROVED, and the pin failed on each of 6 edits that they tried.

| Run | Passed | Failed | Skipped | Collected | Wall time |
|---|---|---|---|---|---|
| The modules that read the command file, and three more (3.11) | 1168 | 0 | 1 | 1169 | 23 s |
| `f374-offline` (3.11, with coverage) | 13523 | 0 | 1 | 13524 | 187 s |
| 3.9 floor | 13493 | 0 | 1 | 13494 | 187 s |

Coverage gate: 98.46% in total, rc 0. The other two lists don't read what changed, apart from `test_install_manifest_completeness.py` and `test_write_confinement.py`, which are in the first row.

**CI run 2** on `b9c10b4a`, which holds this change: all five workflows are green, `tachi pytest` on Ubuntu and macOS included. Later commits change records only. Run 3 is T037's.

## `main` taken in (T037): `4e090034`, 2026-12-28

#512 is merged as `a910ef60`. The tree of `main` equals #512's tested head `ec2d1c75`, which this branch already held, so `main` was taken in with `-s ours`, and the tree didn't change. Since CI run 2, only records differ.

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13523 | 0 | 1 | 0 | 13524 | 235 s |
| 3.9 floor | 13493 | 0 | 1 | 0 | 13494 | 227 s |
| Other workflows (14) | 476 | 0 | 2 | 0 | 478 | 256 s |

| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 774 s |

**CI run 3** on `8299751c`: all six workflows are green, gitleaks included.

## Merged and released, 2026-12-28

| Step | Commit |
|---|---|
| #512, `fix(502)` | `a910ef60` |
| #513, `fix(511)`, with the tree of the CI-green head | `80d55d7d` |
| #514, v4.48.10, tagged and marked Latest | `8f7c9f53` |

The release holds the notes in full with version B, word for word as the maintainer confirmed them. Every workflow is green on the release commit, and a fresh install from the tag works. #364, #468, #469 and #503 are still open.

## Projection (TW-PROJ)

| End of | Date | Spent plus remaining |
|---|---|---|
| W0 | 2026-12-28 | 0.70 eng-days |
| W1 | 2026-12-28 | 0.63: 60 minutes of plan stage and about 35 of build are spent, and the plan's 175 for W2 to W5 remain. Below 3.0, so the hold's rule doesn't fire |
| W2 | 2026-12-28 | 0.61: 60 minutes of plan stage and 60 of build are spent, and the plan's 140 for W3 to W5 remain |
| W3 | 2026-12-28 | 0.58: 60 minutes of plan stage and 96 of build are spent, and 90 for W4 and W5 remain |
| W4 | 2026-12-28 | 0.49: 60 minutes of plan stage and about 148 of build are spent, with CI run 2. What is left of W5 is the maintainer's two confirmations |
