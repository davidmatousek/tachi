# Feature 503: where the build stands (2026-12-31)

**29 of 31 tasks are done. T030 (merge and release) and T031 (close out) wait for the maintainer.** The branch is `503-wave-deadline`, PR #521 (draft), worktree `~/.tachi/wt/503`. Everything is pushed. Readiness, condition by condition: [`test-results/ready.md`](test-results/ready.md).

## Next Actions

1. **Read CI on the PR's last commit.** It must be green on all five workflows. It is CI run 2 of at most 3.
2. **Get the maintainer's three answers** (the end of `ready.md`): R1's record and the release notes; the correction line on the v4.48.6 and v4.48.9 notes; the merge.
3. **T030**, when they say to merge: check `main` for new commits; replace #503's first acceptance criterion with M-1's wording; `gh pr ready 521`; squash-merge with a subject that starts with `fix(503):`; merge the release PR; publish `release-notes.md` as the release's text, without its last part. Fill in the version and the date, and the generated Bug Fixes.
4. **T031**: the ADR amendments' status with the merge SHA; comments on #468, #515, #408 and #360 and three new issues ([`rulings.md`](test-results/rulings.md), ruling 5); the reader on one `claude -p` run of the released version; `docs/devops/CI_CD_GUIDE.md` with its mirror; then `/aod.deliver 503`.

## Traps

- "Refs #N" in the squash body can become "closes #N" in the release PR. Name no other issue with a closing word.
- `CI_CD_GUIDE.md` has a mirror in `tests/fixtures/init-baseline-tree/`: run `tests/fixtures/regenerate-baseline.sh` in the same commit.
- File issues with plain `gh issue create`. The script of the kit overwrites an open issue whose title matches.
- The maintainer's Claude sign-in on this machine ends between 2027-01-02 and 2027-01-05. T031's live run needs it.

## Kept outside the repository

The live kit and the reader (`~/.tachi/tools/503/`, with `KIT.md`), the eight runs (`~/.tachi/runs/503/live/`), the gate runner (`~/.tachi/runs/503/gate.py`) and the lane worktrees (`~/.tachi/wt/503-*`, commits also at `refs/503/*`). The lane worktrees can go once the PR is merged.
