# Session continuation: Feature 488, PR 2 from W4′ to W5′

**Generated:** 2026-12-23, at the close of W4′ (T076 to T080, with T079a).
**Branch:** `488-detection`, draft PR #500, titled `fix(488): detection rules for likelihood, delta and labels` ("Closes #488"). 94 tasks are done. T081 to T084 remain (W5′).
**W5′'s base:** the records commit on top of `30dc8b06` (the fix wave), pushed with it in W4′'s one push. The local gate is green at `30dc8b06` (`test-results/gates.md`, W4′).

## Next Actions (W5′)

0. **Check CI on W4′'s push**, bound to its head SHA. Every workflow must pass before T083.
1. **T081 (PM):** finish `release-notes-pr2.md` with T076's and T077's numbers, as `tasks.md` T081 and `test-results/rulings-pr2.md` ("Lines for T081") list them:
   - SC-5's published variance: 0 and 0 on L5's input, which has one agent, so patterns weren't exercised;
   - SC-4(b) as a known limit;
   - the pass's cost (18 candidates, 8 dispatches, the longest 25.5 s, about 25,000 tokens of context);
   - the likelihood shift, said plainly (HIGH from 15 to 17% to 47 to 55% on L5's input);
   - rulings 51, 52 and 56 in the PM's words;
   - the end marker before a closing fence (ruling 63);
   - the refusal of a baseline that names over 2,000 components (ruling 58).

   Show the maintainer, beside M-4: S-15's three RESOLVED texts, the description limit on `AGP-` findings, the RESOLVED and NEW pair, ruling 36, and the PM's three escalations (below). Copy the notes into the PR body.
2. **The maintainer decides** on the escalations, and gives the go-ahead to merge.
3. **T083 (devops):** check H10, confirm the title starts with `fix(488):` (it does), squash-merge, and confirm that the release-please PR opens. If it doesn't, push a marker commit. Don't name #397 in the squash body: release-please turns "Refs" into "closes".
4. **T082 (architect), after T083:** set the amendments' status with the merge SHAs. This lands on `main` in the deliver-stage docs commit.
5. **T084 (devops), under H11:**
   - tick N9 to N11 on #397;
   - comment on #364, #424 and #477;
   - file the zone-keyword substring issue and the model-theft floor issue;
   - file W4′'s follow-ups, with the public titles from `rulings-pr2.md` and the triage. They are F-A (the wave watch never ran), F-B (a reword-only line for SC-4(b)), F-C (the ID map folds NEW findings into carried ones), F-D (the likelihood shift on more inputs), EE-1 with CK-6 (a damaged baseline row's level), the caps sized for JSON escapes, and RV-4, folded into #492 (retitle it).

## What W5′ needs to know

- **The PM's escalations to the maintainer** (`rulings-pr2.md`, "Escalated to the maintainer"):
  - **L6-4 / F-C:** on a baseline run, the model's ID map can file a new threat under a carried ID, and that threat then isn't reported. It is on `main` before PR 2. The PM wants F-C first among the follow-ups.
  - **L6-2 / F-A:** no wave watch ran in L6, so F-374's wave deadline was never armed. All three calls came back with the harness's "This call has not run, because a message for you came first". It may depend on the Claude Code version.
  - **The likelihood shift:** shown, not reopened.
- **T080 wasn't run.** The PM ruled its condition unmet. TW-L's attempt 2 for L6 is unused.
- **Ruling 63 has no live check yet.** F-A's live run checks it, and the end markers.
- **SX-4's derivation (ruling 60)** refuses a code-written run file that differs from what its command makes. Three test modules stub it in their own copy of the stage script, because they hand-write those files.
- **A behavior change from SX-4:** without a pinned baseline, `agp.json` is made again from the file that `baseline.source` names. If that names no file but `agp.json` was made over a baseline, the `threats-md` plan now exits 2 where it used to warn.
- **The adapter copy** of `tachi.threat-model.md` has been stale since the `tachi.*` rename. That is outside this PR.
- **Pre-existing, outside CI:** `test_llm10_unbounded_consumption_enrichment.py`'s two line-count caps.
- **Under load:** two image tests of `test_extract_report_data.py` time out when the four suites run at once. Re-run the module alone before calling it red.

## Later

- `/aod.deliver 488` after T083, then `/aod.document`.
- **Worktrees to remove** (all clean) with `git worktree remove`: W3′'s (`488-w3-*`, `488-g3-*`) and W4′'s (`488-w4-a`, `488-w4-b`, `488-w4-c`, `488-g4-*`). The lane tips are pinned as `refs/488/w4-a`, `refs/488/w4-b` and `refs/488/w4-c`.
- **The live adopters and transcripts** of L5 and L6 stay in the run folder until the release notes are final.
