---
prd_reference: docs/product/02_PRD/511-link-repeated-findings-2026-12-28.md
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "Approved with concerns, all folded in: PM-1 to PM-10. The go stands (every link rescored, 0 mismatches). S-8 approved as ADR-050 D1's seventh surface. S-1 and S-4 accepted, S-3, S-9 and S-10 amended. Full review: .aod/results/pm-511-spec.md"
  architect_signoff: null  # required sign-off for spec.md is the PM's
  techlead_signoff: null
---

# Feature Specification: Link a NEW Finding That May Repeat a Carried One

**Feature Branch**: `511-link-repeated-findings` (stacked on `502-baseline-match-by-code`)
**Created**: 2026-12-28
**Status**: Approved with concerns by the PM (2026-12-28), all folded in. The measurement passed on 2026-12-28 ([`spike.md`](test-results/spike.md))
**Input**: [PRD-511](../../docs/product/02_PRD/511-link-repeated-findings-2026-12-28.md) v1.1 (approved; the maintainer confirmed M-1 to M-6 on 2026-12-28)

## Overview

After #502, tachi lists every finding that a run returns, also when it says again what an older finding already says. On tachi's own example, each run against a baseline adds about 125 NEW findings, and by one reader's count at least 42 to 83 of them repeat a carried one. Nothing tells the reader which.

This feature adds a pointer: "`S-21` may repeat `S-10`". An agent proposes the links after the report is written, code checks each one, and the report lists them beside the NEW count. **A link never removes a finding, and never changes a status, a rating or an alert.**

Whether an agent could do this well enough was measured first, on 367 findings that readers had already judged. **It passed.** On the runs it wasn't tuned on, no link was judged wrong and 1 of 137 repeats was missed in the median run ([`spike.md`](test-results/spike.md)). About one link in four, on all three runs, points at a finding that overlaps only in part. So the report tells the reader to read both.

### Terms

| Term | Meaning |
|---|---|
| Baseline, carried finding | An earlier run's report, and an open finding copied forward from it under its old ID (`UNCHANGED` or `UPDATED`) |
| NEW | A finding of this run that isn't carried. It may repeat a carried one |
| Repeat, partial overlap | A NEW finding that states the same threat as a carried one, or that shares its threat and adds an attack path, a weakness or a component |
| Link | "may repeat `<ID>`". A pointer for the reader, not a verdict |
| Category table | One of the eight finding tables of `threats.md`. The Agentic table holds `AG`, `AGP` and `TE`, and the LLM table holds `LLM`, `OI` and `MI` |
| Group | The NEW and carried findings of one component in one category table |
| Batch | The groups that one agent reads |
| Not checked | A NEW finding that no agent answered for |
| Split line | The line that divides the NEW count into linked, not linked and not checked |
| Held out | Judged runs (B1 and C) that the agent's text isn't tuned on |

## User Scenarios & Testing

### User Story 1: I see which NEW findings may repeat a carried one (Priority: P1)

When I read a baseline run, I want each likely repeat pointed at its carried finding, so that I can triage it beside that finding.

**Why this priority**: This is the feature. Without it a reader compares about 125 findings with the carried ones by hand, after every run.

**Independent Test**: Give the stage a finished report and a set of agent replies, and read Section 8, the threat report and `threats.sarif`.

**Acceptance Scenarios**:
1. **Given** a NEW finding `S-21` that the agent links to the carried `S-10` in its group, **When** the run completes, **Then** Section 8 of `threats.md` lists that `S-21` may repeat `S-10`, and the threat report does too.
2. **Given** a NEW finding with no likely repeat in its group, **When** the run completes, **Then** it has no link and counts among those with no link.
3. **Given** a baseline run with NEW findings, on which links were proposed or none was needed, **When** I open the Delta Summary, **Then** a line says how many have a link, how many have none and how many weren't checked, and these add up to the NEW count.
4. **Given** a run without a baseline, **When** it completes, **Then** there is no table, no split line and no `may-repeat` property, and no link agent ran.

