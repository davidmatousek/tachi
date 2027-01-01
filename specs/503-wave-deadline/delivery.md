# Delivery Document: Feature 503 — A Stuck Threat Agent Can't Hold a Run

**Delivery Date**: 2027-01-01 (merged, released and closed on the same day)
**Branch**: `503-wave-deadline`. The close-out records came from `503-close-out`
**PR**: #521 → `ebe8cf33`, released alone in v4.48.11 (release PR #522 → `44894db1`)

---

## What Was Delivered

- **The time limit for a stuck agent works in `claude -p`** (US-1). A threat agent that never returns is timed out at its wave's deadline, in all three kinds of wave: the threat analysis, the coverage-gap checks and the re-assessment. The run then goes on by the unchanged retry rules, or ends with the unchanged error.
- **A long `claude -p` run is no longer stopped after 10 minutes** (US-2). The command now waits for its orchestrator inside the call, so Claude Code's limit on background work doesn't end the run. Three ordinary runs completed whose analysis took 13 to 25 minutes.
- **A slow agent isn't mistaken for a stuck one** (US-2). On the large system at maximum effort no agent was timed out by mistake. The longest wave took 552 s of its 5,400.
- **The run's own result is printed last** (US-1). A report from an agent that returns after the run has ended changes nothing. The command prints its summary or its error again, word for word.
- **Release notes that say what is bounded** (US-3). They name the affected releases, correct what the notes of v4.48.6 and v4.48.9 said, give the longest wait (about 4.5 hours for one agent), and list what was tested, what wasn't and which stages still have no deadline (#468). The two earlier releases each got a correction line, with the maintainer's agreement.
- **Nothing else changed.** Both deadlines (90 and 30 minutes), the 16-agent limit, the retry rules, the record format, the error text and every report file are as they were.

---

## How to See & Test

