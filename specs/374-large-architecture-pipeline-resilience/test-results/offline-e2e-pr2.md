# Offline end-to-end run, PR 2 (T124, W4′)

**Date:** 2026-12-19. **Tip under test:** `d7a4ee2a`, a plain merge of origin/main `38398ae` into W3′'s tip `19251a07`, checked out detached with nothing overlaid. **Lane:** E2E (tester). **Interpreters:** Python 3.12.11 and 3.9.6 (the floor; `/usr/bin/python3`). Python 3.11 is not installed here, so 3.12 stands in for PR 1's 3.11. **Model:** none. Every agent was synthetic. **Where it ran:** a shared scratch clone of the tip, with `scripts/install.sh --source <clone>` into an empty adopter root. Every script ran as `python3 scripts/<name> ...` from a project root that holds only a copy of the installed `scripts/` and `schemas/`. The worktree and `/Users/david/Projects/tachi` were not run in, and gained nothing from this lane but this record (section 10).

## Result: PASS. No defect found in shipped code; 8 observations (section 9)

| Item | Verdict | What shows it |
|---|---|---|
| SC-2, chain-script byte identity | **PASS** | Chain-cap fixture: 136 candidates, 120 consolidated, 5 surfaced, 100 compact rows, 15 not listed, each equal to the oracle. `chains.json` and `attack-chains.md` are byte-identical in two roots and on both interpreters. The forms run writes the same bytes twice (section 2) |
| SC-6, `threats.sarif` | **PASS** | Regroup pair: 9 findings present in runs 1 and 2, 0 lost their key; run 3 re-runs run 2 with equal keys; no two results share a key in any run or in the 408-finding base; three distinct tool names. v4.48.4's committed file shares 0 keys with the new one, so the instrument sees a change (section 5) |
| FR-K5.2, inline equals standalone | **PASS** | 17 of 17 inline Mermaid sources equal their standalone file's, and every fence is longer than any backtick run inside it (section 3) |
| FR-K5.3, carried trees unchanged | **PASS** | 8 carried-forward trees equal the baseline's files byte for byte; the other 9 equal the plan's. A carried tree retyped after the plan is refused with exit 4 |
| FR-K5.5, tree count | **PASS** | Section 5 holds one tree for each of the 17 open Critical and High findings, none for RESOLVED. A missing tree and an extra Medium tree are each refused with exit 4 |
| FR-K5.7, manifest and assembler | **PASS** | Every tree file is in the merged manifest, and every entry has a file. A stray file is refused with exit 4. A helper's own `threat-report.md` is overwritten, and the assembler's stamp is on the result |
| FR-N4.5 and N4.6, provenance and completeness | **PASS** | Four provenance scenarios equal their oracles (forms, truncated-and-redispatched, two reissue runs). Nine negative cases are refused or warned as the contract says (section 4) |
| US-2 #2, #3 | **PASS** | A missing record, a record whose chain file is absent, and a record whose count disagrees with the file are each rewritten as `skipped (...)`: the check exits 5, warns, and `close` counts the event |
| US-2 #4 | **PASS** | `report-data.typ` from this tip is byte-identical to v4.48.4's on 7 pre-fix inputs, 3 of them with a chain file and no record |
| D-3's second path (AR-T6) | **PASS** | A check's exit 4, and the assembler's exit 4, each driven through `fail`: all four canonical files hold their pre-image bytes, the failed outputs sit in `failed/`, both stage records say `failed` |
| PM-T3, skipped record on the Scope page | **PASS** | Section 6 of the report prints `The attack chain outcome is: skipped (...)`, and `extract-report-data.py` writes `#let chain-outcome = "skipped (...)"` with `has-attack-chains = false` |
| v1.6, S1P-A28's dropped keys | **PASS** | 7 named keys listed with counts; 10 more keys that no contract names are also gone (section 7) |

Not claimed here: FR-K4.1b's live half and US-2 #1 (`[MANUAL-ONLY]`), US-2 #6's PDF rendering (no Typst here; the data file is checked), SC-3 and the live runs. T127's re-merge changed no path outside records, so the conditional re-run does not apply.

