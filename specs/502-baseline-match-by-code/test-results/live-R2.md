# Live run R2: a second generation over R1's report (T031)

**Verdict: SC-4 is met.** On the second generation no new finding was filed under or merged into a carried ID, and each of the 126 returned findings
has a row of its own. The run closed with one warning, `section6:mismatch`, which this feature's change didn't cause.

## Setup

| Item | Value |
|---|---|
| Claude Code | 2.1.358 |
| tachi | Release candidate `0e24e3d6` |
| Input | `examples/agentic-app`, architecture unchanged |
| Baseline | R1's `threats.md` and architecture file |
| Flags | `--skip-report` |
| Sessions | One |

## Completion (plan section 7, "Every live run")

| Item | Result |
|---|---|
| Run | Finished, with no permission denial |
| `threats.md` | Joined: 342 open findings (126 NEW, 216 carried, none resolved) |
| Run record | Closed with `success-with-warnings`; the `threats-md` stage record is `success` |
| Threat-model check | `warn`: one `section6:mismatch`, and the note `architecture:unchanged` |
| Maps refused | 0, in one `plan --stage threats-md` call |
| `id:reissued` | None |

## Each record's count against the agent's reply and the map

| Dispatch | Agent | `count` | Reply | Map list |
|---|---|---|---|---|
| dsp-001 | spoofing | 11 | 11 | 11 |
| dsp-002 | tampering | 14 | 14 | 14 |
| dsp-003 | repudiation | 11 | 11 | 11 |
| dsp-004 | info-disclosure | 13 | 13 | 13 |
| dsp-005 | denial-of-service | 15 | 15 | 15 |
| dsp-006 | privilege-escalation | 8 | 8 | 8 |
| dsp-007 | agent-autonomy | 11 | 11 | 11 |
| dsp-008 | tool-abuse | 9 | 9 | 9 |
| dsp-009 | human-trust-exploitation | 4 | 4 | 4 |
| dsp-010 | prompt-injection | 11 | 11 | 11 |
| dsp-011 | data-poisoning | 6 | 6 | 6 |
| dsp-012 | model-theft | 7 | 7 | 7 |
| dsp-013 | output-integrity | 0 | 0 | 0 |
| dsp-014 | misinformation | 6 | 6 | 6 |
| **Total** | | **126** | **126** | **126** |

## Returned findings against their rows

| Item | Result |
|---|---|
| Returned findings | 126 |
| With a row under their own plain ID | 126 |
| Without one | 0 |
| Entries that aren't plain, repeated IDs, lists with no complete record | 0 |
| Entries that are a carried ID (of 216), or an ID written anywhere in the baseline | 0 |

## SC-4

| Condition (SC-1 and SC-2a on a second generation; the growth recorded) | Result |
|---|---|
| New findings filed under or merged into a carried ID (target 0), no `id:reissued` | **Met:** 0, no warning; 0 maps refused |
| Returned findings with no row of their own (target 0), each `count` against the reply | **Met:** 0 of 126; all 14 counts equal their replies |
| The growth in findings is recorded | **Met:** below |

## The note

The run's closing message shows it under "Notes", with the code `architecture:unchanged`:

> The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from a fresh
> reading, and many may repeat carried findings.

## Growth

| | Shipped sample | R1 (over the sample) | R2 (over R1) |
|---|---|---|---|
| Open findings | 86 | 216 | 342 |
| NEW | not comparable | 130 | 126 |
| UNCHANGED | not comparable | 86 | 216 |
| SARIF results | no SARIF file | 216 | 342 |

| Severity, raw (deduplicated) | Shipped sample | R1 | R2 |
|---|---|---|---|
| Critical | 51 | 93 (45) | 144 (65) |
| High | 27 | 78 (28) | 123 (42) |
| Medium | 6 | 43 (27) | 73 (47) |
| Low | 2 | 2 (1) | 2 (1) |
| Total | 86 | 216 (101) | 342 (155) |

The sample's raw figures are read from its finding rows. Its own risk table says 88 (61, 23, 4, 0), which doesn't match its 86 findings, and it was
grouped differently, so it has no comparable deduplicated figure.

**For the release notes' `{R2 growth}`:** `open findings grew from 216 to 342 (126 NEW), SARIF results from 216 to 342, and the deduplicated total from 101 to 155`

The sentence then reads: "On a second run over the first run's report, open findings grew from 216 to 342 (126 NEW), SARIF results from 216 to 342,
and the deduplicated total from 101 to 155."

This is one run of one example. It counts findings, not how many of the 126 repeat carried ones. The run's closing message gives one such pair
(S-21, new, and S-10, carried: missing user authentication at the Guardrails entry point).

## The `section6:mismatch` warning

**What it compares.** The check recomputes Section 6's risk table and layer table from the finding rows and the correlation groups, and compares each
cell. Here: `Risk Summary, Total, row: the cell says '(missing)' and the reference set gives '155'`.

**Cause.** The orchestrator wrote five rows for the risk-level table (Critical to Note) and left out the `Total` row, which the template has. It had
declared five rows in the section manifest, and R1, R3 and R4 each declared six. The other cells agree. Its closing message also says that it rounded
Low up to 0.7% so that the column sums to 100%; the check accepts that.

**This feature's change didn't cause it.** The check's comparison (`section_6_mismatches` and the helpers that it reads) is the same before and after
the feature. The feature's changes to `orchestrator.md` don't touch the Section 6 instruction or the table's row in the part format, and the joiner's
only change is the definition of NEW.

**Define-stage run C (v4.48.9's text)** had the same warning code for a different cell: High's percentage, `19.5%` against `19.6%`, a rounding
made to reach 100%. So the warning itself predates the feature; the missing row is not something that run showed.

## Repeated on the stacked tip (2026-12-28, Feature 511's L2)

L1's report as the baseline, on `64a92821`, which holds Feature 511's link step too. **R2's conditions are met again:** the map was accepted in one call with no refusal, all 14 records' `count` equal the reply and the map (129 findings), and every returned finding has a row of its own under a new ID. No `id:reissued`, no warning. The report grew from 208 to 337 open findings. The full record is [Feature 511's `live-L2.md`](../../511-link-repeated-findings/test-results/live-L2.md).
