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

## Integrated tree (T016): `331fb74e`, 2026-12-31

One commit holds all lanes. Every file equals its lane's version, except `test_contract_text_374.py`, which lanes A and B both edited in different sections. The module lists were derived again from the branch's workflow: `test_wave_wait.py` joined the `f374-offline` and 3.9 lists, and nothing else changed. `.claude/agents/tachi/orchestrator.md` went from 91,812 to 93,368 bytes, and to about 94 KB with the reviews' fixes.

| List | Passed | Failed | Skipped | Errors | Collected | Wall time |
|---|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13763 | 0 | 1 | 0 | 13764 | 300 s |
| 3.9 floor | 13733 | 0 | 1 | 0 | 13734 | 276 s |
| `tachi-pytest.yml` gated (23) | 878 | 0 | 1 | 0 | 879 | 1118 s |
| Other workflows (14) | 476 | 0 | 2 | 0 | 478 | 293 s |

Coverage gate: 98.47% in total, rc 0. `tachi-stage.py` 99.77%, `tachi_parts.py` 99.56%.

**FR-8's search.** 362 live files were searched for the old wait's phrases. Two places were left and are fixed: Feature 488's status line on the system design page, which named #503 with no fix, and the "Tests" line of `module-signatures.md`. What remains is right as it stands: Phase 5's and the batch stages' own wait, and older text in ADR-050 and the earlier contracts with a dated note beside it.

**Deviation from the order.** The three reviews started when the lists started, not after the changed modules had passed. The lists found nothing.

## After the reviews (T020): `18e57f86` and `d884b076`, 2026-12-31

The architect asked for changes (1 high, 3 medium, 5 low) and approved in round 2. The code review (2 medium, 9 low) and the security review (4 low) approved. All findings are closed, except two by decision: CR-8 is accepted as it is, and CR-9 is read from T021's log. The worded fixes went in on one branch by G, not lane by lane.

| Run | Commit | Result |
|---|---|---|
| `f374-offline` | `18e57f86` | 13770 passed, 1 skipped, 13771 collected, coverage gate rc 0 |
| 3.9 floor | `18e57f86` | 13740 passed, 1 skipped, 13741 collected |
| Other workflows | `18e57f86` | 475 passed, 2 skipped, 1 error of 478: an image test of `test_extract_report_data.py` that timed out under load. The module alone, on `d884b076`: 56 passed |
| The gated modules that read a changed file | `18e57f86` | 411 passed |
| `test_init_sh_substitution.py` (the mirror) | `d884b076` | 2 passed |
| Both contract-text modules and `test_reference_paths.py` | `d884b076` | 708 passed, 1 skipped |

`d884b076` changes one row of the system design page, its mirror and one test. The whole matrix runs on it in T021.

**Mutations.** 14 edits that the first tests let through (3 of the code, 11 of the texts) now fail.

## Projection (TW-515)

W0 to W2 took about 65 minutes of elapsed time, against 110 planned. Spent with the plan stage: 115 of 426 minutes, 0.27 eng-days. Remaining by plan: 215 minutes. **In all about 0.77 eng-days, limit 1.6. TW-515 doesn't fire.** TW-CI: read in T021.

## CI run 1 (T021): `1808511d`, 2026-12-31

All five workflows passed: install fidelity, pytest, MAESTRO coverage, permissions and gitleaks. `f374-macos` ran 906 tests with none skipped, so the clock's test with two real processes also ran under macOS's own Python 3.9 (CR-9 closed). TW-CI doesn't fire. Every live run used this commit.

## Fix wave (T028), 2026-12-31

The rulings name no repair of a script, an agent, a command, a test or the workflow, so no live run is repeated. What changed: the guide and the release notes, on Manual mode ([manual-mode.md](manual-mode.md)) and on a `claude -p` run that hangs. The four modules that read the guide or the texts beside it (`agent_privilege_guard`, `isolated_profile_contract`, both contract-text modules): 1014 passed, 1 skipped, 1015 collected.

**Deviations.** Security raised SEC-1 to HIGH in round 3, after the first push: the advice for Manual mode was wrong, and no planned run would have shown it. It was closed in round 4. The guide's fix went in through G, not lane C.

## Projections (TW-515)

| After | Spent (minutes, of 426 for one eng-day) | In all, by plan | Limit |
|---|---|---|---|
| W2 | 115, 0.27 eng-days | 0.77 | 1.6 |
| W3 | 175, 0.41 | 0.63 | 1.6 |

TW-515 doesn't fire. The last projection is in `ready.md`.