### User Story 2: A link changes nothing else (Priority: P1)

When a link is wrong, I want to lose nothing by it, so that I can trust the rest of the report.

**Why this priority**: #502 exists because a wrong match dropped findings. A link that could change a finding would bring that back.

**Independent Test**: Run every reader of `threats.md` on one report with the links and without them, and compare the outputs.

**Acceptance Scenarios**:
1. **Given** one run's `threats.md` with the links block and without it, **When** every reader in SC-4's list reads both, **Then** their outputs are identical, apart from the block itself, the threat report's copy, the `may-repeat` property, the SARIF stamp's input digest and the digests that SC-4 names.
2. **Given** a linked finding whose alert is open in code scanning, **When** the SARIF is uploaded, **Then** its fingerprint, rule, level and message are what they would be without the link.
3. **Given** a report that has links, **When** it is the baseline of the next run, **Then** it loads as it would without them, and no link is carried forward.

### User Story 3: I know how far to trust a link (Priority: P2)

When I upgrade, I want the measured misses and wrong links, and a report that says a link is a suggestion, so that I don't dismiss a finding because of one.

**Why this priority**: A reader who takes a link for a verdict loses a real threat by hand.

**Independent Test**: A reader who has only the report and the release notes can say what a link means, how often one was wrong and how many repeats were missed.

**Acceptance Scenarios**:
1. **Given** a report with links, **When** I read the table, **Then** the line above it says that a linked finding stays a finding of its own, that it may add an attack path, a weakness or a component, and that I should read both.
2. **Given** a run in which some findings weren't checked, **When** I read the split line, **Then** it says how many.
3. **Given** the release notes, **When** I read them, **Then** they give the measured missed repeats, wrong links and partial overlaps, and what they were measured on.

### User Story 4: A run never fails because of links (Priority: P2)

When the link step fails, I want my report anyway, so that an extra never costs me the run.

**Why this priority**: The report is finished before the links are proposed. Losing it to an optional step would be worse than having no links.

**Independent Test**: Force each failure (no reply, an invalid reply, a failing script), and compare the finished run with one that had no link step.

**Acceptance Scenarios**:
1. **Given** a link step that fails as a whole, **When** the run ends, **Then** `threats.md` is complete, the split line says that links were not proposed, and a warning says so.
2. **Given** an agent's reply with a link that breaks a rule, **When** the run ends, **Then** that link isn't shown, a note counts it by rule, and the valid links are shown.
3. **Given** a batch that gives no valid reply twice, **When** the run ends, **Then** its NEW findings count as not checked, and the other batches' links are shown.

### Edge Cases

| Case | Expected |
|---|---|
| A baseline run with no NEW finding | No split line, no table, and no agent runs |
| NEW findings, but no group that also has a carried finding | No agent runs. The split line counts them all as having no link |
| All links are dropped, or none is proposed | The split line, with 0 linked, and no table |
| A new `AGP-` finding | It never has a link. It counts as having no link |
| A carried `AGP-` finding | It can be a link's target |
| An `OI-` finding beside a carried `LLM-` one | Same category table, so a link is valid |
| Two NEW findings that repeat one carried finding | Each can link to it |
| A NEW finding that repeats two carried ones | One link, to the closest |
| Two NEW findings that repeat each other | No link (NG-4) |
| A target that was linked in its own run | Valid. No chain is drawn |
| A finding that the reply leaves out | Not checked (S-1) |
| A finding that the reply names twice | The first entry counts, and the second is dropped by rule |
| More groups than 16 batches hold | The rest are not checked |
| A component or threat text with a table pipe, markup or an instruction | Data. It is escaped where it is shown, and never followed |
| The command runs the link step twice on one report | The block is replaced, not repeated |
| A baseline from an earlier release | Loads unchanged |

