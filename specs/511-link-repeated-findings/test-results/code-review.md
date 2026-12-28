# Code review of Feature 511 (T026)

- **Scope**: `git diff fcac88e0 HEAD` at `fa667114`, mainly the six scripts and their tests. Contract: `contracts/links.md`.
- **Verdict**: APPROVED_WITH_CONCERNS. HIGH 0, MEDIUM 2, LOW 6. Every finding was reproduced in a scratch copy. No source file was changed.

## Findings

### CR-1 (MEDIUM): a report just under 16 MiB is left over the cap, and the run then fails
- **Where**: `scripts/tachi-stage.py:3313-3323` (`link_apply`). Lane A.
- **Input**: a `threats.md` of 16,777,196 bytes (cap 16,777,216) with one link. `link-plan` and `link-check` exit 0.
- **What happens**: `link-apply` replaces the file, which is now 367 bytes over the cap. The read-back (`_read_capped`) raises exit 2 before the
  comparison, so the put-back never runs. `link-apply --none` then exits 2, because it can't read the file either. The check at Step 2.8 has the
  same cap (`check-threat-model.py:170`), so by its code it refuses the file too, and the run goes to Step F.
- **Breaks**: links §7 ("or is put back, and it exits 1"), FR-4 and FR-10. The same hole is open for any read-back that raises: I made the new
  file unreadable after the write, and got exit 1 with the new bytes left in place.
- **Likelihood**: very low, since real reports are far smaller. It is still the one path found that changes the file and doesn't put it back.
- **Fix**: before `atomic_write`, stop with exit 1 when `len(data) > tp.MAX_AGENT_INPUT_BYTES`. Treat a `StageError` from the read-back as a
  difference: put `raw` back, then exit 1. Add a test for each.

### CR-2 (MEDIUM, test gap): no test follows findings past the 16th batch into `link-check`
- **Where**: `tests/scripts/test_repeat_links.py`, `test_the_groups_past_the_sixteenth_batch_are_not_checked`. It stops after `link-plan`. Lane A.
- **Proof**: I changed `unchecked = list(plan["over_cap"])` (`tachi-stage.py:3241`) to `[]`, and all 146 tests of the module still passed.
- **Impact**: the code is right today (2,000 NEW findings in 400 groups gave 640 linked, 0 with no link, 1,360 not checked). With that
  regression the line would count the 1,360 as "have no link", an answer that nobody gave (S-1; the edge case "More groups than 16 batches hold").
- **Fix**: carry that test on through the replies, `link-check` and `link-apply`, and assert `unchecked` and the split line.

### CR-3 (LOW, contract question): the check doesn't compare the split line's numbers
- **Where**: `scripts/check-threat-model.py:797`. Lane B.
- **Input**: `forms` with one link, and its line edited to "Of the 9 NEW findings, 7 may repeat a carried finding and 9 have no link."
- **What happens**: no link event. A `checked.json` whose `new` is 40 on a report with 9 also passes.
- **Why LOW**: `link-apply` writes the line and verifies it, so only a later edit gets here. Contract §8 names "the block" alone, so the code
  conforms. The threat report copies the wrong line, though.
- **Fix, if the architect agrees**: compare both parts,
  `(line, block) == tp.render_links(findings, new, checked["links"], len(checked["unchecked"]))`, and word §8 to match.

### CR-4 (LOW): a second `link-plan` under one plan ID keeps the first one's replies
- **Where**: `scripts/tachi-stage.py:3203-3208` (`link_plan`). Lane A.
- **Input A**: plan, reply, check. Then change the threat texts, keep the IDs, and run `link-plan` again. No agent replies.
- **What happens**: `link-check` exits 0 with the two old links and `link-apply` writes them, although nobody judged the new texts.
- **Input B**: a `.retry.json` left by the first pass. A batch with no valid reply then gets no retry: exit 1 at once instead of 3.
- **Why LOW**: the command plans once in a fresh directory. The spec's edge table does name a second run of the step on one report, which is
  input B. `reassess-plan` guards the same case by refusing (`tachi-stage.py:2911`). Refusing here would remove good links through `--none`.
