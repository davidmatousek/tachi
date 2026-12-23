# Session continuation: Feature 488, PR 1, from W2 to W3

**Generated:** 2026-12-22, at the close of PR 1's second session (W2, T031 to T040).
**Branch:** `488-scoring-delta-rules`, draft PR #489 (`fix(488):`, "Refs #488").
**Pushed:** `884052ae`: the code is `ec3f06ae`, with W2's records on top. CI: green on every job (`test-results/gates.md`).
**Local only:** one records commit on top of it. A squash-merge doesn't need it on the branch, but push it before T042 if `main` should have it. That push reruns the matrix, so put T041's release notes in the same one.

## What this session did

- **T031, offline:** SC-1, SC-2, SC-3 and SC-9 meet their targets, and SC-10's table is recorded (`test-results/offline-pr1.md`).
- **T032 to T035, live:** L1 to L4 passed, each on its first attempt. **TW-SC9 did not fire:** no second run moved a carried score (`test-results/live-L1.md` to `live-L4.md`).
- **T036 to T038, reviews:** all three asked for changes. **T039** made them in two commits, `36489ea5` and `ec3f06ae`:
  - a borrowed score whose primary is later RESOLVED no longer makes the stage fail for good;
  - a carried finding follows its component to another trust zone;
  - the architecture comparison can't hang, and it reports a component that moved;
  - the printed `--rescore` command works when it is pasted;
  - "temperature 0" is gone, and the smaller text, input and test gaps are closed.
- **After T039:** the suites, T031's rows and the affected live rows were run again (`test-results/gates.md`). The architect's checkpoint is APPROVED_WITH_CONCERNS. The concerns are limits that contract section 6 states, and follow-ups below.
- **T040:** `docs/guides/RISK_SCORE_VARIANCE.md`. **T041 is drafted** in `release-notes-pr1.md`.
- **The points for W2's reviewers are settled** (`test-results/gates.md`).

## Next Actions (W3, after the maintainer's go-ahead)

1. **T041:** finish the release notes.
   - Check them against `ec3f06ae`, fill in the release number where they say "this release", and remove the draft block.
   - Copy them into #489's body.
2. **File the follow-ups** below (H11: export `AOD_REPO`, dry-run the titles).
3. **T042:** merge PR 1.
   - H10: the branch is current, and `main` equals `origin/main` by a full-tree diff.
   - Mark #489 ready, check its title, and squash-merge it. Use the PR title as the commit subject.
   - Confirm that the release-please PR opens. If it doesn't, push a `fix(488):` marker commit.
   - On release: tick N13's bound and N17 (b) and (c) on #397, reopen it if it closed, and close #414 with a pointer to the release.
4. **Then PR 2:** T046 and T048. D2's module waits at `refs/488/d2`.

## Follow-ups to file

| From | What |
|---|---|
| CR-6 | A comma in a component's name splits it in Section 2, so an entry-point raise can be added or missed |
| CR-8 | A borrowed score can name the wrong primary when the true primary's baseline row is unreadable |
| CR-11 | A baseline `threats.md` with no Section 1 tables prints a warning that names neither the baseline nor this stage |
| CR-12 | `name_key` repeats `tachi_parts._folded` |
| CR-15 | A zone move that one run misses is never picked up later |
| CR-18 | A move to a zone whose name is over 120 characters breaks the next run's reachability |
| SEC-3, rest | A zone name with an encoded newline can still add lines at Section 3's Trust Zone line |
| SEC-6, rest | Name matching grows with names times changed lines (10,000 names over 40,000 lines took 41 s) |

## For PR 2's T046 (architect)

D2 left ten readings of `contracts/pr2-detection.md` section 3 for a ruling. These change results:
- Component tokens match a component's name and type, not its description. So `maestro-reference` gets no temporal `AGP-` finding, and a carried one there would resolve as `rule-change`.
- An agent is a Process that a dispatch keyword names in its name **or description**, so a mere mention counts. In `maestro-reference`, two `AGP-` findings then target "Physician Clinical Portal".
- Whole words are strict: "cascade" doesn't match "cascading".
- `AGP-` impact is HIGH, from the contract (MEDIUM today), and the tokens ASI-07, ASI-06 and ASI-08 were assigned without a source text.
- `GateResult` has one extra field, `persistent_state`.

The other five, and the notes for lanes D1 and T055, are in `lanes/d2/report.md` under the run root.

**From W2, also for T046:**
- `architecture_change` no longer uses `difflib`. A moved line is reported with every line that it passed, so a long move makes more candidates. Weigh that against FR-15's cap.
- When only a zone's heading changes, no changed line names its components. PR 1 keeps their level and counts them. FR-13 also compares the levels.

## State

- **Worktrees:** `~/.tachi/wt/488` (the branch) and `~/.tachi/wt/488-fx` (T039's lane, already integrated, safe to remove).
- **Run root:** `~/.tachi/runs/488`:
  - `gate.py <off|py39|gated|mods> <tree> <new outdir> [module ...]` runs the suites sharded, checks that every collected test ran, and shares four process slots across callers.
  - `run.sh <adopter> '<prompt>'` starts a live run in a clean environment with both effort settings at medium.
  - `w2/` holds this session's adopters (`ad/`), `row.py` (checks one live scoring run) and T031's scripts (`e2e-work/`).
- **Reviews and rulings** (gitignored): the worktree's `.aod/results/`, `architect-488-*.md` and `product-manager-488-*.md`.
- **Board:** #488 is at Build.
- **L5 later:** it must use L0's setup exactly, `--skip-report` included.
