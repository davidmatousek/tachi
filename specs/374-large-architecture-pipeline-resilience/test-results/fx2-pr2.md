# FX″ (PR 2): C-1, S1P-A150, S1P-A153 and the ride-alongs, in W5′'s second session

**Date:** 2026-12-19. **Inputs:** tasks v1.7 (FX″, T164 to T175), the architect's S1P-A146 to S1P-A162, the PM's S1P-PM18 to S1P-PM28, and ADR-050 rev. 4 (T164). **Base:** `4dc7121` (W5′ session one's close).

## 1. Lanes and order

Each lane worked in its own worktree off the base (H9). Agents never committed: the orchestrator committed each returned lane on its lane branch (H5), and dependents cherry-picked those commits.

| Lane | Tasks | Started | Notes |
|---|---|---|---|
| CP | T165 | at once | `tachi_parts.THREATS_MD_REFERENCE_KEYS`: the reference form for UNCHANGED items in the six STRIDE tables, the two AI tables (with `owasp_reference`) and Section 7 (with `pattern`). The full form stays valid. Its slice released `tachi_parts.py` to CS |
| F | T169 | at once | Started from the key set's text. Three passes, as the plan and contract shapes settled: the reference form and `tree_paths`; then the shipped planner's shapes, with a test that runs the shipped planner on each scenario; then rev. 4's `full_form` |
| J | T167 | on CP's slice | Resolved references on the pinned baseline, copied cells exactly, the exit-4 carried-cell clause for both forms, the stamp digest. Rev. 4 moved its baseline-row reader into `tachi_parts` (CS) |
| ADR | T164 | after T160's TW-W | ADR-050 rev. 4 and the contract text, APPROVED_WITH_CONCERNS. The concern: a reference with no baseline row must be held at `reconcile`, so the part retries, not fail the run at the joiner. Ruled in scope and taken by CS. It also ruled the OT lane's three questions |
| CS | T166, T170, T171 | after T160's TW-W | The plan's baseline pointer and digest, `baseline-index`, the run-level `fail` closing open batch stages, and `tree_paths`. A second pass conformed the code to rev. 4 (below) |
| OT | T168, T172 | after T160's TW-W | The orchestrator text (Phases 0, 1a, 3a and 4, rule 3's inspection sentence, the reconcile sentence), `baseline-correlation.md`, `SKILL.md`'s registry, and the ride-alongs (S1P-A158's sentence, Step F's context-limit sentence, `threat-report.md`'s `tree_paths`), with pins. A second pass conformed it to rev. 4 |

**TW-W gated CS, OT and ADR.** T160's two runs passed and (a) stood, so T161 didn't fire and the three lanes started at once (`live-watch-demo.md`).

## 2. Rev. 4's interface rulings, applied before integration

The FX″ rule: a lane that differs from rev. 4 goes to the architect before integration. Rev. 4 named these differences, and CS and OT conformed before integration:
1. **The hold at `reconcile`.** `reconcile` marks a threats-md part `invalid` for `no baseline row`, and for a full-form UNCHANGED item whose copied cells differ (`differs from the baseline row`), so the retry budget handles it. One baseline-row reader in `tachi_parts` serves `reconcile`, the joiner and `baseline-index`. The joiner keeps exit 2 as a backstop.
2. **The flag.** `params.full_form`, set on every `threats-md` wave entry on every attempt.
3. **A rejected `baseline.source` path.** No pin, `refs` `{}`, `full_form` true, a stderr line, exit 0.
4. **`tree_paths`.** Filled only in `threat_analysis` batch inputs, keyed exactly by the tree-bearing units. Every other batch gets `{}`.
5. **`baseline-index`.** JSON Lines in a fixed key order, with a `location_key`, and exits 0, 1 and 2.
6. **The run-level `fail`.** Closes open stages in the order threats-md, trees, report. An untrusted plan adds warning `open-stage-not-closed:<stage>`.
7. **OT's questions.** RESOLVED rows take `component` and `threat` by Grep of one row and `last_risk_level` from the projection. `similarity step skipped` is one line in the delta summary. A non-zero `baseline-index` exit means an unparseable baseline, so the run is stateless.

**S1P-PM20's condition 2 is confirmed, with one bound,** for the PM to note at T175. The exit-4 carried-cell clause covers every UNCHANGED item in either form that has a usable baseline row. With no usable row (an unusable baseline, or a legacy table that lacks a copied column), a full-form UNCHANGED item is accepted as written, as before rev. 4. Known limitations records this. Every baseline that PR 2's joiner writes is usable.

## 3. Integration

The orchestrator integrated every lane by cherry-pick onto the branch: CP, CS, J, ADR, CS's rev. 4 pass, OT's three commits, and F's three. All applied without conflict. Every path on the integrated tip equals its owning lane's tip (CS's six code and test files, OT's `.claude/` texts and pin module, F's generator, test and fixtures, and the ADR's documents). No init-baseline target was edited (H4), and no module was added (H7). Excluding fixtures, 21 files changed.

## 4. T173: the session-two surfaces, unchanged

FX″'s integrated tip was compared by diff with the build that session two installed (`86a791d`):
- **The watch:** `watch`, `WATCH_SECONDS` and `WATCH_POLL_SECONDS` in `tachi-stage.py` are unchanged (an AST comparison of every name that matches watch, record, marker, hand-back or prompt in `tachi-stage.py` and `tachi_parts.py`: 17 names, 0 changed). The orchestrator's watch clauses are unchanged. Rule 3's line gains only `baseline-index` and the inspection sentence.
- **The dispatch-record path:** `check-threat-model.py` and `dispatch-record-brief-shared.md` are unchanged, as are the record writers and readers in `tachi-stage.py` and `tachi_parts.py`.
- **The end-marker predicate and its text:** unchanged. The marker words are unchanged. "Ending Your Report" gains T172's one planned sentence (S1P-A158), "Your report is the message you hand back, not text written before it.", which is outside the predicate.

**So T160, T145 and T132a stand for the final build.** No session-two run re-runs (S1P-PM27).