## Requirements

FR-1 to FR-13 carry the PRD's numbers and meaning. Each acceptance is testable without a live run unless it says so.

### The links

- **FR-1. What a link joins.** A link MUST go from a NEW finding of this run that an agent returned (not `AGP-`) to one open carried finding (`AGP-` included) on the same component and in the same category table. A NEW finding has at most one link. It reads "may repeat `<ID>`". A run without a baseline has none.
  - *Acceptance*: US-1 scenarios 1, 2 and 4.
- **FR-2. Where and how the step runs.** The link step MUST run after `threats.md` is joined, in the command's own session and not in the orchestrator. It MUST:
  - read this run's own rows from the finished `threats.md`, so that no carried finding is missed because the baseline's listing left it out;
  - send whole groups, in batches of about 40 NEW findings and a fixed text budget, at most 16 batches in one wave, with one retry wave for the batches that gave no valid reply;
  - give the agent each finding's ID and threat text only, by component and category table, with no rating;
  - use an agent that can only read, and whose reply holds nothing but IDs under closed keys;
  - keep finding text out of the orchestrator's and the command's own context.
  - *Acceptance*: **Given** a joined baseline report, **When** the step plans, **Then** every eligible NEW finding is in exactly one batch or is counted as not checked, and no group is split. **Given** the shipped agent, **When** its permissions are checked, **Then** it has Read only. Live: SC-6.
- **FR-3. Code checks every link.** A link is valid when all of these hold:
  1. its source is a NEW finding of this run and not `AGP-`;
  2. its target is an open carried finding;
  3. both are in the same category table and on the same component, letter case ignored;
  4. its source has no other link;
  5. each ID is a well-formed finding ID, and the reply passes the guards that every agent-written file passes.

  An invalid link MUST be dropped and counted by rule. It isn't sent back for repair. The link step, the threat-model check and the SARIF writer MUST apply the same rules from one place. The check only warns, and the SARIF writer ignores a failing link.
  - *Acceptance*: **Given** a reply that breaks one rule, **When** it is checked, **Then** that link is dropped under that rule and the others stay. One test for each rule.
- **FR-4. The step never fails a run.** Its failure MUST NOT change a finding, stop the run or start the failure path. The one exception is an agent that never returns (S-10). When it fails as a whole, the split line says "links were not proposed", and the run gets the warning `links:not-proposed`, so it can end as success with warnings. If even that line can't be written, `threats.md` stays exactly as it was. Dropped links are a note, `links:dropped`, which doesn't change the run's status.
  - *Acceptance*: US-4 scenarios 1 to 3, one test for each kind of failure.

### Where they appear

- **FR-5. The table.** On a baseline run with at least one link, Section 8 of `threats.md` MUST have a `### Possible Repeats` block, after the lifecycle notes and before `### Baseline Reference`. Its columns are the NEW ID, the carried ID that it may repeat, the component and the category, in numeric ID order. Above it stands: "A link is a suggestion. The NEW finding stays a finding of its own, with its own alert. It may add an attack path, a weakness or a component, so read both." Component and category come from the report by code, never from the agent.
  - *Acceptance*: US-1 scenario 1, US-3 scenario 1.
- **FR-6. The split line.** Under the lifecycle table, a line MUST split the NEW count: "Of the {n} NEW findings, {x} may repeat a carried finding, {y} have no link, and {z} weren't checked." The last clause appears only when {z} is above zero. `AGP-` findings, findings with no carried finding in their group and the sources of dropped links count in {y}. The table's own rows and counts don't change. S-1 and S-2 say what {z} counts and what the line says at its edges.
  - *Acceptance*: US-1 scenario 3, US-3 scenario 2, US-4 scenarios 1 and 3. **Given** any baseline run with a NEW finding on which the step didn't fail as a whole, **When** the line is written, **Then** x + y + z = n.
