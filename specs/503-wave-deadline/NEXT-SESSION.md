# Feature 503: closed (2027-01-01)

v4.48.11 holds the fix: #521 is `ebe8cf33`, and the release is `44894db1` (#522). All 31 tasks are done, and #503 is closed. Every workflow is green on `main` for both commits. The record is [`delivery.md`](delivery.md), and the lesson is KB Entry 32.

## Next

1. `/aod.document 503`: the hand-written CHANGELOG entry and the quality review.
2. **#515**, which branches from this merge and uses this feature's reader (`~/.tachi/tools/503/`, `KIT.md`).

## Filed after the release

- New: #523 (`claude -p --bare` doesn't load tachi, and is to become the default), #524 (a live check in VS Code, the desktop app and the Agent SDK), #525 (a full run in Manual mode).
- Comments: #468, #515, #408, #360.

## Kept

The live runs (`~/.tachi/runs/503/`) and the merge record (`~/.tachi/runs/503/merge/report.md`). The lane worktrees are removed, and each lane's last commit is kept at `refs/503/*`. The remote branch `503-wave-deadline` is deleted. The local branches `503-wave-deadline`, `503-close-out` and `503-lane-*` can go.
