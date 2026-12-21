# FX″ (PR 2): C-1, S1P-A150, S1P-A153 and the ride-alongs, in W5′'s second session

**Date:** 2026-12-19. **Inputs:** tasks v1.7 (FX″, T164 to T175), the architect's S1P-A146 to S1P-A162, the PM's S1P-PM18 to S1P-PM28, and ADR-050 rev. 4 (T164). **Base:** `4dc7121` (W5′ session one's close).

## 1. Lanes and order

Each lane worked in its own worktree off the base (H9). Agents never committed: the orchestrator committed each returned lane on its lane branch (H5), and dependents cherry-picked those commits.

| Lane | Tasks | Started | Notes |
|---|---|---|---|
| CP | T165 | at once | `tachi_parts.THREATS_MD_REFERENCE_KEYS`: the reference form for UNCHANGED items in the six STRIDE tables, the two AI tables (with `owasp_reference`) and Section 7 (with `pattern`). The full form stays valid. Its slice released `tachi_parts.py` to CS |
| F | T169 | at once | Started from the key set's text. Three passes, as the plan and contract shapes settled: the reference form and `tree_paths`; then the shipped planner's shapes, with a test that runs the shipped planner on each scenario; then rev. 4's `full_form` |
| J | T167 | on CP's slice | Resolved references on the pinned baseline, copied cells exactly, the exit-4 carried-cell clause for both forms, the stamp digest. Rev. 4 moved its baseline-row reader into `tachi_parts` (CS) |
| ADR | T164 | after T160's TW-W | ADR-050 rev. 4 and the contract text, APPROVED_WITH_CONCERNS. The concern: a reference with no baseline row must be held at `reconcile`, so the part retries, not fail the run at the joiner. Ruled in scope and taken by CS. It also ruled the OT lane's three questions |
| CS | T166, T170, T171 | after T160's TW-W | The plan's baseline pointer and digest, `baseline-index`, the run-level `fail` closing open batch stages, and `tree_paths`. A second pass conformed the code to rev. 4 (below) |
| OT | T168, T172 | after T160's TW-W | The orchestrator text (Phases 0, 1a, 3a and 4, rule 3's inspection sentence, the reconcile sentence), `baseline-correlation.md`, `SKILL.md`'s registry, and the ride-alongs (S1P-A158's sentence, Step F's context-limit sentence, `threat-report.md`'s `tree_paths`), with pins. A second pass conformed it to rev. 4 |

**TW-W gated CS, OT and ADR.** T160's two runs passed and (a) stood, so T161 didn't fire and the three lanes started at once (`live-watch-demo.md`).

## 2. Rev. 4's interface rulings, applied before integration

The FX″ rule: a lane that differs from rev. 4 goes to the architect before integration. Rev. 4 named these differences, and CS and OT conformed before integration:
1. **The hold at `reconcile`.** `reconcile` marks a threats-md part `invalid` for `no baseline row`, and for a full-form UNCHANGED item whose copied cells differ (`differs from the baseline row`), so the retry budget handles it. One baseline-row reader in `tachi_parts` serves `reconcile`, the joiner and `baseline-index`. The joiner keeps exit 2 as a backstop.
2. **The flag.** `params.full_form`, set on every `threats-md` wave entry on every attempt.
3. **A rejected `baseline.source` path.** No pin, `refs` `{}`, `full_form` true, a stderr line, exit 0.
4. **`tree_paths`.** Filled only in `threat_analysis` batch inputs, keyed exactly by the tree-bearing units. Every other batch gets `{}`.
5. **`baseline-index`.** JSON Lines in a fixed key order, with a `location_key`, and exits 0, 1 and 2.
6. **The run-level `fail`.** Closes open stages in the order threats-md, trees, report. An untrusted plan adds warning `open-stage-not-closed:<stage>`.
7. **OT's questions.** RESOLVED rows take `component` and `threat` by Grep of one row and `last_risk_level` from the projection. `similarity step skipped` is one line in the delta summary. A non-zero `baseline-index` exit means an unparseable baseline, so the run is stateless.

**S1P-PM20's condition 2 is confirmed, with one bound,** for the PM to note at T175. The exit-4 carried-cell clause covers every UNCHANGED item in either form that has a usable baseline row. With no usable row (an unusable baseline, or a legacy table that lacks a copied column), a full-form UNCHANGED item is accepted as written, as before rev. 4. Known limitations records this. Every baseline that PR 2's joiner writes is usable.

