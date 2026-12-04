# Lane P′'s data-layer oracle (T121, W3′)

**Date:** 2026-12-04. **Pinned ("before"):** `da58594`, W3′'s base. It holds T116's `parse_chain_outcome` and every other W2′ change, and none of T120's. **After:** `da58594` plus T120's four changed files, copied into a second clone: `scripts/tachi_parsers.py`, `scripts/extract-report-data.py`, `templates/tachi/security-report/main.typ` and `templates/tachi/security-report/scope.typ`. T120 was uncommitted when this ran, so "after" is a file overlay and not a SHA. **Method:** F-373's C-4, as lane P's oracle (T058, `parser-oracle-pr1.md`) reused it. **Python:** 3.12.11 (3.11 was not installed here, and lane P's record ran 3.11). **Where it ran:** scratch clones only, one clone per run, never a tracked tree (H1).

## Result: PASS. The extractors' decoded data is byte-identical across the two states, so no diff is unattributed

| Question | Result |
|---|---|
| Runs | 84 per snapshot: 12 shipped examples × (6 infographic templates + the report data). 84/84 exit 0 in all four snapshots (two per state), about 2 min each when run four at a time |
| Diff, before to after | **0 of 168 files** (72 infographic JSON, 12 `report-data.typ`, 84 stderr), compared after F-373's normalization. stderr is 15,171 bytes in both |
| Unattributed diffs | 0. There is no diff to attribute |
| Determinism | Two runs per state, and the normalized trees are byte-identical (before = before2, after = after2) |
| Pre-fix examples at reader level | `detect_artifacts` (the whole dict), `parse_attack_chains` and `prepare_attack_chains` over all 12 example directories: identical before and after. Two examples hold an `attack-chains.md` (5 and 3 chains, all surfaced). Both read `has_attack_chains` true at both states |
| Could the oracle have seen a change? | Yes. Section 3's positive control, through the same entry point, shows every intended change and no other |
| PDF baselines and PNGs | No PDF rendered, no baseline regenerated, no PNG committed. `git status --short -- examples` is empty in the worktree. The two `--output` clones each re-rendered the same 48 tracked PNGs (#365), as in lane P's record |

## 1. Method

- **Snapshot.** F-373's `snapshot.sh`, extracted from `specs/373-adopter-install-output-fidelity/test-results-prestate.md` with `sed -n '261,464p'` and run unmodified. It runs both extractors over each tracked `examples/**/threats.md` directory (12) in `--output` mode, and normalizes the volatile fields (N1, N2). No Typst compile ran. Each clone sits in a directory named `tachi` (N2).
- **Two clones per state.** The second is the determinism check, and it keeps each run on fresh PNGs (#365).
- **Reader level.** A script outside every clone loads each clone's own `tachi_parsers` and `extract-report-data.py`, with the diagram renderer stubbed. For each of the 12 directories it calls `detect_artifacts`, and where `attack-chains.md` exists `parse_attack_chains` and `prepare_attack_chains`. It dumps the results as JSON, and the two states' JSON is compared.
- **Static pin.** No tracked file under `examples/` holds an `Attack chain outcome` line, a `chain-outcome` string or a chain ID of four digits or more. So no shipped example has a record, and the pre-fix path is the only path they take.
- **Positive control.** Section 3.

## 2. Why the shipped examples can't move

Every example has no record, so `read_chain_outcome` gives `absent`, and each changed reader falls back to what it did before:

| Reader | With no record | Data-layer diff |
|---|---|---|
| `detect_artifacts` | `has_attack_chains` is the chain file's presence and size, as before. No key is added | 0 |
| `prepare_attack_chains` | reads the file as before | 0 |
| `parse_attack_chains` | the ID pattern is wider (`CHAIN-[0-9]{3,6}`), and no shipped ID is outside the old three digits | 0 |
| `generate_report_data_typ` | emits `#let chain-outcome` only when `data["chain_outcome"]` is set, and the extractor sets it only when a record exists | 0 |

`main.typ` and `scope.typ` are not data-layer inputs, and no PDF was rendered (H2). Section 4 says what was checked of them instead.

## 3. Positive control

A synthetic target outside any clone: a copy of the `agentic-app/sample-report` markdown files (5 chains), with a record appended to `threats.md` as each case needs. The report extractor ran on it from the before clone and the after clone.

| Case | Before | After |
|---|---|---|
| No record (the pre-fix input) | `has-attack-chains = true`, 5 chains | **identical `report-data.typ`**, after normalizing the clone path |
| `chains written (1); candidates 1; surfaced 1` | the record is ignored: 5 chains, no `chain-outcome` line | 5 chains, and exactly one added line, `#let chain-outcome = "chains written (1); candidates 1; surfaced 1"` |
| `skipped (inventory missing)`, with a stale chain file beside it | the stale file is read: `has-attack-chains = true`, 5 chains | `has-attack-chains = false`, no chain page, and `#let chain-outcome = "skipped (inventory missing)"` |
| `0 chains passed filter (no candidate links); candidates 2`, with a stale file | as the row above | `has-attack-chains = false`, no chain page, and the outcome line |
| A record that is no form (`maybe`) | as the row above | `has-attack-chains = false`, and `#let chain-outcome = "skipped (outcome record malformed)"`, the check's own words |
| `CHAIN-001` renamed `CHAIN-1001`, no record | 4 chains: the wide ID is not read | 5 chains, `CHAIN-1001` among them |

Each of the last four rows changes only the lines it names: the chain-page block and the outcome line.

## 4. What was checked of the two templates, with no render

- **`scope.typ`** was evaluated by `typst query` (no export) in a scratch copy of the template directory, through a probe that calls `scope-page` five ways: no `chain-outcome` argument, `none`, `chains written`, `skipped` and `0 chains`, in both the rich and the degraded layout. All five evaluate.
- **`main.typ`** was evaluated by `typst query` over a scratch copy, with the after clone's `report-data.typ` for the `skipped` case: it evaluates to the end. With the pre-fix data file, which has no `chain-outcome` binding, evaluation passes the Assessment Scope page and stops later at an image path that the scratch copy can't reach (a scratch-layout error, not the guard). So `.at("chain-outcome", default: none)` binds `none` when the variable is absent.
- **Byte-identity of the PDF** for a pre-fix input follows from three facts, and was not measured: the data file is identical (section 3, row 1), `chain-outcome` binds `none`, and `scope.typ`'s note function returns before emitting anything for `none` and for `chains written`. A rendered comparison belongs to a later wave's baseline decision (H2), not to this task.

## 5. What this oracle can't see

- The PDF itself: the Assessment Scope page's new note, and the byte-identity of pre-fix pages. Section 4 covers what can be checked without a render.
- A shipped example with a record. None exists, so every record case rests on the positive control and on `test_attack_chains.py`, `test_attack_chain_extraction.py` and `test_tachi_parsers.py`.
- Python 3.11. The ratchet job runs it, and this ran 3.12. One case in `test_tachi_parsers.py` (`test_text_that_is_not_json_raises_value_error_and_never_echoes_it`, the 200000-deep array) fails on 3.12 at `da58594` already, before T120. It measures an error message's length, and no T120 code is on its path.

## 6. H1 and H2

- No pytest, extraction or render ran in a tracked tree except the three named test modules in the lane's own worktree (the task's allowance), after which `git status` showed nothing under `examples/`. Every extractor run was in a scratch clone or on a synthetic target.
- `git status --short -- examples` in the worktree is empty. Nothing was committed, pushed, stashed or switched.

## 7. Re-running

```bash
# the directory that holds each clone must be named tachi (N2)
git clone --quiet --shared <repo> <before>/tachi && git -C <before>/tachi checkout --quiet da58594
git clone --quiet --shared <repo> <after>/tachi  && git -C <after>/tachi  checkout --quiet da58594
# then copy T120's four files into <after>/tachi, or check out the commit that holds them
sed -n '261,464p' specs/373-adopter-install-output-fidelity/test-results-prestate.md > snapshot.sh
bash snapshot.sh <before>/tachi <before>/out
bash snapshot.sh <after>/tachi  <after>/out
diff -rq <before>/out/norm <after>/out/norm      # empty: byte-identical
```

For a determinism check, repeat each snapshot in a second fresh clone. The reader-level and positive-control script is about 60 lines: it loads the clone's `tachi_parsers` and `extract-report-data.py`, runs the readers over each example directory, and runs the extractor on a synthetic target that carries the record under test.
