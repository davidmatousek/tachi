# F-502 T026: security review (f8519a4d..932b3f9b)

**STATUS: APPROVED_WITH_CONCERNS** -- CRITICAL 0, HIGH 0, MEDIUM 0, LOW 3 (SR-1 and SR-2 would change a shipped file; neither blocks).

## Findings

### SR-1 (LOW): a huge JSON exponent crashes the planner instead of giving `map-invalid`
- Where: `scripts/tachi_parts.py:992-993` (`load_json_text`), newly reached through `scripts/tachi-stage.py` `_map_problems` and `_dispatch_records`.
- Scenario: `idmap.json` or a `records/*.json` holds a number such as `1e9999999999999999999`. `parse_float=Decimal` raises `decimal.InvalidOperation`, an `ArithmeticError`, which `except (ValueError, RecursionError)` doesn't catch. Reproduced in the scratch clone for both files: an uncaught exception, so a traceback in place of exit 3 (map) or exit 2 (record).
- Impact: fail-closed, nothing written. The contract's `map-invalid` and repair route is skipped, and the orchestrator would read a traceback. The `except` line is unchanged from f8519a4d; only the reach is new. Every other user of the loader (parts included) shares it.
- Fix: `except (ValueError, ArithmeticError, RecursionError) as exc:`, plus one `huge-exponent` case in `INVALID_MAPS` (`tests/scripts/test_tachi_stage.py`).

### SR-2 (LOW): the `--detail` words are model-written and are not checked before they enter a shell command
- Where: `.claude/commands/tachi.threat-model.md:449`; source text at `.claude/agents/tachi/orchestrator.md`, "Repair a Refused ID Map" (the `Script:` line).
- Scenario: the main session copies the words after `exit 3.` into `--detail '...'`. They are quoted, but nothing tells it to verify that they are only rule names, counts and the fixed text. The contract's "hold no quote mark" is an assumption about an agent's reply. An apostrophe the agent adds breaks the command, so the run-level `fail` doesn't run and earlier outputs aren't put back. A reply steered by hostile architecture text could close the quote and append a command.
- Impact: low. The orchestrator already has Bash, so this gives it little, and permission rules still judge each part of a compound command. The realistic harm is a skipped `fail`.
- Fix: add to the same item: "Pass those words only when they hold nothing but letters, digits, spaces, commas, colons and hyphens; otherwise pass `--detail 'The ID map was refused'`." Extend the test that pins the sentence.

### SR-3 (LOW, accept): the problem list has no cap
- Where: `scripts/tachi_parts.py` `idmap_problems`; `scripts/tachi-stage.py` `_run_plan`.
- Scenario: a map just under its 256 KiB cap (16 lists of 2,000 `=S-1`) with matching records gives 32,001 problems and 3.7 MB of stdout (measured, 0.16 s).
- Impact: each value is bounded and closed, but the list isn't. It takes a grossly wrong map, the input caps bound it, and the run fails closed.
- Fix: none required. Contract section 2 states "no cap" on purpose. If wanted: print the first 200 and a total.

## Answers to the review questions
- Crash or hang: only SR-1. Deep nesting, 20+ digit integers, NaN, BOM, bad UTF-8, surrogate, oversize, non-ASCII digit, trailing newline in an ID, FIFO, directory: all a bounded `map-invalid` (map) or exit 2 (record). No hang (`O_NONBLOCK`).
- Read outside the run: none found. A symlinked map, a symlinked record and a symlinked `records/` are refused.
- Writes: a refusal or exit 2 left the run tree byte-identical. The planner writes only after the map passes.
- Unsafe printing: none found. Values are pattern-matched IDs, numbers, a length pair or the loader's reason (fixed text or the JSON decoder's own message, no file content), made printable and cut at 120. Rejected file names are never echoed (tried ESC, bidi, newline). Nothing printed carries free text the orchestrator could read as instructions.
- Check after the join: the message goes through `_ids` (count and first 20) and `shorten(1900)`; `finding_ids` is cut at 20. Read only, not probed with crafted input.
- Confinement: `tests/scripts/test_write_confinement.py` is unchanged in the diff; 128 passed (`-n auto`, scratch clone).
- Dependencies and secrets: no manifest change; a pattern scan of the added lines found no key, token, home path or email, and no raw control or bidi character. The workflow diff only widens `paths:` filters.

## Informational (not counted, predates this diff)
- `agent-not-spawned` in the same command item passes `--detail` with no quoting instruction.
- A repair that rewrites a symlinked `idmap.json` would follow the link with the Write tool; the first write already does.

## Method note
The first probe attempts imported `test_tachi_stage` with `*`, which also collected that module: 1,223 tests ran serially from the session scratchpad against the clone, against the "no serial pytest" instruction's spirit. Cache and bytecode were off, and `git status` in the clone stayed clean. Nothing was run or changed in the review tree.

## Fix review (T026a): f0319570..0e24e3d6

- **SR-1: RESOLVED.** `load_json_text` now catches `ArithmeticError` (`scripts/tachi_parts.py:999`). Cases added for the map, a record and a part.
- **SR-2: RESOLVED** (by instruction, as proposed). The command and contract section 4 allow only letters, digits, spaces, commas, colons and hyphens, else the fixed `'The ID map was refused'`. Both error forms fit the set, and a test pins the sentence. The main session applies the rule; no code enforces it.
- **SR-3: unchanged, accepted.** The contract keeps "no cap".
- **New surface: none found.** `dispatch_sort_key` calls `int()` only on keys that already passed the dispatch pattern (map keys in the loader; record stems in both scripts). `_safe` now delegates to `printable_reason` with the same behaviour. The remaining edits are wording and tests.
- Run: 47 targeted tests passed (`-n auto`) on a `git archive` of 0e24e3d6 in the session scratchpad. The clone and the review tree are unchanged.
