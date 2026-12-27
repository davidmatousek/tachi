# Feature 502, T025: code review of the integrated diff

- Range: `f8519a4d..932b3f9b` on the feature branch (read only; nothing edited there).
- Governing contract: `specs/502-baseline-match-by-code/contracts/idmap-check.md`. Also read: plan.md, tasks.md, `stacks/knowledge-system/agents/code-reviewer.md`.
- Tests: `gate.py mods` on the scratch clone `clones/int1-mods` (HEAD 932b3f9b, still clean afterwards), output in `lanes/rev/g1`. Modules tachi_parts, tachi_stage, threat_model_checks, fixture_374, contract_text_374 and contract_text_488: **7223 passed, 0 failed, 1 skipped, 7224 of 7224 collected**.

## Verdict: APPROVED_WITH_CONCERNS

| Severity | Count |
|---|---|
| CRITICAL | 0 |
| HIGH | 0 |
| MEDIUM | 0 |
| LOW | 7 |
| SUGGESTION | 2 |

No correctness bug found in `idmap_problems`, the planner's refusal path or the check's use of the same function. Each finding below is quality or hardening work. None of them blocks the merge.

## What was verified (no finding)

**`idmap_problems` against contract §2, row by row** (`scripts/tachi_parts.py:2783-2830`):
- `not-plain`: tested before any other rule, reported as written, added neither to `seen` nor to the expected set. So `=S-5` followed by `S-5` gives one problem, as the contract requires.
- `missing-list`, `extra-list`, `list-length`: dispatches are walked over `records ∪ counts`. An extra list is skipped whole, so its entries are neither checked nor expected. A list-length problem has `position` null and sorts before position 1 (`position or 0`). Its entries are still checked.
- `repeated-id`: `seen ∪ planned` is tested first, then `carried-id`. A refused carried ID goes into `refused` and never into `mapped`. So "one problem per entry" holds, and "the first in ID order keeps it" holds.
- Rule 4: `expected = mapped ∪ unresolved-carried ∪ planned`. `missing-from-open` takes a dispatch and position only for an ID from the map. `only-in-open` leaves out `refused`. This matches every bullet of §2, including "a carried ID that should be open and isn't is still reported".
- Canonical comparison holds on all five inputs (the leading-zero table tests each side). The ordering key never compares mixed types (`(0, str, int)` against `(1, (int, int))`). The function cannot raise on a map that the loader accepted.

**The planner** (`scripts/tachi-stage.py:1395-1440`, `_run_plan` 3157-3166):
- The order is manifest, pins and derivation (exit 1/2), then `_dispatch_records` (exit 2), then the map. `_dispatch_records` is evaluated as an argument before `_map_problems` reads the map.
- Nothing is written before `_write_plan`. `_threats_md_baseline` and `_hold_to_derivation` write only stderr or memory. The tests pin a byte-identical `{out}` tree, an unchanged earlier pointer and no plan directory.
- Exit 3 comes only from `status == "refused"`, which only `threats-md` returns. Stdout uses the stable dump. The stderr wording and its singular form follow the contract.

**The planner and the check cannot disagree on the same files.** Both call one function. `counts` comes from the records' `complete` status in both. `planned` comes from the same pinned `agp.json`, and `carried` from the same pinned `checked.json`. An unpinned or other-baseline case fails in the check as `unpinned` before the map rules, as §5 requires. `opened` differs only by design: the planner uses the manifest and the check uses the joined file. `ID_MAP_CASES["missing-from-open, carried"]` covers that difference.

**The check** (`scripts/check-threat-model.py`):
- `_map_error` follows §5: rules in §2 order, then dispatches, then loose findings, each in `_ids` form.
- `finding_ids` is canonical, without leading marks, in S-2 order, and empty for list-only problems.
- A missing or invalid map stays `envelope`. The prefix check moved to `prefix_problems` unchanged in meaning.
- The `architecture:unchanged` note comes after calibration and before the pass's notes, and follows §7's condition.

**Other checks:**
- Python 3.9 and stdlib only: no new import beyond `typing` names that were already imported, and no 3.10+ syntax.
- The fixtures (sampled `forms` idmap and dsp-004, and `truncation` idmap) match the generator. `pr2r_returns` and `pr2r_provenance` lost the extras cleanly, and no dead helper is left (`pr2r_disposition`, `PR2R_*_EXTRAS` and `side_dispositions` are all gone).

## Findings

### CR-1 (LOW): stderr is two lines on a refusal when the baseline is unusable
- **File**: `scripts/tachi-stage.py:1286` and `:3165`.
- **Issue**: contract §3 says "Stderr is one line". When the manifest names a baseline that `_threats_md_baseline` can't use (full form), the planner prints its `WARNING: the baseline ... is not used` line, and then the refusal line.
- **Failure scenario**: an orchestrator, or a later test, that reads the last stderr line still works. One that tests that stderr equals the one line fails, and so does one that reads it as the refusal. `map_refused` doesn't cover this, because none of its runs is full-form.
- **Fix**: choose one of these:
  - amend §3 to say that "the last stderr line is ...", or
  - leave the code as it is and add a full-form refusal test that pins what stderr does hold.

