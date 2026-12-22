# V2 cut set (T003a)

**A record only.** The maintainer answered T005a on 2026-12-22: keep the full scope (FR-1 to FR-25), with neither V1 nor V2. Nothing below is cut.

V2 would have moved FR-17 to FR-20 (layers, patterns and `AGP-` findings) to their own issue. Figures are `tasks.md`'s plan-basis effort-days, unless marked as an estimate.

## What would leave

| Task | Effort (d) | Under V2 |
|---|---|---|
| T055, T056, T057 | 0.25 + 0.55 + 0.25 | Leave whole: the references, the layer readers and the pattern tests |
| T043 | 0.40 | Leaves, except the tests of `route` over every OWASP token |
| T044 | 0.60 | Leaves, except `route`, `ROUTE_NAMES` and `TOKEN_ROUTES` |
| T058 | 0.30 | Leaves in part. The three `phase1/` pins stay, with a writer for the two files that US5 reads |
| T059a | 0.25 | Leaves in part. The reference form for UPDATED and Section 4c items stays, and so does the removal of `lifecycle` from `sections/2` |
| T059 | 0.50 | Leaves, except the §8 Finding Lifecycle table and the Section 8 guard |
| T060 | 0.43 | Leaves, except the zone `trust_level` prose and the pins for the forms that stay |
| **Total** | **3.53** | |

## What US5 keeps

- **T063 (`reassess-plan`)** needs `route`'s closed data, `ROUTE_NAMES` and `TOKEN_ROUTES`, to give each candidate its agent. It also reads `phase1/layers.json` and `phase1/agp.json` (pr2 §5).
- **T065 (the joiner's proof)** needs both files as pinned inputs, and checks the `AGP-` sets against `agp.json` (pr2 §7a).
- **Both reads need a writer.** A reduced `tachi-stage.py layers` would write the orchestrator's own layers to `layers.json`, and an `agp.json` with every carried `AGP-` finding in `kept` and nothing in `new` or `resolved`.
- **The module would still have shipped,** holding only the routing. T045 wires it, and T049 and the watch check route names against it. So the line in `tasks.md` that T043 and T044 "don't start" under V2 is too broad: their routing part would have gone ahead.

## What V2 would have saved

**Duration on PR 2's critical path (W0′ to W2′): none.**

| Wave | Longest chain | Chain (d) | Under V2 |
|---|---|---|---|
| W0′ | T048 0.05 + T049 0.40 + T048a 0.10 | 0.55 | 0.55 |
| W1′ | T061 0.40 + T062 0.35 + T063 0.54 + T071a 0.10 | 1.39 | 1.39 |
| W2′ | T065 0.60 + T066 0.32 + T087 0.10 + T071 0.15 | 1.17 | 1.17 |
| **Sum** | | **3.11** | **3.11** |

- No task of the cut set is on these chains. T058 (0.30) runs beside T061 (0.40), which T062 waits for anyway. D2's chain (T055 to T057, 1.05) and D1's (T049b, T059a and T059, 1.00) are both shorter than D4's 1.29.
- T049, T063 and T065 would each lose a small part, such as T063's wait for T056's checkpoint. `tasks.md` doesn't price those parts, so they are not counted.
- The windows stay at 0.51 + 1.28 + 1.08 = 2.87 days, and the projection stays at 8.6 days against TW-0's 7.5.
- The feasibility check's "about 1.0 day" for V2 predates the re-sequencing, which moved this work off the critical path.

**Effort: about 2.8 effort-days** of the plan's 24.96, or 11%.
- 1.05 is certain: T055, T056 and T057.
- The other six tasks hold 2.48. The parts that stay are about 0.75 (the architect's estimate, since `tasks.md` doesn't split them): T043 0.05, T044 0.10, and 0.15 each for T058, T059a, T059 and T060.
- 3.53 − 0.75 = 2.78. The upper limit for these nine tasks is 3.53.

V2 would also have dropped SC-5, SC-6 and L5's layer record. L5 runs beside L6, so that saves no duration either.
