# Code review of PR 1's diff (T037)

**Subject:** code at `eb0d0657`, records at `5c219799`. **Date:** 2026-12-22. **Reviewer:** code-reviewer.
**Scope:** `render-risk-scores.py`, `tachi-stage.py`, `tachi_scoring_rules.py`, `tachi_scoring.py`, `tachi_parts.py`, `tachi_parsers.py`, `tests/tools/score_variance.py`, and the new and changed tests.
**Method:** the real planner and renderer, driven over synthetic projects in a scratch clone. Every finding below is confirmed, by a run unless the row says "by reading".

## Findings

| ID | Severity | Where | What goes wrong | Smallest fix |
|---|---|---|---|---|
| CR-1 | HIGH | `scripts/render-risk-scores.py:1012`, with `scripts/sarif_common.py:1322` | **The stage fails for good when a borrowed score's primary is RESOLVED.** Baseline group `CG-1: T-1, S-2`, where S-2 holds T-1's score. This run lists T-1 in Section 4c and S-2 as UNCHANGED. The renderer exits 4: `S-2: the RESOLVED finding T-1 appears in properties.score-flags[0]`. The remedy it prints, "re-run the command", fails the same way. It happens on the first run after the upgrade, and on any later run that resolves the primary, because the flag is read back every time. The spec's edge case says that this peer is scored like any carried finding and that the flag keeps naming the old primary | Leave `score-flags` entries that start with `unchecked:cvss_base:borrowed-primary=` out of the RESOLVED scan. Tried in the clone: exit 0, and the flag still names T-1. Add a render test for both runs |
| CR-2 | MEDIUM | `scripts/render-risk-scores.py:1772` | **The printed `--rescore` command is wrong after `--output-dir`.** It names the output folder, but `/tachi.risk-score` takes the input folder. With `threats.md` in one folder and the outputs in another, planning from the printed folder ends with `cannot read .../threats.md`. By reading: neither path is quoted, so one with a space breaks the command, and the full stop after the last ID is copied with it | Print the folder of `run.threats_path`, and add `--output-dir <out>` when the two differ. Quote a path that holds a space |
| CR-3 | MEDIUM | `scripts/render-risk-scores.py:1427`; `templates/tachi/output-schemas/risk-scores.md:335` | **Section 6 contradicts itself on a first run.** It says "A first run with no baseline has nothing to correct, so its Score Flags table is empty", above a table that now lists the `category-default` flags. The test suite's own nine-finding first run shows two | "A first run with no baseline has nothing to correct, so its Score Flags table holds no `corrected` baseline value." Change the generator's copy and `test_fixture_374.py` with it |
| CR-4 | MEDIUM | `scripts/render-risk-scores.py:976` | **Missing barrier counts are stored as 0, and the next run changes the score.** For a renderer-form row whose two count rows are gone, run 1 keeps reachability 4.5 (`rule-not-applied`) but writes both counts as 0. Run 2, with nothing changed, moves it to 6.0, and the composite from 6.1 to 6.4, as `arithmetic`. Only an edited or damaged baseline has such a row | Keep `None` for both counts, and have `_inputs_rows` write no row for a null count. Tried with the first half alone: the score holds, but the cells read `None`, so both halves are needed |
| CR-5 | MEDIUM | `scripts/tachi_scoring_rules.py:1378` | **The architecture comparison can take minutes, well inside its 20,000-line cap.** Two copies of 3,000 lines, in which every component was renamed and the lines `Type`, `Trust zone` and `Auth` repeat, took 42 s. A periodic pair of 4,000 lines took 53 s. An ordinary edit is fast: one changed line in 12,000 took 1.7 s | The architect's call, because section 5 fixes both the matcher and the cap. A much lower line cap that gives `unknown` is the smallest change |
| CR-6 | LOW | `scripts/render-risk-scores.py:509` | **A comma in a component's name changes the entry-point raise, with no warning.** Section 2's Components cell is split at every comma, so `Planner (LLM, tools)` is in no zone. As the destination of an outside flow it isn't raised (2.5, not 5.5). As an External Entity in a Trusted zone, `Admin console (web, CLI)` counts as an Untrusted source and raises its destination (5.5, not 2.5). The split is older than this PR; its effect on scores is new. No shipped example has such a name | Match known Section 1 names in the cell before splitting, or warn when a listed member matches no component |
| CR-7 | LOW | `scripts/render-risk-scores.py:902` | **The category-default flag shows a value that it didn't test.** A tampering finding with base 4.3 that the `pii` tag lifts to 7.1 is flagged with Rendered 7.1, which is exactly the category's default. The summary line says that its CVSS score is more than 1.0 away | Say "before any asset-tag elevation" in the summary line and the template's legend |
| CR-8 | LOW | `scripts/render-risk-scores.py:616` | **A borrowed score can name the wrong primary.** When the baseline row of T-1, the true primary, is unreadable, the group `T-1, S-2, R-3` shrinks to `S-2, R-3`. R-3 is then flagged as borrowed from S-2, and S-2 isn't flagged | Take the groups over the baseline's own open IDs, and skip a group whose primary has no row |
| CR-9 | LOW | `.claude/commands/tachi.risk-score.md:173` | By reading: "a correlated peer takes its primary's assessment ... so neither goes to an agent" is false now for a peer in another category, or one whose primary is carried | Add "in its primary's scoring category, when this run assesses the primary" |
| CR-10 | LOW | `scripts/render-risk-scores.py:1405`, `:1411`; the template's 5.5 and 5.6 | By reading: 5.5 says that Trusted zones score 1.0 to 4.0, but a raised component scores 4.0 to 7.0, and the methodology never mentions the raise. 5.6 says "at temperature 0", which tachi doesn't set | One sentence on the raise in 5.5. Drop "at temperature 0" |
| CR-11 | LOW | `scripts/render-risk-scores.py:608` | A baseline `threats.md` with no Section 1 tables makes the renderer print `scope data not found in threats.md — scope page will show limited data`. That names neither the baseline nor anything that this stage makes | Skip the shared warning for this call, or add an Input Issues line that names the baseline |
| CR-12 | LOW | `scripts/tachi-stage.py:490`; `scripts/tachi_scoring_rules.py:1260` | By reading, code economy: `_pin` opens and caps a file by hand, although `tachi_parts.read_capped` is "the one capped reader" and also refuses links at open. `name_key` repeats `tachi_parts._folded` | Call `read_capped`. Keep one of the two name functions |
| CR-13 | LOW | `tests/scripts/test_render_risk_scores.py` | Rules that no test holds: see the next section | One case for each. The neighbour rule comes first |

