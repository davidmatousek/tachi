# Checkpoint P1: PR 1 against its contract (T036)

**Date:** 2026-12-22. **Reviewer:** architect. **Subject:** `5c219799` (code `eb0d0657`), the diff against `main`, read against `contracts/pr1-scoring.md`.

**Result:** the scoring rules match the contract, with one gap: a component that moves to another trust zone keeps its old level (P1-8). Four things must be fixed before the merge: P1-1, P1-2, P1-3 and P1-8.

**Revised the same day**, after the security review (`security-pr1.md`). The first version's fix for P1-1 (`autojunk` on) was not enough and is withdrawn. P1-8 is new: the first version missed it. P1-2 now takes in SEC-8's quoting.

## Findings

All are confirmed: each was reproduced on a scratch clone, or its lines are quoted.

| ID | Severity | Where | What goes wrong | Smallest fix | When |
|---|---|---|---|---|---|
| P1-1 | MEDIUM | `scripts/tachi_scoring_rules.py:1378`; contract §5 | **The line comparison can hang, and can miss a component that moved.** Cost: a listing with repeated lines took 31 s at 4,000 lines, and the limit is 20,000 (SEC-1). Miss: when `- Ledger` moves from the end of a Trusted list to just below the next heading, `## Untrusted zone`, the comparison reports only the heading as changed, so `Ledger` isn't named | Replace it with `_changed_lines` (ruling 6) | Before the merge |
| P1-2 | MEDIUM | `scripts/render-risk-scores.py:1777`; contract §4a | The printed `--rescore` command names the output folder where the command takes the input folder. After a run with `--output-dir`, that folder has no `threats.md`, so the command stops. The line's full stop also touches the last ID: pasted as printed, `AG-1.` is refused with exit 2. Folder names aren't quoted (SEC-8) | Name the input folder, add `--output-dir` when the two differ, quote the folders, and put the command in backticks (ruling 7) | Before the merge |
| P1-3 | MEDIUM | `scripts/render-risk-scores.py:1414` and its copies | Every report says that the scorer runs "at temperature 0". tachi sets no temperature | Drop the claim (ruling 1) | Before the merge |
| P1-4 | LOW | `scripts/render-risk-scores.py:976`, `:1181-1182`; contract §6, §8 | A renderer-form baseline row that has lost a barrier count is kept and flagged `rule-not-applied`, as it should be. But the run writes the missing count as `0`, so the next run drops the flag and moves the score: 4.5 became 6.0 as `corrected:reachability:arithmetic`. Only a damaged or edited file gets there | Carry `None`, and write no row for a count that is `None` (code below) | Same push, or a follow-up |
| P1-5 | LOW | `scripts/tachi_scoring_rules.py:721-729`; contract §1 | An edited baseline with two `borrowed-primary` rows for one finding gives that finding two flags of one kind and field, and the summary counts it twice: `2 carried findings (T-1, T-1)` | Keep the first (code below) | Same push, or a follow-up |
| P1-6 | LOW | `templates/tachi/output-schemas/risk-scores.md:375`; contract §1 | The contract says that the legend explains `input:reachability:out-of-range`. The legend doesn't mention it | Add the sentence below | Same push, or a follow-up |
| P1-7 | LOW | `.claude/skills/tachi-risk-scoring/references/output-formatting.md:121` | It says that every UNCHANGED peer's line reads "keeps its own score". For a peer in another category the renderer writes "keeps its own category" | Add the clause below | Same push, or a follow-up |
| P1-8 | MEDIUM | `scripts/render-risk-scores.py:990`; contract §6 | **A carried finding keeps the old zone's level when its component moves to another zone.** The level is looked up by the stored zone's name, and that zone still exists. A component moved from a Trusted zone to an Untrusted one, on a changed line that names it, kept reachability 2.5 with no flag, and the summary counted it among those whose "level and flows didn't change". FR-5.3 says that a level that differs is recomputed. It happens with and without a marker | Take the component's own zone in this run when it left the stored one (ruling 6) | Before the merge |

## Section by section

