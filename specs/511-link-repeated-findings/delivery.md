# Delivery Document: Feature 511 — Link a NEW Finding That May Repeat a Carried One

**Delivery Date**: 2026-12-28 (merged and released); closed 2026-12-29
**Branch**: `511-link-repeated-findings`, stacked on `502-baseline-match-by-code`
**PR**: #513 → `80d55d7d`, released in v4.48.10 (release PR #514 → `8f7c9f53`)

Feature 502 shipped in the same release and closes with this one. It has its own record: [`specs/502-baseline-match-by-code/delivery.md`](../502-baseline-match-by-code/delivery.md).

---

## What Was Delivered

- **Links to likely repeats** (US-1). On a run with a baseline, Section 8 of `threats.md` and the threat report list each NEW finding that may repeat a carried one, as in "`S-21` may repeat `S-10`".
- **A split of the NEW count** (US-1). One line says how many NEW findings have a link, how many have none, and how many weren't checked. The run's closing message prints it too.
- **A link changes nothing else** (US-2). Findings, IDs, statuses, ratings and alerts are the same with links and without them, and a test compares every reader's output. `threats.sarif` gains one property, `may-repeat`, and no fingerprint changes.
- **Published error rates** (US-3). The release notes say how often a link was wrong, how many repeats were missed, and how many links point at a partial overlap. The report tells the reader to read both findings.
- **A run never fails because of links** (US-4). Code checks every proposed link and leaves out the ones that break a rule. If the step fails, the run goes on and the report says that links weren't proposed.

---

## How to See & Test

1. **Upgrade** an adopter project: update the tachi clone to v4.48.10, run `<tachi-repo>/scripts/install.sh` from the project root, and restart Claude Code.
2. **Run with a baseline.** Run `/tachi.threat-model` on a copy of `examples/agentic-app`, with its shipped `sample-report/threats.md` as the baseline.
3. **Read Section 8 of `threats.md`.** Confirm that the line under the Finding Lifecycle table adds up to the NEW count, and that `### Possible Repeats` lists the links. The closing message has the same line.
4. **Check `threats.sarif`.** Confirm that `may-repeat` is on exactly the linked findings.
5. **Run without a baseline.** Confirm that there is no split line, no table and no `may-repeat`, and that no link agent runs.
6. **Print the measurement:** `python3 specs/511-link-repeated-findings/test-results/spike/recount.py`.
7. **Offline tests** (in a scratch clone, never the main checkout): `python -m pytest -q tests/scripts/test_repeat_links.py tests/scripts/test_links_change_nothing.py`.

---

## Delivery Metrics

| Metric | Value |
|--------|-------|
| Estimated Duration | 2.1 eng-days at the define stage (floor 1.25, ceiling 3.7), and 0.70 at the tasks stage. An eng-day is 7.1 hours of attention |
| Actual Duration | 1 day (2026-12-28). About 0.49 eng-days, projected at the end of W4: 60 minutes for the plan stage and 148 for the build |
| Variance | Under both estimates. The first version of the link agent's text met its targets, so nothing had to be tuned, and the fix wave held one change |

---

## Surprise Log

None. The maintainer reported no surprise (2026-12-29).

---

## Lessons Learned

| Category | Lesson | KB Entry |
|----------|--------|----------|
| Process improvement | Before you build on a model's judgment, set targets and score a frozen prompt on held-out cases. Then still read the live output: the lost row details and the misleading closing message showed up only there | Entry 31 in INSTITUTIONAL_KNOWLEDGE.md |

---

## Feedback Loop

**New Ideas**: None from the retrospective. The follow-ups were filed during the build:

- #515 (high priority, next after #503): the report's rows leave out details of the agents' findings
- #516: `baseline-index` leaves out carried findings that sit in a split table
- #517: a refused ID map's problem list can be cut in the session
- #518: `close` doesn't report a linked directory under the run directory
- #519: stale agent and module counts in the docs

Evidence was added to #449, #468, #479 and #503.

---

## Source Artifacts

