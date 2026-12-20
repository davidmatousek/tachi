# T136: PR 2's follow-ups, filed (the ledger)

**Date:** 2026-12-20. **Lane:** CO (architect), W6′. **Base:** `9762d0fd` (worktree `374-pipeline-resilience-track-o`, draft PR #425). **Filed:** 13 new issues, #468 to #480, all `stage:discover`, with plain `gh issue create` (never `.aod/scripts/*`, #464). 9 carry `enhancement` and 4 `type:bug`, the labels #427 to #461 use. **Reused:** 3 earlier F-374 follow-ups took a comment instead of a duplicate (#430, #433, #428), and #432 stands unchanged. Before filing, each subject was searched over open and closed issues (`gh issue list --state all --search …`); no match except the reused ones. Every body names its rulings, size and priority, says "Refs #374" (no closing keyword) and points to this file. Follow-up numbers (F-n) are the architect's sequence from S1P-A144, S1P-A161, S1P-A168 and S1P-A180; they aren't tasks.md's analyze items.

**Docs (T136's first half):** `docs/architecture/01_system_design/README.md` gains Feature 374's Track O rows (Components (PR 2), Data Flow (PR 2), two Tech Stack cells), and `docs/devops/CI_CD_GUIDE.md`'s install-fidelity section lists PR 2's modules as `.github/workflows/tachi-install-fidelity.yml` runs them. Both are init-baseline targets: T137 regenerates them in the same commit (H4).

## For T135 (the notes' links)

- **Max-effort limitation (S1P-PM46) and R-28 unmet:** #469 (F-19). #374's closing comment links it.
- **Unbounded batch stages, item 5 (S1P-PM10, S1P-PM11):** #468.
- **Report-grounding limitation (summary sections from part of their input, S1P-PM41):** #474 (F-18).
- **SC-3 and US-4 #6 unclaimed:** #471 (F-12).
- **Phase 3a's skipped similarity step:** #475 (F-7).
- **Renamed architecture source on the scorer commands:** #428 (the T132b (2) comment).
- **Controls §2 and §4 still model-authored:** #432 (unchanged from PR 1's notes).
- **A stage above 10% fallback:** none. The highest rate was 1.0% (the report, T176 attempt 1; `w5-gate-pr2.md` §2), so no rate link is owed.

## The follow-ups

| F | Subject | Rulings | Priority | Size | Issue |
|---|---|---|---|---|---|
| bound | Bound the scorer, controls, tree and report batch stages at the command layer, reusing `watch`; controls first; own live check and R-27 runs; no planner change | S1P-PM9 to PM11, S1P-A36 erratum; order S1P-PM48 | **P1, first** | about 0.35 | **#468** filed |
| F-19 | Max effort exceeds the orchestrator's context on a large baseline-aware system. **F-19a:** Section 7 by intra-run reference (absorbs F-14). **F-19b:** Phase 2 reports as writer-agent parts, NEW text by reference (absorbs F-10; PM scope ruling NG8/SV-2b and a security review of the Write grant). Interim (C), probe-gated, recorded. Acceptance S1P-PM48 | S1P-A176 to A178, S1P-A180; S1P-PM45, PM46, PM48 | **P1**, after the bound | F-19a about 0.5 + live runs; F-19b about 3 to 4 + live runs | **#469** filed |
| F-8 | Command-layer dispatch for Phase 2 (RK-4). Its trigger fired at max; the escalation beyond F-19b, not next; acceptance linked to #469 | S1P-A161, S1P-A177, S1P-A180; S1P-PM48 | **P1**, with F-19 | 2 to 3 (S1P-A177) | **#430** reused (comment: P1, linked to #469) |
| F-16 | Carry Section 4c's RESOLVED rows by reference: the joiner copies `component` and `threat`, the orchestrator writes `finding_id`, `last_risk_level`, `resolution_reason`. One row paraphrased at T176 a1; one ended RESOLVED unvalidated at max a2 | S1P-A167, S1P-A168; S1P-PM39, PM48 item 5 | P2 | about 0.2 | **#470** filed |
| F-12, amended | SC-3's census in two classes (computation, orientation), rule-3 departures and inline programs by name: T176 a2's census (1 computation, the heredoc program; 9 orientation; 0 redirects), US-4 #6 withheld; the enforcement option, designed with F-17; shipped views (compact plan listing, baseline section mode) as alternatives; a2's orientation calls recorded. Closes at 0 computation and 0 programs on a later fixture run | S1P-A155, A161, A164, A168, A172; S1P-PM30, PM40, PM43 item 1, PM48 item 3 | P2 | unsized (with F-17) | **#471** filed |
| F-17 | Claude Code 2.1.331 grants no Grep or Glob to an agent that holds Bash (the orchestrator, 2 of 2 runs plus both max attempts; the assembler and infographic agents by inference). Rule 3 and the two "Grep finds" lines name only granted tools; `baseline-index` gains a `line` key; drop Grep/Glob from Bash-holding agents' frontmatter with a pin; a declared-versus-granted tool check. Before F-12's enforcement | S1P-A170, S1P-A174; S1P-PM43 item 2, PM48 item 3 | P2 | about 0.3 (0.15 after F-16) | **#472** filed |
| F-11, amended | `check-failed` for an orchestrator that returned nothing (an `orchestrator-lost` or `context-exceeded` reason, M-9's enum change); Step F's text that the run-level `fail` also closes open `threats-md`, `trees` and `report` stages; `fail` printing the stages it swept; Step F's remedy telling a max overflow to lower the effort (S1P-PM46's clause, not taken in PR 2). Three witnesses; the sessions' wrong summaries A1-3 and A2-4 | S1P-A161, S1P-A178, S1P-A179; S1P-PM46, PM48 item 2, PM49 | P2, next patch | about 0.3 | **#473** filed |
| F-18 | Report inputs larger than one Read: 6 of 23 non-tree dispatches read 4% to 43%. Roadmap `category_row` and `REPORT_SIZES` about 64 (0.15), section-unit projections (0.5), an 80 KiB planner guard (0.1); T2-4's optional text line. Acceptance: 23 of 23 whole reads, claiming full grounding | S1P-A171; S1P-PM41, PM43 item 3 | P2 | about 0.75 | **#474** filed |
| F-15 | Report agents skip the MANDATORY reference reads (`narrative-templates.md` and the conditional ones): 0 of 35 across two builds. Same class and choice as #433; check the tree, scorer and controls agents too | S1P-A168; S1P-PM39, PM43 item 7 | P2 (as #433) | unsized | **#433** reused (comment) |
| F-7, amended | Script Phase 3a's similarity check over the projection plus carried prose from disk (R-19's precedent); until then record the skip in the Delta Summary line, a text-pin candidate | S1P-A154, S1P-A161; S1P-PM43 item 4 (folded per PM44) | P3 | unsized | **#475** filed |
| F-9 | A cheaper Phase 2 re-dispatch (halves, or a fan-out cap) in place of FR-N4.7's one per component; a spec change (M-6) | S1P-A148 (e), S1P-A158, S1P-A161 | P3 | about 0.2 + spec | **#476** filed |
| F-13 | MAESTRO re-derivation on carried findings; first check whether the baseline's layers came from the keyword algorithm; G-6's max observation (180 to 181 of about 407 drifted, 110 `Unclassified`, not joined) | S1P-A161; S1P-PM48 item 4 | P3 | unsized | **#477** filed |
| F-6 | Threat-agent specs say "At detection start" for the finding format but load it at "construct a finding"; decide under F-142. A2-7 folds in; T1-4 and T2-6 (`category` omitted) recorded | S1P-A142, A144, A157, A161 | P3, lower urgency | small, text | **#478** filed |
| T132b (1) | Section 6's Total row isn't instructed in Phase 4 or the part table (G-2); the joiner appends it, or one Phase 4 sentence | T132b §10; `w5-gate-pr2.md` §12 | P3 | about 0.1 | **#479** filed |
| T132b (2) | `no-snapshot` on a renamed source: the scorer and controls SARIF URI names the default path (G-3). Fix with #428's one-name decision: accept a body line whose snapshot is `architecture.md` by `samefile` or digest, or pass the line's path | T132b §10; `w5-gate-pr2.md` §12 | P3 (as #428) | about 0.1 to 0.2 | **#428** reused (comment) |
| `fail`'s plan ID | Whether `fail` should refuse a `plan.json` that doesn't name itself (T092's pin) | T092; T136 v1.6 | P3 | about 0.1 | **#480** filed |

## Not filed, and why

| Item | Disposition |
|---|---|
| F-10, a hand-back that carries no report | Not filed: S1P-A158's sentence landed (T172), and S1P-A180 closes it into F-19b (#469) |
| F-14, Section 7 derived from the category rows | **Record only, not filed.** S1P-A161 recorded it as not taken; S1P-A180 closes it into F-19a (#469), where it stays the PM's lever under SV-2b and comes to the PM as a user-visible change (S1P-PM48) |
| C-1 | Not a follow-up: it shipped in PR 2 (S1P-A161, Path A) |
| Any stage above 10% fallback | None: highest 1.0%, under PM ruling 2's threshold |
| FR-K8.1's rendering of controls §2 and §4 | PR 2 didn't take it on (spec FR-K8.1 allows it only if the date holds; PR 2's only change to `render-compensating-controls.py` is #443's hoist onto the shared entry path (T151), and ADR-050's Known limitations keep §2's checks). PR 1's **#432** stands, unchanged |
| The orchestrator's own judgments at T176 (pattern rule R-02 narrowed; one NEW finding Low to Note) | Record only (S1P-PM43 item 5, `w5-gate-pr2.md` §13). A follow-up and a US-4 notes clause only if the architect finds either departs from the rules' text |
| A2-3, A1-2 (the baseline-size hypothesis) | Not filed: T133's correction; evidence for #469 (S1P-PM48 item 6) |
| T2-6, `category` missing | Record only, in #478 (same class as A2-7; T131 didn't reach the stage that would have repeated it) |

## Hygiene

- H1: no pytest, renderer or extractor ran. The lane used reads, greps, `git diff --stat` and `git cat-file`, and `gh` (issue search, create, edit and comment) from the session scratchpad.
- H8, NFR-6: titles, bodies and comments hold no local path, no real target name and no finding or report content; the fixture is synthetic. Each was scanned for closing keywords, mentions and local paths before posting.
- This lane changed three files in the worktree: this ledger, `docs/architecture/01_system_design/README.md` and `docs/devops/CI_CD_GUIDE.md`. The regenerated baseline copies under `tests/fixtures/init-baseline-tree/` are T137's. Nothing is committed; no board or AOD script ran, so no board Status changed.
