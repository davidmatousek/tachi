---
prd_reference: docs/product/02_PRD/502-baseline-match-by-code-2026-12-27.md
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "PRD-502 v1.3 carried in full. S-2, S-4, S-5 and S-6 accepted; S-1, S-3 and S-7 accepted with amendments. The four map rules stand. One id:reissued warning in a live run comes back to the PM before the merge. PM-1 to PM-6 folded in as worded, and the INFO findings PM-7 to PM-9 too. Full review: .aod/results/pm-502-spec.md"
  architect_signoff: null  # required sign-off for spec.md is the PM's
  techlead_signoff: null
---

# Feature Specification: No New Finding Is Filed Under an Old One

**Feature Branch**: `502-baseline-match-by-code`
**Created**: 2026-12-27
**Status**: Approved with concerns by the PM (2026-12-27), all folded in
**Input**: [PRD-502](../../docs/product/02_PRD/502-baseline-match-by-code-2026-12-27.md) v1.3 (approved; the maintainer confirmed M-1 to M-4)

## Overview

When tachi runs against an earlier report, it can take a finding that an agent just returned, decide that it is an old one, and keep only the old text. The report doesn't say so. In five measured runs of tachi's own example, 260 of 644 returned findings lost their text this way. No threat was missing from a report altogether, because other findings covered it, but at least 25 findings lost something that would change the fix.

The written matching rule is itself the fault: it compares a counter that restarts in every run. So this feature doesn't move the rule into code. **It removes the match. Every finding that an agent returns is reported as its own row, under its own ID, and shipped code refuses a run that does anything else while the text can still be recovered.**

The price is a longer list: 260 more findings over those five runs, most of them repeats. That is why this PR is finished first and then waits, unmerged, for #511, which links repeats (M-3).

### Terms

| Term | Meaning |
|---|---|
| Baseline, carried finding | An earlier run's report, and a finding copied forward from it under its old ID |
| NEW | A finding of this run that isn't carried. It may state a threat that a carried finding already states |
| Record | The run's own note of one agent dispatch: which agent, which components, and how many findings came back (its `count`). Only a `complete` record's findings are reported |
| ID map | The run's file that says which ID each returned finding got (`idmap.json`) |
| Manifest | The run's list of the open findings that `threats.md` must hold (`sections.json`) |
| Checked outcomes | What the re-assessment pass decided for each open finding of the baseline (`checked.json`) |
| Refusal | Code stops before any part of `threats.md` is written, and lists what is wrong |
| Join | The step where code assembles `threats.md` from its parts |

## User Scenarios & Testing

### User Story 1: Nothing new is dropped (Priority: P1)

When I re-run tachi against a baseline, I want every finding of that run listed, so that I can act on it.

**Why this priority**: This is the defect. A finding that disappears without a trace can't be reviewed.

**Independent Test**: Give the planner a run whose ID map breaks each rule in turn. Each is refused, by name, with no plan written. Then run tachi live on the input of the reproduction, and count returned findings against rows.

**Acceptance Scenarios**:
1. **Given** a new finding with the same component and number as a carried one, **When** the run completes, **Then** both are in `threats.md`, and the new one is NEW under an ID that the baseline never used.
2. **Given** an ID map that files a finding under a carried ID or merges it into any other finding, **When** the run plans the parts of `threats.md`, **Then** code refuses the map and names the entry, and no plan is written.
3. **Given** a refused map, **When** the orchestrator repairs it as the refusal says, **Then** the next plan is accepted, and the finding has a row under its own new ID.
4. **Given** a map that is refused a third time, **When** the orchestrator replies, **Then** the command ends the run as failed (`check-failed`), and no finished report is presented.
5. **Given** a run without a baseline and a valid map, **When** it plans, **Then** the plan is written as before.
6. **Given** a `threats.md` whose run has a map that breaks a rule after the join, **When** the threat-model check runs, **Then** the run fails.

### User Story 2: I know what NEW means (Priority: P2)

When I read a baseline run, I want the report to say that a NEW finding may repeat an old one, so that I don't read each one as new risk.

**Why this priority**: US-1 makes the list longer. Without this, a reader takes repeats for new risk.

**Independent Test**: Build the report of a baseline run and read its definition of NEW. Then run the check on three seeded runs, one for each state of the architecture file.

**Acceptance Scenarios**:
1. **Given** any baseline run, **When** I open `threats.md` or the threat report, **Then** its definition of NEW says that a NEW finding may repeat a carried one.
2. **Given** an unchanged architecture file and at least one NEW finding from an agent, **When** the run ends, **Then** a note says that no NEW finding comes from a change to that file.
3. **Given** a changed architecture file, or one that couldn't be compared, **When** the run ends, **Then** there is no such note.

### User Story 3: I know what changed (Priority: P2)