**Checks run:** 145 on Python 3.12.11 and 145 on Python 3.9.6, none failed on either (the 3.9 suite ran alone; see O7). Of the 166 canonical output files compared (threats.md, attack-chains.md, threat-report.md, threats.sarif, `chains.json`, the manifest, the 17 trees, in 8 roots, plus the joiner's file and 5 SARIF files), all 166 are byte-identical across the two interpreters. 9 deliberate defects, each caught by the check that guards it, show that the checks can fail (section 8).

## 1. What was run

- **The clone and the install.** `git clone --shared` of the worktree, `checkout --detach d7a4ee2a`, then `install.sh --source <clone>` into an empty root. It reported `v4.48.5-258-gd7a4ee2a` and 50 items copied. The installed `scripts/` holds the 16 scripts of the stage: `tachi-stage.py`, `attack-chains.py`, `check-threat-model.py`, `assemble-report.py`, `join-threats-md.py`, `generate-threats-sarif.py`, the two renderers and the shared modules.
- **The order of the command.** Each pass follows `/tachi.threat-model`. Step 1.5 `plan --stage threat-model` (an empty `{out}`), then the orchestrator's work: the fixture's forms run (14 dispatch records, briefs, the ID map, the inventory, `threats.md`, the baseline), Phase 3.5 `attack-chains.py plan`, a synthetic narrative file, `render`; Phase 5 `plan --stage trees`, parts, `reconcile`, `assemble-report.py trees`, `plan --stage report` with the trees plan's ID and digest, parts, `reconcile`. Then the command: Step 2.7 `architecture-source` and `id-mark`, Step 2.8 `attack-chains.py check` and `check-threat-model.py`, Step 2.9 `assemble-report.py report`, Step 2.10 `generate-threats-sarif.py` and `close`.
- **The synthetic agents** use no model. The narrative writer fills the slots of each surfaced chain. The tree agent writes each batch's part from the fixture's decisions (carried or regenerated, with similarity) and copies the fixture's tree files to the planned paths. The report agent takes the fixture's part for each section by name, and writes a chain fragment of its own for the batch that the live planner adds. Every part passed `reconcile`. The fixture's own plans were not reused: both stage plans were made live, so the planner's batches and the digests are the shipped code's.
- **The joiner** (section 2) is driven separately, from the fixture's `threats.md`: a manifest and 24 parts are built from its tables and run through `plan --stage threats-md`, `reconcile` and `join-threats-md.py`.
- **The checks** read the written files with readers of their own (a table parser, a Mermaid fence parser, a SARIF key reader). The shipped code supplies only `canonical_finding_id` and `parse_reference_set`.
- **Wall time** is the sum of the script calls, not of the synthetic agents. One whole pass is 15 calls and takes 1.7 s on 3.12 and 1.9 s on 3.9. All 251 timed calls of the run take 67.4 s on 3.12 (`extract-report-data.py` is 36.5 s of that, because it renders PNGs) and 57.0 s on 3.9 (26.1 s). No other call took more than 0.8 s.

## 2. SC-2: byte identity, and the chain script

| Run | Plan | Render | Check | Result |
|---|---|---|---|---|
| forms, root `m1` and root `m2` | 0 | 0 | 0 | 3 chains written, 5 candidates, 3 surfaced. Every output file is byte-identical in the two roots (23 files: the four canonical files, `chains.json`, the manifest and the 17 trees) |
| chain-cap, roots `cap1`, `cap2` | 0 | 0 | 0 | 136 candidates, 120 consolidated, 5 surfaced (CHAIN-002 passed over for its shared terminal impact). `attack-chains.md` has 5 full chains, 100 compact rows equal to the oracle's in rank order, and the line `**Consolidated chains not listed**: 15`. The frontmatter counts and the record `chains written (120); candidates 136; surfaced 5` equal the oracle's. The file is 13,831 bytes. The check passes the S-3(g) accounting |
| the forms run with its flows removed | 0 | 0 | | `0 chains passed filter (no candidate links); candidates 0`, and no chain file |
| the forms run with no inventory | 1 | 0 | | `skipped (inventory missing)`. The planner's exit 1 is one the orchestrator ignores (R-24) |

- **Both interpreters** write the same bytes for `chains.json` and `attack-chains.md` (166 of 166 files, above).
- **The joiner.** 24 parts, `reconcile` exit 0, `join-threats-md.py` exit 0. All 26 tables of the source file are in the joined file with the same headers and cells, once IDs are read in canonical form and `&gt;` as `>`. The shipped reader gives the same 42 open findings, statuses and levels from both files. The joined file has the stamp, and none of Phase 3.5's record, the populator's block or the two body lines. Two differences are by design (observation O5): the joiner escapes `>` in a cell, and it writes the template's notes in place of the fixture's own overview sentence.

## 3. FR-K5.2, K5.3, K5.5 and K5.7: trees and the assembler

The live trees plan gives 2 batches of 9 and 8 over the 17 Critical and High findings, in S-2 order. `reconcile` exits 0 and `assemble-report.py trees` exits 0 with `carried 8, rendered 17, units 17`. The resulting `attack-trees/` directory is byte-identical to the fixture's committed post-assembly directory, the manifest included.

| Rule | Check on the good run | Negative case | Exit | Message names |
|---|---|---|--:|---|
| K5.2 | 17 inline sources equal their files; each fence is longer than any backtick run in its source | none needed: the assembly copies the files | | |
| K5.3 | 8 carried files equal the baseline's bytes; 9 others equal the plan's | AG-1's carried tree retyped after the plan | 4 | `FR-K5.3: the carried tree of AG-1 differs from its baseline file` |
| K5.5 | the 17 IDs of Section 7's Critical and High rows equal the file names and the manifest; none is RESOLVED | I-5's tree and entry removed before the report plan | 4 | `FR-K5.5: ... no tree for I-5` |
| K5.5 | | a tree and an entry for T-2 (Medium) | 4 | `... a tree for T-2 that is no Critical or High finding` |
| K5.7 | every file is in the manifest and every entry has a file; `attack_tree_count` is 17 | `s-9-attack-tree.md` in the directory, not in the manifest | 4 | `FR-K5.7: attack-trees/ holds s-9-attack-tree.md, which the manifest does not list` |
| K5.7 | | the manifest edited after the report plan pinned it | 2 | `the input tree_manifest changed (or vanished) since plan` |
| K5.7 | | a helper's `threat-report.md` before assembly | 0 | the file is overwritten; the assembler's `tachi-provenance` stamp is on it |

The report stage's counts on the good run are `units 81, rendered 81, narrative_fallbacks 1, truncations 1`: the two fragments that the fixture wrong on purpose. The report plan has 9 batches: the fixture's 8, and an `attack_chains` batch that the live planner adds for `chains written`.

## 4. FR-N4.5 and FR-N4.6: the provenance check

The check runs on a materialized scenario, after the run-level plan, as Step 2.8 runs it (`--baseline` where the scenario has a baseline, `--no-baseline` where not). Each scenario's counts, batch counts, exit code and warning codes equal its `expected-outcomes.json`.

| Scenario | Exit | Counts that the stage record carries |
|---|--:|---|
| forms (every provenance form) | 0 | 42 open: 33 carried, 8 recorded, 4 renumbered, 3 folded, 1 by Phase 3.6's rule; 14 dispatched, 14 done |
| truncation (stateless; cut short, split and repeated) | 0 | 24 dispatched, 14 planned, 20 done, 10 retried, 4 split, 0 exhausted; 41 recorded, 16 renumbered |
| reissue-mark | 5 | `id:reissued`: S-5, T-4, I-5 (at or below the baseline's mark) |
| reissue-no-mark | 5 | `id:reissued`: S-6 (the mark seeded from live IDs and Section 4c, PM-T7) |

The truncation row is FR-N4.6's case of an agent that is truncated and then re-dispatched in a stateless run. The forms row has the carried, renumbered, folded and pattern findings.

| Negative case (one edit of the forms run) | Exit | Code |
|---|--:|---|
| no records at all (an empty record set) | 4 | `no-records` |
| a planned agent with no record (`dsp-003`) | 4 | `completeness`: `no planned record for tachi-repudiation` |
| a finding with two entries (S-5 under `dsp-001` and `dsp-003`) | 4 | `provenance`, S-5 |
| an orphan finding (S-5 removed from the ID map) | 4 | `provenance`: `a finding does not have exactly one provenance entry`, S-5 |
| an extra key in a brief | 4 | `envelope`: `brief does not have exactly the contract's keys` |
| a record whose prompt differs from the brief's | 4 | `envelope`: `prompt is not the fixed line with the brief's path` |
| the last repeat of the truncation lineage set to unrecovered | 4 | `completeness`: `a lineage ended unrecovered` (the run fails, D-3) |
| an unrecovered coverage-gap dispatch, of no lineage | 5 | warning `coverage-gap:unrecovered:agent_failed` only |
| Section 6's Critical count one too high | 5 | warning `section6:mismatch` |

`close` after the reissue check exits 5 and writes `success-with-warnings` with `id:reissued` among its warnings, and the stage record carries the check's counts (the run-level record also warns `handoff-missing:attack-chains` there, because that one case ran no chain check).

## 5. SC-6: SARIF identity for `threats.sarif`

The matching key is the rule ID, tachi's own `primaryLocationLineHash` and the repo-relative URI (the file carries no `automationDetails`, so the upload category is the workflow's). The regroup pair has three runs, each the next one's baseline, with correlation regrouping carried findings in run 2.

| Check | Result |
|---|---|
| Findings present in run 1 and run 2 that lost their key | 9 present in both, 0 lost |
| Run 3 re-runs run 2 | 10 keys equal, sets equal |
| No two results share a key | 9 keys for 9 results, 10 for 10, 10 for 10; 408 for 408 on the base set (0.2 s) |
| A second generation, in another directory | byte-identical, in all three runs |
| The three tool names differ | `Tachi`, `tachi-risk-scorer`, `tachi-control-analyzer` |
| The instrument can see a change | v4.48.4's committed `threats.sarif` holds 326 results for the base set (correlated peers are folded into `relatedLocations`) and this generator writes 408, one for each finding. 0 of the 326 old keys remain: the one-time re-key of the release notes. The gated subset gives 33 and 42, 0 shared |
| Results against Section 7 | one result for each open finding (42 on the forms run), none for a RESOLVED one, one architecture URI on every result |

## 6. US-2 #2 to #4, PM-T3 and D-3's second path

**Three records that disagree, driven through the whole command order.** Each edit is made after Phase 3.5 and before Step 2.8. In each, `attack-chains.py check` exits 5 and warns, the run goes on, `assemble-report.py report` exits 0, and `close` exits 5 with `success-with-warnings` and the event in `warnings`. Section 6 of the report prints the outcome line and no chain; the data file for the PDF holds the same text.

| Edit | The record after the check | `attack-chains.md` |
|---|---|---|
| the outcome block removed from `threats.md` (US-2 #2) | `skipped (no outcome recorded)` | renamed `attack-chains.inconsistent.md` |
| the chain file deleted, record says `chains written (3)` (US-2 #3) | `skipped (attack-chains.md missing)` | none |
| record says `chains written (2); surfaced 2`, file has 3 chains (US-2 #3) | `skipped (full chains 3 expected 2)` | renamed `attack-chains.inconsistent.md` |

- **The report.** Section 6 reads `No cross-layer attack chains are reported. The attack chain outcome is: skipped (...).` with the same text as the record, for all three.
- **PM-T3, the Scope page.** `extract-report-data.py`, run on a copy of each directory, writes `#let chain-outcome = "skipped (...)"` equal to the record, and `#let has-attack-chains = false`. Typst isn't run; the page prints this variable (`main.typ`).
- **US-2 #4.** `report-data.typ` from v4.48.4's `extract-report-data.py` and from this tip's, each run on a fresh copy at one path, is byte-identical on 7 pre-fix inputs: the fixture baseline (1,129,136 bytes), the five example reports (`maestro-reference`, `agentic-app`, `mobile-banking-app`, `predictive-ml-app`, `consumer-agent-app`), and this pass's output with its outcome record taken out and its chain file kept. None has a `chain-outcome` line. The `maestro-reference`, `agentic-app` and stripped inputs have a chain file, so the file-presence rule is what they show.
- **D-3's second path (AR-T6).** Two runs, each with an earlier run's four canonical files in `{out}` before Step 1.5 planned (so the plan copies four pre-images).
  - **A: the provenance check exits 4** (the dispatch records removed). The command's Step F runs `fail --stage threat-model --reason check-failed`: exit 0. The four canonical files hold their pre-image digests again. `threats.md` and `attack-chains.md`, which this run had written, are in the plan's `failed/` directory. The stage record is `failed` with the check's message and remedy. The printed error is `TACHI THREAT-MODEL FAILED: ...`, `Remedy: ...`, `Kept for diagnosis: ...` (O3).
  - **B: `assemble-report.py report` exits 4** (FR-K5.5: a tree missing from the manifest). Step F runs `fail --stage report` and then `fail --stage threat-model`, both exit 0. The same four digests are restored, the report stage's record and the run's are both `failed`, and `threat-report.md` holds the earlier run's bytes, since this run's assembler refused to write one.

## 7. v1.6: `threats.sarif` against v4.48.x, and S1P-A28's dropped keys

**How it was compared.** v4.48.4's own generator can't be the instrument: it reads only the heading `## 3. STRIDE Threat Tables`, where the template (at v4.48.4 too) says `## 3. STRIDE Tables`. With that one heading renamed in a copy, it exits 1 on 2 of the 10 inputs, gives 0 results on 6, and reads only 2 (agentic-app, 85 results; predictive-ml-app, 8 of 49) (O1). So the comparison is between the committed v4.48.x `threats.sarif` files and this generator's output on the same `threats.md`: the fixture base (326 results in the old file, 408 now) and gated subset (33, 42), and the five example reports (110, 49, 19, 31 and 85 in the old files; 110, 37, 19, 31 and 86 now; two counts differ, predictive-ml-app and agentic-app, whose committed SARIF this generator didn't write). The old files hold 653 results. This generator wrote 794 results from 10 inputs, and its `properties` hold only `tags`, `maestro-layer`, `severity`, `baselineState`, `affected_assets`, `baseline-run-id` (on a baseline run) and the three correlation keys (on group members). That is S1P-A28's set, with nothing else.

| Property key | In the old files | In the new output | Named by S1P-A28 |
|---|--:|--:|---|
| `likelihood` | 140 | 0 | yes |
| `impact` | 140 | 0 | yes |
| `owasp_id` | 85 | 0 | yes |
| `maestro-pattern` | 47 | 0 | yes |
| `pattern_category` | 10 | 0 | yes |
| `asi07_emission` | 1 | 0 | yes |
| `feature` | 1 | 0 | yes |
| `id`, `category`, `component`, `risk_level` | 80 each | 0 | no |
| `owasp_references`, `source_attribution` | 9 each | 0 | no |
| `atlas_references`, `attack_references` | 4 each | 0 | no |
| `agentic-pattern` | 5 | 0 | no |
| `cwe_references` | 1 | 0 | no |
| `tags`, `maestro-layer`, `baselineState` | 573 each | all results | kept |
| `severity` | 85 | all results | kept |
| `affected_assets` | 444 | all results | kept |

The old generator, where it could read a file (agentic-app 85 results, predictive-ml-app 8), wrote the 7 named keys with these counts: `likelihood` 93, `impact` 93, `owasp_id` 89, `maestro-pattern` 39, and 1 each of `asi07_emission`, `feature` and `pattern_category`. The 10 unnamed keys come from the older hand-built example files only. T135's item 1 can say "every key that no contract names" and list the 7.

## 8. Deliberate defects: the checks can fail

Each is a one-line change to the data that a check reads, and the check goes red on it while it is green on the good data.

| # | Defect | Check that catches it |
|--:|---|---|
| 1 | one inline Mermaid source with `TD` changed to `LR` | K5.2's equality |
| 2 | a source holding three backticks under a three-backtick fence | K5.2's fence rule |
| 3 | a Critical or High finding with no tree | K5.5's set equality |
| 4 | a tree for a finding that is not Critical or High | K5.5's set equality |
| 5 | a tree file the manifest doesn't list | K5.7's listing check |
| 6 | a carried tree whose bytes differ from the baseline's | K5.3's byte compare |
| 7 | one byte changed in `chains.json` | SC-2's digest compare |
| 8 | two present findings with one matching key | SC-6's uniqueness |
| 9 | a stray `likelihood` property | the S1P-A28 key set |

Section 3's and section 4's negative cases are the shipped code's checks failing as they should: 5 refusals by the assembler (K5.3, K5.5 twice, K5.7, and section 6's run B), 1 pin refusal (exit 2), and 9 provenance cases.

