---
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Round 1: 0 CRITICAL, 8 WARNING, 6 INFO, all FOLDED as worded (no PM re-review needed): release-notes items in T041/T081 (retired-flag map, divergent's two meanings, unknown-field sentence, v4.48.x layer sentence, Section 4c sixth surface, SC-5 variance source); close_stage copies advisories; threats-md pins; FR-9.1's four '±0.5 tolerance' sites; fixture generator's trust-label copy (FR-6.1); named tests for S-14's line, S-15's RESOLVED texts, FR-1/FR-2 acceptance; T076 counts SC-5 variance. Rulings carried; never-cut items protected; no scope creep; public safety present. Full review: .aod/results/product-manager-488-tasks.md"
  architect_signoff:
    agent: architect
    date: 2026-12-22
    status: APPROVED
    notes: "Round 1 CHANGES_REQUESTED (4 HIGH: F-374 contract pins without an owner, missing threat-model build files, unspecified layers/agp/plan/checked schemas, /2 fallout; 11 MEDIUM; 14 LOW). Round 2 CHANGES_REQUESTED (R2-H1: W1' base red from /2 forms before the joiner; folded by moving the forms into T059a). Round 3 CHANGES_REQUESTED (R3-H1: orchestrator.md inventory key list /2 must land with T086). The 3-round cap was reached and escalated to the maintainer, who on 2026-12-22 authorized applying R3-H1 verbatim plus one final check; final check APPROVED: one writer per file per wave holds and T048a's base has template, orchestrator and validator all at /2. Review: .aod/results/architect-488-tasks.md (Rounds 1-3, final check)"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-21
    status: APPROVED
    notes: "Round 1 CHANGES_REQUESTED (10 WARNING; TW-0 re-priced 7.9 d); revision by the team-lead author folded all three reviews (96 tasks). Round 2 (independent instance) APPROVED_WITH_CONCERNS, corrected projection 4.9/8.7/14.3; folded. Round 3 APPROVED: 98 tasks, projection 4.9 / 8.6 / 14.3 d central on the measured basis, PR 1 merging at 3.8; wave table, projection and critical path agree; T060 moved to O3 keeps the five-SBE cap and one writer per file per wave. TW-0 FIRED (8.6 > 7.5): maintainer answered 2026-12-22, keep full scope, no V1/V2 (T005a). Reviews: .aod/results/team-lead-488-tasks.md, team-lead-488-tasks-revision.md"
governance_escalation:
  date: 2026-12-22
  reason: "3 consecutive CHANGES_REQUESTED rounds on tasks.md (architect)"
  owner_decision: "Apply R3-H1 verbatim and run one final architect check; on approval, sign off"
tw0:
  fired: true
  projection_days: {floor: 4.9, central: 8.6, ceiling: 14.3}
  owner_decision: "Keep full scope (FR-1 to FR-25); no V1, no V2; V3 remains the build-time valve (2026-12-22)"
---

# Tasks: Scoring and Delta Rules (Feature 488)

**Input**: [spec.md](spec.md) (PM ⚠), [plan.md](plan.md) (PM ⚠, Architect ⚠), [contracts/pr1-scoring.md](contracts/pr1-scoring.md), [contracts/pr2-detection.md](contracts/pr2-detection.md), [data-model.md](data-model.md), [quickstart.md](quickstart.md), [research.md](research.md), [feasibility-check.md](feasibility-check.md)
**Tests**: required. Constitution VI requires them; NFR-4 and the contracts' §12 and §10 name them. Each PR's test modules are written before the code they test (test-first).
**Organization**: two PRs, both titled `fix(488):`.
- **PR 1, Scoring:** phases 1.x, user stories US1 to US4. Draft PR #489, "Refs #488".
- **PR 2, Detection:** phases 2.x, user stories US6, US7 and US5, in the plan's build order. Its PR says "Closes #488".

> **Definition of Done** (canonical bar = constitution VII), per PR, as plan.md's Constitution Check states it. The block was added at `/aod.deliver` (2026-12-26): `/aod.tasks` generated this file without it.
> 1. ✅ Pushed to Production — the PR squash-merged to `main`, and its `fix(488)` patch release published. PR 1 refers to #488, and PR 2 closes it.
> 2. ✅ Tested — every existing gate green on the PR and on `push:[main]`; red CI blocks the merge.
> 3. ✅ User Validated — one live baseline-aware run on each release candidate (NFR-8), recorded with its dispositions.

<!-- DOD-ACK -->

## Format: `- [ ] T### [P?] [US<n>?] (W<n> · <lane> · <agent>) <action> (<effort> d) — <exact file path(s)>`

- **[P]**: the task touches no file that another task in its wave touches, and depends on no incomplete task.
- **[US<n>]**: the spec's story: US1 scores, US2 peers, US3 exposure, US4 upgrade, US5 delta, US6 likelihood, US7 labels. Setup, foundational, gate and close-out tasks carry none.
- **Wave**: W0 to W3 for PR 1; W0′ to W5′ for PR 2. Lane D2's off-branch work for PR 2 runs during PR 1's W1 to W3.
- **Agent**: only names from `.claude/agents/_README.md`.
  - `tachi-*` agents are subjects under test, never assignees.
  - The team-lead assigns, and is never an assignee.
  - Gates go to `orchestrator`, which also integrates every wave.
- **Effort**: eng-days at the agent-orchestrated pace, on the plan basis. The measured-basis projection is under "Estimate and trip-wires".
- **`[MANUAL-ONLY]`**: a live run in a scratch adopter project, driven by `tester` in a Claude Code session.

## Review resolutions (tasks round 1)

Round 1: Architect CHANGES_REQUESTED (H-1 to H-4, M-1 to M-11, L-1 to L-14), Team-Lead CHANGES_REQUESTED (W-1 to W-10, I-1 to I-6), PM APPROVED_WITH_CONCERNS (W-1 to W-8, I-1 to I-6). All findings are folded. The architect's IDs T085 to T088 are kept. Where two reviews touch one task they are merged; on technical content the architect wins, and on sequencing and pricing the team-lead does.
- **T089 = T071a.** The architect's W1′ integration (M-8) and the team-lead's (W-3) are one task under the ID T071a, with the architect's V3 wording. T071 integrates W2′ only (0.15 d).
- **T049 is placed in three parts (I-2, extended).** The architect's content is kept in full: H-2's grammar, H-3's seven schemas (with `checked.json` as `tachi.reassess-checked/1`), H-4's `/2` readers, and M-9's fixed prompt. Placement is a sequencing call:
  - T049 (D1, W0′): inventory /2, `tachi.layers/1`, `tachi.agp-plan/1`, the advisory and count keys and the grammar (the item forms and sections/2 moved to T059a in round 2);
  - T049a (D4, W0′): the `/2` readers kept green;
  - T049b (D1, the first task of W1′): the pass schemas and `REASSESS_FIXED_PROMPT`, committed before D4's T063.

  The pass schemas cross lanes in W1′ only through T049b's hand-off to D4 (T062, T063), and otherwise in W2′ on T071a's base.
- **T086 goes to O3 in W0′, not D1.** Its files are disjoint from T049's, and T048a lands both in one commit.
- **`test_runtime_floor_374.py` in W0′.** X adds `REQUIRED_NOW` in T045, and D4 edits the file only on T045's commit (an in-wave hand-off, H4). This is the architect's first M-6 option, for this one file. W-10's "T049 starts from `main` beside T045" holds for every other file.
- **The `threats-md` pins.** The phase-1 pins go in T058, so they survive V3 (team-lead W-4). The pass pins and `close_stage`'s `advisories` go in T064 (architect M-5, PM W-4, team-lead W-4).
- **T082 follows the architect (M-11).** It runs after T083, on `main` in the deliver-stage docs commit, with both PRs' SHAs. The amendments are already Accepted at T048. The `WATCH_SECONDS_REASSESS` re-amend is split into T079 (the script) and T079a (ADR-050 and pr2 §5), as team-lead W-8 has it.
- **T024 is split into T024a and T024b (I-3).** M-3's S-8 work and L-8's reason line need T021, so they go in T024b. PM W-6's methodology 5.6 text goes in T024a.
- **T060 moves to W1′ (I-1).** Its `test_contract_text_374.py` pins move with it. T087 (O3, W2′) keeps the pins that T066 moves.
- **T008.** Architect M-10 is merged with PM W-6 and W-7. FR-6.1 asks for calls to the shared resolver, so M-10's "or restating" option isn't taken.
- **L-11.** Methodology 5.6 cites the variance guide by its repository URL. This adds no install surface.
- **L-7 and team-lead W-9.** T046 drafts in the ADR lane's own worktree, off PR 1's tip, and never in D2's (H9: one lane per worktree).
- **T048 is split in two.** T048 runs TW-ADR at W0′'s start, so no W0′ build task starts before the amendments are accepted. T048a integrates W0′ at its end and records T047 (L-8).
- **T003a is new.** The architect states the V2 cut set before T005a's question (PM I-6, team-lead W-2).

**Round 2.** Architect CHANGES_REQUESTED (R2-H1, R2-M1, R2-M2, R2-L1 to R2-L6) and an independent team-lead APPROVED_WITH_CONCERNS (R2-1 to R2-5, R2-I1, R2-I2) are folded:
- **R2-H1 takes option (b), the main session's binding choice: every wave's base commit stays green.**
  - `sections/2`, the item forms and the reference form move from T049 to the new T059a (D1, W1′). T059a lands in one commit with T059's joiner and its tests, the confinement `JoinRun` cases and the runtime-floor join world.
  - Fixture regeneration splits in two. T088 regenerates the inventory fixtures, and the new T088b (F, W1′) regenerates the `threats-md` fixtures after T059.
  - No known-red set is needed.
  - `test_chain_script.py` stays in W0′ (T049a, the architect's (a)), because it breaks on inventory `/2`, which stays in W0′ for T058. It isn't affected by the item forms.
  - The `sections` and item-key pins and `threat-model-records.md` go to O3 with T060, not D1 (a sequencing call, below).
- **R2-M1:** the architect's fix. `_component_layers` reads layers from the run's `threats.md`, and `attack-chains.py` uses the finding's own layer. No `layers.json` is read in W0′.
- **R2-M2:** the part of T086 that depends on T049b moves after it. T086 pins `layers` and `agp-plan` now, and T069 (W2′, after T049b) pins the five pass key sets.
- **T060 goes to O3 in W1′ (the team-lead's call).** Under (b), D1 would carry T049b, T059a, T059 and T060 in W1′, 1.43 d, which makes D1 pace the wave. O3, as W1′'s fifth SBE lane (the cap holds at five), takes `orchestrator.md`, `threat-model-records.md` and all of W1′'s `test_contract_text_374.py` pins. D4 paces W1′ again.
- **R2-L6 is adopted.** T048a pushes W0′'s commit, so TW-CI sees the `/2` cascade on its own. W1′ doesn't wait for that run.
- **The schedule takes the team-lead's R2-1 to R2-4 as written,** re-summed with this round's folds (W0′ 0.51, W1′ 1.28). T005a takes R2-5's wording.

**2026-12-23, T046 accepted (99 tasks, 25.75 d).** The architect's W0′ rulings and the PM's wording are in `contracts/pr2-detection.md`, which governs where a task words something differently. T044a is new. T045, T048a, T053, T056, T058, T062, T063, T065, T066, T069, T081 and T086 follow the contract, and the efforts of T049, T049b, T058, T062, T063, T065 and T066 are re-priced.

## Lanes and agents

**One writer per file per wave.** A lane owns its files only for the waves listed.

| Lane | Agent | Waves | Owns |
|---|---|---|---|
| G | `orchestrator` | every gate | Gates and trip-wire records (`test-results/gates.md`); wave integration by cherry-pick, staging explicit paths (T030, T048a, T071a, T071) |
| ADR | `architect` | W0, W2, W2–W3 (for PR 2, in its own worktree off PR 1's tip), W0′, W3′, W4′, W5′ | ADR-018, ADR-020, ADR-026, ADR-050; F-374's `contracts/module-signatures.md` amendment; `test-results/v2-cut-set.md`; checkpoints; in W4′, ADR-050 D6 and `contracts/pr2-detection.md` (T079a) |
| PM | `product-manager` | W0, W2, W3, W0′, W4′, W5′ | Rulings (`test-results/tw0-valves.md`, `test-results/rulings-pr2.md`); release notes; `docs/guides/RISK_SCORE_VARIANCE.md`; the P-12 record |
| X | `devops` | W0, W1, W3, W0′, W2′, W5′ | Pre-state; `tachi-install-fidelity.yml` lists and `paths:`; `tests/scripts/coverage-f374.ini`; `INSTALL_MANIFEST.md`; `docs/standards/CLAUDE_PERMISSIONS.md`; the init baseline; pushes, merges, releases, issues. In W0′: `tests/scripts/test_install_manifest_completeness.py`, and `tests/scripts/test_runtime_floor_374.py`'s `REQUIRED_NOW` (T045, before D4's hand-off). In W2′: `.claude/commands/tachi.compensating-controls.md` |
| S1 | `senior-backend-engineer` | W1 | `scripts/tachi_scoring_rules.py`, `scripts/tachi_scoring.py` |
| S2 | `senior-backend-engineer` | W1 | `scripts/render-risk-scores.py` |
| S4 | `senior-backend-engineer` | W1 | `scripts/tachi-stage.py`, `scripts/tachi_parts.py`, `tests/scripts/test_tachi_stage.py`, `tests/scripts/test_tachi_parts.py` |
| S3 | `senior-backend-engineer` | W1 | PR 1's text: scoring skill and references, `risk-scorer.md` and its adapter copy, `schemas/risk-scoring.yaml`, the `risk-scores` and `threats` templates, `dispatch-rules.md`, `baseline-correlation.md` (one cell), `.claude/commands/tachi.risk-score.md`, the system-design README, `part-file-contract-shared.md`, `tests/scripts/test_contract_text_488.py`, `tests/scripts/test_contract_text_374.py`, `tests/scripts/test_cvss_category_defaults.py` |
| T | `senior-backend-engineer` | W1 | Test-first modules: `tests/scripts/test_trust_resolver.py`, `tests/scripts/test_scoring_rules_488.py`, `tests/scripts/test_tachi_scoring_rules.py`, `tests/scripts/test_render_risk_scores.py`; `tests/tools/score_variance.py` |
| F | `tester` | W1, W0′, W1′ | `tests/scripts/generate_large_arch_fixture.py`, `tests/scripts/fixtures/large_arch/` (the inventory fixtures in `pr2-runs/` and `chain-cap/` in W0′; `pr2-runs/threats-md` and `threats-md-legacy` in W1′, T088b), `tests/scripts/test_fixture_374.py` |
| D2 | `senior-backend-engineer` | W1–W3 (off-branch), W1′ | `scripts/tachi_maestro_rules.py`, `tests/scripts/test_maestro_rules.py`; then, in W1′, the layer and pattern references, the layer readers (`tachi_parsers.py`, `attack-chains.py`, the two extractors, `render-risk-scores.py`), their tests and moved goldens (`test_tachi_parsers.py`, `test_chain_script.py`, `test_threats_sarif.py`, `test_render_compensating_controls.py`, `test_render_risk_scores.py`, `test_extract_report_data.py`, `test_extract_infographic_data.py`), the pattern tests, and `.github/workflows/tachi-install-fidelity.yml` (T057) |
| D1 | `senior-backend-engineer` | W0′, W1′, W2′ | `scripts/tachi_parts.py`, `tests/scripts/test_tachi_parts.py`, `scripts/join-threats-md.py`, `tests/scripts/test_threats_md_join.py`; in W1′ also `tests/scripts/test_runtime_floor_374.py` (the join world) and `tests/scripts/test_write_confinement.py` (the `JoinRun` cases) (T059a); `.claude/agents/tachi/orchestrator.md` in W2′ |
| D3 | `senior-backend-engineer` | W1′ | `severity-bands-shared.md`, the 14 threat agents, 6 adapters, `schemas/finding.yaml`, `scripts/check-threat-model.py`, `tests/scripts/test_threat_model_checks.py`, `tests/scripts/test_likelihood_rubric.py` |
| D4 | `senior-backend-engineer` | W0′, W1′, W2′ | W0′ (T049a): `scripts/check-threat-model.py`, `scripts/attack-chains.py`, `tests/scripts/test_runtime_floor_374.py` (after T045; its inventories, not its join world), `tests/scripts/test_tachi_stage.py`, `tests/scripts/test_chain_script.py`. W1′ and W2′: `scripts/tachi-stage.py`, `tests/scripts/test_tachi_stage.py`, `tests/scripts/test_reassessment_pass.py`; `scripts/check-threat-model.py` and `tests/scripts/test_threat_model_checks.py` in W2′ |
| O3 | `senior-backend-engineer` | W0′, W1′, W2′ | W0′ (T086): `.claude/agents/tachi/orchestrator.md` (the inventory key list), `dispatch-record-brief-shared.md`, `part-file-contract-shared.md`, F-374's `part-files.md`, `test_contract_text_374.py`, `test_contract_text_488.py`. W1′ (T060): `.claude/agents/tachi/orchestrator.md`, F-374's `threat-model-records.md`, `test_contract_text_374.py`. W2′, PR 2's text: `baseline-correlation.md`, `/tachi.threat-model`, `dispatch-record-brief-shared.md`, `finding-format-shared.md`, `output-schemas.md`, the `threats` template, `dispatch-rules.md`, `test_contract_text_488.py`, `test_contract_text_374.py` (T087) |
| L | `tester` | W0, W2, W4′ | Live records under `specs/488-scoring-delta-rules/test-results/` |
| L′ | `tester` | W2, W4′ | W2: `specs/488-scoring-delta-rules/test-results/live-L1.md`, `live-L3.md` (T033, T034, beside L2). W4′: `live-L5.md` (T076, beside L6) |
| E2E | `tester` | W2, W3′ | Offline end-to-end records |
| REV | `code-reviewer` | W2, W3′ | Review records |
| SEC | `security-analyst` | W2, W3′ | Security scan records |
| FX | `senior-backend-engineer` | W2, W3′ (a HIGH only), W4′ | Conditional fix lanes, in the files a finding names; `scripts/tachi-stage.py` in W4′ (T079) |

**Binding override for the `tester` lanes F, L and E2E:** output is pytest under `tests/scripts/` or a markdown record. It is never Gherkin, `.feature` files or `tests/features/`.

**Cap:** at most five `senior-backend-engineer` lanes in flight at once. In W1, D2 starts when S4 returns and T005a's answer allows it. W0′ runs three (D1, D4, O3), W1′ five (D1 to D4 and O3) and W2′ three (D1, D4, O3).

**In-wave hand-offs** (H4). The only exception to one writer per file per wave: `tests/scripts/test_runtime_floor_374.py` goes from X (T045) to D4 (T049a) in W0′. Committed slices that another lane reads mid-wave:
- T011, T013, T016 and T021 (S1 to S2 and S4);
- T016, to T008's routing part, if the oracle calls `route_scorer_units` rather than restating FR-3;
- T007's decision-table cases (T to S1);
- T049b (D1 to D4's T062 and T063);
- T056's `component_layers` (D2 to D3's T053), and its `parse_finding_layers` (D2 to D4's `_finding_layers` tests, in T063's slot);
- T059a and T059's commit (D1, W1′), to D4's `test_tachi_stage.py` section manifests (in T063's slot) and to F's T088b;
- T061 (F to D4);
- T064's `threats-md` pins (D4 to D1, W2′);
- T066's moved orchestrator lines (D1 to O3, W2′, for T087).

## Hygiene rules (every task)

- **H1, no gated run in the main tree.** No pytest, extractor or renderer runs in the shared checkout (#365). Runs happen in the feature worktree or a scratch clone of the committed tip, and `/aod.build` runs with `--no-tests`. After any agent returns, check `git status`, and discard any stray change under `examples/**`.
- **H2, explicit staging.** Stage explicit paths only; never `git add -A` or `git add .`.
- **H3, the init baseline.** An edit to `docs/architecture/01_system_design/README.md` or `docs/INSTITUTIONAL_KNOWLEDGE.md` regenerates `tests/fixtures/init-baseline-tree/` in the same commit, with `tests/fixtures/regenerate-baseline.sh`.
- **H4, no commit mid-write.** The pre-commit hook stashes unstaged files, so agents never commit. The orchestrator commits once every lane of the wave has returned. For a mid-wave hand-off, it commits the returned task's paths on that lane's branch, in that lane's own worktree.
- **H5, commit before gating; one push per wave.** Harnesses clone the committed HEAD. Never push a records-only commit alone, because every push reruns the about-40-minute matrix.
- **H6, lock-step wiring (KB 3).** A test module, its `paths:` entries and its invocation line land in one commit. A new shipped module lands with `INSTALL_MANIFEST.md`, the import-gate allowance and the coverage include list.
- **H7, reference check lines (NFR-5).** Editing a file in `STAGE_REFERENCES` or `REPORT_REFERENCES` updates its check line in the same commit. `tests/scripts/test_reference_paths.py` prints the value.
- **H8, public hygiene (NFR-7).** No private target name, local path or real report content in any task output, record, commit, PR body or release note.
- **H9, worktrees.** Each lane works in its own worktree off the wave's base, and is integrated by cherry-pick. No lane switches branches in the shared checkout.
- **H10, before any merge or push to `main`.** The branch is current, and `main` equals `origin/main` by a full-tree diff (KB 18).
- **H11, issues.** Export `AOD_REPO=davidmatousek/tachi` and dry-run titles before filing. Check `.aod/memory/github-project.json` against the live board before any board command (#464).
- **H12, coverage counts in-process runs.** Gated tests drive entries through `tests/conftest.py`'s loader and `main(argv)`.
- **H13, live runs.** Set both `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium`, and check one agent's effort early. Record the model, the effort and the per-response stop reasons (KB 27). At most two attempts per row (TW-L).

## Estimate and trip-wires (evaluated at `/aod.tasks`, 2026-12-21; re-priced after tasks review round 1)

**Re-baseline.** The feasibility check priced the PRD at 6.5 days central (floor 4.0, ceiling 11.5), on the measured basis. The plan review added scope that the check didn't price, all inside the PRD's FRs:
- §7a's outcome proof in the joiner: +0.40 effort-days;
- the reassess watch mode and return files: +0.20;
- `--rescore` with W-1's clock: +0.25;
- the pinned scorer inputs and `persisted_flags`: +0.15;
- the summary notes and the advisory channel: +0.10;
- the extra tests these need: +0.20.

That is +1.30 effort-days. At the check's duration ratio of 0.45, it adds +0.6 days.

**Re-price at the tasks review (round 1).** The central is now the sum of the wave windows below, plus the 0.65-day plan stage.
- **Code waves** are converted from their plan-basis chains at the factor the first draft used for that wave: 0.69 for PR 1's W1, and 0.92 for PR 2's W0′ to W2′. W0 and W2 are priced at their plan-basis chains, like the other live and close-out waves.
- **Live and close-out waves aren't deflated.** #374 underpriced its live fallout.
- **The review fixes add 3.45 effort-days** on the plan basis (84 tasks and 21.25 d became 96 tasks and 24.70 d in round 1; rounds 2 and 3 bring it to 98 tasks and 24.96 d):
  - architect H-1 to H-4 and M-1 to M-11: T085 to T088, T071a, and the widened T008, T011, T012, T024 (now T024a and T024b), T045, T049, T056, T058, T064 and T068;
  - PM W-1 to W-8: T007, T008, T024, T025, T027, T028, T041, T043, T065, T076 and T081;
  - team-lead W-2, W-4 and W-8: T005a, T053, T054 and T079a;
  - and T003a and T048a.
- **Placed as the reviewers wrote them, the fixes add 1.38 days** to the central. Most of that is W0′: T049, T086 and the readers all sit on D1 in series, which makes W0′ 1.36 days.
- **The re-sequencing recovers 1.17 days:**
  - T049 splits into T049, T049a and T049b, and T086 moves to O3 (W0′: 1.36 → 0.64);
  - I-1, T060 into W1′ (W2′: 1.33 → 0.98);
  - I-3, T024 split (W1: 1.62 → 1.52).

| | Floor | Central | Ceiling |
|---|---|---|---|
| Feasibility check | 4.0 | 6.5 | 11.5 |
| Plan additions | +0.35 | +0.60 | +1.10 |
| Task-structure re-price (team-lead W-1, W-5: W1 +0.30, W2 +0.15, W1′ +0.10, W4′ +0.20, over the first draft's 7.15 of summed windows) | +0.15 | +0.75 | +0.40 |
| *Team-lead review figure* | *4.5* | *7.9* | *13.0* |
| Review fixes as the reviewers placed them | — | +1.38 | — |
| Re-sequencing (T049 split three ways, T086 on O3, I-1, I-3) | — | −1.17 | — |
| Net of the two (floor and ceiling at the plan additions' ratios, 0.58 and 1.83) | +0.12 | +0.21 | +0.38 |
| *Round 1 figure* | *4.6* | *8.1* | *13.4* |
| Schedule corrections (team-lead round 2: W0 +0.05, W2 +0.30, W2′ +0.10, W4′ +0.10; floor and ceiling at 0.58 and 1.83) | +0.32 | +0.55 | +1.01 |
| Round 2 folds (R2-H1's moves out of T049 into T059a; T060 to O3: W0′ 0.64 → 0.51, W1′ 1.22 → 1.28) | −0.04 | −0.07 | −0.13 |
| **Projection (measured basis)** | **4.9** | **8.6** | **14.3** |
| PR 1 merges at (plan stage + W0 to W3) | 2.2 | 3.8 | 6.4 |

**TW-0** (projection above 7.5 days): **fired**, at 8.6 days against 7.5. It fired at the team-lead's tasks review, and the re-sequencing doesn't bring it back. Without the architect's fixes, I-1 to I-3 would have brought the central to about 7.45. With them, the best order of the work is 8.6, and the fixes are real work that can't be cut. On this schedule neither V1 nor V2 brings the central under 7.5 (T003a); the question is scope against risk, not against time.
- **T005a:** the PM asks the maintainer about V1 and V2 now, with T003a's V2 cut set.
- **What the answer gates:** D2's T043 and every PR 2 wave.
- **PR 1 isn't held.** Its W1 starts at T005 as planned.
- **T048:** records the answer, and re-checks TW-0 on PR 1's actuals.

**Re-checked 2026-12-23 on PR 1's actuals (team-lead):** TW-0 doesn't fire. The projection is 3.9 / **6.1** / 9.5 days, with 99 tasks and 25.75 effort-days. PR 2's windows are now W0′ 0.60, W1′ 1.38, W2′ 1.20, W3′ 0.40, W4′ 1.30 and W5′ 0.20, 5.08 in all. They replace the PR 2 rows of the table below. T048 records it.

**Trip-wires and the tasks that evaluate them**

| ID | Evaluated at | Trigger | Action |
|---|---|---|---|
| TW-0 | T005a (fired at the tasks review), T048 | The projection is above 7.5 days | The PM asks the maintainer about V1 and V2. The answer gates T043 and every PR 2 wave, and PR 1 isn't held |
| TW-ADR | T005, T048 | An amendment or a contract for the PR isn't accepted | That PR's first build wave doesn't start on the affected files |
| TW-SC9 | T032 | SC-9's second run moves a carried score | Stop PR 1's merge; architect ruling |
| TW-ESC | T071a | A W1′ lane more than 50% over, or more than 4.0 days left | V3: FR-12 to FR-16 become a third PR, ruled by the PM before any W2′ lane starts |
| TW-CTX | T077 | L6's peak context above 800,000 tokens, or any compaction | Stop; architect and PM. Lower P-7's cap first, then V3 |
| TW-L | every live row | A second failed attempt | No third attempt; record and rule |
| TW-CI | every push | A red push whose cause is unclear | `debugger` root-causes it before the next push |

## Wave windows (central, measured basis)

| PR | Wave | Window (d) | Plan-basis chain (d) | Longest chain |
|---|---|---|---|---|
| 1 | W0 | 0.35 | 0.35 | T003 → T005. T004 then T003a run in a second architect session; T001, T002 and T005a (after T003a) run beside |
| 1 | W1 | 1.52 | 2.20 | S2 from T011's commit (0.55): T019 → T015 → T024a → T017 → T024b (1.40 d serial, ends 1.95), then T030. S1's T010 → T011 → T013 → T016 → T021 ends at 1.50, so T013, T016 and T021 are never binding (S1 float 0.15 d) |
| 1 | W2 | 1.05 | 1.05 | T031 → T032 (L2, with SC-9's second run) → T035 (L4) → T039 (the priced fix lane) → T040. L1 and L3 run in a second tester session (L′) |
| 1 | W3 | 0.25 | — | T042 (T041 is drafted during W2) |
| 2 | W0′ | 0.51 | 0.55 | T048 (TW-ADR) → T049 (D1, from `main`, 0.40) → T048a (integration and push). T045 (X), T049a (D4), T086 (O3), T088 (F) and T047 (PM) run beside |
| 2 | W1′ | 1.28 | 1.39 | D4: T058 → T062 (after F's T061 and D1's T049b) → T063 (1.29), then T071a. D1: T049b → T059a → T059 (1.00, one commit). O3: T060. D2: T055 → T056 → T057. D3: T052 → T050 → T051 → T054 → T053. F: T061 → T088b |
| 2 | W2′ | 1.08 | 1.17 | D1: T065 → T066, then O3's T087 (the pins T066 moves, H4), then T071. D4: T064 (its pins first, H4) → T067. O3: T068 → T069, then T087. X: T070 |
| 2 | W3′ | 0.40 | — | T072, with T073 to T075 beside |
| 2 | W4′ | 1.30 | 1.30 | T077 → T078 (the PM's rulings, which T079 applies) → T079 → T080. T076 runs in a second tester session (L′); T079a runs beside T079; T081 is drafted |
| 2 | W5′ | 0.20 | — | T081 → T083, then T084; T082 follows T083 on `main` |
| | **Sum** | **7.94** | | Plus the 0.65-day plan stage = **8.59** central (team-lead round 2 stated 8.66 before this round's W0′ and W1′ folds) |

---

## Phase 1.1: Setup (W0)

- [X] T001 (W0 · X · devops) Record the pre-state in a scratch clone of the branch tip. Run the `f374-offline` module list and `tachi-pytest.yml`'s gated list, and record the literal pass, fail and skip totals and the known failures, which are the baseline for "unchanged" (0.15 d) — specs/488-scoring-delta-rules/test-results/prestate.md
- [X] T002 [P] (W0 · L · tester) [MANUAL-ONLY] L0 control (P-15, RK-9). With v4.48.7 installed in a scratch adopter, run `/tachi.threat-model` twice on copies of `examples/mermaid-agentic-app`. Record the likelihood distribution (NEW and all), layers, patterns, model, effort and stop reasons. This must land before any rubric text exists on any branch (0.30 d) — specs/488-scoring-delta-rules/test-results/live-L0-control.md
- [X] T003 [P] (W0 · ADR · architect) Amend for PR 1:
  - ADR-018: the bound becomes a flag;
  - ADR-050: D2's bound row; D3's pinned `risk-score` inputs; D9's one-time corrections and rules marker; D10's carried CVSS decision table; the closed vocabulary note widened to the new causes; same-category peers; the retired flags with their successors.

  Mark each amendment Accepted (0.30 d) — docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md, docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md
- [X] T004 [P] (W0 · ADR · architect) Amend F-374's contract in place, with a dated note: the flag vocabulary (pr1 §1, with "On later runs"); the persisted-inputs format (`reachability.raised_by`; `score_bounds` as legacy and read-only); `route_scorer_units(..., rescore=...)`; `BaselineRow.persisted_flags`; the `risk-score` count keys (0.15 d) — specs/374-large-architecture-pipeline-resilience/contracts/module-signatures.md
- [X] T003a [P] (W0 · ADR · architect) The V2 cut set, for T005a's question. State which of T043, T044 and T055 to T060 leave with FR-17 to FR-20 if V2 is taken. State also what US5 keeps for T063 and T065: at least `route`'s closed data (`ROUTE_NAMES`, `TOKEN_ROUTES`) and the `layers.json` and `agp.json` reads (plan M-6). Do this after T004, in the second architect session. State V2's saving on this schedule: the duration it takes off PR 2's critical path (W0′ to W2′) and the effort-days it removes (0.05 d) — specs/488-scoring-delta-rules/test-results/v2-cut-set.md
- [X] T005 (W0 · G · orchestrator) TW-ADR for PR 1: T003 and T004 accepted; M-1 confirmed (2026-12-21) (0.05 d) — specs/488-scoring-delta-rules/test-results/gates.md
- [x] T005a [P] (W0 · PM · product-manager) **ANSWERED 2026-12-22 by the maintainer, at the plan stage: keep full scope (FR-1 to FR-25); neither V1 nor V2 is taken. V3 stays the build-time valve. T043 and the PR 2 waves are not held by TW-0, and T003a's cut set is no longer needed for this question.** TW-0 fired at the tasks review (8.6 d against 7.5). Ask the maintainer about two valves, giving each valve's saving on this schedule, from T003a:
  - V1, which drops FR-11: T047's thresholds, T052's advisory cases, T053's advisory and T054's advisory cases. It saves no duration: D3 isn't on W1′'s path;
  - V2, which moves FR-17 to FR-20 to their own issue, with T003a's cut set. It saves effort (T003a's figure) and L5's layer record, but little or no duration: D4 and D1 pace PR 2 on US5's work, which V2 keeps.

  Say plainly that neither valve brings the projection under 7.5 days, and that V3, ruled at T071a, is the only valve that shortens PR 2. Ask for the answer by T030, so D2 can finish off the path. The answer gates T043 and every PR 2 wave. It doesn't hold PR 1's W1. Public text only (H8) (0.05 d) — specs/488-scoring-delta-rules/test-results/tw0-valves.md

## Phase 1.2: Foundational (W1, tests first)

**W0 rulings (architect, 2026-12-22).** `contracts/pr1-scoring.md` opens with them, and it governs where a task words an interface differently. Four tasks move as a result:
- T010 puts `category_default_gap` in `scripts/tachi_scoring.py`, and `_LEGACY_BOUNDS` is a literal table.
- T011 also lands `effective_trust_level`, `reachability_score`, `name_key`, `flow_neighbours`, `BaselineRow.raised_by`, and `"architecture.md"` in `BASELINE_FILE_NAMES` (from T021, because T022 needs it).
- T013 also lands `derived_cause`, and `cvss_chain` loses `score_bounds`.
- T025 asserts the non-canonical label in Section 3 only. The contract's pin table names the lane that moves each existing test pin.

- [X] T006 [P] (W1 · T · senior-backend-engineer) Test-first: the resolver's table of at least 20 labels. It covers canonical labels, stems, negations, qualifiers, two-level labels, no match, every US-3 example and W-6's Untrusted case (pr1 §3) (0.20 d) — tests/scripts/test_trust_resolver.py
- [X] T007 [P] (W1 · T · senior-backend-engineer) Test-first: pr1 §12's cases:
  - the carried CVSS decision table, step by step;
  - §1's precedence (one flag per kind and field; `rule-not-applied` suppresses `input:reachability:out-of-range`), and the two retired flags read without error and dropped;
  - §2, including a higher marker;
  - §4 and §4a;
  - §5: the line filter, the 20,000-line limit and `unknown`;
  - §6, row by row;
  - §7 and §8;
  - §9's four cases through `_carry`;
  - §10's five tests;
  - SC-1, and SC-9's second render;
  - FR-7.2 over every shipped `examples/*/threats.md`;
  - FR-1's acceptance: vector scores *d* + 2.3, *d* + 1.0 and *d* − 0.9 render as their vectors' scores, and only the first carries `divergent:cvss_base:category-default`;
  - FR-2's acceptance: 3 category-default flags and 2 corrections print on separate lines, and the exit code equals the run's without the 3 (US-1 #2, #3).

  The decision-table cases are committed first, on T's branch, by about 0.5 d, so S1's T013 can start (H4) (0.55 d) — tests/scripts/test_scoring_rules_488.py
- [X] T008 [P] (W1 · F · tester) Update the fixture oracle and add a variant:
  - remove the generator's clamp (`chain_tenths`, `legacy_check`);
  - add the `rules-upgrade` variant beside the pinned set: legacy form, v4.48.5 to v4.48.7 renderer form, a borrowed cross-category peer, a baseline without `architecture.md`, and P-4's 4.0-beside-5.5 row;
  - after T011's checkpoint, the oracle applies S-5's resolver, FR-7's raise and FR-3's same-category routing. The generator's own trust and reachability copy (`REACH_*`, `reach_value` and its compound-label flag) is replaced by calls to `tachi_scoring_rules.resolve_trust_label` and `entry_points`, and the generator writes no retired flag (FR-6.1, S-3; architect M-10, PM W-7);
  - the oracle's methodology text matches the renderer's new 5.6 wording (FR-9.1, PM W-6);
  - attribute every moved pinned byte to a decision (FR-24) (0.60 d) — tests/scripts/generate_large_arch_fixture.py, tests/scripts/fixtures/large_arch/rules-upgrade/, tests/scripts/test_fixture_374.py
- [X] T009 [P] (W1 · T · senior-backend-engineer) Write the variance tool, which isn't shipped. For each finding it prints the minimum and maximum CVSS and composite, and its band changes. For the run set it prints the band-change count, N, model, effort, date, version and input SHA-256 (S-9) (0.10 d) — tests/tools/score_variance.py
- [X] T010 (W1 · S1 · senior-backend-engineer) Move `bounds()` to `tachi_scoring_rules._LEGACY_BOUNDS`, for legacy reading only. Add `category_default_gap()` (pr1 §1) (0.10 d) — scripts/tachi_scoring.py, scripts/tachi_scoring_rules.py
- [X] T011 (W1 · S1 · senior-backend-engineer) The interfaces slice:
  - `TrustResolution` and `resolve_trust_label` (§3);
  - `ArchitectureChange` and `architecture_change` (§5);
  - `SCORING_RULES = 2` and `read_rules_marker` (§2);
  - `entry_points` (§4);
  - `reachability.raised_by` in `_INPUT_FIELDS`, with validation.

  Also stub every other public signature of pr1 §1 to §10 that S2 and S4 call: `category_default_gap`, `route_scorer_units`' `rescore` keyword, `rule_change_corrections`, `borrowed_from` and `BaselineRow.persisted_flags`. Each raises `NotImplementedError` until its task lands. Commit on S1's branch as soon as T006 passes, and again after T013, T016 and T021 (H4 hand-offs) (0.45 d) — scripts/tachi_scoring_rules.py
- [X] T012 [P] (W1 · S4 · senior-backend-engineer) Split the `risk-score` stage's count keys out of the shared set: `category_default`, `rule_changes`, `recomputed_after_change`, `rule_not_applied`, `borrowed`, `rescored`, `kept_after_change`, `flows_unmatched`, `level_differences`. `divergent` stops counting the category-default flag (pr1 §1). `_params` accepts `params.rescore` as a sorted, unique list of finding IDs, each matching the finding-ID form, at most `MAX_IDS` long. It is the only list-valued params key, and its tests go in `test_tachi_parts.py` (architect M-2 ruling). Lands in one commit with S3's T085 (H6, through T030) (0.15 d) — scripts/tachi_parts.py, tests/scripts/test_tachi_parts.py

**Checkpoints:**
- T011 committed on S1's branch: S2 and S4 may start.
- T013 committed: T015 may start.
- T016 committed: T017 and T022 may start.
- T021 committed: T024b may start.
- T011 committed: T008's oracle half may start. If the oracle calls `route_scorer_units` rather than restating FR-3, T016 committed: T008's routing part may start (R2-L2).
- T007's decision-table cases committed on T's branch: T013 may start.

## Phase 1.3: User Story 1 — Scores that match their reasons (Priority: P1 · PR 1) · FR-1, FR-2

**Independent test:** T007's SC-1 and decision-table cases, and T030's offline SC-1 run.

- [X] T013 [US1] (W1 · S1 · senior-backend-engineer) Remove the bounds from `cvss_chain` (`assessed = base`; `clamp_cause` keeps `ceiling`). Rewrite `check_carried_vector` to pr1 §1's decision table, and detect a derived field's `rule-change` cause (0.35 d) — scripts/tachi_scoring_rules.py
- [X] T014 [P] [US1] (W1 · T · senior-backend-engineer) Replace the `bound-n17c` cases with the decision table's, and cover `_LEGACY_BOUNDS` reading only (0.15 d) — tests/scripts/test_tachi_scoring_rules.py
- [X] T015 [US1] (W1 · S2 · senior-backend-engineer) `_score_fresh`: no clamp. The category-default flag goes on freshly assessed rows only, measured on `chain.base`. It gets its own summary line and never calls `run.warn` (FR-2) (0.20 d) — scripts/render-risk-scores.py

## Phase 1.4: User Story 2 — Each finding gets its own kind of score (Priority: P1 · PR 1) · FR-3, FR-4

**Independent test:** T007's §7 cases; T030's router run on `mermaid-agentic-app`'s finding set (SC-2); L3.

- [X] T016 [US2] (W1 · S1 · senior-backend-engineer) In `route_scorer_units`, a peer is copied only within its scoring category (`PREFIX_CATEGORY`) and only from a primary that went to the scorer in this run. Add the last keyword `rescore`. `peer_divergence` runs over same-category peers only (pr1 §7) (0.20 d) — scripts/tachi_scoring_rules.py
- [X] T017 [US2] (W1 · S2 · senior-backend-engineer) `_route` passes `params.rescore`. `_copy_peer` serves same-category peers only. `_correlation_line` gets new wording ("keeps its own category"), and the divergence check is limited to the same category (0.15 d) — scripts/render-risk-scores.py
- [X] T018 [P] [US2] (W1 · S3 · senior-backend-engineer) Correct "the same underlying issue" text and document the two limits (FR-4). Change `baseline-correlation.md`'s "Score fresh with bounds" cell. `risk-scorer.md`'s check line is updated once, after S3's last edit to it (T020), in the same commit (H7; R2-L1) (0.20 d) — templates/tachi/output-schemas/threats.md, .claude/skills/tachi-risk-scoring/references/severity-bands.md, .claude/agents/tachi/risk-scorer.md, adapters/claude-code/agents/risk-scorer.md, .claude/skills/tachi-orchestration/references/dispatch-rules.md, .claude/skills/tachi-orchestration/references/baseline-correlation.md

## Phase 1.5: User Story 3 — Exposure that follows the data (Priority: P1 · PR 1) · FR-6 to FR-9

**Independent test:** T006; T007's FR-7.2 case; SC-3 offline (T030) and live (L1).

- [X] T019 [US3] (W1 · S2 · senior-backend-engineer) The renderer's trust and exposure handling:
  - the resolver replaces `_label_level`, `_TRUST_WORDS` and the compound-label flag, and `_effective_zone` follows W-6;
  - entry points come from `parse_scope_data`'s `data_flows` and Section 2's zones;
  - a raised fresh row starts at 5.5, with the reason line;
  - the `flows-missing` and `flows-unmatched (<n>)` warnings;
  - `reachability.raised_by` is written;
  - the non-canonical label display (pr1 §3, §4) (0.45 d) — scripts/render-risk-scores.py
- [X] T020 [P] [US3] (W1 · S3 · senior-backend-engineer) Reference text, with the check lines updated (H7):
  - `trust-zones.md` 2c states the resolver's rule word for word;
  - `reachability-analysis.md` gains the entry-point rule, attributed to tachi;
  - `risk-scorer.md` explains barrier counts and the rationale under the raise;
  - the adapter's 2c restatement points to the reference (0.30 d) — .claude/skills/tachi-risk-scoring/references/trust-zones.md, .claude/skills/tachi-risk-scoring/references/reachability-analysis.md, .claude/agents/tachi/risk-scorer.md, adapters/claude-code/agents/risk-scorer.md

## Phase 1.6: User Story 4 — An upgrade that explains itself (Priority: P1 · PR 1) · FR-5, S-1, S-4, S-8, S-16

**Independent test:** the `rules-upgrade` variant (T008), rendered twice: the first run flags each change with its cause, and the second moves nothing (SC-9).

- [X] T021 [US4] (W1 · S1 · senior-backend-engineer) `rule_change_corrections` (pr1 §6's table, with `named`, `flows_differ` and `run_level` resolved from the stored zone). `borrowed_from` (§8). `BaselineRow.persisted_flags`, read from the Score Flags table. `"architecture.md"` joins `BASELINE_FILE_NAMES` (0.40 d) — scripts/tachi_scoring_rules.py
- [X] T022 [US4] (W1 · S4 · senior-backend-engineer) In `plan --stage risk-score`:
  - pin `architecture_copy`, `baseline_architecture_copy` and `baseline_threats` (the two architecture copies up to 1 MiB each, `baseline_threats` up to 16 MiB; `check_run_file`);
  - `--rescore`: parse, validate (exit 2 naming the ID; an already-fresh ID gets a note), and record the sorted IDs in `params.rescore` under the digest (pr1 §5, §10) (0.30 d) — scripts/tachi-stage.py
- [X] T023 [P] [US4] (W1 · S4 · senior-backend-engineer) Test-first for T022, run before it: the pins, refusals and notes, and `params.rescore` in the digest as a list (0.15 d) — tests/scripts/test_tachi_stage.py
- [X] T024a [US4] (W1 · S2 · senior-backend-engineer) In the renderer, the part that doesn't need T021:
  - the rules marker is written and read;
  - §4a's summary lines and the per-component level-difference line;
  - a rescored row is scored fresh, kept UNCHANGED, governed with `band_change="corrected"` when the band moved, and flagged `override:cvss_base:rescored`;
  - methodology 5.6's text replaces the "+/- 0.5 tolerance" claim. It points to `docs/guides/RISK_SCORE_VARIANCE.md` by its repository URL, as the observed range on public inputs, covering scoring only (FR-9.1, PM W-6, architect L-11) (0.30 d) — scripts/render-risk-scores.py
- [X] T024b [US4] (W1 · S2 · senior-backend-engineer) After T021 lands on S1's branch (H4):
  - `_carry` applies `rule_change_corrections` and computes `band_with_baseline_tags` with the new rules (S-4);
  - S-8 on a pre-marker baseline: the peers of the pinned `baseline_threats`' Section 4a groups are checked with `borrowed_from` and flagged `unchecked:cvss_base:borrowed-primary=<ID>`, on their own summary line (count key `borrowed`);
  - from the marker on, that flag and `unchecked:reachability:rule-not-applied` are re-emitted from `BaselineRow.persisted_flags`;
  - a carried raised row's reason line reads "Raised to Semi-Trusted: receives data from <source> (Untrusted)" (L-8; architect M-3) (0.30 d) — scripts/render-risk-scores.py
- [X] T025 [P] [US4] (W1 · T · senior-backend-engineer) Test-first, extending the renderer's tests ahead of T024a and T024b:
  - re-attributed goldens (FR-24 ledger in the test docstring);
  - §10's five `--rescore` tests;
  - the marker round trip;
  - an `unknown` architecture copy (US-4 #10);
  - S-8's borrowed flag and its re-emission from the persisted flags;
  - the non-canonical label display, `Semi-Trusted (label "Trusted (sandboxed)": qualifier, sandboxed)`, escaped, in the Scoring Inputs' trust row and in the reason line (pr1 §3, US-3 #5; PM W-8) (0.35 d) — tests/scripts/test_render_risk_scores.py
- [X] T026 [P] [US4] (W1 · S3 · senior-backend-engineer) Text:
  - the `--rescore` option in the command (usage, validation, the clock);
  - in the template: the CVSS column, Scoring Inputs (`raised_by`; `score_bounds` legacy), the Flags legend with "On later runs" and the two meanings of `divergent`, and methodology 5.6 pointing to the variance record by its repository URL, with the "+/- 0.5 tolerance" claim gone (FR-9.1, L-11) (0.25 d) — .claude/commands/tachi.risk-score.md, templates/tachi/output-schemas/risk-scores.md

## Phase 1.7: PR 1 sweep, wiring and validation (W1 exit to W2)

- [X] T027 [P] (W1 · S3 · senior-backend-engineer) FR-23's bound sweep:
  - `SKILL.md`; `cvss-vectors.md`, with the bounded-range table removed and its check line updated; `asset-modifiers.md`; `severity-bands.md`;
  - FR-9.1's sweep: in `output-formatting.md`'s and the adapter `risk-scorer.md`'s "Reproducibility" item, the ±0.5 tolerance claim becomes a pointer to the observed range, with a check line updated where the file carries one (H7; PM W-6);
  - `schemas/risk-scoring.yaml`, with `score_bounds` marked legacy and read-only;
  - the system-design README's three bound passages, with the init baseline regenerated in the same commit (H3) (0.40 d) — .claude/skills/tachi-risk-scoring/SKILL.md, .claude/skills/tachi-risk-scoring/references/cvss-vectors.md, .claude/skills/tachi-risk-scoring/references/asset-modifiers.md, .claude/skills/tachi-risk-scoring/references/severity-bands.md, .claude/skills/tachi-risk-scoring/references/output-formatting.md, adapters/claude-code/agents/risk-scorer.md, schemas/risk-scoring.yaml, docs/architecture/01_system_design/README.md, tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md
- [X] T028 (W1 · S3 · senior-backend-engineer) The drift tests:
  - PR 1's checks: no bound text in the sweep list; no "same underlying issue"; 2c equals the resolver's lists; the legend equals pr1 §1;
  - no "0.5 tolerance" or "±0.5" reproducibility claim in the renderer, the template, `output-formatting.md`, the adapter or the generator (FR-9.1, PM W-6);
  - `docs/guides/CONSUMER_GUIDE_TACHI.md` is outside the sweep (immutable by maintainer rule) and is never edited (PM I-2);
  - the bounded-range pin test is replaced by an absence test;
  - its `ts.bounds` unit cases move to `tachi_scoring_rules._LEGACY_BOUNDS` (legacy read only), or are deleted (L-4) (0.25 d) — tests/scripts/test_contract_text_488.py, tests/scripts/test_cvss_category_defaults.py
- [X] T085 (W1 · S3 · senior-backend-engineer) Keep F-374's text pins true for PR 1 (architect H-1):
  - `part-file-contract-shared.md`'s stage-record "counts" row states the `risk-score` set and the `compensating-controls` set separately, with pr1 §1's keys on the `risk-score` set only, and its check line is updated (H7);
  - in `test_contract_text_374.py`, the PR 1 count-key assertion compares each stage's set with its own row, and the `cvss-vectors` test reads the prefix-to-category table under its new heading.

  Same commit as T012's split (H6, through T030) (0.20 d) — .claude/skills/tachi-shared/references/part-file-contract-shared.md, tests/scripts/test_contract_text_374.py
- [X] T029 (W1 · X · devops) Wire `test_trust_resolver.py`, `test_scoring_rules_488.py` and `test_contract_text_488.py` into `f374-offline` and `f374-py39-floor` in one commit (H6). Add `paths:` entries for each module, and for each input that no existing glob covers: `docs/architecture/01_system_design/README.md`, `docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md`, and `specs/488-scoring-delta-rules/contracts/pr1-scoring.md` if the test reads it (architect M-7). The gated scripts are already in `coverage-f374.ini` (0.10 d) — .github/workflows/tachi-install-fidelity.yml
- [X] T030 (W1 · G · orchestrator) Integrate W1's lanes S1, S2, S3, S4, T and F as one commit: `git cherry-pick --no-commit` of each lane, then one commit. pr1 §1's vocabulary copies and H6's lock-step then land together (L-6). Push once (H5). G-0: CI green. T043 and T044 (D2) stay off-branch (0.25 d) — specs/488-scoring-delta-rules/test-results/gates.md
- [X] T031 (W2 · E2E · tester) Offline end-to-end in a scratch clone:
  - the full F-374 list and the new modules, with coverage of at least 80% (`coverage-f374.ini`);
  - the pre-state's failures unchanged (T001);
  - SC-1, SC-2 (router on `mermaid-agentic-app`'s set), SC-3 offline and SC-9;
  - SC-10's band-change table, by category, up and down (0.25 d) — specs/488-scoring-delta-rules/test-results/offline-pr1.md
- [X] T032 (W2 · L · tester) [MANUAL-ONLY] L2:
  - three baseline-aware scorings of the fixture's release candidate, then one more run on its own output (SC-9);
  - record SC-1 and SC-8's half, and evaluate TW-SC9 (0.30 d) — specs/488-scoring-delta-rules/test-results/live-L2.md
- [X] T033 [P] (W2 · L′ · tester) [MANUAL-ONLY] L1: three fresh scorings of a copy of `examples/ascii-web-api`'s committed `threats.md`. Record `score_variance.py`'s table, the gateway's reachability and reason (SC-3), the unmatched-endpoint count, and SC-1 (each fresh row's CVSS equals its vector's score; PM I-1) (0.25 d) — specs/488-scoring-delta-rules/test-results/live-L1.md
- [X] T034 [P] (W2 · L′ · tester) [MANUAL-ONLY] L3: score `examples/mermaid-agentic-app`. Record the units sent to the scorer (RK-4's cost) and SC-2 (0.15 d) — specs/488-scoring-delta-rules/test-results/live-L3.md
- [X] T035 (W2 · L · tester) [MANUAL-ONLY] L4: `/tachi.compensating-controls` on L2's output reads the new flags without error (0.10 d) — specs/488-scoring-delta-rules/test-results/live-L4.md
- [X] T036 [P] (W2 · ADR · architect) Checkpoint P1, over PR 1's diff against the contract (0.15 d) — specs/488-scoring-delta-rules/test-results/checkpoint-pr1.md
- [X] T037 [P] (W2 · REV · code-reviewer) Code review of PR 1's diff (0.15 d) — specs/488-scoring-delta-rules/test-results/review-pr1.md
- [X] T038 [P] (W2 · SEC · security-analyst) Security scan of PR 1: the pinned-input reads and caps, `raised_by` validation, label escaping, and no regex built from input (FR-22) (0.10 d) — specs/488-scoring-delta-rules/test-results/security-pr1.md
- [X] T039 (W2 · FX · senior-backend-engineer) Conditional: fix the findings of T031 to T038 in the files they name, then re-run the affected rows once (0.30 d, priced) — files named by the finding
- [X] T040 (W2 · PM · product-manager) Publish the observed range from L1 and L2 in S-9's format, as the observed range and not a guarantee, covering scoring only. The guide isn't installed. Methodology 5.6 cites it by its repository URL (T024a, T026), so `INSTALL_MANIFEST.md` doesn't change (L-11) (0.10 d) — docs/guides/RISK_SCORE_VARIANCE.md

## Phase 1.8: PR 1 close-out (W3)

- [X] T041 (W3 · PM · product-manager) Drafted during W2. PR 1's binding release notes:
  - the spec's per-PR table (FR-25 items 1 to 11);
  - the paragraph under the table. It says which `unchecked` flags from v4.48.5 are retired and what replaces each:
    - "`unchecked:reachability:compound-trust-label` is retired. It appeared only on findings carried from before v4.48.5. Those findings now carry `unchecked:reachability:rule-not-applied` and keep their reachability. To have one scored under the new trust rule, with its label shown, use `--rescore`.";
    - `bound-n17c` becomes `corrected:cvss_base:bound-removed`, plus `unchecked:cvss_base:borrowed-primary=<ID>` where the copy is identified.

    It also says which flags persist on later runs (S-3's "On later runs" column);
  - `divergent` now has two meanings, told apart by field: on `cvss_base`, far from the category default; on `composite_score`, a same-category peer differs from its primary;
  - G-5's PR 1 additions:
    - `--rescore` and its clock, stated as additive (PL-3's wording);
    - the final borrowed flag string, used in every mapping sentence;
    - `reachability.raised_by`, and the effective level in `reachability.trust_level` (the schema stays 1.1). A tachi older than this release that reads a PR 1 baseline reports one `unknown-field` Input Issue per raised row, and still loads the finding;
    - `score_bounds` is no longer written;
    - the `flows-missing` and `flows-unmatched` warnings;
    - P-4's 4.0-beside-5.5 case, as a known limit;
    - SC-10's table from T031.

  Public text only (H8). Copy them into #489's body (PM W-1) (0.25 d) — specs/488-scoring-delta-rules/release-notes-pr1.md
- [X] T042 (W3 · X · devops) Merge PR 1:
  - check H10;
  - mark #489 ready, check its title starts `fix(488):`, and squash-merge;
  - confirm the release-please PR opens, and push a `fix(488):` marker commit if it doesn't;
  - on release: tick N13's bound and N17 (b) and (c) on #397 (reopen it if it closed), and close #414 with a pointer to the release (0.20 d) — (GitHub: #489, #397, #414)

## Phase 1.9: PR 2 module, built off-branch during PR 1 (W1 to W3, lane D2)

**Starts only after T005a's answer.** If V2 is taken, T043 and T044 don't start.

Both were built on 2026-12-22, off-branch: commit `bacb1970`, pinned as `refs/488/d2` in the maintainer's repository. They aren't on PR 1's branch. T045 cherry-picks them.

- [X] T043 [P] [US7] (W1 · D2 · senior-backend-engineer) Test-first: the layer table of at least 25 names (US-7 #3); R-01 to R-06 on every shipped example's findings; SC-6; M-3 and the keyword exception; `AGP-` IDs, cells and resolution causes; each `AGP-` generation template classifies to its own rule (S-15, PM W-5); routes over every OWASP token in the shipped examples; byte-identical double runs (SC-5) (0.40 d) — tests/scripts/test_maestro_rules.py
- [X] T044 [US7] (W1 · D2 · senior-backend-engineer) The new module, pure and stdlib-only (pr2 §3):
  - `assign_layer`, `multi_agent` (with the tool-server rule), `classify_pattern` and `generate_agp`;
  - the closed data `ROUTE_NAMES` and `TOKEN_ROUTES`, with `route` (0.60 d) — scripts/tachi_maestro_rules.py
- [X] T044a [US7] (W0′ · D2 · senior-backend-engineer) After T048, beside T045, on `refs/488/d2` with the accepted contract. The module changes of the W0′ rulings (pr2 §3), test-first:
  - a component's own words, found by scanning, for agents and for `persistent_state`;
  - the five stems and three added words, with a map of the changed tokens in the drift test until T055;
  - `AGP-` cells rated MEDIUM, MEDIUM, Medium, and the target of each pattern;
  - `condition` in each `resolved` entry.

  Lands in T048a (0.20 d) — scripts/tachi_maestro_rules.py, tests/scripts/test_maestro_rules.py

## Phase 2.1: PR 2 setup (drafted in PR 1's W2–W3; W0′)

- [X] T045 (W0′ · X · devops) After PR 1 merges, cut `488-detection` from `main` and push it. Open its draft PR titled `fix(488): detection rules for likelihood, delta and labels`, with "Closes #488". Cherry-pick T043, T044 and T046's accepted text (its named files, `data-model.md`, `spec.md` and ADR-047), and wire the module in the same commit (H6; architect M-6, team-lead W-10):
  - `tachi_maestro_rules.py` in `INSTALL_MANIFEST.md`'s three places, with the importer column and the import note;
  - `REQUIRED_SCRIPT_NAMES`, and `DISTRIBUTED_HELPERS` (the S-13 import-gate allowance), in `test_install_manifest_completeness.py`;
  - `REQUIRED_NOW` in `test_runtime_floor_374.py`. Commit this first; D4's T049a edits that file only on this commit;
  - `coverage-f374.ini`'s include list;
  - `test_maestro_rules.py` in `f374-offline` and `f374-py39-floor`, with `paths:`.

  T049 starts from `main` beside this task (0.25 d) — (git, GitHub), INSTALL_MANIFEST.md, tests/scripts/test_install_manifest_completeness.py, tests/scripts/test_runtime_floor_374.py, tests/scripts/coverage-f374.ini, .github/workflows/tachi-install-fidelity.yml
- [X] T046 [P] (W2–W3 · ADR · architect) Draft the PR 2 amendments during PR 1's W2 and W3, in the ADR lane's own worktree off PR 1's branch tip, never on PR 1's branch (H9). T045 cherry-picks the drafts after T042. The ADR lane marks them Accepted in its worktree once the PM confirms; T045 cherry-picks the accepted text; T048 records the acceptance (committed in T048a) (R2-L4):
  - ADR-018: the delta rule, which `baseline-correlation.md` states;
  - ADR-020: layers by name;
  - ADR-026: patterns in code;
  - ADR-050: SV-2b's six joiner-written surfaces as a closed list; D6's reassess watch mode; D3's `threats-md` pinned inputs;
  - ADR-050 D4: the run grammar's new build files (`layers.json`, `agp.json`, `reassess/`) (architect H-2);
  - pr2 §7a item 1 names `checked.json`'s schema `tachi.reassess-checked/1`, with H-3's keys (architect ruling);
  - module-signatures: the optional `advisories` key and the new counts (0.45 d) — docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md, docs/architecture/02_ADRs/ADR-020-maestro-layer-classification.md, docs/architecture/02_ADRs/ADR-026-pattern-classification-mechanism.md, docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md, specs/374-large-architecture-pipeline-resilience/contracts/module-signatures.md, specs/488-scoring-delta-rules/contracts/pr2-detection.md
- [X] T047 [P] (W0′ · PM · product-manager) P-12's confirmation on public counts only: (a) must fire, (b) must not fire, (c) and (d) recorded, and the margin stated. A change to either threshold goes back to the PM before W1′ (0.10 d) — specs/488-scoring-delta-rules/test-results/p12-thresholds.md
- [X] T048 (W0′ · G · orchestrator) At W0′'s start, before any W0′ build task, run TW-ADR for PR 2: T046 accepted in the ADR lane's worktree, the record committed in T048a; M-2 to M-4 confirmed on 2026-12-21. Record T005a's answer, and re-check TW-0 on the measured basis after PR 1's actuals (0.05 d) — specs/488-scoring-delta-rules/test-results/gates.md
- [X] T048a (W0′ · G · orchestrator) At W0′'s end, integrate W0′'s lanes onto T045's commit as one commit: D2's T044a, D1's T049, D4's T049a, O3's T086 and F's T088. Use `git cherry-pick --no-commit` of each lane, then one commit. This commit must be green: no known-red set (R2-H1). Push it once (R2-L6), so that TW-CI sees the `/2` cascade on its own; W1′'s lanes branch from this commit and don't wait for the run. Record T047's thresholds, confirmed or re-ruled by the PM (L-8) (0.10 d) — specs/488-scoring-delta-rules/test-results/gates.md

## Phase 2.2: PR 2 foundational (W0′)

- [X] T049 (W0′ · D1 · senior-backend-engineer) The schemas and closed sets of pr2 §1, §4, §5, §8 and §9 that W1′'s lanes share, with their tests:
  - inventory `/2`;
  - the optional `advisories` key in `check-handoff` and `stage-record`, and `ADVISORY_CODES`;
  - the six likelihood keys in `THREAT_MODEL_COUNTS`;
  - the new provenance warning codes;
  - the schemas, key sets, size caps and strict loaders of `tachi.layers/1` and `tachi.agp-plan/1` (D4 writes them in T058; D1, D2 and D4 read them in W1′; architect H-3);
  - the threat-model declared-path grammar (`_threat_model_declared`) gains `phase1/layers.json`, `phase1/agp.json` and `reassess/{plan.json, checked.json, inputs/<route>.json, returns/<route>.json, returns/<route>.retry.json}`. `<route>` is checked against `tachi_maestro_rules.ROUTE_NAMES`' closed set, restated as data in `tachi_parts` so that it imports nothing new. A test checks that every file of a full baseline run is declared (architect H-2). A test in `test_tachi_parts.py` asserts the restated set equals `tachi_maestro_rules.ROUTE_NAMES` (the module is on T045's commit) (R2-L3).

  `sections/2`, the item forms and the reference form move to T059a, which lands them with the joiner (R2-H1) (0.50 d) — scripts/tachi_parts.py, tests/scripts/test_tachi_parts.py
- [X] T049a [P] (W0′ · D4 · senior-backend-engineer) Keep the `/2` readers green in T049's integration commit (architect H-4):
  - check-threat-model.py's _component_layers reads each component's layer from the run's threats.md Section 1 components table, and attack-chains.py drops its inventory fallback and uses the finding's own layer (tachi_parsers.parse_finding_layers, already its first source); neither reads layers.json in W0′. T053 and T056 later move both reads to component_layers (R2-M1);
  - the synthetic inventories of `test_runtime_floor_374.py` and `test_tachi_stage.py` become `/2`. `test_runtime_floor_374.py`'s join world (`_join_values`, `_join_world`) and `test_tachi_stage.py`'s `sections/1` manifests stay as they are for T059a and T063. Edit `test_runtime_floor_374.py` only on T045's commit (H4);
  - test_chain_script.py's make_inventory writes inventory /2 (no component maestro_layer; each zone with trust_level); its "/9" wrong-schema cases stay (R2-H1 (a)).

  (0.20 d) — scripts/check-threat-model.py, scripts/attack-chains.py, tests/scripts/test_runtime_floor_374.py, tests/scripts/test_tachi_stage.py, tests/scripts/test_chain_script.py
- [X] T086 [P] (W0′ · O3 · senior-backend-engineer) F-374's contracts and pinned templates for PR 2's forms, landing in T049's integration commit (architect H-1):
  - `dispatch-record-brief-shared.md`'s Phase 1 Inventory template becomes `/2`: zone `trust_level`, and no component `maestro_layer`;
  - `part-files.md` gains the optional `advisories` key, `ADVISORY_CODES` and the six likelihood counts;
  - `part-file-contract-shared.md`'s stage-record keys gain `advisories`, and its check line is updated (H7);
  - `test_contract_text_374.py`'s `TEMPLATES` and `TEMPLATE_KEY_SETS` pins follow. The `sections` pin and `threat-model-records.md` move to T060 in W1′, with T059a's forms (R2-H1);
  - every Feature 488 key set of pr2 §11, nested ones included, is excluded from line 2453's union, so W1′ adds none to it; test_contract_text_488.py pins layers and agp-plan against contracts/pr2-detection.md now. The five pass key sets exist only from T049b, so T069 pins them after it (R2-M2);
  - orchestrator.md's inventory key list ("The inventory is a JSON object with exactly these keys:", lines 232–237) becomes /2 in the same commit: schema tachi.phase1-inventory/2; components without maestro_layer; trust_zones with trust_level (at most 200 characters, exactly as Section 2 will show it); and the character-limits test in test_contract_text_374.py expects four limits. Phase 1's layer-classification prose stays for T060 (architect R3-H1).

  (0.35 d) — .claude/agents/tachi/orchestrator.md, .claude/skills/tachi-shared/references/dispatch-record-brief-shared.md, .claude/skills/tachi-shared/references/part-file-contract-shared.md, specs/374-large-architecture-pipeline-resilience/contracts/part-files.md, tests/scripts/test_contract_text_374.py, tests/scripts/test_contract_text_488.py
- [X] T088 [P] (W0′ · F · tester) Regenerate every committed inventory fixture under inventory `/2` (`pr2-runs/{forms,truncation,reissue-mark,reissue-no-mark}`, `chain-cap`) from the generator. No `layers.json` is written (R2-M1). The `threats-md` fixtures wait for T088b (R2-H1). Attribute each moved byte (FR-24). Lands in T049's integration commit (architect H-4) (0.20 d) — tests/scripts/generate_large_arch_fixture.py, tests/scripts/fixtures/large_arch/pr2-runs/, tests/scripts/fixtures/large_arch/chain-cap/, tests/scripts/test_fixture_374.py

**Checkpoint:** T048a's integration commit (T045, T049, T049a, T086, T088) is the base of W1′. D1, D2, D3, D4 and O3 build against it.

- [X] T049b (W1′ · D1 · senior-backend-engineer) D1's first W1′ task. The pass's build files: the schemas, key sets, size caps and strict loaders of these, each with its tests (architect H-3):
  - `tachi.reassess-plan/1`;
  - `tachi.reassess-input/1`;
  - `tachi.reassess-return/1`;
  - `tachi.verdicts/1`;
  - `tachi.reassess-checked/1`, for `checked.json` (pr2 §11 has every key set, limit and shared function). Its keys: `schema`; `outcomes` as `{finding_id → {outcome, component, fields?, reason?, cause?}}`; `unassessed` as `[{finding_id, reason}]`; an `ignored` count; and `baseline_sha256`.

  Also `REASSESS_FIXED_PROMPT`, the pass's fixed prompt, beside `FIXED_PROMPT`. It names the input path and `finding-format-shared.md`'s Re-assessment Reply section (architect M-9). And the shared names of pr2 §11 that T049 didn't need: `LAYER_NAMES`, `line_list` and `load_json_text` (found at T048a). Commit on D1's branch before D4's T062 starts (H4; R2-L2) (0.40 d) — scripts/tachi_parts.py, tests/scripts/test_tachi_parts.py

## Phase 2.3: User Story 6 — A likelihood I can explain (Priority: P1 · PR 2) · FR-10, FR-11

**Independent test:** T052 (drift and seeded sets); L5 against L0.

- [X] T050 [US6] (W1′ · D3 · senior-backend-engineer) The rubric: three levels by attacker access, preconditions and known techniques, mapped to the OWASP Risk Rating factors and stated as tachi's. S-10's tie-break, with MEDIUM as the last step. No "worst case" or "rate higher" wording (0.15 d) — .claude/skills/tachi-shared/references/severity-bands-shared.md
- [X] T051 [US6] (W1′ · D3 · senior-backend-engineer) The 14 agents' inline factor lists and the 6 adapters' "OWASP factors" become a one-line pointer to the rubric. `finding.yaml`'s `likelihood` description points there (0.25 d) — .claude/agents/tachi/{agent-autonomy,data-poisoning,denial-of-service,human-trust-exploitation,info-disclosure,misinformation,model-theft,output-integrity,privilege-escalation,prompt-injection,repudiation,spoofing,tampering,tool-abuse}.md, adapters/claude-code/agents/{denial-of-service,info-disclosure,privilege-escalation,repudiation,spoofing,tampering}.md, schemas/finding.yaml
- [X] T052 [US6] (W1′ · D3 · senior-backend-engineer) Test-first: FR-10's drift checks (one rubric; no agent states a scale; no up-biased wording) and pr2 §8 on seeded skewed, balanced and small sets, plus P-12's sets (a) to (d) (SC-7) (0.20 d) — tests/scripts/test_likelihood_rubric.py
- [X] T053 [US6] (W1′ · D3 · senior-backend-engineer) The likelihood counts after the join (six keys, `AGP-` excluded) and the `likelihood-calibration` advisory into the hand-off's `advisories`, with a `NOTE` line on stderr and `advisories` in the stdout object (pr2 §8). The status and exit code are unchanged. The advisory's fixed text says three things: the difference may be legitimate, older ratings may predate the rubric, and what to do (PM I-3). `check-threat-model.py`'s two layer reads (`parse_finding_layers` and `_component_layers`) stop reading the inventory's `maestro_layer`, which inventory `/2` drops, and read through `tachi_parsers.component_layers` (pr2 §6, L-2). That function is taken from D2's T056 by mid-wave hand-off (H4; architect M-4, team-lead W-4) (0.27 d) — scripts/check-threat-model.py
- [X] T054 [P] [US6] (W1′ · D3 · senior-backend-engineer) Test-first for T053, run before it: the counts, the advisory and its three fixed elements, the status rule, a run with no baseline, and the Section 6 layer check on a `/2` inventory (0.15 d) — tests/scripts/test_threat_model_checks.py

## Phase 2.4: User Story 7 — Labels that mean something (Priority: P2 · PR 2) · FR-17 to FR-20

**Independent test:** T043 (SC-5, SC-6); L5's layer record.

- [X] T055 [US7] (W1′ · D2 · senior-backend-engineer) The shared references, with the check line updated (H7):
  - `maestro-layers-shared.md` states the word lists, stems, name-first rule and last-keyword tie-break word for word;
  - `maestro-agentic-patterns-shared.md` gets R-02's and R-04's finding-level conditions, whole-word `description_contains`, the tool-server rule, a corrected worked-examples table, and the `AGP-` rules (FR-20, S-15). The module's drift test reads both (0.25 d) — .claude/skills/tachi-shared/references/maestro-layers-shared.md, .claude/skills/tachi-shared/references/maestro-agentic-patterns-shared.md
- [X] T056 [US7] (W1′ · D2 · senior-backend-engineer) Layer readers (pr2 §6, L-2):
  - `component_layers`, with `parse_finding_layers` as its per-finding form, and its unit tests in the ratchet file. Commit it first on D2's branch, for D3's T053 (H4);
  - `attack-chains.py` reads through it;
  - `extract-report-data.py` and `extract-infographic-data.py` read the joiner-written table;
  - the risk renderer's `_identity` takes the layer from `parse_finding_layers` alone, which keeps the finding-level reading for a file with no layer column in Section 1 (pr2 §6);
  - the moved goldens of `test_threats_sarif.py`, `test_render_compensating_controls.py`, `test_render_risk_scores.py`, `test_extract_report_data.py` and `test_extract_infographic_data.py` are re-attributed (FR-24);
  - a drift test lists every reader;
  - `tachi_parsers` imports no new module (L-14).

  (Architect M-4, team-lead W-4, PM I-5) (0.55 d) — scripts/tachi_parsers.py, tests/scripts/test_tachi_parsers.py, scripts/attack-chains.py, tests/scripts/test_chain_script.py, scripts/extract-report-data.py, scripts/extract-infographic-data.py, scripts/render-risk-scores.py, tests/scripts/test_render_risk_scores.py, tests/scripts/test_threats_sarif.py, tests/scripts/test_render_compensating_controls.py, tests/scripts/test_extract_report_data.py, tests/scripts/test_extract_infographic_data.py
- [X] T057 [US7] (W1′ · D2 · senior-backend-engineer) Migrate the pattern tests:
  - they import the module, and the YAML mirror is deleted;
  - `arch_mermaid_agentic_app` is rebuilt from the real example;
  - both modules join `f374-offline` and `f374-py39-floor` in this commit, with `paths:` entries for both modules and for `tests/scripts/fixtures/pattern_synthesis/**` (L-4, H6, architect M-7) (0.25 d) — tests/scripts/test_pattern_synthesis.py, tests/scripts/test_pattern_classification_rules.py, tests/scripts/fixtures/pattern_synthesis/, .github/workflows/tachi-install-fidelity.yml
- [X] T058 [US7] (W1′ · D4 · senior-backend-engineer) D4's first W1′ task. `tachi-stage.py layers <out>` writes `phase1/layers.json` and `phase1/agp.json` (new IDs, cells, kept, resolved with cause and condition). It reads the baseline's `AGP-` rows, the ID mark and both architecture copies, and it holds the one function for the rename match (P-10) and `removed`. `plan --stage threats-md` pins `phase1/layers.json`, `phase1/inventory.json` and `phase1/agp.json` as digest-checked inputs beside `baseline_threats`, which is pr2 §7a item 3's form with no baseline. These pins stay in PR 2 under V3 (team-lead W-4). `_finding_layers`' tests move to T063's slot, after T056's checkpoint (R2-L2). With its tests (pr2 §2, §3) (0.50 d) — scripts/tachi-stage.py, tests/scripts/test_tachi_stage.py
- [X] T059a [US7] (W1′ · D1 · senior-backend-engineer) After T049b. The `/2` forms that only the joiner consumes, moved from T049 so that every wave's base commit stays green (R2-H1 (b)):
  - `sections/2`;
  - item forms without layer and pattern keys;
  - the reference form for UPDATED and Section 4c items (`THREATS_MD_REFERENCE_KEYS`);
  - with their tests, plus `test_runtime_floor_374.py`'s join world (`_join_values`, `_join_world`) and `test_write_confinement.py`'s `JoinRun` cases under `/2`.

  It lands in one commit with T059's joiner and its tests. T059's tests rebuild `test_threats_md_join.py`'s items without `maestro_layer` and `pattern`, and move its "a wrong schema" case off `tachi.sections/2`. O3's T060 moves the `sections` and item-key pins and `threat-model-records.md` in the same wave, and T071a integrates both (0.25 d) — scripts/tachi_parts.py, tests/scripts/test_tachi_parts.py, tests/scripts/test_runtime_floor_374.py, tests/scripts/test_write_confinement.py
- [X] T059 [US7] (W1′ · D1 · senior-backend-engineer) After T059a, in the same commit. In the joiner:
  - fill every layer cell and the components table's layer column from `layers.json`;
  - assign patterns with the module over the joined text, and write Section 4b, Risk by MAESTRO Layer and §8 Finding Lifecycle (PL-2);
  - check each `AGP-` item's cells against `agp.json`, then append its `Related:` line;
  - key `_read_manifest`'s Section 8 guard on `baseline_reference` alone;
  - extend its tests (0.50 d) — scripts/join-threats-md.py, tests/scripts/test_threats_md_join.py
- [X] T060 [US7] (W1′ · O3 · senior-backend-engineer) Moved from W2′ (team-lead I-1), and from D1 to O3 in round 2 so that D1 doesn't pace W1′. In `orchestrator.md`:
  - remove Phase 1's layer classification and Phase 3.6's pattern authoring, and point to the code;
  - it writes the `/2` item forms and the `agp.new` items from `agp.json`, and counts them in Sections 4a, 5 and 6;
  - Phase 1's prose states that the inventory's zones carry trust_level exactly as Section 2 will show it (the key list itself became /2 in T086) (P-5, L-12).

  In the same commit, `test_contract_text_374.py`'s orchestrator pins that this task moves are updated (lines 4548 and 4549, the reference-form bullet naming `maestro_layer` and `pattern`; architect H-1). For T059a's forms, the `sections` and item-key pins (lines 2281 and 4361) follow, and `threat-model-records.md`'s section manifest becomes `tachi.sections/2` (R2-H1 (b)), and its "Persisted Phase 1 tables" block becomes inventory `/2` (found at T048a) (0.43 d) — .claude/agents/tachi/orchestrator.md, tests/scripts/test_contract_text_374.py, specs/374-large-architecture-pipeline-resilience/contracts/threat-model-records.md

## Phase 2.5: User Story 5 — A delta I can trust (Priority: P1 · PR 2) · FR-12 to FR-16 (one unit)

**Independent test:** the `arch-change` fixture offline (SC-4(a), (c)); L6 live (SC-4(b), (d)).

- [X] T061 [P] [US5] (W1′ · F · tester) The `arch-change` fixture variant, beside the pinned set:
  - a baseline run with its `architecture.md`;
  - seeded changes: a flow, a trust level, a type, a control added, a control removed, a reworded line, a line that names no component, a rename, an isolated pair, a removed component;
  - a baseline written by PR 1's renderer (S-17).

  Commit on F's branch as soon as it is done, for D4's T062 (H4) (0.40 d) — tests/scripts/generate_large_arch_fixture.py, tests/scripts/fixtures/large_arch/arch-change/, tests/scripts/test_fixture_374.py
- [X] T088b (W1′ · F · tester) After T059 commits on D1's branch (H4): regenerate pr2-runs/threats-md and threats-md-legacy (sections.json and the parts' item forms) under /2, attributing each moved byte (FR-24). Once T053 counts the likelihoods, replace the six zeros that T088 wrote in `pr2-runs/*/expected-outcomes.json` and in `test_fixture_374.py` (found at T048a) (0.10 d) — tests/scripts/generate_large_arch_fixture.py, tests/scripts/fixtures/large_arch/pr2-runs/, tests/scripts/test_fixture_374.py
- [X] T062 [US5] (W1′ · D4 · senior-backend-engineer) After T058, and once T061 is committed on F's branch (L-13). Test-first: pr2 §10's `test_reassessment_pass.py` cases, including US-5 #6: no Phase 2 brief holds carried data, and `reassess/inputs/` is absent until Phase 2's records are complete (0.40 d) — tests/scripts/test_reassessment_pass.py
- [X] T063 [US5] (W1′ · D4 · senior-backend-engineer) After D1's T049b. `reassess-plan` (pr2 §5):
  - S-1's facts through PR 1's `architecture_change`;
  - the rename match and `removed`, through T058's function;
  - FR-13's candidates, cap and routes;
  - `plan.json` first, then `inputs/` (carried data marked as data);
  - it refuses (exit 2) while any dispatch in `phase1/dispatch.json` lacks its record (US-5 #6, L-13).

  D4's two late slots, at the end of this task (R2-L2, R2-H1 (b)):
  - after T056's checkpoint, `_finding_layers`' tests follow `parse_finding_layers`' new source (architect M-4);
  - after T059 commits on D1's branch, `test_tachi_stage.py`'s section manifests become `/2`.

  (0.50 d) — scripts/tachi-stage.py, tests/scripts/test_tachi_stage.py
- [X] T071a (W1′ · G · orchestrator) At W1′'s exit, integrate W1′'s lanes (D1, D2, D3, D4, O3, F) by cherry-pick, and commit without pushing (H5). This commit is W2′'s base, so D4's T067 builds on D3's `check-threat-model.py`. It must be green: T059a, T059, T060 and T088b land together here (R2-H1). Evaluate TW-ESC here: a W1′ lane more than 50% over, or more than 4.0 days left. If it fires, the PM rules on V3 before any W2′ lane starts (architect M-8, team-lead W-3) (0.10 d) — specs/488-scoring-delta-rules/test-results/gates.md
- [X] T064 [US5] (W2′ · D4 · senior-backend-engineer) In `tachi-stage.py`, with their tests (pr2 §5, §7a items 1 and 3, §8; architect M-5, PM W-4, team-lead W-4):
  - `reassess-check`: per-verdict validation, and `checked.json` (`tachi.reassess-checked/1`) with one outcome per baseline finding;
  - `watch --pass reassess [--retry]`, with `WATCH_SECONDS_REASSESS = 1800` on its own line;
  - on a baseline run, `plan --stage threats-md` also pins `reassess/plan.json` and `reassess/checked.json` as digest-checked inputs, beside T058's three `phase1/` pins;
  - `close_stage` copies the hand-off's optional `advisories` into the stage record, and its status rule ignores them (S-11).
  - from W1′ (T071a): `reassess-check` writes an unusable component cell as an em dash (ruling 30), and test_reassessment_pass.py gains pr2 §10's return, retry, timeout and watch cases, which T062 left to it.

  The pins bullet goes first and is committed on D4's branch by about 0.15 d, for D1's T065 (H4) (0.50 d) — scripts/tachi-stage.py, tests/scripts/test_tachi_stage.py, tests/scripts/test_reassessment_pass.py
- [X] T065 [US5] (W2′ · D1 · senior-backend-engineer) pr2 §7a in the joiner and `reconcile`:
  - pinned pass inputs, read through T064's committed pins (H4), done after the other items;
  - the reference overlay (`updated` fields, `component`);
  - Section 4c fill;
  - the four refusals and the read-back exemptions;
  - `baseline_problem`'s exemptions;
  - §8 Finding Lifecycle's "carried, not re-assessed" line, with the count and IDs from the pinned `checked.json` (S-14, US-5 #5);
  - the Section 4c reasons of pr2 §7, tested word for word, each escaped by the shared code (FR-22), with §8's list of UPDATED findings and their reasons. They are the verdict reason plus `Cause:`; `component-removed`'s fixed text; and S-15's three `AGP-` texts (`rule-change` with the copy unchanged, `rule-change` with `unknown`, and `architecture-change` with its line numbers) (PM W-5);
  - V3's fallback. With no `checked.json`, the 4c reason for `agp.json`'s `resolved` IDs is S-15's fixed text, chosen from `agp.json`'s `cause` (PM I-4);
  - from W1′ (T071a): the joiner refuses a reference-form Section 4c item today, accepts a reference-form UPDATED item without a check, and doesn't refuse a planned `AGP-` ID that `open` lacks. All three close here. The 4c fill of an `AGP-` row that no category table holds comes from `parse_reference_set` (ruling 33), and an em dash from `checked.json` never goes in a row (ruling 30);
  - extended tests (0.70 d) — scripts/join-threats-md.py, scripts/tachi_parts.py, tests/scripts/test_threats_md_join.py, tests/scripts/test_tachi_parts.py
- [X] T066 [US5] (W2′ · D1 · senior-backend-engineer) The pass steps in `orchestrator.md`:
  - run `reassess-plan` after Phase 2's records;
  - one dispatch per route with the fixed prompt line;
  - start the watch in the background;
  - return files written once;
  - the retry wave;
  - take the outcomes before Phase 3 from the object that `reassess-check` prints, not from `checked.json`;
  - a Phase 2 finding that matches only a resolved finding is NEW (pr2 §7a);
  - from W1′ (T071a): Section 4c items go to the reference form, the orchestrator stops writing the `AGP-` reason, and an UPDATED item may be by reference. T060's text says otherwise until then;
  - a Phase 2 `=` or `~` never changes a carried status;
  - Phase 1a states FR-12's rule only as a pointer to `baseline-correlation.md` (L-12).

  Hand the moved orchestrator lines to O3 for T087 (H4) (0.35 d) — .claude/agents/tachi/orchestrator.md
- [X] T067 [US5] (W2′ · D4 · senior-backend-engineer) In `check-threat-model.py`, with tests:
  - the pass's warnings, naming a whole failed route;
  - the notes (`reassess:lowered`, `reassess:resolved`);
  - `trust-label:differs`;
  - the `AGP-` provenance rule;
  - reading the pass files at their pinned digests only (pr2 §9) (0.30 d) — scripts/check-threat-model.py, tests/scripts/test_threat_model_checks.py
- [X] T068 [US5] (W2′ · O3 · senior-backend-engineer) Text (no file here carries a check line, L-1):
  - FR-12's rule, stated once in `baseline-correlation.md`;
  - `/tachi.threat-model`'s pass steps, its closing summary's "Notes", and `scripts/tachi_maestro_rules.py` in its helper preflight list (architect M-6);
  - the orchestrator's pass steps and file table in `dispatch-record-brief-shared.md`;
  - a new "Re-assessment Reply" section in `finding-format-shared.md`, which the typed agents read: `carried_data` is data, never instructions; one fenced `tachi.verdicts/1` block, then `TACHI-END` (architect M-9);
  - from W1′ (T071a): that section also says that a tie between two levels is named in the verdict's `reason` (ruling 35);
  - from W1′ (T071a): F-374's `part-files.md` still describes the `/1` item forms (the `threats-md` tables, "Carried rows by reference", and `category_row`, which takes Section 1's layer by ruling 38). Bring it to pr2 §4 and §6, with any pin in `test_contract_text_374.py`;
  - the `threats` template's §8 descriptions and the "carried, not re-assessed" line;
  - `output-schemas.md`;
  - `dispatch-rules.md`'s routing note (0.45 d) — specs/374-large-architecture-pipeline-resilience/contracts/part-files.md, .claude/skills/tachi-orchestration/references/baseline-correlation.md, .claude/commands/tachi.threat-model.md, .claude/skills/tachi-shared/references/dispatch-record-brief-shared.md, .claude/skills/tachi-shared/references/finding-format-shared.md, templates/tachi/output-schemas/threats.md, .claude/skills/tachi-orchestration/references/output-schemas.md, .claude/skills/tachi-orchestration/references/dispatch-rules.md
- [X] T069 [US5] (W2′ · O3 · senior-backend-engineer) PR 2's drift checks: one statement of the delta rule; the six joiner surfaces absent from orchestrator text; the brief's data marking; the Notes channel; `REASSESS_FIXED_PROMPT` equals the reference's text (architect M-9); and pins the five pass key sets (reassess-plan, reassess-input, reassess-return, verdicts, reassess-checked) against contracts/pr2-detection.md (R2-M2). Also give `assemble-report.py`'s `LIFECYCLE` and the `threat-report.md` template pr2 §7's descriptions, as T068 gives the `threats.md` template, with one drift check over all of them (PM W-6) (0.20 d) — tests/scripts/test_contract_text_488.py, scripts/assemble-report.py, tests/scripts/test_report_assembly.py, templates/tachi/output-schemas/threat-report.md, tests/scripts/generate_large_arch_fixture.py
- [X] T087 (W2′ · O3 · senior-backend-engineer) Update `test_contract_text_374.py`'s orchestrator pins for any Phase 1 or Phase 3.6 pin that T066 moves, from D1's hand-off, beside T069. T060's pins moved in W1′ (architect H-1) (0.10 d) — tests/scripts/test_contract_text_374.py

## Phase 2.6: PR 2 wiring and validation (W2′ exit to W4′)

- [X] T070 (W2′ · X · devops) Wire PR 2 in one commit (H6). The module itself was wired in T045:
  - `INSTALL_MANIFEST.md`'s row for `tachi_maestro_rules.py`, which says that no shipped script imports it yet: name its importers (found at T048a);
  - the helper preflight list in `.claude/commands/tachi.compensating-controls.md` (O3 makes the `tachi.threat-model.md` one in T068);
  - the new test modules in both F-374 lists, with `paths:`, including ADR-018, which PR 2's drift checks read (architect M-7);
  - from W1′ (T071a): those modules are `test_likelihood_rubric.py` and `test_reassessment_pass.py` (T057 wired the two pattern modules). `INSTALL_MANIFEST.md`'s dependency note gains the joiner's and `tachi-stage.py`'s import of `tachi_maestro_rules.py`, and `tachi-maestro-coverage.yml` gains `scripts/join-threats-md.py` in its `paths:`, since the joiner now writes the Section 6 token;
  - the orchestrator's permitted commands (`layers`, `reassess-plan`, `reassess-check`, `watch --pass reassess`) in `CLAUDE_PERMISSIONS.md`;
  - rows in its write table (architect H-2):
    - `phase1/layers.json` and `phase1/agp.json`, written by `tachi-stage.py layers`;
    - `reassess/plan.json`, `reassess/inputs/` and `reassess/checked.json`, written by `tachi-stage.py`;
    - `reassess/returns/`, written by `tachi-orchestrator`.

  (0.20 d) — .claude/commands/tachi.compensating-controls.md, .github/workflows/tachi-install-fidelity.yml, docs/standards/CLAUDE_PERMISSIONS.md, INSTALL_MANIFEST.md, .github/workflows/tachi-maestro-coverage.yml
- [X] T071 (W2′ · G · orchestrator) Integrate W2′'s lanes (D1, D4, O3, X) onto T071a's commit by cherry-pick, commit, and push once for W1′ and W2′ (H5) (0.15 d) — specs/488-scoring-delta-rules/test-results/gates.md
**W3′ rule (L-10):** a HIGH from T072 to T075 is fixed by FX before T076 and T077 start, in the files it names, with one push. Other findings wait for T079.

- [X] T072 (W3′ · E2E · tester) Offline end-to-end in a scratch clone:
  - SC-4(a), SC-4(c), SC-5's code half, SC-6 and SC-7;
  - a PR 1-written baseline loads (S-17);
  - coverage of at least 80%;
  - pre-state failures unchanged (0.30 d) — specs/488-scoring-delta-rules/test-results/offline-pr2.md
- [X] T073 [P] (W3′ · ADR · architect) Checkpoint P1′, over PR 2's diff against the contract (0.15 d) — specs/488-scoring-delta-rules/test-results/checkpoint-pr2.md
- [X] T074 [P] (W3′ · REV · code-reviewer) Code review of PR 2's diff (0.15 d) — specs/488-scoring-delta-rules/test-results/review-pr2.md
- [X] T075 [P] (W3′ · SEC · security-analyst) Security scan of PR 2: the return files and verdicts as untrusted input, `carried_data` marking, path guards, caps, and forbidden characters (FR-22, RK-7) (0.15 d) — specs/488-scoring-delta-rules/test-results/security-pr2.md
- [X] T076 [P] (W4′ · L′ · tester) [MANUAL-ONLY] L5, in a second tester session beside L6: two `/tachi.threat-model` runs on `examples/mermaid-agentic-app` with the release candidate. Compare the likelihood distribution with L0's (descriptive only, RK-8). Record:
  - the layers of components whose name decides them, which must be identical (SC-5);
  - the count of components whose layer differs between the two runs, among those decided by type or description;
  - the count of findings whose pattern differs.

  The two counts are SC-5's published variance, and they feed T081's item 7 (PM W-3) (0.30 d) — specs/488-scoring-delta-rules/test-results/live-L5.md
- [X] T077 (W4′ · L · tester) [MANUAL-ONLY] L6:
  - `/tachi.threat-model` on the `arch-change` fixture with its baseline, then `/tachi.risk-score`;
  - record SC-4(b) and SC-4(d), the candidate count, peak orchestrator context against TW-CTX, each reassess dispatch's duration (L-5), and SC-7 observed (0.50 d) — specs/488-scoring-delta-rules/test-results/live-L6.md
- [X] T078 (W4′ · PM · product-manager) Rulings, before T079:
  - on TW-CTX and TW-L;
  - on SC-4(b): claimed, or a known limit;
  - on any `WATCH_SECONDS_REASSESS` re-amend that L-5 triggers;
  - in advance, whether an attempt voided by an environment fault recorded under H13 (the wrong effort level, or a harness failure) counts toward TW-L (team-lead I-4).

  The PM writes its own record, not `gates.md` (L-9) (0.10 d) — specs/488-scoring-delta-rules/test-results/rulings-pr2.md
- [X] T079 (W4′ · FX · senior-backend-engineer) The priced fix wave: fix L5's and L6's findings (and T072 to T075's) in the files they name. Apply any `WATCH_SECONDS_REASSESS` re-amend that T078 rules on, in `scripts/tachi-stage.py`, so that T080 runs on it. Then push once, with T079a's text in the same commit (architect M-11, team-lead W-8) (0.40 d) — files named by the findings; scripts/tachi-stage.py
  - from W3′ (T072 to T075; the records hold each fix and its files): EE-1 to EE-3 (`offline-pr2.md`), CK-1 to CK-7 (`checkpoint-pr2.md`), RV-1 to RV-8 (`review-pr2.md`) and SX-2 to SX-6 (`security-pr2.md`). SX-1, the one HIGH, was fixed in W3′ (`b94ebf5d`);
  - from W3′'s FX lane: `parse_reference_set` is quadratic on an unclosed fence under Section 9 (an open fence and 20,000 blank lines take 1.4 s, so a few MB take hours). It is on `main` too. The fix, in `scripts/tachi_parsers.py`'s Section 9 fence pattern, needs its own equivalence test; `gates.md` (W3′) has the timings;
  - the architect's proposed rulings 51 to 56 (`checkpoint-pr2.md`) go into the contract once T078 has the PM's word on 51, 52 and 56, which users see. CK-1 needs ruling 55, CK-3 ruling 56, and CK-2 and RV-7 ruling 54 (delete the V3 branch unless L6 fires V3)
- [X] T079a [P] (W4′ · ADR · architect) Beside T079: any `WATCH_SECONDS_REASSESS` re-amend in ADR-050 D6 and pr2 §5, landing in T079's commit (0.05 d) — docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md, specs/488-scoring-delta-rules/contracts/pr2-detection.md
- [X] T080 (W4′ · L · tester) [MANUAL-ONLY] **Not run:** T078 ruled its condition unmet (ruling 9c), so attempt 2 stays unused. Contingent: re-run L6 on the fix build. This is attempt 2, and TW-L holds (0.30 d) — specs/488-scoring-delta-rules/test-results/live-L6-a2.md

## Phase 2.7: PR 2 close-out (W5′)

- [X] T081 (W5′ · PM · product-manager) Drafted during W4′, and finished with T076's and T077's numbers. PR 2's binding release notes: the spec's per-PR table (FR-25 items 1 to 11), plus G-5's PR 2 additions:
  - the §9 warning codes and notes, and which of them change the run's status;
  - the 30-finding condition;
  - the `AGP-` `Related:` line;
  - the components table's layer column now comes from code, and an earlier `threats.md` shows its layers as pr2 §6's release note says (FR-25 item 4, L-2);
  - from T046's PM review: an `AGP-` finding can be resolved on an unchanged file; a finding can be RESOLVED and come back as NEW in one run, with a new alert and review date; generated findings are Medium, at most three a run; a mention isn't an agent, and labels match whole words and stems; Section 8 lists each UPDATED finding; when a component counts as removed; and pr2's known limits (descriptions, shortened mentions, respelled names, no comparable file, a moved section);
  - in item 5: "Section 4c's rows for resolved findings are filled by tachi from the baseline row and the validated reason" (PM ruling on the sixth surface);
  - from the PM's review of the W1′ rulings, word for word:
    - items 1 and 6: "The trust-exploitation and misinformation agents no longer rate a high-stakes use (such as medical, legal or financial advice) High or Critical whatever the likelihood. High stakes now set the impact to HIGH, and the risk level comes from likelihood and impact together, so an unlikely attack is Medium and a likely one is Critical. Carried ratings change only when a finding is re-assessed. One exception remains: model-theft findings about runaway usage costs keep their minimum rating of High, or Critical in some multi-tenant services.";
    - item 6: "When the evidence fits two likelihood levels equally well, tachi rates the finding MEDIUM and names both levels in the threat text, or in the reason when it re-assesses a carried finding.";
    - item 4, after pr2 §6's sentence: "This includes the PDF report and the infographics. A finding whose component isn't in Section 1 is shown as Unclassified, or left out of the infographic's layer heatmap. The older file's own Risk by MAESTRO Layer table isn't recounted, so its counts can differ.";
    - items 2 and 9: "A generated `AGP-` finding carried from an older file keeps its pattern, and tachi doesn't add a second one for that pattern. If the older file's Section 7 table can't be read, or the file gives the finding no pattern, the first run can add one repeat for each pattern. Later runs add no more.";
  - in item 7: the layer and pattern variance from T076's counts (SC-5);
  - in item 8: the pass's cost from T077 (the candidate count, peak context, and dispatch durations).

  Show the maintainer, beside M-4, S-15's three RESOLVED texts, the description limit on `AGP-` findings, the RESOLVED and NEW pair, and ruling 36 (a high-stakes finding can now rate lower). Public text only (H8). Copy them into the PR body (PM W-2) (0.25 d) — specs/488-scoring-delta-rules/release-notes-pr2.md
- [X] T082 (W5′ · ADR · architect) After T083: set the PR 2 amendments' status with PR 2's merge SHA, and PR 1's with T042's. This lands on `main`, in the deliver-stage docs commit. The script re-amend lives in T079 and T079a (architect M-11) (0.05 d) — docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md, docs/architecture/02_ADRs/ADR-020-maestro-layer-classification.md, docs/architecture/02_ADRs/ADR-026-pattern-classification-mechanism.md, docs/architecture/02_ADRs/ADR-031-misinformation-agent.md, docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md
- [X] T083 (W5′ · X · devops) Merge PR 2: check H10; check its title starts `fix(488):`; squash-merge; confirm the release-please PR opens, with a marker commit if not (0.15 d) — (GitHub)
- [X] T084 (W5′ · X · devops) Follow-ups (H11):
  - tick N9, N10 and N11 on #397 (reopen it if it closed);
  - comment on #364 (the affected examples and their expected changes, FR-24), #424 (what remains) and #477 (FR-19's decision);
  - file the zone-keyword substring follow-up (PM I-3) and one for the severity floor of model-theft's Pattern Category 11, which ruling 36 left to ADR-034 (0.15 d) — (GitHub: #397, #364, #424, #477, new issue)

---

## Dependencies & Execution Order

### Phase dependencies
- **1.1 → 1.2:** T005 gates W1. T005a gates only T043 and PR 2; it doesn't hold W1.
- **1.2 → 1.3 to 1.6:** T011's slice gates S2's and S4's story tasks, and S1's later commits gate the rest (see the checkpoints after T012: T013 → T015; T016 → T017, T022; T021 → T024b). T006, T007, T014, T023 and T025 come before the code they test.
- **1.3 to 1.6 → 1.7:** every PR 1 story task, and T085, land before T030.
- **1.7 → 1.8:** T031 to T040 green, and TW-SC9 not fired, before T041 and T042.
- **1.9 runs off-branch** during W1 to W3, after S4 returns (the cap) and after T005a's answer. If V2 is taken, T043 and T044 don't start.
- **2.1 → 2.2:** T042 (PR 1 merged), then T048 (TW-ADR), then W0′'s lanes: T044a, T045, T049, T049a, T086, T088 and T047. T048a integrates them.
- **2.2 → 2.3 to 2.5:** T048a's integration commit gates W1′.
- **Within PR 2:**
  - US6 (T050 to T054) and US7's references and readers (T055 to T057) start first;
  - T059a and T059 (the forms and the joiner, one commit) need T049 and T049b; T088b and T063's last slot need that commit;
  - T062 and T063 need T049b, and T062 needs T061;
  - US5 needs T058's `agp.json`, T049's and T049b's schemas, and PR 1's `architecture_change`;
  - T071a integrates W1′ and is W2′'s base. TW-ESC is ruled there, before any W2′ task;
  - T064's pins are committed first (H4), and T065 reads them last; T087 follows T066's hand-off.
- **Every wave's base commit is green** (T030, T048a, T071a, T071). No known-red set is carried (R2-H1).
- **2.5 → 2.6 → 2.7.** A HIGH from W3′ is fixed before W4′'s live rows (L-10). T082 follows T083.

### Story dependencies
- US1, US2 and US3 are independent once T011 lands.
- US4 needs US3's resolver and raise (T019), because FR-5's trust row recomputes with them.
- PR 2's US6 is independent.
- US7 needs T044, T044a and T049.
- US5 needs US7's `layers` (T058) and joiner tables (T059), T049b's pass schemas, and PR 1's `architecture_change`. FR-12 to FR-16 ship together, never before FR-10 (T050).

### The critical path
T003 → T005 → T010 → T011 → T019 → T015 → T024a → T017 → T024b → T030 → T031 → T032 → T035 → T039 → T040 → T041 → T042 → T048 → T049 → T048a → T061 → T062 → T063 → T071a → T065 → T066 → T087 → T071 → T072 → T077 → T078 → T079 → T080 → T081 → T083 (→ T082 on `main`).

**The bottlenecks:**
- **W1:** S2, the renderer. It starts on T011's commit (0.55 d) and runs 1.40 d of serial work (T019 → T015 → T024a → T017 → T024b), which makes W1 2.20 d on the plan basis to the gate. S1's T021 lands at 1.50 d, 0.15 d before T024b needs it.
- **D1:** `tachi_parts.py` and the joiner, 2.70 d on the plan basis across W0′ to W2′:

  | T049 | T049b | T059a | T059 | T065 | T066 |
  |---|---|---|---|---|---|
  | 0.50 | 0.40 | 0.25 | 0.50 | 0.70 | 0.35 |

  It paces W0′ (0.50), and, with O3's T087 after T066, W2′ (1.15). In W1′ it carries 1.15 d. T060 is on O3, so D1 doesn't pace W1′.
- **D4:** paces W1′, at 1.40 d.

Neither S2 nor D1 can be split by file.

## Parallel Examples

**W1:** T008 (F) and lane S3 (T018, T020, T026, T027, T028, T085) start at once. S4 runs T012 at once. Lane T runs one task at a time: T006 → T014 → T007 (its decision-table cases first, committed by about 0.5 d, H4) → T025 → T009. S1 runs T010 → T011 → T013 → T016 → T021. Once T011 commits on S1's branch:
- S2 runs T019 → T015 (after T013) → T024a → T017 (after T016) → T024b (after T021);
- S4 runs T023 → T022 (after T016);
- D2 runs T043 → T044 once S4 returns and T005a's answer allows it.

**W0′:** T048 first. Then D2: T044a; D1: T049; D4: T049a (its `test_runtime_floor_374.py` edit after T045); O3: T086; F: T088; X: T045; PM: T047. T048a integrates and pushes.

**W1′** (five SBE lanes, at the cap):
- D3: T052 → T050 → T051 → T054 → T053 (T053 after T056's `component_layers` commit);
- D2: T055 → T056 → T057;
- D4: T058 → T062 (after T061 and T049b) → T063 (its last slots after T056's checkpoint and T059's commit);
- D1: T049b → T059a → T059 (one commit);
- O3: T060;
- F: T061 → T088b (after T059's commit).

T071a integrates the wave.

**W2′:**
- D1: T065 (T064's pins read last) → T066;
- D4: T064 (pins first, H4) → T067;
- O3: T068 → T069, then T087 (after T066's hand-off);
- X: T070.

## Implementation Strategy

1. **PR 1 first, complete on its own** (US1 to US4). It carries the worst defect (borrowed scores) and needs no orchestrator run.
   - **MVP inside PR 1:** US1 with US2. FR-1 and FR-3 must ship together, with FR-5 (US4), so PR 1 is never cut below US1 to US4. FR-5, FR-22 and FR-25 are never cut.
2. **PR 2 in build order:** US6 (FR-10, FR-11), then US7 (FR-17 to FR-20), then US5 (FR-12 to FR-16).
   - Before W1′, valve V2 can move US7 to its own issue (maintainer decision). TW-0 fired, so T005a asks now, before T043. T003a states the cut set: which of T043, T044 and T055 to T060 leave, and what US5 keeps for T063 and T065 (at least `route`'s closed data and the `layers.json` and `agp.json` reads; PM I-6).
   - After W1′, valve V3 can move US5 to a third PR under #488, as one unit (PM decision). V3's joiner fallback is already in T065.
3. **Every PR ends with a live run on its release candidate** (Constitution VII), with one priced fix wave (KB 28).

## Step 2f: Rubric Self-Check (teamlead-review.md feasibility axes)

- **Task feasibility: PASS, with TW-0 fired.**
  - Every task is 0.05 to 0.60 d, with an exact path and a contract section.
  - The dependencies are explicit.
  - The projection (8.6 d) is above TW-0. T005a puts V1 and V2 to the maintainer before any PR 2 work, and PR 1 isn't held.
- **Agent assignments: PASS.**
  - Only roster names are used.
  - `tester` lanes write pytest or records only.
  - Gates go to `orchestrator`.
- **Parallel execution: PASS.**
  - Five SBE lanes run in W1, with D2 deferred by the cap. W0′ runs four, W1′ five (D1 to D4 and O3) and W2′ three.
  - One writer per file per wave:
    - `check-threat-model.py` passes from D4 (W0′) to D3 (W1′) to D4 (W2′);
    - `test_contract_text_374.py` passes from S3 (W1) to O3 (W0′, W1′ and W2′);
    - `test_runtime_floor_374.py` passes from X then D4 (W0′) to D1 (W1′);
    - `orchestrator.md` passes from O3 (W0′, W1′) to D1 (W2′);
    - `tachi_parts.py` stays with D1 in PR 2;
    - the one in-wave exception is `test_runtime_floor_374.py`, from X to D4 in W0′, after T045's commit.
- **Capacity constraints: PASS, with S2, D1 and D4 named as bottlenecks.**
  - There is no float on the critical path. T039 and T079 (the priced fix lanes) and T080 (the contingent re-run) are inside the central projection, on the path.
  - Float sits off the path:
    - D2 in W1 to W3 (about 1 d, if V2 isn't taken);
    - T046 (architect, W2 to W3);
    - T040, T041 and T081 (PM, drafted early).
  - The ceiling (14.3 d) carries two second attempts and a second fix wave.
  - The critical path is listed.
