# Live run R4: no baseline (T030)

**Verdict: SC-3's valid-map half passes.** The map was accepted with no refusal, and each of the 121 returned findings has a row under its own ID.

## Setup

| Item | Value |
|---|---|
| Claude Code | 2.1.358 |
| tachi | Release candidate `0e24e3d6`, installed by `scripts/install.sh` in a scratch project |
| Input | `examples/agentic-app/architecture.md` |
| Baseline | None (first run) |
| Flags | `--skip-report` |
| Sessions | One |

## Completion (plan section 7, "Every live run")

| Item | Result |
|---|---|
| Run | Finished, with no permission denial |
| `threats.md` | Joined |
| Run record | Closed with `success` and no warnings; the `threats-md` stage record is `success` too |
| Threat-model check | `pass`: no error, warnings or notes |
| Maps refused | 0, in one `plan --stage threats-md` call |
| `id:reissued` | None |
| Threat-report and attack trees | Not written (`--skip-report`) |

## Each record's count against the agent's reply and the map

All 14 dispatch records are complete, and the three numbers agree in each.

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 10 | 10 | 10 |
| dsp-002 | tampering | 14 | 14 | 14 |
| dsp-003 | repudiation | 12 | 12 | 12 |
| dsp-004 | info-disclosure | 11 | 11 | 11 |
| dsp-005 | denial-of-service | 13 | 13 | 13 |
| dsp-006 | privilege-escalation | 10 | 10 | 10 |
| dsp-007 | agent-autonomy | 11 | 11 | 11 |
| dsp-008 | tool-abuse | 9 | 9 | 9 |
| dsp-009 | human-trust-exploitation | 3 | 3 | 3 |
| dsp-010 | prompt-injection | 10 | 10 | 10 |
| dsp-011 | data-poisoning | 7 | 7 | 7 |
| dsp-012 | model-theft | 7 | 7 | 7 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 4 | 4 | 4 |
| **Total** | | **121** | **121** | **121** |

## Returned findings against their rows

| Item | Result |
|---|---|
| Returned findings | 121 |
| With a row under their own plain ID | 121 |
| Without one | 0 |
| Entries that aren't plain (`=`, `~`, `>`) | 0 |
| Repeated IDs | 0 |
| Lists that name no complete record | 0 |

`threats.md` has 124 open findings: these 121, and 3 that the run records as added by rule.

## SC-3

| Condition (R4) | Result |
|---|---|
| A valid map without a baseline is accepted, with no refusal | Met |
| Every returned finding has a row of its own | Met |

The refusal of a map that breaks a rule is the other half of SC-3. Tests cover it, not this run.

"Own row" means a row under the ID that the map gives the finding. It doesn't say that the row's text still states the agent's threat.

## Observation for SC-2b (not a verdict)

None of the 121 rows holds its agent's `threat` text word for word. All 121 are shorter than the reply's text: the median row is 43% of its length,
with a range of 25% to 65%. The run's own closing message says that the threat and mitigation wording was shortened in the tables and that the
reference lists were dropped.

The lengths don't show whether a row lost a detail or stopped stating its threat. That needs a reading. SC-2b is read on R1 (T032), not on this run.

## Repeated on the stacked tip (2026-12-28, Feature 511's L3)

The same input on `64a92821`, which holds Feature 511's link step too. **R4's conditions are met again:** the map was accepted in one call with no refusal, all 14 records' `count` equal the reply and the map (128 findings), and every returned finding has a row of its own. No `id:reissued`, and the run closed with `success` and no warning. The full record is [Feature 511's `live-L3.md`](../../511-link-repeated-findings/test-results/live-L3.md).