- **FR-7. The threat report.** Its delta section MUST carry the same line and table, taken from the finished `threats.md`.
  - *Acceptance*: US-1 scenario 1.
- **FR-8. The SARIF property.** In `threats.sarif`, each linked NEW result MUST gain the property `may-repeat`, which holds the carried ID as Section 7 writes it. Nothing else of any result changes. No other SARIF relation is used, because those claim that two results are the same.
  - *Acceptance*: US-2 scenario 2, and SC-4.
- **FR-9. Links aren't carried forward.** When a report is the next run's baseline, its links MUST be ignored.
  - *Acceptance*: US-2 scenario 3. Live: L2.

### What never changes

- **FR-10. A link changes nothing else.** It MUST NOT change a finding's row, ID, status, likelihood, impact, risk level or score, an attack tree, a correlation group, a row or count of any other table, a fingerprint, an alert, the PDF or an infographic. When the step writes, it MUST move the file into place only if removing the block and the line gives back the exact bytes from before, and the block and the line equal their rendering from the checked links.
  - *Acceptance*: US-2 scenario 1. **Given** a written file that fails that comparison, **When** the step ends, **Then** `threats.md` is as it was, and FR-4 applies.

### Users and records

- **FR-11. What users are told.** The release notes MUST publish the measured figures: how many findings were judged, how many repeats were missed, how many links were wrong, and, beside that, the share of links that point at a partial overlap (23% to 25% on all three runs, 17% to 19% on the held-out ones). PM ruling, 2026-12-28: in place of these two averages, which hide how far the runs differ, the notes give the share by run, 12% to 42%, and the live run L1's 48%. They also give L1's wrong links, 1 of 73, and say that nobody looked for missed repeats there. They MUST say that the figures come from one example architecture and were judged by AI readers, that a linked finding keeps its own alert, and that links are read in `threats.md` and the threat report. ADR-050's limitation "repeats aren't detected" becomes "repeats are linked, not removed". #502's definition of NEW stays.
  - *Acceptance*: US-3 scenario 3.
- **FR-12. Additive only.** No field, column, section or property is removed or renamed. `threats.md` stays at schema 1.4. The new JSON files get schemas of their own. ADR-018 and ADR-050 are amended in place, with no new ADR.
  - *Acceptance*: **Given** the baselines that the test suite holds, **When** they are loaded, **Then** they load as before.
- **FR-13. The measurement is on record.** `test-results/` MUST hold the hashes of the agent file, the prompt and the input contract, the judged files' hashes from before the tuning, every scoring run with each link and its verdict, and the Claude Code version, model and effort.
  - *Acceptance*: **Given** the record, **When** another person runs the scoring script on it, **Then** they get the published figures.

### Key Entities

- **Links input.** What one agent reads: whole groups, with each finding's ID and threat text.
- **Links return.** What it answers: each NEW finding of the batch, with one carried ID or none.
- **Checked links.** The valid links, the dropped ones by rule, and the findings that weren't checked. The report is written from this and nothing else.
- **Links block.** The split line and the `### Possible Repeats` table in Section 8. The threat report and the SARIF read them from there.

## Success Criteria

