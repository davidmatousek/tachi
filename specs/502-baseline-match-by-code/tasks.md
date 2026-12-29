---
description: "Task list for Feature 502: no new finding is filed under an old one"
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "Every FR, SC and spec ruling has a task, with no scope creep. AR-1 and the reworded PM-10 confirmed. PM-19 to PM-28 folded in as worded (the maintainer's confirmation, the W2 gate, the live records, re-rulings, merge order, closure, the repair pins, the DoD), and INFO PM-29 to PM-31 too. Full review: .aod/results/pm-502-tasks.md"
  architect_signoff:
    agent: architect
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "0 CRITICAL, 0 HIGH, 5 MEDIUM, 6 LOW (AR-12 to AR-22), all folded in; no new round needed. The claims that suites stay green were tried with a prototype in scratch clones: T003 and T010 were reworded for it. Full review: .aod/results/architect-502-tasks.md"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-27
    status: APPROVED_WITH_CONCERNS
    notes: "Projection 1.65 eng-days in all (floor 1.1, ceiling 3.1), 1.35 left. TW-0 doesn't fire. TL-1 to TL-13 folded in; AR-12's wording of T003 replaces TL-5's. Full review: .aod/results/team-lead-502-tasks.md"
---

# Tasks: No New Finding Is Filed Under an Old One

