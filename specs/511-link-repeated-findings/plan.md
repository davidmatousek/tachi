---
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "Covers every FR and SC, with no scope creep, and PM-1 to PM-10 are in. PM-11 (which findings weren't checked, and the events' wording), PM-12 (L1's pass conditions) and PM-13 (the hold) folded in as worded, and PM-14 to PM-19 too. Full review: .aod/results/pm-511-plan.md"
  architect_signoff:
    agent: architect
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "0 CRITICAL, 1 HIGH, 5 MEDIUM, 6 LOW, 2 INFO (AR-15 to AR-28), all folded in; nothing has to be measured again. PD-1, PD-7, PD-11 and PD-14 amended, the other ten approved. AR-15 (HIGH): link-plan must write its inputs byte for byte as the measurement did. AR-19's change to SC-4 confirmed by the PM. Full review: .aod/results/architect-511-plan.md"
  techlead_signoff: null  # signed on tasks.md
---

# Implementation Plan: Link a NEW Finding That May Repeat a Carried One

**Branch**: `511-link-repeated-findings` (stacked on `502-baseline-match-by-code`) | **Date**: 2026-12-28 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/511-link-repeated-findings/spec.md`

## Summary

After `threats.md` is joined, the command compares this run's NEW findings with the carried ones and adds "may repeat" links to Section 8. Code forms groups of one component and one category table and writes them to files. A new agent with Read only answers with ID pairs. Code checks every pair and writes the links. The threat report and the SARIF read them from `threats.md`.

Three things keep it small:
- **The agent's text is done.** It was measured and frozen, and it passes the repo's wording rules as it stands ([research.md](research.md)). Nothing in this plan changes it.
- **The stage copies a pattern that exists**: F-488's re-assessment pass, with its planner, closed schemas and return files, and the edits that Step 2.7 already makes to `threats.md` after the join.
- **Nothing downstream has to know.** No reader of `threats.md` looks at a new block in Section 8. The two that show links read them through one shared function.

The risk isn't in the measure any more. It is in the 40 or so places that count agents, list schemas or pin texts.

## Technical Context

**Language/Version**: Python 3.9+ for shipped scripts; Markdown for agent text
**Primary Dependencies**: None beyond the standard library
**Storage**: Files under `{out}/.tachi-build/threat-model/<plan_id>/links/`, and two insertions in `threats.md`
**Testing**: pytest, in `tachi-install-fidelity.yml` (`f374-offline` with the 80% coverage gate, and `f374-py39-floor`). Two new modules, `test_repeat_links.py` and `test_links_change_nothing.py`
**Target Platform**: macOS and Linux, inside Claude Code
**Project Type**: Single project: scripts, agent instructions and their tests
**Performance Goals**: At most 16 agents in one wave and one retry wave. Measured: 6 to 22 seconds and about $0.40 for 3 or 4 batches of the example. Nothing is added to the orchestrator's context
**Constraints**: Patch release. Python 3.9 floor. Closed key sets. No test run in the shared checkout (#365). At most three CI runs. The frozen text doesn't change
**Scale/Scope**: 13 FRs. One new agent, three subcommands, four schemas, six scripts, one command step, two ADRs, two earlier contracts, two new test modules, and about eleven that change

## Constitution Check

*GATE: evaluated before Phase 0 and after the Phase 1 design. **PASS**, with no violations.*

- **I. General-Purpose.** The rules know components, category tables and IDs only. The agent's examples are about a web shop. PASS.
- **II. API-First.** There is no API. The interface is [`contracts/links.md`](contracts/links.md): sections 1 to 3 before the measurement, the rest before the code. PASS.
- **III. Backward Compatibility.** Everything is additive (FR-12), and `threats.md` stays at 1.4. Earlier baselines load unchanged, and a report with links loads as one without. PASS.
- **IV, V.** Not applicable as written. The equivalents hold: the agent has Read only, its reply is untrusted and read through the strict loader, and only IDs that passed the rules reach an output. PASS.
- **VI. Testing Excellence.** Each rule, state and failure has a test that fails before its code exists. New code has at least 80% line coverage. PASS.
- **VII. Definition of Done.** Offline gates, three live runs, a blind reading of every live link. `tasks.md` carries the DoD block. PASS.
- **VIII. Observability.** Two warnings and two notes, with counts by rule. A step that was skipped is reported too. PASS.
- **IX. Git Workflow.** Feature branch, one draft PR titled `fix(511):`. PASS.
- **X. Product-Spec Alignment.** Every FR traces to the PRD. PASS.
- **XI. Triad.** PRD and spec are signed. This plan needs the PM and the architect. PASS.

**After the design:** PASS. One agent was added, with the least tools there are. No dependency and no Write grant.

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Shipped scripts | Python 3.9+, standard library | No new script. Three subcommands of `tachi-stage.py` |
| Agent | `tachi-repeat-linker`, Markdown, `model: sonnet` | `Read` only. The frozen file, unchanged |
| Run files | JSON with closed, versioned keys | Four `tachi.links-*/1` schemas |
| Tests and CI | pytest, GitHub Actions | Two new modules join the `paths:` list and both module lists. `contracts/links.md`, `FROZEN.json` and `repeat-linker.frozen.md` join `paths:`, as the other contracts that tests read have |

## Components

| Component | Change |
|---|---|
| `.claude/agents/tachi/repeat-linker.md` | New: the frozen file, byte for byte |
| `scripts/tachi_parts.py` | The four schemas with their keys, caps and validators; `links_prompt`; the run grammar's `links/` clause; `link_problems`; `link_findings`; `links_block`, `without_links` and their renderer; the four event codes; the joiner's cell escape moves here, under another name than `_cell`, which is taken |
| `scripts/tachi-stage.py` | `link-plan`, `link-check`, `link-apply` (contract §5) |
| `scripts/check-threat-model.py` | The events (§8) |
| `scripts/assemble-report.py` | The line and the block in the delta section, and the digest's `links` source (§9) |
| `scripts/generate-threats-sarif.py` | `may-repeat` (§9) |
| `scripts/join-threats-md.py` | Takes its cell escape from `tachi_parts.py`. Its output doesn't change |
| `.claude/commands/tachi.threat-model.md` | Step 2.7a; Step 2.8's warnings and notes; the flow, the install check and the checklist |
| `.claude/skills/tachi-shared/references/` | `agent-roster-shared.md` (22 agents, the row, rule 3's exception), `sarif-identity-shared.md` (the property) |
| `.claude/skills/tachi-orchestration/references/` | `sarif-specification.md` (the property), `output-schemas.md` (the block is added after the join) |
| Templates | `threats.md`, `threat-report.md`, `threats.sarif`; `schemas/report.yaml` |
| `INSTALL_MANIFEST.md`, `README.md`, `docs/standards/CLAUDE_PERMISSIONS.md`, `docs/guides/ISOLATED_OPERATION_TACHI.md` | The agent, its privileges, the new paths, the counts, and one more step without a time limit, with its own sign of a hang (PM-19): inputs written, no `checked.json`, nothing new in `links/returns/` for 10 minutes. `threats.md` is complete by then |
| `specs/502-baseline-match-by-code/release-notes.md` | Version B of point 4, and the second bullet of "What to do" in section 3 (PM-15's words) |
| Architecture pages | System design (with its mirror), tech stack, the index |
| ADR-018, ADR-050, two earlier contracts | Dated amendments (§10) |

`orchestrator.md` doesn't change, which keeps #469 and #503 clear of this feature.

## Data Flow

```mermaid
flowchart TB
  ORC["Orchestrator: threats.md joined, as today"] --> S27["Step 2.7: source line and ID mark"]
  S27 --> PLAN["link-plan: groups from threats.md"]
  PLAN -->|"no baseline, or no NEW finding"| CHK
  PLAN -->|"nothing to compare"| CHECK
  PLAN --> INP["links/inputs/: IDs and threat text"]
  INP --> AG["tachi-repeat-linker, up to 16 side by side, Read only"]
  AG --> RET["links/returns/: ID pairs"]
  RET --> CHECK{"link-check: five rules"}
  CHECK -->|"exit 3: once more"| AG
  CHECK --> OK["links/checked.json"]
  OK --> APPLY["link-apply: split line and table"]
  APPLY --> TM["threats.md, Section 8"]
  PLAN -.->|"any failure"| NONE["link-apply --none"]
  CHECK -.->|"any failure"| NONE
  APPLY -.->|"any failure"| NONE
  NONE --> TM
  TM --> CHK["Step 2.8: checks report the events"]
  CHK --> REP["Step 2.9: threat-report.md"]
  REP --> SAR["Step 2.10: threats.sarif, may-repeat"]