- **Fix**: `link_plan` removes the declared files in `links/returns/` and `links/checked.json` before it writes `plan.json`.

### CR-5 (LOW): an `OSError` under `links/` ends in a traceback
- **Where**: `scripts/tachi-stage.py:3101` (`os.makedirs`), `:3204` and `:3208` (writes in `link_plan`), the write of `checked.json` in
  `link_check`, and `:3321` (the put-back). Lane A.
- **Input**: `--out` or `links/` without write permission. **What happens**: `PermissionError` leaves `main`, and Python exits 1 with a traceback.
- **Why LOW**: the command routes any other exit to `--none`, and the traceback holds paths and no finding text. The other subcommands of this
  script do the same (`run_entry(defect=False)`). `link-apply`'s own first write is already wrapped.
- **Fix**: at least wrap the put-back, whose failure must say that `threats.md` was not restored. The rest can stay with the script's convention.

### CR-6 (LOW): a hand-edited links row can still fail the threat report
- **Where**: `scripts/tachi_parts.py:4830` (`links_block`), read at `scripts/assemble-report.py:1204`. Lane A.
- **Input**: a row of the block whose component cell holds U+202E.
- **What happens**: `assemble-report.py report` exits 4 ("the staged report holds the character U+202E"). Contract §9 says that neither writer can
  fail because of the block. `{{score:S-1}}`, `<!--` and `## 9.` in the same cell are harmless.
- **Why LOW**: `link-plan` refuses such a component, so only an edit between Steps 2.7a and 2.9 gets here.
- **Fix**: in `links_block`, read a block for which `forbidden_character` finds something as none. One condition and one test case.

### CR-7 (LOW): a report that can't take links still costs a full wave of agents
- **Where**: `scripts/tachi-stage.py`, `link_plan`. Lane A.
- **Input**: a `threats.md` with CRLF line ends, or a Section 8 without its Total row.
- **What happens**: `link-plan` prints `planned` with its dispatches (up to 16), and `link-check` exits 0. Only then do `link-apply` and
  `--none` exit 2. The file is untouched and the check would report `links:not-proposed`, so nothing is wrong except the cost.
- **Fix**: on a baseline run with a NEW finding, have `link_plan` try `tp.with_links` with the failure line and exit 2 on its `ValueError`.

### CR-8 (LOW): `--none` leaves a damaged table under "Links were not proposed"
- **Where**: `scripts/tachi_parts.py:4851` (`without_links`), through `link-apply --none`. Lane A.
- **Input**: a linked report whose intro sentence was edited ("A link is a fact."), then `link-apply --none`.
- **What happens**: exit 0, the line says that links were not proposed, and the old table still stands below it.
- **Why LOW**: it needs a hand edit, and the exact-form matching is the contract's choice, because it protects every other byte.
- **Fix**: none needed in code. Say in §7 that a block that isn't in the exact form is left as it is.

## What was checked and holds

- **Bytes outside the links.** I damaged Section 8 at random 1,500 times and ran `link-apply` with and without `--none` on each (3,000 calls):
  1,227 wrote and 1,773 refused. Each write gave back the old text without its links, each refusal left the bytes alone, and nothing raised.
- **Odd content.** Full runs passed with no final newline, a file that ends at `### Baseline Reference`, a Section 8 inside a threat's text, a
  zero-padded `AGP-01`, and components with a pipe, `#`, markup, `{{`, a newline or 16,000 characters. With a BOM the step sees no baseline and
  leaves the file alone. U+2028, U+0085, an empty component or one of 17,000 characters makes `link-plan` exit 2, and `--none` then writes the line.
  A lowercase ID is not a finding, so it is neither a source nor a target.
- **Counts.** x + y + z = n held in every run: linked, dropped, left out, past the cap and nothing to compare. `link-plan`, `link-apply` and the
  check all count NEW from `link_findings`, `AGP-` included.
