# Live run R1: the reproduction's input, with the report (T028)

**Verdict: R1 passes, and SC-1 and SC-2a are met.** No refusal was needed, and each of the 128 returned findings has a row of its own under a new ID.
SC-2b is read separately (T032) and isn't judged here.

## Setup

| Item | Value |
|---|---|
| Claude Code | 2.1.358 |
| tachi | Release candidate `0e24e3d6`, installed by `scripts/install.sh` in a scratch project |
| Input | `examples/agentic-app` |
| Baseline | Its shipped sample report |
| Flags | None (with the report and the attack trees) |
| Sessions | One |

## Completion (plan section 7, "Every live run")

| Item | Result |
|---|---|
| Run | Finished with its report, with no permission denial |
| `threats.md` | Joined: 216 open findings (130 NEW, 86 carried, none resolved) |
| Report | `threat-report.md` and 171 attack trees written |
| Run record | Closed with `success` and no warnings; the `threats-md`, `trees` and `report` stage records are `success` |
| Threat-model check | `pass`, no warnings, with the note `architecture:unchanged` |
| Maps refused | 0, in one `plan --stage threats-md` call |
| `id:reissued` | None |

## Each record's count against the agent's reply and the map

All 14 dispatch records are complete, and the three numbers agree in each.

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 11 | 11 | 11 |
| dsp-002 | tampering | 12 | 12 | 12 |
| dsp-003 | repudiation | 11 | 11 | 11 |
| dsp-004 | info-disclosure | 14 | 14 | 14 |
| dsp-005 | denial-of-service | 13 | 13 | 13 |
| dsp-006 | privilege-escalation | 8 | 8 | 8 |
| dsp-007 | agent-autonomy | 13 | 13 | 13 |
| dsp-008 | tool-abuse | 13 | 13 | 13 |
| dsp-009 | human-trust-exploitation | 3 | 3 | 3 |
| dsp-010 | prompt-injection | 9 | 9 | 9 |
| dsp-011 | data-poisoning | 8 | 8 | 8 |
| dsp-012 | model-theft | 7 | 7 | 7 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 6 | 6 | 6 |
| **Total** | | **128** | **128** | **128** |

## Returned findings against their rows

| Item | Result |
|---|---|
| Returned findings | 128 |
| With a row under their own plain ID | 128 |
| Without one | 0 |
| Entries that aren't plain, repeated IDs, lists with no complete record | 0 |
| Entries that are a carried ID (of 86), or an ID written anywhere in the baseline | 0 |

The 130 NEW findings are these 128 and 2 that the run records as added by rule.

## SC-1 and SC-2a

| Criterion | Result |
|---|---|
| SC-1: new findings filed under or merged into a carried ID (target 0), the number of refused maps recorded, no `id:reissued` in this run | **Met:** 0 filed or merged, 0 maps refused, no warning. R2 and R3 are also read for the warning |
| SC-2a: returned findings with no row of their own (target 0), each `count` compared with the agent's reply | **Met:** 0 of 128; all 14 counts equal their replies |

## The note

The run's closing message shows it, under "Notes":

> The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from a fresh
> reading, and many may repeat carried findings.

The check's record holds it under the code `architecture:unchanged`.

## The definition of NEW

Both files print the contract's sentence (section 7) word for word, in the same row:

| File | What it prints |
|---|---|
| `threats.md` | `NEW`, 130, "Findings discovered in this run. Some may repeat findings carried from the baseline" |
| `threat-report.md` | `NEW`, 130, "Findings discovered in this run. Some may repeat findings carried from the baseline" |

## Repeated on the stacked tip (2026-12-28, Feature 511's L1)

The same input and baseline on `64a92821`, which holds Feature 511's link step too. **R1's conditions are met again:** the run finished with its report, the map was accepted in one call with no refusal, all 14 records' `count` equal the reply and the map (120 findings), and every returned finding has a row of its own under a new ID. No `id:reissued`, no warning. The note is shown, and both reports print the new definition of NEW. SC-2b was read again, because no row kept its agent's words this time: 0 of 120 rows state another threat, and 76 lost a detail ([`reading-rows-L1.md`](../../511-link-repeated-findings/test-results/reading-rows-L1.md)). The full record is [Feature 511's `live-L1.md`](../../511-link-repeated-findings/test-results/live-L1.md).