| Artifact | Path |
|----------|------|
| Specification | specs/511-link-repeated-findings/spec.md |
| Implementation Plan | specs/511-link-repeated-findings/plan.md |
| Task Breakdown | specs/511-link-repeated-findings/tasks.md (38/38) |
| PRD | docs/product/02_PRD/511-link-repeated-findings-2026-12-28.md (v1.1) |
| Contract | specs/511-link-repeated-findings/contracts/links.md |
| Design | Amendments to ADR-018 and ADR-050 (2026-12-28) |
| Release notes | specs/502-baseline-match-by-code/release-notes.md (version B) |

---

## Test Evidence

### Test Scenarios (Living Documentation)

#### Acceptance Criteria Coverage

| AC ID | Given/When/Then | Scenario(s) | Status |
|-------|-----------------|-------------|--------|
| — | N/A: the active stack pack (`knowledge-system`) declares no E2E test contract | — | — |

The acceptance criteria were checked by the offline pytest suites, CI and the live runs L1 to L3, not by Gherkin scenarios.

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

**Failure Details**: `stack-contract-lint.sh` exit 5: `stacks/knowledge-system/STACK.md` has no `aod-test-contract` block. The gate didn't run, which doesn't block delivery (skill Step 9a).

#### Final gates on `4e090034`, the merged tree (local, macOS)

| List | Passed | Failed | Skipped | Errors |
|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | 13523 | 0 | 1 | 0 |
| 3.9 floor | 13493 | 0 | 1 | 0 |
| `tachi-pytest.yml` gated (23 modules) | 878 | 0 | 1 | 0 |
| Other workflows (14 modules) | 476 | 0 | 2 | 0 |

**Build Summary**: coverage was 98.46% on `4c20a012`, the last code commit. All six workflows were green on #513's final head (`8299751c`), and every workflow is green on the release commit.

#### The measurement and the live reading

| Target | Limit | Result |
|---|---|---|
| Wrong links, held-out findings (SC-1) | 10% | 0% |
| Repeats with no right link, held-out findings (SC-2) | 30% | 0.7% (median of three runs: 1 of 137) |
| Non-repeats with a wrong link (SC-3) | 10% | 0% |
| Wrong links in live run L1 (SC-7) | 10% | 1.4% (1 of 73) |

AI readers made these judgments, on one example architecture. No person checked them.

#### Artifacts

| Artifact | Path | Summary |
|----------|------|---------|
| Measurement | test-results/spike.md, test-results/spike/ | Protocol, frozen text, verdicts and the recount script |
| Gates | test-results/gates.md | Every gate and CI run, and the merge record |
| Live runs | test-results/live-L1.md, live-L2.md, live-L3.md | All pass. L2 ran twice, for the closing message |
| Readings | test-results/reading-L1.md, reading-rows-L1.md | The links, and the rows against the agents' replies |
| Reviews | test-results/checkpoint.md, code-review.md, security-review.md | Nothing HIGH |
| Rulings | test-results/rulings.md, ready.md | The PM's rulings and the maintainer's confirmation |

### Manual Validation

The maintainer confirmed L1's report and the release notes on 2026-12-28, for both features, and gave the Definition of Done verdict on 2026-12-29.

Known limitations, shipped and disclosed in the release notes:

- **Rows lose detail.** In L1, 76 of 120 new rows left out a detail that could change the fix. #515.
- **Many links point at a partial overlap:** 12% to 42% by run in the measurement, and 35 of 73 (48%) in L1.
- **Nobody looked for missed repeats in the live run,** and a NEW finding is never compared with another NEW one.
- **The link step has no time limit.** #468.

---

## Documentation Updates

| Domain | Agent | Files Updated | Status |
|--------|-------|---------------|--------|
| Product | product-manager | 4 (PRD INDEX, PRD-502, PRD-511, OKRs) + BACKLOG.md regenerated | done |
| Architecture | architect | 5 (ADR-018, ADR-050, architecture README, tech stack, system design) | done |
| DevOps | devops | 2 (CI_CD_GUIDE.md, environment-variables.md) | done |

The init baseline fixture was regenerated for the three pages that it copies.

---

## Cleanup

- [x] Both PRs merged and released
- [x] All tasks complete (38/38, and Feature 502's 39/39)
- [x] No TBD/TODO added in docs
- [x] GitHub issues #511, #502 and #475 closed (`stage:done`)

**Feature 511 is now officially CLOSED.**
