# Checkpoint T024: W1 against its contract

**Date:** 2026-12-27. **Reviewer:** architect. **Subject:** `932b3f9b` on `502-baseline-match-by-code`, the diff `f8519a4d..932b3f9b` (T002 to T020; fixtures `0e373794`), read against `contracts/idmap-check.md` (governs), `plan.md`, `spec.md`, `tasks.md`, AR-1 to AR-22 (`.aod/results/architect-502-plan.md`, `architect-502-tasks.md`) and the W1 rulings (`w1-rulings.md`).

**Result: APPROVED_WITH_CONCERNS.** 0 CRITICAL, 0 HIGH, 0 MEDIUM, 5 LOW.

Sections 1 to 8 of the contract are in the code and the texts as written. `idmap_problems` matches section 2 row by row, and the planner, the check after the join, the listing, the note and the repair text match sections 3 to 7. All 22 AR items are folded in. Nothing has to be fixed before the live runs. Three LOW findings change a shipped file (CP-1, CP-2, CP-3), so under T026a they go into its fix commit. Each is one sentence. CP-4 and CP-5 change no shipped file and go to T033.

**How this was checked.** I read the diff beside the contract line by line. Then I probed the shipped functions in a scratch clone at `932b3f9b`, with `python3 -B -I` and no suite. The probes covered a mixed refusal for the order, a leading zero, a resolved carried ID, and `_map_error` on mixed and list-only problems. The clone's `git status` stayed clean. I wrote nothing in the worktree or the main checkout.

## Findings

| ID | Severity | Where | What goes wrong | Fix | Shipped file? | When |
|---|---|---|---|---|---|---|
| CP-1 | LOW | `.claude/agents/tachi/orchestrator.md:804`; `contracts/idmap-check.md:84` | **A repair of `carried-id` on a resolved ID costs a second refusal.** Rule 3 refuses the entry, and AR-7 keeps its ID out of `only-in-open`. The repair text says only "give the finding its own next unused ID". If it is followed literally, the resolved ID stays in `open`. Probe: `{"dsp-001": ["S-2"]}` with `S-2` resolved and in `open` gives one `carried-id`. After that repair (`S-9`, with `S-2` left in `open`), the next plan gives `only-in-open S-2`. Nothing goes silent, but the second repair is used up. If one more problem shows on that round, the run fails | Add to the row, in both files: "A carried ID stays in `open` only when `reassess-check` didn't resolve it." No code or test changes. No test pins the row's wording, and `test_the_repair_table_has_a_row_for_each_rule_the_planner_can_report` reads only the first column | Yes | T026a |
| CP-2 | LOW | `.claude/skills/tachi-threat-reporting/references/narrative-templates.md:279` (check line `:318`) | **Ruling (b).** "freshly generated, because the architecture changed" says that a regenerated tree means a changed architecture. W1 removed that same claim from the template's Rule 2 (`templates/tachi/output-schemas/threat-report.md:226`, "This doesn't show that the architecture changed"), so the reference now contradicts the template it serves. Texts that disagree are the class of defect that #502 came from. Line 283 already describes the cases exactly | Replace "because the architecture changed" with "because the findings changed since the baseline (Rule 2)". Recompute the file's `tachi-reference-check` line: it is the first 8 hex digits of the SHA-256 of the file without that line (`test_reference_paths.py:39-43`). Leave the annotation text "Context changed since baseline": code prints it and tests pin it. Run `test_reference_paths.py`, `test_threats_md_join.py` and the two contract-text modules | Yes | T026a |
| CP-3 | LOW | `scripts/tachi_parts.py:3082` (`validate_sections`) | **One more "once".** The docstring says "the section manifest, written once after Phase 4". The contract requires every text that says "once" to agree with the three exceptions (§4, AR-5, AR-17). A docstring isn't read by a run, so this is wording only | Replace it with "written after Phase 4, and again only after a refused ID map". Do it in the same T026a commit, or move it to T033 if T026a doesn't otherwise touch `tachi_parts.py` | Yes (docstring) | T026a or T033 |
| CP-4 | LOW | `contracts/idmap-check.md:117` (§5) | **Ruling (a).** The contract leaves the joint form open, and lane B's form is right (accepted below). Only the tests and the code hold it, so a later editor of §5 can't see it | Add after "(a count, and the first 20)": "joined as `(<n> involved: <dispatches>; <m> involved: <findings>)`, and a list with no entry is left out" | No (spec) | T033 |
| CP-5 | LOW | `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md:1630` (D12 amendment) | "then the dispatches and the findings that the problems name" says that the brackets list every finding named. The contract and the code list only the findings of the problems that have no dispatch. `finding_ids` holds all of them | Replace it with "then, in brackets, the problems' dispatches and the findings of the problems that have none" | No (ADR) | T033 |