When I upgrade, I want the release notes to say why a baseline run can list more NEW findings, so that I can plan for them.

**Why this priority**: The first run after the upgrade can list many more findings, and each opens a code-scanning alert.

**Independent Test**: A reader who has only the release notes can answer FR-13's four points.

**Acceptance Scenarios**:
1. **Given** the release notes, **When** I read them, **Then** they state each of FR-13's four points, with the measured figures.

### Edge Cases

| Case | Expected |
|---|---|
| A record with no findings | Its list in the map is empty, and valid |
| A record that was superseded or never recovered | It has no list. A list for it is refused as an extra one |
| A finding from a coverage-gap dispatch | As any other finding: its own row and ID |
| An `AGP-` finding, which code plans | Not in the map. Rule 4 takes the new ones from the run's plan and the carried ones from the checked outcomes |
| A finding that an agent returns as `OI-`, `MI-` or `TE-`, and that the report numbers as `LLM-` or `AG-` | A plain ID, and valid. This renumbering isn't a merge |
| An ID written in another form of the same ID, such as with a leading zero | Compared in its canonical form, so it counts as the same ID |
| A new finding that takes an ID which the baseline had already resolved | Not covered by the four rules (S-7). The existing `id:reissued` warning still reports it |
| A carried finding that this run resolves | Not in `open`. Its ID is still refused in the map |
| Several problems in one map | All are listed in one refusal |
| A baseline that `baseline-index` lists only in part (NG-3) | Rule 3 still covers every open finding, because it reads the checked outcomes |
| A baseline from an earlier release | Loads unchanged (FR-12) |

## Requirements

FR-1 to FR-13 carry the PRD's numbers and meaning. Each acceptance is testable without a live run unless it says so.

### Matching

- **FR-1. Every returned finding is a row.** Each finding of a `complete` record, a coverage-gap finding included, MUST be a row of its own in `threats.md`. None is filed under a carried ID, and none is merged into another finding, with or without a baseline. In a baseline run each one is NEW, with the next ID above the baseline's high-water mark.
  - *Acceptance*: US-1 scenarios 1 and 5. Live: SC-1, SC-2a.
- **FR-2. No shipped text teaches the old match.** Every text that a tachi run reads MUST agree with FR-1. The `=`, `~` and `>` entries leave the instructions and templates.
  - *Acceptance*: **Given** the installed files, **When** a test searches them for the matching rule, the three entry forms and the similarity step, **Then** it finds none, except where a text forbids the three forms or code refuses them. The test lists each exception.
- **FR-3. The location key goes.** The baseline listing (`baseline-index`) MUST NOT print a location key. The hash in `threats.sarif` is another value and MUST NOT change.
  - *Acceptance*: **Given** a baseline, **When** it is listed, **Then** no line holds the key and every other field is unchanged. **Given** one `threats.md`, **When** its SARIF is built before and after this change, **Then** the bytes are equal.

### Enforcement

- **FR-4. The map is checked before any part is written.** On every run, `tachi-stage.py plan --stage threats-md` MUST check the ID map against four rules:
  1. every entry is a plain ID: no `=`, `~` or `>`;
  2. the map has one list for each `complete` record and no other, each as long as that record's `count`, and names no ID twice;
  3. no ID in the map is one of the baseline's open findings, taken from the checked outcomes. Without a baseline there is nothing to compare;
  4. the manifest's `open` list is exactly these together: the map's IDs, the carried findings that the checked outcomes don't resolve, and the new `AGP-` findings that code planned.
  - *Acceptance*: **Given** a map that breaks one rule, **When** the stage plans, **Then** it is refused under that rule. One test for each rule, and one for a valid map in each mode.
- **FR-5. A refusal can be repaired.** A map that breaks a rule, or that is missing or invalid, MUST be refused with exit 3, and no plan is written. Stdout MUST be one JSON object that lists every problem: its rule and value, and its dispatch and position when it has them. A missing or invalid map is one problem of its own. The instructions MUST give one repair for each kind:

  | Problem | Repair |
  |---|---|
  | An entry that isn't a plain ID, a repeated ID, or a carried ID | Give the finding its own next unused ID, with a prefix that its agent may use and, in a baseline run, above the baseline's high-water mark. Add its row. The first finding keeps a repeated ID |
  | A missing or extra list, or a list of the wrong length | Write the list again from the agent's reply, with one ID for each finding. If the record's `count` is what is wrong, the run fails at once: a list is never cut to fit it (Architect, AR-1) |
  | An ID that is only in the map, or only in `open` | Correct the file that is wrong |
  | A missing or invalid map | Write it again |

  A repair MUST NOT use `=`, `~` or `>`, and MUST NOT leave a finding out. The orchestrator then updates Sections 4a to 7, rewrites the map and the manifest, and plans again. Those two files are exceptions to the write-once rule, for this case only. After a third refusal, or at once when a record's `count` is wrong, it replies with the failure, and the command ends the run with `check-failed`.
  - *Acceptance*: **Given** a map with several problems of different kinds, **When** the stage plans, **Then** all are listed at once, and the run directory holds no new plan. The repair itself is shown live (SC-5).