```

## Project Structure

### Documentation (this feature)

```
specs/511-link-repeated-findings/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md
├── contracts/links.md          # §1 to §3 frozen, §4 to §10 the rest
├── feasibility-check.md        # team-lead, define stage
├── test-results/spike.md       # the measurement: go
├── test-results/spike/         # protocol, frozen text, results, scripts
└── tasks.md                    # /aod.tasks
```

### Source code (repository root)

```
.claude/agents/tachi/repeat-linker.md
.claude/commands/tachi.threat-model.md
.claude/skills/{tachi-shared,tachi-orchestration}/references/
scripts/{tachi_parts,tachi-stage,check-threat-model,assemble-report,generate-threats-sarif,join-threats-md}.py
templates/tachi/output-schemas/, schemas/report.yaml
docs/architecture/, docs/standards/, docs/guides/
tests/scripts/test_repeat_links.py, test_links_change_nothing.py, and the modules that pin what changes
```

**Structure Decision**: the existing layout, with one new agent file and two new test modules.

## Phase 0: Plan-Stage Decisions

| ID | Decision | Why | Not chosen |
|---|---|---|---|
| PD-1 | The link events go through `check-threat-model.py` into `provenance.json`. No links problem can turn its exit code into 2 or 4 (AR-17) | `close` reads warnings only from the two check hand-offs, whose names are closed. The check also sees a step that was skipped, because it looks for the split line | A third hand-off: the closed list, its validator, `close`, `fail` and their contract would change |
| PD-2 | The check tells "not proposed" from the absence of the line, not from a flag that the step leaves | A step that crashed, or that the model skipped, leaves no flag | A state file |
| PD-3 | `link-apply` compares in memory, replaces the file in one step and reads it back | FR-10's guarantee without a new staged file in the run grammar. `architecture-source` and `id-mark` edit the same file this way, without the comparison | A staged copy: a new declared path and its clean-up, for the same guarantee |
| PD-4 | `links_block` and `without_links` match exact forms, with no marker comment | Everything in Section 8 up to Baseline Reference is written by code, so the forms can't collide with model text. A test proves that removing what was inserted gives the original bytes | An HTML comment around each insertion: visible in the source, and one more thing for readers to skip |
| PD-5 | The step is "Step 2.7a" | Step 2.6 is reserved for #396, and renumbering would move pins in three test modules and two contracts | Renumbering 2.8 to 2.10 |
| PD-6 | Batch files sit in `inputs/` and `returns/` under `links/` | The measured input names its batch as its file does, and the prompt holds that path | Flat names, which fit the run grammar's shape but would change the measured contract |
| PD-7 | A retry is `link-check`'s exit 3, and `--final` ends it. The command runs it only when every agent of the wave has returned or failed (AR-18) | Exit 3 already means "more work to do" in this script (#502). The model doesn't count anything | The command decides which batches failed |
| PD-8 | When a batch was needed and no NEW finding got an answer, it is a total failure, and the script says so | Spec S-3. One place decides it | The command counts |
| PD-9 | The one test that wants reference-loading text in every agent file excuses this agent, and pins instead that it names no file but its input | It has no reference file. Adding the text would change the measured agent | Adding the paragraph, and measuring again |
| PD-10 | The joiner's cell escape moves to `tachi_parts.py`, and both use it | The table must escape as the joiner does (`#` included). A second copy could drift | `escape_cell`, which is weaker |
| PD-11 | IDs are canonical in every links file and in every comparison. They are shown in Section 7's spelling, and `links_block` turns them back | An older baseline may write `AGP-01` | One form for both |
| PD-12 | The report's digest gains a `links` source only when there is a split line | Two reports with different links must not carry one digest, and every other report keeps its bytes | Always adding the source |
| PD-13 | No time limit for the agents, and it is recorded | The scorer, controls, tree and report stages have none either, and #468 bounds them all with one change, this step included (S-10) | A bound for this step alone, made twice |
| PD-14 | The shipped text isn't scored again while its three hashes equal the frozen ones **and `link-plan` writes its inputs as the measurement did** (contract §4). A test compares the hashes, and another compares the bytes of an input with the spike's form. The hash of the prompt is that of the line with `%s` where the contract shows `{input_path}` | It is the same text. A test compares them, so a change can't pass unnoticed | Another scoring run for the same bytes |

