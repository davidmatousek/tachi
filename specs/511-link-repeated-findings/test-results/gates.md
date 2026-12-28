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