## 3. Integration

The orchestrator integrated every lane by cherry-pick onto the branch: CP, CS, J, ADR, CS's rev. 4 pass, OT's three commits, and F's three. All applied without conflict. Every path on the integrated tip equals its owning lane's tip (CS's six code and test files, OT's `.claude/` texts and pin module, F's generator, test and fixtures, and the ADR's documents). No init-baseline target was edited (H4), and no module was added (H7). Excluding fixtures, 21 files changed.

## 4. T173: the session-two surfaces, unchanged

FX″'s integrated tip was compared by diff with the build that session two installed (`86a791d`):
- **The watch:** `watch`, `WATCH_SECONDS` and `WATCH_POLL_SECONDS` in `tachi-stage.py` are unchanged (an AST comparison of every name that matches watch, record, marker, hand-back or prompt in `tachi-stage.py` and `tachi_parts.py`: 17 names, 0 changed). The orchestrator's watch clauses are unchanged. Rule 3's line gains only `baseline-index` and the inspection sentence.
- **The dispatch-record path:** `check-threat-model.py` and `dispatch-record-brief-shared.md` are unchanged, as are the record writers and readers in `tachi-stage.py` and `tachi_parts.py`.
- **The end-marker predicate and its text:** unchanged. The marker words are unchanged. "Ending Your Report" gains T172's one planned sentence (S1P-A158), "Your report is the message you hand back, not text written before it.", which is outside the predicate.

**So T160, T145 and T132a stand for the final build.** No session-two run re-runs (S1P-PM27).

## 5. T174: the gates, in scratch clones (H1)

**Result: PASS on the second run, at `9aa78dad`. 0 new failures.** The first run, at `a85f844a`, found 203 new failures from two causes, which the shape changes of T169 and T171 left in test builders and one fixture. Both were fixed before any push, and nothing red was pushed. Cause A: the synthetic-run builders in `test_report_assembly.py` and `test_runtime_floor_374.py` now take `tree_paths` from the shipped planner (`_write_batch_input`). Cause B: the legacy baseline fixture is a real legacy shape that the shared reader parses, and the planner still sets `full_form`. The gated total, 22 below the cut line, comes from T158's planned migration in W2′ (`9765bc6`), as the gate record says, and not from this wave.

The X lane's gate record follows, as written.

**Date:** 2026-12-19. **Lane:** X (devops). **Commit gated:** `9aa78dad`, the FX″ tip after the fixes for the first run's two causes. Run in a fresh scratch clone of the committed tip (H1, H6), with a separate clone for each job. Nothing was pushed or committed. The first run, on `a85f844a`, is kept below as "First run".

#### Result: PASS. 0 new failures.

| Gate | Verdict | Totals (first run in brackets) |
|---|---|---|
| Gated suite, `tachi-pytest.yml`'s 23 modules (3.11.13) | PASS | 878 passed, 0 failed, 1 skipped, 18 m 49 s (same) |
| f374-offline with D16's coverage gate (3.11.13) | PASS | 10,813 passed, 0 failed, 1 skipped. TOTAL **98.14%**, "Required test coverage of 80.0% reached" (96.06%, 201 failed) |
| `tachi_parsers.py` ratchet (3.11.13) | PASS | 1,161 passed, **85.9%** against the floor of 44.9, exit 0 (same) |
| f374-py39-floor (3.9.6) | PASS | 10,783 passed, 0 failed, 1 skipped (201 failed). 30 fewer than the 3.11 total, which is `test_sarif_common_affected_assets.py`, run only offline |
| extraction-fidelity (3.11.13) | PASS | 1,455 passed on two clean runs (see the note in section 1) |
| report-posture (3.11.13, `TACHI_REQUIRE_TYPST=1`, Typst on PATH) | PASS | 134 passed (132, 2 failed) |
| manifest-completeness (3.11.13) | PASS | 17 passed (same) |
| f374-macos, `test_sarif_identity.py` (3.11.13, macOS) | PASS | 735 passed (same) |
| Full census, `tests/scripts` and `tests/schemas` (3.11.13) | PASS | 12,512 passed, 26 failed, 8 errors, 6 skipped, 21 m 22 s. The 34 failures and errors are the entry's: **0 new** (first run: 229 failed, 8 errors, 203 new) |
| Offline end-to-end, Python 3.12.11 | PASS | 145 of 145 checks |
| Offline end-to-end, Python 3.14.4 | PASS | 145 of 145 checks (PyYAML 6.0.5 on `PYTHONPATH`) |
| `git status` clean of `examples/**` | PASS | Section 4 |

