# Feature 502: offline gates

Runner: `gate.py` re-homed from Feature 488's tools to this feature's run directory (T001), Python 3.11.13 and 3.9.6 environments made with `uv` (pytest, pytest-timeout, pyyaml, pytest-cov, as the workflows install). Each list runs in its own scratch clone, all four side by side, `GATE_SLOTS=6`. Module lists derived from the workflows on the branch and unchanged from Feature 488's: `f374-offline` 26 modules, the 3.9 floor 25, `tachi-pytest.yml`'s gated list 23, the other workflows' list 14.

## Pre-state (T001): branch tip `f8519a4d`, 2026-12-27

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 12975 | 0 | 1 | 0 | 12976 | 696 s |
| 3.9 floor | 12945 | 0 | 1 | 0 | 12946 | 708 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 898 s |
| Other workflows (14) | 476 | 0 | 2 | 0 | 478 | 693 s |

Coverage gate (`coverage-f374.ini`): 98.37% in total, rc 0. Per script: `tachi-stage.py` 99.62%, `tachi_parts.py` 99.42%, `check-threat-model.py` 96.54%, `join-threats-md.py` 99.01%, `assemble-report.py` 99.61%.

Every selected test ran once: each list's sum over shards equals its collect-only count. No image test of `test_extract_report_data.py` timed out.

## FR-3, the SARIF hash is unchanged (T009)

`generate-threats-sarif.py` of v4.48.9 (a scratch clone at the tag) and of this branch (lane A's tree, with T009) on `examples/agentic-app/threats.md` of v4.48.9, both exit 0:

| Generator | SHA-256 of `threats.sarif` |
|---|---|
| v4.48.9 | `743a9ed55c3dcdc6289ea251f6d7b84ebe7fa424823e360b6313d35f1e501f3c` |
| This branch | `743a9ed55c3dcdc6289ea251f6d7b84ebe7fa424823e360b6313d35f1e501f3c` |

All 12 `examples/**/threats.md` files of the tag give byte-identical pairs. The goldens of `test_threats_sarif.py` have no diff from v4.48.9, and the module passes on 3.11 and 3.9.

## Integrated tree (T022): `932b3f9b`, 2026-12-27

The lanes were taken in with T003 first, each lane's commits as they were; every file that a lane owns equals that lane's version. The tree was committed before the gates ran.

Eleven touched modules (`tachi_parts`, `tachi_stage`, `reassessment_pass`, `threat_model_checks`, `threats_md_join`, `report_assembly`, `contract_text_374`, `contract_text_488`, `fixture_374`, `runtime_floor_374`, `write_confinement`): 8382 passed, 0 failed, 1 skipped, 8383 collected. FR-2's search test and the drift tests between lanes pass here.

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13115 | 0 | 1 | 0 | 13116 | 689 s |
| 3.9 floor | 13085 | 0 | 1 | 0 | 13086 | 685 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 913 s |
| Other workflows (14) | 474 | 0 | 2 | 2 | 478 | 305 s |

Coverage gate: 98.40% in total, rc 0. `tachi-stage.py` 99.68%, `tachi_parts.py` 99.52%, `check-threat-model.py` 96.51%, `join-threats-md.py` 99.01%, `assemble-report.py` 99.61%.

The two errors were the image tests of `test_extract_report_data.py` (`test_existing_image_flags_unchanged`, funnel and MAESTRO heat map): attack-path rendering timed out under load. The module alone: 56 passed, 0 failed.

## After the review fixes (T026a): `0e24e3d6`, 2026-12-27

The fixes to SR-1, SR-2, CP-1 to CP-5 and CR-1 to CR-7, each made in the lane that owns the file and read by the reviewer who raised it (all RESOLVED; the architect's checkpoint is APPROVED after them).

| Run | Passed | Failed | Skipped | Collected |
|---|---|---|---|---|
| The eleven touched modules | 8394 | 0 | 1 | 8395 |
| `f374-offline` (3.11, with coverage) | 13127 | 0 | 1 | 13128 |

Coverage gate: 98.39% in total, rc 0. `tachi-stage.py` 99.68%, `tachi_parts.py` 99.52%, `check-threat-model.py` 96.38%.

## The branch's last code commit (T035): `ec2d1c75`, 2026-12-27

CI on `ec2d1c75`: install fidelity (the `f374-offline` and 3.9 jobs), maestro coverage, mmdc preflight, permissions-verify and gitleaks passed. `tachi pytest` (the init.sh suite on Ubuntu and macOS) then passed too, so every workflow is green on this commit. While it ran, with GitHub Actions minutes short, its list was also run locally on the same commit as a fallback: `tachi-pytest.yml`'s gated list (23 modules), 878 passed, 0 failed, 1 skipped, 879 collected, the same as the pre-state. On the previous push, `f0319570`, every workflow passed, `tachi pytest` included.