## Technical Approach

### 1. The shared code (contract §4, §6, §7)

`tachi_parts.py` gets everything that two scripts need. It is written first, because every other lane calls it: the schemas and validators, `link_problems`, the renderer with `links_block` and `without_links`, and the event codes.

`link_problems` is a pure function over entries and a map of findings, as `idmap_problems` is. Its test is a table: one row for each rule, one for each edge case in the spec.

### 2. The three subcommands (§5)

- **`link-plan`** takes statuses, components and threats from `tp.baseline_rows` over the run's own `threats.md`, and the spelling of IDs from Section 7. It groups by category table and by component, folded as `tachi_scoring_rules.name_key` does. Its batches must equal the spike harness's on the same findings. A test feeds B2's shape (sizes only) to both rules. Inside a table, the inputs are ordered by prefix in alphabetical order, then by number, as the harness did. The shown table keeps `finding_sort_key`'s order.
- **`link-check`** reads each return through `load_json_text`, with the retry file in place of a missing or invalid first one.
- **`link-apply`** makes the two insertions and holds FR-10 (§7).

### 3. The command (§5)

Step 2.7a has the calls, the exit table and the dispatch, in the words of the re-assessment pass. Step 2.7's last table sends exit 0 there. No exit of Step 2.7a leads to Step F. The step is skipped by `link-plan`'s own answer, so the command doesn't decide whether there is a baseline.