## The rulings asked for

| Item | Ruling |
|---|---|
| (a) The check's joint message for §5 | **Accept** lane B's `the ID map breaks R1, R2 (2 involved: dsp-001, dsp-002; 1 involved: S-5)`, with an empty list left out. The probe confirms it: mixed problems give `(2 involved: dsp-002, dsp-003; 2 involved: S-2, S-10)`, and lists only give `(1 involved: dsp-002)` with `finding_ids` `[]`. The rules appear once each, in `IDMAP_RULES` order (§2's). `finding_ids` is canonical, with `=`, `~` and `>` stripped, in S-2 order, and excludes a list's own problem. The two lists can't be confused, because a dispatch ID starts with `dsp-`. Record the form in §5 (CP-4) |
| (b) `narrative-templates.md` Section 5, "the architecture changed" | **Change it now** (CP-2). FR-8's letter doesn't require it, because the line describes a tree and not NEW. But W1 already corrected the twin sentence in the template, so leaving this line would ship two texts that disagree. The edit is one clause and a recomputed check line |
| (c) Lane C's "The NEW row" paragraph in F-488's `pr2-detection.md` | **Accept.** The delta rule had no table of rows, so a paragraph under the rule is the right form. It states FR-1 accurately: NEW, its own ID above the mark for its prefix, may repeat, no match. It points to §1 and §2, and the header's dated note names it |
| R-A1 (callers build `map-missing` and `map-invalid`; `printable_reason` in `tachi_parts`) | **Accept.** §2 says that the function reads no file, so it can't see a missing file. `printable_reason` does what `_safe` does, at 120 characters, as §2 requires. Two one-line copies are below the Rule of Three |
| R-A2 (value is the canonical ID for rules 2 to 4) | **Accept.** It follows from "every ID is compared in its canonical form". `not-plain` keeps the entry as written. The probe confirms `=S-02` stays and `S-02` reports `S-2` |
| R-A3 (within a dispatch, list problems come before entry problems) | **Accept.** The sort key `(0, dispatch, position or 0)` does it. The probe's mixed case shows `list-length`, then positions 1, 3 and 4, then the dispatch-less problems in S-2 order |
| A `not-plain` ID in `open` with no other source is also `only-in-open` | **Accept.** §2 says that a `not-plain` entry adds nothing to the expected set, and only rule 3 is exempt. The open ID is a second thing to fix |
| FR-2 search keeps T013's dated-entry exception; README not searched | **Accept**, per S-1. README.md was corrected anyway |
| Lane C: the repair table's gloss of `planned`; T017's tech stack lines 141 and 146; the workflow's `paths:` | **Accept** all three. The broader `paths:` (`.claude/commands/**`, `adapters/**`, `docs/architecture/**`) run CI more often on text-only changes. That is the right trade for drift tests |
| Lane B: one T010 case swaps `code != 4` for the hand-off's notes | **Accept**, as T010 allows |

## The contract, section by section

| § | In the code or text as written? | Where, and what was checked |
|---|---|---|
| 1 | Yes | `_DISPOSITION` still reads `[=~>]?ID`. `validate_idmap`'s docstring defers every rule to `idmap_problems`. The schema stays `tachi.idmap/1` |
| 2 | Yes | `tachi_parts.idmap_problems`. Arguments as the table gives them: both callers build `counts` from `complete` records, `carried` from `checked.json`'s outcome keys with `startswith("resolved:")`, `planned` from `agp.json`'s `new`, and `opened` from the manifest's `open` (planner) or the reference set's open IDs (check). Rules: one problem for each entry, in the order `not-plain`, then `repeated-id` (earlier in the map, or in `planned`), then `carried-id`. An entry refused by rule 3 joins `refused` and is never `only-in-open`. The expected set is the mapped IDs, the unresolved carried IDs and `planned`. An extra list's entries are skipped and add nothing. `missing-from-open` keeps its dispatch and position when the ID comes from the map. Positions count from 1, dispatches are walked in sorted order, and the first finding keeps a repeated ID. The order is by dispatch, then position, then the dispatch-less problems in S-2 order. A leading zero is folded on every side (T004's table) |
| 3 | Yes | `_plan_threats_md`: manifest → `_threats_md_baseline` → `_run_pins` (exit 1 or 2) → `_dispatch_records` (exit 2 for a link, a file, an absent or empty directory, a name that isn't a dispatch ID, a loader failure, or a `dispatch_id` that differs from its name) → `_map_problems`, and only then `_write_plan`. On a refusal: `{problems, status: "refused"}`, exit 3, and the single stderr line with `1 problem` or `N problems`, not the banner. A plan has no `status` key. Exit 3 is given for this stage alone. `test_a_refused_plan_leaves_an_earlier_plan_and_its_pointer_as_they_were` and `map_refused`'s `files_of` check hold "nothing written". The map isn't pinned |
| 4 | Yes (CP-1) | `orchestrator.md` "Repair a Refused ID Map": every row of the table, with AR-1's `list-length` row word for word. "Don't plan again: reply at once" and the error's alternate `Script` line are pinned by `test_contract_text_374.py:4743`. The high-water rule is word for word, and it also appears in Phase 3a, in both tables' numbering, in the skill's re-analysis bullet, in `finding-format-shared.md` and in `output-schemas.md`. The text says to test the exit code before `plan_id`. Step F's `--detail` sentence is in the command and pinned against the contract's quote |
| 5 | Yes (CP-4) | `Provenance.run` calls `idmap_problems` with `open_ids`. `_first_error` keeps the order: envelope, then the pinned file that can't be taken, then the map's rules (`_map_error`), then the prefix check, then the one-entry check. The `renumbered` and `folded` loop now walks plain entries only, at their original 0-based positions. Nothing that fails today now passes: keys, lengths, missing targets, IDs kept twice and the three forms all have a rule (PD-10) |
| 6 | Yes | `baseline_index` drops `location_key`. The docstring lists nine keys. No other script computes the key (searched `scripts/`, `.claude/`, `templates/`, `schemas/`) |
| 7 | Yes | The NEW text matches in `join-threats-md.py`, `assemble-report.py`, both templates, `finding.yaml`, `pr2-detection.md` and ADR-018. `UNCHANGED_NOTE` is the detail word for word. It is given when `facts.state == "unchanged"` and an open finding that isn't `AGP-` is NEW, after `likelihood-calibration` and before `pass_notes`. `ADVISORY_CODES` is in the ruled order. The command's sentence is amended |
| 8 | Yes (CP-5) | F-374's `cli.md` (row 3, `plan`'s codes, the listing's keys, the check), `threat-model-records.md` (the grammar, plus notes at the map and the manifest), `part-files.md` (the protocol note and the advisories), `module-signatures.md` (the function, the codes), and F-488's `pr2-detection.md` (NEW, the codes, the NEW row, §7a item 2's two sentences). ADR-018: the dated note, the inline amendments to Phase 3, the secondary key and NEW, the pointer to `baseline-correlation.md` kept, and no "UPDATED only when". ADR-050: the status line, D4 row 3 and its table note, D4 step 5, D6's "once" and projection and the O-β reason, D7, D11 (the disposition, the four rules, the repair, the three exceptions), D12 (the check, the note codes), the back-pointer to ADR-018, Known limitations with FR-10's sentence word for word, the references and the change log. All are marked `Proposed (Feature 502)` |

**The write-once exceptions, in every text.** `orchestrator.md:217` names all three. `:656` says "one of the three files". `:743` mentions none. `:816` and the ID Map and Section Manifest sections ("Only a refused ID map lets you write it again") agree. `dispatch-record-brief-shared.md:26,28,179` is right in its own scope: of its five files, the map is the one exception. `part-files.md:332` and `threat-model-records.md:248` keep "once" with a dated amendment note beside it, which is the form S-1 asks for. ADR-050 `:854` and `:1575` agree. `ISOLATED_OPERATION_TACHI.md` and `CLAUDE_PERMISSIONS.md` now say "written after Phase 4". The one text left is a docstring (CP-3).

## AR-1 to AR-22

| AR | Status |
|---|---|
| 1 | In: the `list-length` row, "never change the list to fit it", fail at once, the `Script` line for a wrong count, "repair the lists first", every finding keeps its row. Pinned. ADR-050 D11 says it too ("a list is never cut to fit a wrong `count`") |
| 2 | In: `_dispatch_records`, with `test_the_threats_md_plan_exits_2_for_records_that_a_repair_of_the_map_cannot_mend` (a bad record beside a bad map is exit 2) |
| 3 | In: `_map_error` (see ruling (a)) |
| 4 | In: the `map-invalid` value is `printable_reason(exc.detail)`, tested with the loader's reason |
| 5 | In (CP-3 is the docstring left over) |
| 6 | Followed: the W1 gate ran the eleven modules on the integrated tree |
| 7 | In: the `refused` set. CP-1 adds the matching sentence to the repair |
| 8 | In: `finding in planned` → `repeated-id`, and the repair row keeps the `AGP-` ID |
| 9 | In, word for word |
| 10 | R3's scope is for W3; not in this diff |
| 11 | In: `pr2-detection.md` §7a item 2 |
| 12 | In: `0e373794` leaves the 12 returns out of the records and the map, no `threats.md` changes, and `threats-md`/`-legacy` gain `forms`' records and map. T007's reused-number case is `test_a_valid_map_over_a_baseline_lists_an_agents_reused_number_under_a_new_id` |
| 13, 14, 16 | In the tests (`World.pin`, `planned_by_the_planner`, the planning helpers). The gate is green |
| 15 | In: every ADR-050 item of §8's row |
| 17 | In: the brief's lines 26, 28 and 179, `part-files.md`, `threat-model-records.md`, and the two pages |
| 18 | In: the order is pinned |
| 19 | In: T013 lists its exceptions by file and reason |
| 20 | In: the order of the `if`/`elif` chain |
| 21 | In: `gates.md` records byte-identical SARIF pairs for 12 examples and no golden diff |
| 22 | In: the order and leading-zero tables (`test_tachi_stage.py:9924`, `:10006`). An earlier plan unchanged is `:9550`. A bad record beside a bad map is `:9654` |

## Observation (no finding)

Rule 1 of the tree delta ("all UNCHANGED") will fire even less often, because agents' repeats now stay NEW. The saved v4.48.9 baseline runs already had 123 to 130 NEW findings each, so in practice Rule 2 already fired on every baseline run. No cost changes that R1 to R4 wouldn't show.

**Sign-off:** architect, APPROVED_WITH_CONCERNS, 2026-12-27

## Fix review (T026a)

**Subject:** `git diff f0319570..0e24e3d6`, five commits (`938c0312`, `b9d71340`, `f44be696`, `45d93569`, `0e24e3d6`). I read the diff only. The check line was recomputed from the committed blob.

| Finding | Result | Reading |
|---|---|---|
| CP-1 | RESOLVED | The sentence is in both repair tables (`orchestrator.md:804`, `idmap-check.md:84`), as ruled. The only difference is a final period in the agent's copy. No test pins the cell |
| CP-2 | RESOLVED | `narrative-templates.md:279` reads "because the findings changed since the baseline (Rule 2)". The annotation text is unchanged. The check line `109f9279` equals the first 8 hex digits of the SHA-256 of the file without that line |
| CP-3 | RESOLVED | The `validate_sections` docstring now names the refused-map exception |
| CP-4 | RESOLVED | §5 records the joint form, and `_map_error` matches it |
| CP-5 | RESOLVED | ADR-050:1630 now says "the problems' dispatches and the findings of the problems that have none", as §5 and the code do |
| CR-1 | RESOLVED, no drift | §3 now says that the refusal adds exactly one line and that an earlier warning may come before it. That matches `_run_plan`, which writes one line after anything `plan_stage` has already printed. The rest of §3 is unchanged |
| CR-4 | RESOLVED, no drift | `dispatch_sort_key` orders by number, then by text. It is used for the walk and the sort in `idmap_problems` and for `_map_error`'s dispatch list. §2 now says "numeric order". It can't raise on a loaded map: every dispatch key passed the `dsp-[0-9]{3,4}` pattern (the map's loader, the planner's file-name test, and the check's record loader). `_kept`'s string order is left as it was, and nothing depends on it: it only builds `kept_by` lists and sets |
| SR-2 | RESOLVED, no drift | The allowed words and the fallback `--detail 'The ID map was refused'` are the same in the command and in the contract's quoted sentence, so `test_step_f_passes_the_refused_rules_on_with_detail` still compares like with like. The words still pass `closed_string` (500 characters), and §4's note that they hold no quote mark still holds |
| Extras | Accepted | `load_json_text` now turns a Decimal `ArithmeticError` into `unparseable`, which hardens an input and changes no contract. The loader's wording ("finding IDs", not "dispositions") is better. `_safe` now delegates to `printable_reason(limit=)`, with the same behavior |

**Status after the fixes: APPROVED.** All five CP findings are resolved, and none of the eight fixes drifts from the contract. No finding is open.
