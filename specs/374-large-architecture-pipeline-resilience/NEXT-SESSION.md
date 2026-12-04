# Session Continuation: F-374 PR 2 (Track O), from W3′'s close to W4′

**Generated:** 2026-12-04, when session S1′ closed W3′ (T122).
**PR 1:** delivered as `d03ee9a` (v4.48.5).
**PR 2:** branch `374-pipeline-resilience-track-o`, draft #425 (base `main`). W3′'s push is `05d87d0`. W2′ and W3′ are done; W4′ to W6′ remain.

## Completed in W3′

**The lanes** (tasks.md v1.6):
- **OC,** T095 and T096: `check-threat-model.py` and `test_threat_model_checks.py`. The script takes its names and validators from `tachi_parts`, and is at 96% line coverage.
- **O3,** T097, T101 and T119: `/tachi.threat-model`'s PR 2 steps (1.5, 2.7 to 2.10) and their routing, with `test_contract_text_374.py`'s PR 2 pins; `threats.sarif`'s live specification and template; the record's schema text at 1.4, and `schemas/attack-chain.yaml` at 1.1.
- **O2,** T112 and T118: the orchestrator's Phases 3.5 to 5. Its final reply is `TACHI PLAN report <plan_id> <plan_digest>`, or `TACHI PLAN skipped` under `--skip-report`.
- **T,** T113: the report agent writes parts and dispatches nothing, and has no `Agent` tool. The tree agent's parent is the orchestrator.
- **P′,** T120 and T121: the chain outcome readers. The oracle finds no decoded difference on the shipped examples (`test-results/parser-oracle-pr2.md`).
- **X,** T098 and T102: §8 and the runbook, the developer guide's `threats.sarif` upload lines, and W3′'s wiring (H7). The chain test modules joined `extraction-fidelity`, with the diagram renderer stubbed where they assert on chain data, since that job has no `mmdc`.

**Rulings:** the architect ruled S1P-A104 to S1P-A108 at W3′'s entry and S1P-A109 to S1P-A117 at its close, in `contracts/cli.md`, `part-files.md`, `threat-model-records.md` and ADR-050's Revision History. Two fix passes applied them:
- S1P-A104: the quarantine name is a one-generation slot, pinned by tests;
- S1P-A106: `assemble-report.py trees` refuses a directory at a planned tree path early, with exit 4;
- S1P-A107: the fixture note, and `pr2-runs` regenerated;
- S1P-A113: a batch-stage failure reaches Step F with its own reason;
- S1P-A115: the output directory goes to the orchestrator in `os.path.abspath` form;
- S1P-A116: Step 2.7's exits 1 and 2 go to Step F once the run-level plan exists.

**Evidence before the push** (a scratch clone of `2dcf627`; the later commits carry rulings, the second fix pass and records):
- f374-offline: 10,627 passed, coverage 98.11% (gate 80%);
- the `tachi_parsers.py` ratchet: 85.9% (floor 44.9);
- `extraction-fidelity`, run without `mmdc`: 1,448 passed;
- the manifest, write-confinement and privilege-guard modules: 303 passed;
- the privilege guard: 7 of 7 checks;
- one local failure only: a deep-JSON case in `test_tachi_parsers.py` that fails on Python 3.12 alone, and already did at W2′'s tip. CI runs 3.11 and 3.9.

**W3′'s CI:** green, 13 of 13 checks in 7 workflows, at `05d87d0`. T098 is done. Watch CI bound to the head SHA (`gh run list --branch … --json headSha`).

**T122** (the team-lead, APPROVED; `test-results/bound-pr2.md`):
- **The plan's basis:** T0 + 14.95, up from 14.55, because the two fix passes and the orchestrator's fixes widen W3′'s window from 1.25 to 1.65. The margin to the bound, T0 + 15.0, is now 0.05.
- **The measured basis:** about T0 + 7.35. W3′ closed at T0 + 3.65. The idle gap from 2026-11-25 to 2026-12-04 is left out, since the PRD counts worked eng-days.
- **T123 does not fire.** Two of the three contingencies fired (O-β and O-γ, at T089), and none in W3′.
- **Watch:** on the plan's basis, T161 or a longer second W5′ session would pass the bound. The gate that prices either one then sends it to the PM (T123 or T134).

## State

- **TW-N3: ARMED,** unchanged; `main` is still `47a4f95`. W3′'s affected lanes were O2 and T. Their held edits are recorded privately.
- **The board:** #374 is in Build. This session made no board writes.
- **Disk.** Each helper test run makes a fresh scratch clone. Keep runs few.

## Next Actions: W4′ (session S2′, a fresh session)

1. **Resume `/aod.build 374`** on PR 2's branch, in a linked worktree. Never switch branches in the main checkout (H9). Seed the board cache before any AOD board command (#464).
2. **T123** runs only if T122 fired (see `bound-pr2.md`).
3. **Run W4′:**
   - E2E: T124, the threat-model stage's offline end-to-end test, in a scratch clone;
   - REV: T125, the review of `git diff origin/main...HEAD` as production code;
   - SEC: T126, the Step 7 scan on the same diff;
   - X: T127, a plain re-merge only if `main` moved, the parity re-check, D16's figures and the push (TW-CI);
   - ADR: T128, the P1′ checkpoint, after T124 to T127.
4. **For the reviewers (T125, T126):** the new script is `check-threat-model.py`; also look at the readers in `tachi_parsers.py` (`read_chain_outcome`, `chain_outcome_text`), `assemble-report.py`'s early refusal, and the command's routing table (S1P-A113, S1P-A116).

## Notes for later waves

- **T135, the release notes for PR 2.** Items so far, besides those listed at W2′'s close:
  - the batch stages stay unbounded under S1P-PM11, with each command's remedy and the hang sign;
  - `fail` restores a recorded pre-image for every stage (S1P-A55, S1P-PM12);
  - `threats.sarif`'s kept and dropped properties (S1P-A28);
  - an outcome other than "chains written" now shows on the PDF's Assessment Scope page (PM-T3);
  - the report agent no longer has the `Agent` tool (D14);
  - #443's bookkeeping: leave it open, and tick only the finished items.
- **T136's follow-ups,** besides those listed at W2′'s close:
  - the platform-neutral copy of the report agent at the repo root still describes the pre-PR-2 flow, and the adapter copies of the SARIF guide still call `threats.sarif` orchestrator-written and `semanticVersion` the schema version;
  - the shared part-file contract reference covers only the scorer and controls stages; the report and trees payloads live in the agents' text.
- **T160,** in W5′: the live `watch` demonstration, as planned.
- **Delivery (T138):** a `fix(374):` title; `--match-head-commit`; an explicit squash subject and body; "Refs #443" only; only PR 2 closes #374.
