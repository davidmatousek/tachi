# Session Continuation: F-374 PR 2 (Track O), from session three to delivery

**Generated:** 2026-12-20, at the close of W5′'s session three and W6′'s pre-merge work.
**PR 1:** delivered as `d03ee9a` (v4.48.5).
**PR 2:** branch `374-pipeline-resilience-track-o`, draft #425 (base `main`), title `fix(374): large-architecture pipeline resilience, part 2 (Track O)`.
- **Tasks:** 179, all `[X]` except **T138** (delivery), **T139's post-merge half** (the tail issue), and T071 (conditional; never fired: CI was green on every PR 2 push).
- **The build is frozen** at `81d1b475` for every shipped path (`scripts`, `.claude`, `adapters`, `templates`, `schemas`; S1P-PM42). Everything after it is records and docs.

## What session three did (2026-12-20)

- **Final-build templates** at `0e8f2617`, then **T176 attempt 1**: clean run (peak 595,340, 407/407 carried rows exact), but check 8 failed (0 of 217 trees read) and SC-3 failed (9 computation calls).
- **Rulings:** the architect found check 8 a shipped-design defect (S1P-A163). The PM accepted the architect's path (S1P-PM34 to PM39).
- **FX‴ (T177 to T179):** `tree_source` in report tree units, plus S1P-A164's rule-3 text, at `81d1b475`. Gates G-1 to G-6 all passed; CI 7 of 7.
- **T176 attempt 2** on `81d1b475`: **US-1b #1 claimed** (S1P-PM40). Peak 647,632; 408/408 carried rows exact; check 8 met for tree-bearing dispatches (221/221, 12/12).
- **T131 part 1 at max:** both attempts were genuine max on every role, and both overflowed in Phase 4 (949,908 and 965,864; limit about 0.97M). The architect ruled it a design limit, not a defect. **R-28 is not met and is a known limitation** (S1P-PM45 to PM49, S1P-A176 to A181). The cure is follow-up #469 (F-19).
- **T132b:** R-27 PASS under the profile (0 prompts, 0 denials, writes in section 5). Check 8 met on this third fix-build run.
- **T133:** M5b PASSES, and nothing routes to T134. The bound is about T0 + 7.0 measured, against the T0 + 10.2 re-trip point.
- **W6′:**
  - T136 and T137 (`2aa20317`): the system-design rows, the CI guide and the runbook; follow-ups #468 to #480 filed.
  - T135: release notes, with the issue bookkeeping drafted, not applied.
  - T139's report, signed off by the team-lead (APPROVED_WITH_CONCERNS).
- **Not claimed in PR 2:** SC-3 and US-4 #6 (#471), R-28 (#469), and non-tree report grounding (#474).

## Next Actions

1. **The maintainer's go-ahead to merge PR 2.** Session three stopped before `gh pr ready` and the squash-merge, because they are irreversible and the PR ships with known limitations. The claims ledger is in `test-results/w5-gate-pr2.md`, and the release notes are in `release-notes.md`.
2. **T138, on the go-ahead,** from a linked worktree. Never switch branches in the main checkout (H9).
   1. Confirm the branch head's CI is green on every workflow.
   2. Repeat the freeze diff on the merge head (`git diff --stat 81d1b475 HEAD -- scripts .claude adapters templates schemas`, expected empty), and that `main` equals `origin/main` by a full-tree diff (KB 18).
   3. Edit the PR body to add FR-E.17's last row (`test-results/fr-e17-ledger.md`) and "Refs #443". No closing keyword for #443 may appear in the title, the body or the squash message.
   4. `gh pr ready 425`, then squash-merge, which closes #374 (add `Closes #374` to the body, or close it after the merge).
   5. Check that release-please opens the patch PR, or push the `fix(374)` marker commit (see the memory note on single-commit squash subjects).
   6. Apply the release notes, and check them with `gh release view`.
3. **After the merge:**
   - Apply the bookkeeping drafted at the end of `release-notes.md`: close #412, tick N12 on #397 (N4 stays open and annotated), and post one comment on #374.
   - Open T139's `[POST-MERGE]` tail issue from the draft in `completion-pr2.md`, with the merge SHA.
   - Add #468 to #480 to the project board with plain `gh project item-add`. Never use an AOD board script from a cache-less worktree (#464).
4. Then `/aod.deliver 374` and `/aod.document`.

## State

- **Worktree:** `~/.tachi/runs/f374/wt-374-o`, in the F-374 run root.
- **Private run material** in the run root:
  - the templates `w5p3-*` and `w5p4-*`;
  - the clones, which are evidence and never to be reused: `w5p3-t176-medium-a1`, `w5p4-t176-medium-a2`, `w5p4-t131-max-a1`, `w5p4-t131-max-a2` and `w5p4-t132b-a1`;
  - the censuses `w5p3-t176-a1-census.md`, `w5p4-t176-a2-census.md`, `w5p4-t131-a1-census.md` and `w5p4-t131-a2-census.md`;
  - the notes `w5p4-t132b-notes.md` and `w5p3-g5-probe.md`.
- **Rulings** (gitignored, main checkout's `.aod/results/`): `architect-374-w5-rulings-3.md` (S1P-A163 to A181), `product-manager-374-w5-pr2-s3.md` (S1P-PM29 to PM49), `team-lead-374-s3-paths.md` and `team-lead-374-completion-pr2.md`.
- **TW-N3:** still armed. `main` is `38398ae`, unchanged.

## Cleanup (needs David; `rm -rf` and `git worktree remove` are permission-blocked)

- Session two's lane worktrees under `/private/tmp/claude-501/s/793243085128/scratchpad/wt/` and their `374-fx2-*` branches (see the previous handoff's commands).
- The scratch clones under this session's scratchpad: `g-clone` and `t137-clone`.
- Two stale shell loops from session one: `pgrep -fl 'e2e.py main'`, then `kill`.
- **Dependabot:** 29 alerts on `main` (5 critical) predate this work.
