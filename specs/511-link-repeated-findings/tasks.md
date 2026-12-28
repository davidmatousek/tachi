---
description: "Task list for Feature 511: link a NEW finding that may repeat a carried one"
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "Every story, FR, SC and ruling has a task, with no scope creep. PM-20 (the hold), PM-21 (L1 to L3 also answer for #502), PM-22 (the merge steps), PM-23 (a repeated L1 repeats its reading) and PM-24 to PM-26 folded in as worded. Full review: .aod/results/pm-511-tasks.md"
  architect_signoff:
    agent: architect
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "0 CRITICAL, 0 HIGH, 4 MEDIUM, 7 LOW, 1 INFO (AR-29 to AR-40), all folded in. The pins were tried with stand-in changes in a scratch clone. No file has two writers, and nothing has to be measured again. Full review: .aod/results/architect-511-tasks.md"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "0.70 eng-days in all (floor 0.42, ceiling 1.27), 0.55 left. TW-0 doesn't fire. TL-13 (push after the review fixes), TL-14 (no push before T024) and TL-15 (#502's tools have fixed paths) folded in, and TL-16 to TL-20 too. Full review: .aod/results/team-lead-511-tasks.md"
---

# Tasks: Link a NEW Finding That May Repeat a Carried One

**Input**: Design documents from `specs/511-link-repeated-findings/`
**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/links.md, and the measurement's go ([`test-results/spike.md`](test-results/spike.md))

**Tests**: required (constitution VI, spec SC-4 and SC-5). A test that pins new behavior is written first and seen to fail.

**Organization**: by user story. The wave in each task says when it runs. "Contract" means [`contracts/links.md`](contracts/links.md), and it governs where a task words something differently.

> **Definition of Done** (canonical bar = constitution VII):
> 1. ✅ Pushed to Production: the patch release that holds #502 and this feature is published, unless the maintainer decides otherwise (M-5).
> 2. ✅ Tested: all automated tests pass, with at least 80% coverage on new code. SC-1 to SC-6 are met, L1 to L3 pass, every link of L1 has been read blind, and SC-7's rate is recorded. The product manager has ruled on any miss before the merge.
> 3. ✅ User Validated: the maintainer reads L1's report and the release notes, and confirms them. No agent can give this confirmation.

<!-- DOD-ACK -->

## Format: `[ID] [P?] [Story] Description`

- **[P]**: can run beside the other [P] tasks of its wave (different files, nothing unfinished to wait for)
- **[Story]**: US1 (I see the links), US2 (a link changes nothing else), US3 (I know how far to trust one), US4 (a run never fails because of links)
- **[MANUAL]**: a live Claude Code session. Claude drives it

## Lanes

One writer for each file. Each lane works in its own worktree, and nobody commits while another agent is writing in the same tree.