## Tests that pass without the rule

I broke 21 rules one at a time and ran the six modules that cover them. Nine breaks were caught, and twelve were not. Eleven of the twelve were re-run against `test_fixture_374.py` and five more modules (the two neighbour breaks as one), and none of those was caught either.

| Rule removed, and no test failed | Behaviour today |
|---|---|
| Section 6's `named`: a changed line that names only a flow neighbour, in this run's flows or the baseline's | Right, checked by hand for both |
| A copied peer takes its primary's `raised_by` and reason lines | Right, checked by hand |
| The 4,096-character stop in the printed command | Right, checked by hand |
| Component names from the baseline's Section 1 join the comparison | Not checked by hand |
| A row's own zone stands in when its stored zone is gone from Section 2 | Not checked by hand |
| An error on an input stops `rule-change` on the derived values | Not checked by hand |
| A composite that is only rounding away from the old rule's value counts as equal to it | Not checked by hand |
| The label line on a recomputed carried row | Not checked by hand |
| Level differences group components by `name_key` | Not checked by hand |
| Data-flow cells are in the forbidden-character check | Not checked by hand |
| `raised_by` is cut to 200 characters (run against the first six modules only) | Not checked by hand |

## What held

- **SC-9:** 24 random projects of 25 carried findings, each scored twice, with mixed vectors, bounds, tags, levels, wrong stored values, markers and architecture copies. The second run moved no value and raised no `corrected` or `retagged` flag.
- **Odd baselines:** an empty, garbled or non-UTF-8 baseline `threats.md` never stopped a run.
- **Odd input:** no Components, Data Flows or Trust Zones table, names in differing case, and a duplicated component row all rendered, with the stated warnings.
- **`--rescore`:** a primary with same-category, cross-category and NEW peers, an SLA and disposition override, a legacy baseline, and malformed, unknown, repeated and zero-padded IDs all followed section 10.
- **SARIF-only peers:** a reference with no text, a second reference to the same ID, and malformed locations followed section 7. The planner refused a textless one before it wrote anything.
- **The removed bound** left no dead code in the scripts, and no stale text in the scorer's shipped references.
- **Suites on the same commit:** 11,451 passed on 3.11, 11,421 on 3.9 and 878 in the gated list, 0 failed.

## Before the merge, and after

- **Must fix before the merge:** CR-1, CR-2 and CR-3, and a test for CR-13's neighbour rule.
- **Worth fixing in the same push:** CR-4 and CR-9, which are small.
- **Needs the architect:** CR-5. It can be a follow-up issue if the cap stays.
- **Follow-up issues:** CR-6, CR-7, CR-8, CR-10, CR-11, CR-12 and the rest of CR-13.

**Counts:** 0 CRITICAL, 1 HIGH, 4 MEDIUM, 8 LOW.

**STATUS: CHANGES_REQUESTED**

## After T039 (`36489ea5`)

**Reviewed:** `git diff 5c219799 36489ea5`, in a fresh scratch clone. Each reproduction was run again.

