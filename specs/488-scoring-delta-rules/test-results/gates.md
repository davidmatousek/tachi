# Gates and trip-wires (Feature 488)

One row per gate or trip-wire, recorded when it is evaluated.

| Gate | Task | Date | Outcome | Evidence |
|---|---|---|---|---|
| TW-0 | T005a | 2026-12-22 | Fired (8.6 days against 7.5). The maintainer kept full scope: no V1, no V2; V3 stays the build-time valve | tasks.md; `v2-cut-set.md` is the record of what V2 would have cut |
| TW-ADR, PR 1 | T005 | 2026-12-22 | **Passed.** ADR-018's and ADR-050's PR 1 amendments and F-374's contract amendment are Accepted. The maintainer confirmed M-1 on 2026-12-21 | T003, T004 |
| Contract gaps, PR 1 | T003, T004 | 2026-12-22 | **Settled before W1.** Writing the amendments showed 17 open items in `contracts/pr1-scoring.md`. The architect ruled on each and wrote the rulings, with every signature, into the contract | The contract's "W0 rulings" and section 0 |
| L0 before any rubric text | T002 | 2026-12-22 | **Passed.** Two runs on v4.48.7, recorded before any rubric text existed on any branch | `live-L0-control.md` |
| G-0, W1 integrated | T030 | 2026-12-22 | **Passed.** W1's lanes went in as one commit, `eb0d0657`, pushed once. CI is green on every job at the first attempt | Totals below |
| TW-CI | T030 | 2026-12-22 | Not fired: no red push | CI runs 51192681464, 51192681471, 51192681458, 51192682271 and 51192681456 |

## G-0 totals at `eb0d0657`

| Suite | Local scratch clone (macOS) | CI |
|---|---|---|
| F-374 list, 3.11 | 11,451 passed, 0 failed, 1 skipped; coverage 98.19% | 11,447 passed, 5 skipped; coverage 98.19% |
| F-374 list, 3.9 | 11,421 passed, 0 failed, 1 skipped | 11,417 passed, 5 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped | macOS: 878 passed, 1 skipped. Ubuntu: 874 passed, 5 skipped |
| `test_sarif_identity.py` on macOS | in the F-374 list | 735 passed |
| Parser coverage ratchet | 86.0% (floor 44.9%) | passed |

- **Against the pre-state** (`prestate.md`): no new failure and no new skip. The F-374 list gained three modules. CI's four extra skips need a case-insensitive volume; they skip on `main` too, and the macOS job runs them.
- **Local runs were sharded.** Each run compared the tests it ran with pytest's own collected count, and they were equal.

## Deviations in this session

- **Two modules had no lane.** `test_sarif_identity.py` and `test_runtime_floor_374.py` were given to lane T, because FR-8's `flows-missing` warning moved them. A Data Flows table in the shared synthetic input settled both.
- **`scripts/tachi_parsers.py` changed in lane S4** for the ruling on peers known only from a legacy SARIF reference (contract section 7).
- **T002 ran with `--skip-report`,** which leaves out only what runs after `threats.md` is final. L5 has to do the same.
- **The main session ran the T001 suites and the T002 live runs** and did T029's edit, in place of `devops` and `tester`.
- **T029 has no entry for ADR-018,** because no test reads it.