### CR-2 (LOW, shipped file): `printable_reason` copies `_safe`
- **File**: `scripts/tachi_parts.py:2833-2835` copies the body of `scripts/check-threat-model.py:137-140` (`_safe`), with the limit fixed at 120.
- **Issue**: this is rung 2 of code-economy. Two copies of the character rule can drift: a change to one and not the other makes the planner print a reason that the check would print differently.
- **Fix**: give `printable_reason` a `limit=120` parameter and make `_safe` return `tp.printable_reason(text, limit)`. Or keep the copy and add a one-line comment that points to `_safe`.

### CR-3 (LOW, shipped file): the loader still says "dispositions"
- **File**: `scripts/tachi_parts.py:2774`: `_fail("a record's dispositions are not up to 2000 dispositions")`. Also the names `dispositions` and `_DISPOSITION` (2757, 2770-2773), and the `THREAT_MODEL_COUNTS` comment at `:615` ("renumbered and folded kept dispositions").
- **Issue**: this message is now user-facing. It becomes the `value` of a `map-invalid` problem: an entry with a stray space, or a list over 2000, prints it. The orchestrator's instructions no longer use the word "disposition", so the repair text and the reason it gets use different words.
- **Fix**: change the message to "a record's list is not up to 2000 finding IDs". Optionally rename the variable to `entries`. Leave `_DISPOSITION` if renaming it would be churn.

### CR-4 (LOW, shipped file): dispatches are walked in string order, not ID order
- **File**: `scripts/tachi_parts.py:2802` (`sorted(set(records) | set(counts))`) and `:2830` (`p["dispatch"]` in the sort key).
- **Issue**: the dispatch ID pattern is `dsp-[0-9]{3,4}`, and string order puts `dsp-1000` before `dsp-999`. Contract §2 says "Dispatches are walked in ID order". In a run with more than 999 dispatches, "the first finding keeps a repeated ID" would give the ID to `dsp-1000`, and the order of the problem list would differ from ID order.
- **Context**: the planner and the check share the function, so they still agree. The old check used the same string sort, and such runs are far outside the caps. This is informational.
- **Fix**: sort by `(len(d), d)`, or by the integer suffix, in both places. Or record in the contract that "ID order" means string order.

### CR-5 (LOW, test): the prefix test passes without the prefix check
- **File**: `tests/scripts/test_threat_model_checks.py:323-328` (`test_a_kept_id_in_a_prefix_its_agent_may_not_emit_fails`).
- **Issue**: the test asserts only `code == 4`, `provenance`, and `"T-4" in finding_ids`. If the `prefix_problems` block in `Provenance.run` and `_first_error` were deleted, `entry_problems` would still name T-4: its single record entry fails `valid` on the prefix. The test would then pass with the wrong error. This was found by reading the code; no mutant was run.
- **Fix**: also assert `"a prefix that its agent is not allowed" in result.error["message"]`.

### CR-6 (LOW, test): the AGP-only note test runs over a check that fails
- **File**: `tests/scripts/test_threat_model_checks.py:1548-1558` (`test_a_run_whose_only_new_findings_are_agp_gives_no_note`).
- **Issue**: it rewrites every non-AGP `NEW` to `UNCHANGED` in `threats.md` without re-pinning. So the check fails provenance: those IDs are still in the map and not in `checked.json`. Only `advisories == []` is asserted. The test does fail without the `AGP-` exemption, so it isn't vacuous today. But if a future change dropped advisories from a failing hand-off, the test would pass vacuously.
- **Fix**: make the world consistent (`w.pin(...)` after the rewrite, and adjust the map). Or assert the premise that the advisories were computed, for example that the hand-off is valid.

### CR-7 (LOW, test): the "forms" search excuses almost every line in four files
- **File**: `tests/scripts/test_contract_text_488.py:580` (`NEVER_FORMS`) and its use at `:626-630`.
- **Issue**: in `orchestrator.md`, `tachi-stage.py`, `check-threat-model.py` and `dispatch-record-brief-shared.md`, a line that matches the `forms` pattern is excused if it holds any of `no`, `not`, `never`, `isn't`, `plain` or `refus*`, anywhere on the line. The orchestrator's lines are whole paragraphs, so nearly any prose paragraph that brought back `` `=S-2` `` with its meaning would be excused. A table row would still be caught, and so would the `match` pattern's "matched exactly to". `OLD_WORDING` picks lines that hold none of these words, so the self-test doesn't show the gap.
- **Fix**: anchor the excuse to the negation next to the marks, for example `(no|never|not|without)\b[^.]{0,20}` followed by the three marks. Or list the few exact allowed sentences, as `ALLOWED_WORDING` does. Add an `OLD_WORDING` case of a prose line that holds "not" and the old form.