**Input**: Design documents from `specs/502-baseline-match-by-code/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/idmap-check.md

**Tests**: required (constitution VI, spec FR-4 to FR-9). A test that pins new behavior is written first and seen to fail.

**Organization**: by user story. The wave in each task says when it runs. "Contract" means [`contracts/idmap-check.md`](contracts/idmap-check.md), and it governs where a task words something differently.

> **Definition of Done** (canonical bar = constitution VII):
> 1. ✅ Pushed to Production: the release that holds this feature is published, together with #511 unless the maintainer decides otherwise.
> 2. ✅ Tested: all automated tests pass, with at least 80% coverage on new code. Live runs R1 to R4 meet SC-1, SC-2a, SC-3, SC-4 and SC-5, and SC-2b is recorded. The product manager has ruled on any miss before the merge.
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
| C | `senior-backend-engineer` | every instruction and reference file, the command, the architecture pages and the mirror, `README.md`, `docs/guides/ISOLATED_OPERATION_TACHI.md`, `docs/standards/CLAUDE_PERMISSIONS.md`, the earlier contracts, the workflow's `paths:` list, `test_contract_text_374.py`, `test_contract_text_488.py` |
| G | `orchestrator` | wave integration and the gate records |
| L | `tester` | the analysis scripts and the live records |
| RD | `tester`, a fresh instance that gets only R1's replies and rows, and never this file, the spec or lane L's records | the blind reading |
| REV, SEC | `code-reviewer`, `security-analyst` | their review records |
| PM | `product-manager` | rulings and release notes |

The `tester` lanes write pytest or a markdown record, and never Gherkin.

---

## Phase 1: Setup (W0)

- [X] T001 [P] Create Python 3.11 and 3.9 environments with `uv` under `~/.tachi/runs/502/` (`venv311`, `venv39`; the packages that `.github/workflows/tachi-install-fidelity.yml` installs). Copy `gate.py`, `derive-mods.py`, the three `.mods` files and `other.list` there from `~/.tachi/tools/488/`, and change `R` in both scripts to that directory. The shard plugin stays in `~/.tachi/runs/n3/plug`. Run `derive-mods.py` on the branch to confirm the lists. Then run, on the branch's current tip and each in its own scratch clone, all four lists side by side with `GATE_SLOTS=6`: `f374-offline` with its coverage gate, the 3.9 list, `tachi-pytest.yml`'s gated list (23 modules, `test_baseline_owasp_rekey.py` and `test_init_sh_substitution.py` included) and `other.list` (14 modules, `test_write_confinement.py` included). Two image tests of `test_extract_report_data.py` can time out under load: run that module alone before looking for a cause. Record the result as the pre-state in `specs/502-baseline-match-by-code/test-results/gates.md` (X)
- [X] T002 [P] Amend `docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md` and `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` as contract section 8 lists, each with a dated note marked `Proposed (Feature 502)` until the merge, and add FR-10's sentence word for word to ADR-050's Known limitations in place of the similarity step's entry. Keep the texts that tests read. ADR-018: its pointer to `baseline-correlation.md`, and it never says "UPDATED only when". ADR-050, word for word: the end marker's quote, the completion rule (exactly once), the sentence that records the hand-back frame with the predicate's first sentence, and "`TACHI THREAT MODEL FAILED` error". The gates of T022 cover them, and running `test_contract_text_374.py` and `test_contract_text_488.py` in a scratch clone is enough here (ADR)

**Checkpoint**: the pre-state is green, and the architect has accepted the amendments. No W1 code starts before T002 is accepted. Lane F, T004 and T013 may start at once.

---

## Phase 2: Foundational (W0 to W1)

These block US1 and US2.

- [X] T003 [P] Change the fixture generator `tests/scripts/generate_large_arch_fixture.py` so that `forms` and `truncation` write plain IDs only. The 12 returns that were filed or merged leave their records and the map, so each `count` and `local_ids` gets shorter and no `threats.md` changes. Give `threats-md` and `threats-md-legacy` the records and the map of `forms`. Regenerate `tests/scripts/fixtures/large_arch/pr2-runs/`, and update `tests/scripts/test_fixture_374.py`: no old entry form is left, and `truncation` now proves the kept-as-is form. `test_fixture_374.py`, `test_runtime_floor_374.py` and `test_write_confinement.py` stay green on the old scripts. Five tests of `test_threat_model_checks.py` don't, because they pin `forms`' old lists: give their names to lane B, and don't edit that file. Commit it alone, and list in the commit message what each scenario lost or gained (F)
- [X] T004 [P] Write the table tests for the rules in `tests/scripts/test_tachi_parts.py`, one row for each `rule` of contract section 2, one for each edge case in the spec, an entry that uses a planned `AGP-` ID, a carried ID whose own row is also missing, a valid map in each mode, the order of the list, and an ID with a leading zero. See them fail (A)
- [X] T005 Add `idmap_problems` to `scripts/tachi_parts.py`, correct `validate_idmap`'s docstring, and add `architecture:unchanged` to `ADVISORY_CODES` and its pin in `tests/scripts/test_tachi_parts.py`. Commit it as soon as T004 passes, because lane B needs it (A, after T004)

**Checkpoint**: T005 is given to lane B, and T003 to lane B. T008 goes to lane B too, as soon as it lands.

---

## Phase 3: User Story 1, nothing new is dropped (Priority: P1) 🎯 MVP

**Goal**: every returned finding is a row under its own ID, and code refuses anything else.

**Independent Test**: a map that breaks each rule is refused by name with no plan written, and R1 shows a row for every returned finding.

### The planner (lane A, W1)

- [X] T006 [US1] Give the `threats-md` harnesses in `tests/scripts/test_tachi_stage.py` and `tests/scripts/test_reassessment_pass.py` one helper that writes records and a map for the manifest's `open` IDs, less the unresolved keys of `checked.json`'s outcomes and the new IDs of `agp.json`. In `test_reassessment_pass.py`, the manifest's `open` first becomes those two sets and one new finding. Every planning test then has a valid map. The suite stays green on the old planner (A, after T005)
- [X] T007 [US1] Write the planner's tests in `tests/scripts/test_tachi_stage.py`: each rule refused with exit 3, the exact printed object, the one stderr line, no new file under `.tachi-build/threats-md/`, with an earlier plan's files and pointer unchanged; several problems listed at once; a missing map, and an invalid one with the loader's reason; exit 2 for each of the record cases in contract section 3, an absent and an empty `records/` included, and a bad record beside a bad map, which is exit 2; a valid map in each mode, the baseline one with a new finding on a carried finding's component whose agent gave it the carried finding's number, listed under a new ID; and the suite's older baselines listed and planned over (FR-12). Update the two exit-code tables, so that 3 belongs to `reconcile` and to `plan --stage threats-md`. See them fail (A, after T006)
- [X] T008 [US1] Read the records and the map in `scripts/tachi-stage.py`'s `_plan_threats_md`, call `idmap_problems`, and print the refusal from `_run_plan`, as contract section 3 says. Correct the module docstring's exit codes (A, after T005 and T007)
- [X] T009 [US1] Drop `location_key` from `baseline_index` in `scripts/tachi-stage.py`, and from its tests in `tests/scripts/test_tachi_stage.py`. Prove FR-3's other half in a scratch clone: `generate-threats-sarif.py` of v4.48.9 and of this branch give byte-identical files for one `threats.md`, and the goldens of `test_threats_sarif.py` don't change. Record both digests in `specs/502-baseline-match-by-code/test-results/gates.md` (A, after T008)

### The check after the join (lane B, W1)

- [X] T010 [US1] Give the test worlds that plan `threats-md` a map and files that agree. In `tests/scripts/test_threat_model_checks.py`, `World.pin` takes the manifest's `open` from its own `threats.md`, and gives `checked.json` an `unchanged` outcome for each carried row, under the case's own outcomes. When a case gives an outcome or a planned `AGP-` ID that the file lacks, `pin` adds that ID to `open`, so that the plan is accepted. Those cases assert the warning or the note, not the exit code. Correct the five tests on T003's list. In `tests/scripts/test_threats_md_join.py`, `planned_by_the_planner` writes records and a map for its NEW findings, and the arch-change test writes its map before the plan. Both suites stay green on the old scripts (B, after T003)
- [X] T011 [US1] Rewrite the six edits in `tests/scripts/test_threat_model_checks.py` that use `=` or `>` as refusals, and add one case for each rule after the join: exit 4, code `provenance`, the message and the `finding_ids` of contract section 5, with one map that breaks a dispatch rule and a finding rule together. `test_a_new_agp_finding_passes_only_when_agp_json_plans_its_id` becomes a refusal by the planner (`only-in-open`), so it stays red in lane B until T008's commit is taken in. See them fail (B, after T010)
- [X] T012 [US1] Take the map's problems in `scripts/check-threat-model.py` from `idmap_problems`, as contract section 5 says. Remove the old key, length and target tests, keep the prefix test, the entry test, the counts and the `id:reissued` warning, and correct the docstrings and the error text (B, after T005 and T011)

### The instructions (lane C, W1)

- [X] T013 [P] [US1] Write the FR-2 search test in `tests/scripts/test_contract_text_488.py`: over every file that `scripts/install.sh` installs and the maintained architecture pages, no text teaches the match, the three entry forms, the similarity step, numbering from 1 without the baseline case, or NEW as absent from the baseline ("genuinely new" included). It lists each exception by file and reason: the attack trees' own similarity rule, the counts that treat a correlation group as one, the loader's pattern and rule 1 in `scripts/tachi_parts.py`, the texts that forbid the three forms, an agent's own numbering (`finding-format-shared.md:192`), and the system design page's dated feature entries, this feature's included. See it fail. It goes green only on the integrated tree (C)
- [X] T014 [US1] Rewrite `.claude/agents/tachi/orchestrator.md`: Phase 0's projection line, line 68 ("reports every finding of this run as NEW" in place of "discovers genuinely new threats in isolation"), line 514's "merged, deduplicated", Phase 3's summary, Phase 3a as numbering only, the numbering rules of the STRIDE and AI tables, the ID map, the write-once rule's three exceptions with every text that says "once" (lines 217, 601, 663 and 731), and plan's exit 3 with the repair table and the failure reply, in contract section 4's words. A list is never cut to fit a wrong `count`. Add contract section 4's `--detail` sentence to Step F of `.claude/commands/tachi.threat-model.md`, with a test that pins it. Two more tests, written first, pin the repair: the table in `orchestrator.md` has a row for each `rule` that `idmap_problems` can report, and the text says that a list is never changed to fit a wrong `count` and that such a run fails at once (C, after T002 and T013)
- [X] T015 [US1] Take the match, the similarity step and the location key out of `.claude/skills/tachi-orchestration/SKILL.md`, `.claude/skills/tachi-orchestration/references/baseline-correlation.md` and `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md` (its write-once lines 26, 28 and 179 too), and correct the lines that research.md names in `coverage-requirements.md`, `sarif-specification.md`, `dispatch-rules.md`, `output-schemas.md`, `finding-format-shared.md` and `adapters/claude-code/agents/references/validation-checklist.md` (C, after T014)
- [X] T016 [US1] Amend F-374's contracts `cli.md`, `threat-model-records.md`, `part-files.md` and `module-signatures.md` under `specs/374-large-architecture-pipeline-resilience/contracts/`, each with a dated note and only where contract section 8 says, and move the pins in `tests/scripts/test_contract_text_374.py` with them (C, after T015)
- [X] T017 [US1] Correct `docs/architecture/01_system_design/README.md` (the old match, its diagram, the projection's fields) and its mirror `tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md` in the same commit, the match and the #502 limit in `docs/architecture/00_Tech_Stack/README.md`, the limit in `docs/architecture/README.md`, and the two sentences of `README.md` (lines 325 and 364) in the PM's words (`.aod/results/pm-502-plan.md`, PM-14). Add to the `paths:` list of `.github/workflows/tachi-install-fidelity.yml` each file that the contract-text tests read and the list lacks, F-374's `cli.md` included, so that a change of text alone still runs them. In `docs/guides/ISOLATED_OPERATION_TACHI.md` (line 390) and `docs/standards/CLAUDE_PERMISSIONS.md` (line 421), "written once after Phase 4" becomes "written after Phase 4". If T015 isn't committed when lane A finishes T009, lane A's writer takes this task, without waiting for T016 (C, after T016)

**Checkpoint**: US1 works offline.

---

## Phase 4: User Story 2, I know what NEW means (Priority: P2)

**Goal**: the report defines NEW honestly, and an unchanged architecture gets a note.

**Independent Test**: every printed definition reads the same, and three seeded runs give the note only for the unchanged file.

- [X] T018 [US2] Change the definition of NEW in `scripts/join-threats-md.py`, `scripts/assemble-report.py`, `templates/tachi/output-schemas/threats.md` (the table and the worked example), `templates/tachi/output-schemas/threat-report.md` and `schemas/finding.yaml`, with its pins in `tests/scripts/test_threats_md_join.py` and `tests/scripts/test_report_assembly.py` (B, after T012)
- [X] T019 [US2] Add FR-9's note to `scripts/check-threat-model.py`, tests first in `tests/scripts/test_threat_model_checks.py`: unchanged, changed, unknown, and a run whose only NEW findings are `AGP-`. Update the tests that now also get the note (B, after T018). *First to go if the work runs long (V1)*
- [X] T020 [US2] Amend `specs/488-scoring-delta-rules/contracts/pr2-detection.md` (the definition of NEW, the note codes, the delta rule's NEW row, and lines 468 and 474), move the pins in `tests/scripts/test_contract_text_488.py`, and name the new note in `.claude/commands/tachi.threat-model.md` (C, after T017)

**Checkpoint**: US2 works offline.

---

## Phase 5: User Story 3, I know what changed (Priority: P2)

**Goal**: the release notes explain the longer list.

**Independent Test**: a reader with only the release notes can answer FR-13's four points.

- [X] T021 [P] [US3] Write `specs/502-baseline-match-by-code/release-notes.md` with FR-13's four points, the measured figures and FR-10's sentence. Point 4 has two versions, one for a release with #511 and one without it. Then a `tester` that has only this file answers FR-13's four points, and the notes are corrected until it can. Record its answers in `specs/502-baseline-match-by-code/test-results/reading-notes.md` (PM, W1)

---

## Phase 6: Integration, reviews and live runs (W2 to W4)

- [X] T022 Integrate the lanes, T003 first, each lane's commits as they are. The drift tests compare one lane's contracts with another's code, so they count only here, and nothing is pushed between lanes. Commit the integrated tree first, because `test_init_sh_substitution.py` clones the committed HEAD. Run the eleven touched modules, then all four lists side by side with `GATE_SLOTS=6`: `f374-offline` with its coverage gate, the 3.9 list, `tachi-pytest.yml`'s gated list (23 modules, `test_baseline_owasp_rekey.py` and `test_init_sh_substitution.py` included) and `other.list` (14 modules, `test_write_confinement.py` included). If an image test of `test_extract_report_data.py` times out, run that module alone first. Record them in `specs/502-baseline-match-by-code/test-results/gates.md` (G, after T001 to T021)
- [X] T023 Push once and watch CI on that commit. A red job with no clear cause goes to `debugger` before the next push (X, after T022)
- [X] T024 [P] Architect checkpoint on the integrated diff against the contract, AR-1 to AR-22 included, in `specs/502-baseline-match-by-code/test-results/checkpoint.md` (ADR, after T022)
- [X] T025 [P] Code review of the integrated diff, the fixture commit included, in `specs/502-baseline-match-by-code/test-results/code-review.md` (REV, after T022)
- [X] T026 [P] Security review: the map and the records as untrusted input, and what a refusal prints, in `specs/502-baseline-match-by-code/test-results/security-review.md` (SEC, after T022)
- [X] T026a Fix each CRITICAL or HIGH finding of T024 to T026, and any smaller one that changes a shipped file, in the lane that owns the file. The reviewer reads the fix's own diff. Run the touched modules and `f374-offline` again, and record them in `specs/502-baseline-match-by-code/test-results/gates.md`. R1 to R4 install this commit. It goes up with T034's push, or with its own if T034 is skipped. Skipped if there is nothing to fix (G, after T024 to T026)
- [X] T027 [P] Take the fold logic out of the analysis scripts in `~/.tachi/runs/502/`, and write one script that compares a run's records, map, rows and agents' replies, lists its warnings, and counts refusals from the transcript. Try it on the kept runs B2 and C (L, W1)

**Checkpoint**: no CRITICAL or HIGH finding of T024 to T026 is open. Lower findings that change no shipped file go to T033. The live runs may start while CI runs, but T035 needs green CI on the last push.

**Every live run (T028 to T031, and each repeat)** is started as `quickstart.md` says and passes by plan section 7. It counts only when its `threats.md` was joined and its record is closed. Its record holds the Claude Code version, the number of refused maps, each `count` against the agent's reply, the returned findings against their rows, and any `id:reissued` warning.

- [X] T028 [MANUAL] [US1] R1: the release candidate installed by `scripts/install.sh` in a scratch project, on `examples/agentic-app` with its shipped report as the baseline and without `--skip-report`. Record SC-1, SC-2a, the note, and the definition of NEW in `threats.md` and `threat-report.md` in `specs/502-baseline-match-by-code/test-results/live-R1.md` (L, after T026a and T027)
- [X] T029 [P] [MANUAL] [US1] R3, beside R1: a throwaway install set up as `quickstart.md` says, with only the matching text from v4.48.9. Record SC-5 and the length of each repaired list against the agent's reply in `specs/502-baseline-match-by-code/test-results/live-R3.md` (L, after T026a and T027)
- [X] T030 [P] [MANUAL] [US1] R4, beside R1: the same architecture without a baseline. Record SC-3's valid map in `specs/502-baseline-match-by-code/test-results/live-R4.md` (L, after T026a and T027)
- [X] T031 [P] [MANUAL] [US1] R2: a second generation over R1's report. Starts when R1's run has closed, and doesn't wait for T028's record. Record SC-4 and the growth in `specs/502-baseline-match-by-code/test-results/live-R2.md` (L, after R1's run)
- [X] T032 [P] [US1] SC-2b: a reader that has seen no hypothesis compares R1's agents' replies with their rows, and records each row that lost a detail or no longer states its agent's threat, in `specs/502-baseline-match-by-code/test-results/reading-R1.md`. Starts when R1's run has closed, and doesn't wait for T028's record (RD, after R1's run)
- [X] T033 Rule on the live results and on the reviews' open findings: any SC that was missed, any repair that wasn't forced, any run that failed on a record's `count`, any `id:reissued` warning, SC-2b's losses, and what goes into the fix wave, in `specs/502-baseline-match-by-code/test-results/rulings.md` (PM, with the architect for a repair; after T028 to T032)
- [X] T034 The fix wave (W4): the fixes that T033 names, in the lane that owns the file, a review of the fix's own diff, the gates of T022, one push with green CI, and the live runs that a changed shipped file affects, at most two attempts for each. A repeated R1 also repeats R2 and T032's reading, and T033 rules on each repeated run. Skipped if T033 names none (G)

**Checkpoint**: SC-1, SC-2a, SC-3, SC-4 and SC-5 are met, or the product manager has ruled on the miss. SC-2b is recorded. The PR is complete and waits.

---

## Phase 7: The hold, the merge and the closure (W5)

- [X] T035 Commit and push the live records and the rulings if T034 didn't. When CI is green on the branch's last commit, give the maintainer R1's report and the release notes, and record their answer and its date in `specs/502-baseline-match-by-code/test-results/rulings.md` (DoD 3). The merge needs that confirmation, and no agent can give it. Then mark the PR as complete and held: update its body, comment on #511 with the date, R2's growth figures and whether #511's measurement has started, and start the 7 calendar days of TW-HOLD (X, with PM for the question; after T023 and T034)

#511's measurement runs under its own issue, from the pairs already judged, and needs nothing from here. If it hasn't started, the maintainer is asked at T035, not after 7 days.
- [X] T036 When #511 is ready, or the maintainer decides otherwise (plan section 8 says when to ask): take `main` in, run the gates of T022, push, and wait for green CI. Repeat the live runs that a changed shipped file affects, at most two attempts for each. Unless this patch is released alone, test both branches together, and repeat here any live run that used a file which #511 changes. T033 rules on each repeated run before the merge. Record the gates in `specs/502-baseline-match-by-code/test-results/gates.md`, and each run in its own live record (G)
- [X] T037 First replace #502's second acceptance criterion on the issue with the text below and a link to the PRD, because the merge or the release can close it. Then merge through `devops`, once T035's confirmation is recorded: this PR, then #511's, and only then the release PR, so that one release holds both. If the maintainer releases this patch alone, the release PR follows this merge. The squash body names no issue except #502 and #475, because release-please turns a reference into a closing keyword. Publish the release with T021's notes in full, and with the version of point 4 that fits it. Check that #503, #364 and, if it isn't in the release, #511 are still open (X, after T036)

  > No finding is matched to a carried one. An equal location key is no reason to match (M-1), and nor is a similarity above 0.80, whose step is withdrawn (M-2). Code refuses an ID map that files or merges a finding. See PRD-502.
- [X] T038 Close out, in the deliver-stage docs commit: set the amendments of ADR-018 and ADR-050 to Accepted with the merge commit and the release (ADR), and write the KB entry in `docs/INSTITUTIONAL_KNOWLEDGE.md`. Check #502's new criterion and the link to the PRD on `main`, then close it. Close #475 with the evidence and the reason: the step is withdrawn, and #511 takes over its purpose. Add the reproduction's watch evidence to #503. File NG-3's follow-up, and NG-6's if T032 found a loss. Seed the validated board cache before any issue script runs (X, after T037)

---

## Dependencies

```
T001, T002, T003, T004, T013 start together
T002, T004 → T005 → T006 → T007 → T008 → T009    (lane A)
T002, T003 → T010 → T011 → T012 → T018 → T019; T005, T008 → T012   (lane B)
T002, T013 → T014 → T015 → T016 → T017 → T020     (lane C)
all of W1 → T022 → T023, T024, T025, T026; T024..T026 → T026a
T026a, T027 → T028, T029, T030; R1's run → T031, T032; T028..T032 → T033 → T034
T023, T034 → T035 → T036 → T037 → T038
```

- **Critical path**: T002 → T014 → T015 → T016 → T017 → T020 → T022 → T025 → T026a → T028 → T032 → T033 → T034 → T035, then the hold. Lane B is 0.04 days behind it.
- **Story order**: US1 stands alone. US2 can ship only with US1. US3 describes both.

## Parallel Examples

- **W0**: T001, T002, T003, T004 and T013.
- **W1**: lanes A, B and C, each in its own worktree, with T021 and T027 beside them. B waits for T005 only at T012.
- **W2**: the gate lists side by side, then T024, T025 and T026 together.
- **W3**: T028, T029 and T030 together, then T031 and T032 together.

## Implementation Strategy

- **MVP**: US1 (T001 to T017). It removes the defect.
- **Then** US2 and US3, which make the longer list readable. All three ship in one PR.
- **If it runs long**: T019 goes first, by the product manager's decision at the end of W1, before T022. With it go the code `architecture:unchanged` and its pin (T005), its lines in the contracts and the command (T016, T020), and the note in R1's pass conditions (T028). US-2's scenario 2 is recorded as dropped. Nothing else goes without the product manager.
- **Pushes**: the plan stage's, T023's, T034's if it runs, T035's (the records, and T026a's fixes if T034 is skipped) and T036's.

## Estimate

In eng-days, re-priced at the tasks stage. Planning 1.65 in all (floor 1.1, ceiling 3.1). The plan stage's 0.30 is spent.

| Wave | Tasks | Define | Now | Why |
|---|---|---|---|---|
| Plan | spent | 0.30 | 0.30 | |
| W0 | T001, T002; T003, T004 and T013 start | 0.05 | 0.05 | The environments cost about 20 minutes, beside T002 |
| W1 | T003 to T021, T027 | 0.35 | 0.40 | Longest chain 0.27 (T002, then lane C). The rest covers hand-offs and repairs in about 155 tests |
| W2 | T022 to T026a | 0.15 | 0.20 | T026a has a price now |
| W3 | T028 to T033 | 0.25 | 0.25 | Reading is the main cost |
| W4 | T034 | 0.20 | 0.20 | One fix wave, as in #374 and #488 |
| W5 | T035 to T038 | 0.20 | 0.25 | #511 will probably change the orchestrator's text, so R1, R2 and R4 run again |
| **All** | | **1.50** | **1.65** | **Left: 1.35** |

## Trip-Wires

From the feasibility check: TW-0 (read 2026-12-27: 1.65, not fired), TW-ESC (end of W1), TW-REPAIR (R1, R2, R4), TW-READ (T032), TW-L (a second failed attempt), TW-CI (a red run with no cause) and TW-HOLD (T035). TW-M is met: the maintainer confirmed M-1 to M-4 on 2026-12-27.

## Coverage

| Requirement | Tasks |
|---|---|
| FR-1 | T008, T012, T014 |
| FR-2 | T013 to T017, T020 |
| FR-3 | T009, T015 |
| FR-4 | T004, T005, T007, T008 |
| FR-5 | T007, T008, T014 (with the repair's pins), T029 |
| FR-6 | T011, T012 |
| FR-7 | T013, T015, T038 |
| FR-8 | T018, T020 |
| FR-9 | T005, T019, T020 |
| FR-10 | T002, T021 |
| FR-11 | T002, T038 |
| FR-12 | T007, T009 |
| FR-13 | T021, T037 |
| S-5, S-7 | T014, T028 to T033 |
| SC-1, SC-2a | T028, T031 |
| SC-2b | T032, T033 |
| SC-3 | T007, T030 |
| SC-4 | T031 |
| SC-5 | T029 |
