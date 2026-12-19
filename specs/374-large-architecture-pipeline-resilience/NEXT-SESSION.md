# Session Continuation: F-374 PR 2 (Track O), from W4′'s close to W5′

**Generated:** 2026-12-19, when session S2′ closed W4′ (T128).
**PR 1:** delivered as `d03ee9a` (v4.48.5).
**PR 2:** branch `374-pipeline-resilience-track-o`, draft #425 (base `main`). W4′'s push is `d6770d0`, and CI is green, 14 of 14. The record commits after it are local and unpushed: push them with W5′'s first commit, not alone (P1-3). W2′ to W4′ are done; W5′ and W6′ remain. Tasks: 146 done, 15 open, T071 (conditional, not fired) among them.

## Completed in W4′

- **T127's re-merge, run first.** `origin/main` had moved from `47a4f95` to `38398ae` (#467, the AOD-kit template update). A plain merge, `d7a4ee2`, with no conflicts and no marker. KB 18's parity check, run in Python, passed on 384 paths: the same list, equal per-path lines, and every path byte-identical to W3′'s tip. #467 touched no PR 2 path, so T124's conditional re-run did not fire.
- **T124, E2E** (`test-results/offline-e2e-pr2.md`): PASS. 145 of 145 checks on Python 3.12 and on 3.9.6, 166 outputs byte-identical across the two, 9 deliberate defects caught, and 0 defects in shipped code. It also lists S1P-A28's dropped `threats.sarif` keys: 7 named and 10 more (O2).
- **T125, REV** (`.aod/results/code-reviewer-374-pr2.md`): CHANGES_REQUESTED, 10 findings (1 HIGH, 2 MEDIUM, 4 LOW, 3 INFO).
- **T126, SEC** (`security-scan.md`, `.security/`): PASSED. No CRITICAL, HIGH or MEDIUM; 2 LOW and 4 INFO. PR 1's four scan findings are remediated. AR-T11 is clean, so no baseline regeneration is needed.
- **Rulings S1P-A118 to S1P-A139** (`cc5fe49`; `.aod/results/architect-374-w4-rulings.md`). There are 6 fixes now, 8 follow-ups (F-1 to F-5, for T136) and 8 with no change. The text is in `contracts/cli.md` ("Readings ruled at W4′"), `threat-model-records.md` and `sarif-result.md`, with a row in ADR-050's Revision History.
- **The fix pass** (`cf0eacf`; `test-results/w4-fixes-pr2.md`):
  - S1P-A118: Step 1.4 copies the snapshot to the fixed `{output_dir}/architecture.md`. Before the fix, a run on any file not named `architecture.md` failed.
  - S1P-A119: an `Unclassified` layer cell is kept as Unclassified, with no fallback to the component's layer.
  - S1P-A120: the envelope requires a dispatch row for every inventory component.
  - S1P-A121: "anything else" routing rows in Steps 2.8 and 2.10.
  - S1P-A124: the snapshot's name must be `architecture.md`.
  - S1P-A134: Step F's error names no line count.
- **T127** (`test-results/ci-pr2.md`): D16's gated coverage is 98.14% (the gate is 80%). `tachi_parsers.py`'s ratchet is 85.9% (the floor is 44.9). One push, `d6770d0`, with CI green 14 of 14. TW-CI did not fire.
- **T128, the P1′ checkpoint** (`.aod/results/architect-374-p1-pr2.md`): APPROVED_WITH_CONCERNS. PR 2 can enter W5′, and nothing blocks.
  - All six fixes landed as ruled, with no drift from ADR-050 or the contracts.
  - P1-1 (LOW) goes to T136: the system-design README's snapshot row still says "for traceability".
- **T123 fired** at W4′'s end. The team-lead's re-projection put the plan basis at T0 + 15.10, against the T0 + 15.0 bound, and the measured basis at about T0 + 7.2. The PM ruled S1P-PM13 to S1P-PM17 (`.aod/results/product-manager-374-pr2-bound.md`), folded into tasks.md under "W4′'s re-projection and the PM's ruling":
  - **The measured basis governs** through T138. The bound stays frozen at T0 + 15.0.
  - **Re-trip:** above T0 + 8.2 measured, or above T0 + 15.0 on either basis, PR 2 goes back to the PM before the next wave.
  - **Live-run wall clock counts as work**, at 8 hours per eng-day.
  - T133 and T138 record both bases, with the session's wall clock behind the measured figure.
  - No scope moves for timeline. Fallback (b) is not the default; TW-W and TW-D decide it.
