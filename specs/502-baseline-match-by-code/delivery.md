# Delivery Document: Feature 502 — No New Finding Is Filed Under an Old One

**Delivery Date**: 2026-12-28 (merged and released); closed 2026-12-29
**Branch**: `502-baseline-match-by-code`
**PR**: #512 → `a910ef60`, released in v4.48.10 (release PR #514 → `8f7c9f53`)

This feature waited, finished and unmerged, for Feature 511, so that one release holds both. What the two share (final gates, live runs L1 to L3, documentation, retrospective) is in [Feature 511's delivery document](../511-link-repeated-findings/delivery.md).

---

## What Was Delivered

- **Every returned finding is listed** (US-1), as its own row, under its own new ID. tachi no longer drops a finding because it judges that another one covers it. On v4.48.9, five baseline runs dropped 260 of 644 returned findings.
- **Code enforces it** (US-1). An ID map that files or merges a finding is refused before `threats.md` is written. The orchestrator may repair it twice, and then the run fails. The finished file is checked again.
- **NEW has an honest definition** (US-2): "Findings discovered in this run. Some may repeat findings carried from the baseline". When the architecture file hasn't changed, the run's closing note says so.
- **The similarity step is withdrawn.** The best score of 644 findings was 0.56, against a threshold of 0.80, so it caused none of the drops. This closes #475.
- **The release notes state the cost** (US-3): longer reports, and more code-scanning alerts, after each baseline run.

---

## How to See & Test

1. Run `/tachi.threat-model` on a copy of `examples/agentic-app`, with its shipped `sample-report/threats.md` as the baseline, on v4.48.10.
2. In the run's `.tachi-build/records/`, add up the `count` of the Phase 2 dispatch records (`dsp-*.json`). Confirm that it equals the number of NEW findings in `threats.md`.
3. Confirm that each NEW ID is above the baseline's highest ID for its prefix, and that every carried finding keeps its ID.
4. Offline (in a scratch clone): the module list is in [`quickstart.md`](quickstart.md).

---

## Delivery Metrics

| Metric | Value |
|--------|-------|
| Estimated Duration | 1.5 eng-days at the define stage (floor 1.0, ceiling 3.0), and 1.65 at the tasks stage |
| Actual Duration | 2 calendar days (2026-12-27 to 2026-12-28), with the wait for Feature 511. No attention figure was recorded |
| Variance | On target by the calendar |

**Surprise log**: none reported.

**Lesson** (Process improvement, KB Entry 30): reproduce a defect before you script its rule. The issue asked for code to apply the written matching rule, and the reproduction showed that the rule itself dropped findings.

**New ideas**: none. The follow-ups are #515, #516 and #517.

---

## Test Evidence

| What | Result |
|---|---|
| Gates at `0e24e3d6` | `f374-offline` 13,127 passed, 0 failed, 1 skipped; coverage 98.39% |
| CI | Every workflow green on `ec2d1c75`, the last code commit |
| Live runs | R1 to R4 pass, and Feature 511's L1 to L3 repeat R1, R2 and R4 on both features' code |
| Blind reading (SC-2b) | R1: no loss in 128 rows. L1: no row states another threat, and 76 of 120 left out a detail that could change the fix (#515) |
| E2E gate | Didn't run: the stack pack has no test contract (lint exit 5), which doesn't block delivery |
| Maintainer | Confirmed the live report and the release notes on 2026-12-28 |

Records: [`test-results/`](test-results/). Key files: `reproduction.md`, `gates.md`, `rulings.md`, `live-R1.md` to `live-R4.md`.

---

## Cleanup

- [x] PR merged and released
- [x] All tasks complete (39/39)
- [x] ADR-018's and ADR-050's amendments Accepted, with the merge commit
- [x] Issues #502 and #475 closed

**Feature 502 is now officially CLOSED.**
