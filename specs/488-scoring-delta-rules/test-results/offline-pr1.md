# T031: offline end-to-end for PR 1

**Result: SC-1, SC-2, SC-3 and SC-9 meet their targets offline; SC-10 is reported below. The full suites pass, with coverage at 98.19%.**

Code under test: commit `5c219799` (code `eb0d0657`), in a scratch clone. "main" is `83b1cf2d` (v4.48.7) in a second clone.

## How it was measured

- The shipped entries ran as commands: `tachi-stage.py plan`, fixed judgments written as part files, `tachi-stage.py reconcile`, `render-risk-scores.py`.
- No model ran. **Every judgment is made up**, so these numbers show what the code does, not how often a real run does it.
- Fixtures: 17 scorer runs from the committed scenarios (the three regroup runs included), and four runs over the large fixture and its gated subset (each with its baseline, and each without one).
- Where a scenario holds no judgments of its own (the large fixture and the subset), each finding got one for its own category. A peer's judgment therefore differs from its primary's.

## Full suites

| Suite | Passed | Failed | Skipped | Against `prestate.md` |
|---|---|---|---|---|
| F-374 list and new modules, 3.11 | 11,451 | 0 | 1 | No new failure, no new skip (10,883 before; three modules added) |
| F-374 list and new modules, 3.9 | 11,421 | 0 | 1 | No new failure, no new skip (10,853 before) |
| Gated list | 878 | 0 | 1 | Unchanged |

**Coverage** (`coverage-f374.ini`): **98.19%** (9,881 statements, 179 missed), against the 80% gate.

The skips are the two named in `prestate.md`. Each run ran every collected test, sharded, on scratch clones of the same commit.

## SC-1: a fresh CVSS score is its vector's (target 0 differ)

Each rendered score, in `risk-scores.md` and in the SARIF, was compared with the fixture generator's own CVSS 3.1 code, and each vector with the judgment supplied.

| Input | Fresh rows checked | Differ |
|---|---|---|
| Fixture runs, first render (526: 516 assessed, 10 copied) | 526 | 0 |
| Sweep, no asset tags: 9 fresh runs, 2,472 of the 2,592 possible vectors | 3,672 | 0 |
| The same sweep with all six asset tags; the modifier moved 2,665 rows | 3,672 | 0 |

With a tag, the comparison is the vector's score after the asset modifier. Without one, it is the vector's score itself.

Unit test: `test_488_a_fresh_score_is_its_vectors_and_only_one_more_than_one_point_from_the_default_is_flagged`.

## SC-2: no score from another category (target 0)

The committed `mermaid-agentic-app` threat model has **no correlation groups**, so as shipped it can't show the fault. Groups were added to a copy, one for each component with several findings (4 groups). The shipped `agentic-app` model has 6 real groups.

| Input | Findings | Units to the scorer (main / PR 1) | Same-category copies (PR 1) | Took another category's score (main / PR 1) |
|---|---|---|---|---|
| `mermaid-agentic-app`, as shipped | 19 | 19 / 19 | 0 | 0 / 0 |
| `mermaid-agentic-app`, 4 added groups, all NEW | 19 | 5 / 18 | 1 (AG-3 from AG-2) | 13 / **0** |
| The same, 10 findings UPDATED | 19 | 5 / 18 | 1 | 13 / **0** |
| `agentic-app`, shipped groups | 81 | 74 / 81 | 0 | 7 / **0** |

`web-app` and `microservices` have empty group tables: no copy on either side.

Carried copies that can be identified are flagged `borrowed-primary` and counted. This showed on the upgrade runs, for example 61 rows on the large fixture's baseline run.

Unit tests: `test_peers_the_planner_leaves_a_same_category_peer_out_and_the_renderer_copies_the_primary`, `test_fallback_a_cross_category_peer_in_an_unnamed_group_is_scored_on_its_own`, `test_oi_mi_and_llm_are_one_category_and_a_primary_listed_after_its_peer_still_serves_it`, `test_regroup_a_group_across_categories_copies_nothing_and_flags_no_divergence`.