## 9. Observations (none is a defect in shipped code)

| # | Observation | Where it matters |
|---|---|---|
| O1 | v4.48.4's `generate-threats-sarif.py` reads only `## 3. STRIDE Threat Tables`, and the template (at v4.48.4 too) says `## 3. STRIDE Tables`. On a template-form file it raises `Could not locate Section 3 / Section 5 boundaries`. Pre-existing, and the PR 2 generator replaces it | Section 7 compares committed files, not that script's output |
| O2 | S1P-A28 names 7 dropped keys. The old example files also carry 10 more keys that no contract names (`id`, `category`, `component`, `risk_level`, `owasp_references`, `source_attribution`, `atlas_references`, `attack_references`, `agentic-pattern`, `cwe_references`), and the new output has none of them | T135 item 1 can say "every key that no contract names" and list the 7, so the notes agree with the code |
| O3 | The run-level `fail` prints three lines (`TACHI THREAT-MODEL FAILED`, `Remedy`, `Kept for diagnosis`), because a check failure has no batch or agent to name. The command's Step F and ADR-050 D4 call it a four-line error | Wording only; "three or four lines" would be exact |
| O4 | The fixture's committed trees plan has batches of 12 and 5, and its report plan has 8 batches with no chain batch. The live planner gives 9 and 8, and 9 batches (the extra one is `attack_chains`). The script uses the fixture's decisions and parts, not its plans, so nothing breaks | T103's note already says the planner settles these |
| O5 | The joiner writes the template's notes, and escapes `>` in a cell as `&gt;`. A fixture's own overview sentence and `client-portal -> edge-gateway` therefore read differently after a join, and the tables are otherwise equal | By design (D3's cell sink); a test that compares a joined file with a hand-built one has to allow for it |
| O6 | `attack-chains.py check` renames a chain file that it distrusts to `attack-chains.inconsistent.md`, and the run's `undeclared_paths` stays empty | The file is kept for diagnosis, under no canonical name |
| O7 | `extract-report-data.py` renders PNGs into its target directory (17 files on a run directory), as #365 records. It ran on copies only. Once, when the 3.9 and 3.12 suites ran at the same time, one extractor call exited 1 (the first 3.9 run, `no_record`); it passed in a run alone, and the whole 3.9 suite passed in a sequential re-run | A headless-browser contention flake in the extractor's renderer; not reproduced alone, so not filed |
| O8 | `attack-chains.py plan` exits 1 for a missing inventory and prints `skipped (inventory missing)` through `render` | Exit 1 is one the orchestrator ignores (R-24); no action |

## 10. What this lane touched

- **Written:** this file only, in the integration worktree. Everything else is under `/private/tmp/claude-501/s/886942988840/scratchpad/`: the clone `clones/e2e`, the adopter roots `clones/e2e-adopters/` (a1 holds the install; `py312/` and `py39/` hold each run's roots; `old448/` holds the v4.48.4 scripts from `git archive v4.48.4 scripts`), and the driver `e2e-driver/`. The driver is not tracked.
- **Not run in:** the worktree and `/Users/david/Projects/tachi`. `git status` of the scratch clone and of the main checkout is clean. The worktree shows `.security/scan-log.jsonl`, `.security/vulnerabilities.jsonl`, `security-scan.md`, `.security/reports/d7a4ee2aa322.sarif` and `test-results/ci-pr2.md`; those belong to other lanes (this lane ran only `--help` there, which writes nothing).
- **Fixtures** are the committed synthetic ones. No private transcript content is in this record.
