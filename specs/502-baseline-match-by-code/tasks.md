---
description: "Task list for Feature 502: no new finding is filed under an old one"
---

# Tasks: No New Finding Is Filed Under an Old One

**Input**: Design documents from `specs/502-baseline-match-by-code/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/idmap-check.md

**Tests**: required (constitution VI, spec FR-4 to FR-9). A test that pins new behavior is written first and seen to fail.

**Organization**: by user story. The wave in each task says when it runs. "Contract" means [`contracts/idmap-check.md`](contracts/idmap-check.md), and it governs where a task words something differently.

> **Definition of Done** (canonical bar = constitution VII):
> 1. ✅ Pushed to Production: the patch release that holds this feature is published, together with #511 unless the maintainer decides otherwise.
> 2. ✅ Tested: all automated tests pass, and live runs R1 to R4 meet or record SC-1 to SC-5.
> 3. ✅ User Validated: the maintainer reads R1's report and the release notes, and confirms them.

<!-- DOD-ACK -->

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run beside the other [P] tasks of its wave (different files, nothing unfinished to wait for)
- **[Story]**: US1 (nothing new is dropped), US2 (I know what NEW means), US3 (I know what changed)
- **[MANUAL]**: a live Claude Code session. Claude drives it

## Lanes

One writer for each file. Each lane works in its own worktree, and nobody commits while another agent is writing in the same tree.

| Lane | Agent | Owns |
|---|---|---|
| X | `devops` | the gate environments, pushes, issues, merge, release |
| ADR | `architect` | ADR-018, ADR-050, the checkpoints |
| F | `tester` | `tests/scripts/generate_large_arch_fixture.py`, `tests/scripts/fixtures/large_arch/pr2-runs/`, `tests/scripts/test_fixture_374.py` |
| A | `senior-backend-engineer` | `scripts/tachi_parts.py`, `scripts/tachi-stage.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_reassessment_pass.py` |
| B | `senior-backend-engineer` | `scripts/check-threat-model.py`, `scripts/join-threats-md.py`, `scripts/assemble-report.py`, the two templates, `schemas/finding.yaml`, `test_threat_model_checks.py`, `test_threats_md_join.py`, `test_report_assembly.py`, `test_runtime_floor_374.py`, `test_write_confinement.py` |
| C | `senior-backend-engineer` | every instruction and reference file, the command, the architecture pages and the mirror, `README.md`, the earlier contracts, the workflow's `paths:` list, `test_contract_text_374.py`, `test_contract_text_488.py` |
| G | `orchestrator` | wave integration and the gate records |
| L, RD | `tester` | the live records, and the blind reading |
| REV, SEC | `code-reviewer`, `security-analyst` | their review records |
| PM | `product-manager` | rulings and release notes |

The `tester` lanes write pytest or a markdown record, and never Gherkin.

---

## Phase 1: Setup (W0)

- [ ] T001 [P] Create Python 3.11 and 3.9 environments for the gates under `~/.tachi/runs/502/`, copy `~/.tachi/tools/488/gate.py` there and point it at them. Run the 26 modules of `f374-offline` and the 3.9 list on the branch's current tip in a scratch clone, side by side, and record the result as the pre-state in `specs/502-baseline-match-by-code/test-results/gates.md` (X)
- [ ] T002 [P] Amend `docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md` and `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` as contract section 8 lists, each with a dated note marked `Proposed (Feature 502)` until the merge, and add FR-10's sentence word for word to ADR-050's Known limitations in place of the similarity step's entry. Keep the texts that tests read: ADR-018's pointer to `baseline-correlation.md`, and ADR-050's end-marker quote and completion rule (ADR)

**Checkpoint**: the pre-state is green, and the architect has accepted the amendments. No W1 code starts before T002 is accepted. Lane F may start at once.

---

## Phase 2: Foundational (W0 to W1)

These block US1 and US2.

- [ ] T003 [P] Change the fixture generator `tests/scripts/generate_large_arch_fixture.py` so that `forms` and `truncation` write plain IDs only, with a row for each finding that was filed or merged, and so that `threats-md` and `threats-md-legacy` hold dispatch records and an `idmap.json`. Regenerate `tests/scripts/fixtures/large_arch/pr2-runs/` and update `tests/scripts/test_fixture_374.py`. The suite stays green on the old scripts. Commit it alone, and list in the commit message what each scenario gained (F)
- [ ] T004 [P] Write the table tests for the rules in `tests/scripts/test_tachi_parts.py`, one row for each `rule` of contract section 2, one for each edge case in the spec, an entry that uses a planned `AGP-` ID, a carried ID whose own row is also missing, and a valid map in each mode. See them fail (A)
- [ ] T005 Add `idmap_problems` to `scripts/tachi_parts.py`, correct `validate_idmap`'s docstring, and add `architecture:unchanged` to `ADVISORY_CODES` and its pin in `tests/scripts/test_tachi_parts.py`. Commit it as soon as T004 passes, because lane B needs it (A, after T004)

**Checkpoint**: T005 is given to lane B, and T003 to lanes A and B.

---

## Phase 3: User Story 1, nothing new is dropped (Priority: P1) 🎯 MVP

**Goal**: every returned finding is a row under its own ID, and code refuses anything else.

**Independent Test**: a map that breaks each rule is refused by name with no plan written, and R1 shows a row for every returned finding.

### The planner (lane A, W1)

- [ ] T006 [US1] Give the `threats-md` harnesses in `tests/scripts/test_tachi_stage.py` and `tests/scripts/test_reassessment_pass.py` one helper that writes records and a map from the manifest's `open`, so that every planning test has a valid map. The suite stays green on the old planner (A, after T003)
- [ ] T007 [US1] Write the planner's tests in `tests/scripts/test_tachi_stage.py`: each rule refused with exit 3, the exact printed object, the one stderr line, no new file under `.tachi-build/threats-md/`; several problems listed at once; a missing map, and an invalid one with the loader's reason; exit 2 for each of the record cases in contract section 3, an absent and an empty `records/` included; a valid map in each mode; and the suite's older baselines listed and planned over (FR-12). Update the two exit-code tables, so that 3 belongs to `reconcile` and to `plan --stage threats-md`. See them fail (A, after T006)
- [ ] T008 [US1] Read the records and the map in `scripts/tachi-stage.py`'s `_plan_threats_md`, call `idmap_problems`, and print the refusal from `_run_plan`, as contract section 3 says. Correct the module docstring's exit codes (A, after T005 and T007)
- [ ] T009 [US1] Drop `location_key` from `baseline_index` in `scripts/tachi-stage.py`, and from its tests in `tests/scripts/test_tachi_stage.py`. Prove that `threats.sarif` built from one `threats.md` is byte-identical before and after (A, after T008)

### The check after the join (lane B, W1)

- [ ] T010 [US1] Make the `World` in `tests/scripts/test_threat_model_checks.py` take its manifest's `open` from its own `threats.md`, and move the one test in `tests/scripts/test_threats_md_join.py` that writes its map after the join. Both suites stay green on the old scripts (B, after T003)
- [ ] T011 [US1] Rewrite the six edits in `tests/scripts/test_threat_model_checks.py` that use `=` or `>` as refusals, and add one case for each rule after the join: exit 4, code `provenance`, the message and the `finding_ids` of contract section 5, with one map that breaks a dispatch rule and a finding rule together. See them fail (B, after T010)
- [ ] T012 [US1] Take the map's problems in `scripts/check-threat-model.py` from `idmap_problems`, as contract section 5 says. Remove the old key, length and target tests, keep the prefix test, the entry test, the counts and the `id:reissued` warning, and correct the docstrings and the error text (B, after T005 and T011)

### The instructions (lane C, W1)

- [ ] T013 [US1] Write the FR-2 search test in `tests/scripts/test_contract_text_488.py`: over every file that `scripts/install.sh` installs and the maintained architecture pages, no text teaches the match, the three entry forms, the similarity step, numbering from 1 without the baseline case, or NEW as absent from the baseline. It lists each exception by file and reason, such as the attack trees' own similarity rule. See it fail (C)
- [ ] T014 [US1] Rewrite `.claude/agents/tachi/orchestrator.md`: Phase 0's projection line, Phase 3's summary, Phase 3a as numbering only, the numbering rules of the STRIDE and AI tables, the ID map, the write-once rule's three exceptions with every text that says "once" (lines 217, 601, 663 and 731), and plan's exit 3 with the repair table and the failure reply, in contract section 4's words. A list is never cut to fit a wrong `count`. Add contract section 4's `--detail` sentence to Step F of `.claude/commands/tachi.threat-model.md`, with a test that pins it (C, after T002 and T013)
- [ ] T015 [US1] Take the match, the similarity step and the location key out of `.claude/skills/tachi-orchestration/SKILL.md`, `.claude/skills/tachi-orchestration/references/baseline-correlation.md` and `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md`, and correct the lines that research.md names in `coverage-requirements.md`, `sarif-specification.md`, `dispatch-rules.md`, `output-schemas.md`, `finding-format-shared.md` and `adapters/claude-code/agents/references/validation-checklist.md` (C, after T014)
- [ ] T016 [US1] Amend F-374's contracts `cli.md`, `threat-model-records.md`, `part-files.md` and `module-signatures.md` under `specs/374-large-architecture-pipeline-resilience/contracts/`, each with a dated note and only where contract section 8 says, and move the pins in `tests/scripts/test_contract_text_374.py` with them (C, after T015)
- [ ] T017 [US1] Correct `docs/architecture/01_system_design/README.md` (the old match, its diagram, the projection's fields) and its mirror `tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md` in the same commit, the match and the #502 limit in `docs/architecture/00_Tech_Stack/README.md`, the limit in `docs/architecture/README.md`, and the two sentences of `README.md` (lines 325 and 364) in the PM's words (`.aod/results/pm-502-plan.md`, PM-14). Add to the `paths:` list of `.github/workflows/tachi-install-fidelity.yml` each file that the contract-text tests read and the list lacks, F-374's `cli.md` included, so that a change of text alone still runs them (C, after T016)

**Checkpoint**: US1 works offline.

---

## Phase 4: User Story 2, I know what NEW means (Priority: P2)

**Goal**: the report defines NEW honestly, and an unchanged architecture gets a note.

**Independent Test**: every printed definition reads the same, and three seeded runs give the note only for the unchanged file.

- [ ] T018 [US2] Change the definition of NEW in `scripts/join-threats-md.py`, `scripts/assemble-report.py`, `templates/tachi/output-schemas/threats.md` (the table and the worked example), `templates/tachi/output-schemas/threat-report.md` and `schemas/finding.yaml`, with its pins in `tests/scripts/test_threats_md_join.py` and `tests/scripts/test_report_assembly.py` (B, after T012)
- [ ] T019 [US2] Add FR-9's note to `scripts/check-threat-model.py`, tests first in `tests/scripts/test_threat_model_checks.py`: unchanged, changed, unknown, and a run whose only NEW findings are `AGP-`. Update the tests that now also get the note (B, after T018). *First to go if the work runs long (V1)*
- [ ] T020 [US2] Amend `specs/488-scoring-delta-rules/contracts/pr2-detection.md` (the definition of NEW, the note codes, the delta rule's NEW row, and lines 468 and 474), move the pins in `tests/scripts/test_contract_text_488.py`, and name the new note in `.claude/commands/tachi.threat-model.md` (C, after T017)

**Checkpoint**: US2 works offline.

---

## Phase 5: User Story 3, I know what changed (Priority: P2)

**Goal**: the release notes explain the longer list.

**Independent Test**: a reader with only the release notes can answer FR-13's four points.

- [ ] T021 [P] [US3] Write `specs/502-baseline-match-by-code/release-notes.md` with FR-13's four points, the measured figures and FR-10's sentence. Point 4 has two versions, one for a release with #511 and one without it (PM, W2)

---

## Phase 6: Integration, reviews and live runs (W2 to W4)

- [ ] T022 Integrate the lanes, T003 first, each lane's commits as they are. The drift tests compare one lane's contracts with another's code, so they count only here, and nothing is pushed between lanes. Run the eleven touched modules, then `f374-offline` with its coverage gate, the 3.9 list, `test_write_confinement.py` and `test_baseline_owasp_rekey.py`, each in its own worktree and all side by side. Record them in `specs/502-baseline-match-by-code/test-results/gates.md` (G, after T001 to T020)
- [ ] T023 Push once and watch CI on that commit. A red job with no clear cause goes to `debugger` before the next push (X, after T022)
- [ ] T024 [P] Architect checkpoint on the integrated diff against the contract, AR-1 to AR-11 included, in `specs/502-baseline-match-by-code/test-results/checkpoint.md` (ADR, after T022)
- [ ] T025 [P] Code review of the integrated diff, the fixture commit included, in `specs/502-baseline-match-by-code/test-results/code-review.md` (REV, after T022)
- [ ] T026 [P] Security review: the map and the records as untrusted input, and what a refusal prints, in `specs/502-baseline-match-by-code/test-results/security-review.md` (SEC, after T022)
- [ ] T027 [P] Take the fold logic out of the analysis scripts in `~/.tachi/runs/502/`, and write one script that compares a run's records, map, rows and agents' replies, lists its warnings, and counts refusals from the transcript. Try it on the kept runs B2 and C (L, W2)
- [ ] T028 [MANUAL] [US1] R1: the release candidate installed by `scripts/install.sh` in a scratch project, on `examples/agentic-app` with its shipped report as the baseline and without `--skip-report`. It passes by plan section 7. Record SC-1, SC-2a, the note, the definition of NEW in `threats.md` and `threat-report.md`, any `id:reissued` warning and the Claude Code version in `specs/502-baseline-match-by-code/test-results/live-R1.md` (L, after T024 to T027)
- [ ] T029 [P] [MANUAL] [US1] R3, beside R1: a throwaway install set up as `quickstart.md` says, with only the matching text from v4.48.9. It passes by plan section 7. Record SC-5, the length of each repaired list against the agent's reply, and any `id:reissued` warning in `specs/502-baseline-match-by-code/test-results/live-R3.md` (L)
- [ ] T030 [P] [MANUAL] [US1] R4, beside R1: the same architecture without a baseline. Record SC-3's valid map in `specs/502-baseline-match-by-code/test-results/live-R4.md` (L)
- [ ] T031 [MANUAL] [US1] R2: a second generation over R1's report. Record SC-4, the growth and any `id:reissued` warning in `specs/502-baseline-match-by-code/test-results/live-R2.md` (L, after T028)
- [ ] T032 [P] [US1] SC-2b: a reader that has seen no hypothesis compares R1's agents' replies with their rows, and records each row that lost a detail or no longer states its agent's threat, in `specs/502-baseline-match-by-code/test-results/reading-R1.md` (RD, after T028)
- [ ] T033 Rule on the live results: any repair that wasn't forced, any `id:reissued` warning, SC-2b's losses, and what goes into the fix wave, in `specs/502-baseline-match-by-code/test-results/rulings.md` (PM, with the architect for a repair; after T029 to T032)
- [ ] T034 The fix wave (W4): the fixes that T033 names, in the lane that owns the file, a review of the fix's own diff, the gates of T022, one push, and the live runs that a changed shipped file affects, at most two attempts for each. Skipped if T033 names none (G)

**Checkpoint**: SC-1 to SC-5 are met or recorded. The PR is complete and waits.

---

## Phase 7: The hold, the merge and the closure (W5)

- [ ] T035 Mark the PR as complete and held: update its body, comment on #511 with the date, and start the 7 calendar days of TW-HOLD (X, after T034)
- [ ] T036 When #511 is ready, or the maintainer decides otherwise (plan section 8 says when to ask): take `main` in, repeat the live runs that a changed shipped file affects, test both branches together, and repeat here any live run that used a file which #511 changes. Record it in `specs/502-baseline-match-by-code/test-results/gates.md` (G)
- [ ] T037 Merge back to back through `devops`, this PR first. Leave #503 and #364 out of the squash body, because release-please turns a reference into a closing keyword. Check that the release PR opens, publish it with T021's notes in full, and check that #503 and #364 are still open (X, after T036)
- [ ] T038 Close out: replace #502's second acceptance criterion on the issue with M-1 and M-2 and a link to the PRD, then close it. Close #475 with the evidence. Add the reproduction's watch evidence to #503. File NG-3's follow-up, and NG-6's if T032 found a loss. Seed the validated board cache before any issue script runs (X, after T037)

---

## Dependencies

```
T001, T002, T003 start together
T004 → T005 → T008, T012
T003 → T006 → T007 → T008 → T009          (lane A)
T003 → T010 → T011 → T012 → T018 → T019   (lane B)
T002 → T014; T013 → T014 → T015 → T016 → T017 → T020   (lane C)
all of W1 → T022 → T023, T024, T025, T026
T024..T027 → T028, T029, T030 → T031, T032 → T033 → T034 → T035 → T036 → T037 → T038
```

- **Critical path**: T003 → T006 → T007 → T008 → T022 → T024 → T028 → T031 → T033 → T034, then the hold.
- **Story order**: US1 stands alone. US2 can ship only with US1. US3 describes both.

## Parallel Examples

- **W0**: T001, T002, T003 and T004.
- **W1**: lanes A, B and C, each in its own worktree. B waits for T005 only at T012.
- **W2**: the gate suites side by side, then T024, T025 and T026 together, with T021 and T027 beside them.
- **W3**: T028, T029 and T030 together, then T031 and T032 together.

## Implementation Strategy

- **MVP**: US1 (T001 to T017). It removes the defect.
- **Then** US2 and US3, which make the longer list readable. All three ship in one PR.
- **If it runs long**: T019 goes first. Nothing else goes without the product manager.
- **Pushes**: the plan stage's, T023's and T034's, plus one if `main` moves during the hold.

## Estimate

In eng-days, from the feasibility check (planning 1.5, floor 1.0, ceiling 3.0). The plan stage's 0.30 is spent.

| Wave | Tasks | Days |
|---|---|---|
| W0 | T001 to T003's start | 0.05 |
| W1 | T003 to T020 | 0.35 |
| W2 | T021 to T027 | 0.15 |
| W3 | T028 to T033 | 0.25 |
| W4 | T034 | 0.20 |
| W5 | T035 to T038 | 0.20 |
| **Left** | | **1.20** |

## Trip-Wires

From the feasibility check: TW-0 (now), TW-ESC (end of W1), TW-REPAIR (R1, R2, R4), TW-READ (T032), TW-L (a second failed attempt), TW-CI (a red run with no cause) and TW-HOLD (T035). TW-M is met: the maintainer confirmed M-1 to M-4 on 2026-12-27.

## Coverage

| Requirement | Tasks |
|---|---|
| FR-1 | T008, T012, T014 |
| FR-2 | T013 to T017, T020 |
| FR-3 | T009, T015 |
| FR-4 | T004, T005, T007, T008 |
| FR-5 | T007, T008, T014, T029 |
| FR-6 | T011, T012 |
| FR-7 | T013, T015, T038 |
| FR-8 | T018, T020 |
| FR-9 | T005, T019, T020 |
| FR-10 | T002, T021 |
| FR-11 | T002 |
| FR-12 | T007, T009 |
| FR-13 | T021, T037 |
| S-5, S-7 | T014, T028 to T033 |
| SC-1, SC-2a | T028, T031 |
| SC-2b | T032, T033 |
| SC-3 | T007, T030 |
| SC-4 | T031 |
| SC-5 | T029 |