- **FR-6. The check after the join applies the same rules.** `check-threat-model.py` MUST fail the run when the map breaks one of them. A warning would be wrong, because by then the dropped text is gone.
  - *Acceptance*: **Given** a joined run whose map breaks a rule, **When** the check runs, **Then** it exits 4 and the run doesn't close as finished. S-6 says what rule 4 compares here.

### The similarity step

- **FR-7. The similarity step is withdrawn.** Its algorithm, its line in the delta summary and its known limitation MUST go. #475 closes with the PRD's evidence, and #511 takes over its purpose.
  - *Acceptance*: covered by FR-2's search. The closing comment is a delivery task.

### What users are told

- **FR-8. NEW is defined honestly.** Where tachi prints or defines the lifecycle statuses, the text for NEW MUST be: "Findings discovered in this run. Some may repeat findings carried from the baseline". That is both scripts, both templates, `schemas/finding.yaml` and the contract that the drift test reads. Any other text that describes NEW may be shorter, but MUST NOT say or imply that the finding matches nothing in the baseline or is absent from it.
  - *Acceptance*: US-2 scenario 1. A test compares every copy of the definition, and FR-2's search covers the other descriptions.
- **FR-9. A note for an unchanged architecture.** When the run has a NEW finding from an agent and the re-assessment plan says that the architecture file is unchanged, the check MUST add one note: "The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from a fresh reading, and many may repeat carried findings." When the state is changed or unknown there is no note. Notes are shown when the run ends and kept in its record. They aren't in `threats.md`, and they change no rating, status or exit code.
  - *Acceptance*: US-2 scenarios 2 and 3, one test for each of the three states, and one for a run whose only NEW findings are `AGP-` (S-3).
- **FR-10. The limit is on record.** ADR-050's Known limitations and the release notes MUST say: "A NEW finding may repeat a carried one in other words. On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 did, by one reader's judgment."

### All items

- **FR-11.** ADR-018 and ADR-050 MUST be amended. No new ADR and no new schema version.
- **FR-12.** Baselines from earlier releases MUST still load, unchanged.
  - *Acceptance*: **Given** the baselines that the test suite already holds, **When** they are listed and planned over, **Then** they load, and only the location key is gone from the listing.
- **FR-13.** The release notes MUST say:
  1. that earlier releases could file a new finding under an old one on a baseline run and drop its text, and that a new run lists such findings if its agents find them again;
  2. that a baseline run after the upgrade can list many more NEW findings, and why, with the measured figures;
  3. that each one opens a new code-scanning alert, even when the old alert was dismissed, has no owner, gets a new due date and is scored, and that the raw severity counts can rise with no new risk;
  4. that repeats aren't detected yet.

  If #511 is in the same release, point 4 is rewritten to describe the links.

### Key Entities

- **ID map.** For each `complete` record, the ID of each finding that it returned, in order. After this feature, an entry is a plain ID and nothing else.
- **Refusal.** What the planner prints instead of a plan: one entry for each problem.
- **Note.** A line that asks the reader to check something. This feature adds one kind.

## Success Criteria

| ID | Metric | Baseline → Target | How |
|---|---|---|---|
| SC-1 | New findings filed under or merged into a carried ID | 172 of 377 in B1, B2 and C, and 88 of 267 in D1 and D2 → 0. The number of refused maps is recorded. No run gives the `id:reissued` warning | R1, and R2 and R3 for the warning |
| SC-2a | Returned findings with no row of their own | 263 of 644 → 0. Each `count` is also compared with the number of findings in the agent's reply | R1 |
| SC-2b | Kept findings whose row no longer states the agent's threat | n/a → recorded, with the rows that lost a detail. A row that no longer states its agent's threat goes to the product manager before the merge. It is fixed here if this patch's text caused it, and otherwise in a follow-up (NG-6) | A blind reading of R1 |
| SC-3 | A map that breaks a rule | Accepted → refused, each rule pinned by a test. A valid map without a baseline is accepted | Tests, and R4 |
| SC-4 | SC-1 and SC-2a on a second generation | n/a → 0. The growth in findings is recorded | R2, over R1's report |
| SC-5 | The repair, forced by pairing v4.48.9's matching text with the new scripts | n/a → every refused entry repaired in at most two corrections, a finished run, and each finding under a new ID. The number of entries is recorded | R3 |

R1 to R4 are the feasibility check's live runs: the reproduction's input, a second generation, a forced repair, and a run without a baseline.

