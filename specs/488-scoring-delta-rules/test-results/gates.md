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
