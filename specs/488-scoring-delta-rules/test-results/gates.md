# Gates and trip-wires (Feature 488)

One row per gate or trip-wire, recorded when it is evaluated.

| Gate | Task | Date | Outcome | Evidence |
|---|---|---|---|---|
| TW-0 | T005a | 2026-12-22 | Fired (8.6 days against 7.5). The maintainer kept full scope: no V1, no V2; V3 stays the build-time valve | tasks.md; `v2-cut-set.md` is the record of what V2 would have cut |
| TW-ADR, PR 1 | T005 | 2026-12-22 | **Passed.** ADR-018's and ADR-050's PR 1 amendments and F-374's contract amendment are Accepted. The maintainer confirmed M-1 on 2026-12-21 | T003, T004 |
| Contract gaps, PR 1 | T003, T004 | 2026-12-22 | **Settled before W1.** Writing the amendments showed 17 open items in `contracts/pr1-scoring.md`. The architect ruled on each and wrote the rulings, with every signature, into the contract | The contract's "W0 rulings" and section 0 |
| L0 before any rubric text | T002 | 2026-12-22 | **Passed.** Two runs on v4.48.7, recorded before any rubric text existed on any branch | `live-L0-control.md` |