#### 1. Failures against the entry (T084's rule)

- **New failures: 0.** The census's 34 failures and errors are the entry's, in the same nine modules with the same counts, all outside every gated job: `test_backward_compatibility.py` 6, `test_coverage_attestation_audit.py` 2, `test_coverage_attestation_in_scope.py` 3, `test_human_trust_exploitation.py` 9, `test_llm10_unbounded_consumption_enrichment.py` 2, `test_ml_top_10_coverage_bundle_enrichment.py` 2, `test_mobile_top_10_coverage_bundle_enrichment.py` 6, `test_pyyaml_deferred_import.py` 1, `test_tool_abuse_enrichment.py` 3.
- **The first run's 203 are gone.** `test_report_assembly.py` (197), `test_runtime_floor_374.py` (1), `test_write_confinement.py` (2) and `test_threats_sarif.py` (3) all pass in their jobs and in the census. The tip's diff against `a85f844a` is 12 files: `tests/scripts/test_report_assembly.py`, `test_runtime_floor_374.py`, `test_tachi_stage.py`, `test_threats_md_join.py`, `test_fixture_374.py`, `generate_large_arch_fixture.py`, the legacy baseline fixture with its expected outcomes, `tasks.md` and three records. No shipped script differs.
- **Totals.** No gate total dropped against the first run, and the gated suite's is unchanged. Against the entry, f374-offline rose from 6,014 to 10,813, the py39 floor from 5,984 to 10,783, and the census's passed count from 7,671 to 12,512. Skips are named: gated 1 (`test_init_precommit_matrix.py`, needs a real TTY); f374-offline and py39 1 each (`test_contract_text_374.py`, "the legacy rule map is retired with the old generators", unchanged); census 6.
- **The gated suite's total** is 22 below the cut line's 901 collected (`test_owasp_2026_contract.py` 34 to 14 and `test_affected_assets_wiring.py` 39 to 37), from T100 in W2′, as in the first run's section 3. At `4dc7121` those modules collect the same 14 and 37. The orchestrator should confirm it against the pre-hoist CI run (`6a16de2`, 8 of 8 green) before taking it as the entry's total.
- **Extraction-fidelity, one transient.** The first run of this job, started while the census and the gated suite were running, ended with 1,450 passed and 5 errors. Two re-runs (one with the census still running) both read 1,455 passed with no error. I did not capture the 5 errors' text. Earlier records (T124, observation O7) saw load-dependent flakes from the extractor's headless browser. Treat it as contention, and let CI's run on the pushed head be that job's gate.

#### 2. Coverage (ADR-050 D16)

Commands as in the first run's section 4. **TOTAL 98.14%** (9,368 statements, 174 missed) against 80%. T127 read 98.14% too.

| Gated script | Stmts | Miss | Cover | First run |
|---|--:|--:|--:|--:|
| `assemble-report.py` | 775 | 3 | 99.61% (lines 44-45, 681) | 74.84% |
| `attack-chains.py` | 568 | 2 | 99.65% | 99.65% |
| `check-threat-model.py` | 591 | 26 | 95.60% | 95.60% |
| `generate-threats-sarif.py` | 163 | 3 | 98.16% | 98.16% |
| `join-threats-md.py` | 284 | 2 | 99.30% (lines 59-60) | 98.59% |
| `render-compensating-controls.py` | 1021 | 59 | 94.22% | 94.22% |
| `render-risk-scores.py` | 952 | 51 | 94.64% | 94.64% |
| `sarif_common.py` | 639 | 15 | 97.65% | 97.65% |
| `tachi-stage.py` | 1313 | 0 | 100.00% | 99.92% |
| `tachi_parts.py` | 2039 | 13 | 99.36% | 99.36% |
| `tachi_scoring.py` | 180 | 0 | 100.00% | 100.00% |
| `tachi_scoring_rules.py` | 843 | 0 | 100.00% | 100.00% |

