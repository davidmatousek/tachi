---
prd_reference: docs/product/02_PRD/488-scoring-delta-rules-2026-12-21.md
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "All 25 FRs and 10 SCs carried 1:1; no decision reopened; no scope added; all twelve PM 'For spec' items settled; architect carry-over registered as S-rulings or P-1 to P-16; public-safety scan clean. 0 CRITICAL, 9 WARNING, 5 INFO, all text edits, FOLDED on 2026-12-21 as worded (no re-review needed): W-1 PR tags PR1/PR2 vs priorities; W-2 S-3 'On later runs' column, retired-flag successors, divergent's two meanings; W-3 S-11 calibration note shown in /tachi.threat-model's closing summary; W-4 S-15 carried AGP- RESOLVED covers each pattern's precondition and names rule-vs-system cause, plus US-7 scenario 6 (PM ruling derived from M-2 and M-3; show the maintainer beside M-4 at PR 2's release-notes review); W-5 S-14 'carried, not re-assessed' line in threats.md §8; W-6 S-5 a scorer's Untrusted stands for an unmatched label (D-5); W-7 US-4 scenarios 9 and 10; W-8 five release-notes gaps; W-9 FR-10.1 testable, S-10 final tie-break MEDIUM. INFO I-1, I-2, I-3, I-5 folded; I-4 left to P-1. Rulings: S-3, S-11 and S-15 accepted with amendment; S-5, S-10, S-14 accepted with W-6, W-9, W-5; the rest accepted as written. Open: the I-3 follow-up issue (zone-keyword substring matching) at delivery. Full review: .aod/results/product-manager-488-spec.md"
  architect_signoff: null  # Added by /aod.project-plan
  techlead_signoff: null   # Added by /aod.tasks
---

# Feature Specification: Scoring and Delta Rules

**Feature Branch**: `488-scoring-delta-rules`
**Created**: 2026-12-21
**Status**: Draft
**Input**: Bundle PRD `docs/product/02_PRD/488-scoring-delta-rules-2026-12-21.md` (v1.3, Approved; PM ⚠, Architect ⚠, Team-Lead ⚠). Lead issue **#488**, which folds in #397's N9, N10, N11, N13's bound question and N17(b) and (c), plus #414. Research: [research.md](research.md). Estimate and trip-wires: [feasibility-check.md](feasibility-check.md).

> **Why (PRD §1).** Developers use tachi's severity to decide what to fix first, and its delta labels to see what changed. #374 made the arithmetic reliable. The rules that feed it are still missing, in conflict or ambiguous, so a finding can move across a band when nothing about the system changed.
>
> **What this spec adds to the PRD.** It keeps the PRD's IDs (FR-1 to FR-25, SC-1 to SC-10) for 1:1 traceability. D-1 to D-7 and M-1 to M-4 bind it as decisions. It adds:
> - **A PR tag** on every story, requirement and criterion: **PR1** ships in PR 1 (Scoring, FR-1 to FR-9), **PR2** in PR 2 (Detection, FR-10 to FR-20). FR-21 to FR-25 apply to each PR for its own part. Both PRs are titled `fix(488):`. Priorities keep the PRD's P1 and P2 and are always written "Priority: P1".
> - **Spec rulings S-1 to S-17** (§ Rulings). They settle the PM's "For spec" items 1 to 12 and the parts of the architect's carry-over list that change what users see.
> - **Plan inputs P-1 to P-16** (§ Plan inputs): the architect's carry-over items that are technical choices, registered for `/aod.project-plan`.
> - **The consequence scope**: every place that states a changed rule (KB Entries 15 and 23).
>
> **Research sharpened five premises** (research.md):
> - **The architecture copy exists.** Every run folder holds `architecture.md` (`/tachi.threat-model` Step 1.4), and the risk-score stage already resolves the baseline's run folder. So PR 1 can tell whether the file changed without waiting for FR-13 (S-1).
> - **No code reads a baseline's version stamp today**, and its version doesn't change until release, so "written before this rule" uses a rules marker instead (S-2, plan PL-1).
> - **Today's trust resolver gives up on a label that names two levels**, and so contradicts its own reference, which says the most restrictive wins (FR-6, S-5).
> - **Any warning from `check-threat-model.py` makes a run finish with warnings.** FR-11's message needs its own channel (S-11).
> - **No primary standard states FR-7's entry-point rule**, so it is documented as tachi's rule. No published re-run variance exists for LLM-assigned CVSS, so FR-9's measurement is new and cites none.

### Terms

The PRD's terms (§1) apply. This spec adds:

| Term | Meaning |
|---|---|
| **Freshly assessed** | A finding scored in this run by the scorer agent: every finding in a first run, and NEW and UPDATED findings in a baseline run. For FR-1's flag, a peer that takes its primary's assessment (FR-3) doesn't count |
| **Scoring category** | The category that a finding's ID prefix gives, the one the renderer already uses for category defaults (S, T, R, I, D, E, AG, LLM and so on) |
| **Architecture copy** | The verbatim `architecture.md` that `/tachi.threat-model` writes into each run folder |
| **Architecture-change facts** | What the shared comparison (S-1) reports for a baseline run: `unchanged`, `changed` with the changed line numbers and the known components each changed line names, or `unknown` |
| **Stored level** | The trust level that a carried finding's baseline stores in its scoring inputs, which a later run carries without re-reading |
| **Rule-change correction** | The one-time correction that FR-5 makes to a carried finding written before the new rules (S-2) |
| **Candidate** | A carried finding that FR-13 selects for re-assessment |
| **Verdict** | A typed agent's answer for one candidate: `unchanged`, `no longer applies`, or changed fields with a reason (FR-14) |

## User Scenarios & Testing *(mandatory)*

### User Story 1 — Scores that match their reasons (Priority: P1 · PR 1) · N13, D-2

When I read a new finding's score, I want it to follow from the vector shown beside it, so I can defend it to an engineer who recomputes it.

**Why this priority**: A score that contradicts its own vector can't be defended. Measured examples moved 9.8 to 8.1 and 3.5 to 8.9.

**Independent Test**: Render a fixture whose NEW findings carry vectors far from their category defaults. Every CVSS score equals its vector's score before the asset modifier, and each one more than 1.0 from the default carries the flag.

**Acceptance Scenarios**:
1. **Given** a freshly assessed finding, in a first run or a baseline run, **When** it is scored, **Then** its CVSS score equals its vector's CVSS 3.1 base score before the asset modifier.
2. **Given** that score is more than 1.0 from its category's default, **When** the file is rendered, **Then** the finding carries the category-default flag (S-3), the score is unchanged, and the run's status and exit code don't change because of it.
3. **Given** a run with such flags, **When** its summary prints, **Then** the flag is counted on its own line, apart from corrections and the other integrity flags (FR-2).

---

### User Story 2 — Each finding gets its own kind of score (Priority: P1 · PR 1) · N17(c), D-6

When findings are grouped by component, I want each category judged on its own, so a serious agentic finding doesn't take a minor logging finding's score.

**Why this priority**: 31 of 49 findings on the measured run took a score from another category.

**Independent Test**: On the `mermaid-agentic-app` finding set, route the scorer units. No NEW or UPDATED peer in a different scoring category from its primary takes the primary's assessment.

**Acceptance Scenarios**:
1. **Given** a NEW or UPDATED peer in a different scoring category from its primary, **When** the stage is planned, **Then** the peer goes to the scorer.
2. **Given** a NEW or UPDATED peer in the same scoring category, whose primary was freshly assessed in this run, **When** the stage is planned, **Then** the peer takes the primary's assessment, as today.
3. **Given** a NEW peer of a carried primary, **When** the stage is planned, **Then** the peer goes to the scorer.
4. **Given** a carried peer in a different category from its primary, **When** it is carried, **Then** it isn't flagged `divergent` for differing from its primary.
5. **Given** a group's text in `threats.md`, the risk scorer's references or the report, **When** it is read, **Then** nothing calls a group "the same underlying issue". The text says that grouped findings share a component and a related threat, and that each keeps its own category.