### CR-8 (SUGGESTION, test): test helpers hide setup and repeat the rules
- **Hidden setup**: `tests/scripts/test_tachi_stage.py:5967` `write_map` is called inside `write_phase1` (6008), `write_reassess` (6024) and `write_sections` (6035). Each call deletes every `records/*.json` and writes one `dsp-001`. A test that writes records and then calls one of these helpers loses its records without a word. No current test does, as far as I checked (the watch and records tests don't use them).
- **Two helpers for one job**: `tests/scripts/test_threats_md_join.py:2884` `write_records_and_map` is a second hand-built helper for the same thing. `test_reassessment_pass.py` imports `write_map` from `test_tachi_stage`.
- **Rules restated**: `tests/scripts/test_fixture_374.py:1716-1719` restates rules 2 to 4 by hand. Asserting `tachi_parts.idmap_problems(...) == []` on the committed files would tie the fixture to the one function that holds the rules.
- **Fix**: keep one helper, call it explicitly at the sites that need a map, and use `idmap_problems` in the fixture test.

### CR-9 (SUGGESTION, shipped file): `_dispatch_records` repeats `_require_phase2`'s record walk
- **File**: `scripts/tachi-stage.py:1360-1378` against `:2704-2716` (`_require_phase2`).
- **Issue**: both list `records/`, skip names that don't end in `.json`, refuse a name that isn't a dispatch ID, and load each file through `_read_document`. This is two instances, so under the Rule of Three it is acceptable today.
- **Fix**: if a third caller appears, extract `_load_records(stage, out, remedy) -> {id: record}`. No change needed now.

## Dead code and docstrings

- The `location_key` removal is complete in the code. `baseline_index` and its docstring no longer have it, and `INDEX_KEYS` was updated. The `hashlib` import in `test_tachi_stage.py` is still used elsewhere.
- In `check-threat-model.py`, `_dispositions`, `claimed` and `target_problems` are gone. The module docstring's item 6, the `Provenance` docstring and the §2 comment match the new behaviour.
- The planner docstrings (`plan_stage`, `_plan_threats_md`, `_run_pins`, the module header's exit-3 line) are accurate.
- The only stale wording left is CR-3's.

## Fix review (T026a)

- Range: `f0319570..0e24e3d6`, read only.
- Tests: `gate.py mods` on `clones/fix1-mods` (HEAD 0e24e3d6, still clean afterwards), output in `lanes/rev/g2`. Modules tachi_parts, tachi_stage, threat_model_checks, contract_text_374 and contract_text_488: **6938 passed, 0 failed, 1 skipped, 6939 of 6939 collected**.

| Finding | Verdict | What I checked |
|---|---|---|
| CR-1 | RESOLVED | §3 now says the refusal adds exactly one line, after any earlier warning. `test_a_refusal_over_a_baseline_that_cannot_be_used_...` pins both lines of a full-form refusal, byte for byte. |
| CR-2 | RESOLVED | `_safe(text, limit)` now returns `tp.printable_reason(text, limit=limit)`, with the same character rule and cut, so its behaviour is unchanged. `limit` is keyword-only, and a test pins that. |
| CR-3 | RESOLVED | The message is now "a record's list is not up to 2000 finding IDs", and a test pins it through `map-invalid`. The internal names `dispositions` and `_DISPOSITION` and the comment at `:615` are left as they were, which is acceptable. |
| CR-4 | RESOLVED | `dispatch_sort_key` is used for the walk, the problems' order and `_map_error`'s list. Tests cover dsp-999 against dsp-1000 in the function and in the check, and §2's text was amended. Two spellings of one number (`dsp-0999` and `dsp-999`) are still ordered by their text, deterministically. |
| CR-5 | RESOLVED | The test now asserts the prefix message, so it fails if the prefix check is deleted. |
| CR-6 | RESOLVED | The world is now consistent: the agents' NEW rows and the map lists are removed, and the files are re-pinned. The test asserts `error is None` and `rule == 1` before it asserts that there is no note. |
| CR-7 | RESOLVED | The excuses for the forms are now exact phrases, removed from the line before the rest of it is searched. Three new `OLD_WORDING` cases show that a "no" or "not" elsewhere on the line, or an allowed sentence beside the old form, no longer excuses it. |
| CR-8, CR-9 | Left as suggestions | Agreed. |

**What the fixes added.** I found no new defect. These changes came from other reviewers, not from my findings, and I checked each one:
- `load_json_text` now also catches `ArithmeticError`, because a Decimal exponent past its limit is unparseable and no longer a traceback. It is tested in tachi_parts, in the planner's `map-invalid` cases and in the record fault `_records_huge_exponent` (exit 2).
- Step F's `--detail` now allows only a closed set of characters, with a fallback to fixed words. The contract and the command agree, and a test pins the order.
- The carried-ID sentence in the repair row is the same in the contract and in `orchestrator.md`.
- `narrative-templates.md` gives a regenerated tree's reason as Rule 2 or Rule 3, and the reference-check hash was updated with it. That wording is outside my findings, so I did not check it against the tree agent's rules.