Every gated module is at or above 94%. `tachi-stage.py:1089` and `join-threats-md.py:396-397` are covered now. `assemble-report.py:681` is one new uncovered statement against T127's (44-45 only), far above the floor. **The ratchet:** `tachi_parsers.py` 1,581 statements, 223 missed, **85.9%** against 44.9, exit 0, identical to T127 and to the first run.

#### 3. Offline end-to-end run (T124's driver, unchanged)

The install and the driver were rebuilt for this tip: `install.sh --source <scratch clone>` into an empty adopter root (it reported `v4.48.5-293-g9aa78da`, 50 items copied), then the eight sections main, chains, prov, fail, sarif, prefix, join and defects, run as in the first run's section 5.

| Interpreter | Checks |
|---|---|
| 3.12.11 | 145 passed, 0 failed |
| 3.14.4 (Homebrew), `PYTHONWARNINGS=default`, PyYAML 6.0.5 on `PYTHONPATH` | 145 passed, 0 failed |

- 1,225 canonical output files at the same relative path are byte-identical between the two interpreters (233 per interpreter differ in path only, from per-run IDs). The counts equal the first run's.
- Stderr from shipped scripts on 3.14.4: 51 events, 0 of them a DeprecationWarning, SyntaxWarning or FutureWarning.
- The driver's logic is untracked and unchanged, so it reads the fixtures that T169 changed but does not itself exercise C-1's reference form or S1P-A150's closed records. The pytest modules do.

#### 4. The `examples/` check (H1)

Every clean job's clone, and the end-to-end clone, shows an empty `git status`. The census clone shows 36 re-rendered tracked PNGs under `examples/**` (#365), in a scratch clone only. The worktree and the main checkout were not run in. Nothing was committed or pushed.

#### 5. For T174's push step

The gate passes on `9aa78dad`. This draft carries the figures for `fx2-pr2.md`. The first run's findings stay below as the history of why the tip moved from `a85f844a`.

---

### First run

The text below is the first run's draft, on `a85f844a`, with its headings one level lower.

#### T174 gating draft: FX″ tip `a85f844a` (PR 2, Track O)

**Date:** 2026-12-19. **Lane:** X (devops). **Commit gated:** `a85f844a`, the integrated FX″ wave, cloned from the committed branch tip (H1, H6). Nothing was pushed or committed. The draft lives in the scratch clone, not in the worktree.

### Result: FAIL. 203 new failures, all in four modules, from two causes. Do not push `a85f844a`.

| Gate | Verdict | Totals |
|---|---|---|
| Gated suite, `tachi-pytest.yml`'s 23 modules (3.11.13) | PASS | 878 passed, 0 failed, 1 skipped (19 m 20 s) |
| f374-offline with D16's coverage gate (3.11.13) | **FAIL** | 10,610 passed, **201 failed**, 1 skipped. TOTAL 96.06% (floor 80%, reached) |
| `tachi_parsers.py` ratchet (3.11.13) | PASS | 1,161 passed, **85.9%** against the floor of 44.9. Same as T127 |
| f374-py39-floor (3.9.6) | **FAIL** | 10,580 passed, **201 failed**, 1 skipped. The same 201 node IDs as 3.11 |
| extraction-fidelity (3.11.13) | PASS | 1,455 passed |
| report-posture (3.11.13, `TACHI_REQUIRE_TYPST=1`, Typst on PATH) | **FAIL** | 132 passed, **2 failed** (134 at T127) |
| manifest-completeness (3.11.13) | PASS | 17 passed |
| f374-macos, `test_sarif_identity.py` (3.11.13, macOS) | PASS | 735 passed |
| Full census, `tests/scripts` and `tests/schemas` (3.11.13) | **FAIL** | 12,307 passed, 229 failed, 8 errors, 6 skipped (22 m 08 s). 34 pre-existing, **203 new** |
| Offline end-to-end, Python 3.12.11 | PASS | 145 of 145 checks |
| Offline end-to-end, Python 3.14.4 | PASS | 145 of 145 checks (PyYAML 6.0.5 on `PYTHONPATH`) |
| `git status` clean of `examples/**` | PASS | See section 5 |

The two interpreter-bound CI jobs and the census fail on the same 201 node IDs plus 2. The `tachi-pytest.yml` suite does not cover any of the four failing modules, so it passes.

### 1. The new failures (203): two causes