- The local suite fails one case only: the deep-JSON case in `test_tachi_parsers.py`, which fails on Python 3.12 alone. It is pre-existing, tracked as #442, and not a gate item.

## State

- **TW-N3: ARMED.** N3 has not merged. `main` is `38398ae`, which this branch now contains.
- **The board:** #374 is in Build. This session made no board writes.
- **Private results:** the four `.aod/results/*374*` files from this session are gitignored. Copies are in the main checkout's `.aod/results/`, because the scratch worktree can be wiped.
- **The worktree:** this session's linked worktree was under its scratchpad, and may be gone. If `git worktree list` shows it as prunable, run `git worktree prune`, then add a fresh worktree for the branch.

## Next Actions: W5′ (lane L′, two sessions; agent-assignments.md row W5′)

1. **Resume `/aod.build 374`** on PR 2's branch, in a linked worktree. Never switch branches in the main checkout (H9). Seed the board cache before any AOD board command (#464). The live runs drive Claude Code sessions through tmux (the delegated manual-session practice), and Chromium has to run outside the macOS sandbox for the PDF run.
2. **T129:** set up the scratch adopters. Record the adopter's `python3 --version` (W-5).
3. **Session one:** T130, then T131 (TW-L1, TW-L3, TW-CTX, the SC-3 census, the Phase 2 dispatch durations).
4. **Session two:** T160 first (the watch's live demonstration, with TW-W decided in advance), then T145, then T132. T161 runs only on TW-W's or TW-D's disposition.
5. **T133:** the W5′ gate. It records both bases and checks S1P-PM14's re-trip point. T134 runs only on a return.

## W5′ watch items (T128, W-1 to W-7)

- **W-1:** the two-way envelope fails the whole run if the live orchestrator leaves out any inventory component's dispatch row, an external entity with empty lists included. In T130 and T131, record the dispatch-row count against the inventory count. A miss is an agent off its contract (TW-L2): file a follow-up, and never relax the check.
- **W-2:** in at least one run (T132's smoke is the cheap place), give an architecture file with another name. Confirm that Step 1.4 prints `{output_dir}/architecture.md`, and that every brief's `inputs.architecture` is that path.
- **W-3:** in the SC-3 census, note any exit that hit an "anything else" row, and confirm the model followed the row and didn't improvise.
- **W-4:** count `section6:mismatch` warnings per run. Check each against D2's order before calling it an agent error (P1-2, F-5).
- **W-5:** #442 applies on Python 3.12 or later. It isn't a gate item.
- **W-6:** if N3 merges during W5′, merge `origin/main` at the next wave boundary, never during a live run, with KB 18's check. Then re-check the P-9 sections before W6′.
- **W-7:** the fix pass touched none of the Phase 2 watch's text or code. T160's checks and the TW-W and TW-D dispositions stand as set.

## Notes for W6′

- **T136's follow-ups** add, besides those listed at W2′'s and W3′'s close:
  - F-1 to F-5 from `architect-374-w4-rulings.md`: the chain-outcome readers' capped read and wording; `walk_out`'s directory links; restoring the same bytes that were checked; Mermaid directives in tree source; the check's helper hygiene;
  - P1-1's README row.
- **T135's notes:**
  - item 1 says "every key that no contract names" for `threats.sarif`, then lists the old generator's 7 and the example files' 10 (S1P-A133);
  - no delivery date (S1P-PM17).
- **Earlier items still stand:** the batch stages stay unbounded (S1P-PM11); `fail` restores pre-images; the PDF Scope page outcome line (PM-T3); the report agent loses the `Agent` tool (D14); #443's bookkeeping; the root platform-neutral report agent and the adapter SARIF guides (from W3′'s notes).
- **Delivery (T138):** a `fix(374):` title; `--match-head-commit`; an explicit squash subject and body; "Refs #443" only; only PR 2 closes #374. S1P-PM14's check comes before the merge.
