# Feature 503: merged and released (2027-01-01)

v4.48.11 holds the fix: #521 is `ebe8cf33`, and the release is `44894db1` (#522). All 31 tasks are done, and #503 is closed.

## Next Actions

1. **Read pytest on `main`** for `ebe8cf33` and `44894db1` (runs 53172649563 and 53174303775): the macOS jobs were still running when this was written. The same tree was green on the PR.
2. **`/aod.deliver 503`.** It takes the branch `503-close-out` with it: the ADR's status, the CI guide with its mirror, the system design page and these records.
3. Then **#515**, which branches from this merge and uses this feature's reader (`~/.tachi/tools/503/`, `KIT.md`).

## Filed after the release

- New: #523 (`claude -p --bare` doesn't load tachi, and is to become the default), #524 (a live check in VS Code, the desktop app and the Agent SDK), #525 (a full run in Manual mode).
- Comments: #468, #515, #408, #360.

## Kept

The live runs (`~/.tachi/runs/503/`), the merge record (`~/.tachi/runs/503/merge/report.md`) and the lane worktrees `~/.tachi/wt/503-*`, which can go now.
