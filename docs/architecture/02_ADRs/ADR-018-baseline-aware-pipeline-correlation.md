# ADR-018: Baseline-Aware Pipeline with Deterministic Fingerprint Correlation

**Status**: Accepted
**Date**: 2026-04-01
**Deciders**: Architect
**Feature**: 074 (Baseline-Aware Pipeline)

> **Note (2026-11-22, Feature 374)**: [ADR-050](ADR-050-large-architecture-output-authority.md) refines the fingerprint correlation and the delta classes. The four-phase architecture stands.
>
> - **The secondary key becomes local to correlation (ADR-050 D7), at PR 2.** Phase 3 keeps the key's formula and inputs, computed from `threats.md`, and `baseline-correlation.md` renames it the "location key". It's never written to SARIF, and no stage reads a baseline SARIF's hashes. `threats.sarif`'s `primaryLocationLineHash` becomes ADR-050 D7's per-finding hash. The primary key, `findingId/v1`, stands.
> - **The delta classes (ADR-050 D9 and D10), at PR 1, in the scorer and controls stages.**
>   - UNCHANGED: "inherit all scores and control status" becomes the rule that inputs and control judgment are inherited, derived fields are recomputed, and each change is flagged.
>   - NEW: the ±1.0 bound is the finding's own category's, since every prefix now has a category, and it is stored as `score_bounds`. Superseded 2026-12-22, in the next note.
>   - UPDATED: still re-scored fresh, keeping its owner and any override.
>   - RESOLVED: the last-known values move verbatim to a new `## 2a. Resolved Findings` table, flagged `resolved` and never recomputed, and no SARIF file carries them.

