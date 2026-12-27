# Research Summary: No New Finding Is Filed Under an Old One

Pointers are to `3fb2b1b6` (v4.48.9). The evidence for the defect is in [`test-results/reproduction.md`](test-results/reproduction.md).

## Knowledge Base Findings

- **Entry 22: gate on the compiled artifact.** A check on an intermediate can pass while the report is wrong. So the rules run on the map before the parts, and again on the joined file (FR-4, FR-6).
- **Entry 28: the last live run is a test, not the close-out.** #374 needed two unplanned fix waves and #488 needed one after its live runs. The plan prices one.
- **Entry 29: a test ID is also a CI log line.** Keep parameter IDs short.
- **Entry 6: list the affected tests as deliverables.** F-292's test lists were found late, because no task named them. The impact map below is there for that.

## Codebase Analysis

### What happens today

| Step | Where | Today |
|---|---|---|
| The model matches | `orchestrator.md`, Phase 3a | Drops a new finding whose location key equals a carried one's, or whose text is over 0.80 similar |
| The model writes the map | `orchestrator.md`, "The ID Map" | `=S-2`, `~S-2` and `>T-4` record what it dropped |
| The planner runs | `tachi-stage.py`, `_plan_threats_md` | Reads the manifest and the pinned files. **It never opens the map** |
| The check runs after the join | `check-threat-model.py`, `Provenance.run` | Accepts `=` and `~` onto a carried finding, and `>` onto any open one, a carried one included |

### What can be reused

- **The loader.** `tachi_parts.validate_idmap` accepts the three entry forms, so a refused entry can be named with its dispatch and position. Its values match a closed pattern, so they are safe to print.
- **The pinned files.** `_run_pins` already loads `agp.json`, and with a baseline `checked.json`, digest-checked. Rules 3 and 4 need nothing else.
- **Exit 3.** `reconcile` already uses it for "pending, not failed". For `plan` it is new. A refusal needs a printed object as well as the code, so it can't be a plain `StageError`.
- **Notes.** `ADVISORY_CODES` holds three codes, and `check-threat-model.py` prints, records and hands them on. A new code needs one entry. A list holds at most 10.
- **The unchanged state.** `reassess/plan.json` holds `facts.state`: `unchanged`, `changed` or `unknown`.

### What is missing

- `plan --stage threats-md` reads no dispatch records. Rule 2 needs each `complete` record's `count`. `check-threat-model.py` has a loader for them, in its own file.
- The command text says of a `threats-md` plan only "Exit 1 or 2 stops the run". It needs a row for exit 3.

## Architecture Constraints

- **ADR-050 D1 and C-7:** the compiled findings live only in the orchestrator's context until the parts are written. So the planner is the last point where a dropped text can still be recovered.
- **ADR-050 D11:** the map is written once. FR-5 is an exception, like the one for `narratives.json`.
- **ADR-050 D12:** the check after the join, its error order and its exit codes.
- **ADR-018:** Phase 3's match on component, category and hash, which this feature withdraws for new findings. `findingId/v1` stays the identity of carried findings and code-scanning alerts.
- **ADR-049 and the runtime floor:** Python 3.9 and the standard library.

## Industry Research

