---
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Covers FR-1 to FR-25, SC-1 to SC-10 and US-1 to US-7; carries the S-3, S-11 and S-15 rulings; no scope creep. 0 CRITICAL, 8 WARNING, 4 INFO, all FOLDED: W-1 --rescore in scope as S-16's mechanism, with M-1's clock (row stays UNCHANGED, band_change corrected, no user-requested SLA reset; flag override:cvss_base:rescored, architect's pick within FR-21); W-2 lowered/resolved go to Notes, lines with no letter or digit dropped before comparison; W-3 user-facing sentences written; W-4 AGP- Related line computed at the join; W-5 release notes cover plan additions; W-6 spec says marker not stamp; W-7 tests for FR-7.2, US-5 #6, SC-10 artifact; W-8 P-12 evidence set and decision rule on public counts. Rulings: PL-1 ACCEPT; PL-2 ACCEPT (SV-2b extension); PL-3 ACCEPT as fact correction; PL-4 ACCEPT (unassessed warning names a whole failed route); sixth joiner surface (Section 4c cells) ACCEPT, ADR-050 closes the list at six. Full review: .aod/results/product-manager-488-plan.md"
  architect_signoff:
    agent: architect
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Round 1 CHANGES_REQUESTED (2 HIGH, 8 MEDIUM, 11 LOW, 8 inaccuracies): H-1 who decides and writes a baseline finding's fate (contract §7a: code decides in checked.json, orchestrator writes by reference, joiner proves; new inputs pinned); H-2 the pass's deadline as a watch mode over per-route return files. All folded by the author. Independent delta check CHANGES_REQUESTED (5 MEDIUM, 10 LOW, 2 inaccuracies: renames with every outcome, UPDATED and 4c reference forms, 4c ownership, return-file schema, PL-4), all folded; mechanical check APPROVED_WITH_CONCERNS, 0 inaccuracies, DX-1/DX-2 folded. PL-1 to PL-3 accepted. W-1's clock confirmed implementable with governance_for as it is. Open, low: carry the LOW items into tasks; WATCH_SECONDS_REASSESS 1800 is provisional until L6. Reviews: .aod/results/architect-488-plan.md, architect-488-plan-delta.md, architect-488-plan-revision.md"
  techlead_signoff: null  # Added by /aod.tasks
---

# Implementation Plan: Scoring and Delta Rules

**Branch**: `488-scoring-delta-rules` | **Date**: 2026-12-21 | **Spec**: [spec.md](spec.md) (PM ⚠, W-1 to W-9 folded)
**Input**: PRD-488 v1.3, the spec's rulings S-1 to S-17 and its plan inputs P-1 to P-16, the [feasibility check](feasibility-check.md), and [research.md](research.md)'s code map
**Draft PR (PR 1)**: #489, `fix(488): scoring rules for bounds, peers and reachability`, "Refs #488"

## Summary

Every rule this bundle changes is either moved into shipped code or stated once in the file its reader already loads. Where a value stays a model's judgment, the bundle defines the scale and reports what looks unusual. It never overwrites a judgment silently.

- **PR 1, Scoring (FR-1 to FR-9).** It changes five existing modules (`tachi_scoring_rules.py`, `tachi_scoring.py`, `render-risk-scores.py`, `tachi-stage.py` and `tachi_parts.py`) and adds no new script.
  - **Rules module.** `tachi_scoring_rules.py` gains:
    - the trust resolver (S-5);
    - the architecture-change facts (S-1);
    - the peer router's same-category test (S-7);
    - borrowed-score detection (S-8);
    - the rule-change corrections (FR-5).
  - **Renderer.** `render-risk-scores.py` drops the clamp (FR-1), applies the entry-point raise from Section 1's flows and Section 2's zones (FR-7), writes the rules marker (PL-1), and counts the new flags on their own lines (FR-2).
  - **Planner.** `tachi-stage.py plan --stage risk-score` pins the two architecture copies and the baseline `threats.md` as digest-checked inputs (M-1), and gains a `--rescore` option (P-11).
  - **Text.** The scoring references, the scorer agent, the schema and the template are swept (FR-23).
  - **No orchestrator run is needed.**
- **PR 2, Detection (FR-10 to FR-20).** It adds one shipped module and changes the threat-model path.
  - **Rubric and calibration.** The rubric goes into the shared severity file, and the 14 agents point to it (FR-10). The calibration advisory goes into `check-threat-model.py`, on its own channel (FR-11, S-11).
  - **Layers and patterns.** A new `scripts/tachi_maestro_rules.py` assigns layers after Phase 1 and patterns at the join, and plans `AGP-` findings from the architecture (FR-17 to FR-20). `tachi-stage.py layers` writes both `phase1/layers.json` and `phase1/agp.json`, so `AGP-` generation doesn't depend on the re-assessment pass (M-6). The orchestrator stops authoring layer cells, pattern cells, Section 4b, the Risk by MAESTRO Layer table and the lifecycle table. The joiner fills them, under the PM's SV-2b scope ruling as extended by PL-2.
  - **Re-assessment.** A separate pass sits after Phase 2 (FR-12 to FR-16):
    - code picks the candidates from the architecture-change facts that PR 1 shipped;
    - one typed agent for each routed category gives a verdict, returned into one file per route under a watch of its own (H-2);
    - `reassess-check` validates each verdict and decides each baseline finding's outcome in `reassess/checked.json`;
    - the orchestrator writes those outcomes by reference, and the joiner proves them against the pinned `checked.json` (contracts/pr2-detection.md §7a, H-1).

**Reuse first.** No new dependency is added, and PR 1 adds no file under `scripts/`. The trust resolver and the architecture comparison live in `tachi_scoring_rules.py`, which PR 2's planner already imports, so the architect's "the resolver's home must be importable" holds with no new module. PR 2's only new shipped module is the rules module that FR-19 requires ("the rules live in one module, the tests import it"). The test suite's own copy of the pattern rules (`test_pattern_synthesis.py`) is retired into it.

## Technical Context

**Language/Version**:
- **Python 3.9 or later** for every shipped script. Main's gates run 3.11, and `f374-py39-floor` runs 3.9.
- **Markdown and YAML** for agents, commands, skills, references, schemas and templates.

**Primary Dependencies**: none new. The shipped path uses the standard library only (`re`, `json`, `difflib`, `hashlib`, `pathlib`, `datetime`, `argparse`, `decimal`). Tests use the existing `pytest>=8`, `pytest-timeout>=2` and `pytest-cov>=4.1`.

**Storage**: files.
- **Final outputs** keep their names: `threats.md`, `risk-scores.md` and their SARIF.
- **Intermediates** go under `{out}/.tachi-build/` (ADR-049 D7). New ones:
  - `phase1/layers.json` and `phase1/agp.json` (PR 2);
  - `reassess/` (PR 2): `plan.json`, `inputs/`, `returns/<route>.json` and `checked.json`;
  - `stage-record.json` keys for the new counts.

**Testing**:
- pytest on synthetic fixtures and the shipped examples' committed files, never in the shared checkout (#365, NFR-4). Tests run in the feature worktree or a scratch clone.
- **CI wiring.** New and changed modules join the F-374 jobs in `tachi-install-fidelity.yml` (`f374-offline` with the 80% coverage gate in `tests/scripts/coverage-f374.ini`, and `f374-py39-floor`), with `paths:` and the invocation in one commit (KB 3).
- **Live runs** are `[MANUAL-ONLY]`: L0 to L6, as in the feasibility check §5.

**Target Platform**: Claude Code on macOS and Linux, as adopters run tachi. CI runs on Ubuntu and macOS.

**Project Type**: single repository (agents, commands, skills, templates and scripts). There is no service and no API.

**Performance Goals**:
- **PR 1:** a scorer run on the fixture stays within #374's batch budgets. More units go to the scorer (cross-category peers, RK-4), and the cost is measured at L3.
- **PR 2:** the threat model on the large fixture at default effort stays under 800,000 tokens of peak orchestrator context, with the pass included (FR-16, TW-CTX).

**Constraints**:
- No agent gains a tool. Threat agents stay Read, Glob and Grep, so verdicts come back as text and the orchestrator writes them.
- `risk-scores.md` stays at schema 1.1 (FR-21).
- Alert identity doesn't change: the SARIF fingerprint is the finding ID.
- No input text is used as a regex pattern (FR-22). Every new reader uses the shared strict loaders and size caps.
- Public text never names a private target (NFR-7).

**Scale/Scope**:
- 25 FRs: 9 in PR 1, 11 in PR 2, and 5 cross-cutting.
- PR 1 edits 5 scripts and about 15 text files.
- PR 2 adds 1 script and edits at least 7 (the Components table lists them; L-2's other readers change only if their code does), plus 14 agents, 6 adapters and about 12 references, templates and docs.
- Four ADRs are amended: ADR-018, ADR-020, ADR-026 and ADR-050.

## Constitution Check

*GATE: evaluated before Phase 0 and re-checked after the Phase 1 design. **PASS**, with no violations.*

- **I. General-Purpose.** Every rule is generic over findings, components and labels. Nothing is specific to an example or a target. PASS.
- **II. API-First.** N/A: there is no API. The interfaces are CLI and file contracts, in `contracts/` and `data-model.md`.
- **III. Backward Compatibility (non-negotiable).**
  - Every existing baseline form still loads (NFR-2).
  - No command, input or output file is removed, and no alert key changes.
  - The changes that adopters see are deliberate, disclosed in each PR's binding release notes (spec, "Release notes, per PR"), and shipped as `fix:` patches: moved scores, new flags, statuses and labels.
  - PASS.
- **IV. Concurrency / V. Privacy.** N/A as written: tachi is a local harness. The equivalents are FR-22 (input handling) and NFR-7 (public hygiene). PASS.
- **VI. Testing Excellence.**
  - Every deterministic rule has an offline test, written before its code in each PR's first build wave.
  - New and rewritten shipped modules sit under the 80% line-coverage gate: `tachi_maestro_rules.py` joins `coverage-f374.ini`, and the modules already gated stay gated.
  - Model behavior is measured by live rows with dispositions decided in advance (TW-L).
  - PASS.
- **VII. Definition of Done.** Three-step validation per PR, with red CI blocking merge and one live baseline-aware run on each release candidate (NFR-8). PASS.
- **VIII. Observability.** Every rule change is flagged with its cause, every unassessed candidate is named, and the new counts go to the stage record. A KB entry is written at delivery. PASS.
- **IX. Git Workflow.**
  - Feature branch `488-scoring-delta-rules`, with two `fix(488):` PRs.
  - PR 2 builds on its own branch, `488-detection`, cut from `main` after PR 1 merges.
  - Each branch is checked against `origin/main` before its merge (memory: deliver hazards).
  - PASS.
- **X. Product-Spec Alignment & Architecture Review.**
  - Every FR traces to the spec and the PRD, and the PM's spec-review rulings bind.
  - The ADR amendments are accepted before each PR's first build wave (TW-ADR).
  - The four plan-stage deviations from the spec's wording (PL-1 to PL-4) were accepted by the PM and the architect at the plan review (2026-12-21).
  - PASS.
- **XI. Triad Collaboration.** The PRD, spec, plan and tasks all carry their sign-offs. PASS.

**Post-design re-check:** PASS. The Phase 1 artifacts add no dependency, no agent tool and no write outside `{out}`.

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Shipped scripts | Python 3.9+, standard library only | `sys.dont_write_bytecode` before local imports (ADR-049 D8); listed in `INSTALL_MANIFEST.md` and under F-373's import gate |
| Agent, command and reference text | Markdown with YAML frontmatter | Agents keep their `tools:` |
| Intermediates | JSON with closed, versioned key sets | Under `{out}/.tachi-build/` |
| Outputs | Markdown and SARIF 2.1.0 | `risk-scores.md` schema 1.1 unchanged; `threats.md` gains one lifecycle line (S-14) |
| Tests and CI | pytest; GitHub Actions | F-374 jobs and coverage gate; lock-step `paths:` and invocation |

## Components

| Component | Kind | PR | Change |
|---|---|---|---|
| `scripts/tachi_scoring_rules.py` | helper, extended | 1 | `resolve_trust_label` (S-5); `architecture_change` (S-1); `route_scorer_units` same-category test (S-7) and a last keyword `rescore` with a default (P-11); `borrowed_from` (S-8); `rule_change_corrections` (FR-5); `read_rules_marker` (PL-1); `BaselineRow.persisted_flags`; `"architecture.md"` joins `BASELINE_FILE_NAMES`; the clamp leaves `cvss_chain`, and `check_carried_vector` follows contract §1's new decision table (FR-1). S-4 is `classify_band_change` as it is: `_carry` computes `band_with_baseline_tags` with the new rules (L-1) |
| `scripts/tachi_scoring.py` | helper, changed | 1 | `bounds()` moves to `tachi_scoring_rules._LEGACY_BOUNDS`, used only to recognize a bound in an old baseline (M-2); `category_default_gap()` for FR-1's flag |
| `scripts/render-risk-scores.py` | entry, changed | 1 | No clamp; entry-point raise from Section 1's flows and Section 2's zones (FR-7); the shared resolver replaces `_label_level`; reads only plan-pinned architecture copies and baseline `threats.md` (M-1); rules marker written and read (PL-1); new flag counting lines and summary notes (FR-2, S-3, contract §4a); per-component level-difference line (FR-8.1); a rescored row is scored fresh and governed as UNCHANGED (P-11) |
| `scripts/tachi-stage.py` | entry, changed | 1, 2 | PR 1: `plan --stage risk-score` pins `architecture_copy`, `baseline_architecture_copy` and `baseline_threats` (M-1); `--rescore` recorded in `params.rescore` (P-11). PR 2: `layers` after Phase 1 writes `phase1/layers.json` and `phase1/agp.json` (M-6); `reassess-plan` after Phase 2's records are complete, and `reassess-check`; `watch --pass reassess` (H-2); the `threats-md` plan pins the pass's files (§7a); `close_stage` copies the hand-off's optional `advisories` (M-4) |
| `scripts/tachi_parts.py` | helper, changed | 1, 2 | PR 1: the `risk-score` stage's new count keys (contract §1). PR 2: inventory `/2` (zone `trust_level`, no `maestro_layer`), `sections/2`, item forms without layer and pattern keys, the pass's input, return and verdict schemas, the optional `advisories` key in `check-handoff` and `stage-record`, `ADVISORY_CODES`, six likelihood keys in `THREAT_MODEL_COUNTS`, and the new provenance warning codes (M-4); the reference form extends to UPDATED items and to Section 4c items (§4) |
| `scripts/tachi_maestro_rules.py` | helper, **new** | 2 | Layer assignment (FR-18), pattern rules R-01 to R-06 (FR-17), the multi-agent test with the tool-server rule (M-3), `AGP-` planning (FR-20), and the closed routing data `ROUTE_NAMES` and `TOKEN_ROUTES` (P-6). One module, which the tests import |
| `scripts/join-threats-md.py` | entry, changed | 2 | Fills every layer and pattern cell, Section 4b, Risk by MAESTRO Layer and the lifecycle table; fills reference items from the baseline and overlays `checked.json`'s `updated` fields and its `component` names where they differ from the baseline's; refuses parts whose statuses, `open`/`resolved` sets or `AGP-` cells disagree with `checked.json` and `agp.json`; fills Section 4c reference items from the baseline row and `checked.json` (§7a); appends each `AGP-` finding's `Related:` line after that check (contracts/pr2-detection.md §7a, H-1) |
| `scripts/check-threat-model.py` | entry, changed | 2 | The likelihood counts and the calibration advisory (FR-11); the pass's warnings and notes (FR-15, W-2); `trust-label:differs` (L-10); an `AGP-` NEW finding is class `rule` only when its ID is in `agp.new` |
| `scripts/attack-chains.py`, `scripts/tachi_parsers.py`, and the other layer readers | changed | 2 | Each layer reader goes through one function over the stored source (FR-19): `parse_finding_layers` becomes `component_layers` applied per finding, so its callers (`generate-threats-sarif.py`, `render-compensating-controls.py`, `tachi-stage.py _finding_layers`) change with it, and `extract-report-data.py` and `extract-infographic-data.py` read the joiner-written layer table (L-2) |
| Fixture generator and fixtures | test, extended | 1, 2 | Oracle without the clamp; new variants beside the pinned set: `rules-upgrade` (PR 1), `arch-change` with a baseline architecture copy (PR 2) |
| Agent, command, skill, reference, schema and template text | changed | 1, 2 | FR-23's sweep (spec, "Consequence scope") |

## Data Flow

```mermaid
flowchart TB
  subgraph PR1["PR 1: /tachi.risk-score"]
    TM["threats.md (Section 1 flows, Section 2 zones)"] --> PLAN["tachi-stage.py plan (pins inputs; router: same-category peers; --rescore)"]
    BL["baseline run folder: risk-scores.md, threats.md, architecture.md"] --> PLAN
    PLAN --> AG["tachi-risk-scorer batches"]
    AG --> REN["render-risk-scores.py"]
    TM --> REN
    BL --> REN
    REN -->|"resolver S-5, raise FR-7, arch facts S-1, rule-change FR-5"| OUT["risk-scores.{md,sarif} + rules marker"]
  end
  subgraph PR2["PR 2: /tachi.threat-model"]
    P1["Phase 1: inventory.json /2 (zones with trust labels)"] --> LY["tachi-stage.py layers → layers.json + agp.json"]
    LY --> P2["Phase 2: typed agents, blind to the baseline"]
    P2 --> RP["tachi-stage.py reassess-plan, after Phase 2's records (S-1 facts, FR-13) → plan.json + inputs/"]
    RP --> PA["Re-assessment pass: one typed agent per route → returns/route.json; watch --pass reassess"]
    PA --> RC["tachi-stage.py reassess-check → checked.json (outcome per baseline finding)"]
    RC --> P3["Phase 3 merge, Phase 4 parts by reference (no layer or pattern cells)"]
    LY --> P3
    P3 --> J["join-threats-md.py: proves outcomes and AGP- cells; layers, patterns, 4b, layer table, lifecycle"]
    J --> CK["check-threat-model.py: warnings, notes, likelihood counts + advisory (FR-11)"]
  end
```

- **PR 1's flow stands alone.** The scorer stage reads `threats.md`, and, as plan-pinned inputs, the baseline run folder's `risk-scores.md` and `threats.md` and both architecture copies.
- **PR 2's flow** runs the pass between Phase 2 and Phase 3. `reassess-plan` runs only after Phase 2's records are complete, so no carried text is on disk while Phase 2 runs (D-4). No Phase 2 brief or record can hold carried text. A Phase 2 agent still running after its watch timed out could read `reassess/inputs/`, but its late result stays out (D6), so no Phase 2 finding depends on it.

## Project Structure

### Documentation (this feature)

```
specs/488-scoring-delta-rules/
├── spec.md                 # PM-approved
├── research.md             # codebase map + Phase 0 pointer
├── plan.md                 # this file
├── data-model.md           # entities and state
├── quickstart.md           # how to verify each PR locally and live
├── contracts/
│   ├── pr1-scoring.md      # flags, marker, resolver, raise, arch facts, router, borrowed, review dates, --rescore, variance
│   └── pr2-detection.md    # inventory/2, layers.json, item forms, sections/2, rules module, pass files, joiner rows, advisory
├── feasibility-check.md    # team-lead, define stage
└── tasks.md                # /aod.tasks
```

### Source code (repository root)

```
scripts/
├── tachi_scoring_rules.py     # PR 1 (extended)
├── tachi_scoring.py           # PR 1
├── render-risk-scores.py      # PR 1
├── tachi-stage.py             # PR 1, PR 2
├── tachi_parts.py             # PR 1, PR 2
├── tachi_maestro_rules.py     # PR 2 (new)
├── join-threats-md.py         # PR 2
├── check-threat-model.py      # PR 2
├── attack-chains.py           # PR 2
└── tachi_parsers.py           # PR 2
tests/scripts/
├── test_tachi_scoring_rules.py, test_render_risk_scores.py, test_tachi_stage.py, test_tachi_parts.py   # extended
├── test_trust_resolver.py           # PR 1 (new)
├── test_scoring_rules_488.py        # PR 1 (new): FR-1, FR-3, FR-5, S-1, S-4, S-8, SC-9's second run
├── test_maestro_rules.py            # PR 2 (new): FR-17, FR-18, FR-20, M-3, SC-5, SC-6
├── test_reassessment_pass.py        # PR 2 (new): FR-13 to FR-15, S-12, S-14
├── test_likelihood_rubric.py        # PR 2 (new): FR-10 drift, FR-11 advisory
├── test_contract_text_488.py        # PR 1, PR 2 (new): FR-23's drift checks over the sweep list
└── generate_large_arch_fixture.py   # oracle and new variants
```

## Phase 0: Plan-stage decisions (every registered input resolved)

Each entry gives the decision, the rationale and the alternatives considered. The contracts hold the full rule.

| ID | Decision | Rationale | Alternatives |
|---|---|---|---|
| **P-1** | Flag strings as S-3 lists, except that the borrowed flag is `unchecked:cvss_base:borrowed-primary=<ID>`. The flag grammar is `kind:field:cause` split at the last colon, so the cause can't hold a colon, and `-primary=<ID>` follows the existing `primary=<ID>` form (PM I-4). The F-374 module-signature contract is amended in place, and the template's legend gains S-3's "On later runs" column. | One vocabulary, one grammar | `borrowed:primary=<ID>`: breaks the grammar |
| **P-2** | The level used goes in the existing `reachability.trust_level` field, as the effective level after the resolver and the raise. One new closed field, `reachability.raised_by`, holds the raising flow's source name, written only when raised. The contract amendment adds the field. `risk-scores.md` stays schema 1.1: the Scoring Inputs field set is a contract, not the schema's structure, and the field is additive. | The raise's reason survives carrying, with no re-reading of flows | Re-derive the reason each run: that is exactly the instability FR-5 forbids |
| **P-3** | A recompute uses the stored `reachability.zone` for the ±0.5 keywords, unless the component moved to another zone: then the new zone is used and stored. Zone-keyword matching is otherwise unchanged (spec, Out of scope); a follow-up issue is filed at delivery (PM I-3). | A recompute moves only what the rule changed | — |
| **P-4** | Add a fixture row: a Trusted component's carried finding recomputed to Semi-Trusted from stored counts lands on 4.0, beside a fresh sibling at 5.5. Expected, and documented in the release notes' known limits. | Proves the arithmetic is the rule's, not a defect | — |
| **P-5** | `inventory.json` goes to `tachi.phase1-inventory/2`. Each zone gains `trust_level`, the label exactly as Section 2's Trust Zones table will show it. Components lose `maestro_layer` (FR-19). Code resolves both sides with S-5's resolver. The baseline side is read from the baseline `threats.md`'s Section 2 Trust Zones table. `check-threat-model.py` warns `trust-label:differs` when a Section 2 Trust Level cell differs from the inventory's `trust_level` for that zone (L-10). | One resolver on both sides of the comparison | Ask the model for a canonical level: a second judgment, and drift |
| **P-6** | The routing table lives in `tachi_maestro_rules.py` as closed data. STRIDE prefixes map to their agents. TE, OI and MI map to human-trust-exploitation, output-integrity and misinformation. AG and LLM map by the finding's OWASP token, through a table derived from each agent's declared primary tokens; ambiguous tokens are listed with their owner. Defaults: AG → agent-autonomy, LLM → prompt-injection. `ROUTE_NAMES`: the closed tuple of the 14 agent names. `TOKEN_ROUTES`: the token → agent table for AG and LLM. `watch --pass reassess` checks its arguments against `ROUTE_NAMES`. A test checks every token that a shipped example uses. | Deterministic, testable, no model in routing | Route by the ID map: lost after the first carry |
| **P-7** | The pass's limits: one wave; at most one dispatch per routed agent type (≤14), each with one retry in a second wave with its own watch; at most 200 candidates, highest risk first (Critical → Note, then ID order), and at most 40 per dispatch. Each verdict holds at most 300 characters of reason, 600 of threat and 600 of mitigation. **The deadline** is a mode of ADR-050 D6's watch: `tachi-stage.py watch --pass reassess --out '<out>' <route> …` takes 1 to 14 route names from the closed `tachi_maestro_rules.ROUTE_NAMES`, polls `{out}/.tachi-build/reassess/returns/<route>.json`, exits 0 when every route has its file or 3 at `WATCH_SECONDS_REASSESS = 1800`, and writes nothing. The orchestrator writes each route's return file once as its agent returns, and `outcome: "timed_out"` for each route still missing on exit 3; a late return changes nothing (contracts/pr2-detection.md §5, H-2). The pass's dispatches count toward D6's 16 in flight. `WATCH_SECONDS_REASSESS` is provisional: L6 logs each reassess dispatch's duration, and a timeout, or a dispatch longer than half the deadline, re-amends it to at least twice the longest, rounded up to 15 minutes, before PR 2 merges (D6's rule, L-5). | Typical added context is about 20k tokens. The ceiling is set by the caps: 200 verdicts × at most 1,500 characters (reason 300, threat 600, mitigation 600). Read once in the Agent result and written once into the return file, that is about 150k tokens at worst (75k per copy). L6 records the actual figure. TW-CTX lowers the candidate cap first | Per-candidate dispatch: too many calls. Reusing Phase 2's watch unchanged: it takes only `dsp-` IDs and polls `records/`, which FR-15 keeps the pass out of |
| **P-8** | Subsumed by contracts/pr2-detection.md §7a (H-1). Code decides each baseline finding's outcome in `reassess/checked.json`; the orchestrator writes a `resolved:*` ID in `resolved` and counts it as any resolved finding; the joiner fills the Section 4c row from the baseline's row (component, threat, last risk level) and the fixed or verdict reason (§7), and refuses parts that disagree with `checked.json`. `check-threat-model.py`'s coverage gate runs after the join, as today, so a component left with no finding is caught. | Code decides, the orchestrator writes by reference, the joiner proves it: F-374's C-1 pattern, one writer per count table | Have the orchestrator decide it: model-authored again. Have the joiner write Sections 5 and 6 too: a scope change |
| **P-9** | `sections.json` goes to `tachi.sections/2`. `rows` drops `patterns`, `risk_by_layer` and `lifecycle`, because the joiner computes them. The item forms drop `maestro_layer` from components, category tables and `actions`, and `pattern` from `actions`. | SV-2b's PM-scoped amendment | Keep the keys and ignore them: two sources of truth |
| **P-10** | A rename is matched when: a baseline component is absent from this run; exactly one new component has the same `dfd_type` and the same **non-empty** flow-neighbour set (by name, excluding itself); and that new component matches no other absent baseline component. Any other case is a removal plus an addition. A removed component's carried findings are `resolved:component-removed` (contracts/pr2-detection.md §7a). Today's rename test, whose key contains the name, is replaced. | Unique in both directions, structural, no text. Two isolated components (empty neighbour sets) never match (M-8) | Fuzzy name matching: unstable |
| **P-11** | `/tachi.risk-score <out> [--baseline <dir>] --rescore <ID>[,<ID>…]` sends the listed UNCHANGED findings to the scorer. **Routing:** `route_scorer_units(..., rescore: frozenset = frozenset())` gains one keyword, last, with a default; a carried ID in `rescore` goes `to_agent` and its `status` entry stays `UNCHANGED`. The planner records the sorted IDs in `params.rescore`, covered by the plan digest, and the renderer passes `params.rescore` to the router, so planner and renderer can't disagree. **Output:** the row's values are fresh (Source `fresh`); it keeps `UNCHANGED` in every output, and its SARIF `baselineState` stays `unchanged`. **Governance follows M-1's rule-change treatment, not UPDATED's:** `governance_for` is called with status `UNCHANGED` and, when the band moved, `band_change="corrected"` (R-5), else `"none"`. So the owner and overrides are kept, and the review date counts from the original scoring date with the new band's SLA: a band rise can make the finding overdue at once, a band fall gives the original date plus the longer SLA, and a band that holds keeps its review date (an SLA override keeps its review date in every case). The ID is kept, and with it the alert. **Flag:** each re-scored row carries `override:cvss_base:rescored` (kind `override`, because a person asked for it), shown once, on the run that re-scored it, with the old and new CVSS in the Flags table's Stored and Rendered columns. **Validation:** an unknown, malformed, RESOLVED or baseline-less ID is refused with exit 2, naming it; an ID that is already NEW or UPDATED in this run is accepted with a note, `<ID> is already scored fresh in this run`, and left out of `params.rescore` (PM I-2). **Documented** in `.claude/commands/tachi.risk-score.md` and PR 1's release notes, as additive (PM I-3). **Tests:** a band rise (overdue at once), a band fall (original date plus the longer SLA), a band that holds (review date kept), a refused ID, and an already-fresh ID accepted with the note. | The smallest mechanism that meets S-16: one validated option, no new rule, finding or output file. The clock can't be reset at a user's request (PM W-1) | Manual baseline edit: fragile. A whole run with no baseline: loses every date. UPDATED governance: restarts the clock when the band moves, a loophole |
| **P-12** | The thresholds of 30 findings and 15 points are confirmed in W0′ (one T-task) against public counts only (NFR-7): **(a) Must fire:** the #397 counts, 1 of 185 NEW against 44 of 202 carried (0.5% against 21.8%). **(b) Must not fire:** the run-to-run noise on #374's fixture, the three typed-agent runs at 1 of 105, 2 of 67 and 2 of 80, paired with each other. **(c) Recorded:** the earlier build's 12 of 41 against those three runs. It fires, and this is the case where older ratings predate the rubric, which the message names. **(d) Recorded:** the two L0 runs on `examples/mermaid-agentic-app` (P-15), and the fixture's carried distribution. The record states the margin: the smallest gap in (a) to (d) that fires, and the largest that doesn't. The thresholds stand if (a) fires and (b) doesn't. Otherwise, or if any number is to change, the change goes back to the PM before W1′. Synthetic count sets reproduce these counts. No private run content is used. **S-11's open choice:** the calibration message isn't written into `threats.md` §8, because the check runs after the join and writes no output; the closing summary's Notes and the stage record carry it (PM I-1). | The PRD left the numbers to the plan; the PRD's N9 row already brackets 15 points | — |
| **P-13** | Settled. The contracts for the item forms, the layer source, the verdict and return files, who decides and writes each baseline finding's fate (§7a) and the pass's deadline (§5's watch mode) are written now, in `contracts/pr2-detection.md`. | The feasibility check's recommendation 4: they decide D1's length | Write at W0′: delays D2 to D4 |
| **P-14** | PR 1's new tests join the `f374-offline` and `f374-py39-floor` lists. PR 2's do too, and `tachi_maestro_rules.py` joins `coverage-f374.ini`. `test_pattern_synthesis.py` and `test_pattern_classification_rules.py`, which run in no workflow today, join both F-374 lists in the commit that makes them import `tachi_maestro_rules` (L-4). `tachi-pytest.yml` keeps its gated list; `test_cvss_category_defaults.py` already runs in both. One commit per wiring change. | One gate family for the F-374 surfaces | A new workflow: more CI time |
| **P-15** | L0, two threat-model runs on `examples/mermaid-agentic-app` with the v4.48.7 build, is recorded in PR 1's W0. It must land before any rubric text exists on any branch. | RK-9 | Record at PR 2's W0′: the rubric is drafted before then |
| **P-16** | Yes. `tachi-stage.py layers` writes `phase1/agp.json` (M-6); the orchestrator writes each `agp.new` finding as a NEW item, and the joiner checks its cells against `agp.json` (H-1). The `Related:` line is then computed by the joiner at the join, over the joined findings' patterns: the open findings (NEW, UPDATED and UNCHANGED) to which the rules module assigned the same pattern in this join, in finding-ID order, at most 5, then `and <n> more`. It is appended after the cell check, so the check compares the cells without it, and it is written only when there is at least one (PM W-4). | M-2's overlap made visible, byte-stable (NFR-3) | Compute it in `reassess-plan`: no NEW finding exists yet, and the baseline's pattern labels are the overmatched ones |

### Deviations from the spec's wording (accepted by the PM and the architect at the plan review, 2026-12-21)

- **PL-1: S-2's "stamp" becomes a rules marker.**
  - **The problem.** The renderer stamps the package version (`tachi_parts.VERSION`), which stays `4.48.7` on the branch until release-please bumps it at release. A baseline written by the new rules during the build, or by PR 1's own live runs, would read as "written before this rule". The trust correction would then repeat, and SC-9's second-run check would fail on every release candidate.
  - **The fix.** The renderer writes `<!-- tachi-scoring-rules: 2 -->` beside the stamp. Its absence, or a malformed marker, means "before". This keeps S-2's intent: one decision per baseline, read from a line that the renderer writes and that a missing or malformed line defaults safely. The reader compares the marker's value with `SCORING_RULES` (a new constant, 2, in `tachi_scoring_rules.py`). Absent, malformed or lower means "before" (L-9).
- **PL-3: S-16's losses are smaller than the spec says.** S-16 lists "the original scoring date and its SLA clock, owner and overrides" as losses. For an UPDATED finding in general, `governance_for` keeps the owner and the overrides, and keeps the review date when the band holds. So an UPDATED finding has one loss: when its band differs, the original scoring date is replaced by the run date, so the review clock restarts; an SLA override keeps its review date even then. The owner, the overrides and the finding ID (and with it the alert) are always kept. This is a correction of fact, not of scope. `--rescore` doesn't use the UPDATED treatment: W-1 of the PM's plan review sets the clock that `--rescore` uses (M-1's treatment, not the UPDATED restart). The release notes therefore say: re-scoring keeps the ID, the alert, the owner, the overrides and the original scoring date. The new score is a fresh model judgment and can move either way. If the band changes, the review date counts from the original scoring date, so a band rise can make the finding overdue at once.
- **PL-2: the joiner writes the lifecycle table (§8).** S-14 needs a "carried, not re-assessed" line with counts and IDs, which only code knows. So §8's Finding Lifecycle rows leave the orchestrator's sections, in addition to the PM's SV-2b scope (layer cells, pattern cells, Section 4b and the layer table). The counts are deterministic from the joined statuses. The PM accepted this as a scope extension of SV-2b, and ADR-050's amendment names all six joiner-written surfaces, the sixth being the cells of Section 4c rows for code-decided resolutions (contracts/pr2-detection.md §7a, DM-3). **PM ruling on the sixth surface: ACCEPT**, as a further extension of SV-2b. ADR-050 closes the list at six. The joiner refuses any 4c item that disagrees with `checked.json`, and verdict reasons are escaped and capped.
  - The joiner writes the table from the final statuses of contracts/pr2-detection.md §7a. The RESOLVED count includes `resolved:verdict`, `resolved:component-removed` and `resolved:agp-conditions`.
  - The Description cells are constants in the joiner, with UPDATED's text from FR-12.
  - `_read_manifest`'s Section 8 guard keys on `rows.baseline_reference` alone.
- **PL-4: FR-15's 'one file' becomes one return file per route.** ADR-050 D6's watch needs a file per dispatch to poll (H-2), so the orchestrator writes `reassess/returns/<route>.json` (and `<route>.retry.json`), and `reassess-check` validates them into one code-written `checked.json`. Validation is per verdict (M-7): an invalid verdict loses only its candidate, and an unparseable or cut return loses only its route's candidates. FR-15's intent holds: model output is validated by a shipped script before it reaches the join, and nothing fails the run.
  - Added by the independent delta check (DM-5). **PM ruling: ACCEPT**, on one condition: when a whole route returns no usable verdicts, the `reassess:unassessed` warning names the route (contracts/pr2-detection.md §9).

## Technical Approach

### PR 1: Scoring

**The rules, in `tachi_scoring_rules.py`** (contracts/pr1-scoring.md):
1. **FR-1.** `cvss_chain` takes no bounds: `assessed = base`. `clamp_cause` keeps only `ceiling`, for the asset modifier's 9.2. The category-default gap is computed for freshly assessed rows only, on the CVSS base score before the asset modifier (`chain.base`), and gives `divergent:cvss_base:category-default`.
   - `check_carried_vector` follows contract §1's decision table (M-2): `old(v, tags)` is the chain with the bounds the row was scored under (its stored `score_bounds` in renderer form, or any category's ±1.0 bounds in legacy form), and `new(v, tags)` has none. A stored score equal to `old` and not `new` renders `new` with `bound-removed`; one that matches neither is `corrected:cvss_base:vector`, because the error wins. Today's tags step stays.
   - The bound table survives only as legacy-read-only data, `tachi_scoring_rules._LEGACY_BOUNDS`, never applied to a fresh row. Step 5's `bound-n17c` case (a legacy score equal to another category's clamp) is now `bound-removed` through the any-category candidate, and borrowed detection (S-8) names the peer.
   - A derived value (composite, band) takes `rule-change` when the old rule's value from the stored inputs equals the stored value; otherwise today's `arithmetic` or `band-mapping`.
2. **FR-3.** `route_scorer_units` sends a non-carried peer to `copy_primary` only if `PREFIX_CATEGORY[peer] == PREFIX_CATEGORY[primary]` and the primary is in `to_agent` in this run. Every other non-carried peer goes `to_agent`. The planner and the renderer both call it, so they can't disagree. `peer_divergence` applies only to same-category peers.
3. **S-5.** `resolve_trust_label(label) -> TrustResolution(level, matched, rule)`: canonical values, stems, negation, the qualifier list, least trusted wins, no match → Semi-Trusted. `render-risk-scores.py`'s `_label_level`, `_TRUST_WORDS` and its compound-label flag are deleted, and its users call the resolver. W-6's rule applies: a scorer's Untrusted stands for an unmatched label.
4. **S-1.** `architecture_change(current: Optional[str], baseline: Optional[str], components: Sequence[str]) -> ArchitectureChange(state, changed_lines, named)`:
   - It normalizes line endings and trailing whitespace, drops lines that hold no letter or digit (blank lines, rules, fences, table separators; PM W-2), and compares the lines by contract §5's anchor rule (L-3, amended at P1).
   - `named` maps each changed line to the known component names it contains, as whole words, case-insensitive, found by plain substring scanning with word-boundary checks. No regex is built from input (FR-22).
   - An input over 1 MiB, or with more than 20,000 lines in either copy, is `unknown`.
5. **FR-5.** `rule_change_corrections(row, *, marker, facts, run_level, raised, named, flows_differ)` returns the corrections and flags in S-3's precedence (contract §6, M-1). With no marker, it corrects once. With the marker, the stored level is carried, unless S-1's narrowing applies: the file changed, `named` (a changed line names the component or a flow neighbour), and its level differs or `flows_differ`. `run_level` resolves this run's Section 2 label for the row's stored zone.
6. **S-8.** `borrowed_from(peer_row, primary_row, form)`: equal stored inputs, and only in a pre-marker baseline. From the marker on, the flag is read back from `BaselineRow.persisted_flags`, which is parsed from the baseline's Score Flags table.
7. **S-4.** No new `governance_for` parameter: `classify_band_change(..., band_with_baseline_tags)` already gives the split. `_carry` computes `band_with_baseline_tags` with the new rules, so a band that the rule alone moved is `corrected` (R-5), and one that only the tags moved is `retagged-*` (ruling A). The four cases are tested through `_carry` (L-1).

**The renderer** (`render-risk-scores.py`):
- It reads Section 1's Data Flows and Section 2's Trust Zones through the one `parse_scope_data` call it already makes (by column name; only `data_flows` is newly used) and resolves every zone.
- It marks entry points: a Trusted destination of a flow from an Untrusted source, where an External Entity with no zone counts as Untrusted. Unmatched endpoints are counted into one `flows-unmatched` warning.
- For a fresh row on an entry-point component, reachability starts from 5.5 (FR-7.1), and the reason line is written beside it.
- It reads both architecture copies and the baseline `threats.md` only as plan-pinned, digest-checked inputs (M-1): `architecture_copy` and `baseline_architecture_copy`, each capped at 1 MiB, and `baseline_threats`, capped at 16 MiB (W0 ruling). `"architecture.md"` joins `BASELINE_FILE_NAMES`, which is the baseline's optional file set: a file that passes goes in `files`, any other in `file_reasons`. A copy that is absent or refused gives `unknown`.
- It writes the rules marker, and the summary lines: category-default, corrections, rule-not-applied, the per-component level differences (FR-2, FR-8.1), and contract §4a's notes (kept after an architecture change, architecture not compared), which never call `run.warn`.

**The planner** (`tachi-stage.py plan`): `--rescore` takes a comma list of IDs and records the valid ones, sorted, in `params.rescore` (P-11). Each must be an open UNCHANGED finding with a baseline row; an unknown, malformed, RESOLVED or baseline-less ID is refused with exit 2, and one already NEW or UPDATED in this run is accepted with a note. The listed findings are routed `to_agent`, keep status UNCHANGED, and are governed with `band_change="corrected"` when the band moved (P-11, PM W-1).

**Text** (FR-23): `.claude/commands/tachi.risk-score.md` (the `--rescore` option: usage, validation, the clock); the bound sections in the risk-scoring `SKILL.md`, `cvss-vectors.md` (the bounded-range table goes; its pin test is replaced by a test that no bound text remains), `asset-modifiers.md` and `severity-bands.md`; `risk-scorer.md`; `schemas/risk-scoring.yaml` (`score_bounds` marked legacy, read-only); the template's CVSS column, Scoring Inputs, Flags legend and methodology 5.6; ADR-018; ADR-050; `docs/architecture/01_system_design/README.md` and its init-baseline mirror; the adapter's 2c text and its "same underlying issue" sentence; `trust-zones.md` 2c (the resolver's rule, word for word); `reachability-analysis.md` (the entry-point rule, attributed to tachi). `test_contract_text_488.py` checks each.

**Variance (FR-9)**: a test-side tool, `tests/tools/score_variance.py`, which isn't shipped, reads N `risk-scores.md` files and prints S-9's format. The published record is `docs/guides/RISK_SCORE_VARIANCE.md`, and methodology 5.6 points to it in place of "±0.5 tolerance".

### PR 2: Detection (build order: FR-10 → FR-17 to FR-20 → FR-12 to FR-16, with FR-11 beside them)

**FR-10.** The rubric goes into `severity-bands-shared.md`: three levels by attacker access, preconditions and known techniques, mapped to the OWASP Risk Rating factors, with S-10's tie-break. The 14 agents' inline lists and the 6 adapters' "OWASP factors" become a one-line pointer. `schemas/finding.yaml`'s description points there. `test_likelihood_rubric.py` checks that no agent states a scale and that no "worst case" or "rate higher" wording appears.

**FR-11.** `check-threat-model.py` computes the NEW and carried likelihood counts after the join, excluding `AGP-`, as six flat keys in `THREAT_MODEL_COUNTS`. It writes `advisories` into its hand-off, and `close` copies them into the stage record (both optional keys; codes from the closed `ADVISORY_CODES`). The status rule ignores `advisories`. `/tachi.threat-model`'s closing summary prints advisories under "Notes" (contracts/pr2-detection.md §8, M-4).

**FR-17 to FR-20** (`tachi_maestro_rules.py`, contracts/pr2-detection.md):
- **Layers:** a name-first word list with stems, the last-keyword tie-break, and the type and description only when the name matches nothing. The expected-labels table has at least 25 names from the shipped examples.
- **Patterns:** R-02 and R-04 gain finding-level conditions; R-01 to R-06 are re-checked; `description_contains` uses word matching.
- **The multi-agent test:** tool and MCP servers are excluded by name rule.
- **`AGP-` generation:** from the architecture and the baseline only; IDs above the high-water mark; carried ones whose conditions fail become RESOLVED with a cause (S-15).
- **Wiring:**
  - `tachi-stage.py layers` writes `phase1/layers.json` and `phase1/agp.json` (the `AGP-` plan) after Phase 1. It reads the inventory, the flows and the baseline `threats.md`'s `AGP-` rows and high-water mark. This keeps `AGP-` generation in PR 2 even if V3 moves FR-12 to FR-16 to a third PR (M-6).
  - The orchestrator writes each `agp.new` finding as a NEW item whose cells equal `agp.json`'s, and counts it in Sections 4a, 5 and 6 (§7a).
  - The joiner fills every layer cell, the components table's layer column, Section 4b, Risk by MAESTRO Layer and lifecycle, computes patterns from the finding text it joins, checks each `AGP-` item's cells, and then appends its `Related:` line (P-16).
  - The orchestrator's Phase 1 classification and Phase 3.6 authoring are removed. Its text points to the code.
- **Readers:** `attack-chains.py`, `check-threat-model.py`, and the renderer's `_identity` go through `tachi_parsers.component_layers(threats_md)` (FR-19). `parse_finding_layers` keeps its name and becomes `component_layers` applied per finding, so its callers (`generate-threats-sarif.py`, `render-compensating-controls.py`, `tachi-stage.py _finding_layers`) change with it; `extract-report-data.py` and `extract-infographic-data.py` read the joiner-written Risk by MAESTRO Layer table. The drift test lists all of them (L-2).
- **Tests:** the pattern-synthesis tests import the module, and its YAML mirror is deleted. The `arch_mermaid_agentic_app` fixture is rebuilt from the real example.

**FR-12 to FR-16** (one unit):
- **The rule:** stated once in `baseline-correlation.md`; `orchestrator.md` Phase 1a and ADR-018 point to it.
- **Planning:** `tachi-stage.py reassess-plan` runs after Phase 2's records are complete and before the pass's dispatch, so no carried text is on disk while Phase 2 runs (L-6, PM W-7). It reads the inventory, `layers.json`, `phase1/agp.json` (never writing it), the baseline `threats.md` and both architecture copies. It computes S-1's facts with PR 1's function, matches renames (P-10), and writes `reassess/plan.json` (the candidates, their routes and changed lines, the cap's left-outs, and the "names no component" lines) and then `reassess/inputs/`.
- **Dispatch:** the orchestrator dispatches one typed agent per route with `reassess/inputs/<route>.json` (schema `tachi.reassess-input/1`, carried text marked as data), starts `watch --pass reassess` in the background, and writes each route's `reassess/returns/<route>.json` once as its agent returns (H-2, L-7).
- **Validation and outcomes:** `tachi-stage.py reassess-check` reads the return files, validates each verdict on its own (closed keys, candidate IDs, text screened as a `threats-md` cell is, line-number causes; M-7), and writes `reassess/checked.json` with one outcome for every baseline open finding (§7a). A bad verdict or an unparseable return makes only its candidates unassessed; it never fails the run.
- **Joining:** the orchestrator writes the outcomes by reference; the joiner fills and overlays them from the pinned `checked.json`, refuses parts that disagree, and writes the §8 "carried, not re-assessed" line (S-14) (contracts/pr2-detection.md §7a, H-1).
- **Reporting:** `check-threat-model.py` warns on unassessed candidates, on lines that name no component, and on a missing baseline copy. It lists every lowered rating and resolved finding as a note in the closing summary, which doesn't change the run's status (contracts/pr2-detection.md §9).

### Waves (the team-lead finalizes at `/aod.tasks`)

| Wave | Lanes (one writer per file per wave) | Central window (days) |
|---|---|---|
| **W0** | Pre-state run in a scratch clone (devops); L0 control (tester, P-15); ADR-018 and ADR-050 PR 1 amendments, accepted (architect) | 0.15 |
| **W1** | **S1:** `tachi_scoring_rules.py`, `tachi_scoring.py`, `tachi_parts.py`. **S2:** `render-risk-scores.py`, `tachi-stage.py` (`--rescore`). **S3:** references, schema, template, adapter, ADR text, README and mirror. **T:** tests first (`test_trust_resolver.py`, `test_scoring_rules_488.py`, goldens, fixture oracle and the `rules-upgrade` variant). **D2:** `tachi_maestro_rules.py` and its tests, new files only (off-branch, for PR 2) | 1.00 |
| **W2** | Offline end-to-end; live L1 to L4; architect checkpoint, code review, security scan | 0.50 |
| **W3** | Release notes (PM); CI, merge, release check (devops) | 0.25 |
| **W0′** | Branch `488-detection` from `main`; ADR-018, ADR-020, ADR-026 and ADR-050 PR 2 amendments, accepted; P-12 confirmation | 0.15 |
| **W1′** | **D1:** item forms, inventory `/2`, `sections/2`, the joiner's layer, pattern, 4b, layer-table, lifecycle and `AGP-` work. **D2:** finish the module, drift tests, the readers. **D3:** rubric, 14 agents, 6 adapters, schema, the advisory. **D4:** `reassess-plan` and the rename match (new code). **T:** seeded-change fixtures (`arch-change`) | 1.00 |
| **W2′** | **D1:** §7a in the joiner (pinned pass inputs, the reference overlay, the outcome and `AGP-` cell refusals), `orchestrator.md`. **D4:** `reassess-check`, `watch --pass reassess` and the return files, handed to D1 where it touches D1's files. **D3:** reference text and sweep. **devops:** manifest, permissions, CI | 1.10 |
| **W3′** | Offline end-to-end; architect checkpoint, code review, security scan | 0.40 |
| **W4′** | Live L5 and L6; PM trip-wire rulings; the priced fix wave (0.40) | 0.60 + 0.40 |
| **W5′** | Release notes, ADR status, merge, follow-ups (#364, #424, #477 comments; the I-3 issue) | 0.20 |

**Critical path:** W0 ADR acceptance → S1's interfaces → S2's renderer → PR 1's merge → W0′ → D1's joiner → L6 → the fix wave and re-run → PR 2's merge.

### Trip-wires (carried from the feasibility check §6, measured basis)

| ID | When | Trigger | Action |
|---|---|---|---|
| TW-0 | `/aod.tasks` | Calibrated projection above 7.5 days | PM asks the maintainer about V1 and V2 before any PR 2 wave |
| TW-ADR | Before W1 and W1′ | An amendment or a contract for that PR isn't accepted | That wave doesn't start on the affected files |
| TW-ESC | End of W1′ | A lane more than 50% over, or more than 4.0 days left | V3: FR-12 to FR-16 become a third PR |
| TW-CTX | L6 | Peak context above 800,000 tokens, or any compaction | Stop, and go back to the architect and the PM. Lower P-7's cap first, then V3 |
| TW-L | Any live row | A second failed attempt | No third attempt; record and rule |
| **TW-SC9** (new) | W2 | SC-9's second run moves a carried score | Stop the PR 1 merge; architect ruling |

## Review Resolutions

- **Architect section 4 and v1.3:**
  - every item maps to S-1 to S-17 or P-1 to P-16;
  - the narrowing concern is S-1's fourth bullet, implemented in `rule_change_corrections`;
  - "no baseline copy" is `unknown`, which counts as unchanged;
  - "written before" is PL-1;
  - the borrowed flag's survival is S-8, read back;
  - M-3 with FR-20 is S-15;
  - the keyword exception is in `test_maestro_rules.py`.
- **PM spec review (W-1 to W-9, I-1 to I-5):** folded in the spec. I-3's follow-up issue is a W5′ task, and I-4 is P-1.
- **Feasibility concerns C-1 to C-10:** settled at define (PRD v1.2). C-2 is P-9 and PL-2, C-3 is S-1's `unknown`, C-6 is P-7 and P-8, and C-9 is S-11.
- **Plan review (2026-12-21).** Architect CHANGES_REQUESTED (`.aod/results/architect-488-plan.md`) and PM APPROVED_WITH_CONCERNS (`.aod/results/product-manager-488-plan.md`).
  - **Folded, architect:** H-1 (contracts/pr2-detection.md §7a), H-2 (the reassess watch mode and return files), M-1 to M-8, L-1 to L-11, section 3's PL-1 and PL-2 text, and the 8 inaccuracies of section 4 (Section 2's Trust Zones; `BASELINE_FILE_NAMES` is the optional set; five PR 1 modules; P-7's context bound; FR-11's hand-off; §9's warning wiring; the watch; S-4 needs no new parameter).
  - **Folded, PM:** W-1 to W-8 and I-1 to I-4. W-6 was applied to the spec before this revision.
  - **Reconciliations (main session, binding):**
    - **`--rescore`:** the architect's M-3 structure (router keyword, `params.rescore` under the plan digest, UNCHANGED in every output, `override:cvss_base:rescored` with Stored and Rendered values) with the PM's W-1 clock (`governance_for` with status UNCHANGED and `band_change="corrected"` when the band moved), not UPDATED. Tests: band rise, band fall, band holds, refused ID, and I-2's already-fresh ID. Documented in `.claude/commands/tachi.risk-score.md`.
    - **PL-3:** the PM's W-1 append; the correction of fact about UPDATED stays where the plan describes UPDATED.
    - **Warnings and notes:** warnings are `reassess:unassessed`, `arch-change:unnamed-lines`, `arch-change:not-checked` and `trust-label:differs`, joining `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]`; notes are `ADVISORY_CODES = ("likelihood-calibration", "reassess:lowered", "reassess:resolved")` in the optional `advisories` key. The architecture comparison drops lines with no letter or digit, follows PR 1 contract §5's anchor rule, and treats more than 20,000 lines as `unknown`.
    - **P-16's Related line:** `phase1/agp.json` is written by `tachi-stage.py layers`; the orchestrator writes the `AGP-` NEW items from it; the joiner checks their cells and then appends the `Related:` line, computed at the join.
    - **Order:** `reassess-plan` runs after Phase 2's records are complete; `inputs/` is written then; no Phase 2 brief or record can hold carried text, and a timed-out Phase 2 agent's late result stays out (D6).
  - **Now settled:** P-7 (H-2, M-5, L-5), P-10 (M-8), P-11 (M-3 with W-1) and P-13 (H-1 and H-2).
  - Independent delta check (architect-488-plan-delta.md): DM-1 to DM-5 and DL-1 to DL-10 folded; PL-4 added. Mechanical check: APPROVED_WITH_CONCERNS, 0 inaccuracies; DX-1 and DX-2 folded. PM follow-up: PL-4 and the sixth surface accepted, with their conditions folded.

## Verification & Gates

| Gate | When | Pass condition |
|---|---|---|
| G-1 Offline, PR 1 | W2 | The F-374 jobs are green, with the new modules; coverage ≥ 80%; every SC-1, SC-2, SC-3 (offline), SC-9 and SC-10 test passes; the pre-state's known failures are unchanged. SC-10's table (band changes on the fixture, by category, up and down) is written to `test-results/` and quoted in PR 1's release notes (FR-25 item 1) |
| G-2 Live, PR 1 | W2 | L1 (3 fresh runs), L2 (3 baseline-aware runs plus SC-9's second run), L3 (peers routed; cost recorded) and L4 (controls reads the new flags). Each live row records the model, the effort (both settings) and the stop reasons |
| G-3 Offline, PR 2 | W3′ | SC-4(a), SC-4(c), SC-5 (code half), SC-6 and SC-7 pass; a PR 1-written baseline loads (S-17) |
| G-4 Live, PR 2 | W4′ | L5 (2 runs) and L6 (threat model then scorer). TW-CTX is not fired. SC-4(b) and SC-4(d) are recorded |
| G-5 Release | W3, W5′ | The release notes meet the spec's per-PR table and also state the plan-stage additions. **PR 1:** `--rescore` with its clock (P-11, PM W-1), stated as additive (PM I-3); the final borrowed flag string, `unchecked:cvss_base:borrowed-primary=<ID>` (P-1), used in place of the spec's working string `borrowed-from=<ID>` in every mapping sentence; the new optional `reachability.raised_by` field and the effective level in `reachability.trust_level` (P-2; schema stays 1.1), and that a tachi older than this release reading a PR 1 baseline reports one `unknown-field` Input Issue per raised row and still loads the finding (FR-25 item 10); `score_bounds` no longer written; the `flows-missing` and `flows-unmatched` warnings; P-4's 4.0-beside-5.5 case as a known limit. **PR 2:** the warning codes and the notes of contracts/pr2-detection.md §9, and which of them change the run's status; the calibration message appears only when both groups hold at least 30 findings; the `AGP-` `Related:` line; the layer column of the components table now comes from code, and a v4.48.x `threats.md` now shows its components' layers, not its finding cells (FR-25 item 4, L-2). Each release-please PR opens, and #397's items are ticked as each ships |

## Risks (deltas over the PRD and the feasibility check)

| ID | Risk | Mitigation |
|---|---|---|
| PR-1 | PL-1's marker is missing from a file written by a hand-edited or old renderer | Absence means "before", and the one-time correction is idempotent on the bound row. The trust row's stored level is written on that run, so the next run carries it |
| PR-2 | Section 1's flow endpoints use display names that don't match component names | Unmatched endpoints raise nothing and are counted in one warning (FR-8). A read-only count found 0 unmatched endpoints over the seven top-level `examples/*/threats.md` (PM I-4); contract §12's FR-7.2 test pins it, and L1 records the count on `ascii-web-api` |
| PR-3 | Removing the orchestrator's layer and pattern cells shrinks its parts, but code's labels differ from the examples' committed ones | Expected. FR-24 attribution, and the examples wait for #364 |
| PR-4 | The routing table misroutes a token shared by two agents | P-6's ambiguity list and the test over every token the shipped examples use. A misroute gives a weaker verdict, not a wrong status: `reassess-check` validates each verdict's fields, and the joiner proves the outcomes (§7a) |

## Carried to `/aod.tasks`

- One task per FR and per S/P decision, with the lane, the PR and the test that proves it.
- W0's L0 before any rubric text (P-15); W0′'s P-12 confirmation.
- The init-baseline mirror regeneration in the same commit as the README edit (NFR-6).
- The reference check lines for `trust-zones.md`, `cvss-vectors.md`, `reachability-analysis.md` (PR 1) and `maestro-agentic-patterns-shared.md` (PR 2) (NFR-5).
- PR 2's branch is retargeted to `main` before PR 1's branch is deleted (memory: stacked PRs).
- Release-please verification after each merge; #397 ticks; the #364, #424 and #477 comments; the I-3 follow-up issue.
- The documentation amendments: ADR-050 D6 gains the reassess watch mode, D3 the new `risk-score` and `threats-md` pinned inputs, the closed-vocabulary note widens (P-1, including D9's cause words), and SV-2b names the six joiner-written surfaces, adding the cells of Section 4c rows for code-decided resolutions, and closes the list at six (PL-2; PM ruling at the plan review). F-374's `module-signatures.md` gains `route_scorer_units(..., rescore=...)`, `BaselineRow.persisted_flags`, the optional `advisories` key and the new count keys.
- The plan review's LOW items (L-1 to L-11) as tasks where they aren't already part of a contract section.

## Complexity Tracking

No constitution violation needs justifying. One design choice adds surface: the new module `tachi_maestro_rules.py`. FR-19 requires one module that the tests import, and the existing alternative was a test-only copy, which this plan deletes.
