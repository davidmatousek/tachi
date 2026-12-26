# Delivery Document: Feature 488 — Scoring and Delta Rules

**Delivery Date**: 2026-12-26
**Branch**: `488-scoring-delta-rules` (PR 1) and `488-detection` (PR 2)
**PR**: #489 (PR 1, Scoring → `dd9b0df4`, v4.48.8) and #500 (PR 2, Detection → `b9769ec5`, v4.48.9 via release PR #501)

---

## What Was Delivered

- **A CVSS score is its own vector's** (PR 1, US-1). The ±1.0 limit around a category's default is gone. The score is the vector's, before any asset-tag modifier.
- **Exposure follows the data** (PR 1, US-3). A component in a Trusted zone that receives data straight from an Untrusted source is scored as Semi-Trusted, with the reason beside the score. Trust labels are read strictly, and an unmatched label stands for Untrusted.
- **Each finding gets its own kind of score** (PR 1, US-2). A grouped finding no longer takes a score from a peer in another category.
- **The upgrade explains itself** (PR 1, US-4). Carried scores are corrected once, on the first run after the upgrade, and each correction is flagged with its reason. A difference that is only rounding is counted, not flagged.
- **One likelihood rubric** (PR 2, US-6). All 14 threat agents rate likelihood by the rubric in `severity-bands-shared.md`, and the risk level comes from likelihood and impact through the 3×3 matrix alone. On a baseline run, a calibration note compares new and carried findings once both groups hold at least 30.
- **Labels decided by code** (PR 2, US-7). Shipped rules assign MAESTRO layers and agentic patterns. The model no longer writes them. Generated `AGP-` findings follow the architecture: up to three can appear, and a carried one can be resolved.
- **A delta you can trust** (PR 2, US-5). Carried findings that a change in the architecture file touches are re-assessed by an agent, and can come back UPDATED or RESOLVED.

#397's N9, N10 and N11 shipped in PR 2. N13's bound and N17 (b) and (c) shipped in PR 1, and #414 closed with it.

---

## How to See & Test

1. **Upgrade** an adopter project: update the tachi clone, run `<tachi-repo>/scripts/install.sh` from the project root, and restart Claude Code.
2. **Scoring (PR 1).** Run `/tachi.risk-score` on a fresh copy of `examples/ascii-web-api`. Confirm that each CVSS score equals its vector's score, and that a Trusted component fed straight from an Untrusted source shows Semi-Trusted reachability with its reason.
3. **The one-time corrections.** Re-run `/tachi.risk-score` with the previous run as the baseline. Confirm that each changed score carries a flag and a reason, and that a second run on its own output moves nothing.
4. **Detection (PR 2).** Run `/tachi.threat-model` on `examples/mermaid-agentic-app`. Confirm that layers and patterns come from the shipped rules, and that the likelihood distribution follows the rubric.
5. **The re-assessment pass.** Run `/tachi.threat-model` on the `arch-change` fixture with its baseline. Confirm that the touched carried findings are re-assessed (UPDATED or RESOLVED), and read the closing summary's warnings and Notes.
6. **Offline suites** (in a scratch clone or the feature worktree, never the main checkout): the PR 1 and PR 2 module lists in `quickstart.md`. The gated subset is the module list in `.github/workflows/tachi-pytest.yml`; the coverage gate is `f374-offline` in `.github/workflows/tachi-install-fidelity.yml`.

---

## Delivery Metrics

