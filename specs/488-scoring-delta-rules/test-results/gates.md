# Gates and trip-wires (Feature 488)

One row per gate or trip-wire, recorded when it is evaluated.

| Gate | Task | Date | Outcome | Evidence |
|---|---|---|---|---|
| TW-0 | T005a | 2026-12-22 | Fired (8.6 days against 7.5). The maintainer kept full scope: no V1, no V2; V3 stays the build-time valve | tasks.md; `v2-cut-set.md` is the record of what V2 would have cut |
| TW-ADR, PR 1 | T005 | 2026-12-22 | **Passed.** ADR-018's and ADR-050's PR 1 amendments and F-374's contract amendment are Accepted. The maintainer confirmed M-1 on 2026-12-21 | T003, T004 |
| Contract gaps, PR 1 | T003, T004 | 2026-12-22 | **Settled before W1.** Writing the amendments showed 17 open items in `contracts/pr1-scoring.md`. The architect ruled on each and wrote the rulings, with every signature, into the contract | The contract's "W0 rulings" and section 0 |
| L0 before any rubric text | T002 | 2026-12-22 | **Passed.** Two runs on v4.48.7, recorded before any rubric text existed on any branch | `live-L0-control.md` |
| G-0, W1 integrated | T030 | 2026-12-22 | **Passed.** W1's lanes went in as one commit, `eb0d0657`, pushed once. CI is green on every job at the first attempt | Totals below |
| TW-CI | T030 | 2026-12-22 | Not fired: no red push | CI runs 51192681464, 51192681471, 51192681458, 51192682271 and 51192681456 |

## G-0 totals at `eb0d0657`

| Suite | Local scratch clone (macOS) | CI |
|---|---|---|
| F-374 list, 3.11 | 11,451 passed, 0 failed, 1 skipped; coverage 98.19% | 11,447 passed, 5 skipped; coverage 98.19% |
| F-374 list, 3.9 | 11,421 passed, 0 failed, 1 skipped | 11,417 passed, 5 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped | macOS: 878 passed, 1 skipped. Ubuntu: 874 passed, 5 skipped |
| `test_sarif_identity.py` on macOS | in the F-374 list | 735 passed |
| Parser coverage ratchet | 86.0% (floor 44.9%) | passed |

- **Against the pre-state** (`prestate.md`): no new failure and no new skip. The F-374 list gained three modules. CI's four extra skips need a case-insensitive volume; they skip on `main` too, and the macOS job runs them.
- **Local runs were sharded.** Each run compared the tests it ran with pytest's own collected count, and they were equal.

## Deviations in this session

- **Two modules had no lane.** `test_sarif_identity.py` and `test_runtime_floor_374.py` were given to lane T, because FR-8's `flows-missing` warning moved them. A Data Flows table in the shared synthetic input settled both.
- **`scripts/tachi_parsers.py` changed in lane S4** for the ruling on peers known only from a legacy SARIF reference (contract section 7).
- **T002 ran with `--skip-report`,** which leaves out only what runs after `threats.md` is final. L5 has to do the same.
- **The main session ran the T001 suites and the T002 live runs** and did T029's edit, in place of `devops` and `tester`.
- **T029 has no entry for ADR-018,** because no test reads it.

# W2 (2026-12-22)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| G-1, offline end-to-end | T031 | **Passed** at `5c219799`. SC-1, SC-2, SC-3 and SC-9 meet their targets, and SC-10 is reported. Repeated after T039, below | `offline-pr1.md` |
| G-2, live PR 1 | T032 to T035 | **Passed**, each row on its first attempt. Main session `claude-opus-5-6`, agents `claude-sonnet-5-6`, medium effort on every response, no `max_tokens` stop | `live-L1.md` to `live-L4.md` |
| TW-SC9 | T032 | **Not fired.** The fourth run moved 0 of 346 carried scores. Two added runs, one with all 408 findings carried and one after an upgrade, moved 0 too | `live-L2.md` |
| TW-CI | T039 | Not fired: one push, `884052ae`, green on every job at the first attempt. CI runs 51213331046, 51213330928, 51213331304, 51213331027 and 51213331134 | "CI at `884052ae`", below |
| TW-L | T032 to T035 | Not fired: no row needed a second attempt | the same |
| Checkpoint P1 | T036 | **APPROVED_WITH_CONCERNS** after T039. The concerns are limits that contract section 6 states | `checkpoint-pr1.md` |
| Code review | T037 | Changes requested. All must-fix items are closed in T039, and no further review is needed | `review-pr1.md` |
| Security review | T038 | Changes requested. SEC-1, SEC-2 and SEC-5 are closed in T039, checked by the code reviewer | `security-pr1.md` |

## Totals at T039's last commit, `ec3f06ae`

| Suite | Local scratch clone (macOS) |
|---|---|
| F-374 list, 3.11 | 11,505 passed, 0 failed, 1 skipped; coverage 98.21% |
| F-374 list, 3.9 | 11,475 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 474 passed, 0 failed, 2 skipped |