---

### User Story 3 — Exposure that follows the data (Priority: P1 · PR 1) · N17(b), #414, D-1, D-5

When a component takes input straight from outside, I want its reachability to say so, whatever its zone is called.

**Why this priority**: An internet-facing gateway scored as if it were deep inside the network, and a re-run of the same input moved 3 findings across a band.

**Independent Test**: Render `examples/ascii-web-api`'s committed `threats.md` from fixed scorer judgments. The API Gateway's reachability is at least 4.0, with a reason, and components with no outside input don't move.

**Acceptance Scenarios**:
1. **Given** a component in a zone that resolves to Trusted that is the destination of a Section 1 data flow whose source is Untrusted, **When** it is scored, **Then** it is scored from the Semi-Trusted baseline (5.5) and the further steps, and the reason is written beside the score.
2. **Given** the label `Trusted (sandboxed)`, **When** it is resolved, **Then** it gives Semi-Trusted.
3. **Given** a label that names two levels, such as `Trusted / Untrusted boundary`, **When** it is resolved, **Then** the less trusted level wins.
4. **Given** `Trusted (no public access)` or `Trusted - not internet-facing`, **When** it is resolved, **Then** the negated keyword doesn't count, and the label stays Trusted.
5. **Given** a label that matches no keyword, **When** it is resolved, **Then** it gives Semi-Trusted, unless the scorer stated Untrusted, and the output shows the label and the level chosen.
6. **Given** a `threats.md` with no Data Flows table, or a flow whose endpoint names no known component, **When** it is scored, **Then** nothing is raised for that flow, and the run gives one warning that counts the unmatched flows.
7. **Given** an External Entity that sits in no zone, **When** it is the source of a flow, **Then** it counts as Untrusted.

---

### User Story 4 — An upgrade that explains itself (Priority: P1 · PR 1) · FR-5, M-1

When I upgrade and re-run against my last baseline, I want any score that the new rules change to change once, with a reason, so I can tell a rule change from a change in my system.

**Why this priority**: Carried findings are most of a baseline run's output. Correcting them silently, or on every run, would break the trust that delta tracking is for.

**Independent Test**: Score the large fixture's baseline variants (legacy form; v4.48.5 to v4.48.7 renderer form) with the new build, then score again with the same architecture copy. The first run flags each change with its cause. The second run moves no carried score.

**Acceptance Scenarios**:
1. **Given** a carried finding whose baseline was written before this rule (S-2) and that stores a vector, **When** the baseline is carried, **Then** its CVSS score is recomputed from the vector without a bound, the bound is no longer stored, the finding stays UNCHANGED, and it is flagged `bound-removed` if the score moved.
2. **Given** a carried finding with no vector, **When** it is carried, **Then** it keeps its score and today's `unverifiable` flag.
3. **Given** a carried finding written before this rule that stores its reachability counts, **When** it is carried, **Then** its reachability is recomputed once from this run's resolved trust level and the stored counts, the level used is stored, and it is flagged `trust-rule` if the score moved.
4. **Given** a carried finding scored before v4.48.5 (no stored counts), **When** it is carried, **Then** it keeps its reachability and is flagged `rule-not-applied`, and these flags are counted on one line.
5. **Given** a carried cross-category peer that took its primary's score in an earlier release, **When** it can be identified (S-8), **Then** its borrowed values are kept and flagged with the primary's ID, and the bound and trust corrections still apply to it.
6. **Given** a second run on the upgraded build with an unchanged architecture copy, **When** the baseline is carried, **Then** no carried score moves.
7. **Given** a corrected finding whose band rises, **When** its review date is computed, **Then** it counts from the original scoring date, and the finding can be overdue at once.
8. **Given** an architecture copy that changed in lines naming a component, and that component's trust level or flows now differ, **When** its carried findings are scored, **Then** their reachability is recomputed from this run's level, and the flag says that the component's trust level or flows differ from the baseline (not that the rule changed).
9. **Given** a component whose NEW and carried findings use different trust levels (for example, an outside flow raised the NEW findings and the carried ones keep a stored lower level), **When** the run ends, **Then** one line names the component, says that the levels differ, and points to the re-scoring steps (S-16). *(FR-8.1, S-6)*
10. **Given** a baseline run folder with no architecture copy, or an unreadable one, **When** the baseline is carried, **Then** stored levels are carried after the one correction, no carried score moves for a reading difference, and one note says that text changes weren't checked. *(S-1, FR-5.2)*

---

### User Story 5 — A delta I can trust (Priority: P1 · PR 2) · N10, D-4, M-4

When I re-run tachi, I want UPDATED to mean that this finding changed, so I review only what moved.

**Why this priority**: Today two files disagree on when a carried finding is UPDATED, and the step meant to re-rate it can't see it.

**Independent Test**: Run the threat model on the large fixture's seeded-change variant against its baseline (SC-4).

**Acceptance Scenarios**:
1. **Given** an unchanged architecture copy, **When** the baseline is carried, **Then** no finding is a candidate, re-assessed or UPDATED, whatever the run's own descriptions say.
2. **Given** a component whose line in the architecture file is only reworded, **When** the baseline is carried, **Then** its findings are candidates, and the target is that none becomes UPDATED for that reason.
3. **Given** a change that affects a finding's threat, likelihood, impact or mitigation, **When** it is re-assessed, **Then** it is UPDATED and carries the new values and the reason.
4. **Given** a candidate that the agent judges no longer applies, **When** the verdicts are joined, **Then** the finding is RESOLVED, its reason and the change that caused it are recorded, and the run lists it by ID.
5. **Given** a candidate left out by the cap, a failure or the time limit, **When** the run ends, **Then** its status cell stays UNCHANGED, one warning counts it, and §8 Finding Lifecycle lists it as carried, not re-assessed.
6. **Given** any baseline run, **When** Phase 2 discovery runs, **Then** no brief holds a carried finding's text, ID or rating.
7. **Given** a changed line that names no known component, **When** the run ends, **Then** one warning quotes its line numbers.
8. **Given** a renamed component whose findings the agent judges unchanged, **When** the rows are joined, **Then** they stay UNCHANGED under the new name.

---

### User Story 6 — A likelihood I can explain (Priority: P1 · PR 2) · N9, D-3

When two agents rate similar threats, I want them to use the same scale.

**Why this priority**: No text says what makes a likelihood HIGH, MEDIUM or LOW, and ratings vary.

**Independent Test**: The drift test finds one rubric, in the shared severity file, and no agent stating its own scale. A seeded skewed finding set gives the calibration message, and a balanced set and a small set don't.

**Acceptance Scenarios**:
1. **Given** any of the 14 threat agents, **When** it rates a finding, **Then** it uses the one rubric in `severity-bands-shared.md`, and its own file points there and states no scale.
2. **Given** a baseline run, **When** `threats.md` is checked, **Then** the check reports likelihood counts for NEW and carried findings.
3. **Given** both groups hold at least 30 findings and their HIGH shares differ by at least 15 percentage points, in either direction, **When** the check runs, **Then** it prints the calibration message, the command's closing summary shows it, it changes no rating, and it doesn't change the run's status or exit code.
4. **Given** generated `AGP-` findings, **When** the counts are made, **Then** they aren't counted.

---

### User Story 7 — Labels that mean something (Priority: P2 · PR 2) · N11, D-7, M-2, M-3

When I filter by pattern or layer, I want the label to follow from the finding and component shown beside it.