### 4. The report, the SARIF and the check (§8, §9)

Each reads `links_block(threats.md)`. The report prints it. The SARIF writer keeps only the rows that pass `link_problems`. The check compares the block with `checked.json` and reports the events.

### 5. The pins

About 40 places count agents, list the closed values or pin a text. [research.md](research.md) has the kinds, and `tasks.md` will name each file. Four need care:
- `test_contract_text_374.py` requires every key set to belong to F-374's or F-488's contract. F-511's becomes a third family.
- The two new warnings go before F-488's four, which a test pins as the last.
- The system design page and its mirror change in one commit.
- `links:not-proposed` fires on every fixture run with a baseline, because none has a split line: 36 tests in `test_threat_model_checks.py`, 3 in `test_fixture_374.py` and 1 in `test_runtime_floor_374.py`. The two builders that copy a scenario, and the third module's driver, add the split line for "nothing to compare" and its `checked.json` to the copy. The generator and its expected results stay as they are. This is Lane B's work, in the commit that adds the event.

### 6. The tests

`test_repeat_links.py` holds the stage, and `test_links_change_nothing.py` holds SC-4. The fixture runs `forms` and `report` already have five groups each with NEW and carried findings, so the generator doesn't change. Links are inserted in temporary copies.

| Test | Holds |
|---|---|
| Each rule of `link_problems`, and the edge cases | SC-5, FR-3 |
| Planning: whole groups, the two limits, the cap, the 16th batch, no baseline, nothing to compare | FR-1, FR-2 |
| Returns: missing, unloadable, wrong batch, extra key, a finding left out, a finding twice; retry and `--final` | FR-4, S-1 |
| Every state of the split line, and that its parts add up to the NEW count | FR-6 |
| `without_links(insert(x)) == x` on every fixture run, and a second run changes no byte | FR-10 |
| A planted difference: the file stays as it was, and exit 1 | FR-10 |
| **Equivalence:** every reader in SC-4's list on `report`, with the block and without it | SC-4 |
| The SARIF differs only in `may-repeat`, in the right place, and in its stamp's `input_digest` | FR-8 |
| The `### Possible Repeats` block: its place, its line word for word, its columns, numeric order, and no block without a link | FR-5 |
| The threat report holds the same line and table, and neither without a baseline | FR-7 |
| Each event with its detail, the run's status after it, and a step that was skipped, that crashed, or that failed in `link-apply --none` too | FR-4, S-3, S-4 |
| A damaged `checked.json` or block never gives exit 2 or 4, and never stops the report or the SARIF | FR-4 |
| A carried `AGP-01` as a target: shown in that spelling, valid in the check, and in `may-repeat` | PD-11 |
| An input's bytes have the spike's form | PD-14 |
| The agent has Read only | FR-2 |
| A linked report as the next baseline | FR-9 |
| The agent file, the prompt and the contract's first 2,587 bytes equal the frozen hashes | S-7 |
| A component with a pipe, a `#`, markup or an instruction | Edge cases |