- **T039 is two commits.** `36489ea5` holds the reviews' fixes. The code reviewer then checked that delta and found one gap in the new zone rule (CR-14), which `ec3f06ae` closes.
- **T031's offline rows** were repeated on both commits. All 9,112 finding rows match the first pass, so no SC-10 number moved.
- **The affected live rows** were run once more, on `36489ea5`, and no carried score moved. They weren't repeated on `ec3f06ae`: it changes only how a zone move is recognized, and no live input has one.
- **One local environment error, on `36489ea5`.** Two tests in `test_extract_report_data.py` had setup errors: headless Chromium closed its connection while it drew a diagram, with the other suites and the live runs on the same machine. PR 1 changes neither that script nor its test. The module passed when it was run again on that commit, 54 of 54, and it passed on `ec3f06ae`.

**CI at `884052ae`** (`ec3f06ae` and the records):

| Job | Result |
|---|---|
| F-374 list, 3.11 | 11,501 passed, 5 skipped; coverage 98.21% |
| F-374 list, 3.9 | 11,471 passed, 5 skipped |
| Gated list | macOS: 878 passed, 1 skipped. Ubuntu: 874 passed, 5 skipped |
| `test_sarif_identity.py` on macOS | 742 passed |
| Parser coverage ratchet | 86.0% (floor 44.9%) |

## Points for W2's reviewers, settled

| Point | Ruling (T036) |
|---|---|
| "An LLM at temperature 0" in methodology 5.6 | Dropped everywhere that ships: tachi sets no temperature |
| "1 findings" | Kept |
| The folders in the printed `--rescore` command | The real ones. It names the input folder, and adds `--output-dir` when the output folder is another one |
| No `paths:` entry for ADR-018 | None needed: no test reads the file |
| The change in `scripts/tachi_parsers.py` | Within contract section 7's ruling |

## Deviations in W2

