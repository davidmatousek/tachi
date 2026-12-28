# Feature 511: architect checkpoint (T025)

**Reviewed:** `git diff fcac88e0 HEAD` at `fa667114`, against `contracts/links.md` sections 1 to 10, PD-1 to PD-14, the FRs, S-rulings and edge cases, and the ADR-050 and ADR-018 amendments. 2026-12-28.

**STATUS: APPROVED_WITH_CONCERNS.** HIGH 0, MEDIUM 1, LOW 5, INFO 1. No finding touches the measured text or an input's bytes, so TW-RESCORE doesn't fire. Fix AR-41 in T028. AR-42 to AR-46 are small enough to go in with it.

## What I ran

All in scratch copies. No source file changed, and the clone is clean.

| Trial | Result |
|---|---|
| The whole step on copies of #502's live runs R1, R2, R3 and R4 | R1: 130 NEW, 4 batches. R2: 126 and 4. R3: 127 and 4. R4: `no-baseline`. Every open finding is read. Removing the links gives the original bytes back. A second `link-apply` prints `unchanged` |
| The step, the check and the SARIF on fixture `forms`; the step and the report on `report` | Links reach all three outputs. The report differs only in the line, the block and the digest (and the copy's path in `source_file`) |
| The step skipped, a total failure, then `--none` | `links:not-proposed`, exit 5 |
| `threats.md` changed after `link-plan`; no Total row; CRLF line ends | The first is refused by `link-check` (exit 2). The other two pass it and are refused by `link-apply` (exit 2). The file isn't changed |
| Answers that are an integer, a list, `true`, an empty string, `S-010`, a trailing space, a non-ASCII digit | `bad-id`. Nothing crashes and nothing of the value is printed |
| A bidi character in an answer, a JSON array, fences or `DONE` in the file | The batch is invalid and is retried |
| 19 component names: pipe, `#`, backtick, tag, `{{`, a Section 8 heading, the Total row, an instruction, a trailing backslash, `ß`, non-breaking space, 400 characters | One valid link each, escaped, and the bytes round-trip |
| A row pointed at another component, a row cut short, `checked.json` missing or damaged | `links:mismatch` and exit 5 on `forms`, never 2 or 4 |
| Every file that the step writes, against the run grammar | All declared |
| The hashes of the agent and of the contract's first 2,587 bytes | Equal to `FROZEN.json` |

The R1 to R4 copies fail the provenance check with exit 4, because their records name the original directory. That has nothing to do with links. The exit codes above come from the fixture runs.

## Findings

### AR-41 (MEDIUM): a failed link step tells the user that the threat model failed, and sometimes to run it again
- **Place:** `scripts/tachi-stage.py`, every `StageError` that `link-plan`, `link-check` and `link-apply` raise, their shared readers included. Lane A.
- **What fails:** the command must print these errors, and the run then ends as success with warnings. The user reads `TACHI THREAT-MODEL FAILED`, the banner with which Step F ends a failed run. Three remedies also contradict Step 2.7a, item 6: `re-run the plan step` (no `plan.json` or `checked.json`), `re-run /tachi.threat-model` (no place in Section 8) and `check the disk and re-run`. FR-4 says that the step never fails a run. A user who follows the remedy pays for a second full run, and the session that reads it may leave the failure route.
- **See it:** after `link-plan` with no return file, `link-check --final` prints `TACHI THREAT-MODEL FAILED: no NEW finding got an answer about links`. `link-apply` then prints `TACHI THREAT-MODEL FAILED: the checked links is missing` and `Remedy: re-run the plan step`.
- **Precedent:** ADR-050 D4 gives a refused ID map no failure banner, because it isn't a failure.
- **Fix:** give the three subcommands a stage label of their own for the banner, such as `threat-model links`, so that it reads `TACHI THREAT-MODEL LINKS FAILED`, and one remedy for all: `the run goes on without links: run link-apply --none`. Keep `threat-model` for paths. The shortest way is to catch `StageError` in the three `_run_link_*` entries and raise it again with that label and remedy, with the code and reason unchanged. For `--none` itself the remedy is `the run goes on: go to Step 2.8`. Add one test over the refusals.

### AR-42 (LOW): the check doesn't look at the split line's numbers
- **Place:** `scripts/check-threat-model.py`, `link_events`. Lane B.
- **What fails:** `agrees` compares the table only (`render_links(...)[1]`). A line that says 1 linked, or `Of the 999 NEW findings`, above a correct table of 5 links, passes with exit 0 and no event. The threat report then copies the wrong line. ADR-050 D1 counts the line as part of the links block. The contract's "the block" can be read as the table alone, so this isn't a breach.
- **See it:** on a linked `forms` run, change a number in the line and run the check.
- **Fix:** compare the pair: `(line, block) == tp.render_links(findings, new, checked["links"], len(checked["unchecked"]))`. Add a test with an edited count. In contract §8, say "The split line or the block isn't the rendering of `checked.json`". This also covers the open half of the security review's SR-2.

### AR-43 (LOW): a table that isn't in the exact form can stay in Section 8 with no event
- **Place:** `scripts/check-threat-model.py`, `link_events`; `scripts/tachi_parts.py`, `without_links`. Lanes B and A.
- **What fails:** `links_block` reads a damaged table as none. When `checked.json` holds no link, "none" is also the right answer, so a foreign `### Possible Repeats` table raises nothing. For the same reason `link-apply --none` leaves a damaged table under a line that says links were not proposed. Only a hand edit causes either, and the report and the SARIF show nothing of it.
- **See it:** put a table with other wording before `### Baseline Reference` on a run with 0 links. The check gives exit 0.
- **Fix:** in `link_events`, also raise `links:mismatch` when `block` is `None` and Section 8 holds the line `### Possible Repeats`. Leave `without_links` as it is: matching the exact form only is PD-4.

### AR-44 (LOW): the README still sends the reader to compare by hand
- **Place:** `README.md` line 364 ("A new finding may repeat a carried one in other words, so read it against the carried findings"), and `.claude/skills/tachi-orchestration/SKILL.md` line 81 ("No finding of the current run is compared with a carried one"). Lane C.
- **What fails:** the first doesn't mention the links, and the second is now true of the orchestrator only.
- **Fix:** README, add: "Section 8 of `threats.md` lists the ones that tachi thinks may repeat a carried finding. These links are suggestions." The skill: "No finding of the current run is compared with a carried one here; `/tachi.threat-model` proposes links after the join (Step 2.7a)". Check #502's pins on that line first, and leave the skill's line if one holds it.

### AR-45 (LOW): `link-plan` accepts a plan ID that has no plan
- **Place:** `scripts/tachi-stage.py`, `_link_directory`. Lane A.
- **What fails:** a well-formed but wrong ID makes a new directory under `.tachi-build/threat-model/` and exits 0. The links are then written, but the check looks under the right ID and warns `links:mismatch` about correct links, and `close` lists undeclared paths.
- **See it:** `link-plan --plan 20260101T000000Z-aaaaaaaaaaaa` on any joined run.
- **Fix:** exit 1 when `<plan_id>/` isn't there, before anything is made. The tests' `LinkRun` helper then has to make it.

### AR-46 (LOW): `link-plan` leaves an earlier attempt's returns and `checked.json` in place
- **Place:** `scripts/tachi-stage.py`, `link_plan`. Lane A.
- **What fails:** if the step is run again on one plan, an old return stands in for an agent that fails the second time, so its batch isn't retried. If `threats.md` changed in between, those answers were given about other text. The rules still hold for each link, and the digest stops an old `checked.json`. A normal run plans once.
- **Fix:** `link-plan` removes `checked.json` and the files in `returns/` that the grammar names, before it writes `plan.json`. Accepting it is also fine: then say in contract §5 that a second `link-plan` keeps earlier returns.

### AR-47 (INFO): one more candidate than in the measurement
A live R1 input offers 86 carried findings, and the measured one 85. The extra one is `AGP-1`, which `protocol.md` announced. L1's blind reading covers a link to it. No action.

## Rulings on the nine points

1. **`link-apply`'s `state`: accepted.** It follows from section 5. `--none` prints `written`, or `unchanged` when its line is already there.
2. **`over_cap` as a count, and `plan.json` in all four states: accepted.** Section 5 asks for counts in print, section 4 for the IDs in the file. `link-check --final` on `nothing-to-compare` needs `plan.json`.
3. **The exits: accepted,** with one precision: `link-apply` on a changed report exits 1, by its comparison. The command is right: every table in Step 2.7a sends "anything else" to item 6, which runs `--none` and goes to Step 2.8 whatever that exits. No route reaches Step F, and a test pins it. The wording of the errors is AR-41.
4. **The warning in Step 1 instead of a halt: accepted.** S-9 requires it. Step 2.7a then ends in the total-failure line and the warning.
5. **The two additions: accepted.** "Open none of the inputs" carries out FR-2 and SC-6. The roster sentence repeats rule 3's exception where it applies. Neither is part of the measured text. The contract needs no change.
6. **The digest source: accepted.** The line, a newline and the block, with an empty string for no block, separate every state. A report without a line keeps its digest.
7. **The cut `links:unchecked` detail: accepted as the contract has it.** It takes about 225 IDs to reach the cut. The count, the first IDs and "weren't checked" remain.
8. **The architecture pages: they match the code.** I compared the tech stack, the system design entry with its diagram, its mirror and the index with the scripts. The mirror differs only in its placeholder. The pages need no change for AR-41 to AR-46.
9. **True: the live inputs have the measured form, and TW-RESCORE doesn't fire.** `baseline_rows` reads 77 of the shipped sample's 86 open findings (8 sit in split tables, and `AGP-1` has no table row). The step never reads that file. It reads the run's own joined report, which has one table a section: 86 of 86 on R1, 216 of 216 on R2. All 85 measured carried findings are in R1's live inputs with the same component, category and text, character for character. The serialization is the same too. The harness had added the 8 split rows itself.

## ADR amendments

ADR-050 (D1, D3, D4, D6 to D8, D12, D15, Known limitations) and ADR-018 say what the code does. **Accepted.** I agree with SR-1's wording fix to D6 ("What code decides"): code bounds what reaches an output, while instructions alone bound what the agent reads.

## Not covered

No agent ran, so how the session copies a reply, dispatches and waits is for L1. I didn't run the gate lists. I read the tests for coverage of the contract, not line by line.

## Closure

At `16078dbd` (`git diff fa667114 HEAD`), 2026-12-28. **STATUS: APPROVED.** AR-41 to AR-46 are RESOLVED, each by trying it. One new LOW, wording only.

| ID | State | What I saw |
|---|---|---|
| AR-41 | RESOLVED | `TACHI THREAT-MODEL LINKS FAILED` with the one remedy on every refusal I caused. With `--none` the remedy is `go to Step 2.8` |
| AR-42 | RESOLVED | An edited linked count or NEW count gives `links:mismatch`, exit 5 |
| AR-43 | RESOLVED | A foreign table beside 0 links gives `links:mismatch`. A damaged table under `--none` stays, with `links:not-proposed`, as contract section 7 now says |
| AR-44 | RESOLVED | The README and the skill read as proposed |
| AR-45 | RESOLVED | A plan ID with no directory is exit 1, and nothing is made |
| AR-46 | RESOLVED | A second `link-plan` empties `returns/` and removes `checked.json`. The next `link-check` asks for the batches again (exit 3) |

- **SR-2, `link-apply`'s part:** a link that breaks a rule is refused with exit 1, and `threats.md` keeps its bytes.
- **Input bytes: unchanged.** The inputs for R1, R2 and R3 are byte for byte those of `fa667114`. The agent file, the spike's records and the contract's first 2,587 bytes are unchanged too. TW-RESCORE doesn't fire.
- **Step 2.7a: unchanged and still right.** All four tables send "anything else" to item 6, so `link-plan` 1 and 2 and `link-apply` 1 go to `--none` and then to Step 2.8. None goes to Step F. CRLF line ends are now refused before any agent is dispatched.
- **Texts:** contract sections 5, 7 and 8, `cli.md`, ADR-050 and the code agree, except for AR-48.
- **Tests:** `test_repeat_links.py` 168 passed. The link tests of `test_threat_model_checks.py` and `test_contract_text_374.py`: 36 passed. The gate lists weren't run here.

**AR-48 (LOW, ADR-050 D4 and contract section 5; doesn't block):** neither names every new meaning of exit 1. ADR-050's `link-apply` item leaves out a report that the links would push over the size cap, which the contract and `cli.md` have. No text says that a file system error is exit 1 for all three. Fix: add both to the ADR's list and the second to section 5.