| § | Matches? | Notes |
|---|---|---|
| 0 Interfaces | Yes | Every name, signature and field order is as listed |
| 1 Flags, derived causes, CVSS table | Yes, except P1-5 and P1-6 | The table's order was checked against an independent version on 120,000 random rows: same value, flag, step and second flag each time, and a second pass moved nothing. A fresh, unbounded base sets the category-default flag, and a copied peer doesn't get it |
| 2 Rules marker | Yes | Written just before the stamp. The last marker line decides, and a higher number counts as current |
| 3 Trust resolver | Yes | 400,000 random labels gave the same level, words and rule as an independent version of the nine steps. `trust-zones.md` 2c states the same steps |
| 4 Entry points | Yes | The raise applies to fresh rows, to copied peers through their primary, and to carried rows through §6, always from the level before the raise |
| 4a Summary lines | Text and sums match; P1-2 amends one line | The Corrections line added up, and equalled the stage record, in every random run below |
| 5 Architecture facts | Yes | The code does what the contract says, and P1-1 amends the contract. The three pins and their caps are right |
| 6 Carried rows | Yes, except P1-4; P1-8 amends it | The table's order was checked against an independent version on 120,000 random cases |
| 7 Peer router | Yes | The category test is in the one router that the planner and the renderer both call, with the same `rescore` set. `borrowed_from`'s caller makes the same test through the same prefix map. A SARIF-only peer uses its reference's text, or stops the plan |
| 8 Borrowed scores | Yes, except P1-5 | Inferred only without a current marker, and read back afterwards |
| 9 Review dates | Yes | The band under the baseline's tags is computed with the new rules, so all four cases go to the right clock |
| 10 `--rescore` | Yes | Validation, limits, note, clock and flag are as written |
| 11 Variance record | Tool present | The guide is T040's |
| 12 Tests | Yes | The modules exist and are wired into both jobs. Local runs at this commit: 11,451 passed on 3.11, 11,421 on 3.9, 878 in the gated list, 0 failed |

**Second-run check.** 2,077 random pairs of runs were rendered: old and current baselines, bounded and wrong scores, tags added and removed, changed labels, flows, architecture copies and groups. Each had one flag per kind and field. Each second run, over the first run's own output, kept every value and raised no `corrected` or `retagged` flag.

**ADRs, schema, agent text and adapter.** ADR-018's and ADR-050's amendments, `schemas/risk-scoring.yaml`, the agent, the command and the adapter state the rules as the code applies them. The exceptions are P1-3, P1-6 and P1-7.

## Rulings on the points for W2's reviewers

1. **"Temperature 0": drop it.** It's false, and it is in every user's report. The edits were tried on a scratch clone: 1,763 tests passed in the seven affected modules, and regenerating the fixture changed nothing further. **No `expected-outcomes.json` and no reference check line moves**, because `output-formatting.md` has no check line.
   - In these five files, replace `are produced by an LLM at temperature 0, and can differ` with `are produced by an LLM, and can differ`:
     - `scripts/render-risk-scores.py:1414`
     - `templates/tachi/output-schemas/risk-scores.md:327`
     - `tests/scripts/generate_large_arch_fixture.py:3688`
     - `tests/scripts/fixtures/large_arch/rules-upgrade/renderer-form/baseline/risk-scores.md:268`
     - `tests/scripts/fixtures/large_arch/tagged/renderer-form/baseline/risk-scores.md:938`
   - In `.claude/skills/tachi-risk-scoring/references/output-formatting.md:177`, replace `Temperature 0 for the agent's assessments, which can still differ between runs (` with `The agent's assessments, which can differ between runs (`.
   - In `adapters/claude-code/agents/risk-scorer.md:1041`, replace `Temperature 0 setting, and the observed range between runs` with `The observed range between runs`.
   - Leave the shipped examples and `fixtures/exec_arch`: they are records of old runs, and #364 regenerates the examples.
2. **"1 findings": keep.** Older summary lines already read this way (`%d findings carry integrity flags`), and it misleads nobody. No contract change.
3. **`<out>` and `<dir>` are placeholders for the real folders,** because the user is meant to run the command. But `<out>` must be the folder that the command reads, which is the input folder (P1-2).
4. **ADR-018 needs no `paths:` entry.** An entry is there to rerun a test when its input changes, and no test reads this file. T029 asks for entries only for inputs. `gates.md` already records it.
5. **The `tachi_parsers.py` change is within the §7 ruling.** It adds one reader helper and one key, `reference_details`, returned only with `with_details=True`. The default return is unchanged, and the controls stage still refuses a member that has no result of its own.