- **Replies.** Lists, objects, booleans and numbers as IDs are dropped as `bad-id`. An array, `null`, a BOM or a 23-digit integer is retried.
- **Messages.** The refusals that I triggered in the three commands held no finding text or reply text.
- **Speed at 2,000 NEW findings.** Under 0.8 s for each command and for the check's link events, on 3.12 and on 3.9, in one group and in 400.
- **Regexes.** None is built from input.
- **Test strength.** 21 one-line mutations of the five scripts: 17 were caught. The four survivors:
  - `over_cap` left out of the unchecked: CR-2.
  - The order of `unchecked` in `checked.json`: harmless, because the check sorts it again.
  - Two details of `_link_places`: the blank line after the split line, and the search for `### Finding Lifecycle`. Each is worth one more row in
    `DAMAGED`.
- **Not run**: the gate lists (already running), and any live agent.

## Over-build verdict for the Economy Gate

**PASS.** Each new function serves a contract section, and the rules, the reader, the remover and the renderer exist once and are shared by their
callers. `report_cell` and `CATEGORY_TITLES` were moved from the joiner, not copied. No option, setting or schema key goes unused.
`links_prompt` is a one-line wrapper, and `link_findings` reads Section 7 twice. Both are cheap, and neither is worth a change.
**Safety carve-outs**: input validation is intact. Error handling has the one gap in CR-1, and closing it takes a few lines more, not fewer.

## Closure (at `16078dbd`)

Every reproduction was run again. **Verdict: APPROVED.** CR-1 to CR-8 are RESOLVED, and one new LOW is open.

| ID | Result |
|---|---|
| CR-1 | RESOLVED. The report 20 bytes under the cap: exit 1 with and without `--none`, bytes unchanged, `links:not-proposed`. A new file that can't be read back is now put back |
| CR-2 | RESOLVED. The same mutation (`over_cap` left out) now fails the test (1 of 168) |
| CR-3 | RESOLVED. An edited split line gives `links:mismatch`. `new: 40` in `checked.json` alone gives no event in the check, but `link-apply` now refuses it, and the line is compared with the report's own count |
| CR-4 | RESOLVED. A second `link-plan` leaves only its plan and input, and `link-check` asks for the batch again (exit 3) |
| CR-5 | RESOLVED. All three permission errors that I set up end in exit 1 under the step's banner, with no traceback. A failed put-back says so (lane A's test, read) |
| CR-6 | RESOLVED. The report assembles without the U+202E block, and the check gives `links:mismatch` |
| CR-7 | RESOLVED for both reported inputs: exit 2 before any dispatch. A Total row with no blank line under it still dispatches, and `link-apply` then refuses it with the file untouched. The joiner always writes that blank line, so it needs no fix |
| CR-8 | RESOLVED by the wording in §7. The damaged table stays, and the check gives `links:not-proposed` |

- **Lane A's silent case is caught.** A hand-added block with U+202E over zero checked links gives `links:mismatch`, through the heading check.
- **The removal in `link-plan`** takes only `checked.json` and declared reply names, doesn't follow a link, and refuses a linked `returns/`.
- **The Section 8 fuzz**, repeated with U+202E added (3,000 `link-apply` calls): 1,189 written, 1,811 refused, no byte lost, nothing raised.

**CR-9 (LOW, new, lane B, `check-threat-model.py:799`)**: the heading check runs only when there is no valid block. Damage a linked table by hand,
run the whole step again, and Section 8 holds two `### Possible Repeats` tables with no event, though §8 now calls that a mismatch. Fix: count the
headings in Section 8, and expect one with a block and none without. It needs a hand edit and a second run, so it can wait.

**CR-9 RESOLVED** at `4f892d5c`: my reproduction (two tables) now gives `links:mismatch`; clean runs, with and without a link, and a heading outside Section 8 give no event.

**T035 APPROVED** at `4c20a012`: the paragraph is the ruling word for word and fits the rules on warnings, notes and next steps. With no baseline or no NEW finding there is no line, so nothing is printed; a total failure prints its line alone (its warning repeats it), and no table means no fixed sentence. It asks for no finding row; Section 8 can hold component names and the "Updated in this run" reasons, never a threat cell. The pin failed on all 6 edits that I tried (a character, a dropped clause, removed, doubled, moved twice).