| Lane | Agent | Owns |
|---|---|---|
| X | `devops` | pushes, PRs, merges, the release, issues |
| ADR | `architect` | ADR-018, ADR-050, the checkpoint |
| A | `senior-backend-engineer` | `scripts/tachi_parts.py`, `scripts/tachi-stage.py`, `scripts/join-threats-md.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `tests/scripts/test_repeat_links.py`, and, only if a change here breaks them, `test_threats_md_join.py` and `test_write_confinement.py` |
| B | `senior-backend-engineer` | `scripts/check-threat-model.py`, `scripts/assemble-report.py`, `scripts/generate-threats-sarif.py`, the three output templates, `schemas/report.yaml`, `test_threat_model_checks.py`, `test_fixture_374.py`, `test_runtime_floor_374.py`, `test_report_assembly.py`, `test_threats_sarif.py` |
| C | `senior-backend-engineer` | the agent file, the command, the skills' references, the guides and `CLAUDE_PERMISSIONS.md`, `INSTALL_MANIFEST.md`, `README.md`, the earlier contracts, `test_contract_text_374.py`, `test_contract_text_488.py`, `test_reference_paths.py` |
| D | `senior-backend-engineer` | the architecture pages with the mirror, and `.github/workflows/tachi-install-fidelity.yml` |
| F | `tester` | `tests/scripts/test_links_change_nothing.py` (SC-4) |
| G | `orchestrator` | wave integration and the gate records |
| L | `tester` | the live runs and their records |
| RD | `tester`, a fresh instance that gets only pairs of texts | the blind reading of L1's links |
| REV, SEC | `code-reviewer`, `security-analyst` | their review records |
| PM | `product-manager` | rulings and release notes |

The `tester` lanes write pytest or a markdown record, and never Gherkin. A lane that needs a change in a file that nobody owns reports it to G, and doesn't make it.

---

## Phase 1: Setup (W0)

- [X] T001 [P] First create the lane worktrees under `~/.tachi/wt/511-*`. Copy #502's lane scripts, `pre.sh`, `mkproj.sh` and `lane-brief.md` to `~/.tachi/tools/511/`, and change every `502` in them: the worktrees, the refs, the commit prefix and trailer, the brief's sources, the scratch path, and the clone that `mkproj.sh` installs from (`~/.tachi/runs/511/live/rc-src`). T002, T003 and T013 start then. Next, run the four offline gate lists on the stacked tip, side by side in scratch clones, and record the pre-state in `specs/511-link-repeated-findings/test-results/gates.md`. Confirm that `~/.tachi/runs/502/venv311` and `venv39` still work (X, W0)
- [X] T002 [P] Amend `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` and `docs/architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md` as contract section 10 lists, in F-502's form: a dated note beside the text it changes, marked `Proposed (Feature 511)`, a clause in the status line, a References bullet and a Revision History row that says it isn't a numbered revision. D1 takes the PM's wording, surface 5 its exception, and every other "six surfaces" changes with it, among them D3's "closed list of six surfaces" and the Known limitations' "six joiner-written surfaces", which becomes "D1's seven code-written surfaces". The rows of the Revision History stay as they are. Keep the texts that tests read (ADR, W0)

**Checkpoint**: the pre-state is green, and the amendments stand. Lane A may start at once, beside both.

---

## Phase 2: Foundational (W0 to W1, lane A)

These block every other lane.

- [X] T003 Write the table tests for the shared code in `tests/scripts/test_repeat_links.py`: each rule of contract section 6 and each edge case of the spec; `link_findings` on `forms` and `report`; every state and singular form of the split line; the table; `links_block` on a missing, damaged and hand-edited block, never raising; and `without_links(insert(x)) == x` on every joined fixture run. See them fail (A, W0 to W1)
- [X] T004 Add the shared code to `scripts/tachi_parts.py`: `link_findings`, `link_problems`, the renderer, `links_block`, `without_links`, `links_prompt`, and the joiner's cell escape under a new name, which `scripts/join-threats-md.py` then uses. The joiner's output doesn't change by a byte. Commit it as soon as T003 passes, because lane B needs it (A, after T003)
- [X] T005 Add the four `tachi.links-*/1` schemas to `scripts/tachi_parts.py` with the ten key sets of contract section 4's table, under its names, their size caps, validators and `_DOCUMENTS` entries, the `links/` clause of the run grammar with its ID pattern, and the four event codes, the two warnings before F-488's four. Pin them in `tests/scripts/test_tachi_parts.py` (`EXPECTED_KEY_SETS`, the declared and undeclared paths, the codes). `checked.json`'s validator refuses an ID that is both linked and unchecked (contract section 4) (A, after T004)

**Checkpoint**: T004 is given to lanes B and F, and T005 to lanes B, C and F. T013 is given to lane A for T020.

---

## Phase 3: User Story 1, I see which NEW findings may repeat a carried one (Priority: P1) 🎯 MVP

**Goal**: after a baseline run, Section 8 lists each link and splits the NEW count, and the threat report and the SARIF show the same.

**Independent Test**: give the stage a finished report and a set of agent replies, and read the three outputs.

### The step (lane A, W1)

- [X] T006 [US1] Write the tests of `link-plan` in `tests/scripts/test_repeat_links.py`: whole groups, the two limits, a group that passes one alone, the 16th batch and `over_cap`, `AGP-` as a source and as a target, no baseline, no NEW finding, nothing to compare. **The bytes of an input equal the spike's form** (AR-15), its order inside a table is the harness's (AR-26), and B2's shape gives the harness's batches. The test holds that shape as numbers, the NEW findings of each group in order: spoofing nine groups of 1; tampering 2, 1, 1, 1, 2, 1, 1, 2, 1; repudiation 1, 2, then seven of 1; information disclosure 1, 1, 1, 1, 2, 2, 1, 1, 1; denial of service 2, 3, 1, 1, 2, 1, 1, 1, 1; elevation of privilege seven of 1; agentic 5, 3, 5, 2, 1; llm 12, 5, 10, 4. The batches hold 40, 38 and 31. It never imports `spike.py`, which reads files outside the repo. The tests of the subcommands call `main(argv)` in the test process, as `test_tachi_stage.py` does, so that they count for coverage (A, after T005)
- [X] T007 [US1] Add `link-plan` to `scripts/tachi-stage.py`, as contract sections 1, 4 and 5 say. It does not write its inputs through `_write_document`. Update the module docstring's usage list (A, after T006)
- [X] T008 [US1] Write the tests of `link-check` and `link-apply` in `tests/scripts/test_repeat_links.py`: returns that are missing, unloadable, of another batch, with an extra key, with a finding left out or named twice; exit 3 and its `retry`; `--final`; a total failure; an entry for a finding of another batch; the two insertions and their places; a second run that changes no byte; a planted difference that leaves the file as it was with exit 1; `--none` with nothing under `links/`, without a baseline and without a NEW finding (A, after T007)
- [X] T009 [US1] Add `link-check` and `link-apply` to `scripts/tachi-stage.py` (contract sections 5 and 7). Register all three with their exits in `tests/scripts/test_tachi_stage.py` where that module pins the command list (A, after T008)

### The report and the SARIF (lane B, W1)

- [X] T010 [P] [US1] Render the split line and the block in `scripts/assemble-report.py`'s delta section from `links_block`, and add the `links` source to the digest only when there is a split line (contract section 9). Tests first, in `tests/scripts/test_report_assembly.py`: with links, without a link, without a baseline, and an unchanged digest for a run without a split line (B, after T004)
- [X] T011 [P] [US1] Add `may-repeat` to linked results in `scripts/generate-threats-sarif.py`, after `baseline-run-id` and in Section 7's spelling, and ignore a row that breaks a rule. Tests first, in `tests/scripts/test_threats_sarif.py`: its place, a carried `AGP-01`, an invalid row, and a file without a block (B, after T004)
- [X] T012 [US1] Add the split line and the block to `templates/tachi/output-schemas/threats.md` and `threat-report.md`, the property to `templates/tachi/output-schemas/threats.sarif`, and the element to `schemas/report.yaml`, each saying that code adds it after the join, on baseline runs only (B, after T010 and T011)

### The agent and the command (lane C, W1)

- [X] T013 [P] [US1] Add `.claude/agents/tachi/repeat-linker.md`, byte for byte `test-results/spike/repeat-linker.frozen.md`. Move the pins that count agents in the same commit: `.claude/skills/tachi-shared/references/agent-roster-shared.md` (22 agents, the helper's row, "the only helper"), `INSTALL_MANIFEST.md`, `README.md`, `docs/standards/CLAUDE_PERMISSIONS.md` section 8 (the counts, the agent's row, the command's Dispatches and Writes cells, the `links/` paths), the same paths in `docs/guides/ISOLATED_OPERATION_TACHI.md`, and its count of read-only agents (15 of 22), the tier table in `.claude/agents/tachi/_TACHI_AGENT_BEST_PRACTICES.md`, `tests/scripts/test_contract_text_374.py`, and `tests/scripts/test_reference_paths.py`, which excuses this agent from the reference-loading text and pins that it names no file but its input (PD-9). `scripts/check-agent-privileges.py` passes without a change to it (C, W0 to W1)
- [X] T014 [US1] Add Step 2.7a to `.claude/commands/tachi.threat-model.md` in the words of contract section 5, between Steps 2.7 and 2.8. Step 2.7's last exit 0 now leads there. Update the flow, the install check and the checklist. Move the pins in `tests/scripts/test_contract_text_374.py`: the ordered call list, the step numbers, the script exits, the placeholder count, and which steps may go on without Step F. Add a pin that no exit of Step 2.7a leads to Step F, and one for each of AR-18's three sentences (C, after T015 and T005)
- [X] T015 [US1] Update `.claude/skills/tachi-orchestration/references/sarif-specification.md` and `.claude/skills/tachi-shared/references/sarif-identity-shared.md` (the property in their closed lists; the identity rules don't change), and `.claude/skills/tachi-orchestration/references/output-schemas.md` (Section 8's block is added after the join, so the orchestrator never writes it) Move the three pins of the property set in `tests/scripts/test_contract_text_374.py` in the same commit (the identity table, the specification and the template). The template's pin allows `may-repeat`, so it passes before and after T012 (C, after T013)

**Checkpoint**: a fixture run with planted replies shows its links in all three outputs.

---

## Phase 4: User Story 2, a link changes nothing else (Priority: P1)

**Goal**: with the links or without them, every reader of `threats.md` gives the same result.

**Independent Test**: T016 passes, and fails when a planted edit changes a finding's row.

- [X] T016 [P] [US2] Write SC-4's equivalence test in `tests/scripts/test_links_change_nothing.py`, on `report` and `forms` with links inserted in a temporary copy: every reader in SC-4's list gives identical output, the risk-score and controls plans the same units, and the SARIF differs only in `may-repeat` and the stamp's `input_digest`, with the rest of the stamp compared exactly. A linked report as the next run's baseline loads the same and passes on no link (FR-9). One planted change to a finding's row must turn the test red (F, after T004; its SARIF part after T011, and its threat-model check part after T017)

---

## Phase 5: User Story 4, a run never fails because of links (Priority: P2)

**Goal**: any failure of the step costs the links and nothing else, and the run says so.

**Independent Test**: each planted failure ends with a complete report and the right event.

- [X] T017 [US4] Add the four events to `scripts/check-threat-model.py`, word for word as contract section 8, and never an exit 2 or 4 because of links. Tests first, in `tests/scripts/test_threat_model_checks.py`: each event and its singular forms, the 2,000-character cut, a step that was skipped, that crashed, or that failed in `--none` too, a `checked.json` that is missing or damaged, a hand-edited block, and the run's status after each. In the same commit, the two scenario builders there and in `tests/scripts/test_fixture_374.py`, and the check's driver in `tests/scripts/test_runtime_floor_374.py` (`_drive_check_threat_model`), add the split line for "nothing to compare" and a `checked.json` to their copies, so that the 40 tests that this event would break pass with their expected codes unchanged. The driver writes them after its `plan` step, because `checked.json` sits under that plan's directory (B, after T005)
- [X] T018 [US4] Update what the user is told: Step 2.8's warnings and notes in `.claude/commands/tachi.threat-model.md`; rule 3's one exception in `agent-roster-shared.md` (spec S-9); and PM-19's words on the sign of a hang in `docs/guides/ISOLATED_OPERATION_TACHI.md` (C, after T014)

---

## Phase 6: User Story 3, I know how far to trust a link (Priority: P2)

**Goal**: the report and the release notes say what a link means and how often it was wrong.

**Independent Test**: a reader who has only the notes and a linked report can say both.

- [X] T019 [P] [US3] Replace version B of point 4 and the second bullet of "What to do" in `specs/502-baseline-match-by-code/release-notes.md` with PM-15's words, and check each figure against `python3 specs/511-link-repeated-findings/test-results/spike/recount.py`. A fresh reader who gets only the notes answers FR-11's points (PM, W1)
- [X] T020 [P] [US3] Pin what was measured in `tests/scripts/test_repeat_links.py`: the agent file, the prompt line with `%s`, and the contract's first 2,587 bytes equal the hashes in `test-results/spike/FROZEN.json` (S-7) (A, after T013 is integrated)

---

## Phase 7: The pages and the wiring (W1, lanes C and D)

- [X] T021 Amend the earlier contracts with dated notes: `specs/374-large-architecture-pipeline-resilience/contracts/cli.md` (the exit table, the three subcommands), `part-files.md` there (the run grammar, the hand-off's codes), and `specs/488-scoring-delta-rules/contracts/pr2-detection.md` (the closed values). Give `test_contract_text_374.py` a third family of key sets, F-511's, parsed from the table in section 4 of `contracts/links.md` (C, after T018)
- [X] T022 [P] Update the architecture pages: `docs/architecture/01_system_design/README.md` with its mirror `tests/fixtures/init-baseline-tree/docs/architecture/01_system_design/README.md` in one commit (the plan stage's entry is there already; correct it where the build differs), `docs/architecture/00_Tech_Stack/README.md` and `docs/architecture/README.md`. Add the two new test modules to `.github/workflows/tachi-install-fidelity.yml` (`paths:` and both module lists), with `contracts/links.md`, `FROZEN.json` and `repeat-linker.frozen.md` in `paths:` (D, W1)

---

## Phase 8: Gates and reviews (W2)

- [X] T023 Integrate the lanes. Derive the gate's module lists again from the integrated workflow (`~/.tachi/runs/502/derive-mods.py <tree> --write`), and check that both new modules are in the `off` and `py39` lists. Run every changed module on the integrated tree, and US1's independent test once on a fixture run (`link-plan`, planted return files, `link-check`, `link-apply`, then the check, the report and the SARIF). Then run the four gate lists side by side in scratch clones, with the 80% coverage gate. Record them in `test-results/gates.md`. Read the projection for W1 (TW-PROJ) (G)
- [X] T024 Push once, when T028's fixes are in and their gates pass, and check that CI is green on that commit. It runs beside the live runs. A red run with no clear cause goes to `debugger` before another push. This is CI run 1 of 3 (X, after T028)
- [X] T025 [P] Architect checkpoint on the integrated branch against the contract and the ADR amendments (ADR, after T023)
- [X] T026 [P] Code review, recorded in `test-results/code-review.md` (REV, after T023)
- [X] T027 [P] Security review, recorded in `test-results/security-review.md`: the agent's reply on its way to a file and to the console, text with instructions in a finding, a component name with markup, the `links/` paths and the agent's privileges (SEC, after T023)
- [X] T028 Fix what the reviews need, each in the lane that owns the file. The reviewer who raised a finding closes it. Run the gates that the fixes affect. A fix that would change a measured part (S-7, or the bytes of an input) goes to the PM first. If it is approved, lane L scores the new text three times on all 367 findings and has the unjudged links read blind, as `protocol.md` says, before any live run. That may happen at most twice. A third goes to the PM as a scope question (TW-RESCORE). The figures in the release notes and the hashes in T020 then change with it. L1 to L3 install this commit, and T024 pushes it. Read the projection for W2 (G, after T025 to T027)

**Checkpoint**: no open HIGH finding.

---

## Phase 9: Live runs (W3)

- [X] T029 [P] Write the analysis script for the live runs in `~/.tachi/tools/511/`: the split line's sum, each table row against the rules, the property on exactly the linked results, each return file against its agent's reply, finding text in the main session's and the orchestrator's context for linking, the tokens and the wall-clock of the step, and the pairs for the blind reading. #502's own checks come from its `~/.tachi/runs/502/check-run.py`, run beside this script. Try it on a fixture run and on #502's R1 (L, W1 to W2)
- [X] T030 [P] [MANUAL] [US1] L1: `examples/agentic-app` with its shipped report as the baseline, on the stacked tip, as `quickstart.md` says. Before L1 and L3 start, check that `rc-src` is at the commit that T028 left, and that `.claude/agents/tachi/repeat-linker.md` is in both installed projects. Record it in `test-results/live-L1.md` and in #502's `test-results/` (L, after T028 and T029)
- [X] T031 [P] [MANUAL] [US1] L3: the same input with no baseline. Record it in `test-results/live-L3.md` and in #502's `test-results/` (L, beside T030)
- [X] T032 [MANUAL] [US2] L2: L1's report as the baseline. Record it in `test-results/live-L2.md` and in #502's `test-results/` (L, after T030)
- [X] T033 [P] [US3] Read every link of L1 blind, with the measurement's instructions, as pairs of texts with no IDs. Record the wrong links as a share of all links, with the partial overlaps beside it, in `test-results/reading-L1.md` (RD, after T030)
- [X] T034 Rule on the live runs in `test-results/rulings.md`: SC-6, SC-7 (above 10% wrong, before the merge), L2, L3, any event, any deviation, and what the fix wave holds. Rule on the same three runs against #502's conditions, and record that in #502's `rulings.md`. Read the projection for W3 (PM, after T031, T032 and T033)

---

## Phase 10: Fix wave and ready (W4, W5)

- [X] T035 Fix what T034 lists, each in the lane that owns the file, and have the reviewer read the fix's own diff. Run the gates, and repeat the live runs that the fixes affect, at most two attempts for each run in all (TW-L). A repeated L1 also repeats L2 and T033's reading, and T034 rules on every repeated run. Push once more (CI run 2) if a shipped file, a test or the workflow changed since T024's push, and check that CI is green on that head. Read the projection for W4. Record that this task was skipped only when T034 lists no fix and nothing of that kind changed since T024 (G, W4)
- [X] T036 Finish version B of the release notes with L1's result, or without the sentences of anything that was cut. A fresh reader who gets only the notes and L1's `threats.md` says what a link means, how often one was wrong and how many repeats were missed (US-3). Check M-5's "ready" point by point in `test-results/ready.md`, and record it with its date as soon as the points hold. It doesn't wait for the maintainer. Then give the maintainer L1's report and the release notes, and ask for two confirmations: this feature's DoD 3, and the one that #502's T035 waits for. Record both with their date, here in `test-results/rulings.md` and in #502's `rulings.md`. No agent can give them, and the merge needs both (PM, W5)
- [ ] T037 When T036's confirmations are recorded and the maintainer says to merge (X, after ready):
  1. Do #502's T036 as far as it is still open. L1 to L3 are its repeated runs. If `main` hasn't moved since #512's last green CI, it needs no push.
  2. Retarget PR #513 to `main`, and mark both PRs ready.
  3. Do #502's T037 up to its merge: replace the second acceptance criterion on #502 first, then merge #512 without `--delete-branch`.
  4. Take `origin/main` into this branch. If `git diff origin/main <the #512 commit that was merged>` is empty and that commit is in this branch, use `git merge -s ours origin/main`, because the branch already holds all of `main`. If it isn't empty, merge normally and read each conflict. Run the gates, push once (CI run 3), and merge #513 after green CI. Its squash subject starts with `fix(511):`, and its body is written by hand and names no issue except #511.
  5. **Merge the release PR last.** Publish the notes in full with version B, without the editor's block and version A. Check that the release holds both fixes, and that #364, #468, #469 and #503 are still open.

  If #513 can't merge once #512 has, the release PR waits and the maintainer is asked.