**Why this priority**: Two pattern rules match almost any finding, layer keywords match inside unrelated words, and two runs of one example gave different tags. No score depends on these labels.

**Independent Test**: Run the shipped rules module twice on one inventory, finding set and baseline: the output is byte-identical. On `mermaid-agentic-app`'s recorded finding set, every finding gets `none`.

**Acceptance Scenarios**:
1. **Given** the same component inventory, findings and baseline, **When** the code runs twice, **Then** patterns and layers are identical.
2. **Given** `examples/mermaid-agentic-app`, **When** patterns are assigned, **Then** every finding gets `none` (M-3).
3. **Given** names such as "Object Storage", "Confirmation Dialog", "Login Service" or "Catalog", **When** layers are assigned, **Then** none matches by accident. "Audit Logger", "OAuth Provider" and "Authentication Service" keep their layers, and "LLM Agent Orchestrator" is L3.
4. **Given** an architecture that passes the multi-agent test, **When** `AGP-` findings are generated, **Then** whether each is added depends only on the architecture and on whether the baseline already carries one for that pattern, and new IDs continue above the baseline's high-water mark.
5. **Given** a system with one agent, its tool servers, and a multi-agent keyword in its description, **When** patterns are assigned, **Then** only R-02 can match, and the test records that case (S-15).
6. **Given** a baseline with a carried `AGP-` finding, and an unchanged architecture copy that no longer passes the multi-agent test because its other "agents" are tool or MCP servers, **When** the run ends, **Then** the finding is RESOLVED, its reason says that the system didn't change, and gives tachi's changed rule as a cause, and the run lists it by ID.

---

### Edge Cases

- **A baseline with no rules marker, or a malformed one,** counts as written before this rule (S-2).
- **A baseline with no architecture copy, or an unreadable one,** gives `unknown`, which counts as unchanged for scoring: stored levels are carried after the one correction, and one note says that text changes weren't checked (S-1).
- **A carried finding with both a real vector error and a removed bound** takes the error cause. One flag per kind and field (S-3).
- **A band change caused by asset tags and a rule change in the same run:** the rule-change treatment applies (S-4).
- **A component whose NEW and carried findings use different trust levels** (for example, the first post-upgrade run missed an outside flow, so the lower level was stored): one line per component says so and points to the re-scoring steps (S-6, S-16).
- **A carried peer whose primary is now RESOLVED:** it is scored like any carried finding. The borrowed flag, if any, keeps naming the old primary.
- **A legacy row that is out of range only because the rule wasn't applied** gets `rule-not-applied`, not also `input:reachability:out-of-range` (S-3).
- **A rename with an unchanged type and an unchanged, non-empty set of flow neighbours, matched one-to-one,** is treated as the same component. Two components with no flows are never matched (P-10).
- **A carried `AGP-` finding whose pattern's conditions no longer hold** becomes RESOLVED, with a reason that names the condition and says whether the architecture file changed, and is listed (S-15).
- **The re-assessment pass is cut off by its time limit** with some verdicts written: the written verdicts are used, and the rest are counted in the warning and listed in §8 (FR-15).
- **A verdict that fails validation:** only that verdict is dropped, and its candidate is counted in the warning and listed in §8. A return that can't be parsed, or that was cut off, drops its route's candidates the same way. The run doesn't fail (FR-15, PL-4).

## Requirements *(mandatory)*

Each FR keeps its PRD wording. Where the spec refines one, the refinement follows as a numbered sub-item, and the ruling that made it is named. FR-1, FR-3 and FR-11 use this spec's terms, and FR-11's delegated sentence ("The plan decides whether this warning alone changes the run's status") is replaced by FR-11.1.

### Functional Requirements: Scoring (PR 1)

**N13: the bound becomes a flag**

- **FR-1** *(PR1)*. The renderer doesn't clamp a score. Every freshly assessed finding is flagged when its CVSS score, before the asset modifier, is more than 1.0 from its category's default. The flag means "look at this". It isn't an error, and it doesn't make a run finish with warnings.
  - **FR-1.1** The flag is `divergent:cvss_base:category-default` (S-3). It goes on freshly assessed findings only: a carried finding doesn't get it, on its first post-upgrade run or later.
  - **FR-1.2** The clamp goes from every place that applies it: the renderer's fresh path, the stored-bound path for carried rows, the legacy own-category candidate, and the fixture generator's oracle.
  - *Acceptance:* **Given** fixture NEW findings in a category whose default is *d*, with vector scores *d* + 2.3, *d* + 1.0 and *d* − 0.9, **When** they are rendered, **Then** each CVSS equals its vector's score, only the first carries the flag, and the exact boundary (*d* + 1.0) carries none.
- **FR-2** *(PR1)*. The flag is common (67 of 171 findings, 39%, in the shipped score files), so the summary counts it on its own line, apart from corrections and the other integrity flags.
  - *Acceptance:* **Given** a run with 3 category-default flags and 2 corrections, **When** the summary prints, **Then** it shows the 3 and the 2 on separate lines, and the exit code is what it would be without the 3.

**N17(c): peers**

- **FR-3** *(PR1)*. A NEW or UPDATED peer takes its primary's assessment only when both are in the same scoring category and the primary was itself freshly assessed in this run. Every other NEW or UPDATED peer goes to the scorer.
  - **FR-3.1** The test sits in the one router that the planner and the renderer share, so they can't disagree (S-7).
  - *Acceptance:* US-2 scenarios 1 to 3.
- **FR-4** *(PR1)*. The divergence check applies only to a peer in its primary's category. The group stays visible, and text that calls a group "the same underlying issue" is corrected. Two limits are documented: same-category peers still share a score though their threats may differ, and the report's roadmap still lists peers under their primary.
  - *Acceptance:* US-2 scenarios 4 and 5. **Given** the sweep list in § Consequence scope, **When** the drift test runs, **Then** no listed file says "same underlying issue".

**Carried findings after the upgrade**

- **FR-5** *(PR1)*. The new rules correct a carried (UNCHANGED) finding's score **once**. The finding stays UNCHANGED, and the flag says that tachi's rule changed. Each change is flagged with its own cause and keeps the original scoring date. The column is chosen for each input, not for the file's version.

  | Rule | Where the baseline stores the input | Where it doesn't |
  |---|---|---|
  | Bound removed (FR-1) | Recompute from the stored vector, in the legacy form too, and stop storing the bound | No vector: keep the score and today's `unverifiable` flag |
  | Trust label and entry point (FR-6, FR-7) | When the baseline was written before this rule, recompute from this run's trust level and the stored counts, and store the level used | Keep the reachability, and flag that the rule wasn't applied |
  | Cross-category peer that took its primary's score in an earlier release (FR-3) | Keep the borrowed values and flag them, because new ones need a model's judgment. The first two rows still apply | The same, where the copy can be identified |

  Later runs carry the stored trust level. It is recomputed only when the architecture file changed and so did that component's trust level or flows, and then the flag's cause says so. A different reading of an unchanged file never moves a carried score. A peer that was scored on its own is never flagged as borrowed.

  - **FR-5.1** "Written before this rule" is decided from the baseline's rules marker (S-2).
  - **FR-5.2** "The architecture file changed" is decided by the architecture-change facts (S-1). `unknown` counts as unchanged.
  - **FR-5.3** After a real change, only a component that the changed lines name, or whose flow neighbour they name, is recomputed, and only when its trust level or flows differ from the baseline's, or it moved to another trust zone, which is then used and stored. Every other component keeps its stored level, and those kept are counted on one line (S-1; the architect's v1.3 concern).
  - **FR-5.4** Flag causes, their precedence and the retired `unchecked` flags follow S-3. Review dates follow S-4.
  - **FR-5.5** Borrowed scores are identified and remembered as S-8 says.
  - **FR-5.6** The release notes say how to have a kept finding scored again and what that costs (S-16).
  - *Acceptance:* US-4 scenarios 1 to 10.