## SC-3: the `ascii-web-api` gateway (target at least 4.0, with a reason)

All three gateway findings, on the same judgments under both versions:

| Auth barriers / boundaries | Gateway, main | Gateway, PR 1 | External User | Auth Service, User Database |
|---|---|---|---|---|
| 0 / 0 | 2.0 | **5.0** | 9.5 both | 2.0 both |
| 1 / 0, 1 / 1, 2 / 1, 3 / 2 | 1.0 | **4.0** | 8.0 both | 1.0 both |

Printed for each gateway finding:

> **Trust**: Raised to Semi-Trusted: receives "Login credentials (username, password)" from External User (Untrusted)

No component without outside input moved.

Unit tests: `test_488_a_fresh_finding_that_takes_outside_data_is_scored_from_semi_trusted_and_says_why`, `test_the_raise_on_each_shipped_example_is_the_prds_and_every_flow_endpoint_is_known`.

## SC-9: carried scores (target 0 unflagged, 0 moved on a second run)

A "score" here is CVSS, exploitability, scalability, reachability, composite or band. Stored values were read from the baseline file by the measuring script's own table reader.

**First render over a baseline**

| Baseline | Runs | Carried rows | Fields changed with a flag | Changed without a flag |
|---|---|---|---|---|
| Committed, legacy form | 15 | 581 | 146 | **0** |
| Committed, v4.48.5 to v4.48.7 renderer form | 2 | 14 | 22 | **0** |
| Committed, marker form | 2 | 18 | 0 | **0** |
| Written by main's renderer, statuses as they are | 21 | 994 | 58 | **0** |
| Written by main's renderer, every open finding UNCHANGED | 21 | 1,139 | 105 | **0** |

Rounding-only normalizations, counted apart: **8 findings**, all composite, all in the committed legacy baselines (`seeded-error` 3, `ties` 5). Five held their band and are in Section 6's "Normalized" count. Three moved band and carry `corrected:severity_band:rounding`.

**Second render over PR 1's own output**, with the same architecture file in both run folders (where the scenario has one):

| Output rendered over | Statuses | Carried rows | Scores moved |
|---|---|---|---|
| PR 1's first render | as they are | 994 | **0** |
| PR 1's first render | all UNCHANGED (290 cells rewritten) | 1,139 | **0** |
| PR 1's render over main's output | as they are | 994 | **0** |
| PR 1's render over main's output | all UNCHANGED | 1,139 | **0** |

Unit tests: `test_the_next_run_moves_no_score_that_this_one_rendered`, `test_488_the_first_run_corrects_each_value_once_with_its_cause_and_dates_it_by_the_rule`, `test_488_a_second_run_on_its_own_output_moves_no_score_and_flags_no_correction`.

## SC-10: band changes, main's rules to PR 1's (no target)

**What is compared.** For each fixture run, main and PR 1 each render the same threat model, the same baseline and the same judgments. The table counts findings whose final band differs between the two files. A count is per finding per run, so a finding that appears in two runs counts twice.

| Category | With a baseline: rows | up | down | Without a baseline: rows | up | down | All: rows | up | down |
|---|---|---|---|---|---|---|---|---|---|
| Spoofing | 77 | 0 | 1 | 46 | 0 | 0 | 123 | 0 | 1 |
| Tampering | 99 | 1 | 0 | 50 | 0 | 0 | 149 | 1 | 0 |
| Repudiation | 52 | 0 | 1 | 35 | 0 | 0 | 87 | 0 | 1 |
| Information disclosure | 71 | 0 | 0 | 50 | 4 | 0 | 121 | 4 | 0 |
| Denial of service | 64 | 1 | 1 | 41 | 1 | 0 | 105 | 2 | 1 |
| Privilege escalation | 59 | 1 | 0 | 37 | 6 | 0 | 96 | 7 | 0 |
| Agentic | 108 | 1 | 1 | 73 | 10 | 0 | 181 | 11 | 1 |
| LLM | 159 | 1 | 0 | 118 | 9 | 1 | 277 | 10 | 1 |
| **Total** | **689** | **5** | **4** | **450** | **30** | **1** | **1,139** | **35** | **5** |

