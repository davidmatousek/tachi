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

## W4′ re-projection (2026-12-19)

**Session S2′,** at `0aa98b13` (W4′'s push `d6770d00`, CI green, 14 of 14). T128 is running. The team-lead re-projected per TL-T6, at W4′'s end.

### Result: the plan basis passes the bound, so T123 fires

| Check | Value | Fires? |
|---|---|---|
| PR 2 on the plan's basis, above T0 + 15.0 | **T0 + 15.10** (15.07 before the window rounds) | **Yes: 0.10 over** |
| PR 2 on the measured basis, above T0 + 15.0 | **about T0 + 7.2** | No: a margin of about 7.8 |
| Any lane more than 50% over its budget | T124 about 38 min against 0.4 d; the fix pass about 7 min against 0.12 | No |
| TW-CI | green at `d6770d00`, 14 of 14 | not fired |

### The actuals

- T127's re-merge of `origin/main` (`38398ae`, #467) ran first, with no conflicts, so T124's conditional re-run (0.1) didn't fire. It was never in the central, so nothing is released.
- T124, T125, T126 and T127's coverage half ran in parallel. T124 was the longest, at about 38 min of agent time.
- The architect's rulings S1P-A118 to S1P-A139 (`.aod/results/architect-374-w4-rulings.md`) set 6 items to fix now. Their fix pass (`cf0eacf2`) is unpriced: the architect estimates about 0.12 d, and it ran in about 7 min.
- The 8 follow-ups (F-1 to F-5) are T136's to file, beside W6′'s chain, so they add no W4′ to W6′ chain work.
- **Worked time:** one session of about 4 h of wall clock, about 4.5 h with T128 and this record. On this record's convention (8 h per eng-day, the larger reading), W4′ is about **0.55 eng-days**. The idle gap from 2026-12-04 to 2026-12-19 (about 15 calendar days) is excluded, as at W3′ (PRD §11).

### Re-projection

| Basis | W4′ | Remaining: W5′ / W6′ / coordination | PR 2 |
|---|---|---|---|
| Plan's (W3′ ends at T0 + 11.25) | chain T124 0.4 → the fix pass 0.12 → T127's residual 0.15 = 0.67, tail T128 0.15; window max(0.67 × 1.25, 0.82) = 0.84, so **0.85** (was 0.7) | 2.1 / 0.75 / 0.15 | **T0 + 15.10** (was 14.95) |
| Measured (gap excluded) | actual 0.55, ending at about T0 + 4.2 | 2.1 / 0.75 / 0.15, unscaled | **about T0 + 7.2** (was 7.35) |

- **The overrun is the fix pass alone.** Unbuffered, W4′ is 0.82 and PR 2 is T0 + 15.07, still above the bound.
- **T123 adds nothing to W4′:** it runs beside T128 (0.1 against 0.15).
- **Measured rate, a reading:** W4′ ran at about 0.8 (0.55 against 0.7), the first wave near plan pace. That is under 1.0, so TW-ESC's convention leaves the remaining windows unscaled.
- **Still conditional:** T161 (+0.1), a longer second W5′ session (+0.15) and S1P-A34's re-amend (+0.05). All three give about T0 + 15.4 on the plan basis and about T0 + 7.5 on the measured basis.
- **The calendar reading (INFORM only):** W4′ ends at about T0 + 27.6 by the calendar, and PR 2 at about T0 + 30.6 with the remaining windows unscaled. That isn't the bound's unit, so it routes nothing.

### To the PM (T123): which basis governs the bound for W4′ to W6′

The bound is frozen at T0 + 15.0, and any re-projection above it goes to the PM. The plan basis is above it, so T123 rules (`.aod/results/product-manager-374-pr2-bound.md`), before T129 starts, since the plan basis's remedies land in W5′ or W6′.

**The team-lead's recommendation: the measured basis governs the bound for W4′ to W6′, and the plan basis stays as a recorded reading.**
1. The PRD (§11) states the bound in worked eng-days from branch to merge. The measured basis counts those. The plan basis still starts W2′ at T0 + 7.0, which PR 1's merge at T0 + 2.74 made counterfactual.
2. The PM already ruled this convention for PR 1 (TW-ESC, T062).
3. The 0.10 overrun is an estimate (0.12 d) for work that took 7 minutes. Scope and risk are unchanged.
4. On the measured basis the margin is about 7.8 d, and every open conditional fits inside it.

- **S1P-PM9's fallback (b) shouldn't be the default here.** v1.6 made (b) the default for an overrun caused by the Phase 2 bound's own price. This overrun is W4′'s fix pass, and the watch's price is unchanged (T160, about +0.05). (a) should stand, with TW-W and TW-D deciding (b) at T133 on their own evidence.
- **If the PM keeps the plan basis,** PR 2 needs one of two rulings now: raise the bound to at least T0 + 15.1 (T0 + 15.4 to cover the open conditionals), or cut work from W5′ or W6′.
