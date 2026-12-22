# Session continuation: Feature 488, PR 1, from W1 to W2

**Generated:** 2026-12-22, at the close of PR 1's first session (W0 and W1).
**Branch:** `488-scoring-delta-rules`, draft PR #489 (`fix(488):`, "Refs #488").
**Pushed code:** `eb0d0657`. CI: green on all 11 jobs (`test-results/gates.md`).
**Local only:** the records commit on top of it. It goes out with W2's first code push, never alone (H5).

## What this session did

- **W0:** T001 to T005 and T003a.
  - The pre-state is fully green: 10,883 tests on 3.11, 10,853 on 3.9, and 878 in the gated list (`test-results/prestate.md`).
  - The L0 control ran twice on v4.48.7 before any rubric text existed (`test-results/live-L0-control.md`).
- **Contract gaps settled before and during W1.** The amendments and the lanes turned up about 25 open points in `contracts/pr1-scoring.md`. The architect ruled on each ("W0 rulings" at its top), and the PM confirmed the user-visible ones (`test-results/rulings-pr1.md`, which also holds extra lines for T041).
- **W1:** T006 to T030 and T085, integrated as one commit. Locally, on scratch clones of that commit: 11,451 passed on 3.11, 11,421 on 3.9, 878 in the gated list, 474 in the other CI jobs' modules, 0 failed. Coverage 98.19%.
- **D2, off-branch for PR 2:** T043 and T044 are built and tested (162 tests on both Pythons, 99% coverage). They are commit `bacb1970`, pinned as `refs/488/d2` in the local repository, and are **not** on the PR 1 branch. T045 cherry-picks them.

## Next Actions

1. **T031 (G-1), offline end-to-end** in a scratch clone of the committed tip. Write `test-results/offline-pr1.md`: the F-374 list with coverage, the pre-state unchanged, SC-1, SC-2 (router on `mermaid-agentic-app`), SC-3 offline, SC-9, and SC-10's band-change table.
2. **Live rows,** with the release candidate installed from a clone of the tip into scratch adopters:
   - T032 (L2): three baseline-aware scorings, then one on its own output. It evaluates **TW-SC9**: if the second run moves a carried score, stop the merge and go to the architect.
   - T033 (L1) and T034 (L3) run beside it. T035 (L4) follows L2.
   - At most two attempts per row (TW-L).
3. **Reviews beside the live rows:** T036 (architect), T037 (code-reviewer), T038 (security-analyst).
4. **T039** fixes what they find, with one push. **T040** publishes the variance record. Draft T041 with `rulings-pr1.md`'s extra lines.

## Points for W2's reviewers

- **Methodology 5.6 still says "an LLM at temperature 0".** The phrase is older than this feature, and tachi doesn't set a temperature. It sits in the sentence that FR-9.1 rewrote, so decide whether to drop it.
- **Summary lines print "1 findings".** The contract's exact text has no singular form, and the tests follow it.
- **The printed `--rescore` command** shows the real output and baseline folders. The contract writes `<out>` and `<dir>` and doesn't say which is meant.
- **ADR-018 has no `paths:` entry,** although T029 names one. The drift test leaves the ADRs out of its sweep, because they keep their history, so no test reads the file.
- **`scripts/tachi_parsers.py` changed in PR 1** (the SARIF-only peer ruling, contract section 7), which the lane table didn't foresee. Its ratchet reads 86.0% against 44.9%.

## For PR 2's T046 (architect)

D2 left ten readings of `contracts/pr2-detection.md` section 3 for a ruling. These change results:
- Component tokens match a component's name and type, not its description. So `maestro-reference` gets no temporal `AGP-` finding, and a carried one there would resolve as `rule-change`.
- An agent is a Process that a dispatch keyword names in its name **or description**, so a mere mention counts. In `maestro-reference`, two `AGP-` findings then target "Physician Clinical Portal".
- Whole words are strict: "cascade" doesn't match "cascading".
- `AGP-` impact is HIGH, from the contract (MEDIUM today), and the tokens ASI-07, ASI-06 and ASI-08 were assigned without a source text.
- `GateResult` has one extra field, `persistent_state`.

The other five, and the notes for lanes D1 and T055, are in `lanes/d2/report.md` under the run root.

## State

- **Worktree:** `~/.tachi/wt/488`. The W1 lane worktrees are removed; their tips are pinned as `refs/488/<lane>`.
- **Run root:** `~/.tachi/runs/488`:
  - `gate.py <off|py39|gated|mods> <tree> <new outdir> [module ...]` runs the suites sharded, checks that every collected test ran, and shares four process slots across callers. The F-374 list takes 1 to 4 minutes, and the gated list about 11.
  - `run.sh <adopter> '<prompt>'` starts a live run in a clean environment with both effort settings at medium.
  - `census0.py` reads models, efforts and stop reasons from the transcripts.
- **Reviews and rulings** (gitignored): the worktree's `.aod/results/`, `architect-488-*.md` and `product-manager-488-*.md`.
- **Board:** #488 is at Build. The worktree's board cache matched the live field on 2026-12-22.
- **L5 later:** it must use L0's setup exactly, `--skip-report` included.