| Item | State | What the re-run showed |
|---|---|---|
| CR-1 | Closed | Exit 0 on the first run after the upgrade and on the read-back run. The flag still names T-1 |
| CR-2, P1-2 | Closed | The command names the input folder, adds `--output-dir`, quotes a folder with a space, and stands in backticks |
| CR-3 | Closed | The sentence says "holds no `corrected` baseline value", and the template and fixtures match |
| CR-13, neighbour rule | Closed | Removing either run's neighbours now fails a test. So do the nine other breaks that I re-ran, of those listed above |
| SEC-1, P1-1 | Closed | The worst 20,000-line pairs took 0.35 s or less. The moved `- Ledger` line is reported and named |
| SEC-2 | Closed | A component name with newlines prints on one summary line |
| SEC-5 | Closed | A symlink, a FIFO and a file over the cap are not pinned, and nothing blocks |
| P1-3 | Closed | No shipped text says "temperature 0" outside the old examples |
| P1-8 | Closed for the reported case | A component that moved from a Trusted to an Untrusted zone scores 10.0, stores the new zone, and holds on the next run. CR-14 is a new fault in the same rule |

CR-4, CR-7, CR-9 and CR-10 are closed too. CR-6, CR-8, CR-11 and the `name_key` half of CR-12 are follow-ups by decision.

**The RESOLVED exemption** is as narrow as section 8 says for everything that the renderer writes: the scorer's file only, `score-flags` only, and the whole string with one valid ID. It would also pass that same string nested inside an entry, which the renderer never writes.

### New findings

| ID | Severity | Where | What goes wrong | Smallest fix |
|---|---|---|---|---|
| CR-14 | MEDIUM | `scripts/render-risk-scores.py:764` (`_moved_zone`) | **A component that Section 2 lists in two zones "moves" when the two rows change order.** `planner-agent` is in a Trusted and an Untrusted zone in both runs, and only the row order differs. Its carried reachability goes from 2.5 to 10.0, flagged `trust-rule`, on the first run after the upgrade. Under a current marker it takes a changed line that names the component, and it can go back to 2.5 the same way later. Only the first zone listed is compared. A shipped example, `free-text-microservice`, lists a component in two zones, although both are Untrusted | Return `None` when this run's row for the stored zone still lists the component. Tried in the clone: the score stays 2.5, and a real move still gives 10.0. Add that test |
| CR-15 | LOW | `scripts/render-risk-scores.py:767` | **A move that one run misses is never picked up.** If the state was `unknown`, or no changed line named the component, the run keeps the old zone. The next baseline already lists the new zone, so a later change that names the component keeps 2.5 as well, without a flag. The "Kept" line then says that its level didn't change. `--rescore` puts it right | The architect's call. At least say so in section 6's limits |
| CR-16 | LOW | `scripts/tachi_scoring_rules.py:1929` | **An Untrusted level follows a component into a zone whose label matches nothing.** A component that moves from an Untrusted zone to one labelled `Application tier` stays Untrusted at 9.0. A NEW finding on it, stated as Semi-Trusted, scores 5.5. The stored level was a statement about the old zone, not this one | Pass no stated level when `moved_to` is set. Needs a line in section 6 |
| CR-17 | LOW | `scripts/render-risk-scores.py:769` | **A renamed zone counts as a move.** `Internet Clients` renamed to `Outside Callers`, with the same label and components, takes 10.0 to 9.0, because the zone-name keywords go. The legend says that the component "is in another zone". P-3 used the stored name to avoid this | The architect's call: treat it as a rename when the stored zone's name is gone from this run |
| CR-18 | LOW | `scripts/render-risk-scores.py:769` | **A move to a zone whose name is over 120 characters breaks the next run.** Run 1 stores the name and scores 9.0. The reader refuses the name, so run 2 gives 5.0, as `arithmetic`. Only a very odd `threats.md` has such a name | Don't move to a zone whose name the reader would refuse |
| CR-19 | LOW | `tests/scripts/test_render_risk_scores.py` | No test holds the guard that the stored zone must be the baseline's own zone: removing it fails nothing in the three modules I ran | One case with a stored zone that the baseline doesn't give the component |

### What held

- **`_changed_lines`:** on 200,000 random pairs, removing the reported lines left the same text on both sides, and both lines of every pair of unique lines that swapped places were reported.
- **Second runs:** 24 random projects without moves and 27 with random moves, components missing from Section 2 and lost counts, of 25 findings each. No second run moved a value or a zone, or raised a `corrected` or `retagged` flag. These projects list each component in one zone, so they don't reach CR-14.
- **Null counts:** none reached the markdown or the SARIF. The row's reachability rationale falls back to the fixed sentence, flagged `narrative-fallback`, because its count slots can't be filled.
- **Other cases:** a component absent from either run's Section 2, a stored zone that isn't the baseline's, and an unknown architecture state all keep the stored zone. A row without counts, legacy rows included, never moves. By reading, a copied peer takes its primary's zone, and the move rule doesn't touch it.
- **Suites at this commit:** 11,493 passed on 3.11, 11,463 on 3.9 and 878 in the gated list, 0 failed.

**Must fix before the merge:** CR-14, a small guard and one test. CR-15 to CR-19 can be follow-up issues.

**New counts:** 0 CRITICAL, 0 HIGH, 1 MEDIUM, 5 LOW.

**STATUS: CHANGES_REQUESTED** for CR-14 alone. With that guard and its test in, no further code review is needed.