## Spec Rulings

These settle points that the PRD leaves open. None reopens a decision.

| ID | Point | Ruling |
|---|---|---|
| S-1 | What does "every text" in FR-2 cover? | Every file that `install.sh` puts in an adopter's project, and the maintained architecture pages. It includes the texts that number findings from 1, which contradict FR-1 in a baseline run. The earlier features' contracts that tests read as their source (`specs/374-*/contracts/`, `specs/488-*/contracts/`) are amended too, with a dated note, and only where they state the match, the numbering, the definition of NEW, the exit codes or the note codes. Other records stay as written: the rest of `specs/`, delivered PRDs, the changelog, and the ADRs outside their dated amendments. The top-level `agents/` folder and the parts of `adapters/` that `install.sh` doesn't copy also stay as they are, because no installed run reads them |
| S-2 | Are other uses of "deduplicate" affected? | No. Correlation groups (Section 4a) and the counts that treat a group as one don't remove a finding, and they stay |
| S-3 | Do `AGP-` findings trigger FR-9's note? | No. Code adds them by rule, not by reading. A run whose only NEW findings are `AGP-` gets no note. In a run that has both kinds, the note speaks only of the agents' findings, so its second sentence is reworded from the PRD's (PM, 2026-12-27) |
| S-4 | Who counts the refusals? | The orchestrator, as it does for the other bounded retries. A refusal writes nothing to disk. The live runs count refusals from the session's transcript |
| S-5 | Does a refusal need new wording for users? | Only when the run fails. Then the command's existing failure message names the stage and the remedy. The orchestrator's reply also names the rules that the last refusal listed, so that the user can report them. A refusal that is repaired isn't shown |
| S-6 | What does rule 4 compare after the join? | The open findings of the joined `threats.md`, in place of the manifest's `open`. The joiner already proves that the two are the same |
| S-7 | Does the map check also refuse a wrong ID prefix, or an ID at or below the high-water mark? | No. The PRD's four rules stand. Neither mistake drops a finding's text, and today's check still reports both after the join. A wrong prefix fails the run. A reused number gives the `id:reissued` warning, and it matters: the new finding takes over the old one's code-scanning alert, so a dismissed alert can hide it. The repair texts name both rules (FR-5), and SC-1 checks the live runs for the warning. If one gives it, the product manager decides before the merge whether the map check gets a fifth rule |

## Scope

**In**: FR-1 to FR-13. #475 is folded in and closes in a changed form.

**Out** (the PRD's NG-1 to NG-6): the wave watch (#503); linking repeats (#511); `baseline-index` leaving out rows of a split table (a follow-up is filed at delivery); damaged baselines (#506), the context limit (#469) and regenerating the examples (#364); restoring what earlier runs dropped; the rewording of kept findings.

**What goes first if it runs long**: FR-9. FR-1 to FR-6 are never cut.

## Constraints

- One patch PR, titled `fix(502):`. A minor release is blocked by #364.
- The PR stays a draft or unmerged until #511 is ready, or until the maintainer decides otherwise (the PRD's OQ-6 lists when to ask). It takes `main` in before the merge and repeats the live runs that a changed shipped file affects, with at most two attempts for each. Before the first merge, this branch and #511's are tested together, and any live run here that used a file which #511 changes is repeated on the combined branch.
- Before #502 closes, its second acceptance criterion is replaced on the issue with M-1 and M-2 and a link to the PRD. #475 is closed with the evidence, #503 has the new evidence, and the follow-up for NG-3 is filed. One for NG-6 is filed if SC-2b finds a loss.
- The checks add nothing to the orchestrator's context. Each finding that is no longer filed adds about 300 tokens of rows, up to about 28,000 on the example.
- New code has at least 80% test coverage, and the new tests are in the gated list, which for these modules is `tachi-install-fidelity.yml`. No tests run in the shared checkout (#365).
- An edit to the system design page regenerates its mirror in the test tree, in the same commit.
- A live run counts only when its `threats.md` was joined. It records its Claude Code version and sets `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.

## Assumptions

- The model writes both the map and each record's `count`. If it leaves a finding out of both, code can't tell. That is ADR-050's existing limit, and SC-2a checks it on a live run.
- `checked.json` holds every open finding of the baseline. The architect confirmed this on the shipped sample, 86 of 86.
- The four live runs use tachi's own `agentic-app` example. A large-architecture run isn't needed, because the earlier large runs already filed nothing under carried findings.

## Dependencies

| Item | Effect |
|---|---|
| #511 | Merges back to back with this PR |
| #503 | Edits the same orchestrator file. It starts after both merges |
| #396 | Merges `main` in afterwards |
| #364 | Blocks a minor release. If #511 ships as a feature, #364 comes first, or the maintainer releases this patch alone |