- [ ] T038 Close out, together with #502's T038: the ADR amendments' status with the merge SHAs; #511's labels and board; a comment on #468 that names the link step (S-10); follow-ups from T034; then `/aod.deliver 511` (X, with `architect` for the ADRs)

---

## Dependencies

```
T001 (worktrees) → T002, T003, T013, T022
T003 → T004 → T005 → T006 → T007 → T008 → T009 → T020      (lane A); T013 → T020
T004 → T010, T011 → T012;  T005 → T017                     (lane B)
T013 → T015 → T014 → T018 → T021; T005 → T014; T002 → T021 (lane C)
T022                                                       (lane D, waits for nothing else)
T004, T011, T017 → T016                                    (lane F)
all of W1 → T023 → T025, T026, T027 → T028 → T024 (beside W3)
T028, T029 → T030, T031;  T030 → T032, T033;  T031, T032, T033 → T034 → T035 → T036 → T037 → T038
```

- **Critical path**: T003 → T004 → T005 → T006 → T007 → T008 → T009 → T020 → T023 → T026 → T028 → T030 → T032 → T034 → T035 → T036.
- **Story order**: US1 stands alone as code, and can't ship without US2's proof and US4's failure path. US3 describes them.

## Parallel Examples

- **W0**: T001, and as soon as it has made the worktrees, T002, T003, T013 and T022.
- **W1**: lanes A, B, C, D and F, each in its own worktree, with T019 and T029 beside them.
- **W2**: the four gate lists side by side, then T025, T026 and T027 together. T024 follows T028, beside W3.
- **W3**: T030 and T031 together, then T032 and T033 together.