- **The main session drove the live rows** and wrote their records, in place of `tester`.
- **The reviews started beside T031,** not after it: they read the same commit, and the live rows waited for T031's result.
- **Runs added to the plan:** L2's all-UNCHANGED run and upgrade pair, L3's `agentic-app` run (the planned input has no correlation group, so it can't show SC-2), L4 on the upgrade pair, and one `--rescore` run.
- **T039 changed contract sections 1, 3 to 6, 4a and 8** by the architect's P1 rulings, and the PM confirmed what users see.

# W3 (2026-12-22)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| G-5 (PR 1), release notes | T041 | **PM: approved.** The notes were checked against the contract, the code at `ec3f06ae` and T041's list, and no scoring rule, flag or figure differed. The PM asked for eight wording changes, with approval if they were applied exactly as worded. They were, and so were its two optional ones | `release-notes-pr1.md`, the text of #489's body |
| H10 | T042 | **Passed** before the merge: the branch was current, `main` equalled `origin/main` by a full-tree diff, and no PR was stacked on the branch | CI green at `3d85e2e2`, 12 of 12 |
| G-5 (PR 1), merge and release | T042 | **Passed.** #489 was squash-merged as `dd9b0df4`, whose tree equals the branch's. #499 opened without a marker commit and was merged as `1d31e508` on the maintainer's go-ahead. **v4.48.8** was published on 2026-12-23 | `main`'s CI green at `dd9b0df4`, 10 of 10 |

- **What the PM's changes fixed:** the upgrade steps (update the clone first; make a new run with the last one as the baseline), the cost when many groups cross categories, two limits on a moved component, and two claims that said more than the evidence.
- **The version, v4.48.8,** matched the release PR.
- **The release page** carries the full notes, as v4.48.5's and v4.48.6's do.
- **#488 closed when #499 merged, and was reopened.** release-please turned the squash body's "Refs #488" into "closes #488". Its board status is still Build.
- **#397 and #414:** N13's bound and N17 (b) and (c) are ticked on #397, which stays open. #414 is closed with a pointer to the release.
- **W2's eight follow-ups** are #490 to #497.

# W0′ (PR 2, 2026-12-23)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| Start condition | T048 | `main`'s CI is green at `1d31e508`, 4 of 4 workflows | CI runs 51340841531, 51340841527, 51340841698 and 51340841548 |
| TW-ADR, PR 2 | T046, T048 | **Passed.** ADR-018, ADR-020, ADR-026, ADR-047 and ADR-050, F-374's `module-signatures.md` and `contracts/pr2-detection.md` are Accepted. The PM confirmed all 11 points that users see, with ten wordings. The maintainer confirmed M-2 to M-4 on 2026-12-21 | The contract's "W0′ rulings" |
| TW-0, re-checked | T048 | **Not fired: 6.1 days central, against 7.5** (floor 3.9, ceiling 9.5). The maintainer's answer at T005a stands: full scope, no V1, no V2 | "TW-0 on PR 1's actuals", below |
| P-12's thresholds | T047 | **Confirmed, unchanged:** at least 30 findings in each group, and 15 points | `p12-thresholds.md` |
| Branch and wiring | T045 | `488-detection` from `1d31e508`, with the module wired in `4722e069`. Draft PR #500. CI is green | CI runs 51366892607 and 51366892763 |
| W0′ integrated | T048a | **Green** at `752dff07`, one commit, with no known-red set | Totals below |

## TW-0 on PR 1's actuals

- **PR 1 and the plan stage took 1.0 attention-day** (about 7.1 hours, rounded up), against 3.8 planned.
- **PR 2 is priced at 5.1 days,** up from 4.8: T046 added 0.79 effort-days, now 25.75 over 99 tasks.
- **PR 2 gets no credit for PR 1's speed.** PR 1's arithmetic was pinned, and detection depends on model behavior. PR 2 would have to run 28% over its windows for the central to pass 7.5.
- **TW-ESC's line for lane D4 in W1′** stays at 1.94 days. If T058 isn't committed by 0.75 days, T062 goes to O3.

## Totals at `752dff07`

| Suite | Local scratch clone (macOS) |
|---|---|
| F-374 list, 3.11 | 11,999 passed, 0 failed, 1 skipped; coverage 98.26% |
| F-374 list, 3.9 | 11,969 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 445 passed, 0 failed |

Each run compared the tests it ran with pytest's own collected count, and they were equal. The two skips are the ones that `prestate.md` names.

**CI at `4e870d22`** (`752dff07` and the records), green on every job at the first attempt, 12 of 12. TW-CI: not fired. CI runs 51372486616, 51372486742, 51372486594, 51372486630 and 51372486600.

| Job | Result |
|---|---|
| F-374 list, 3.11 | 11,995 passed, 5 skipped; the coverage gate passed |
| F-374 list, 3.9 | 11,965 passed, 5 skipped |
| Gated list | macOS: 878 passed, 1 skipped. Ubuntu: 874 passed, 5 skipped |
| `test_sarif_identity.py` on macOS | 742 passed |

## What T046 settled

- **D2's ten readings:** five accepted as built, one accepted with five word stems, and four changed. Generated `AGP-` findings are Medium, a mention of another component no longer makes an agent, and a description can show that a component keeps state. T044a changed the module, and its results on the shipped examples match the architect's measurement.
- **W2's two points:** both accepted. A long line move can pass the cap of 200, which is now a known limit. The comparison of trust levels covers a zone heading that changes alone.
- **16 gaps in the contract,** settled before any code. The largest: reading layers from Section 1 alone would have dropped the 340 layers that five shipped threat models hold on their findings' rows.

## Deviations in W0′

- **T044a is a new task** (lane D2): the module changes that T046's rulings need.
- **T046 also changed** `data-model.md`, `spec.md`, ADR-047, `tasks.md` and `agent-assignments.md`, so that none of them contradicts the contract.
- **T047's lane also corrected `spec.md`:** the unassessed warning counts the findings, and Section 8 lists each one. The PM ruled this a wording change. PRD-488's FR-15 still says "named and counted in a warning".
- **T049a also corrected one sentence** of `attack-chain-patterns-shared.md`, which said that a chain can take a layer from the inventory.
- **T088 also added the six likelihood counts,** as zeros, to the expected outcomes. T088b replaces them once T053 counts.
- **T048a gave four loose ends an owner** in `tasks.md`: T049b, T060, T070 and T088b.

# W1′ (PR 2, 2026-12-23)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| W1′ integrated | T071a | **Green** at `dbe0177a`, one commit from six lanes, with no known-red set. Not pushed (H5) | Totals below |
| TW-ESC | T071a | **Not fired.** No lane is over its estimate, and 3.1 days are left on the planned windows, against 4.0 | "TW-ESC", below |
| V3 | T071a | Not needed: FR-12 to FR-16 stay in PR 2 | The same |
| Contract rulings | T071a | **Accepted.** The architect ruled on 14 readings (29 to 42). The PM confirmed the six that touch product intent or what users see: 35 to 38, 41 and 42 | The contract's "W1′ rulings" |

## TW-ESC

| Lane | Tasks | Planned (effort-days) | Elapsed, start to last commit |
|---|---|---|---|
| D1 | T049b, T059a, T059 | 1.15 | 40 minutes |
| D2 | T055, T056, T057 | 1.05 | 39 minutes |
| D3 | T050 to T054 | 1.02 | 15 minutes |
| D4 | T058, T062, T063 | 1.40 | 40 minutes |
| O3 | T060 | 0.43 | 8 minutes |
| F | T061, T088b | 0.50 | 36 minutes |

- **The first trigger,** a lane more than 50% over: none. At 7.1 hours a day, D4's line of 1.94 days is more than 13 hours. T058 was committed 9 minutes in, so T062 stayed with D4.
- **The second trigger,** more than 4.0 days left: W2′ to W5′ are planned at 1.20, 0.40, 1.30 and 0.20 days, 3.10 in all. As at T048, PR 2 gets no credit for its speed so far.

## Totals at `dbe0177a`

| Suite | Local scratch worktrees (macOS) |
|---|---|
| F-374 list, 3.11 | 12,507 passed, 0 failed, 1 skipped; coverage 97.00% |
| F-374 list, 3.9 | 12,477 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules, with the two that T070 wires | 661 passed, 0 failed, 2 skipped |

- Each run compared the tests it ran with pytest's own collected count, and they were equal.
- **The module lists were derived again from the workflows.** T057 adds the two pattern modules to both F-374 lists. The "other" list gains three modules that W0′'s left out: `test_catalog_drift_guard.py`, `test_maestro_coverage_invariant.py` and `test_maestro_cross_surface_consistency.py`. The second one's two skips are for sample reports with no layer table.
- **Coverage went from 98.26% to 97.00%,** because `test_reassessment_pass.py`, which covers `reassess-plan`, isn't in the F-374 list until T070.

## What W1′ found

- **An old baseline would have got duplicate `AGP-` findings.** Every shipped model with such a finding has a Section 7 with no Pattern column, so each carried one read as having no pattern. Ruling 42 reads it from Section 4b, through one reader that `layers` and the joiner share.
- **Two agents tied high stakes to a risk level,** which contradicts the matrix (ruling 36). ADR-031 is amended. Model-theft's severity floor has the same flaw, but ADR-034 decided it, so T084 files a follow-up.
- **The report's rows took a finding's own layer cell,** beside every other reader's Section 1 (ruling 38).

## Deviations in W1′

- **T062 wasn't written test-first.** D4 wrote T063's code before the tests. It then broke ten rules one at a time, and each broke at least one test.
- **Small additions beyond the task list:** D3 also edited `finding-format-shared.md`, which still listed likelihood factors (T068 owns that file in W2′), and the two agents of ruling 36.
- **The main session made three small edits** in the lanes' trees: the layer-reader list (D2), and the switch to ruling 42's reader in `tachi-stage.py` (D4) and `join-threats-md.py` (D1), each with a test.
- **The architect also amended ADR-031,** and `tasks.md` gained what W1′ left to T064, T065, T066, T068, T070, T081, T082 and T084.

# W2′ (PR 2, 2026-12-23)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| W2′ integrated | T071 | **Green** at `5a39ca8a`, one commit from four lanes (D4, D1, O3, X), with no known-red set | Totals below |
| One push for W1′ and W2′ | T071 | **Done.** `5a39ca8a` went up with W0′'s CI record and W1′'s two commits, the first push since W0′ | CI below |
| TW-CI | T071 | **Fired, cause not found.** `f374-py39-floor` hit its 10-minute limit twice, with no log; every other job passed. T071 stays open until that job is green | CI below |
| Contract rulings | T071 | **Accepted.** The architect ruled on eight readings (43 to 50): six accepted, one accepted with a change (48), one changed (50). Both changes landed before the commit | The contract's "W2′ rulings" |

## Lanes

| Lane | Tasks | Planned (effort-days) | Elapsed, start to last commit |
|---|---|---|---|
| D4 | T064, T067 | 0.80 | 26 minutes |
| D1 | T065, T066, ruling 48 | 1.05 | 52 minutes |
| O3 | T068, T069, T087, rulings 46 and 50 | 0.75 | 52 minutes |
| X | T070 | 0.20 | 4 minutes |

- The hand-offs ran as planned. D4 committed T064's pins 4 minutes in. D1 read them after the rest of T065. D1's T066 went to O3 for T087.
- Integration took two passes. A provisional commit of the four lanes ran the whole gate while D1 and O3 made the architect's two changes. It was green on every suite. The commit that was pushed differs from it by those two changes and the contract only, and it ran the whole gate again.

## Totals at `5a39ca8a`

| Suite | Local scratch worktrees (macOS) |
|---|---|
| F-374 list, 3.11 | 12,902 passed, 0 failed, 1 skipped; coverage 98.34% |
| F-374 list, 3.9 | 12,872 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 476 passed, 0 failed, 2 skipped (see the note on the load flake) |

- Each run compared the tests it ran with pytest's own collected count, and they were equal.
- **The module lists were derived again from the workflows,** now by a script (`derive-mods.py` in the run directory) rather than by hand. T070 adds `test_likelihood_rubric.py` and `test_reassessment_pass.py` to both F-374 lists: 26 modules on 3.11 and 25 on 3.9. The gated and other lists are unchanged.
- **Coverage went from 97.00% back to 98.34%,** because `test_reassessment_pass.py` now counts toward the F-374 gate.
- **The load flake.** With the four suites at once, two image tests of `test_extract_report_data.py` failed at setup: the Mermaid renderer timed out on attack trees. The module alone, on the same commit, passed 56 of 56, and the whole module passed in the provisional run. The two count as passed above. O3 saw the same two time out under load.

## CI at `5a39ca8a`

Six of seven workflows passed at the first attempt: `tachi pytest`, catalog drift, MAESTRO coverage, mmdc preflight, permissions verify and gitleaks. In `tachi install fidelity`, five of six jobs passed: `f374-offline` (3.11, with the coverage gate), `f374-macos`, `extraction-fidelity`, `report-posture` and `manifest-completeness`. **`f374-py39-floor` was cancelled** at its 10-minute limit, inside the pytest step. GitHub kept no log for it. At W0′ the same job took 3.5 minutes, and `f374-offline` ran the same modules in 3.5 minutes this time. Locally, on macOS, 3.9 passes every test. CI runs 51407715627, 51407715441, 51407715518, 51407715334, 51407715384, 51407715337 and 51407715329.

**A re-run of that job alone, on the same commit, was cancelled the same way** (attempt 2, 20:28 to 20:43 UTC). So it isn't a one-off bad runner.

**The debugger's search (TW-CI) found no hanging test.** Nine serial Linux 3.9 runs of the 25 modules, in the workflow's order, each passed 12,868 and skipped 5, in 135 to 260 seconds. Between them they covered:
- the user `runner`, its umask and ulimits;
- stdin as an open pipe with no EOF;
- the CI and GitHub variables;
- 2 vCPUs;
- the job's own Python build (3.9.25) on x86_64;
- a depth-1 checkout on ext4.

Memory peaked at 2.3 GB. The one thing not covered is a real x86_64 kernel and runner image: the x86_64 runs were emulated. Full report: `lanes/dbg/report.md` in the run directory.

**The next step is diagnostic, in `a54e731a`, not pushed.** The 3.9 job gets a per-test timeout of 60 seconds, a step timeout of 420 seconds, a 6 GB memory cap and unbuffered output, so that the next run keeps a log that names what hung. The two test modules that read the workflow pass with it. It goes up with the next push, which this session doesn't make.

## What W2′ found

- **The check needs the `threats-md` plan (ruling 43).** It reads the pass files only at the plan's digests, so a run with no plan is a provenance error. Four F-374 provenance scenarios had no plan, and two drivers ran the check on them. They now carry the plan and what it pins.
- **A full-form Section 4c item was accepted as written (ruling 48).** The orchestrator could have re-worded a resolved finding's component, threat or last risk level, and nothing would catch it. It is now held to a usable baseline row.
- **Three texts still stated the old delta rule or the old layer source:** `schemas/finding.yaml` (twice) and `sarif-specification.md`. They now point to the rule, and say that code assigns the layer (ruling 50).

## Deviations in W2′

- **X also edited `docs/guides/ISOLATED_OPERATION_TACHI.md`.** Its §5 write table must hold the rows that T070 adds to `CLAUDE_PERMISSIONS.md`, or the privilege guard fails. No lane owned it, so it landed in X's commit (H6).
- **O3 took three files beyond T068 and T069:** `test_fixture_374.py`, which no W2′ lane owned and whose input set the pins changed; and `schemas/finding.yaml` and `sarif-specification.md`, for the delta rule and ruling 50. It also regenerated the `threats-md`, `threats-md-legacy` and four provenance scenarios. FR-24: every moved byte is a new pass or plan file, or one note line in each `expected-outcomes.json`. No baseline or part byte moved.
- **D1 also edited `test_runtime_floor_374.py`'s join world,** as in W1′, so that its baseline worlds pin the pass files.
- **D4 also wired `reconcile`'s `_baseline_hold`** to the pinned `checked.json`. T065 names `reconcile`, but the code is in D4's file.
- **The main session renamed one test parameter** in `test_reassessment_pass.py`, `a-duplicate-key` to `a-repeated-member`. Gitleaks read the next list item as a key's value.
- **D1 added one thing the contract didn't state:** a retry's Agent `description` is `<route> retry` (ruling 47).
- **The main session added one commit beyond the task list,** `a54e731a`: TW-CI's diagnostic bounds on the 3.9 job. It is the debugger's patch, and it replaces an earlier `--timeout=120` that was never pushed.
- **Lane worktrees** were named `d4v`, `d1v`, `o3v` and `xv`, because every earlier lane name already has a `refs/488/` ref. Their tips are pinned under those names.

# W3′ (PR 2, 2026-12-23)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| TW-CI, step 0 | T071 | **Cause found locally, not yet confirmed in CI.** `a54e731a` and the records were pushed (`37fa103d`), the session's one push. `f374-py39-floor` was cancelled a third time with no log, although the step had its own `timeout` and a per-test timeout. The debugger then found the cause (below) and fixed it in `d1ff46fa`, which isn't pushed. T071 stays open until that job is green | CI job 158982177088; "TW-CI's cause", below |
| G-3, offline end-to-end | T072 | **Passed** at `37fa103d`. SC-4(a), SC-4(c), SC-5's code half, SC-6 (22 to 0), SC-7 and S-17 meet their targets. Coverage 98.34%. No HIGH | `offline-pr2.md` |
| Checkpoint P1′ | T073 | **APPROVED_WITH_CONCERNS.** All 50 rulings are in the code or the text they name. 0 HIGH, 1 MEDIUM (CK-1), 6 LOW. Six readings are proposed as rulings 51 to 56; 51, 52 and 56 touch what users see | `checkpoint-pr2.md` |
| Code review | T074 | **APPROVED_WITH_CONCERNS.** 0 HIGH, 1 MEDIUM (RV-1), 7 LOW. 16 of 17 broken rules were caught by the tests | `review-pr2.md` |
| Security review | T075 | **CHANGES_REQUESTED.** 1 HIGH (SX-1), 3 MEDIUM, 2 LOW | `security-pr2.md` |
| L-10 | FX | **SX-1 fixed**, test-first, in `b94ebf5d` (`scripts/tachi_parsers.py` and its test). Gated with the TW-CI fix at `d1ff46fa`. Not pushed: step 0 used the push | Totals below |

## TW-CI's cause

- **One test ID of 1,048,683 characters.** A parameter of `test_tachi_stage.py`, added in W1′ (`dbe0177a`), held `b"x" * (1024 * 1024 + 1)`. `pytest -v` prints the ID on one line.
- **The runner stalls on that line, not pytest.** GitHub's runner masks secrets in time quadratic in a line's length (actions/runner#4798, open). Its signature is this job's: the step's own timeout never fires, the job ends at its limit plus the five-minute cancel timeout, and no log is stored. The runner took 0.2 s on a 16,551-character line of letters in the last green job's log, which puts this line near 800 s, past the 600 s limit.
- **Only 3.9 is hit.** That job gets pytest 8.4.2, which prints the whole value. The 3.11 job gets pytest 9.2.0, which prints `[copy2]`. The last green 3.9 job's longest line was 200,147 characters of `[`, which cost the runner 0.04 s.
- **Not resources.** On Linux 3.9, the 25 modules as the job runs them peaked at 556 MB summed, 9 processes and 10 threads, with no kill signal.
- **The fix (`d1ff46fa`):** short IDs for the two long parameters; `tests/conftest.py` refuses a test ID over 32,768 characters at collection, with a test written first; and `a54e731a`'s diagnostic bounds are removed, because they can't help here.

## Totals at `d1ff46fa` (`b94ebf5d` and `d1ff46fa` on `37fa103d`)

| Suite | Local scratch worktrees (macOS) |
|---|---|
| F-374 list, 3.11 | 12,905 passed, 0 failed, 1 skipped; coverage 98.34% |
| F-374 list, 3.9 | 12,875 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 476 passed, 0 failed, 2 skipped |

- The module lists were derived again from the workflows, and are unchanged. Each run compared the tests it ran with pytest's own collected count, and they were equal.
- Against W2′: three new tests, two of FX's and the debugger's one. The skips are the ones `prestate.md` names, and, in the other list, the two MAESTRO-table skips.
- `b94ebf5d` alone ran the 3.11, 3.9 and other lists green before the debugger's commit landed (12,904, 12,874 and 476 passed).

## What W3′ found, for W4′

- **SX-1 (HIGH, fixed):** reading a carried `AGP-` pattern was quadratic in the baseline's `AGP-` rows. 20,000 rows took 50 s, and now take 0.2 s. The result is unchanged, as a test against the row-by-row rule over random baselines shows.
- **One more quadratic path, found by FX, on `main` too:** `parse_reference_set` on an unclosed fence under Section 9. An open fence followed by 5,000, 10,000 and 20,000 blank lines took 0.09, 0.36 and 1.42 s, so a few MB of crafted baseline take hours. It is outside SX-1, so it goes to T079 with its own equivalence test.
- **The MEDIUM findings for T079:** CK-1 (the check doesn't hold its `--baseline` to the pinned one), RV-1 (a comma in a component name makes a false trust-level candidate), EE-1 (an out-of-range baseline level fails the batch), SX-2 (name matching on a crafted baseline), SX-3 (baseline text outside `carried_data`) and SX-4 (an edited `plan.json` or `checked.json` passes).
- **For L6 (T077):** the checkpoint lists five first-run things to log, among them whether the threat agents reply with verdicts. Only 2 of the `arch-change` fixture's 16 components get a layer; the rest are Unclassified, as the contract's word lists give.

## Deviations in W3′

- **The push came first,** at step 0, by the main session's choice, so that the CI job ran beside the reviews. FX's fix therefore waits for the next push.
- **The debugger ran in W3′,** after the third cancellation, in its own worktree. Its fix (`d1ff46fa`) is outside L-10's files, under step 0's rule that a hang is fixed before T072's results count. T072's suites ran at `37fa103d`, and the gate repeated them at `d1ff46fa`.
- **The four reviews ran beside one another** in worktrees of `37fa103d`, and each wrote only its record. Each tree was clean but for its record when it returned.
- **`derive-mods.py`** (in the run directory) missed the 3.9 job after `a54e731a` wrote `python3 -u -m pytest`. Its pattern now allows `-u`.

# W4′ (PR 2, 2026-12-23)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| TW-CI, step 0 | T071 | **Closed.** `1a6092ff` (SX-1's fix, TW-CI's fix and W3′'s records) was pushed before L5 and L6 started (L-10). `f374-py39-floor` passed in 3 min 42 s, so W3′'s cause holds. The other workflows on that push passed | CI job 159063762082 |
| G-4, live L5 | T076 | **Recorded, 2 of 2 runs on the first attempt**, at medium effort throughout. The layers of the four components whose name decides them are identical. SC-5's published variance: **0** components whose layer differs among those decided by type or description (none was decided that way), and **0** findings whose pattern differs (this input has one agent, so no pattern applies). The HIGH likelihood share went from 15 to 17% (L0) to 47 to 55% (descriptive only, RK-8) | `live-L5.md` |
| G-4, live L6 | T077 | **The pass worked end to end on the first attempt.** TW-CTX **not fired**: orchestrator peak 367,847 of 800,000 tokens, no compaction, V3 unused. 18 candidates (the expected set), 8 dispatches, the longest 25.5 s against 1,800, so D6's re-amend rule doesn't fire. The calibration note didn't fire (the carried group holds 24, under 30). The risk-score half read the run with no error. 0 HIGH, 4 MEDIUM, 1 LOW | `live-L6.md` |
| Rulings | T078 | **APPROVED_WITH_CONCERNS.** TW-CTX and TW-L not fired; the voided-attempt rule set; SC-4(b) **a known limit, not claimed**; `WATCH_SECONDS_REASSESS` stays 1800; rulings 51, 52, 56 and 58 confirmed; CK-4's text worded; L6-1 and L5-1 fixed in T079; L6-2, L6-3, L6-4 and the likelihood shift go to follow-ups F-A to F-D; T080 not run. Three points escalated to the maintainer | `rulings-pr2.md` |
| Contract | T079a | **Rulings 51 to 63 and CK-4 folded.** Ruling 63 (a marker followed only by a closing fence counts, for the pass only) adopted by the architect. No ADR changes | `contracts/pr2-detection.md`, `bcf92458` |
| Fix wave | T079 | **Every W3′ item fixed, except the three that go to follow-ups** (EE-1 with CK-6, and RV-4 into #492). L6-1 and L5-1 are also fixed. Test-first throughout. In two lanes and a follow-on, integrated at `30dc8b06` | Commits below |
| Contingent L6 | T080 | **Not run.** T078 ruled its condition unmet (ruling 9c) | `rulings-pr2.md` |

## The fix wave's commits (on `1a6092ff`)

| Commit | What |
|---|---|
| `9157fb71` | Lane B: Section 9's fence reader in linear time (the old pattern is the test's oracle), CK-1 (ruling 55), EE-2, EE-3, CK-5, CK-7 (ruling 62), SX-3 and SX-6 loader halves (rulings 59, 61), SX-5, RV-5, RV-8 |
| `2837a7c7` | Lane A: RV-1, RV-2 (ruling 57), SX-2 with RV-3 (ruling 58), SX-3 and SX-6 writer halves, SX-4 (ruling 60: the `threats-md` plan derives the four code-written files again and refuses an edited one), RV-6's shared reader, CK-3 (ruling 56) |
| `989c6a2b` | T079a: the contract fold |
| `a70d8768` | Three test modules that hand-write code-decided files stub the new derivation check in their own loaded copy of the stage script. The end-to-end pass test (EE-3) and the derivation tests keep it |
| `30dc8b06` | Lane B's follow-on: CK-4, ruling 54 (the joiner's V3 branch removed; a baseline run that doesn't pin both pass files is refused), L6-1's text and ruling 63's two lines, L5-1, RV-6's tail, pins for the new fixed texts |

## Totals at `30dc8b06`

| Suite | Local scratch worktrees (macOS) |
|---|---|
| F-374 list, 3.11 | 12,975 passed, 0 failed, 1 skipped; coverage 98.37% |
| F-374 list, 3.9 | 12,945 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 476 passed, 0 failed, 2 skipped |

- The module lists were derived again from the workflows, and are unchanged. Each run's count equalled pytest's collected count. The four ran at once with `GATE_SLOTS=6`, in about 14 minutes.
- Against W3′: 70 more tests in each F-374 list; the gated and other lists are unchanged.

## What W4′ found, for W5′

- **Escalated by the PM to the maintainer** (`rulings-pr2.md`): L6-4 (Phase 3a's ID map can fold a NEW finding into a carried one, so a new threat goes unreported; on `main` before PR 2; F-C first), L6-2 (no wave watch ran in L6, so no deadline was armed; F-A), and the likelihood shift (shown in T081, not reopened; F-D).
- **Follow-ups for T084** (public titles in `rulings-pr2.md` and the triage): F-A to F-D; EE-1 with CK-6 (a damaged baseline row's level); RV-4 folded into #492; and the run files' caps sized for JSON's ASCII escapes.
- **For T081:** SC-5's variance is 0 and 0 on L5's input, with the limit that it has one agent; SC-4(b) is a known limit; the pass's cost from L6 (18 candidates, 8 dispatches, the longest 25.5 s, about 25,000 tokens of orchestrator context); the likelihood shift, said plainly; rulings 51, 52 and 56 in the PM's words.
- **Ruling 63's live check** goes to F-A's live run. Offline, the reply section and the two `end_marker` lines are pinned.

## Deviations in W4′

- **The architect triaged W3′'s 24 items first** (not a task in `tasks.md`), so that the fix lanes had disjoint file sets and each item a disposition. It proposed rulings 57 to 62, which T079a folded.
- **The fix lanes started beside T078**, on the items that waited for neither the PM nor L6. Ruling 58 was built before the PM confirmed it; the PM confirmed it unchanged. CK-3, CK-4, ruling 54 and the L5 and L6 fixes waited for T078.
- **The main session launched the live sessions** (`claude -p`, as in L0 to L4), and the two tester sessions wrote the records from their outputs and transcripts.
- **L5's main session ran on a different model from L0's.** The orchestrator and the threat agents, which write the ratings, ran on the same model as L0's. The PM ruled L5 valid.
- **Integration was a fast-forward.** The lanes were stacked in one lane worktree on `1a6092ff` by cherry-pick, so the feature branch took the same five commits.
- **The adapter copy** of `tachi.threat-model.md` under `adapters/claude-code/` has not followed the command since the `tachi.*` rename (it lacks the baseline steps). This wave didn't touch it.

# W5′ (PR 2, 2026-12-26)

| Gate | Task | Outcome | Evidence |
|---|---|---|---|
| CI, step 0 | — | **Passed.** All 7 workflows passed at `af49c69c`, W4′'s push. The local gate was green at `30dc8b06` | `gh run list --commit af49c69c` |
| Release notes | T081 | **Written in full** (no W4′ draft existed) by the PM, with T076's and T077's numbers and every line of `rulings-pr2.md`'s "Lines for T081". Every number matches `live-L5.md` and `live-L6.md`. Shown to the maintainer beside M-4, with S-15's three RESOLVED texts, the description limit on `AGP-` findings, the RESOLVED and NEW pair, ruling 36, and the PM's three escalations. **The maintainer gave the go-ahead** on 2026-12-26. One line was added on the orchestrator's recommendation: the ID-map known limit (escalation 1). Copied into PR #500's body | `release-notes-pr2.md` |
| Escalations | T081 | **Decided on the orchestrator's recommendations.** (1) L6-4 / F-C: merge, and file the follow-up first (#502), MEDIUM, raised to HIGH if it reproduces on real text, and disclosed as a known limit. (2) L6-2 / F-A: shown, not reopened, disclosed as a known limit, and its follow-up (#503) records the Claude Code version. (3) The likelihood shift: accepted as disclosed, measured by #505 | This table |
| Merge | T083 | **Merged.** H10 held: the branch contained `origin/main`, and `main` equalled `origin/main` at `1d31e508` by a full-tree diff. Title `fix(488):`, head `af49c69c`, all 7 checks green, squash-merged with `--match-head-commit` as **`b9769ec5`** (#500). Its body says "Closes #488" and doesn't name #397. #488 closed. **Release PR #501, `chore(main): release 4.48.9`,** opened without a marker commit | `.aod/results/devops-488-t083.md` (gitignored) |
| ADR status | T082 | **Set** in 11 edits across ADR-018, ADR-020, ADR-026, ADR-031 and ADR-050: PR 1's amendments "merged as `dd9b0df4` (#489)", PR 2's "merged as `b9769ec5` (#500)", and ADR-050's Status line names release PR #501 (v4.48.9). No decision text changed | This commit |
| Follow-ups | T084 | **Done.** #397's N9, N10 and N11 ticked as "(#488 PR 2, #500, v4.48.9)". The orchestrator corrected the first wording, which also credited PR 1. Comments on #364, #424 and #477 (#477 stays open: one criterion isn't yet observed live at maximum effort). RV-4 folded into #492, which was retitled. Eight issues filed, all on the board as Discover after the cache matched the live board: **#502** the ID map hides a new finding (MEDIUM, first), **#503** the wave watch never runs (MEDIUM), **#504** a line that is only reworded (LOW), **#505** the likelihood shift on more inputs (LOW), **#506** a damaged baseline row's level (MEDIUM; EE-1 with CK-6), **#507** caps and `\u` escapes (LOW), **#508** zone keywords matched as substrings (LOW; PM I-3), **#509** model-theft's severity floor (LOW; ruling 36) | `.aod/results/devops-488-t084.md` (gitignored) |

## Deviations in W5′

- **T081 wrote the notes from scratch.** `tasks.md` says they were drafted in W4′, but no draft existed on any branch or worktree.
- **The notes weren't pushed to the PR branch.** Pushing a records-only commit would have re-run the matrix (H5). The PR merged at `af49c69c`, where CI was green, and the notes reach `main` in this deliver-stage docs commit, with the W5′ records. The branch's two local commits of the notes (`66cf8f68`, `86cd3038`) are superseded by this copy.
- **T084's #397 wording was corrected by hand** after the agent flagged it: N9 to N11 shipped in PR 2 alone.
- **CI on `b9769ec5`: all five workflows passed.** `tachi install fidelity`'s `f374-offline` job hit its 10-minute `timeout-minutes` in its last step (the coverage ratchet), after its tests had run. On the PR at `af49c69c` it took 5 min 44 s. A re-run of the failed job passed in 3 min 55 s (run 51999721661, attempt 2), so it was a slow runner, not a code change.