- **Matching results across runs is known to be hard, and a hash alone isn't enough.** The SARIF committee's discussion describes exact precise locators first and partial fingerprints as a fallback ([OASIS list](https://lists.oasis-open.org/archives/sarif/201805/msg00026.html)). tachi's key held no locator that comes from the threat.
- **GitHub code scanning** uses `partialFingerprints` to recognise a result across runs, so a finding under a new ID opens a new alert ([GitHub docs](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support)). That is FR-13's third point.
- **Other tools keep a finding when in doubt.** Strix compares reports with a model, and keeps the report when the comparison fails ([overview](https://deepwiki.com/usestrix/strix/8.5-vulnerability-deduplication)). XBOW warns that collapsing findings too aggressively is a problem of its own ([blog](https://xbow.com/blog/how-xbow-deduplicates-findings)).
- **A fixed threshold isn't evidence.** A study of clustering tool findings prefers high thresholds to avoid false merges, and names thin finding text as the main cause of failure ([arXiv 2211.11057](https://arxiv.org/abs/2211.11057)). A 2026 preprint finds that the merge systems it examined publish no false-link rate ([arXiv 2612.15556](https://arxiv.org/abs/2612.15556)). #511's acceptance criteria already ask for one.

These come from search summaries, not from a full reading. No requirement rests on them.

## Impact Map

From a read-only sweep of the tree. No tests were run, so "breaks" means that the code or text it reads changes. Short names: ORCH is `.claude/agents/tachi/orchestrator.md`, BC is `tachi-orchestration/references/baseline-correlation.md`, SK is `tachi-orchestration/SKILL.md`, DRB is `tachi-shared/references/dispatch-record-brief-shared.md`.

### Texts that teach the match, or contradict FR-1

| File | Lines |
|---|---|
| ORCH | 68, 140, 148, 507, 514, 518-526 (Phase 3a), 558 and 571 (numbering that "starts at 1"), 599-610 (ID map), 750 (exit codes); 217, 601, 663, 731 (the write-once rule) |
| BC | 39, 78-119, 132 |
| SK | 66, 75-134, 205 |
| DRB | 177-205, 179 being the write-once rule |
| `coverage-requirements.md` | 65, 176 |
| `sarif-specification.md` | 284, 492, 499 |
| `dispatch-rules.md` | 311 |
| `finding-format-shared.md` | 69, 75, 94 (192 is about an agent's own counter, and stays) |
| `adapters/claude-code/agents/references/validation-checklist.md`, which is installed | 35 |
| `README.md` | 325, 364 |
| `output-schemas.md` | 105, 298 ("starting at 1 ... with no gaps") |
| System design README (mirrored in the test tree) | 1652, 1687, 1726-1733, 1756, 4080 |
| Tech stack README, architecture README | 168 and 293; 74 (#502 as a known limit) |
| ADR-018 | 10, 59, 64-66, 69, 79 |
| ADR-050 | 541, 584, 900, 913, 1187-1190, 1563-1567, 1612-1621, 1627, 1990, 2046 |
| Script docstrings and error text | `tachi_parts.py:2750-2768`; `check-threat-model.py:26-29`, `:474-485`, `:964`; `tachi-stage.py:28`, `:2476` |

### The definition of NEW

`join-threats-md.py:122`, `assemble-report.py:141`, `threats.md` template 718 and 747, `threat-report.md` template 318, `schemas/finding.yaml:251`, and **`specs/488-*/contracts/pr2-detection.md:444`, which the drift test takes its expected text from**. Pinned by `test_contract_text_488.py:482-496`, `test_threats_md_join.py:191`, `test_report_assembly.py:3837` and `:3992`.

### Contracts that tests read

- Exit 3 belongs to `reconcile` alone in ADR-050:541, F-374's `cli.md:22`, `:33`, `:140`, and `test_tachi_stage.py:2802-2812`, `:7245-7249`.
- The ID map's grammar: F-374's `threat-model-records.md:33-36`, `:246` and `part-files.md:332`.
- The check: `cli.md:240-248`, `pr2-detection.md:468`, `:474`.
- The note codes: `part-files.md:118`, `module-signatures.md:671`, `pr2-detection.md:506`, `:663`, `tachi.threat-model.md:344`.

### Tests and fixtures

These modules run in `tachi-install-fidelity.yml` (the coverage job and the Python 3.9 job), not in `tachi-pytest.yml`. "The gated list" means that workflow here.

| Module or fixture | Why it changes |
|---|---|
| `test_threat_model_checks.py` | 92 of 99 tests plan `threats-md` in their setup with a manifest whose `open` is only `S-1`, which rule 4 refuses. Six edits use `=` or `>` |
| `test_tachi_stage.py` | About 57 tests reach a `threats-md` plan with no map and no records |
| `test_reassessment_pass.py` | 4 tests, the same way |
| `test_threats_md_join.py` | 3 tests plan without a map (Architect, AR-14) |
| `test_fixture_374.py`, the generator | `forms` (10 of 18 entries) and `truncation` (2 of 43) use the old forms. `threats-md` and `threats-md-legacy` have no map and no records |
| `test_tachi_parts.py` | The map's grammar (5945, 5961) and the note codes (8971) |
| `test_runtime_floor_374.py`, `test_write_confinement.py` | They run the check on `forms` and expect a pass |
| `test_contract_text_374.py` | 1134-1135, 1267, 1952-1961, 4588-4595, 4724 |

Tests that set the architecture state to "unchanged" and hold a NEW finding will now also get FR-9's note.

## Recommendations for the Spec

- Keep the PRD's FR numbers one for one.
- Say which texts FR-2 covers, and that correlation groups stay (S-1, S-2).
- Exclude `AGP-` findings from FR-9's trigger, because code adds them by rule (S-3).
- Cover the numbering texts and the contracts that tests read, which the PRD doesn't name (S-1).
- Define rule 4 for the check after the join, which never reads the manifest (S-6).
- Say what happens to an ID that breaks FR-1 without dropping text: a wrong prefix, or an ID at or below the high-water mark (S-7).
- Leave to the plan: whether the map is pinned once the plan accepts it, the reply after a third refusal (there is no plan to fail then), where the shared rules live, how the planner reads the records, the refusal's exact form, and the order of the fixture work.