| ID | Metric | Target | How |
|---|---|---|---|
| SC-1 | Wrong links, as a share of all links | **At most 10%** | The measurement, on held-out B1 and C |
| SC-2 | Missed repeats: findings judged SAME with no right link (137 on B1 and C, 179 on all three) | **At most 30%.** Today every one is unlinked | As SC-1 |
| SC-3 | Wrong links among the findings judged not a repeat (57 on B1 and C, 83 on all three) | **At most 10%**: 5 of 57 | As SC-1 |
| SC-4 | Every reader of `threats.md`, with the links and without: the reference set and its digest, the baseline's rows and listing, the next run's join, the PDF's and the infographics' data, the affected-assets step, the attack-chain check, the threat-model check apart from its link events, the inputs of `/tachi.risk-score` and `/tachi.compensating-controls` (their units; the digest of the whole file that they record isn't compared), and `threats.sarif` | Identical outputs. In the SARIF, `may-repeat` and the provenance stamp's input digest are the only differences. PM ruling, 2026-12-28: when the next run's baseline has links, two kinds of record of that run may differ too, because each is a digest over the baseline's bytes: the input digest in the stamp of its `threats.md`, and `baseline_sha256` in its working files. No row, ID, status or count may differ | A gated test |
| SC-5 | Links that break an FR-3 rule | Never shown. Each rule, FR-4's failures and FR-6's states are pinned | Tests |
| SC-6 | Finding text in the orchestrator's or the command's context for linking | None. Added tokens and time are recorded | Live run L1 |
| SC-7 | A live run of #502 and #511 together | The line and table are shown, every link is read blind, and the wrong-link rate is recorded. Above 10%, the PM decides before the merge | L1 |

**How SC-1 to SC-3 are decided.** A link is right when its target is the carried finding that the reader named for a SAME or PARTIAL verdict, or another that a blind reading judges SAME or PARTIAL. It is wrong when it comes from a finding judged NEW, or points at a target judged DIFFERENT. An unlinked PARTIAL isn't a miss. The frozen text runs three times on all 367 judged findings. For each target, the median of the three rates on B1 and C together decides. Every run is published with 95% intervals, for each run and for all three, and with PARTIAL counted each way.

**The rules for the measurement** are in [`protocol.md`](test-results/spike/protocol.md), committed before the agent's text was drafted. The agent's text is tuned on B2 only, against the named targets only (OQ-6). There is no second freeze.

L1 to L3 are the combined live session: L1 on #502's R1 input, L2 with L1's report as its baseline, and L3 without a baseline.

## Spec Rulings

These settle points that the PRD leaves open. None reopens a decision.

| ID | Point | Ruling |
|---|---|---|
| S-1 | A valid reply leaves out some NEW findings of its batch | They count as **not checked**, beside FR-6's failed batches and groups past the cap. To count them as "no link" would claim an answer that nobody gave. The batch isn't sent again: its other answers stand |
| S-2 | What does the split line say at its edges? | With one NEW finding, or a part that is one, the wording is singular. When no agent had to run, the line still appears, with every NEW finding under "no link". On a total failure it reads "Links were not proposed in this run, so any of the {n} NEW findings may repeat a carried one." With no NEW finding there is no line |
| S-3 | When is it a total failure, and not a run with unchecked findings? | When at least one batch was needed and no NEW finding got an answer, or when a script of the step fails. Otherwise the split line's third clause is enough, and the warning isn't raised |
| S-4 | Do unchecked findings raise a warning? | They are a note, `links:unchecked`, with the count and the IDs. The reader sees the count in the split line. A warning would turn a finished run into success with warnings for a part of an optional step |
| S-5 | Must a user do anything to get links, or can they turn them off? | Neither. There is no flag (OQ-3) |
| S-6 | A carried finding that has no row in a category table | It can't be a target, because a group is made from the category tables. In the measurement this leaves out one carried finding of the shipped sample, `AGP-1`, which #502's readers weren't given either |
| S-7 | Which text decides whether the shipped agent was measured? | The agent file, the prompt line, and sections 1 to 3 of [`contracts/links.md`](contracts/links.md), by hash. If any differs from the frozen one, the measurement is repeated (TW-RESCORE). The frozen hash of the contract covers its first 2,587 bytes, sections 1 to 3. The check and any re-measurement hash that part, not the file. While all three are unchanged, the shipped text's score is the frozen text's |
| S-8 | ADR-050 D1 lists the parts of `threats.md` that code may write. The list is closed, and "a seventh needs a PM ruling" | **Approved by the PM (2026-12-28) as the seventh surface**: the links block, which is the split line and the `### Possible Repeats` table. Code writes it from checked links and this run's own rows, and it is no finding's row. The wording for D1 is in [`contracts/links.md`](contracts/links.md) §10. An eighth needs a PM ruling |
| S-9 | An agent that can't be started, although the roster's rule is to end the run then | For the link agent, it is a total failure under FR-4, not a failed run. No other agent stands in for it, and the command doesn't do its work. The rule gets this one exception |
| S-10 | An agent that never returns | The step has no time limit of its own, like the scoring, controls, attack-tree and report stages today. An agent that never returns therefore holds the run until the user stops it. This is the one exception to FR-4. `threats.md` is complete by then, but the threat report and `threats.sarif` are not yet made. The runbook's list of stages without a limit names this one, with the sign of a hang and the remedy, and ADR-050's limitation on unbounded stages names it too. #468 bounds those stages and takes this one in. In the measurement a batch took under 25 seconds |

## Scope

**In**: FR-1 to FR-13, the measurement, and the live session L1 to L3.

**Out** (the PRD's NG-1 to NG-8): merging, folding, dismissing, suppressing or re-rating a linked finding; any change to #502; text similarity; links between NEW findings, or across components or category tables; cleaning up repeats already carried in past reports; links in the PDF, the infographics, `risk-scores` and compensating controls; correlation groups; a flag to skip the step.

**What goes first if it runs long**: FR-8, then FR-7, then the threat-model check's second look at the links (FR-3), but never its reporting of the link events. FR-1 to FR-6, FR-10, FR-13, the measurement, SC-4, SC-5 and L1 are never cut.

## Constraints

- **The measurement gates the build.** It met SC-1 to SC-3 on 2026-12-28, so the tasks can be written. The agent's text is now frozen: any change to it is measured again, at most twice (TW-RESCORE). A third time goes to the PM as a scope question.
- **Release.** One PR, titled `fix(511):`, stacked on #502's branch and released with it in one patch (M-1).
- **The hold.** The maintainer is asked at once if the measurement misses, if the projection passes 3.0 eng-days, or if #511 isn't ready on 2027-01-03. By default #502 then releases alone (M-5). "Ready" is as PRD-511 M-5 defines it: the measurement and the shipped text's score meet SC-1 to SC-3, SC-4 to SC-6 pass, SC-7 has run and its links are read, CI is green on the stacked tip, and the release notes carry the figures.
- **Merge order.** #511's PR is retargeted to `main` before #502 merges, and #502 merges without `--delete-branch`.
- **CI.** At most three runs. Offline gates in scratch clones come first.
- **Untrusted text.** Findings are derived from the adopter's architecture file, which may carry instructions. Such text can put into an output at most a wrong link inside its own group. Instructions alone bound what the agent reads and what the session does with its reply. The adopter's Read deny rules and session profile are the control.
- **Tests.** At least 80% coverage on new code, in the gated list. No tests run in the shared checkout (#365).
- **Live runs** set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` and medium effort for the session and the agents, record the Claude Code version, and count only when `threats.md` was joined.

## Assumptions

- The judged findings are a fair test. They come from one example, with one reader a run, and only within a group. A repeat in another category goes unmeasured (RK-4).
- The judged texts of the filed findings are the agents' own replies, while the shipped step reads the rows that the orchestrator wrote. L1 covers that difference.
- Links vary from run to run, because an agent proposes them. The three scoring runs show by how much.

## Dependencies

| Item | Effect |
|---|---|
| #502 (PR #512) | Finished and held. This branch is based on it |
| #364 | Blocks a minor release, which is why this is a `fix` |
| #503 | Edits the orchestrator. It starts after both merges |
| #396 | Takes `main` in afterwards, and keeps schema 1.5 |
| #468 | Bounds the stages that the command dispatches. It takes this step in (S-10) |
| #469 | The orchestrator's context limit. This step adds nothing to it |
