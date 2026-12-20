# Session Continuation: F-374 PR 2 (Track O), from W5′'s first session to FX″ and session two

**Generated:** 2026-12-19, at the close of W5′'s first live session.
**PR 1:** delivered as `d03ee9a` (v4.48.5).
**PR 2:** branch `374-pipeline-resilience-track-o`, draft #425 (base `main`).
- The push of `86a791d` (T163's fix) is CI-green, 7 of 7 workflows.
- This handoff's commit and the records before it are pushed with it (see "State").
- **Tasks:** 150 done, 26 open. The open ones are T071 (conditional), W5′'s session-two and session-three runs, FX″ (T164 to T175), T176, T133 and W6′.
- **PR 2 does not merge as built.** The PM's T134 ruling is Path A: C-1 lands before merge (tasks v1.7).

## Completed in session one

- **T129** (`test-results/w5-setup-pr2.md`). Three adopter templates hold the branch build. Section 10 is the offline end-to-end run on the adopters' Python 3.14.4: 145 of 145 checks, and 1,297 of 1,297 outputs identical to 3.12. Section 11 records the orchestrator's seven decisions: bash for every session, the PDF input and its chains fallback, R-27's trio, T145's launch, the profile, and PyYAML.
- **T130's attempt 1** (`live-threat-model-default.md`): FAIL, Step F `unrecoverable-batch`. A report ended with `TACHI-END` if and only if its agent had read `finding-format-shared.md` (31 of 78), so 47 dispatches recorded `no_end_marker`. The architect ruled it a shipped-code defect (S1P-A140 to S1P-A145).
- **T163, the TW-L2 fix** (`8652673`; `w5-fixes-pr2.md`). The fixed dispatch line now sends every threat agent to "Ending Your Report", defined once as `tachi_parts.FIXED_PROMPT`. No agent spec changed (F-142).
- **T130's attempt 2** (`live-threat-model-default-a2.md`): PASS on US-1b #4, US-2 #1 and US-4 #6, with 512 open findings.
  - Phase 2: 14 of 14 dispatches read the file and ended with the marker, with 0 re-dispatches.
  - **TW-CTX fired:** the orchestrator's context peaked at 812,876 tokens.
  - **Not claimed:** SC-3 and US-1b #1 (S1P-PM23, S1P-PM24).
  - The host slept after Step 2.10, and one `continue` printed Step 3. Nothing re-ran.
- **T131, part 1** (`live-threat-model-max.md`): FAIL. The orchestrator ran out of context at 968,569 tokens in Phase 4, with 60 of 64 threats-md parts written.
  - **It wasn't a max run:** `--effort max` alone set only the main session, and the orchestrator and every agent ran at medium. So it doesn't count as a max attempt (S1P-A146, S1P-PM25).
  - What it showed: the default-effort fixture run sits at the orchestrator's ceiling. The contract-following run dies, and attempt 2 passed only by departing from the contract (S1P-A148).
- **T131, part 2** (`live-security-report.md`): PASS. A 448-page PDF with the Attack Chain Analysis page (FR-K4.4, US-2 #6), built on attempt 2's run. PyYAML went on `PYTHONPATH` as a recorded deviation.
- **The rulings:**
  - the architect's S1P-A146 to S1P-A162: CHANGES_REQUESTED, with the cure C-1;
  - the PM's S1P-PM18 to S1P-PM28: Path A, scope unchanged, the bound re-projected to about T0 + 9.2 measured, and the re-trip point moved to **T0 + 10.2**;
  - the team-lead's fold-in into tasks v1.7 (`528e7c7`): FX″ (T164 to T175), T176, the T132a/T132b split, and SC-3's new wording in spec.md.

## State

- **TW-N3: ARMED.** N3 has not merged, and `main` is still `38398ae`.
- **The board:** #374 is in Build. This session made no board writes.
- **Private results**, gitignored, with copies in the main checkout's `.aod/results/`:
  - `architect-374-w5-rulings.md` and `architect-374-w5-rulings-2.md`;
  - `product-manager-374-w5-pr2.md`.
- **Private run material** is in the F-374 run root:
  - the templates `w5p2-*` and `w5p2b-*`, and the live clones, kept as evidence and never reused;
  - the censuses;
  - durable copies of the measurement helpers in `w5p2-helpers/`.

  The run root's `w5p2-paths.md` lists every path and launch line.
- **The worktree** is under an earlier session's scratchpad, and may be wiped. If `git worktree list` shows it as prunable, run `git worktree prune` and add a fresh worktree for the branch.

## Launch rules from session one (S1P-A159, S1P-PM21, S1P-PM25)

- **Pin Claude Code 2.1.331.** Run the versioned binary directly with `DISABLE_AUTOUPDATER=1`. The launcher's link has moved to 2.1.353, and ADR-050's report frame is recorded on 2.1.331. Moving the pin is a decision for the architect, not something to do mid-matrix.
- **Max effort:** set `CLAUDE_CODE_EFFORT_LEVEL=max` *inside* the clean-environment launch line, and pass `--effort max` too. Check one subagent transcript's `effort` within the first minutes. A run at the wrong effort is not an attempt.
- **Default effort:** `--effort medium`. Every session uses `SHELL=/bin/bash`, and the PDF session runs without `--settings`.
- **Keep the host awake** (`caffeinate`) for the whole of each run.
- **One live run per fresh clone.** Baseline detection takes the newest sibling run directory.

## Next Actions

1. **Resume `/aod.build 374`** in a linked worktree. Never switch branches in the main checkout (H9). Seed the board cache before any AOD board command (#464).
2. **Session two (S1P-PM27), on the current build, in T145's adopter (`w5p2-watch`):**
   - **T160 first**, the watch's live demonstration, with TW-W decided in advance. If T161 fires, it lands before C-1's lanes CS, OT and ADR start, because they share files.
   - **Then T145**, the planted truncation.
   - **Then T132a**, the typed-agent stop.
3. **FX″, beside session two** (`agent-assignments.md`, the FX″ rows):
   - **Start at once:** CP (T165), J (T167, which starts on T165's commit) and F (T169).
   - **Wait for T160's TW-W result:** CS (T166 → T170 → T171), OT (T168 → T172) and the architect's T164.
   - **At the end:** T173, T174 (gate and push), then T175 (the re-projection against T0 + 10.2, and the next handoff).
   - At most five senior-backend-engineer lanes run at once.
4. **Session three, on the final build:**
   - **T176**, the post-cure default run: S1P-A160's checks, a peak of 800k or less, no overflow and no compaction. It claims US-1b #1.
   - **T131's part 1**, a real max run.
   - **T132b**, R-27's smoke runs.
   - **Then T133**, the gate. It records both bases and the wall clock behind them, and audits whether any of T129's setup ran between 13:52 and 15:30 (S1P-PM19).
5. **W6′:** T136, T135, T137, T138, T139.

## Watch items carried

- **W-1 to W-5** stand. In session one, W-1 (25 dispatch rows for 25 components), W-2 (`inputs.architecture` is `{output_dir}/architecture.md`), W-3 and W-4 (0 `section6:mismatch`) all held on attempt 2.
- **W-6:** if N3 merges, merge `origin/main` at a wave boundary, never during a live run, with KB 18's check.
- **New: watch the main session for host sleep.** An "API Error: your computer went to sleep" message is an infrastructure interruption, not an attempt.
- **New: Dependabot.** The push reported 29 alerts on `main` (5 critical). They predate this work and aren't PR 2's. Flag them to David.