| Metric | Value |
|--------|-------|
| Estimated Duration | 6.5 eng-days (the PRD's feasibility estimate, in attention-days; floor 4.0, ceiling 11.5). At the tasks stage the central was 8.6 (TW-0 fired; the maintainer kept full scope), and 6.1 when re-checked on PR 1's actuals at W0′ |
| Actual Duration | 5 days (2026-12-21 to 2026-12-26). PR 1 and the plan stage measured 1.0 attention-day against 3.8 planned |
| Variance | Under the estimate. PR 1 ran far under plan; PR 2 got no credit for that under TW-0, because detection depends on model behavior |

---

## Surprise Log

One test ID of 1,048,683 characters stalled CI. A `parametrize` value of `b"x" * (1024 * 1024 + 1)` in `test_tachi_stage.py` made `f374-py39-floor` cancel three times with no stored log, because GitHub's runner masks secrets in time quadratic in a line's length (actions/runner#4798). Neither the step's timeout nor the per-test timeout fired.

---

## Lessons Learned

| Category | Lesson | KB Entry |
|----------|--------|----------|
| Tooling insight | A test ID is also a CI log line. A job cancelled at its limit with no log and no step timeout fired points at the runner, not at pytest. Keep IDs short: `tests/conftest.py` now refuses any test ID over 32,768 characters at collection | Entry 29 in INSTITUTIONAL_KNOWLEDGE.md |

---

## Feedback Loop

**New Ideas**: None from the retrospective. The follow-ups were filed during the build: W2's #490 to #497, and W5′'s #502 to #509, with RV-4 folded into #492 (retitled). #397 has N9 to N11 ticked, and #364, #424 and #477 have comments.

---

## Source Artifacts

| Artifact | Path |
|----------|------|
| Specification | specs/488-scoring-delta-rules/spec.md |
| Implementation Plan | specs/488-scoring-delta-rules/plan.md |
| Task Breakdown | specs/488-scoring-delta-rules/tasks.md (99/99) |
| PRD | docs/product/02_PRD/488-scoring-delta-rules-2026-12-21.md (v1.3) |
| Contracts | specs/488-scoring-delta-rules/contracts/pr1-scoring.md, contracts/pr2-detection.md |
| Design | Amendments to ADR-018, ADR-020, ADR-026, ADR-031 and ADR-050; a note on ADR-047 |
| Release notes | specs/488-scoring-delta-rules/release-notes-pr1.md, release-notes-pr2.md |

---

## Test Evidence

### Test Scenarios (Living Documentation)

#### Acceptance Criteria Coverage

| AC ID | Given/When/Then | Scenario(s) | Status |
|-------|-----------------|-------------|--------|
| — | N/A: the active stack pack (`knowledge-system`) declares no E2E test contract | — | — |

The acceptance criteria were verified through the offline pytest suites, CI, and the live runs L0 to L6 (`test-results/live-*.md`), not through Gherkin scenarios.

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

#### Offline Totals (local scratch worktrees, macOS)

| Suite | PR 1 (`ec3f06ae`) | PR 2 (`30dc8b06`) |
|-------|-------------------|-------------------|
| F-374 list, 3.11 | 11,505 passed, 0 failed, 1 skipped; coverage 98.21% | 12,975 passed, 0 failed, 1 skipped; coverage 98.37% |
| F-374 list, 3.9 | 11,475 passed, 0 failed, 1 skipped | 12,945 passed, 0 failed, 1 skipped |
| `tachi-pytest.yml` gated list | 878 passed, 0 failed, 1 skipped | 878 passed, 0 failed, 1 skipped |
| The other CI jobs' modules | 474 passed, 0 failed, 2 skipped | 476 passed, 0 failed, 2 skipped |

**Build Summary**: no new failure and no new skip against the pre-state (`test-results/prestate.md`). Each run's count equalled pytest's collected count. CI was green at each merge: PR 1 12 of 12 at `3d85e2e2`; PR 2 7 of 7 at `af49c69c`. On `main` at `b9769ec5`, `tachi install fidelity` passed on its re-run, and `tachi pytest` was confirmed green before this closure landed.

#### Artifacts

| Artifact | Path | Summary |
|----------|------|---------|
| Gates and trip-wires | test-results/gates.md | Every gate per wave, with totals and deviations |
| Live runs | test-results/live-L0-control.md, live-L1.md to live-L6.md | L0 control on v4.48.7; L1 to L4 for PR 1; L5 and L6 for PR 2 |
| Offline end-to-end | test-results/offline-pr1.md, offline-pr2.md | SC targets met offline |
| Reviews | test-results/checkpoint-pr*.md, review-pr*.md, security-pr*.md | Architect checkpoints, code and security reviews |
| Rulings | test-results/rulings-pr1.md, rulings-pr2.md | The PM's dispositions of the live findings |

**Notes**: Unit and integration tests via pytest (scratch worktrees of the committed tip), plus live runs on tachi's examples and fixtures.

### Manual Validation

Known limitations, shipped and disclosed in the release notes (not claimed):

- **SC-4(b)**: not measured live (L6's "reworded" line also changed meaning). Follow-up #504 adds a line that is only reworded.
- **The ID map** can fold a NEW finding into a carried one, so a new threat goes unreported (L6-4, on `main` before PR 2). Follow-up #502, first.
- **The wave watch** didn't run in L6, so no deadline was armed (L6-2). Follow-up #503 records the Claude Code version.
- **The likelihood shift**: the HIGH-likelihood share on the agentic example rose from about 15 to 17% to 47 to 55%. Disclosed; #505 measures it on more inputs.

---

## Documentation Updates

| Domain | Agent | Files Updated | Status |
|--------|-------|---------------|--------|
| Product | product-manager | 3 (PRD INDEX, PRD-488, OKRs) + BACKLOG.md regenerated | done |
| Architecture | architect | 3 (architecture README, tech stack, system design) | done |
| DevOps | devops | 2 (CI_CD_GUIDE.md, environment-variables.md) | done |

The ADR statuses were set with both merge SHAs at T082, in this branch's first commit. The init baseline was regenerated for the substitution-target docs in the same commit (H3).

---

## Cleanup

- [x] Feature branches merged (`488-scoring-delta-rules` and `488-detection` live on in worktrees until their removal)
- [x] All tasks complete (99/99)
- [x] No TBD/TODO added in docs
- [x] Committed and pushed to `main` after H10, with the init baseline regenerated
- [x] GitHub Issue at `stage:done`

**Feature 488 is now officially CLOSED.**