**N17(b) and #414: trust and reachability**

- **FR-6** *(PR1)*. One resolver turns a trust label into a level, and the scorer's reference states the same rule. Keywords match whole words or listed stems, a negated keyword doesn't count, and the least-trusted reading wins. A closed qualifier list (at least sandboxed, isolated and restricted) turns Trusted into Semi-Trusted. For a label outside the three canonical values, the output shows the label and the level chosen.
  - **FR-6.1** The resolver lives in one shared module that PR 2's candidate step can import. The renderer's current resolver, the adapter's restatement and the fixture generator's copy go, or point to it (S-5).
  - **FR-6.2** A label that matches nothing resolves to Semi-Trusted (the reference's existing Step 3), shown with the label. A scorer's Untrusted for it stands (S-5).
  - *Acceptance:* US-3 scenarios 2 to 5, plus a table test of at least 20 labels covering the canonical values, stems, negations, qualifiers, two-level labels and no-match.
- **FR-7** *(PR1)*. The renderer scores a Trusted component as Semi-Trusted when it is the destination of a Section 1 data flow whose source is Untrusted. Replies from an outside service count. It computes this from `threats.md`, reading columns by name. An External Entity with no zone counts as Untrusted. The zone's name never changes.
  - **FR-7.1** The raise starts from the Semi-Trusted baseline, 5.5, and then applies the zone keyword, barrier and boundary steps (OQ-4).
  - **FR-7.2** On the 11 shipped threat models the raise matches the PRD's table (PRD FR-7): 0 to 2 components each.
  - *Acceptance:* US-3 scenarios 1 and 7; SC-3.
- **FR-8** *(PR1)*. The reason for a raise is written beside the score, and the scorer's reference explains the rule, so its barrier counts and rationale agree. Missing or unmatched flow data raises nothing and gives one run-level warning.
  - **FR-8.1** Where a component's NEW and carried findings use different trust levels, one line per component says so and points to the re-scoring steps (S-6; PM item 9).
  - *Acceptance:* US-3 scenario 6; US-4 scenario 9.
- **FR-9** *(PR1)*. Variance is measured on public or synthetic inputs: at least three fresh scorings of one committed `threats.md`, and at least three baseline-aware scorings of one fixture's NEW findings. The largest difference and the band changes are published with the run count, model and version, as the observed range and not a guarantee. The text says that it covers scoring, not the threat model's own variation, which also decides FR-7's raise.
  - **FR-9.1** The format follows S-9. The "±0.5 tolerance" reproducibility claim in the methodology text, the template and the formatting reference is replaced by the observed range, or by a pointer to it.
  - *Acceptance:* SC-8.

### Functional Requirements: Detection (PR 2)

**N9: likelihood**

- **FR-10** *(PR2)*. `severity-bands-shared.md` gains a rubric that defines each level by attacker access, preconditions and known techniques, with a tie-break. All 14 threat agents already read that file. Their inline factor lists become pointers to it, `schemas/finding.yaml` agrees, and a test checks that no agent states its own scale.
  - **FR-10.1** The tie-break is fixed by S-10. It has no built-in direction: no wording defaults to the higher level ("when in doubt, rate higher", "worst case"), and the drift test checks for it.
  - **FR-10.2** The six adapter copies that name "OWASP factors" point to the rubric too.
  - *Acceptance:* US-6 scenario 1.
- **FR-11** *(PR2)*. After the join, `check-threat-model.py` reports likelihood counts for NEW and carried findings on every baseline run. It warns when both groups hold at least 30 findings and their HIGH shares differ by at least 15 percentage points, in either direction. The plan confirms those numbers on the recorded runs. The message says that the difference may be legitimate, that older ratings may predate the rubric, and what to do. It never edits a rating or blocks a run. Generated `AGP-` findings aren't counted.
  - **FR-11.1** The message uses its own advisory channel and doesn't change the run's status or exit code (S-11; the PM's stated preference).
  - *Acceptance:* US-6 scenarios 2 to 4; SC-7.

**N10: the delta rule** (one unit: FR-12 to FR-16 ship together or not at all, and never before FR-10)

- **FR-12** *(PR2)*. One rule, stated in `baseline-correlation.md` and pointed to elsewhere: a finding is UPDATED only when a change affects its threat, likelihood, impact or mitigation. A change of layer, pattern or OWASP token alone doesn't count. The rule covers a renamed component, which today is always UPDATED.
  - **FR-12.1** `orchestrator.md` Phase 1a and ADR-018 point to the rule and keep no second statement.
  - **FR-12.2** A renamed component's findings stay UNCHANGED under the new name when the verdict is `unchanged` (S-12).
  - *Acceptance:* US-5 scenarios 2, 3 and 8.
- **FR-13** *(PR2)*. Code picks the candidates for re-assessment. If the architecture file matches the baseline's, there are none. Otherwise a component has changed when its type, its trust level or its flow neighbours differ, or when its name is in a changed line of the file. When a changed line names no known component, one warning quotes the line numbers, so the reader can check. A model's description alone never makes a candidate, because a model rewrites descriptions on every run. When the baseline has no copy of the architecture file, the type, trust level and flow neighbours decide, and one warning says that text changes weren't checked.
  - **FR-13.1** It reuses PR 1's architecture-change facts (S-1). Generated `AGP-` findings are never candidates.
  - *Acceptance:* US-5 scenarios 1, 2 and 7; SC-4(a) and (c).
- **FR-14** *(PR2)*. A separate pass, after Phase 2 and before the merge, gives each candidate to a typed agent by a fixed routing table. One STRIDE category has one agent; the AG and LLM categories have several, so the table names one for each case. Generated `AGP-` findings are never candidates. The agent returns "unchanged", "no longer applies", or the changed fields with a reason. "No longer applies" makes the finding RESOLVED, with the reason and the change that caused it (M-4). It adds no findings.
  - *Acceptance:* US-5 scenarios 3 and 4.
- **FR-15** *(PR2)*. The pass has its own input and verdict files and never writes among Phase 2's briefs and records. It has a fixed cap on agents and candidates, highest risk first. A candidate left out by the cap or a failure is counted in a warning and listed by ID in `threats.md` §8 (PM ruling, T046), and never fails the run. Every rating that the pass lowers and every finding that it resolves is listed by ID, with the old and new values. The orchestrator writes each agent's verdicts to the pass's return files, and a shipped script validates them into one checked file (plan PL-4). The joiner builds each UPDATED row from the baseline and the verdict. The pass has a time limit, and an agent that passes it counts as a failure.
  - **FR-15.1** A candidate that wasn't assessed keeps the UNCHANGED status cell, because the status set is closed. The warning and §8's "carried, not re-assessed" line carry the rest (S-14).
  - **FR-15.2** Carried text given to an agent is marked as data (FR-22).
  - *Acceptance:* US-5 scenarios 4 and 5; the edge cases on the time limit and a verdict that fails validation.
- **FR-16** *(PR2)*. On the large fixture at default effort, a live run stays under the 800k-token criterion that ADR-050 uses. The maximum-effort limit (#469) is unchanged, and the pass isn't claimed there. The risk scorer then scores UPDATED findings, as today.
  - *Acceptance:* SC-4(d) and the L6 live row's peak-context record.

**N11: patterns and layers**

- **FR-17** *(PR2)*. R-02 and R-04 each gain a finding-level condition, as R-01 did, and the other rules are checked for the same flaw. A tool or MCP server doesn't count as an agent in the multi-agent test. The example table in the rule file is corrected, and the test fixture that carries the example's name matches the example.
  - *Acceptance:* US-7 scenarios 2 and 5; SC-6.
- **FR-18** *(PR2)*. A component's **name** decides its layer. Its type and description are used only when the name matches nothing. Keywords use a word list with stems, not raw substrings. One tie-break covers a name that matches several layers, with a table of expected labels: "LLM Agent Orchestrator" is L3, Agent Framework, not L1 as today.
  - **FR-18.1** The tie-break: the keyword nearest the end of the name wins (S-15).
  - *Acceptance:* US-7 scenario 3, with a table of at least 25 names from the shipped examples.
- **FR-19** *(PR2)*. Shipped code assigns layers after Phase 1 and patterns when `threats.md` is joined, because finding text isn't on disk before then. The orchestrator authors no layer cell, pattern cell or Section 4b row. Carried findings take the code's layer. The rules live in one module, the tests import it, and it can't drift from the reference text unnoticed. This includes the components table and the Risk by MAESTRO Layer table, which the joiner fills and counts. There is one stored source for a component's layer, and every reader uses it.
  - **FR-19.1** A `threats.md` whose Section 1 has no MAESTRO Layer column keeps the layers on its findings' rows (PM ruling, T046).
  - *Acceptance:* US-7 scenario 1; SC-5. **Given** every layer reader named in research.md, **When** the drift test runs, **Then** each reads the one stored source.
- **FR-20** *(PR2)*. Whether an `AGP-` finding is added depends only on the architecture, and on whether the baseline already carries one for that pattern. IDs continue above the baseline's high-water mark. A carried `AGP-` finding keeps its pattern and isn't duplicated.
  - **FR-20.1** A carried `AGP-` finding whose pattern's architectural conditions no longer hold becomes RESOLVED with a reason that names its cause, and is listed with FR-15's list (S-15).
  - *Acceptance:* US-7 scenarios 4 and 6.

### Functional Requirements: All items (each PR for its own part)

- **FR-21** *(PR1, PR2)*. New flags use the existing kinds, join the closed vocabulary, and don't collide with another flag on the same field. `risk-scores.md` stays at schema 1.1.
- **FR-22** *(PR1, PR2)*. New readers use the shared strict loaders and size caps. No input text is used as a pattern, and output is escaped by the shared code. Carried text given to an agent is marked as data.
- **FR-23** *(PR1, PR2)*. Every place that states a changed rule is swept, with a drift test: skills, schemas, templates, the hand-kept adapter copy, the architecture documents and the fixture generator's own scoring.
- **FR-24** *(PR1, PR2)*. Every changed golden is attributed to a decision. Shipped examples are re-scored in #364's loop, after this bundle, so they are regenerated once. At delivery, the affected examples and expected changes are posted to #364.
- **FR-25** *(PR1, PR2)*. The release notes are binding, and each release's notes cover the items it ships (§ Release notes, per PR).

### Non-Functional Requirements

- **NFR-1 (Runtime).** New scripts and modules use only the standard library and run on Python 3.9 or later. They join `INSTALL_MANIFEST.md`, the orchestrator's list of permitted commands and the permissions documents.
- **NFR-2 (Compatibility).** Existing baselines load, in the renderer's form and the legacy forms (v4.48.4 and earlier; v4.48.5 to v4.48.7; and, for PR 2's tests, a baseline written by PR 1's release). No command, required input or output file is removed, and alert identity doesn't change.
- **NFR-3 (Determinism).** Every rule that code applies gives byte-identical output for identical inputs.
- **NFR-4 (Tests).** New modules join the gated list, with at least 80% line coverage on new code (Constitution VI). No pytest or extractor runs in the shared checkout (#365); tests run in the feature worktree or a scratch clone.
- **NFR-5 (Reference check lines).** Editing a file named in `STAGE_REFERENCES` or `REPORT_REFERENCES` updates its check line in the same commit.
- **NFR-6 (Init-baseline mirror).** An edit to an init-baseline target regenerates its mirror in the same commit.
- **NFR-7 (Public text).** No issue, PR, commit, release note or committed file names a private assessment target or includes report content from one. Evidence cites the shipped examples, the synthetic fixture and #397's public counts only.
- **NFR-8 (Live runs).** Each PR has one live baseline-aware run on its release candidate (Constitution VII): the scorer stage for PR 1, and the threat model followed by the scorer for PR 2. Live runs record the model, the effort set through both `--effort` and `CLAUDE_CODE_EFFORT_LEVEL`, and the per-response stop reasons (KB 27).

### Key Entities

- **Architecture-change facts**: for one baseline run, whether the architecture copy changed, and if so the changed line numbers and the known components each line names. Produced once, read by FR-5 (PR 1) and FR-13 (PR 2).
- **Trust resolution**: a label, the level it resolves to, the keywords that matched, and whether a qualifier, negation or no-match rule decided it.
- **Entry-point raise**: a component, the flow that raised it, its source, and the effective level used.
- **Rule-change flag**: kind, field and cause (S-3), on a carried finding, with the original scoring date kept.
- **Candidate**: a carried finding, its component, why it was selected, and its routed agent.
- **Verdict**: a candidate's ID, the outcome, any changed fields with old and new values, and the reason.
- **Layer assignment**: a component's name, the keyword that decided it, and its layer: one stored source.
- **Pattern assignment**: a finding, the rule that matched or `none`, and the inputs the rule read.

### Consequence scope

Every surface that states or depends on a changed rule. The plan sweeps each and attaches a drift test (FR-23).

| Rule | Surfaces (research.md has the passages) | PR |
|---|---|---|
| Bound removed (FR-1, FR-5) | `render-risk-scores.py`, `tachi_scoring.py`, `tachi_scoring_rules.py`; the risk-scoring `SKILL.md`, `cvss-vectors.md` (with its bounded-range table and the test that pins it), `asset-modifiers.md`, `severity-bands.md`; `risk-scorer.md`; `schemas/risk-scoring.yaml`; the `risk-scores.md` template; `docs/architecture/01_system_design/README.md` (init-baseline mirror); ADR-018; ADR-050; the fixture generator's `chain_tenths` and `legacy_check`; `test_cvss_category_defaults.py`; `test_tachi_scoring_rules.py` | PR1 |
| Peers (FR-3, FR-4) | `tachi_scoring_rules.py` router and divergence; `render-risk-scores.py` group text; `dispatch-rules.md`; the `threats.md` template; `severity-bands.md`; `risk-scorer.md` and its adapter; ADR-050; `baseline-correlation.md`'s "Score fresh with bounds" cell | PR1 |
| Trust and entry point (FR-6 to FR-8) | the renderer's resolver and reachability; `tachi_scoring.py` constants; `trust-zones.md`; `reachability-analysis.md`; the adapter's 2c restatement; the fixture generator's reachability copy | PR1 |
| Flags (FR-5, FR-21) | the closed vocabulary in both renderers, `tachi_parts.py`, the F-374 module-signature contract (amended), the test copies, the template's Flags column, ADR-050 | PR1 |
| Variance (FR-9) | methodology 5.6 in the renderer, the template, `output-formatting.md`, the fixture generator | PR1 |
| Rubric (FR-10, FR-11) | `severity-bands-shared.md`; the 14 agents; 6 adapters; `schemas/finding.yaml`; `check-threat-model.py`; `tachi-stage.py` `close_stage` | PR2 |
| Delta rule (FR-12 to FR-16) | `baseline-correlation.md`; `orchestrator.md` Phase 1a and 2; ADR-018; `join-threats-md.py`; `tachi_parts.py`; `tachi-stage.py`; `/tachi.threat-model`; the brief template; the `threats.md` template §8 Finding Lifecycle descriptions (UPDATED's "changed context" wording, and the new "carried, not re-assessed" line) | PR2 |
| Layers and patterns (FR-17 to FR-20) | `maestro-layers-shared.md`; `maestro-agentic-patterns-shared.md`; `orchestrator.md` Phase 3.6 and its part keys; `sections.json` keys; `join-threats-md.py`; `attack-chains.py`; `check-threat-model.py`; `tachi_parsers.py` layer readers; the pattern-synthesis tests and fixtures; ADR-020; ADR-026; ADR-050 (SV-2b, scoped by the PM's ruling) | PR2 |
| Install and CI (NFR-1, NFR-4) | `INSTALL_MANIFEST.md`; `docs/standards/CLAUDE_PERMISSIONS.md`; `.github/workflows/tachi-pytest.yml` (`paths:` and the run list in one commit) | PR1, PR2 |

## Success Criteria *(mandatory)*

### Measurable Outcomes

| ID | PR | Metric | Baseline → Target | Measured by |
|---|---|---|---|---|
| **SC-1** | PR1 | Freshly assessed findings whose CVSS score differs from their vector's, before the modifier | Any NEW finding outside ±1.0 → **0** | Offline, on every fixture; live, on L1 and L2 |
| **SC-2** | PR1 | NEW and UPDATED findings that take a score from another category | 31 of 49 on the measured run → **0**. Carried ones that can be identified are flagged and counted | Offline router test on `mermaid-agentic-app`'s finding set; live L3 |
| **SC-3** | PR1 | `ascii-web-api` gateway reachability, from the renderer on fixed judgments | In the Trusted range (1.0 to 4.0) → **at least 4.0, with a reason**. Components with no outside input don't move. One live run is recorded beside it | Offline render; live L1 |
| **SC-4** | PR2 | The delta rule on seeded changes | (a) Architecture file unchanged, whatever the run's descriptions say: **0 candidates**, by code. (b) A line that names a component is only reworded: its findings are candidates, and the target is **0 UPDATED**, recorded from a live run with the candidate count. (c) Every seeded real change that names a component (flow, trust level, type, control added, control removed) makes candidates, by code. One seeded change that names none gives the warning. (d) The agents' verdicts on (c) are recorded from the same live run. The fixture gains a baseline copy of the architecture file as a new variant | (a), (c) offline; (b), (d) live L6. If (b) isn't met live, it is reported as a known limit, not claimed |
| **SC-5** | PR2 | Pattern and layer output | Same inventory, findings and baseline: **byte-identical**. Across fresh pipeline runs: the same layer for a component whose name decides it. The rest are counted and published with the pattern variance, not promised | Offline twice-run test; live L5 |
| **SC-6** | PR2 | Findings on `mermaid-agentic-app` with a pattern other than `none`, on the recorded finding set | 14 or more → **0** | Offline |
| **SC-7** | PR2 | Ratings changed by the calibration check | n/a → **0**. A seeded skew gives the message; a balanced set and a small one don't | Offline |
| **SC-8** | PR1 | Observed re-run range (FR-9) | Unknown → **published**, with the run count | Live L1 (3 runs) and L2 (3 runs) |
| **SC-9** | PR1 | Carried findings whose score changes without a flag | 0 → **0**, except a rounding-only normalization, which is counted. A second run on the upgraded build, with an unchanged architecture file, moves **no** carried score | Offline, on every baseline form; live L2 |
| **SC-10** | PR1 | Band changes on the fixture, by category, up and down | Unknown → **reported**, with no target | Offline |

Live runs L0 to L6 are defined in feasibility-check.md, "Live runs". SC-7 is measured offline and observed at L6.

No criterion measures whether the rubric improves ratings: there is no ground truth here to measure it against (PRD §5, NG-7).

### Release notes, per PR (FR-25, binding)

Each release's notes cover the items it ships. Together they cover all eleven of FR-25's items.

| FR-25 item | PR 1's notes | PR 2's notes |
|---|---|---|
| 1. Which numbers move, which way, by rule and category | Yes: D-2 (both ways for S, T, R, I, D; only down for AG, LLM, E), D-1 (only up), D-5 (usually up, can lower), D-6 (either way) | Yes: re-rated findings are scored again |
| 2. Carried findings: recomputed, kept, flagged | Yes, with the flag table (S-3), using the plan's final strings (P-1) | Yes, for statuses, including carried `AGP-` findings that become RESOLVED when their pattern's conditions no longer hold, with the cause stated (S-15) |
| 3. SARIF severities, gates, SLAs and review dates can move; a finding whose band rises can be overdue at once; alert identity doesn't change | Yes | Yes: RESOLVED findings close their alerts, by an agent's verdict (M-4) or because an `AGP-` finding's conditions no longer hold (S-15). A renamed component's findings keep their alerts (the fingerprint is the finding ID) |
| 4. Patterns, layers, chains and the layer table can change; `AGP-` findings can appear | Says these don't change yet | Yes, including `AGP-` findings that can appear (M-2) or be resolved (S-15) |
| 5. What UPDATED means; what a run says about findings it couldn't re-assess | Says this doesn't change yet | Yes |
| 6. The rubric and the message, with no claim that new findings were under-rated | No | Yes |
| 7. The observed re-run range | Yes | Layer and pattern variance |
| 8. The cost | Yes (more scorer units for cross-category peers; RK-4) | Yes (the pass; FR-16) |
| 9. Known limits | Same-category peers share a score; the roadmap lists peers under their primary; carried findings scored before v4.48.5 keep their reachability; a raise missed on the first run after upgrading stays until the architecture changes (the per-component line and S-16's steps are the way out); the category-default flag shows only on the run that assessed the finding | Labels can differ between runs where the name doesn't decide; a candidate that wasn't re-assessed keeps UNCHANGED in its status cell and is listed in §8 (S-14); a changed line that names no component gives a warning, not a re-assessment; if SC-4(b) isn't met live, a reworded line can still make findings UPDATED |
| 10. What the other release changes | Yes: alerts, statuses and labels can move again in PR 2's release. An adopter who wants one round of changes can stay on v4.48.7 until PR 2's release | Yes: what PR 1's release changed |
| 11. What to do | Re-run `install.sh`; use the three canonical trust labels; how to have a kept finding scored again (S-16); expect the shipped examples to lag until #364 | Re-run `install.sh`; use the three canonical trust labels; expect the examples to lag until #364 |

The notes also say which `unchecked` flags from v4.48.5 are retired, what replaces each one, and which flags persist on later runs (S-3).

## Scope Boundaries & Split Valves

### In scope
FR-1 to FR-25, as split above.

### The split
- **PR 1, Scoring** (FR-1 to FR-9): SC-1, SC-2, SC-3, SC-8, SC-9 and SC-10. It needs no orchestrator run. Its draft PR (#489) says "Refs #488".
- **PR 2, Detection** (FR-10 to FR-20): SC-4 to SC-7. Build order: FR-10, then FR-17 to FR-20, then FR-12 to FR-16, with FR-11 beside them. The last PR closes #488.
- FR-1, FR-3 and FR-5 ship in the same release. FR-5, FR-22 and FR-25 are never cut.

### Split valves (feasibility check §6)
- **V1** (at `/aod.tasks`): drop FR-11. Maintainer decision (D-3).
- **V2** (before PR 2's first build wave): FR-17 to FR-20 go to their own issue. Maintainer decision (D-7).
- **V3** (after PR 2's first build wave): FR-12 to FR-16 go to a third PR under #488, as one unit. PM decides the timing; the maintainer decides if it leaves #488.
- V2 and V3 are alternatives.

### Out of scope
NG-1 to NG-8 (PRD §6): the rest of #424; the 9.2 ceiling, the weights and the band thresholds; new correlation rules; re-scoring the shipped examples (#364) and the PDF baselines (#365); scripting the near-duplicate check (#475) and the max-effort limit (#469); re-rating a whole baseline against the rubric; any claim that the rubric fixes the N9 skew; #397's hygiene items N1, N2, N6, N7 and N8. Also out: the ±0.5 zone-keyword matching in reachability, which stays as it is (P-3). It is the same class of defect as FR-18's substring matching, so a follow-up issue is opened at delivery.

## Rulings

Made in this spec. Each names the PRD point or reviewer item it settles. The PM confirms them at this spec's review.

- **S-1. One architecture comparison, shipped in PR 1.** *(PM For-spec 1, 10, 11; architect v1.3 concern and "no baseline copy".)*
  - A shared helper compares this run's architecture copy with the baseline run folder's copy, after normalizing line endings and trailing whitespace. It reports `unchanged`, `changed` (the changed line numbers, and the known component names each changed line contains, matched as whole words, case-insensitive), or `unknown` (either copy missing or unreadable).
  - FR-5 uses it in PR 1; FR-13 reuses it in PR 2, so the two can't disagree.
  - `unknown` counts as unchanged for scoring: stored levels are carried after the one correction, and one note says that text changes weren't checked. A test covers a baseline with no copy.
  - After a real change, FR-5 recomputes only a component that the changed lines name, or one of whose flow neighbours (in this run's or the baseline's Section 1) they name, and only when its trust level or flows differ from the baseline's, or it moved to another trust zone, which is then used and stored. Others keep their stored level and are counted.
  - The flag's cause says that the component's trust level or flows differ from the baseline, not that the architecture was redesigned, because after an unrelated edit the difference may be only the model's reading.
- **S-2. "Written before this rule" comes from the baseline's rules marker.** *(Architect v1.3; PL-1 at the plan review.)* A baseline `risk-scores.md` with no `<!-- tachi-scoring-rules: N -->` line, or a malformed one, or N below 2, was written before this rule. The one-time corrections apply to it, and to no later baseline. The marker replaces the version stamp, because the stamp's version doesn't change until release (plan PL-1).
- **S-3. Flag causes, precedence and retirements.** *(PM For-spec 3, 12; architect "Flag strings", "One flag per kind and field", "Legacy rows", FR-1's flag.)* Proposed strings, which the plan amends into the closed vocabulary (P-1):

  | Case | Flag | On later runs |
  |---|---|---|
  | FR-1, freshly assessed only | `divergent:cvss_base:category-default` | Not carried. Shown only on the run that assessed the finding |
  | Bound removed (FR-5 row 1) | `corrected:cvss_base:bound-removed` | Once, on the run that corrects it |
  | Trust label or entry point, once (FR-5 row 2) | `corrected:reachability:trust-rule` | Once |
  | After a real architecture change (S-1) | `corrected:reachability:trust-or-flows-differ` | Only on the run whose architecture change caused it |
  | Values that follow from a rule change (composite, band) | `corrected:<field>:rule-change` | With the cause it follows from |
  | Values that follow from a real architecture change (composite, band) | `corrected:composite_score:trust-or-flows-differ`, `corrected:severity_band:trust-or-flows-differ` | With the cause they follow from, so only on the run whose architecture change caused it |
  | No stored counts (scored before v4.48.5) | `unchecked:reachability:rule-not-applied`, counted on one line, and never together with `input:reachability:out-of-range` on that row | Every run, counted on one line |
  | Borrowed values kept (FR-5 row 3) | `unchecked:cvss_base:borrowed-primary=<ID>` (final form, plan P-1) | Every run, read back from the baseline (S-8) |
  | Retired | `unchecked:reachability:compound-trust-label` (its rows have no stored counts, so they now carry `rule-not-applied`) and `unchecked:cvss_base:bound-n17c` (no bound remains; S-8 replaces it) | n/a |

  Precedence, one flag per kind and field: an error cause (the stored value matches neither the old rule nor the new one) beats a rule-change cause, which beats an architecture-difference cause. Where the scorer's level is corrected to the label and the component is also raised, the existing `corrected:trust_level:trust-label` stays on `trust_level`, and `reachability` takes `trust-rule`: different fields, so no collision.

  The template's flag legend states the "On later runs" column, so a flag that disappears on a later run isn't read as a change in the finding. `divergent` now has two meanings, told apart by field: `cvss_base` (far from the category default) and `composite_score` (a same-category peer differs from its primary). The release notes say so. They also map each retired flag to what replaces it. `compound-trust-label` becomes `unchecked:reachability:rule-not-applied`: it appeared only on findings carried from before v4.48.5, which keep their reachability, and `--rescore` scores one under the new trust rule with its label shown *(PM correction, 2026-12-22)*. `bound-n17c` becomes `corrected:cvss_base:bound-removed`, plus `unchecked:cvss_base:borrowed-primary=<ID>` where the copy is identified (S-8). *(PM ruling at the spec review: S-3 accepted with this amendment.)*
- **S-4. Review dates when several causes apply.** *(PM For-spec 4; architect "Tags and a rule change in one run".)* One original scoring date is kept, one review date is computed from the final band, and every cause is listed in the flags. A band change that a rule change causes counts from the original scoring date, so it can be overdue at once (M-1). A band change from asset tags alone keeps ADR-050's ruling A. When both happen in one run, the band is first computed without the tag change: if the rule alone moved it, the rule-change treatment applies. The three cases are tested.
- **S-5. The trust resolver.** *(FR-6; architect "Labels that match nothing", "The resolver's home".)*
  - Canonical values: Trusted, Semi-Trusted, Untrusted, case-insensitive, with hyphen and space variants.
  - Keyword stems per level come from `trust-zones.md` 2c's table, matched as whole words or listed stems.
  - A keyword preceded within the same clause by `no`, `not`, `non`, `without` or `never` doesn't count.
  - The closed qualifier list (`sandboxed`, `isolated`, `restricted`) turns Trusted into Semi-Trusted.
  - When several levels remain, the least trusted wins.
  - A label that matches nothing resolves to Semi-Trusted (2c Step 3), and the output shows the label and the level. Where the scorer stated Untrusted for such a label, Untrusted stands, because the least-trusted reading wins (D-5). A scorer's Trusted is corrected to Semi-Trusted. FR-7's entry-point raise uses the resolver's level only, so it stays deterministic.
  - Otherwise the resolver's level is authoritative for scoring. Where the scorer's stated level differs, today's `corrected:trust_level:trust-label` applies.
- **S-6. The entry-point raise.** *(FR-7, FR-8, OQ-4; PM For-spec 9.)*
  - An Untrusted source is a component in a zone that resolves to Untrusted, or an External Entity in no zone.
  - Flow endpoints match components by name after case and whitespace normalization. An endpoint that matches nothing raises nothing and is counted in the one warning.
  - The reason beside the score names the flow's source and data.
  - Where a component's NEW and carried findings use different trust levels, one line per component says so and points to S-16's steps.
- **S-7. Same category means the same scoring category.** *(FR-3.)* The test compares the categories that the ID prefixes give. A primary counts as "assessed in this run" only when it went to the scorer in this run. A carried primary never passes its assessment to a peer.
- **S-8. Identifying a borrowed score.** *(PM For-spec 2; architect "Identifying old copies", "The borrowed-score flag must survive later runs".)*
  - Only in a baseline written before PR 1 (S-2): a carried peer in a different scoring category from its primary, in the baseline's own correlation groups, is borrowed when its stored vector, exploitability, scalability and reachability inputs all equal the primary's (renderer form), or its vector and its four stored scores equal the primary's (legacy form).
  - From PR 1 on, the flag is written, and later runs read it back from the baseline. Equal values are never used again, so an independent peer with equal values is never flagged.
- **S-9. The variance format.** *(FR-9.)* For each finding: the minimum and maximum CVSS and composite, and its band changes. For the run set: the count of band changes, N runs, the exact model ID, the effort (set both ways, NFR-8), the date, the tachi version and the input digest. The text calls it the observed range on that input, covering scoring only.
- **S-10. The rubric's tie-break.** *(FR-10.)* When a threat's evidence fits two levels, the dimensions decide in a fixed order: attacker access, then preconditions, then known techniques. The first dimension that separates the two levels wins. When no dimension separates them, the rating is MEDIUM, and the rationale names both levels weighed. Every adjacent pair includes MEDIUM, so this moves no rating in one fixed direction. The rubric's level definitions map to the OWASP Risk Rating factors (research.md), and the text says that the rubric is tachi's.
- **S-11. The calibration message is advisory.** *(FR-11; feasibility C-9; PM ruling at the spec review: accepted with amendment.)* It is printed, recorded in the stage record under its own key, and shown as a note in `/tachi.threat-model`'s closing summary, so a user who reads only the command's output sees it. The plan decides whether it also goes in `threats.md` §8. It doesn't change the run's status or exit code. The plan confirms the 30-finding and 15-point thresholds on the recorded runs (P-12).
- **S-12. Renames.** *(FR-12; architect "Rename".)* A renamed component's name is in a changed line, so its findings are candidates. A verdict of `unchanged` keeps them UNCHANGED, and the joiner writes the new component name from the candidate record, not the baseline's.
- **S-13. Candidates are carried findings on a changed component.** *(FR-13.)* Every carried, non-`AGP-` finding whose component changed (FR-13's test) is a candidate. A model's description never makes one.
- **S-14. Unassessed candidates.** *(FR-15; PRD US-4 criterion 4; architect "Unassessed findings".)* The status cell stays UNCHANGED, because the set is closed. The warning counts them. `threats.md` §8 Finding Lifecycle shows them on their own line, "carried, not re-assessed", with the count and IDs, so none reads as plain UNCHANGED where the delta is read. The run's record keeps the same list.
- **S-15. Layers, patterns and `AGP-` findings.** *(FR-17 to FR-20; architect "Tie-break", "Tool servers", "AGP- findings", "M-3's keyword exception".)*
  - **Layer tie-break:** the keyword nearest the end of the name wins.
  - **Tool servers:** a tool or MCP server is recognized by its own name rule, because the dispatch table records only `AG`.
  - **A carried `AGP-` finding** whose pattern's architectural conditions no longer hold (the multi-agent test, or the pattern's own precondition, such as an inter-agent flow or channel) becomes RESOLVED and is listed with FR-15's list. FR-20 makes these findings a function of the architecture under the current rules, so they leave when those conditions fail. The reason names the cause from the architecture-change facts (S-1). Every reason names the condition that no longer holds. When the architecture copy is unchanged, it says that the system didn't change, and that either tachi's rule changed (for example, tool and MCP servers no longer count as agents, M-3) or this run described the components differently. When the copy is `unknown`, it says that the file couldn't be compared. When the copy changed, it gives changed lines and says that tachi's rules can also be the cause (PM ruling, T046). This is a PM ruling derived from M-2 and M-3 (spec review, 2026-12-21). It is reported to the maintainer in PR 2's release-notes review, beside M-4, not as a new M-item.
  - **The keyword exception:** one agent with a multi-agent keyword passes the test, but only R-02 can then match. A test records that case.
  - **Each generation template** classifies to its own rule, and a test checks it.
- **S-16. Having a kept finding scored again.** *(PM For-spec 7.)* The release notes give the exact steps and the cost: the new score is a fresh model judgment, and if the band changes the review date counts from the original scoring date (plan P-11, PM plan review W-1). Whatever mechanism P-11 picks must keep the finding ID, because the SARIF fingerprint is the ID, so alert identity doesn't change. The steps are tested once. The plan picks the mechanism (P-11).
- **S-17. PR 1's baselines in PR 2's tests.** *(PM For-spec 5.)* A baseline written by PR 1's release joins PR 2's test set, beside the v4.48.5 to v4.48.7 forms and the legacy forms.

### Registered as plan inputs (the architect's domain; not ambiguities)

| ID | Input | PR |
|---|---|---|
| P-1 | The final flag strings, and the amendment to the closed vocabulary (F-374's module-signature contract and its copies), with S-3's "On later runs" column in the template's flag legend, so the legend and the contract agree | PR1 |
| P-2 | Where the level used and the raise's reason are stored, within schema 1.1 | PR1 |
| P-3 | A recompute uses the stored zone name for the ±0.5 keywords, not this run's, unless the component moved to another zone: then the new zone is used and stored. Zone-keyword matching is otherwise unchanged | PR1 |
| P-4 | Counts stored under the Trusted reading often land a recomputed finding on 4.0 beside a fresh sibling at 5.0 or 5.5. Expected: add a fixture row | PR1 |
| P-5 | The source of a component's trust level before Phase 2, since `inventory.json` zones hold none | PR2 |
| P-6 | The routing table, by OWASP reference for AG and LLM, with a stated default for each | PR2 |
| P-7 | The pass's limits (the architect proposes: one wave, at most 14 dispatches with one retry each, at most 200 candidates, about 20k tokens in the orchestrator) and a watch mode that polls the pass's own files | PR2 |
| P-8 | Building the RESOLVED row and its reason, and running the coverage gate after it | PR2 |
| P-9 | `sections.json`'s keys change with FR-19 | PR2 |
| P-10 | Matching a rename by type and flow neighbours, and today's rename test, whose key contains the name | PR2 |
| P-11 | The mechanism for S-16's re-scoring steps | PR1 |
| P-12 | Confirming FR-11's thresholds on the recorded runs | PR2 |
| P-13 | The verdict contract: the item forms, the layer source and the verdict file, written before PR 2's first build wave (feasibility check §9, item 4) | PR2 |
| P-14 | The gated module list and the CI wiring for each PR (`tachi-pytest.yml` `paths:` and run list in one commit) | PR1, PR2 |
| P-15 | The L0 control run, recorded before any rubric text lands (RK-9) | PR2 |
| P-16 | Whether a generated `AGP-` finding names a related specific finding (M-2's overlap), if it costs little | PR2 |

## Dependencies

| Item | Rule |
|---|---|
| #364 (examples re-key; blocks the next minor) | Runs after the last #488 PR (FR-24). Both #488 PRs are patches, so #364 doesn't block them |
| #365 (PDF byte-identity reds) | No test run in the shared checkout. Scratch clones or the feature worktree only |
| #396 (open draft PR) | Merges `main` in after #488 |
| #424 | FR-3 covers P3's cross-category part, and FR-7 covers P2's direct flows. Comment at delivery; it stays open |
| #469 | Unchanged. If TW-CTX fires at L6, #469's first step is a candidate cure, ruled by the PM |
| #477 | Its decision is recorded at FR-19. It closes only if its own criteria are met |
| ADR-018, ADR-020, ADR-026, ADR-050 | Amended (bound and delta rule; layers; patterns; peers, flags and SV-2b as the PM scoped it). ADR-012 and ADR-047 are checked |

## Assumptions

- **M-1 to M-4 stand as confirmed on 2026-12-21.** An overrule reopens the affected item only.
- **The architecture copy is the input's verbatim copy**, as `/tachi.threat-model` Step 1.4 writes it. Runs made outside that command may lack it, which S-1 treats as `unknown`.
- **The rules marker is written from PR 1's build on** (S-2, PL-1), so no version number needs to be known in advance.
- **The 11 shipped threat models are the public evidence base** for FR-7's table, FR-4's peer counts and SC-6. The private run behind #397 is cited only by the counts already public there.
- **N9's cause stays a hypothesis.** Nothing here pushes ratings up, and step 6 of the fix train is the control.