1. **Upgrade** an adopter project: update the tachi clone to v4.48.11, run `<tachi-repo>/scripts/install.sh` from the project root, and restart Claude Code. If you set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` for tachi, remove it.
2. **Run unattended:** `claude -p '/tachi.threat-model docs/security/architecture.md' --permission-mode auto`. Confirm that the printed result contains `THREAT MODEL COMPLETE` and that the output folder has `threats.md`, also when the analysis takes longer than 10 minutes.
3. **Read the records.** The output folder's `.tachi-build/records/` has one file for each agent. On an ordinary run none of them says `timed_out`.
4. **From a script, read the printed result and not the exit code.** A failed run prints `TACHI THREAT-MODEL FAILED`, and its exit code was 0 in our tests.
5. **Read what is bounded:** sections 4 and 5 of the v4.48.11 release notes, and "A stage that has hung" in `docs/guides/ISOLATED_OPERATION_TACHI.md`.
6. **Offline tests** (in a scratch clone, never the main checkout): `python -m pytest -q tests/scripts/test_wave_wait.py`.
7. **The released version's own live run:** `specs/503-wave-deadline/test-results/live-release.md`.

---

## Delivery Metrics

| Metric | Value |
|--------|-------|
| Estimated Duration | 0.96 eng-days at the define stage (floor 0.52, ceiling 2.00), and 0.88 at the tasks stage (floor 0.49, ceiling 1.81). An eng-day is 7.1 hours of attention. The limit was 1.6 eng-days or 2027-01-08 (M-5) |
| Actual Duration | 2 days from the branch to the release (2026-12-30 to 2027-01-01). About 0.63 eng-days, projected at the end of W3, with 0.41 spent by then |
| Variance | Under both estimates. Ready on 2026-12-31, against a planned 2027-01-05. The live runs needed no repair of a script, an agent or a command, so the fix wave held wording only |

---

## Surprise Log

None. The maintainer reported no surprise (2027-01-01).

---

## Lessons Learned

| Category | Lesson | KB Entry |
|----------|--------|----------|
| Process improvement | When a defect sits in the platform's behavior, try the proposed fix in each kind of session before you write the spec. The probes showed that the issue's own fix bounds nothing, and the reading of past runs found the 10-minute stop, which the issue didn't name | Entry 32 in INSTITUTIONAL_KNOWLEDGE.md |

---

## Feedback Loop

**New Ideas**: None from the retrospective. The follow-ups were filed during the build:

- #523 (high priority): `claude -p --bare` doesn't load tachi, and bare mode is to become the default for `-p`
- #524: check the wave deadlines live in VS Code, the desktop app and the Agent SDK
- #525: measure a full run in Manual mode, and give narrow permission rules

Evidence was added to #468, #515, #408 and #360.

---

## Source Artifacts

| Artifact | Path |
|----------|------|
| Specification | specs/503-wave-deadline/spec.md |
| Implementation Plan | specs/503-wave-deadline/plan.md |
| Task Breakdown | specs/503-wave-deadline/tasks.md (31/31) |
| PRD | docs/product/02_PRD/503-wave-deadline-2026-12-29.md (v1.2) |
| Contract | specs/503-wave-deadline/contracts/wave-wait.md |
| Design | Amendments to ADR-050 (D3 and D6) |
| Release notes | specs/503-wave-deadline/release-notes.md |

---

## Test Evidence

### Test Scenarios (Living Documentation)

#### Acceptance Criteria Coverage

| AC ID | Given/When/Then | Scenario(s) | Status |
|-------|-----------------|-------------|--------|
| — | N/A: the active stack pack (`knowledge-system`) declares no E2E test contract | — | — |

The acceptance criteria were checked by the offline pytest suites, CI and nine live runs, not by Gherkin scenarios.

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

**Failure Details**: `stack-contract-lint.sh` exit 5: `stacks/knowledge-system/STACK.md` has no `aod-test-contract` block. The gate didn't run, which doesn't block delivery (skill Step 9a). This delivery ran in a worktree, which has no `.aod/stack-active.json` because git ignores that file, so the pack's name was read from the main checkout.

#### Command

```bash
/aod.deliver 503
```

#### Offline gates (local, macOS, each in a scratch clone)

| List | Commit | Passed | Failed | Skipped | Errors |
|---|---|---|---|---|---|
| `f374-offline` (3.11, with coverage) | `18e57f86` | 13770 | 0 | 1 | 0 |
| 3.9 floor | `18e57f86` | 13740 | 0 | 1 | 0 |
| `tachi-pytest.yml` gated (23 modules) | `331fb74e` | 878 | 0 | 1 | 0 |
| Other workflows (14 modules) | `331fb74e` | 476 | 0 | 2 | 0 |

**Build Summary**: coverage was 98.47% in total, with `tachi-stage.py` at 99.77% and `tachi_parts.py` at 99.56%. On `18e57f86` one image test of the other workflows' list timed out under load, and its module passed alone. All five workflows were green on `1808511d`, the commit that every live run used, and on the PR's last commit, `55c291f1`. Every workflow is green on `main` for the merge commit and for the release commit.

#### The live runs

| Target | Result |
|---|---|
| Every kind of wave is bounded in `claude -p`, and the printed result is the run's own (SC-1) | 3 of 3 kinds in R1, and the unchanged error in R2b. Both processes ended by themselves |
| The same in a terminal, and an ordinary run through the trees and the report (SC-2) | R2 printed the error with 7 of 7 agents still held. R4 went through 25 trees and the report |
| False timeouts on the large system at maximum effort (SC-3) | 0. The longest wave took 552 s of 5,400 |
| The watch ran in every wave while agents were out (SC-4) | 20 of 20 waves in eight runs |
| Ordinary `claude -p` runs complete, with no early report (SC-7) | 3 of 3. Every orchestrator worked for more than 10 minutes |
| End markers of the re-assessment replies (SC-5, reported) | 37 of 37 |
| Cost of the wait on the large run (SC-6, recorded) | About 8,500 tokens, an estimate |
| The released version, v4.48.11 | Passes: 3 of 3 waves, 25 of 25 returns recorded, and the orchestrator worked for 784 s |

The timeouts were tested with limits lowered to 5 minutes. No run waited out a real limit of 90 or 30 minutes.

#### Artifacts

| Artifact | Path | Summary |
|----------|------|---------|
| Diagnosis and probes | test-results/diagnosis.md, probes.md | The past runs, the designs that were tried, and the clock |
| Gates | test-results/gates.md | Every gate and CI run |
| Live runs | test-results/live-R1.md to live-R4.md, live-O.md, live-release.md | All pass |
| Manual mode | test-results/manual-mode.md | What a terminal asks for the watch |
| Reviews | test-results/checkpoint.md, code-review.md, security-review.md | Nothing HIGH or MEDIUM is open |
| Rulings | test-results/rulings.md, ready.md | The PM's rulings and the maintainer's answers |

**Notes**: this delivery archived nothing new. The project root holds no test artifacts, and the records above were already in the feature's folder.

### Manual Validation

The maintainer confirmed R1's record and the release notes on 2027-01-01, agreed to the two correction lines, and gave the Definition of Done verdict the same day.

Known limits, shipped and disclosed in the release notes:

- **Some stages still have no deadline:** the attack trees, the threat report, the links, `/tachi.risk-score` and `/tachi.compensating-controls`. #468.
- **Not tested:** VS Code, the desktop app and the Agent SDK (#524), a full run in Manual mode (#525), and live runs on Linux or Windows.
- **No deadline applies when Claude Code's background tasks are turned off.**
- **A late report that carries planted instructions wasn't tested.** #360.
- **A large system at maximum effort can still run out of context** after the analysis. #469.

Found during the build and filed, but not in the release notes:

- **`claude -p --bare` doesn't load tachi's commands, and turns background tasks off.** Claude Code's documentation says that bare mode is to become the default for `-p`. #523.
- **In one ordinary run the orchestrator started an agent that isn't one of tachi's.** It did no harm there. #408.

---

## Documentation Updates

| Domain | Agent | Files Updated | Status |
|--------|-------|---------------|--------|
| Product | product-manager | 3 (PRD INDEX, PRD-503, OKRs) + BACKLOG.md regenerated | done |
| Architecture | architect | 3 (architecture README, tech stack, system design) | done |
| DevOps | devops | 2 (CI_CD_GUIDE.md, environment-variables.md) | done |

The close-out branch already held ADR-050's accepted amendments, the CI guide's new module and the system design page. The init baseline fixture was regenerated for the three pages that it copies.

---

## Cleanup

- [x] PR merged and released
- [x] All tasks complete (31/31)
- [x] No TBD/TODO added in docs
- [x] GitHub issue #503 closed (`stage:done`)

**Feature 503 is now officially CLOSED.**
