# Code review of PR 2's diff (T074)

**Subject:** code at `5a39ca8a` (`main...5a39ca8a`), reviewed in a worktree at `37fa103d`, whose `scripts/` are byte-identical to `5a39ca8a`. **Date:** 2026-12-23. **Reviewer:** code-reviewer.
**Scope:** `tachi_maestro_rules.py`, `tachi-stage.py` (`layers`, `reassess-plan`, `reassess-check`, `watch --pass reassess`, the `threats-md` pins, `_category_rows`), `tachi_parts.py`, `join-threats-md.py`, `check-threat-model.py`, `tachi_parsers.py`, `attack-chains.py`, `assemble-report.py`, `render-risk-scores.py`, the two extractors, and the new and changed tests. Text files only where code reads them (the prompt's Re-assessment Reply section, `INSTALL_MANIFEST.md`).
**Method:** the shipped entries, driven with Python 3.11 over synthetic projects in a scratch folder: the `arch-change` fixture as `generate_large_arch_fixture.materialize` writes it, the same run against each shipped example's `threats.md` as a baseline, odd baselines, and hostile return files. The rules module and the pass's helpers were also called directly on synthetic inputs. Each finding says whether a run or a reading confirms it.

## Findings

No finding is HIGH. No supported input made a stage fail, lost a finding or a status, or let untrusted input cross a boundary.

| ID | Severity | Where | What goes wrong | Confirmed | Smallest fix, and the files it touches |
|---|---|---|---|---|---|
| RV-1 | MEDIUM | `scripts/tachi-stage.py:2666` (`_reassessment`, `zones_was`) | **A component whose name holds a comma is a false trust-level candidate on every baseline run whose architecture file changed or couldn't be compared.** The baseline's zone is read by splitting Section 2's Components cell at every comma. The inventory's zone lists its members as a list. Given `Planner (LLM, tools)` in zone `Core` (Trusted) in both runs, and an unrelated changed line, T-1 on that component becomes a candidate with `why: trust-level` and `changes.trust_level: {from: null, to: "Trusted"}`. The agent is told that the component's trust level moved when it didn't. It may re-rate or resolve the finding on that false fact. The candidate also takes a place under the cap. This is the same comma split as PR 1's CR-6, which went to follow-up. Here it reaches a carried finding's fate, through the agent. No shipped example has such a name | By a run (`_reassessment` on a synthetic scope and inventory) | Find the baseline's members by matching the baseline's Section 1 names, as whole comma-delimited runs, in the cell before splitting what is left. One small helper in `scripts/tachi-stage.py`, and a case in `tests/scripts/test_reassessment_pass.py`. No contract change: §5 test 3 doesn't say how the cell is read. If the architect wants CR-6 fixed by the same helper, it goes in `tachi_scoring_rules.py` and `render-risk-scores.py` too |
| RV-2 | LOW | `scripts/tachi-stage.py:2668`, `:2672`, `:2697` | **A component in two zones becomes a trust-level candidate when only the zones' order changes.** This is PR 1's CR-14 in the pass. `Planner` is in `Core` (Trusted) and `Edge` (Untrusted) in both runs. Section 2 lists `Core` first, and the inventory lists `Edge` first. T-1 becomes a candidate with `trust_level: {from: Trusted, to: Untrusted}`. §1 makes the first zone in table order the component's zone, so the code follows the contract. The shipped `free-text-microservice` lists a component in two zones | By a run | The architect's call, because §1 fixes "the first, in table order". The fix that CR-14 took for the scorer fits: no change when this run still lists the component in a zone of the baseline's first zone's level. Files: `scripts/tachi-stage.py` and `tests/scripts/test_reassessment_pass.py`, and a sentence in §5 |
| RV-3 | LOW | `scripts/tachi-stage.py:2756`, with `scripts/tachi_scoring_rules.py:1404` | **The named-line scan of `reassess-plan` grows with names × changed lines.** `reassess-plan` passes this run's names, the baseline's names and every carried component cell. Two 19,999-line copies within the 1 MiB cap, every line changed, with 1,500 distinct names: `architecture_change` took 13.1 s. Scanning one copy for 500 absent names (`_renames_and_removed`, twice in `layers` and twice in `reassess-plan`) took 2.4 s each. The cost is bounded by the caps, and an ordinary edit is fast | By a run, on the function | None needed for L5 or L6. If it matters later, index each changed line's words once and look names up, instead of scanning every name in every line. `scripts/tachi_scoring_rules.py` |
| RV-4 | LOW | `scripts/tachi-stage.py:2563`, `:2752` | **CR-11 again.** For a baseline whose Section 1 tables can't be read (empty, or only finding tables), `layers` and `reassess-plan` print `Warning: scope data not found in threats.md — scope page will show limited data` on stderr. It names neither the baseline nor anything that these commands make, and no scope page is involved. Stdout stays one JSON object, and the exit is 0 | By a run | Keep the shared warning out of these two calls, or say "the baseline threats.md has no scope tables, so no component is renamed or removed". `scripts/tachi-stage.py` (and `tachi_parsers.py` if the warning becomes a parameter) |
| RV-5 | LOW | `INSTALL_MANIFEST.md:75`, `:89` | By reading: `check-threat-model.py` now imports `tachi_scoring_rules.py` (`scripts/check-threat-model.py:73`), which imports `tachi_scoring.py`. The manifest's row for `tachi_scoring_rules.py` doesn't list it among the importers, and the dependency note says that `check-threat-model.py` imports only `tachi_parts.py` and `tachi_parsers.py`. Nothing breaks, because every script is installed | By reading | Add `check-threat-model.py` to line 75's list and to line 89's sentence. `INSTALL_MANIFEST.md`, and `test_install_manifest_completeness.py` if it pins that text |
| RV-6 | LOW | `scripts/tachi-stage.py:2462`, `:2472`; `scripts/check-threat-model.py:676` | By reading, code economy: `_architecture_copy` is the same eleven lines in both scripts, and the check's docstring says it must read the copy "by the rule that `reassess-plan` reads it by", so the two can drift. `_is_name` restates `tachi_parts._name` (a `closed_string` of 1 to 200 characters with no tab or newline) | By reading | One `architecture_copy(directory)` in `tachi_scoring_rules.py`, which both scripts already import, and a call to `tp._name` inside a `try`. `scripts/tachi-stage.py`, `scripts/check-threat-model.py`, `scripts/tachi_scoring_rules.py` |
| RV-7 | LOW | `scripts/join-threats-md.py:291` to `:309`, and the `complete` flag of `_check_sets` and `_check_statuses` | By reading, code economy: the joiner's V3 branch (a baseline run with neither pass file) can't be reached while `plan --stage threats-md` requires both pass files on every baseline run (`scripts/tachi-stage.py:1290`). §7a item 3 asks for it as V3's fallback, so it isn't a defect, but no run can use it today | By reading | The architect's call: keep it, with an `AOD-SIMPLIFICATION`-style line that says when it becomes live, or drop it until V3 fires. `scripts/join-threats-md.py` and its V3 tests |
| RV-8 | LOW | `scripts/tachi_maestro_rules.py:109`; `tests/scripts/test_maestro_rules.py` | **The layer tie's last step can't be tested.** Making the higher layer win a tie fails no test. No two layers' keywords can end at the same word with the same number of words: every pair was checked, stems included. So "then the lower layer" (§3) is unreachable with today's lists | By a run (the break, and a search of every keyword pair) | Add a test that no such pair exists, so that a later keyword that makes the rule live also makes it tested. `tests/scripts/test_maestro_rules.py` |

## Tests that pass without the rule

I broke 17 rules one at a time and ran the modules that cover each one (`pytest -x`, Python 3.11). Sixteen breaks were caught. Each file was restored with `git checkout --` after its run.

| Rule broken | Caught by |
|---|---|
| A renamed neighbour's lines count under both names (ruling 29) | `test_a_renamed_neighbours_lines_count_under_both_of_its_names` |
| The cap walk takes the highest risk first | `test_a_route_takes_its_40_highest_risk_candidates_and_the_rest_are_left_out` |
| An outcome's `component` follows a rename | `test_every_open_baseline_finding_gets_one_outcome_and_code_decides_the_removed_and_agp_ones` |
| A `changed` verdict that equals the baseline is `unchanged` | `test_updated_resolved_and_equal_fields_are_told_apart_...` |
| Ruling 14: a name that this run's copy still holds isn't removed | `test_a_component_that_the_file_still_names_is_not_removed_...` |
| The joiner recomputes an UPDATED finding's risk from the matrix | `test_488_7a_an_updated_finding_takes_the_checked_fields_and_the_matrixs_risk` |
| Section 4b sorts by count first | `test_488_section_4b_lists_each_pattern_by_count_then_in_the_enums_order` |
| Risk by MAESTRO Layer counts a correlation group once | `test_order_every_table_reads_back_as_its_items_in_the_orders_of_the_contract[risk_by_layer]` |
| The calibration gap is 15 points, in integers | `test_the_advisory_fires_only_on_two_large_groups_far_apart[under-the-gap]` |
| `reassess:lowered` names a fallen risk level | `test_the_lowered_note_gives_each_value_that_fell_...` |
| `trust-label:differs` compares by `name_key` | `test_a_trust_label_is_compared_by_name_key_...` |
| `reassess:unassessed` names a route with no usable verdict | `test_the_unassessed_warning_groups_the_ids_by_reason_...` |
| A component's own words leave out other names (ruling 2) | `test_gate_on_shipped_examples[maestro-reference]` |
| A resolved `AGP-` finding names its pattern's own condition | `test_the_first_failed_condition_is_named[...]` |
| Ruling 42 step 4: the first pattern that no other `AGP-` finding has | `test_carried_agp_patterns_of_the_shipped_models_come_from_section_4b[maestro-reference]` |
| Ruling 48: a full-form Section 4c item is held to its row | `test_a_full_form_section_4c_item_is_held_to_a_usable_baseline_row_...` |
| **Not caught:** a layer tie goes to the lower layer | Unreachable with today's keyword lists (RV-8) |

## What held

- **Hostile returns:** a verdict whose `finding_id` is a list, a number or `null`, a bare string entry, an extra `fields` key, a `cause` with a string or repeated line, a blank note with no lines, a bidi character in `threat`, a non-string `mitigation`, a 301-character reason, a JSON array, duplicate top-level keys, 30 levels of nesting, a `failed` first file and a retry file read in its place. `reassess-check` exited 0 each time. Each bad entry cost only its own candidate, whole routes were `invalid` or `failed` as §5 says, and `ignored` counted the four entries with no candidate's ID. A non-canonical `LLM-01` in a retry file was matched to `LLM-1`.
- **Shipped baselines:** `layers`, `reassess-plan` and `reassess-check` ran over the `arch-change` run with each of the seven shipped `threats.md` as its baseline, with and without its `architecture.md`. All exited 0, with no traceback. `maestro-reference`'s three `AGP-` findings on components that the run's copy no longer names were resolved as removed, and two new ones were planned above AGP-3, as §2 says.
- **Odd baselines:** an empty file, garbage with a Section 7 of one `AGP-01` row, and a file of one finding table all ran with exit 0. A file that isn't UTF-8 stopped `layers` with exit 2 in D4's form, and the next two commands with exit 1, as a missing `agp.json` should.
- **Exceptions:** by reading, no new path raises past `main` on a supported input. The rules module's `ValueError`s can't be reached from the stage or the joiner, because both pass only canonical IDs from the same allow-list. The joiner's group lookup was driven with eleven spellings of a group cell (bold, entities, escapes, a non-breaking hyphen) and never raised.
- **Python 3.9:** every changed script parses under `feature_version=(3, 9)`, and none uses a 3.10 feature.
- **Determinism:** every list that reaches a file is in inventory, table, route or finding-ID order, or sorted. No set or dict order reaches an output.
- **Cost:** the rules module over 500 components with 16,000-character descriptions took 13 s for `assign_layer` and 3 s for `multi_agent`. The inventory's 512 KiB cap allows about a sixteenth of that text, so a real run takes about a second. 400 classifications took 0.2 s.
- **Economy:** `_mark_of`, `_baseline_file` and `_wait` were factored out of existing code, not copied. No carve-out was shortened: every verdict is validated on its own, every value written to an input is cut and cleaned, and each refusal keeps its exit code.
- **Suites:** `test_maestro_rules`, `test_reassessment_pass`, `test_threats_md_join`, `test_threat_model_checks` and `test_likelihood_rubric` on 3.11: 940 passed, 0 failed, of 940 collected. W2′'s full gate is in `gates.md` and wasn't repeated here.
- **`git status --short`** after every run listed only this record. No run rewrote anything under `examples/`.

## Before the live rows, and after

- **Before L5 and L6:** nothing. No finding is HIGH.
- **In T079:** RV-1, with its test. RV-5 is one line.
- **Needs the architect:** RV-2 and RV-7. RV-1 too, if the fix should also close CR-6.
- **Follow-ups:** RV-3, RV-4, RV-6 and RV-8.

**Counts:** 0 CRITICAL, 0 HIGH, 1 MEDIUM, 7 LOW.

**STATUS: APPROVED_WITH_CONCERNS**
