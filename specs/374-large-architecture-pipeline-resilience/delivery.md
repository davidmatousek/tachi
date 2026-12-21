# Delivery Document: Feature 374 — Large-Architecture Pipeline Resilience

**Delivery Date**: 2026-12-21
**Branch**: `374-large-architecture-pipeline-resilience` (PR 1) and `374-pipeline-resilience-track-o` (PR 2)
**PR**: #423 (PR 1, Tracks S and R → `d03ee9a`, v4.48.5) and #425 (PR 2, Track O → `491b291b`, v4.48.6)

---

## What Was Delivered

- **`/tachi.risk-score` and `/tachi.compensating-controls` run in batches** (PR 1). Each batch dispatches one typed agent, and the run resumes from the files on disk. The agents write judgment only. Shipped renderers compute every score and write all four output files, then read them back before replacing anything.
- **`/tachi.threat-model` writes large models in bounded parts** (PR 2). A shipped step joins `threats.md` from its parts and copies each finding carried from the baseline instead of having the model retype it. `threats.sarif` comes from a shipped generator, and the report is assembled from bounded parts. Each attack tree in the report is the same Mermaid source as its file.
- **Runs that can't finish stop with a named failure and remedy** instead of working around it: no stand-in agents, no code handed back, shipped scripts only. Typed `TACHI ... FAILED` / `NOT INSTALLED` stops leave the previous outputs in place.
- **Stable SARIF alert identity.** The scorer, controls and threat-model SARIF files carry tachi's own `primaryLocationLineHash`, with one alert per open finding. Finding IDs are no longer reissued.
- **The attack-chain outcome is recorded on every run** (`## Attack Chain Outcome`), and the report and PDF state it even when no chain was written.
- **Dispatch records and checks.** Each threat agent's dispatch leaves a record, which `check-threat-model.py` checks against `threats.md` before the run finishes.
- **Live result (US-1b #1, claimed).** A baseline-aware default-effort run of about 25 components and 488 open findings joined 60 of 60 parts. Every row appeared exactly once, and 408 of 408 carried rows matched the baseline cell for cell. The peak was 647,632 tokens, with no overflow.

---

## How to See & Test

1. **Re-install** in an adopter project: `<tachi-repo>/scripts/install.sh` from the project root, then restart Claude Code. Each command stops with `TACHI ... NOT INSTALLED` if a shipped file is missing.
2. **Threat model in bounded parts.** Run `/tachi.threat-model` (default effort) on a large architecture. Confirm that `threats.md` has `## Attack Chain Outcome`, and that `python3 scripts/check-threat-model.py <output-dir>` passes.
3. **Batched scoring and controls.** Run `/tachi.risk-score`, then `/tachi.compensating-controls`. Confirm one row and one SARIF result per open finding in `risk-scores.md`/`.sarif` and `compensating-controls.md`/`.sarif`.
4. **Loud failures.** Truncate a part file (or run with a missing typed agent) and confirm that the run prints `TACHI <STAGE> FAILED` with the batch, a remedy and the kept plan directory, and that the earlier outputs are untouched.
5. **Offline suites** (in a scratch clone, never the main tree): `python3 -m pytest tests/scripts tests/schemas --timeout=1080`. The gated subset is the module list in `.github/workflows/tachi-pytest.yml`.
6. **Live evidence**: `test-results/w5-gate-pr2.md` (the claims ledger) and `test-results/completion-pr2.md` §3.

---

## Delivery Metrics

| Metric | Value |
|--------|-------|
| Estimated Duration | 1-2 days (the maintainer's original estimate; the tasks-stage bound was T0 + 15.0 days from 2026-11-22) |
| Actual Duration | 4 weeks (30 days, 2026-11-21 to 2026-12-21; PR 2 measured about T0 + 7.0 engineering days, plus an 8.8-day idle gap before W3′) |
| Variance | Over by about 28 days against the original estimate. Against the tasks-stage plan, PR 2 finished well inside its T0 + 15.0 bound on the measured basis. Calendar time ran long because of the two late fix waves (FX″, FX‴) and the idle gap. |

---

## Surprise Log

Defects surfaced only in the final live runs on the final build. Check 8 read 0 of 217 attack trees (a shipped-design defect, S1P-A163), and the orchestrator overflowed its context twice at max effort (949,908 and 965,864 tokens). That cost two unplanned fix waves (FX″ T164–T175, FX‴ T177–T179) and doubled the timeline.

---

## Lessons Learned

| Category | Lesson | KB Entry |
|----------|--------|----------|
| Process improvement | Offline tests and CI can't stand in for a full live run on the final build. Plan one priced fix wave plus a re-run after the last live run, rather than treating that run as the close-out gate. When a limit is out of reach, record it with a follow-up instead of retrying. | Entry 28 in INSTITUTIONAL_KNOWLEDGE.md (PR 1's lesson is Entry 27) |

---

## Feedback Loop

**New Ideas**: None from the retrospective. PR 2's follow-ups were already filed at W6′ as #468–#480, and the merge-time items are in the `[POST-MERGE]` tail issue #482 (PR 1's tail: #463).

---

## Source Artifacts

| Artifact | Path |
|----------|------|
| Specification | specs/374-large-architecture-pipeline-resilience/spec.md |
| Implementation Plan | specs/374-large-architecture-pipeline-resilience/plan.md |
| Task Breakdown | specs/374-large-architecture-pipeline-resilience/tasks.md (v1.9, 179/179) |
| PRD | docs/product/02_PRD/ (PRD-374 v1.3) |
| Design | ADR-050 (rev. 4) |
| Release notes | specs/374-large-architecture-pipeline-resilience/release-notes.md |

---

## Test Evidence

### Test Scenarios (Living Documentation)

#### Acceptance Criteria Coverage

| AC ID | Given/When/Then | Scenario(s) | Status |
|-------|-----------------|-------------|--------|
| — | N/A: the active stack pack (`knowledge-system`) declares no E2E test contract | — | — |

The acceptance criteria were verified through the offline pytest suites, CI, and the live-run claims ledger (`test-results/w5-gate-pr2.md`, `test-results/w5-gate-pr1.md`), not through Gherkin scenarios.

### Execution Evidence

#### E2E Validation Gate

| Field | Value |
|-------|-------|
| Status | error |
| Gate Mode | hard |
| Gate Result | skip |
| Tests Passed | N/A |
| Tests Failed | N/A |
| Tests Skipped | N/A |
| Duration | N/A |

**Failure Details**: `stack-contract-lint.sh` exit 5: `stacks/knowledge-system/STACK.md` has no `aod-test-contract` block. The gate did not run, which is non-blocking per Step 9a.

#### Build-Wave Test Results

| Wave | Passed | Failed | Skipped | New failures | Status |
|------|--------|--------|---------|--------------|--------|
| wave-00 | 1730 | 34 | 5 | 0 | pass |
| wave-01 | 4214 | 35 | 38 | 0 | pass |
| wave-02 | 5834 | 34 | 30 | 0 | pass |
| wave-03 | 7266 | 34 | 25 | 0 | pass |
| wave-04 | 7597 | 34 | 25 | 0 | pass |
| wave-05 | 7599 | 34 | 25 | 0 | pass |
| wave-06 | 7656 | 34 | 25 | 0 | pass |

**Build Summary**: no regressions and no new failures in any wave. The 34–35 failures are the pre-existing out-of-gate set (KB: the real gate is the module subset in `tachi-pytest.yml`). These wave files cover PR 1's build waves. PR 2's CI history is in `test-results/ci-pr2.md`: green on every push, with the final push at 7 of 7.

#### Artifacts

| Artifact | Path | Summary |
|----------|------|---------|
| Wave results | test-results/wave-0{0..6}/results.json | Per-wave pytest totals (above) |
| Claims ledgers | test-results/w5-gate-pr1.md, test-results/w5-gate-pr2.md | Live-run claims and their state |
| Completion reports | test-results/completion-pr1.md, test-results/completion-pr2.md | Team-lead sign-off records |
| Live runs | test-results/live-*.md | Default- and max-effort runs per stage |

**Notes**: Unit and integration tests via pytest (scratch clones of the committed tip), plus live runs on a large real-world architecture.

### Manual Validation

Known limitations, shipped and accepted by the PM (not claimed):

- **R-28**: at max effort, a system of this size overflows the orchestrator's context (2 of 2 attempts). Design limit; follow-up #469.
- **SC-3 and US-4 #6**: not claimed; follow-up #471.
- **Report grounding**: claimed for the attack-tree summaries only; non-tree grounding is follow-up #474.

---

## Documentation Updates

| Domain | Agent | Files Updated | Status |
|--------|-------|---------------|--------|
| Product | product-manager | 4 (PRD INDEX, PRD-374, User Stories, OKRs) + BACKLOG.md regenerated | done |
| Architecture | architect | 4 (ADR-050, architecture README, tech stack, system design) + its init-baseline mirror | done |
| DevOps | devops | 2 (CI_CD_GUIDE.md, environment-variables.md) | done |

---

## Cleanup

- [x] Feature branch deleted (remote `374-pipeline-resilience-track-o` and the merged local branches; the branches checked out in build worktrees wait for their worktree removal)
- [x] All tasks complete (179/179)
- [x] No TBD/TODO in docs
- [x] Committed and pushed (with the init baseline regenerated for the three substitution-target docs)
- [x] GitHub Issue closed (`stage:done`)

**Feature 374 is now officially CLOSED.**