6. **The line comparison (P1-1, P1-8, SEC-1): a third option, neither `autojunk` nor a multiset.**
   - **`autojunk` on is still quadratic.** SEC-1 is right. With unique lines and every other one edited, it took 1.0 s at 5,000 lines, 3.6 s at 10,000 and 14 s at 20,000.
   - **A multiset can carry a wrong level.** When a component's line moves under another zone's heading, both copies hold the same lines. The state would be `unchanged`, so the old level stays with no flag. PR 2 would see no changed line either.
   - **The choice, `_changed_lines`:** a line that stands once in each copy is an anchor when no other such line changed sides with it. Between anchors, equal lines are matched from the top and from the bottom, and every other line is changed. It needs no import.
     - *Speed:* seven bad inputs of 20,000 lines, SEC-1's among them, took 0.05 s or less each.
     - *Never fewer:* on 150,000 random pairs, removing the reported lines from both copies left the same text, and each pair of unique lines that changed sides was reported whole.
     - *Ordinary edits:* on nine architecture files, edited and inserted lines gave the same counts as `difflib`, within 0.1 line on average.
   - **The cost is on moves.** A moved line is reported with every line it passed, because the text can't say whether a component moved or its heading did. PR 1 is unaffected: a level is recomputed only when the level, the zone or the flows differ. In PR 2, a long move makes more candidates, within FR-15's cap. T046 should know this.
   - **Naming the component isn't enough (P1-8).** The renderer must also look up the component's new zone. It compares the component's §2 zone in the two `threats.md` files, which it already reads.
   - **A limit that stays:** when only a heading is edited or added, no changed line names the component, and a line comparison can't tell. PR 1 then keeps the level and counts the row on the "Kept after architecture change" line. `--rescore` is the way out. PR 2's FR-13 also compares the levels themselves.
7. **The printed command (P1-2 with SEC-8).** Folder names go through `shlex.quote`, inside the backticks. A plain name prints as it is, and `run x --rescore E-9` prints as `'run x --rescore E-9'`. **A backtick or a newline can't reach the line:** the planner refuses either in the input, output or baseline path with exit 2, before anything is written. All nine cases were tried, so no extra check is needed.
8. **Name matching (SEC-6): two bounds in this push, the rest a follow-up.** Names over 200 characters are ignored, and the set of named components is built once per run: both are one-line changes in code that P1-1 and P1-8 touch anyway. What is left grows with names times changed lines: 1,000 names over 40,000 changed lines took 7 s, and 10,000 took 41 s. That needs a crafted `threats.md`, so it can wait.

**Other findings of the security review:** SEC-7's one-flag-per-row half is P1-5. SEC-2 (one line) is in the diff below, because it is on the line that P1-2 changes. SEC-3, SEC-4 and SEC-5 stand as that record has them.

## Exact text for the fixes

**Code.** The diff at the end covers P1-1, P1-2, P1-4, P1-5, P1-8, SEC-2 and SEC-6's two bounds. P1-3's edits are in ruling 1.

**Contract §5.** Replace the comparison bullet with:

> - The comparison is `_changed_lines` (it replaces `difflib`, L-3; amended at P1). A line that stands once in each copy is an anchor when no other such line changed sides with it. Between two anchors, lines that are equal from the top, then from the bottom, are unchanged. Every other line is changed. So a moved line is reported with each line it passed, and never fewer lines are reported than changed. The cost is near-linear.

In the name bullet, replace `A name of 2 characters or fewer is ignored.` with `A name of 2 characters or fewer, or of more than 200, is ignored.`

**`data-model.md:27`.** Replace `` `difflib` with `autojunk=False` `` with `` anchored on the lines that stand once in each copy, so a moved line counts with the lines it passed (contract §5) ``.

**`plan.md:268`.** Replace `` uses `difflib.SequenceMatcher(None, baseline_lines, current_lines, autojunk=False)` over lines (L-3) `` with `` compares the lines by contract §5's anchor rule (L-3, amended at P1) ``. **`plan.md:361`.** Replace `` uses `autojunk=False`, `` with `` follows PR 1 contract §5's anchor rule, ``.

**Contract §6.** `rule_change_corrections` gains a last keyword, `moved_to: Optional[str] = None`, and `Corrections` a last field, `zone: Optional[str] = None` (the zone to use and store). Then:
- Add after the `run_level` bullet:

  > - `moved_to` is the component's own §2 zone in this run, when its own zone in the baseline's §2 was `row.zone` and is now another one. Otherwise it is `None`. When it is set, `run_level` is the resolution of its label. A row that is recomputed then uses and stores that zone, keywords included.

- In the table's fourth row, replace `` or `flows_differ` `` with `` , `flows_differ`, or `moved_to` is set ``.
- In the **R** bullet, replace `The stored zone gives the keywords (P-3).` with `The stored zone gives the keywords (P-3), or `moved_to` when the row was recomputed with it.`

**ADR-050 D9.** After "Levels are compared as used, so a component raised in both runs doesn't differ.", add: "A component that moved to another trust zone counts as differing, and takes that zone."

**Contract §4a.** The line ends:

> ``To score the carried ones again: `/tachi.risk-score <in> [--output-dir <out>] --baseline <dir> --rescore <IDs>`.``

Add under "Details": "`<in>` is the folder of the input `threats.md`, and `--output-dir <out>` is printed only when the output folder is another one. The three folders are quoted with `shlex.quote`. The backticks are part of the line: the planner refuses a path that holds a backtick or a control character, so none can end it early. `<component>` is printed with its whitespace collapsed."

**`.claude/commands/tachi.risk-score.md`, step 7.** Add two bullets before "Strip":