The risk-score and controls plans record a digest of the whole `threats.md`, so SC-4 compares their units and leaves that digest out.

### 7. Live runs

L1 to L3 are in [quickstart.md](quickstart.md), with what each must show. They are also #502's repeats of R1, R2 and R4 (TL-7), so their records go into both features' `test-results/`. L1 also compares each return file with its agent's reply, because the command's model copies it. A blind reader judges every link of L1, with the spike's instructions.

### 8. Merge and release

As PRD §7: the draft PR is based on #502's branch. When both are ready, it is retargeted to `main`, #502 merges without `--delete-branch`, this branch takes `main` in and is pushed once, and it merges after green CI. One patch release holds both. #511's squash subject starts with `fix(511):`. The release notes use version B, with [`spike.md`](test-results/spike.md)'s figures and FR-11's points: the share of partial overlaps, one example, AI readers, each finding's own alert, and where links are read.

**The hold.** At the end of every wave, spent plus remaining is read. The maintainer is asked at once if it passes 3.0 eng-days, or if #511 isn't ready on 2027-01-03. By default #502 then merges and releases alone with version A of its notes, and #511 follows in a release of its own, with version B's text in that release's notes.

**Before any merge,** the maintainer's confirmation that #502's T035 waits for is recorded. **The release PR is merged last,** after both features are on `main`, so that no release holds #502 without its links.

## Build Order

| Wave | Work | Gate |
|---|---|---|
| W0 | Pre-state gates on the stacked tip; the ADR amendments | The architect accepts the amendments |
| W1 | Lane A: `tachi_parts.py` first, then the subcommands. Lane B, on A's first commit: the check, the report, the SARIF. Lane C: the agent file, the command, the roster, the pins. Lane D: the architecture pages and the workflow. Lane F: `test_links_change_nothing.py` | Each lane's tests pass, and all modules pass on the integrated tree |
| W2 | The four offline lists side by side, three reviews side by side, their fixes, then one push, whose CI runs beside W3 | No open HIGH finding; CI green |
| W3 | L1 and L3 side by side, then L2; the blind reading | The PM rules on what is found |
| W4 | One fix wave and the runs that it affects | As W2 and W3 |
| W5 | Release notes version B; ready | M-5's "ready" |

Every wave's gate also reads the projection (TW-PROJ, §8).

## Risks

| Risk | Answer |
|---|---|
| The live rows read differently from the judged texts, and links get worse | L1's links are read blind (SC-7). Above 10% wrong, the PM decides before the merge |
| The command's model miscopies a return | The rules catch an ID from another group. L1 compares files with replies |
| The model skips Step 2.7a or stops the run in it | The check reports a missing split line. The step's table has no way to Step F, and a test pins that |
| A missed pin turns CI red late | The four offline lists run before the push. The frozen file was already tried against the four modules that pin agent texts |
| A hung agent holds the run, before the threat report and the SARIF are made | The runbook gives the sign and the remedy (PD-13, S-10). #468 bounds it. Measured batches took under 25 seconds |
| The calendar slips: six days with two holidays | The projection is read after every wave, and the maintainer is asked at once (§8, The hold) |
| A reader takes a link for a verdict | FR-5's line, and the PARTIAL figures in the release notes |
| #502 changes during the hold | It is merged into this branch, and the gates run again |

**If it runs long,** the cuts are FR-8, then FR-7, then `links:mismatch` (the check's second look at the links). The other three events can't be cut, because they are FR-4's warning and its notes.

## Complexity Tracking

No constitution violation to justify.
