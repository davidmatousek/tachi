# PR 2's bound at W3′'s end: gate G2′ (T122)

**Date:** 2026-12-04, session S1′'s continuation. **W3′'s pushed tip:** `05d87d0`, with CI green, 13 of 13 checks in 7 workflows (TW-CI, below). **The team-lead's re-projection** was invoked per TL-T6.

## Result: the bound holds, so T123 doesn't fire

| Check (T122) | Value | Fires? |
|---|---|---|
| PR 2 on the plan's basis, above the bound (T0 + 15.0) | **T0 + 14.95** (14.85 if the added work isn't buffered) | No: a margin of 0.05 |
| PR 2 on the measured basis, above the bound | **about T0 + 7.35** | No: a margin of about 7.65 |
| Any lane more than 50% over its budget | the highest ratio is T's, at about 0.05× | No |
| TW-N3 | **ARMED** | — |
| TW-CI (T098) | green at `05d87d0`: 13 of 13 checks in 7 workflows | not fired |

## The actuals

- **W2′ closed** at T0 + 3.54 (2026-11-25 12:58, T114's record), on `tw-esc.md`'s convention: elapsed days from T0 (2026-11-22, 00:00 local) to a commit's timestamp.
- **W3′ ran on 2026-12-04.** The lane worktrees were created at 08:38, and W3′ was pushed at 09:08: about 0.5 hours of wall clock, or about 0.6 with the entry rulings and T122's tail.
- **The lanes' agent wall times:** OC (T095, T096) 14.4 min; O3 (T097, T101, T119) 16.4 min; O2 (T112, T118) 13.4 min; T (T113) 11.3 min; P′ (T120, T121) 10.4 min; X 10.5 min (T102 and T098's docs 3.3, T098's wiring 7.2); the architect's entry rulings 5.6 min and close rulings 7.0 min. That is about 1.6 agent-hours against 4.29 planned eng-days.
- **Tasks.** All 13 of W3′'s tasks are checked. T098 closed on TW-CI, and T122 with this record.

### The idle gap

Nothing ran between 2026-11-25 12:58 and 2026-12-04 08:38, about 8.8 calendar days. **The gap is excluded.** The plan's windows are in eng-days, and the PRD (§11) defines an eng-day as an attention-day measured from branch to merge, and says that gaps between sessions push the dates out without adding effort (tasks.md says the same under M6b). So W3′ counts as its worked time only: 0.6 hours is 0.03 elapsed days, or 0.08 eng-days at 8 hours each. The record takes the larger, 0.1 with T122's tail, which puts W3′'s close at **T0 + 3.65** on the measured basis.

For the record, the calendar reading, which counts the gap, puts W3′'s close at T0 + 12.4 and PR 2 at T0 + 16.1 with the remaining windows unscaled. That isn't the bound's unit, so it routes nothing (INFORM 1, below).

## Work W3′ added beyond the plan

No contingency fired in W3′. The unplanned work, all serial on W3′'s tail:
- **FX1,** the entry rulings S1P-A104, S1P-A106 and S1P-A107: the architect's estimate about 0.12 d, 2.6 min of wall clock.
- **FX2,** the close rulings S1P-A113, S1P-A115 and S1P-A116 with three follow-ups: about 0.15 d, 2.7 min.
- **The orchestrator's fixes:** the `--skip-report` paragraph, and a renderer stub so the chain tests run without `mmdc` in extraction-fidelity. Priced at about 0.05 together.

That is about 0.32 d on W3′'s pacing chain.

## Re-projection

| Basis | W3′ | Remaining: W4′ / W5′ / W6′ / coordination | PR 2 |
|---|---|---|---|
| Plan's (v1.6: start T0 + 7.0) | the chain 0.99 + 0.32 = 1.31, window max(1.31 × 1.25, 1.31 + 0.2) = **1.65** (v1.6: 1.25) | 0.7 / 2.1 / 0.75 / 0.15 | **T0 + 14.95** (v1.6: 14.55) |
| Measured (TW-ESC's convention, gap excluded) | actual, closing at T0 + 3.65 | 0.7 / 2.1 / 0.75 / 0.15, unscaled | **about T0 + 7.35** (v1.6: about 9.4) |

- **T111's fallback is retired.** T111 ran in W2′, so the 14.85 and 15.1 fallback branches no longer apply.
- **Measured rate, a reading and not a projection.** W3′ ran at about 0.08 eng-days per window-day (0.1 against 1.25). At PR 1's 0.21, the remaining 3.7 window-days are under one worked day.

## Contingencies to date

| Item | Fired? | Where |
|---|---|---|
| O-α (T105) | No | T086, `tw-adr-pr2.md` |
| O-β (T107) | **Yes** | T089; done in W2′ |
| O-γ (T110) | **Yes** | T089; done in W2′ |
| RR3 | base work | T109, T112 |
| TW-HL's fallback | No | `w2-entry-pr2.md` |
| T111's fallback | No | T111 ran in W2′ |
| T123 | No, at T089 or T122 | here |
| Any W3′ contingency | No | — |

Two of three contingencies have fired, both priced into v1.5's and v1.6's centrals. Still conditional: T124's re-run (W4′), T161 (W5′), the second W5′ session's re-run, and S1P-A34's re-amend.

## TW-N3

**ARMED.** N3's fix hasn't merged: `origin/main` is still `47a4f95`. The W3′ lanes it affected are **O2** and **T**. Their held edits are recorded privately.

## The gate evidence and TW-CI

- **The pre-push gate,** in a scratch clone (H1, H6):
  - f374-offline: 10,627 passed, with coverage at 98.11% (the gate is 80%);
  - the `tachi_parsers.py` ratchet is 85.9%, against its floor of 44.9;
  - extraction-fidelity without `mmdc`: 1,448 passed;
  - manifest, confinement and guard: 303 passed.
- **One failure** is a deep-JSON case in `test_tachi_parsers.py` that fails only on Python 3.12. It already failed at W2′'s tip, and CI runs 3.11 and 3.9, so it isn't a regression or a gate item. It needs a follow-up issue if none exists.
- **TW-CI is green** at `05d87d0`: 13 of 13 checks in 7 workflows, `tachi pytest`'s two operating systems included. It didn't fire. T098 is done.

## For the PM's awareness (INFORM, no escalation)

1. **The calendar reading.** Counting the 8.8-day gap, PR 2's calendar date is past T0 + 15.0 (about T0 + 16.1, unscaled). The bound is in eng-days and excludes gaps, so this routes nothing. It does mean any calendar commitment made from T0 + X dates has slipped by the gap.
2. **The plan basis's margin is 0.05.** T161 (+0.1) or a longer second W5′ session (+0.15) alone takes the plan basis above T0 + 15.0, and S1P-A34's re-amend (+0.05) brings it to the bound. Under the bound's rule (any re-projection above it goes to the PM), the gate that prices either one routes it to the PM. The measured basis keeps about 7.65 d of margin. The PM may want to rule, at that point or before, which basis governs the bound for W4′ to W6′.

## For the handoff (T122)

- W4′ (session S2′) waits on nothing outside PR 2, once TW-CI is green.
- Carry INFORM 2 into the next gates' checklist: price T124's re-run, T161 and the W5′ re-run against the plan basis's 0.05 margin.
