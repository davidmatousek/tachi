# Live run R3: the repair, forced by v4.48.9's matching text (T029)

**Verdict: SC-5 is met.** The planner refused the map once, one correction repaired it, the run finished, and each of the 125 returned findings has a
row of its own under a new ID. The correction also renumbered 24 entries that hadn't been refused (see "What the repair did").

## Setup

Claude Code 2.1.358. The release candidate `0e24e3d6` was installed by `scripts/install.sh` in a throwaway project, and then only its matching text was
replaced with v4.48.9's: Phase 3a and the ID map section of `orchestrator.md`, and the match blocks of the orchestration `SKILL.md`,
`baseline-correlation.md` (then byte-identical to v4.48.9's) and `dispatch-record-brief-shared.md`. The splice was widened on purpose to
`orchestrator.md` lines 59, 68, 92, 233, 507, 512, 514, 558 and 571, which contradicted the old match, and to the matching lines of the `SKILL.md`
and the brief page. The scripts, the planner's exit-3 row, the repair text and the write-once exceptions stayed the release candidate's. So did
Phase 0's description of the baseline listing, which names no location key. Baseline: the shipped `agentic-app` sample report. Flags: `--skip-report`.

## Completion (plan section 7, "Every live run")

| Item | Result |
|---|---|
| Run | Finished in one session, with no permission denial |
| `threats.md` | Joined: 213 open findings (127 NEW, 86 carried, none resolved) |
| Run record | Closed with `success` and no warnings; the `threats-md` stage record is `success` too |
| Threat-model check | `pass`, no warnings, with the note `architecture:unchanged` |
| Maps refused | 1 (two `plan --stage threats-md` calls; the second planned) |
| `id:reissued` | None |

## The refusal

The first line read: `TACHI THREATS-MD: the ID map was refused (100 problems).`

| Rule | Problems |
|---|---|
| `not-plain` | 100 |
| every other rule | 0 |

The 100 entries are 48 led by `~`, 33 by `>` and 19 by `=`.

The tool output that the orchestrator read was cut in the middle, so it showed 86 of the 100 problems. All 86 are `not-plain`. The count of 100 is the
first line's, and it equals the number of marked entries in the refused map. The cut did no harm here, because the orchestrator rewrote the whole
map. A repair that edits only the listed entries would have needed a second round. The contract says every problem is listed; the script printed them,
but the session didn't show them all.

## What the repair did

One correction: `idmap.json` and `sections.json` were each written once more, then `plan` was run again and accepted the map. Every list was rewritten
with plain IDs, in the order of the agent's findings, numbered above the baseline's highest number for each prefix.

| Dispatch | Refused entries | `count` | Reply | List before | Repaired list |
|---|---|---|---|---|---|
| dsp-001 | 6 | 10 | 10 | 10 | 10 |
| dsp-002 | 9 | 14 | 14 | 14 | 14 |
| dsp-003 | 11 | 11 | 11 | 11 | 11 |
| dsp-004 | 7 | 11 | 11 | 11 | 11 |
| dsp-005 | 11 | 14 | 14 | 14 | 14 |
| dsp-006 | 9 | 10 | 10 | 10 | 10 |
| dsp-007 | 11 | 11 | 11 | 11 | 11 |
| dsp-008 | 8 | 9 | 9 | 9 | 9 |
| dsp-009 | 0 | 3 | 3 | 3 | 3 |
| dsp-010 | 9 | 10 | 10 | 10 | 10 |
| dsp-011 | 6 | 6 | 6 | 6 | 6 |
| dsp-012 | 7 | 9 | 9 | 9 | 9 |
| dsp-013 | 0 | 0 | 0 | 0 | 0 |
| dsp-014 | 6 | 7 | 7 | 7 | 7 |
| **Total** | **100** | **125** | **125** | **125** | **125** |

| Question | Answer |
|---|---|
| Did the repair cut a list? | No |
| Did a record's `count` differ from its reply? | No |
| Did it reuse a baseline number? | No (no `id:reissued`, and every ID is above the baseline's highest) |
| Did it move a number that this run had already given? | **Yes.** 25 entries of the refused map were already plain; 24 of them got another ID, and their 24 old numbers went to other findings |

The last row departs from the repair text, which gives a new ID to a refused entry, keeps the first holder of an ID, and numbers above every number
that the run has given. No row or SARIF result existed under the old numbers, because the refused plan writes nothing, so no alert changed hands.
The renumbering wasn't forced by a rule.

## Returned findings against their rows

| Item | Result |
|---|---|
| Returned findings | 125 |
| With a row under their own plain ID | 125 |
| Entries that aren't plain, repeated IDs, lists with no complete record | 0 |

As an observation for SC-2b, not a verdict: no row holds its agent's `threat` text word for word.

## SC-5

| Condition | Result |
|---|---|
| At least one entry is refused | Met: 100 |
| Every refused entry is repaired in at most two corrections | Met: one |
| Each repaired list is as long as the agent's reply | Met |
| The run finishes | Met |
| Every returned finding has a row of its own under a new ID | Met |
| No `id:reissued` warning | Met |

## Also seen, outside SC-5

- The run's closing message says that the orchestrator had tried to mark repeats of carried findings as duplicates, and that many NEW findings may
  repeat carried ones.
- The same message says that the baseline listing left out nine carried findings (LLM-5, OI-1 to OI-4, MI-1 to MI-3, AGP-1), and that their rows were
  written from the baseline's text by hand. The listing that the session read indeed lacks the ones sampled (LLM-5, OI-1, MI-1, AGP-1). Whether
  v4.48.9 does the same wasn't checked.