## Implementation Strategy

- **MVP**: US1 with US2 (T001 to T016). US4 and US3 make it fit to ship. All four go in one PR.
- **If it runs long**, the product manager decides, in this order: T011 and the property in T012 and T015 (FR-8), then T010 (FR-7), then `links:mismatch` in T017. The matching sentences leave the release notes. The other three events, SC-4, SC-5 and L1 are never cut.
- **Pushes**: T024, T035 if a shipped file, a test or the workflow changed since T024, and T037. **Nothing else is pushed to this PR's branch after `6fefa4ad`.** From `9f1da0d1` on, the PR's diff holds two paths that the workflows watch, so every push runs the full matrix, records included. Until T024, a remote backup goes to a branch that has no PR (`git push origin HEAD:refs/heads/511-backup`), which runs nothing. T038 deletes that branch. #502's two local record commits (`446802a4`, `abede1c2`) are in this branch's history, so they aren't pushed to #512 either.

## Estimate

In minutes of elapsed time, at the pace that #502's build showed (an eng-day is 426 minutes). **Planning 0.70 eng-days in all (floor 0.42, ceiling 1.27). About 0.15 is spent and 0.55 is left.** TW-0 was read on 2026-12-28 at 0.70 and didn't fire. At the define stage's prices it would read 1.60.