> **Note (2026-12-22, Feature 488, PR 1). Accepted; merged as `dd9b0df4` (#489).** The ±1.0 bound on a NEW finding's CVSS score becomes a flag. The four phases and the correlation stand.
>
> - **NEW:** the finding is scored fresh, and its CVSS score is its vector's, never clamped. When the CVSS base score, before the asset modifier, is more than 1.0 from the default of the finding's category, the finding is flagged `divergent:cvss_base:category-default`. The flag means "look at this". It isn't an error, and it doesn't change the run's status. UPDATED findings, also scored fresh, get the same flag.
> - **UNCHANGED:** a score that an earlier release clamped is corrected once to its vector's score, flagged `corrected:cvss_base:bound-removed`, and the finding stays UNCHANGED. A carried finding never gets the category-default flag.
> - **Why:** the clamp hid the vector's own score, so a reader couldn't tell a bounded score from an assessed one.
> - **The rules:** [ADR-050](ADR-050-large-architecture-output-authority.md) D2, D9 and D10, and [`pr1-scoring.md`](../../../specs/488-scoring-delta-rules/contracts/pr1-scoring.md) §1.

> **Note (2026-12-23, Feature 488, PR 2). Accepted; merged as `b9769ec5` (#500).** One rule now says when a carried finding is UPDATED, and code applies it. The four phases stand, and a separate re-assessment pass runs between Phase 2 and Phase 3.
>
> - **The rule** is stated once, in `baseline-correlation.md` ("The delta rule"). This ADR and `orchestrator.md` point to it and keep no second statement. The words "changed description or context" no longer decide a status.
> - **Who decides.** The model no longer judges in Phase 1 whether a carried finding still applies. Shipped code compares the two runs and picks the findings whose component changed. A typed threat agent re-assesses each one, and `tachi-stage.py reassess-check` records one outcome for every open baseline finding. When the architecture file is unchanged, no finding is re-assessed.
> - **UNCHANGED** covers a renamed component's findings when the agent judges them unchanged. They take the new name.
> - **RESOLVED** has three causes, and each is listed with its reason: an agent's verdict, a component that the architecture file no longer names, or an `AGP-` finding whose pattern's conditions no longer hold.
> - **A finding that couldn't be re-assessed** keeps UNCHANGED. The run counts it in a warning and lists it in Section 8.
> - **Isolation (Phase 2) is stronger.** Carried text is written to disk only after Phase 2's records are complete. A Phase 2 finding never changes a carried finding's status.
> - **The rules:** [ADR-050](ADR-050-large-architecture-output-authority.md) D1, D3, D4 and D6, and [`pr2-detection.md`](../../../specs/488-scoring-delta-rules/contracts/pr2-detection.md) §5 and §7a.

> **Note (2026-12-27, Feature 502). Accepted; merged as `a910ef60` (#512) and released in v4.48.10.** Phase 3's match and its tie-breaking are withdrawn for new findings. The four phases stand, and so does the re-assessment pass.
>
> - **What goes.** Phase 3 no longer matches a Phase 2 finding against a carried one, by the location key or by similarity, and no longer merges one finding into another. The tie-breaking goes with the match. Each finding of a `complete` record is a row of its own. In a baseline run it is NEW, with the next ID above the baseline's high-water mark for its prefix. `tachi-stage.py baseline-index` no longer prints the location key, and nothing else computes it. The hash in `threats.sarif` is another value, and it doesn't change.
> - **What stands.** The primary key, `findingId/v1`, stays the identity of a carried finding and of its alert. A carried finding's status is still decided by the re-assessment pass and the delta rule in `baseline-correlation.md`, never by a Phase 2 finding.
> - **NEW** now reads: "Findings discovered in this run. Some may repeat findings carried from the baseline".
> - **Enforced in code.** `tachi-stage.py plan --stage threats-md` checks the ID map against four rules before any part is written: every entry is a plain ID, one list per `complete` record of its `count`, no carried ID, and the open set is exactly the map's IDs, the carried findings that stay open and the planned `AGP-` findings. A map that breaks one is refused with exit 3 and repaired. `check-threat-model.py` applies the same rules after the join and fails the run (exit 4).
> - **Why:** the written matching rule compared a counter that restarts in every run, so it filed new findings under carried IDs and dropped their text, and the report didn't say so.
> - **The cost:** a baseline run lists more NEW findings, and some repeat carried ones. Nothing detects the repeats yet (ADR-050, Known limitations). Superseded 2026-12-28, in the next note.
> - **The rules:** [ADR-050](ADR-050-large-architecture-output-authority.md) D4, D6, D7, D11 and D12, and [`idmap-check.md`](../../../specs/502-baseline-match-by-code/contracts/idmap-check.md) §2 to §5.

> **Note (2026-12-28, Feature 511). Accepted; merged as `80d55d7d` (#513) and released in v4.48.10.** The report now links a NEW finding to the carried finding that it may repeat. The four phases, the delta classes and Feature 502's withdrawal of the match all stand.
>
> - **A link isn't a correlation.** It is an agent's suggestion, made after the four phases, once `threats.md` is joined. It matches, merges and removes nothing: a linked finding stays NEW, with its own ID, scores and alert. So correlation stays deterministic.
> - **Who decides.** Shipped code groups the findings by component and category table, and a typed agent names at most one carried finding for each NEW one. Code then checks every link, and only one that passes is shown, in Section 8 of `threats.md`, in the threat report and in `threats.sarif`'s property `may-repeat`.
> - **What it doesn't do.** A link can be missing, wrong, or point at a partial overlap, so read both findings. If the step fails, the run goes on without links and says so.
> - **The rules:** [ADR-050](ADR-050-large-architecture-output-authority.md) D1, D4, D6, D8 and D12, and [`links.md`](../../../specs/511-link-repeated-findings/contracts/links.md) §5 to §9.

---

## Context

All three tachi pipeline steps (`/threat-model`, `/risk-score`, `/compensating-controls`) were stateless -- each run generated findings from scratch with zero awareness of previous runs. On an unchanged codebase (second-brain-mcp, March 25 vs March 31), this produced a 23% finding count drift, 0.2-0.6 score drift per finding, complete ID remapping, and 9 phantom "new" findings. This made remediation tracking, stakeholder reporting, and compliance verification unreliable.

Key constraints:
- Baseline correlation must be deterministic -- the same inputs must produce the same delta classifications across runs.
- First-run behavior (no baseline) must be identical to the existing stateless pipeline. No breaking changes.
- The correlation algorithm must be embeddable in agent prompt instructions with no runtime dependencies (no Python scripts, no databases).
- Fresh discovery must not be anchored by baseline findings -- new threats should be discovered independently.
- All changes must be additive to existing schemas, templates, and SARIF output.

---

## Decision

We will implement an **Enhanced Hybrid 4-phase baseline-aware pipeline** that combines carry-forward stability with fresh discovery quality, using SARIF `partialFingerprints` as the primary correlation mechanism.

**4-Phase Architecture**:

1. **Carry-Forward (Phase 1)**: Load previous `threats.md` as baseline, extract finding registry with fingerprints. (Amended 2026-12-23, Feature 488: the status of each finding is decided after Phase 2, by the delta rule; originally "verify each finding against current architecture, classify as UNCHANGED/UPDATED/RESOLVED" here.)

2. **Isolated Discovery (Phase 2)**: Spawn a fresh discovery context with architecture input and a coverage summary only (component names + covered categories). Discovery agents receive NO full finding text from the baseline, preventing anchoring bias.

3. **Merge + Dedup (Phase 3)**: Match Phase 2 findings against baseline by (component, threat_category, `primaryLocationLineHash`). Duplicates discarded with baseline version winning. New findings assigned sequential IDs continuing from highest existing per category. (Amended 2026-12-27, Accepted (Feature 502): the match and the discard are withdrawn. Every Phase 2 finding of a `complete` record is NEW, with the next ID above the baseline's high-water mark for its prefix, and nothing is merged.)

4. **Coverage Gate (Phase 4)**: Load `schemas/coverage-checklists.yaml`, check merged findings against required threat categories per component type (6 types including 2 AI subtypes). Flag gaps, trigger single-pass targeted re-analysis for missing categories.

**Fingerprint Correlation**:
- Primary key: `findingId/v1` (the finding ID itself, e.g., "S-3")
- Secondary key: `primaryLocationLineHash` (SHA-256 of `ruleId|component_name`, truncated to 16 hex characters)
- Deterministic tie-breaking: exact hash match > same component name > description similarity
- (Amended 2026-12-27, Accepted (Feature 502): the secondary key and the tie-breaking are withdrawn with Phase 3's match. The primary key stands.)

**Delta Classification**:
- `NEW`: Findings discovered in this run. Some may repeat findings carried from the baseline (amended 2026-12-27, Accepted (Feature 502); originally "No baseline match"). Score fresh. A CVSS base score more than 1.0 from the category default is flagged, not clamped (amended 2026-12-22, Feature 488; originally "bounded within +/-1.0 of category defaults").
- `UNCHANGED`: Carried, and the delta rule doesn't make it UPDATED. Inherit all scores and control status (amended 2026-12-23, Feature 488; originally "Baseline match with same assessment").
- `UPDATED`: As the delta rule in `baseline-correlation.md` says. Re-score fresh (amended 2026-12-23, Feature 488; originally "Baseline match with changed description or context").
- `RESOLVED`: A carried finding that ended, for one of the three causes in the 2026-12-23 note. Retain last-known scores for audit (originally "Baseline finding with no current match").

---

## Rationale

**Reasons**:
1. **Deterministic by design**: Fingerprint-based correlation using SHA-256 hashing produces identical matches for identical inputs. No LLM judgment in the matching step -- only in the verification step, where agents assess whether a finding still applies (Phase 1 originally; the re-assessment pass after Phase 2 since the 2026-12-23 amendment).
2. **Anchoring bias prevention**: Phase 2 (Isolated Discovery) receives only a coverage summary, not full baseline findings. This ensures new threats are discovered based on the architecture, not influenced by what the baseline already found.
3. **Backward compatible**: When no baseline exists, the pipeline falls through to stateless mode (Phase 2 only), producing identical results to the pre-Feature-074 behavior. All schema and template changes are additive.
4. **Incremental efficiency**: UNCHANGED findings skip scoring and control re-scanning entirely. Only NEW and UPDATED findings trigger fresh analysis, reducing pipeline overhead for stable architectures.
5. **Coverage assurance**: The coverage gate catches blind spots caused by LLM non-determinism -- even if an agent fails to produce a finding for a required category, the gap is detected and targeted re-analysis is triggered.

---

## Alternatives Considered

### Alternative 1: Full Re-Run with Post-Hoc Diff

Run the pipeline fresh every time, then diff the results against the previous run to compute deltas.

**Pros**:
- Simplest implementation (no pipeline modification needed)
- Every finding is freshly scored (no inheritance questions)

**Cons**:
- 23% drift on unchanged codebases means phantom NEW/RESOLVED findings on every run
- No stable IDs -- finding IDs are reassigned each run, breaking remediation tracking
- Score drift makes compliance reporting unreliable (same finding, different scores)
- Full pipeline cost on every run (no incremental optimization)

**Why Not Chosen**: The core problem IS the drift from full re-runs. Post-hoc diffing cannot eliminate the variance inherent in LLM-based analysis; it can only report it.

### Alternative 2: Database-Backed Finding Registry

Store findings in a persistent database (SQLite or similar), correlate by database primary key.

**Pros**:
- Strong correlation guarantees via database-managed identifiers
- Efficient querying for historical trends
- Standard tooling for data management

**Cons**:
- Violates the file-based, local-first constraint (constitutional requirement)
- Introduces a runtime dependency (database engine)
- Cannot be embedded in agent prompt instructions
- Adds deployment complexity for adopters (database setup, migration management)

**Why Not Chosen**: tachi is a methodology template with no application code. All state must be representable in markdown, YAML, and SARIF files on the local filesystem.

### Alternative 3: Carry-Forward Only (No Fresh Discovery)

Load the baseline and only update existing findings. Skip independent discovery entirely.

**Pros**:
- Maximum stability (zero drift by definition)
- Simple implementation (one phase, no merge logic)

**Cons**:
- New threats introduced by architecture changes would never be discovered
- Coverage gaps from LLM non-determinism in the original run would persist forever
- Stale findings accumulate with no mechanism to discover new attack vectors
- Fundamentally undermines the purpose of threat modeling (finding NEW threats)

**Why Not Chosen**: A threat model that never discovers new threats is not a threat model. Fresh discovery is essential; the challenge is combining it with stability.

---

## Consequences

### Positive
- Zero drift on unchanged codebases (UNCHANGED findings inherit stable IDs and scores)
- Fix tracking works (RESOLVED findings retain stable IDs for audit trail)
- Coverage gate catches blind spots that LLM non-determinism would otherwise create
- Incremental efficiency for stable architectures (skip scoring and control scanning for UNCHANGED findings)
- All existing pipeline behavior preserved (stateless mode when no baseline)

### Negative
- Pipeline complexity increased (4 phases vs 1 phase in stateless mode)
- Coverage gate requires maintaining `schemas/coverage-checklists.yaml` configuration
- Baseline file must be parseable -- corrupted baselines trigger graceful degradation to stateless mode
- Sequential ID assignment creates ordering dependency (highest existing ID per category must be tracked)

### Mitigation
- Graceful degradation: unparseable baselines fall back to stateless mode with a warning
- Coverage checklist is static configuration with sensible defaults for all standard DFD types
- Sequential ID algorithm is deterministic and documented in `baseline-correlation.md` reference
- 4-phase pipeline only activates when a baseline is detected; first-run overhead is zero

---

## Related Decisions

- ADR-003: STRIDE-per-Element Dispatch (dispatch mechanism producing findings that are correlated)
- ADR-012: Cross-Agent Correlation Detection (intra-run correlation; ADR-018 addresses inter-run correlation)
- ADR-013: SARIF Output Format Adoption (SARIF `partialFingerprints` used as the correlation mechanism)

---

## References

- Feature 074 PRD: `docs/product/02_PRD/074-baseline-aware-pipeline-2026-03-31.md`
- Feature 074 spec: `specs/074-baseline-aware-pipeline/spec.md`
- Feature 074 plan: `specs/074-baseline-aware-pipeline/plan.md`
- Coverage checklists schema: `schemas/coverage-checklists.yaml`
- Baseline correlation reference: `.claude/skills/tachi-orchestration/references/baseline-correlation.md`
- Finding schema (v1.1 with delta fields): `schemas/finding.yaml`