Reading rule (T084, as re-based by S1P-A6 and S1P-PM5): a run regresses if a node ID that passed at the entry fails now, or if a gate total drops. Baseline for the classification: the same modules at `4dc7121`, run in a second scratch clone, give **770 passed, 0 failed** (`test_report_assembly.py`, `test_threats_sarif.py`, `test_runtime_floor_374.py`). At `a85f844a` the same three modules fail 201 cases. `test_report_assembly.py` has no diff between `4dc7121` and `a85f844a`. All 203 are therefore new, and none is pre-existing.

| Module | Failed | Cause |
|---|--:|---|
| `test_report_assembly.py` | 197 | A: the report-batch builder |
| `test_runtime_floor_374.py` | 1 | A: `test_core_path_output_is_byte_identical_with_yaml_unimportable[assemble-report.py]` |
| `test_write_confinement.py` | 2 | A: `test_assemble_report_trees_and_report_write_only_under_the_run_directory[first-run]` and `[over-earlier-output]` (report-posture job and census) |
| `test_threats_sarif.py` | 3 | B: the new legacy-baseline fixture |

**Cause A (S1P-A153's `tree_paths`, 200 plus the 2 write-confinement cases).** `tachi_parts.validate_batch_input` now refuses a report batch whose `tree_paths` is `{}`: "tree_paths is {} outside the trees stage, and a report batch's names exactly its units that bear a tree". The shipped planner fills the map (T171, commits `0ce2afa9` and `fee7a6b1`). The synthetic-run builder in `tests/scripts/test_report_assembly.py` still writes `tree_paths` empty for report batches (its `write_batch` takes `tree_paths=None`, and only the trees stage passes a map). Its first failing case is `test_harness_documents_pass_the_shared_validators_once_the_stages_exist[report]`, which raises the `PartError` above. The assembler's real exit-2 refusal ("TACHI REPORT FAILED: the batch input B005 is not acceptable") then fails `test_runtime_floor_374.py` and `test_write_confinement.py`, which build their runs with the same builder. This is a test-side gap that T169 (F lane) did not close. It is not evidence of a shipped-code defect.

**Cause B (T169's `threats-md-legacy` fixture).** `tests/scripts/fixtures/large_arch/pr2-runs/threats-md-legacy/baseline/threats.md` (commits `54af1ac5` and `5cd12eea`) has a Section 7 of bullet lines ("- AG-1: ..."), neither a table nor a numbered list of bolded IDs. `test_threats_sarif.py` collects every `threats.md` under `examples/` and `tests/scripts/fixtures/large_arch/` (`COMMITTED`), so the reader raises `ReferenceSetError: ... holds no table rows and no numbered list of bolded finding IDs`. Three node IDs fail: `test_nn_the_committed_threat_models_are_found_so_the_cases_below_never_shrink_to_none`, `test_nn_one_result_per_open_finding_whatever_the_form_of_section_7[<that file>]` and `test_baseline_run_id_on_every_committed_threat_model[<that file>]`. Either the fixture's Section 7 is meant to be a legacy form that the shared reader must accept (then the reader or the fixture is wrong), or `COMMITTED` must exclude it.

### 2. Pre-existing failures (34, unchanged)

The census's other 34 failures and errors are the entry's 34, in the same nine modules with the same counts, outside every gated job: `test_backward_compatibility.py` 6, `test_coverage_attestation_audit.py` 2, `test_coverage_attestation_in_scope.py` 3, `test_human_trust_exploitation.py` 9, `test_llm10_unbounded_consumption_enrichment.py` 2, `test_ml_top_10_coverage_bundle_enrichment.py` 2, `test_mobile_top_10_coverage_bundle_enrichment.py` 6, `test_pyyaml_deferred_import.py` 1, `test_tool_abuse_enrichment.py` 3. The deep-JSON case of #442 did not fail here because these runs used 3.11.13 for the suites (it applies on 3.12 and later and is outside the gate).

Entry totals for comparison (`w2-entry-pr2.md`, Python 3.11.13): census 7,671 passed, 26 failed, 8 errors, 25 skipped; f374-offline 6,014 passed, 20 skipped; py39 floor 5,984 passed, 20 skipped; extraction-fidelity, report-posture and manifest-completeness 1,064 passed together. T127 (`d7a4ee2a`): f374-offline 10,636 passed, 1 skipped; py39 10,606 passed, 1 skipped; extraction-fidelity 1,455; report-posture 134; manifest 17; f374-macos 735.

Skips named. Gated suite: 1, `test_init_precommit_matrix.py` (needs a real TTY; unchanged). f374-offline and py39: 1 each, `test_contract_text_374.py`'s "legacy rule map is retired" case (unchanged). Census: 6.

### 3. The gated suite's total is 22 below the cut line, and that is not a regression of this wave

`tachi-pytest.yml`'s 23 modules collect 879 here (878 passed, 1 skipped). The cut line (`prestate-pr2.md`) read 900/0/1 on macOS (901 collected). The 22 are `test_owasp_2026_contract.py` 34 to 14 (-20) and `test_affected_assets_wiring.py` 39 to 37 (-2). Both shrank in W2′ (T100, `9765bc6d`, which migrated them onto the renderer), not in FX″: at `4dc7121` they collect the same 14 and 37. Every other module equals the cut line's count. The orchestrator should confirm against the pre-hoist CI run (`6a16de2`, 8 of 8 green) before accepting it as the entry's total. No node ID of the 23 modules failed, so there is no node-level regression.

### 4. Coverage (ADR-050 D16)

**Command (f374-offline, as the workflow gates it):** `python3 -m pytest --cov --cov-config=tests/scripts/coverage-f374.ini --cov-report=term-missing <the 17 modules>`; ratchet: `python3 -m pytest --cov=scripts --cov-report= tests/scripts/test_tachi_parsers.py`, then `python3 -m coverage report --include=scripts/tachi_parsers.py --precision=1 --show-missing --fail-under=44.9`.

**The total gate reads 96.06%** (9,368 statements, 369 missed), against 80%. T127 read 98.14%. The fall is the failing report-assembly cases, not a coverage regression of live code:

| Gated script | Stmts | Miss | Cover | T127 |
|---|--:|--:|--:|--:|
| `assemble-report.py` | 775 | 195 | **74.84%** | 99.74% |
| `attack-chains.py` | 568 | 2 | 99.65% | 99.65% |
| `check-threat-model.py` | 591 | 26 | 95.60% | 95.56% |
| `generate-threats-sarif.py` | 163 | 3 | 98.16% | 98.16% |
| `join-threats-md.py` | 284 | 4 | 98.59% | 99.17% |
| `render-compensating-controls.py` | 1021 | 59 | 94.22% | 94.22% |
| `render-risk-scores.py` | 952 | 51 | 94.64% | 94.64% |
| `sarif_common.py` | 639 | 15 | 97.65% | 97.65% |
| `tachi-stage.py` | 1313 | 1 | 99.92% | 100.00% |
| `tachi_parts.py` | 2039 | 13 | 99.36% | 99.44% |
| `tachi_scoring.py` | 180 | 0 | 100.00% | 100.00% |
| `tachi_scoring_rules.py` | 843 | 0 | 100.00% | 100.00% |

D16 sets the floor on the total (80%), which is met. `assemble-report.py` alone is 74.84%, below 80%, because the 197 failing cases are the ones that drive it. It would return to about 99% once cause A is fixed. `tachi-stage.py` lost one covered statement at line 1089 (T166 to T171 added 77 statements). `join-threats-md.py` has two new uncovered lines, 396-397.

**The ratchet:** `tachi_parsers.py` 1,581 statements, 223 missed, **85.9%** against the floor of 44.9; exit 0. Identical to T127 (FX″ added no parser function: `tachi_parsers.py` is unchanged since `4dc7121`).

### 5. Offline end-to-end run (T124's driver)

**Method.** `scripts/install.sh --source <scratch clone>` into an empty adopter root (reported `v4.48.5-290-ga85f844`, 50 items copied), then the driver T124 wrote and W5′'s 3.14.4 run reused (`w5-setup-pr2.md` section 10), with only its paths pointed at the new clone and install, and its v4.48.4 script copy as the old-version side. The driver is untracked and unchanged in logic, so it does not yet exercise C-1's reference form or the closed records of S1P-A150; only the fixtures it reads changed (T169). Sections run: main, chains, prov, fail, sarif, prefix, join, defects (the eight of T124).

| Interpreter | How run | Checks | Wall time |
|---|---|---|---|
| 3.12.11 | the repository venv's interpreter | 145 passed, 0 failed | 3.6 + 32.9 + 3.5 + 12.7 + 2.6 + 70.4 + 0.4 s of sections |
| 3.14.4 (Homebrew) | `PYTHONWARNINGS=default`, PyYAML 6.0.5 added by `PYTHONPATH` (without PyYAML the 3 US-2 #4 cases for the examples with a coverage attestation exit 1 on `import yaml`, as `w5-setup-pr2.md` section 10 recorded; not re-run bare) | 145 passed, 0 failed | 2 m 12 s for the whole driver |

- **Outputs across interpreters.** 1,225 canonical output files at the same relative path (the four canonical files, `chains.json`, the manifest, the trees, `report-data.typ`, the SARIF files) are byte-identical between 3.12 and 3.14.4, once the interpreter's own directory name is normalised. A further 233 files per interpreter differ in path only, because their directories carry a per-run ID.
- **Stderr from shipped scripts on 3.14.4.** 51 events, 0 of them a DeprecationWarning, SyntaxWarning or FutureWarning. (W5′ counted 50; the one extra was not matched to a script and is not a warning category of concern.) The ResourceWarnings in the driver's own log come from the driver's `json.load(open(...))` calls, not from shipped code.
- **Verdict.** No 3.12 or 3.14 incompatibility. The run also does not detect causes A or B, because it never runs the pytest modules.

### 6. The `examples/` check (H1)

- The clean runs (offline with coverage, ratchet, py39, extraction-fidelity, report-posture, manifest, f374-macos, the gated suite, the end-to-end driver, and the `4dc7121` comparison clone) each left `git status` empty in their clones, including `examples/**`. The driver copies example inputs before it runs the extractor.
- The census clone shows 36 modified tracked PNGs under `examples/**`, re-rendered by the full census (#365, as in T001 and the cut-line census). They are in a scratch clone only; the worktree and the main checkout were not run in and are untouched. Nothing was committed.

### 7. Commands (all in separate scratch clones of `a85f844a`)

1. Gated suite: `python -m pytest <the 23 modules of tachi-pytest.yml> -v --timeout=1080`, 3.11.13.
2. f374-offline: the command in section 4, 3.11.13. py39-floor: the same 16 modules (without `test_sarif_common_affected_assets.py`, without coverage), 3.9.6.
3. Extraction-fidelity: the nine modules of the workflow, 3.11.13. Report-posture: `TACHI_REQUIRE_TYPST=1 python -m pytest tests/scripts/test_report_posture_contract.py tests/scripts/test_write_confinement.py`. Manifest: `tests/scripts/test_install_manifest_completeness.py`. f374-macos: `tests/scripts/test_sarif_identity.py`.
4. Census: `python -m pytest tests/scripts tests/schemas --timeout=1080`, 3.11.13, with the junit and log kept.
5. Comparison: `git checkout 4dc7121` in a separate clone, then `python -m pytest tests/scripts/test_report_assembly.py tests/scripts/test_threats_sarif.py tests/scripts/test_runtime_floor_374.py`.
6. Offline end-to-end: the install and driver of section 5, on 3.12.11 and 3.14.4.

### 8. What the orchestrator needs before T174's push step

- Fix cause A: make the report-batch builder in `tests/scripts/test_report_assembly.py` fill `tree_paths` for each unit that bears a tree (Critical and High, not RESOLVED), as the shipped planner does (T171, S1P-A153). That should clear 197 + 1 + 2 cases.
- Fix cause B: reconcile `threats-md-legacy/baseline/threats.md` with the shared reader, or exclude it from `test_threats_sarif.py`'s `COMMITTED` set, whichever the fixture's intent is (T169's owner decides).
- After the fixes, re-run f374-offline, py39-floor, report-posture and the census on the new committed tip, and re-read `assemble-report.py`'s coverage against 80%.
- The `tachi-pytest.yml` suite and the end-to-end run need no re-run for these two test-side fixes, unless the fixes touch a shipped script.
- CI would have failed on this tip: `f374-offline`, `f374-py39-floor` and `report-posture` (three of the eight jobs).

## 6. The push and CI (T174)

One push, `4dc71215..0e8f2617`, holding FX″'s code, the two fixes and session two's records. CI on the head SHA is **green, 7 of 7 workflows**: tachi pytest (macOS and Ubuntu), install fidelity, mmdc preflight, catalog-drift, gitleaks (CI parity), permissions-verify and maestro coverage. TW-CI doesn't fire, and T071 doesn't run.