| Wave | Tasks | Floor | Planning | Ceiling |
|---|---|---|---|---|
| S0 and plan | spent | 60 | 60 | 60 |
| W0 and W1 | T001 to T022, T029 | 40 | 60 | 105 |
| W2 | T023 to T028 | 25 | 35 | 75 |
| W3 | T030 to T034 | 40 | 50 | 100 |
| W4 | T035 | 0 | 45 | 120 |
| W5 | T036 | 10 | 45 | 75 |

T037 and T038 follow "ready" and aren't in it. The effort for each task is in [agent-assignments.md](agent-assignments.md).

## Trip-Wires

From the feasibility check, section 7. TW-M is met (the maintainer confirmed M-1 to M-6 on 2026-12-28). TW-GO passed. TW-0 was read at 0.70 and didn't fire. Still to come: TW-CAL (W1 has started by the end of 2026-12-30), TW-PROJ (every wave), TW-ESC (a lane more than 50% over its time, or W1 not integrated 2 hours after its start), TW-RESCORE (T028, T035), TW-CTX and TW-SC7 (T034), TW-L (a second failed attempt), TW-CI (a red run with no cause, or a fourth run).

**The hold (plan section 8).** G reads spent plus remaining at the end of every wave (T002, T023, T028, T034, T035) and writes it in `test-results/gates.md` with the date. The PM asks the maintainer at once if it passes 3.0 eng-days, or if T036's "ready" isn't reached on 2027-01-03. The answer goes into `test-results/rulings.md` and #502's `rulings.md`. By default #502 then merges and releases alone through its own T036 and T037, with version A of its notes. #511 follows in a release of its own, which carries version B's text, and T037 above then covers #513 only.