Steps: Low to Medium 25, Medium to High 8, Low to High 2, High to Medium 3, Medium to Low 2.

Causes:

- **Peers scored on their own judgment: 34 up, 1 down.** The direction and size come from the made-up judgments. Release notes shouldn't quote them as a rate.
- **Score bounds removed: 1 up, 4 down.** Three of the downs are carried rows with deliberately wrong values in `seeded-error`.
- **Trust raise: no band moved**, although 17 reachability values changed.

**On upgrade** (main writes the report, then PR 1 runs over it, statuses as they are; compared with main's report): 7 up and 4 down of 1,139. Carried rows keep their stored scores, so only NEW and UPDATED peers are scored again.

| Category | up | down |
|---|---|---|
| Spoofing | 0 | 1 |
| Tampering | 1 | 0 |
| Repudiation | 0 | 1 |
| Information disclosure | 1 | 0 |
| Denial of service | 1 | 1 |
| Privilege escalation | 1 | 0 |
| Agentic | 1 | 1 |
| LLM | 2 | 0 |

## After T039 (`36489ea5`)

**Result: the offline rows still meet their targets. No SC-10 number moved, so the table above stands.**

The same scripts ran on a clone of `36489ea5`, with fixtures regenerated by its generator, against the same main. The full suites on this commit aren't recorded here; the table above is `5c219799`'s.

**Identical to the first pass:** all 9,112 finding rows of 168 fixture renders, cell by cell (values, flags, vector, source and review date), and every stage-record count. That covers:

- SC-1: 0 differ, both sweeps included;
- SC-2 and SC-3: the same numbers and the same reason line;
- SC-9: 0 unflagged, 8 rounding-only, and 0 carried scores moved on second runs in both status forms;
- SC-10: all three comparisons, by category.

**Changed:**

- The "Far from category default" summary line now says "before any asset-tag elevation" (24 renders).
- Two committed renderer-form baselines changed their text. Their rows render the same.

**New SC-9 cases**

| Case | What ran | Result |
|---|---|---|
| (a) A baseline written by `5c219799`, read by `36489ea5` | 21 fixture runs, both status forms; 994 and 1,139 carried rows; then one more run on the output | **0 moved**, with or without a flag, on both runs |
| (b) A component moves to another zone, and its architecture line changes | Four moves on the gated subset, over a baseline with stored counts; 42 carried rows checked on each | All 42 rows have the expected reachability, stored zone and level. **0 unflagged** changes. The next run moves nothing |
| (c) A borrowed score whose primary is RESOLVED | The legacy upgrade scenario (1 borrowed row) and the gated subset's baseline (6 borrowed rows, 4 primaries resolved); resolved on the first run, or on the second | Exit 0 on that run and the next. The borrowed flags stay (1 and 6), and no score moves. `5c219799` fails the same second run on its RESOLVED-ID check |

Case (b), by move:

| Move | Reachability of the moved component's rows | `trust-or-flows-differ` flags |
|---|---|---|
| Trusted to Untrusted (`planner-agent`) | 2.5 to 10.0 | 5 (2 of them on a neighbour the move raises) |
| Trusted to Semi-Trusted (`vector-store-a`) | 2.5 to 6.0 | 4 |
| Semi-Trusted to Trusted (`auth-broker`) | 6.0 to 2.5 | 3 |
| Trusted to another Trusted zone (`intake-agent`) | 2.5, unchanged; the new zone is stored | 0 |

A baseline row with no stored counts still keeps its reachability when its component moves, flagged `rule-not-applied`, as the contract's section 6 says.

**On `ec3f06ae`,** the last code commit, all 9,112 finding rows and every count are the same again, and the moved-zone and RESOLVED-primary cases give the same results.
