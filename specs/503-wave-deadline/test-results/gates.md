# Feature 503: Offline Gates and Projections

The runner is Feature 511's `gate.py`, re-homed to this feature's run directory (T001), with the same Python 3.11.13 and 3.9.6 environments, on macOS. Every list runs in a scratch clone of the commit. Its sum over shards is compared with a collect-only count. The machine was shared with the lanes, the reviews and the maintainer's own work, so the wall times say little.

## Pre-state (T001): `adf5f5c4`, 2026-12-31

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13523 | 0 | 1 | 0 | 13524 | 399 s |
| 3.9 floor | 13493 | 0 | 1 | 0 | 13494 | 414 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 1809 s |
| Other workflows (14) | 476 | 0 | 2 | 0 | 478 | 414 s |

Coverage gate: 98.47% in total, rc 0.

Lane B also ran 39 modules that read its files. 21 tests in six modules failed that no CI job runs (PDF byte identity, coverage attestation, line caps of the threat agents). **The same 21 fail on the pre-state**, so they aren't this feature's.
