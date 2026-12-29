---
prd:
  number: 502
  topic: baseline-match-by-code
  created: 2026-12-27
  status: Delivered
  approved: 2026-12-27   # all three Triad roles APPROVED_WITH_CONCERNS; the maintainer confirmed M-1 to M-4 the same day
  delivered: 2026-12-28
  pr: 512
  merge_commit: a910ef60
  release: 4.48.10        # patch, shared with #511; release PR #514, published
  type: feature
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "Three rounds and one confirmation. Severity MEDIUM: the wrong matches reproduce, and no threat was missing from a report. M-1 to M-4 endorsed; the maintainer confirmed them on 2026-12-27, after this sign-off. The merge and the release wait for NG-2's follow-up, and both come before a clean re-run that uses a baseline. #475 closes by withdrawal, #503 is out."
  architect_signoff:
    agent: architect
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "v1.0 CHANGES_REQUESTED (14 findings: harm overstated, 172 not 165, merges left open, no run on a changed architecture). v1.1 approved with 5 wording findings, folded in. FR-4's rules hold on all six runs' files. M-1 to M-4 supported."
  techlead_signoff:
    agent: team-lead
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "Planning 1.5 / floor 1.0 / ceiling 3.0 eng-days, one PR, unchanged for v1.1. The hold works only if the merge waits, because the README installs from main. No veto."
source:
  idea_id: 502        # equals prd.number (GitHub Issue #502)
  story_id: null
bundle:
  lead: 502
  members: [475]
  coordinate: [511, 503, 469, 364, 396]
  release: "one fix(502) patch PR; merges and releases together with #511, NG-2's repeats follow-up (M-3, OQ-6)"
---

# PRD-502 — No New Finding Is Filed Under an Old One

