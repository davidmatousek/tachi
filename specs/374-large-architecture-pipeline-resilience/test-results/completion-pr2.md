# T139: PR 2's completion report (W6′, gate G6)

**Date:** 2026-12-20. **Lane:** CO (orchestrator), W6′. **For:** the team-lead's sign-off before T138 (the merge).
**State:** PR #425 (draft, base `main`), not yet merged. Remote head `e5c69be1`; the worktree head `47afecf4` is one unpushed commit later (T135's notes and the bookkeeping drafts, records only). `main` is `38398ae0` and the branch contains it (0 behind, 304 ahead).
**Scope:** 465 files, +75,750 / -3,696 against `origin/main` (the three-dot diff, PR 2's alone). 304 branch commits; they squash to one.
**Parent issue:** #374. PR 2 closes it; PR 1 (#423, v4.48.5) shipped Tracks S and R.

Paths are relative to `specs/374-large-architecture-pipeline-resilience/test-results/` unless stated. Commit SHAs other than `38398ae0`, `e5c69be1` and `47afecf4` are branch commits and don't survive the squash.

## Result: PR 2 is ready to merge on the maintainer's go-ahead; four items wait on T138

| Question | Answer |
|---|---|
| Tasks | 176 of 179 are checked in tasks.md v1.9. The three open: T071 (conditional, never fired), T138 (the merge) and T139 (this report, done once the sign-off line below is filled) |
| T071 | Not fired. TW-CI never tripped: every PR 2 push ran green (39 runs complete and successful; the one run still in progress is on `e5c69be1`, section 4) |
| W5′ gate (M5b) | PASSES, nothing returned to T134 (`w5-gate-pr2.md`). TW-L1, L2, L3, CTX at the default, TW-W (a) and TW-D clear or ruled |
| Claims | US-1b #1 (default effort, final build), US-1b #4, US-1b #6, US-2 #1, FR-K4.4 with US-2 #6, US-4 #1, R-27 and the attack-tree-summary grounding. Not claimed: SC-3, US-4 #6, R-28 (section 3) |
| Unmet and stated so | R-28 (the report at maximum effort): both real max runs on the final build reached the orchestrator's context limit and failed cleanly. Carried by #469 |
| Freeze | `git diff --stat 81d1b475 HEAD -- scripts .claude adapters templates schemas` is empty at the worktree head. T138 repeats it on the merge head |
| `.aod/` | Unchanged between `38398ae0` and `47afecf4` (0 paths) |
| Bound | About T0 + 7.0 measured (band to 7.3) against the re-trip point T0 + 10.2 and the bound T0 + 15.0 (section 6) |
| Follow-ups | 13 new issues, #468 to #480, and comments on #428, #430 and #433 |

## 1. The tasks

Status key: **Done**; **Done, not fired** (conditional); **Open**.

| Phase and wave | Tasks | Status |
|---|---|---|
| PR 2 setup and rulings (W1′, ran inside PR 1's W2 and W3) | the second setup, the pre-state at the cut line, ADR-050 revs. 3 and 4 inputs | Done. `prestate-pr2.md` is frozen at `03a8f0d` (G1). W2′'s entry census (T155) re-bases the totals for T114, T098, T127 and T138 (`w2-entry-pr2.md`) |
| W2′: entry, code and the live spike | T151 to T155, T104 and the Track O code lanes | Done. The spike (`s9-spike.md`) ruled T090 |
| W3′: the pricing gate, G2′ (T122) | 13 tasks | Done. 2026-12-04, pushed `05d87d0`, 13 of 13 checks. The bound held (`bound-pr2.md`) |
| W4′ | T123 fired once and was ruled; T127's re-merge and coverage | Done. Pushed `d6770d0`, CI 14 of 14. T127: the merge of `main` is clean and byte-identical (384 of 384 paths); D16 coverage 98.14% against 80, the parser ratchet 85.9% against 44.9 (`ci-pr2.md`) |
| W5′: live matrix, FX″, FX‴ | T130 to T134, T145, T160 to T179 | Done. Session one (T130, T131 first draw, T163), session two (T160, T145, T132a, FX″ C-1 and ADR-050 rev. 4), session three (T176, T131 part 1, T132b, FX‴) and T133 |
| W6′ | T135 to T137 | Done. T135's notes and drafts in `release-notes.md`; T136 filed 13 follow-ups (`followups-pr2.md`); T137 regenerated the init baseline with the docs rows |
| W6′ | T138, T139 | T138 open (section 7). T139: this report |

Task counts are tasks.md's own checkboxes: 179 in all, 176 checked, 3 open. PR 1's 91 tasks are in the same file and counted in it.

## 2. Offline verification on the build

| Check | Result | Record |
|---|---|---|
| Offline end-to-end driver | **PASS.** 145 checks on Python 3.12.11 and 145 on 3.9.6 (the floor), 0 failed; 8 observations, no defect in shipped code; the deliberate-defect section shows the checks can fail | `offline-e2e-pr2.md` |
| Parser oracle | **PASS.** The extractors' decoded data is byte-identical across the two states, so no diff is unattributed | `parser-oracle-pr2.md` |
| Coverage (D16) and the ratchet | 98.14% against the 80% floor; `tachi_parsers.py` 85.9% against its 44.9% floor; no new skip | `ci-pr2.md` (T127) |
| FX‴'s targeted suites | 6,968 passed, 1 skipped, 0 failed. One failure in `test_tachi_parsers.py` (deeply nested JSON) fails the same way with the change stashed, so it predates it | `fx3-pr2.md` |
| R-27 smoke | **PASS** on the final build: 23 transcripts, 0 prompts, 0 denials, 0 tool errors, every write inside the runbook's section 5 | `w5-gate-pr2.md` section 7; `r27-smoke-pr2.md` |
| Permissions guard | prints the pre-state's lines unchanged (21 agents, C1 to C8) | `prestate-pr2.md` |

## 3. Live results and claims (from the W5′ gate, section 7)

| Claim | State |
|---|---|
| US-1b #1, `threats.md` joined from bounded parts | **Claimed** on T176 attempt 2 (`81d1b475`): 60 of 60 parts, 488 of 488 rows exact once, 408 of 408 carried rows equal to the baseline cell for cell, peak 647,632 with no overflow or compaction. Attempt 1 corroborates (59 parts, 474 findings, 407 of 407) |
| US-1b #4 | Stands, no regression: 221 inline trees equal the 221 Critical and High rows |
| US-1b #6, planted truncation | Claimed: part 1 cleared by 3 per-component replacements; part 2 failed loudly with `unrecoverable-batch` |
| US-2 #1 | Stands: one outcome line, `check` agrees |
| FR-K4.4 and US-2 #6 | Claimed: the PDF carries the Attack Chain Analysis page |
| US-4 #1 | Claimed: `agent not spawned`, 0 substitutes |
| Report grounding | Claimed **for the attack-tree summaries only** (221 of 221, then 20 of 20 on the final build). Not claimed: full grounding (17 of 23 non-tree dispatches read their whole input, #474) |
| R-27 | Claimed |
| SC-3 | **Not claimed** (S1P-PM30); #471 carries it |
| US-4 #6 | **Not met in the letter, not claimed**: one inline program ran in the orchestrator. #397's N4 stays unticked, its line naming #471 |
| R-28 | **Not met, not claimed** (S1P-PM45). Both max attempts overflowed at 949,908 and 965,864 before the report; the run failed cleanly with no outputs and the baseline untouched. A design limit (S1P-A176); #469 carries it. PRD-374's R-28 row isn't edited in PR 2 |

Trip-wires: TW-L1 clear (longest run 66.5 min, one usage window each); TW-L2 at 2 of 2 for both efforts; TW-L3 clear (512, 474 and 488 open findings, over 200); TW-CTX passes at the default (595,340 and 647,632, under 800k); TW-W (a) stands and T161 didn't fire; TW-D clear (longest Phase 2 dispatch 1,120 s against a 45 min line). Fallback: highest rate 1.0%, so no rate follow-up and nothing to the PM.

## 4. CI

| Item | Result |
|---|---|
| Push history | `gh run list` on the branch: 40 runs, 39 `success`, 1 in progress, 0 failed or cancelled. T071's trigger (the same gated failure red on two consecutive pushes) never occurred |
| The PR's current checks | 12 of 14 pass on `e5c69be1`; the two `pytest init.sh suite` legs (ubuntu, macos) are still pending as of this report. Passing: `f374-offline` (4 min 22 s), `f374-py39-floor`, `f374-macos`, `manifest-completeness`, `extraction-fidelity`, `report-posture`, permissions-verify, ORDERED_FRAMEWORKS fingerprints, MAESTRO layers, the mmdc preflight and both gitleaks scans |
| Not yet run | `47afecf4` is unpushed, so no CI has run on the head T138 will merge. T138 pushes it and reads CI on that SHA, and a records-only push still runs the full matrix (the path filters see the whole PR diff) |
| `push:[main]` | Not applicable until the merge. T138 checks it after |

## 5. Definition of Done

| Bar (tasks.md) | Evidence | Status |
|---|---|---|
| 1. Pushed to Production: squash-merged, the `fix(374)` patch release published, #374 closed | The merge and the release are T138's steps 4 and 5 | **Open until T138** |
| 2. Tested: every f374 job and gate green on the PR and on `push:[main]`; offline run and oracle recorded; coverage at or above the floors | Every push green (section 4), offline run and oracle recorded (section 2), coverage 98.14% and 85.9%. The head's final CI and `push:[main]` remain | **Met on the branch; closes at T138** |
| 3. User Validated: live matrix recorded with dispositions set in advance; R-27 recorded | W5′'s records and the gate's dispositions (section 3); R-27 PASS | **Met** |

## 6. Bound and timeline (S1P-PM13, S1P-PM17)

- **Measured basis: about T0 + 7.0** at T133 (band 7.0 to 7.3 with the audit's ceiling of 0.2 and about 0.1 of docs work), against the re-trip point T0 + 10.2 (S1P-PM19) and the bound T0 + 15.0. Margins about 3.2 and 8.0. T179's re-projection was T0 + 7.3 (band 7.2 to 8.3); the team-lead's figure governs at T138's pre-merge step.
- **Plan basis, recorded only:** about T0 + 19.55. It routes nothing (S1P-PM19). T138 must not read it as a trip. T133 proposed aligning the bound row's wording to "above T0 + 10.2 on the measured basis, or above T0 + 15.0 on the measured basis; the plan basis is recorded only".
- **Wall clock behind the measured figure:** session one 15:30 to 21:10 (5.7 h), session two and FX″ about 0.3 of their priced window, session three about 5.2 h (10:00 to 15:10) with two max runs of about 66 min inside it. The 8.8-day idle gap before W3′ is excluded by the PRD's eng-day definition.
- **TW-ESC lane clause:** no lane passed 50% over its budget (the highest ratio is X's, 0.83×, at T179, and none fired later).
- **Escalation points:** T123 fired once at W4′ and the PM ruled that the measured basis governs. Nothing in W5′ routed to the PM on time. No T0 + X figure is a calendar date outside the build records, and T135 states no delivery date.
- **TW-N3:** armed through every PR 2 gate. N3's fix has not merged; PR 2's merge of `main` at W4′ brought only #467 (an AOD-kit template update).

## 7. Departures from the plan

1. **FX″ and FX‴.** The plan had no fix waves in W5′. Session one's architect review returned CHANGES_REQUESTED on C-1 (the orchestrator's context at max); the PM ruled Path A (fix before merge), which added FX″ (T164 to T175) and ADR-050 rev. 4, then FX‴ (T177, T178) for the tree-source data cure and rule 3's text.
2. **T163.** Added under TW-L2's fix rule after T130's first attempt failed on the Phase 2 end marker.
3. **tasks.md ID gaps.** T153 is unused by design, and T132 split into T132a and T132b.
4. **Max-effort arrangement.** Session one's max draw ran at medium (the launch line missed `CLAUDE_CODE_EFFORT_LEVEL`) and counted against neither attempt budget (S1P-PM25); session three's two max attempts ran at max.
5. **Interrupted state.** One launch on a newer client closed before any command (T130 attempt 2); it isn't an attempt.
6. **No third attempt at either level** (S1P-PM38). The default claim rests on T176's two attempts; the max level is unmet, not retried.

## 8. For the team-lead

### What T138 does, and what it waits on

1. **Waits on the maintainer's go-ahead.** No merge, `gh pr ready` or issue state change before it.
2. **Push `47afecf4`**, then read CI on that SHA (all f374 jobs, both pytest legs, install-fidelity, gitleaks). Same-gated-failure-twice routes to T071.
3. **Freeze diff on the merge head:** `git diff --stat 81d1b475 HEAD -- scripts .claude adapters templates schemas` must be empty. A change on the `threats-md` path or in `orchestrator.md` comes to the PM.
4. **H11:** `main` equals `origin/main` by a full-tree diff, and the branch contains it. Today it does (0 behind); re-check at merge time, since `main` moved once during the build.
5. **Title and body:** `fix(374): large-architecture pipeline resilience, part 2 (Track O)`; the body states FR-E.17's last row, S1P-PM40's wording for US-1b #1 and clause 1 and 2 of the grounding figures (221 of 221; 17 of 23), and says "Refs #443" with no closing keyword for #443 or #356 in the title, body or squash message.
6. **After the merge:** confirm the release-please patch PR opens (else push the `fix(374)` marker), check `push:[main]` CI, then step 6 of T138: apply `release-notes.md`'s PR 2 section to the release and check it with `gh release view`.
7. **Bookkeeping (drafted in `release-notes.md`, "T138 post-merge bookkeeping"), applied only after the merge:** close #412; tick N12 on #397 and annotate N4 (left unticked, naming #471); one comment on #374; #356 and #443 stay open. Plain `gh` calls only.
8. **Then the tail issue** (draft below), with the merge SHA filled in.

### Cautions

- **The margin of G-3's size guard:** the largest tree-bearing report input measured 79,061 B against an 80 KiB (81,920 B) rule on T176's directory, about 3.5% headroom. The final-build runs passed it; a larger real run could cross it (#474's size guard).
- **Board hazard (PR 1's incident, #464):** file nothing through AOD scripts. T136's 13 issues and T138's comments use plain `gh`, and no board Status changed. Check the board cache before any later script.
- **The bound row's wording** (section 6) is T138's fold, not edited by this report.
- **Dependabot alerts on `main`** predate PR 2 and aren't its scope (flag to the maintainer).

### Sign-off

G6 asks the team-lead to sign off PR 2's delivery readiness. It doesn't cover the open items in section 9.

**STATUS: APPROVED_WITH_CONCERNS.** Team-lead, 2026-12-20 (6 items: 3 concerns, 2 nits, 1 carried risk; details in the team-lead's results file, `.aod/results/team-lead-374-completion-pr2.md`, gitignored).

1. **Merge only on a full green matrix on the exact merge commit.** The two pytest legs on `e5c69be1` were still running, and `47afecf4` has had no CI because it is unpushed.
2. **Push once.** `47afecf4` goes with this report's sign-off line and the bound row's wording fix (section 6). Ticking T138 and T139 waits for the post-merge commit, with `main` against `origin/main` re-checked first.
3. **Add the 13 new follow-ups (#468 to #480) to the project board with plain `gh`** before the tail issue links them. This doesn't block the merge.

## 9. What stays open

1. **T138:** the merge, the release and the bookkeeping (section 8). Nothing changes state before the go-ahead.
2. **The tail issue (T139's second half):** opened by T138's post-merge step, since it needs the merge SHA.
3. **R-28, SC-3, US-4 #6:** unmet, carried by #469 and #471.
4. **Live confirmation on the next large real-world run (SC-9):** tracked outside this feature.
5. **Follow-ups #468 to #480, and PR 1's #427 to #461:** all `stage:discover`, none blocking.

## Tail issue draft

Title: `[POST-MERGE] F-374 PR 2 (Track O): merge-time items`

Body:

```markdown
Opened at the merge of #425 (the second of #374's two PRs, squash-merged as <merge-sha>, released in v<version>). Each item is a single check or a note; none blocks the release.

- [ ] **Optional Code Scanning check with `threats.sarif`.** In a scratch repository, upload the generator's `threats.sarif` to GitHub Code Scanning, and confirm the alerts show one result per open finding, with the stable key and the `informationUri`. Adopters also remove the stale category-less upload once (release notes, item 1). The notes say "modeled from GitHub's documentation" until this check runs; if it does, update that sentence.
- [ ] **ADR-050's merge SHA.** Record <merge-sha> in ADR-050's Status line (revisions 3 and 4 land with this merge) and in its W6 entry.
- [ ] **#400:** the two Python 3.9 floor jobs (`f374-py39-floor` and the one #400 describes) consolidate into one when #396 rebases. Comment on #400 to say so.
- [ ] **PR 2's follow-ups.** Linked here so each has an owner:
  - #468: bound the scorer, controls, tree and report batch stages at the command layer (P1, first)
  - #469: max effort exceeds the orchestrator's context on a large baseline-aware system (R-28; P1)
  - #470: carry Section 4c's RESOLVED rows by reference (F-16)
  - #471: the orchestrator's own commands outside its contract, and SC-3 (F-12)
  - #472: Grep and Glob are not granted to an agent that holds Bash (F-17)
  - #473: `check-failed` for an orchestrator that returned nothing, and Step F's text (F-11)
  - #474: report inputs larger than one Read (F-18)
  - #475: Phase 3a's skipped similarity step (F-7)
  - #476: a cheaper Phase 2 re-dispatch (F-9)
  - #477: MAESTRO re-derivation on carried findings (F-13)
  - #478: threat-agent specs load the finding format late (F-6)
  - #479: Section 6's Total row isn't instructed (T132b)
  - #480: whether `fail` should refuse a `plan.json` that doesn't name itself
  - Updated by comment: #428 (renamed architecture source on the scorer commands), #430 (command-layer dispatch for Phase 2, P1 with #469) and #433 (report agents skip the mandatory reference reads)
  - Carried from PR 1: #432 (controls Sections 2 and 4 still model-authored), #427 to #461 otherwise
```

## Hygiene

- H1: no pytest, renderer or extractor ran for this report; it was written from the records, `git` and `gh` reads.
- H8, NFR-6: no absolute path, no real-world target name and no finding or report content. The fixture is synthetic.
- This lane wrote this file only. Nothing is committed or pushed; no issue was opened, edited or closed.