## Coverage

| Requirement | Tasks |
|---|---|
| FR-1 | T006, T007, T031 |
| FR-2 | T006, T007, T013, T014, T030 |
| FR-3 | T003, T004, T009, T011, T017 |
| FR-4 | T008, T009, T014, T017, T018 |
| FR-5 | T003, T004, T009, T012 |
| FR-6 | T003, T004, T009, T012 |
| FR-7 | T010 |
| FR-8 | T011, T012, T015 |
| FR-9 | T016, T032 |
| FR-10 | T003, T008, T009, T016 |
| FR-11 | T002, T019, T036 |
| FR-12 | T002, T005, T016, T021 |
| FR-13 | done at the plan stage, held by T020 |
| SC-1 to SC-3 | met, held by T020 |
| SC-4 | T016 |
| SC-5 | T003, T006, T008, T017 |
| SC-6, SC-7 | T029, T030, T033, T034 |
| S-1 to S-4 | T008, T017 |
| S-5, S-6 | T006 |
| S-7 | T020 |
| S-8 | T002 |
| S-9, S-10 | T014, T018, T038 |
| AR-15 to AR-26 | T002, T004 to T009, T014, T016, T017, T018, T021, T022 |
| AR-29 to AR-39 | T001, T002, T005, T006, T013, T015, T016, T017, T021, T023, T035 |
| PM-11 to PM-26 | T003, T008, T017, T018, T019, T028 to T030, T034 to T038, and the hold under Trip-Wires |