**Status**: Delivered 2026-12-28 in one `fix(502):` patch PR, [#512](https://github.com/davidmatousek/tachi/pull/512), squash-merged as `a910ef60` and released with #511 as v4.48.10 (release PR [#514](https://github.com/davidmatousek/tachi/pull/514)). 39/39 tasks. #475 closes by withdrawal: the similarity step is gone, and #511 takes over its purpose. Claims are those of the [v4.48.10 release notes](https://github.com/davidmatousek/tachi/releases/tag/v4.48.10). Shipped as known limitations, and disclosed: the report's rows shorten the agents' text, and 76 of one live run's 120 new rows left out a detail that could change the fix (#515, high priority); repeats build up, with 216 and then 342 open findings over two baseline runs in a row on `agentic-app`. Follow-ups #515–#519. Retrospective: `specs/502-baseline-match-by-code/delivery.md`.

Approved (v1.3, 2026-12-27). The PM, the Architect and the Team-Lead each approved it with concerns, which are folded in, and the maintainer confirmed M-1 to M-4. Lead issue: [#502](https://github.com/davidmatousek/tachi/issues/502). Folds in [#475](https://github.com/davidmatousek/tachi/issues/475). One `fix(502):` patch PR.

> Pointers are to `main` at `3fb2b1b6` (v4.48.9). The evidence is in [`reproduction.md`](../../../specs/502-baseline-match-by-code/test-results/reproduction.md). v1.1 folds in the PM, Architect and Team-Lead reviews of v1.0, and corrects v1.0's claim that threats were missing from the reports. v1.2 folds in their second reviews.

## 1. Problem

A security lead re-runs tachi after a change and reads the NEW findings to see what to deal with. On a run with a baseline, tachi can take a new finding, decide that it's an old one, and keep only the old text. What the new finding said is dropped, and nothing in the report says so.

### Terms

| Term | Meaning |
|---|---|
| Baseline, carried finding | An earlier run's report, and a finding copied forward from it under its old ID |
| NEW | A finding of this run that isn't carried. It isn't always a new risk |
| Phase 2, Phase 3a | The step where agents look for threats without seeing old findings, and the step that then compares the results with the baseline |
| Filed under an old ID | The new finding's text is dropped, and only the old finding is reported |
| ID map | The run's own record of what became of each finding that the agents returned |
| High-water mark | The highest number already used in each ID series, so that no ID is used twice |
| The join | The step where code assembles `threats.md` from its parts |
| Clean re-run | The full baseline run on a large architecture that ends the current series of fixes |

### Evidence

Five baseline runs of v4.48.9 on tachi's own `agentic-app` example. AI readers that saw only the texts judged the dropped findings. In B1 to C they compared each one with the old finding that it was filed under, and then compared the 79 that weren't the same with the whole report. In D1 and D2 they compared all 88 with the whole report.

| Run | Architecture | Findings returned | Filed or merged into an old one | Of those, lost something that would change the fix | Threats missing from the report |
|---|---|---|---|---|---|
| B1 | Unchanged | 130 | 24 | 4 | 0 |
| B2 | Unchanged, same input as B1 | 124 | 81 | 17 | 0 |
| C | Unchanged | 123 | 67 | 2 | 0 |
| D1 | Changed: new capabilities on four components | 137 | 39 | 0 | 0 |
| D2 | Changed, same input as D1 | 130 | 49 | 2 | 0 |
| **All** | | **644** | **260** | **25** | **0** |

- **Four in ten new findings were filed under old ones,** and their text was dropped with no trace in the report. Of the 165 in B1 to C that were compared with the finding they were filed under, 86 state the same threat, 47 partly the same and 32 a different one.
- **Other findings covered nearly all of the loss.** No threat was missing altogether. At least 25 findings lost the attack path, the weakness or the affected component. For example, C's report covers forged log entries through prompts, and leaves out forging them through an external API's response.
- **That is luck, not design.** Nothing checks that a dropped finding is covered.
- **It isn't stable.** The same input gave 24 in one run and 81 in the next. Five earlier runs on a large test architecture gave none.

**Limits.** One example, whose agents overlap, so other findings often cover a loss. A system with less overlap could lose more. B1 stopped before `threats.md` was written, so it was checked against the findings that it would have listed. B2's 7 merged findings were compared only with their targets: 5 state the same threat, and 2 lost a detail. The 25 leaves those 2 out.

**Severity: MEDIUM.** The wrong matches reproduce on real text. But #502 ties HIGH to new threats disappearing from the report, and in five runs none did.

### Both the rule and the model are at fault

#502 assumed that the model strayed from a sound rule. The rule isn't sound.

- **The rule.** Two findings match when their **location keys** are equal. The key is a hash of the finding's ID and its component. A new finding's ID is only its agent's own counter, which starts at 1 in every run. So this run's third agentic finding on a component "matches" the last run's third one on that component, whatever either says. In every run but B2, every match follows this rule.
- **The model.** In B2 it also matched 46 findings whose keys differ, and merged 7 more into old findings. Only 5 of B2's 74 matches joined different threats, against 8 of 24 in B1 and 19 of 67 in C, but B2 lost the most detail: it matched more findings that only partly agreed, and left fewer NEW ones to cover the loss. So a match by meaning can suggest a link to a reader, and it isn't good enough to remove a finding.

Code that applied the rule as written would match up to 34, 43 and 74 findings in B1, B2 and C. **Moving this rule into code would make the defect permanent.**

### The similarity step can't replace it

| What was measured | Result |
|---|---|
| New findings that score above 0.80 against any old one, in the five runs | 0 of 644. The best is 0.56 |
| The same, between two older independent reports of the example | 0 of 37. The best is 0.52 |
| In B1, the median score of findings that repeat an old one, against findings with no old equivalent | 0.36 against 0.33 |

No threshold separates a repeat from a new threat. A high score isn't proof either: two sentences that differ only in "reads" and "deletes" audit records score 0.89, and they are different threats.

## 2. Solution

**Every finding that an agent returns is reported as its own row, under its own ID.** None is filed under a finding from the last run, and none is merged into another. Shipped code refuses a run's ID map that does either, while the text can still be recovered.

### Points confirmed by the maintainer (2026-12-27)

The maintainer opened this work with the scope "code (not the model) decides the match: an identical location key or similarity above 0.80, otherwise NEW, with a test", and asked define to settle it with the PM and the Architect and to record the result. **This PRD departs from both halves of that rule, because the evidence contradicts them.** Code still decides, and a finding that matches nothing is still NEW. The PM and the Architect both ruled for the column "Written here", and the maintainer confirmed all four points on 2026-12-27. The alternatives are kept as a record.

| ID | Written here | What users see | Alternative |
|---|---|---|---|
| M-1 | The location key is no reason to match | No finding is dropped because it happens to share a number and a component with an old one | Script the rule as written: it would drop findings on every baseline run, whatever they say. Changes FR-1 to FR-6 |
| M-2 | A similarity above 0.80 is no reason to match either, and the step is withdrawn | Nothing changes: it matched 0 of 644. #475 closes without the script that it asks for | Script it as a note that removes nothing: about a fifth of a day, for a note that wouldn't have appeared in any measured run. Or fold on it: a one-word difference could drop a threat. Changes FR-7 |
| M-3 | Every finding is listed, repeats included, and **the merge and the release wait for the follow-up that links repeats** (NG-2) | **This is the price, and it is large.** Over the five runs the patch would list 260 more findings. At least 25 of them restore something that changes the fix. Most of the rest repeat what the report already says. In the two runs on a changed architecture, it is 2 of 88. In run C, on an unchanged architecture, all 123 findings would be NEW beside the 127 old ones, where 56 are today, and at least 83 of them repeat an old one. Each extra finding also opens a new code-scanning alert, even if the old one was dismissed, has no owner, gets a new due date, is scored, and raises the raw severity counts. If the follow-up counts as a feature, the release also waits for #364 | (a) Merge and release this patch alone: the loss ends sooner, and users get the repeats without links. (b) Leave matching as it is until the follow-up is ready, and add only a note that counts the dropped findings: fewer repeats, and findings still dropped. (a) changes only the timing. (b) replaces FR-1 to FR-6 with the note. Whatever is chosen, a clean re-run without a baseline avoids the fault and needs neither PR, at the cost of its comparison with the last run |
| M-4 | A finding is no longer merged into another NEW one, in any run | A few more rows. Findings merged into another NEW one: 3 of 377 in B1 to C, 0 of 267 in D1 and D2, none of 124 in the run without a baseline, and at most 10 of 602 in five earlier runs on a large test architecture | Allow merges, and check them by reading. Code can't tell a true merge from a match that moved. Changes FR-1 and FR-4 |

## 3. User Stories

**US-1 (P1). Nothing new is dropped.** When I re-run tachi against a baseline, I want every finding of that run listed, so that I can act on it.

- Given a new finding with the same component and number as a carried one, when the run completes, then both are in `threats.md`, and the new one is NEW under an ID that the baseline never used.
- Given an ID map that files or merges a finding, when the run plans the parts of `threats.md`, then code refuses the map and names the entry, and the run repairs it or fails.

**US-2 (P2). I know what NEW means.** When I read a baseline run, I want the report to say that a NEW finding may repeat an old one, so that I don't read each one as new risk.

- Given any baseline run, when I open `threats.md`, then the definition of NEW says so.
- Given an unchanged architecture file, when the run ends, then a note says that no NEW finding comes from a change to it.

**US-3 (P2). I know what changed.** When I upgrade, I want the release notes to say why a baseline run can list more NEW findings.

## 4. Functional Requirements

### Matching

- **FR-1.** Every finding of a `complete` record, a coverage-gap finding included, is a row of its own. Phase 3 files none under a carried ID and merges none into another finding, in both modes. In a baseline run each one is NEW, with the next ID above the baseline's high-water mark.
- **FR-2.** Every text that teaches the old match is corrected: `orchestrator.md` (Phase 3a, the ID map), `baseline-correlation.md`, `tachi-orchestration/SKILL.md` and `dispatch-record-brief-shared.md`. The `=`, `~` and `>` entries leave the templates.
- **FR-3.** `baseline-index` no longer prints the location key, which would have no reader left. `threats.sarif`'s hash is a different value and doesn't change.

### Enforcement

- **FR-4.** On every run, with or without a baseline, `tachi-stage.py plan --stage threats-md` checks the ID map before any part of `threats.md` is written:
  1. every entry is a plain ID: no `=`, `~` or `>`;
  2. the map has one list for each `complete` record, as long as that record's `count`, and names no ID twice;
  3. no ID in the map is one of the baseline's open findings (the keys of `checked.json`'s outcomes, because `baseline-index` can leave rows out). Without a baseline there is nothing to compare;
  4. the manifest's `open` list is exactly the map's IDs, the carried findings that `checked.json` doesn't resolve, and `agp.json`'s new ones.
- **FR-5.** A map that breaks a rule, or is missing or invalid, is refused with exit 3, and no plan is written. Stdout is one JSON object that lists every problem: its rule and value, and its dispatch and position when it has them. A missing or invalid map is one problem of its own. The orchestrator repairs each by its rule:
  - **an entry that isn't a plain ID, a repeated ID or a carried ID:** give the finding its own next unused ID, and add its row. For a repeated ID, the first finding keeps it;
  - **a missing or extra list, or a list of the wrong length:** write the list again from the agent's reply, with one ID for each finding;
  - **an ID that is only in the map or only in `open`:** correct the file that is wrong;
  - **a missing or invalid map:** write it again.

  A repair never uses `=`, `~` or `>`, and never leaves a finding out. The orchestrator then updates Sections 4a to 7, rewrites `idmap.json` and `sections.json`, and plans again. These two files are exceptions to the write-once rule, for this case only. After a third refusal it replies with the failure, and the command ends the run with `check-failed`.
- **FR-6.** `check-threat-model.py` applies the same rules after the join, and fails the run. By then the text is gone, so a warning would be wrong.

### The similarity step (#475)

- **FR-7.** The similarity step is withdrawn: the algorithm in `SKILL.md`, its line in the delta summary and its known limitation. #475 closes with the evidence in section 1, and NG-2's follow-up takes over its purpose.

### What users are told

- **FR-8.** The definition of NEW that Section 8 of `threats.md` and the threat report print becomes "Findings discovered in this run. Some may repeat findings carried from the baseline", in both scripts, both templates and `schemas/finding.yaml`.
- **FR-9.** When the run has a NEW finding and `reassess/plan.json` says that the architecture file is unchanged, `check-threat-model.py` adds one note: "The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. They come from a fresh reading, and many may repeat carried findings." When the state is changed or unknown there is no note, and a test pins all three. Notes are shown when the run ends and kept in its record. They aren't in `threats.md`.
- **FR-10.** ADR-050's Known limitations and the release notes say: "A NEW finding may repeat a carried one in other words. On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 did, by one reader's judgment."

### All items

- **FR-11.** ADR-018 and ADR-050 are amended. No new ADR and no new schema version.
- **FR-12.** Baselines from earlier releases still load, unchanged.
- **FR-13.** The release notes say:
  1. that earlier releases could file a new finding under an old one on a baseline run and drop its text, and that a new run lists such findings if its agents find them again;
  2. that a baseline run after the upgrade can list many more NEW findings, and why, with the measured figures;
  3. that each one opens a new code-scanning alert, even when the old alert was dismissed, has no owner, gets a new due date and is scored, and that the raw severity counts can rise with no new risk;
  4. that repeats aren't detected yet.

## 5. Success Metrics

| ID | Metric | Baseline → Target |
|---|---|---|
| SC-1 | New findings filed under or merged into a carried ID, live | 172 of 377 in B1, B2 and C, and 88 of 267 in D1 and D2 → 0, and the number of refused maps is recorded |
| SC-2a | Returned findings with no row of their own, counted from the ID map against each record's `count`, and each `count` against the number of findings in the agent's reply | 263 of 644 in the five runs → 0 |
| SC-2b | Kept findings whose row no longer states the agent's threat, by a blind reading of one run's replies against its rows | n/a → recorded, with the rows that lost a detail. A row that no longer states its agent's threat goes to the product manager before the merge. It is fixed here if this patch's text caused it, and otherwise in NG-6's follow-up |
| SC-3 | An ID map that breaks an FR-4 rule | Accepted → refused, each rule pinned by a test. A valid map from a run without a baseline is accepted |
| SC-4 | The same checks on a second-generation run, with SC-1's run as its baseline | n/a → 0, and the growth in findings is recorded |
| SC-5 | The repair in FR-5, forced in a live run that pairs v4.48.9's matching text with the new scripts | n/a → every refused entry repaired in at most two corrections, a finished run, and each finding under a new ID. The number of entries is recorded |

## 6. Scope

**In:** FR-1 to FR-13. **#475 is folded in** and closes in a changed form: the step that it asks to script is withdrawn, because it can't find repeats. Its closing comment says so.

**Out:**
- **NG-1. #503, the wave watch.** It stays a separate patch. Its acceptance needs a timed live run on a large architecture, and it arms a deadline that has never fired live, which could turn a slow run into a failed one. It shares no script with #502. The reproduction adds evidence to it: the Phase 2 watch was refused in every run, on Claude Code 2.1.358.
- **NG-2. Linking repeats.** Filed as [#511](https://github.com/davidmatousek/tachi/issues/511). It merges back to back with this patch (M-3). Its likely direction is an agent that proposes "may repeat S-2" links after the join. The links are shown and never remove a finding. Its acceptance needs at least:
  1. the links measured against the judged pairs of B1, B2 and C, with missed repeats and wrong links both published, and targets set before the measurement;
  2. the Delta Summary splits the NEW count into findings with a link and without one;
  3. no finding, status or rating changes because of a link.
- **NG-3. `baseline-index` leaves out rows** when a category section is split into several tables: 9 of 86 in the shipped sample. A report that tachi writes today has one table for each. A follow-up is filed at delivery.
- **NG-4.** Damaged baselines (#506), the context limit (#469) and regenerating the examples (#364).
- **NG-5.** Restoring what earlier runs dropped. A new run lists it if its agents find it again.
- **NG-6. Rewording of kept findings.** The orchestrator shortens many findings when it writes their rows. This patch makes sure that each has a row, not that the row keeps every detail. A follow-up is filed at delivery if SC-2b finds a loss.

## 7. Constraints

- **Patch release.** The PR title is `fix(502):`, because #364 blocks a minor.
- **Orchestrator context.** The checks add none. Each finding that is no longer filed under a carried one adds about 300 tokens of rows: up to about 28,000 on the example. The large-system runs behind ADR-050's estimate filed nothing under carried findings, so that estimate stands.
- **Tests.** No pytest in the shared checkout (#365). New tests join the gated list, with at least 80% coverage on new code (Constitution VI).
- **Same-commit mirror.** The edit to `docs/architecture/01_system_design/README.md` regenerates `tests/fixtures/init-baseline-tree/`.
- **Live runs** set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, because `claude -p` otherwise stops background agents after 10 minutes. A run counts only when its `threats.md` was joined.
- **Order.** This PR is finished and waits unmerged. When NG-2's follow-up is ready, both merge back to back, then one release holds both, then the clean re-run if it uses a baseline (M-3, OQ-6). Other fixes can merge and release meanwhile. Before it merges, this branch takes `main` in, and repeats the live runs that a changed shipped file affects. If the follow-up is a `feat`, it needs a minor release, which #364 blocks: then #364 comes first, or the maintainer releases this patch alone. #503 edits the same orchestrator file, so it starts after both merges. #396 merges `main` in afterwards.

## 8. Timeline

**Planning 1.5 eng-days (floor 1.0, ceiling 3.0),** in attention-days from branch to merge and close-out, idle gaps excluded. One PR. NG-2's follow-up and the wait for it aren't included. With the follow-up at its limit of 3 eng-days, the joint release is about 4.5 eng-days away.

| Wave | Work | Days |
|---|---|---|
| Plan | Spec, plan, tasks, ADR amendments | 0.30 |
| W0 | Pre-state, branch, draft PR | 0.05 |
| W1 | The map check, the check after the join, the texts, the fixtures | 0.35 |
| W2 | Offline gates, reviews, CI | 0.15 |
| W3 | Four live runs and their reading | 0.25 |
| W4 | One fix wave and re-run | 0.20 |
| W5 | Release notes, then the merge, release and closure once NG-2 is ready | 0.20 |

M-1 to M-4 were confirmed on 2026-12-27, before the first build wave. If it runs long, FR-9's note goes first, and nothing else of any size can go. FR-1 to FR-6 are never cut. The trip-wires are in the [feasibility check](../../../specs/502-baseline-match-by-code/feasibility-check.md).

## 9. Risks

| ID | Risk | Mitigation |
|---|---|---|
| RK-1 | The model keeps matching out of habit | The text is removed (FR-2), refused with a repair (FR-5), and fails the run behind that (FR-6) |
| RK-2 | Matching moves into merging | FR-4's first rule refuses every merge |
| RK-3 | The repair fixes the map and not the tables | FR-4's fourth rule compares the two lists exactly. The joiner's checks and FR-6 stand behind it |
| RK-4 | More NEW findings are read as new risk | FR-8, FR-9, FR-10 and FR-13 |
| RK-5 | Repeats grow with each run: about 120 findings a run on the example. Each also costs a score, an attack tree when it is Critical or High, and a new code-scanning alert, and a large system reaches the context limit (#469) sooner | SC-4 records the growth, which sizes NG-2's follow-up. A run without a baseline has no carried findings to repeat, but it starts new IDs and loses the owners, dates and history of the old ones |
| RK-6 | The model leaves a finding out of both its record and the map, or shortens a finding that it keeps and loses a detail | Code can't catch either, because the reply's text isn't on disk (ADR-050's existing limit). SC-2a and SC-2b check the live runs |

## 10. Rulings

| ID | Question | Ruling |
|---|---|---|
| OQ-1 | What severity? | MEDIUM (PM, Architect). It reproduces on real text, but no threat was missing from a report. The maintainer's short form was "HIGH if it reproduces", and the issue's reason for HIGH is what didn't appear. It goes back to HIGH if a run loses a whole threat |
| OQ-2 | Which rule decides a match? | None. No finding is filed under or merged into another (Architect; M-1, M-2, M-4) |
| OQ-3 | Where does the check run? | On the map, before the join. Putting every finding's text on disk earlier would cost the orchestrator 60,000 to 80,000 tokens on a large system, to reach the same result (Architect) |
| OQ-4 | Fold in #475? | Yes, closed by withdrawing the step |
| OQ-5 | Fold in #503? | No |
| OQ-6 | Must the repeats follow-up (NG-2) ship before the clean re-run? | Yes, if that run uses a baseline: as a separate PR, and the two are merged and released together (PM). A run without a baseline can't hit the fault, and waits for neither. The clean re-run is planned without one. This patch is built, reviewed and live-tested without waiting, and its PR then stays ready and unmerged. The README's install takes `main`, so a merge would reach users before the release. When the follow-up is ready, this patch merges, the follow-up merges next, and one release holds both. The follow-up's measurement (NG-2) starts beside this patch's build. If it misses its measure, its estimate exceeds 3 eng-days, or 7 calendar days pass after this PR is ready, the maintainer decides whether to merge this patch alone and whether the re-run goes ahead |

## 11. Definition of Done

- SC-1 to SC-5 are met or recorded, and the new tests are in the gated list.
- Four live runs on the release candidate: the reproduction's input, a second generation, a forced repair, and a run without a baseline, which finishes with no repair. Each records its Claude Code version.
- A fix to a shipped file after a live run repeats the runs that it affects, with at most two attempts for each. One fix wave is in the estimate.
- The ADR amendments are accepted, and the release notes meet FR-13.
- #502's second acceptance criterion is replaced on the issue with M-1 and M-2, with a link to this PRD, before the issue is closed. #475 is closed, #503 has the new evidence, and NG-3's follow-up is filed (NG-2's is #511).
- This patch and NG-2's follow-up merge back to back and share one release, unless the maintainer decides otherwise (M-3, OQ-6). Before the first merge, the two branches are tested together, and any live run of this patch that exercised a file the follow-up changes is repeated on the combined branch.

## 12. References

- Issues: #502, #475, #503. Origin: live finding L6-4 in [`live-L6.md`](../../../specs/488-scoring-delta-rules/test-results/live-L6.md) and [`rulings-pr2.md`](../../../specs/488-scoring-delta-rules/test-results/rulings-pr2.md).
- [ADR-018](../../architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md), [ADR-050](../../architecture/02_ADRs/ADR-050-large-architecture-output-authority.md).
- [Feasibility check](../../../specs/502-baseline-match-by-code/feasibility-check.md).

## 13. Version History

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-27 | First draft |
| v1.1 | 2026-12-27 | Folds in the three reviews. Corrects the harm: no threat was missing from a report, so the severity is MEDIUM. Corrects the counts and adds two runs on a changed architecture (D1, D2). The release waits for NG-2 (M-3). Refuses every merge (M-4), withdraws the similarity step (M-2), and corrects the printed definition of NEW (FR-8) |
| v1.2 | 2026-12-27 | Folds in the second reviews: a repair for each kind of map problem (FR-5), the merge waits as well as the release (M-3, OQ-6), and the 25 is a lower bound |
| v1.3 | 2026-12-27 | Records the maintainer's confirmation of M-1 to M-4. NG-2 is filed as #511. The clean re-run is planned without a baseline, so it waits for neither PR |