> - Stop unless the list holds only letters, digits, hyphens and commas: print `--rescore takes finding IDs separated by commas, such as S-1,AG-2`, and run nothing.
> - Quotes around a folder name in `$ARGUMENTS`, as the printed `--rescore` command has them, aren't part of the name.

**Tests to add or move:**
- §5: the moved line above is reported with the heading and names `Ledger`; 20,000 unique lines with every other one edited, compared in under 5 s.
- §6: a component that moves from a Trusted to an Untrusted zone, with and without a marker, is recomputed, stores the new zone, and moves nothing on the next run; one that moves with no changed line naming it is kept.
- §6 and §8: a row that lost a count keeps its flag on the second run; two `borrowed-primary` rows give one flag.
- §4a: a separate output folder, and a folder name with a space. The two tests that pin the old ending (`test_render_risk_scores.py:5641` and `:5649`) move with it.

**P1-6.** Add at the end of the template's "Retired flags" paragraph:

> `input:reachability:out-of-range` is found only in files from v4.48.5 to v4.48.7: the findings it checked now carry `unchecked:reachability:rule-not-applied`.

**P1-7.** Replace `An UNCHANGED peer's line says that it keeps its own score,` with `An UNCHANGED peer's line says that it keeps its own score (its own category, when its primary is in another one),`.

**Checked on a scratch clone.** With the diff applied, 1,633 of 1,635 tests in the six affected modules passed. The two that failed pin P1-2's old line. Another 1,586 random pairs of runs passed the second-run check, and P1-8's case gave 10.0 on the first run and moved nothing on the second.

**Live rows.** P1-8 can move a carried score only when a component's zone differs between the baseline's `threats.md` and this run's. Repeat T031's offline rows after the push. L1 to L4 needn't be repeated unless L2's record shows such a zone.

**STATUS: CHANGES_REQUESTED.** P1-1, P1-2, P1-3 and P1-8 go into T039, with the security review's own must-fix items. P1-4 and P1-5 come with the diff. P1-6 and P1-7 are a sentence each and fit the same push. No new architect review is needed if this text is applied as written.

## The diff

It was applied as written in T039's commit, so it isn't repeated here.

## Second addendum (2026-12-22, after `36489ea5`)

This rules on the findings that `review-pr1.md` raised against P1-8's rule ("After T039").

| Finding | Ruling | Why |
|---|---|---|
| CR-14, a component in two zones | **Fixed** | My rule compared only the first zone that lists the component, so the order of the rows could move a score. Now a component has moved only when the baseline listed it in the stored zone and this run lists it, but not there. Row order no longer matters |
| CR-15, a move that one run misses | **Follow-up.** Stated as a limit in contract §6 | The run would have to remember a move that it didn't act on, which needs a stored field. Dropping the check against the baseline instead would let a zone that the scorer misnamed count as a move. `--rescore` puts it right |
| CR-16, a stored Untrusted in a zone whose label matches nothing | **Accepted.** Stated as a limit in contract §6 | Dropping the stored level would lower exposure from 9.0 to 5.5 on a label that nobody could read. Staying at Untrusted errs on the high side, and it is what W-6 does with an unmatched label. If a NEW finding on the component uses another level, the summary line names both |
| CR-17, a renamed zone | **Accepted as a move.** Stated in contract §6 | A fresh finding takes the new name's keywords, so the carried one should too. Otherwise one component has two scores, and the report names a zone that Section 2 no longer has. The change is flagged. Under a current marker it also needs a changed line that names the component |
| CR-18, a zone name over 120 characters | **Follow-up** | It needs a very odd `threats.md` |
| CR-19, the untested guard | **Fixed** | One test case, with and without a marker |

**Names.** The move rule and the two zone lookups beside it now compare by `name_key`, as contract §4 says. Before, a zone name that differed only in its spaces wasn't found, and a carried row then took the component's first zone.

**Also stated in §6:** a component that is now listed in a second zone as well keeps the stored zone's level.

**Checked on a scratch clone:**
- The eight affected modules: 2,868 passed on 3.11 and on 3.9, 0 failed.
- The new test has six Section 2 tables, each with and without a marker. Removing either half of the rule fails it.
- 2,447 random pairs of runs with components in one or two zones, reordered rows, and 1,603 real moves. No row changed zone while its stored zone still listed the component. No second run moved a value or a zone, or raised a `corrected` or `retagged` flag.

**STATUS: APPROVED_WITH_CONCERNS** for Checkpoint P1, once this change is in the branch as tested. The concerns are the limits above, which contract §6 states, and the follow-ups CR-15 and CR-18. This replaces the CHANGES_REQUESTED above: P1-1, P1-2, P1-3 and P1-8 are closed, and no further architect review is needed before the merge.
