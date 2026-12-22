# Research Summary: Scoring and Delta Rules (Feature 488)

**Date**: 2026-12-21 · **Tree**: `488-scoring-delta-rules` at `300cc439` (= `main` `83b1cf2d`, v4.48.7, plus the PRD commits) · **Method**: a read-only codebase sweep, the KB, the ADRs and web research. No pytest and no extractor was run.

Line numbers are from this tree and will move. Find a passage by its text.

## Knowledge Base Findings

| Entry | Lesson that applies here |
|---|---|
| 26 (Fix 397 Patch A) | A number derived from a canonical source must be recomputed, not retyped. Self-test any calculator on the standard's published examples. When an edition or rule changes, carry-forward is a contract surface too |
| 27 (F-374 PR 1) | A batch size bounds the write, not the thinking. Claim only what the record measures, and set `CLAUDE_CODE_EFFORT_LEVEL` for any live run at a stated effort |
| 28 (F-374 delivery) | The last live run on the final build is a test, not the close-out. Price one fix wave and one re-run (the feasibility check does) |
| 22 (F-295) | Gate on the compiled artifact, never on intermediate agent output. An empty extraction is an error, never a pass |
| 23 (F-362) | When identifiers or rules change meaning, a sweep is necessary but not sufficient. Pre-pinned censuses and disposition ledgers make the migration auditable (FR-23, FR-24) |
| 15 (F-185) | Find the consequence scope at define time: render-coupled counts and data-coupled test pins |
| 1, 3 | An init-baseline target edit regenerates its mirror in the same commit. A new test file updates the workflow's `paths:` and its pytest command in the same commit |

## Codebase Analysis

All paths are relative to the repo root. The shipped version is `4.48.7` (`scripts/tachi_parts.py`, `VERSION`).

### Scoring (PR 1)

**The ±1.0 bound (FR-1, FR-2)**
- **Code that clamps:**
  - `scripts/render-risk-scores.py` `_score_fresh`: for a NEW row in a baseline run it sets `row.bounds = ts.bounds(ts.default_score(category))` and passes `score_bounds` to `rules.cvss_chain`. This is the clamp site.
  - `scripts/tachi_scoring.py` `bounds(default)`.
  - `scripts/tachi_scoring_rules.py`:
    - `CvssChain` carries `assessed` and `clamp_cause`;
    - `cvss_chain()` computes `assessed = max(lo, min(base, hi))`;
    - `_BOUNDS_BY_CATEGORY` and `_clamp()` are legacy only.
- **The bound's storage:**
  - Writer: `render-risk-scores.py` `_inputs_rows` writes `score_bounds` ("lo,hi") in §6 Scoring Inputs, only when the row has bounds.
  - Reader: `tachi_scoring_rules.py` (`_SCORE_BOUNDS`, `_INPUT_FIELDS`, `BaselineRow.score_bounds`, renderer form only).
  - Contract: `specs/374-…/contracts/module-signatures.md`, "The persisted-inputs format".
- **`check_carried_vector`** (`tachi_scoring_rules.py`):
  - With no vector it flags `unverifiable:cvss_base:no-vector`.
  - In renderer form, `_check_renderer_vector` re-runs the chain with the **stored** bounds.
  - In legacy form, `_check_legacy_vector` accepts the base score or the clamp of its own category. Step 5 gives `unchecked:cvss_base:bound-n17c` when the stored score equals another category's clamp.
- **The peer copy:** `_copy_peer` (`render-risk-scores.py`) copies the primary's `bounds`.
- **Where the bound is stated (FR-23):**
  - The risk-scoring skill:
    - `SKILL.md`, "Bounded Scoring for NEW Findings";
    - `cvss-vectors.md`, "Bounded Scoring …", with the "Category defaults with bounded ranges" table;
    - `asset-modifiers.md`, where the modifier runs after the clamp;
    - `severity-bands.md`, the peer and NEW clamp lines.
  - Agents and schema:
    - `.claude/agents/tachi/risk-scorer.md`;
    - `schemas/risk-scoring.yaml`, the `score_bounds` comments;
    - `templates/tachi/output-schemas/risk-scores.md`, Scoring Inputs and the CVSS column.
  - Architecture records:
    - `docs/architecture/01_system_design/README.md` (an init-baseline target);
    - ADR-018 (amendment note and NEW row);
    - ADR-050 (D2 table, D9, D10, step 5, the "bound stays unchecked" line and the known-limitation line).
  - The fixture generator (`tests/scripts/generate_large_arch_fixture.py`): `_CATEGORY_DEFAULT_TENTHS`, `category_bounds`, `chain_tenths` (clamps), and `legacy_check` (a second D10 copy, including `bound-n17c`).
  - The hand-kept adapter `adapters/claude-code/agents/risk-scorer.md` has no ±1.0 text. It has the default-vector table that `test_cvss_category_defaults.py` reads, its own trust normalization, and the "same underlying issue" sentence.
- **Pins that break:**
  - `test_cvss_category_defaults.py`: `test_bounded_range_table_matches_the_computed_defaults` and the `ts.bounds` cases;
  - `test_tachi_scoring_rules.py`: the `bound-n17c` cases.

**Peers (FR-3, FR-4)**
- **The router** (one partition for the planner and the renderer):
  - `tachi_scoring_rules.py` `route_scorer_units` sends **every** non-carried peer to `copy_primary`, whatever its category.
  - It is called from `tachi-stage.py` `_scorer_routing` and `render-risk-scores.py` `_route`.
- **The `divergent` check:** `peer_divergence` gives `divergent:composite_score:primary=<ID>`. `render-risk-scores.py` applies it to `carried_peers + copy_primary` in any category.
- **Groups are cross-category by construction:** in `dispatch-rules.md` CR-1 to CR-5, each rule pairs a STRIDE category with an AI category. The algorithm says "do not pair findings within the same domain", and STRIDE members are listed first, so the primary is usually STRIDE.
- **"Same underlying issue" text** (FR-4):
  - `templates/tachi/output-schemas/threats.md` ("a single underlying issue");
  - `severity-bands.md` "Correlation Group Handling", item 6;
  - the adapter's risk scorer;
  - ADR-050;
  - `examples/maestro-reference/risk-scores.md`, which waits for #364.
- **The roadmap:** `tachi-stage.py` `remediation_roadmap` lists peers under their primary (a known limit under FR-4).

**Carried findings (FR-5)**
- **`_carry`** (`render-risk-scores.py`) inherits the vector, bounds, zone and trust, then calls `check_carried_vector`.
  - In renderer form it recomputes E, S and R from the stored sub-scores and counts.
  - In legacy form R is only range-checked (`_reach_flag`).
  - It then compares the composite and the band, and calls `_govern`.
- **The `unchecked` flags from v4.48.5:**
  - `unchecked:reachability:compound-trust-label` (`_reach_flag`);
  - `unchecked:cvss_base:bound-n17c`.
  - No CHANGELOG line names them.
- **Governance** (`tachi_scoring_rules.py`): `governance_for`, `original_scoring_date`, `classify_band_change` (none, corrected, retagged-up, retagged-down) and `_from_original`.
- **The closed flag vocabulary** is held in:
  - `render-risk-scores.py` `FLAG_KINDS`;
  - `render-compensating-controls.py` `FLAG_KINDS`;
  - `tachi_parts.py` `_PR1_COUNT_KEYS`;
  - the authoritative list, `specs/374-…/contracts/module-signatures.md` ("a new string needs an amendment here");
  - test copies in `test_fixture_374.py` and `test_render_risk_scores.py`;
  - the template's Flags column.
- **The CLI summary** prints one "N findings carry integrity flags" line. There is no separate line yet (FR-2).
- **The version stamp:**
  - `tp.stamp_comment` writes `<!-- tachi-provenance: renderer=…; version=…; input-digest=… -->`, and `tp.read_stamp` reads it.
  - **No code reads a baseline's stamp version today.**
  - Frontmatter `schema_version: "1.1"`.
- **Legacy forms:**
  - `tachi_scoring_rules.py` handles `_RENDERER` and `_LEGACY` forms, the v4.48.4 rationale column and legacy vectors from the SARIF.
  - Fixtures: `large_arch/legacy-format/{main,no-baseline-date}`, `tagged/legacy-form` and `seeded-error/main`.

**Trust and reachability (FR-6 to FR-8)**
- **`_reachability`** (`render-risk-scores.py`): trust baseline → zone keywords by **raw substring** (±0.5) → clamp → barriers (−1.5, cap 3) and boundaries (−1.0, cap 3) → clamp. A missing trust level or zone gives 5.0. The constants live in `tachi_scoring.py` and are drift-tested against `reachability-analysis.md`.
- **The label resolver:**
  - `render-risk-scores.py` `_TRUST_CANONICAL`, `_TRUST_WORDS` (substring stems) and `_label_level`, which **returns None when more than one level matches**. That contradicts `trust-zones.md` 2c, "most restrictive wins", and its Step 3 default, Semi-Trusted.
  - Users: `_effective_zone` (`corrected:trust_level:trust-label`) and `_reach_flag`.
  - The adapter restates 2c. The fixture generator has its own copy (`REACH_*`, `reach_value`, the compound-label flag).
- **Barrier counts:**
  - The scorer item has `reachability.{zone, trust_level, auth_barriers, network_boundaries}` (`tachi_parts.py` `KEY_SETS`).
  - They are persisted in §6 Scoring Inputs and read back by `_COUNT_FIELDS`.
- **Data flows:**
  - `tachi_parsers.py` `parse_scope_data` reads `### Data Flows` **by header name** (Source, Destination, Data, Protocol) and Trust Zones by "Trust Level".
  - **The renderer reads no data flows today.** It uses `parse_scope_data` only for trust boundaries.

**Variance (FR-9)**
- No variance script exists.
- Today's text is a "±0.5 tolerance" reproducibility claim, in:
  - `render-risk-scores.py`, METHODOLOGY 5.6;
  - the template;
  - `output-formatting.md`;
  - the fixture generator.
- The nearest evidence is `specs/374-…/test-results/live-risk-score-default-a2.md`: "Two runs at one effort don't say how much is agent variance".

### Detection (PR 2)

**Likelihood (FR-10, FR-11)**
- **`severity-bands-shared.md`** has the 3×3 matrix and no likelihood rubric.
- **`schemas/finding.yaml`** describes `likelihood` with the OWASP factor list.
- **Inline factor lists** appear in 11 of the 14 agents. `output-integrity` and `prompt-injection` state no factors; `human-trust-exploitation` and `misinformation` state the matrix only. All 14 load `severity-bands-shared.md`. Six adapter copies repeat "OWASP factors".
- **`check-threat-model.py`:**
  - Its warning codes are `section6:mismatch`, `id:reissued`, `coverage-gap:unrecovered:<reason>` and `correlation-member-repeated`.
  - **Any warning gives status `warn` and exit 5**, and `tachi-stage.py` `close_stage` makes that `success-with-warnings`.
  - So FR-11's warning changes the run's status unless it uses its own channel.

**The delta rule (FR-12 to FR-16)**
- **Two conflicting statements:**
  - `baseline-correlation.md` (delta table): UPDATED is "changed description or context". A location-key mismatch counts as a rename, "flag for review but still correlate".
  - `orchestrator.md` Phase 1a: a component whose context (description, data flows, trust boundary) changed is UPDATED. "Component renames … are treated as UPDATED". ADR-018 agrees with this one.
- **Phase 2 blindness:** `orchestrator.md` "Baseline-Aware Discovery (Phase 2 Isolation)", the brief's `baseline_focus` (names and categories only), and ADR-018.
- **The joiner** (`join-threats-md.py`):
  - Carried cells must equal the baseline's (`_carried`, `_check_carried`).
  - An UNCHANGED row's **component** is copied from the baseline, so a renamed component can't stay UNCHANGED.
  - `maestro_layer` and `pattern` are orchestrator-authored, even on carried rows (`THREATS_MD_REFERENCE_KEYS`).
- **The architecture snapshot:**
  - `/tachi.threat-model` Step 1.4 copies the input verbatim to `{output_dir}/architecture.md`, so **every run folder holds a copy**.
  - No code reads a baseline's copy, and `BASELINE_FILE_NAMES` leaves it out.
  - The risk-score stage resolves a baseline run folder (`--baseline <run-dir>` or `threats.md`'s `baseline.source`), so it can reach that copy.
- **`inventory.json`** (`tachi.phase1-inventory/1`): components carry `name`, `dfd_type`, `maestro_layer` and `description`; flows carry `source`, `destination`, `data` and `protocol`. **Zones carry no trust level.**

**Layers and patterns (FR-17 to FR-20)**
- **Layer rules:**
  - `maestro-layers-shared.md` matches name, description and DFD type by case-insensitive **substring**, from L1 to L7, and the first match wins.
  - In `examples/mermaid-agentic-app/threats.md`, "LLM Agent Orchestrator" is L1.
- **Pattern rules** (`maestro-agentic-patterns-shared.md`):
  - R-02 has no finding-level condition, and R-04 tests only the category and the multi-agent gate.
  - `description_contains` matches substrings.
  - The gate's condition (a) counts agentic and LLM dispatch-keyword components, so MCP and tool servers count as agents (`dispatch-rules.md` keywords).
  - The worked-examples table needs correcting (FR-17).
- **The orchestrator** (Phase 3.6):
  - It generates `AGP-NN` "starting at 01", which conflicts with FR-20's high-water mark.
  - It drops a generated finding on a label match or an overlap of 80% or more, which M-2 removes.
  - It writes `maestro_layer` and `pattern` cells, Section 4b's rows and the Risk by MAESTRO Layer rows (the part key table, closed values and `sections.json`).
- **Layer readers today:**
  - `tachi_parsers.py` `parse_finding_layers`;
  - the renderer's `_identity` chain;
  - `attack-chains.py` (Section 7 or the row, then `inventory.json`);
  - `check-threat-model.py` `section_6_mismatches` and `_component_layers`;
  - `classify_maestro_coverage_state`.
  
  FR-19 needs one stored source and one reader.
- **Test copies of the rules:**
  - `tests/scripts/test_pattern_synthesis.py` is a reference implementation.
  - `fixtures/pattern_synthesis/rules.yaml` mirrors the rules.
  - `arch_mermaid_agentic_app.yaml` uses **invented components**, unlike the real example (FR-17).

### Shared support

- **`tachi_parts.py`:** `FLAG_FIELDS`, the count keys, `STAGE_REFERENCES` (the risk-score references are part_contract, trust_zones, cvss_vectors, scoring_dimensions and reachability_analysis), `REPORT_REFERENCES`, `KEY_SETS`, and the threats-md section and reference forms.
- **`tachi-stage.py`:** the scorer routing, the roadmap, `close_stage`, `baseline_index` and parser registration.
- **The fixture** (`generate_large_arch_fixture.py`):
  - its own reachability and bound scoring;
  - its parts list (canary, baseline, legacy-format, tagged, seeded-error, …);
  - the base-set digest, pinned in `test_fixture_374.py`.
  
  New variants go beside the pinned set.
- **Contract tests:** `test_contract_text_374.py` checks the text in three places. `test_reference_paths.py` holds the check lines.
- **The install surface:** `INSTALL_MANIFEST.md` (15 Python files), `docs/standards/CLAUDE_PERMISSIONS.md` (itself a pytest path input), and `.github/workflows/tachi-pytest.yml`.
  - That workflow's `paths:` and run list change in the same commit.
  - Scoring modules already gated: `test_cvss_category_defaults` and `test_baseline_owasp_rekey`.
  - Not in its run list: `test_render_risk_scores.py`, `test_tachi_scoring_rules.py`, `test_fixture_374.py`, `test_contract_text_374.py`, `test_reference_paths.py` and the pattern tests. They run in other workflows or in the F-374 module set; the plan confirms which.

## Architecture Constraints

- **ADR-018** (baseline correlation): states the ±1.0 bound and the delta classes. It gets amendments for the bound (PR 1) and the delta rule (PR 2).
- **ADR-050** (output authority):
  - D2: the bound's owner. D9: inherited inputs ("inherited verbatim" is why carried scores are stable today). D10: fresh and legacy checks.
  - The closed flag vocabulary.
  - SV-2b is carved: "code composes no findings table". The PM's scope ruling amends it for layer cells, pattern cells, Section 4b and the Risk by MAESTRO Layer table only.
- **ADR-020** (layers) and **ADR-026** (patterns): amended in PR 2.
- **ADR-012** (correlation) and **ADR-047** (MAESTRO coverage authority): checked, and expected unchanged.
- **The constitution:**
  - VI: at least 80% coverage on new code, and new modules join the gated list.
  - VII: a live run on each PR's release candidate.
- **Runtime and process:** stdlib only on Python 3.9+. The reference check lines (`test_reference_paths.py`). The init-baseline mirror for `docs/architecture/01_system_design/README.md` and `docs/INSTITUTIONAL_KNOWLEDGE.md`.

## Industry Research

Sources were accessed on 2026-12-21. Quotes came through a summarizing fetch, so check the wording before quoting.

- **CVSS 3.1 (FIRST):**
  - The base score is a function of the vector. Use the Appendix A Roundup.
  - Publishers give "both the score and the scoring vector so others can understand how the score was derived".
  - Context goes through the Environmental (Modified) metrics, never by editing the number.
  - No primary source says "never clamp", or gives a convention for flagging a score far from a typical value.
  - *Inference:* keep the computed score, and put an "atypical for this category" flag in its own field. This supports D-2.
  - https://www.first.org/cvss/v3-1/specification-document, https://www.first.org/cvss/v3-1/user-guide
- **Likelihood (OWASP Risk Rating Methodology):**
  - It has 8 factors: the threat agent's skill, motive, opportunity and size, and the vulnerability's ease of discovery, ease of exploit, awareness and intrusion detection.
  - Opportunity maps to attacker access (full access 0 … none required 9). Awareness and ease of exploit map to known techniques.
  - The bands are half-open: LOW < 3, MEDIUM 3 to < 6, HIGH ≥ 6.
  - Tie-break: "use the worst-case threat agent".
  - These are the basis for FR-10's rubric (access, preconditions, known techniques, tie-break).
  - https://community.owasp.org/OWASP_Risk_Rating_Methodology
- **Exposure:** CVSS AV measures the protocol binding, not hops from untrusted input. OWASP attack-surface analysis is organized around entry points and the data that crosses them. No primary source states FR-7's rule, so present it as tachi's rule and don't attribute it to OWASP or FIRST.
- **Delta and identity:**
  - SARIF 2.1.0 `baselineState` is new, unchanged, updated or absent. Updated means "in both, with a significant change".
  - GitHub uses `partialFingerprints` to recognize the same result.
  - Secondary sources (not GitHub's docs) say that an alert closes when a later analysis of the same category no longer contains its result.
  - SonarQube and DefectDojo match by rule plus hash, and auto-close unmatched results.
  - *Inference:* decide "updated" on a named list of structured fields, never on prose. This supports FR-12's field list.
  - https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/sarif-v2.1.0-errata01-os-complete.html, https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support
- **Run-to-run variance:**
  - No published test-retest figure for LLM-generated CVSS was found, so FR-9's measurement is new and cites none.
  - NIST AI 800-2 and 800-3 (drafts) recommend defining the analysis in advance and reporting sources of variation separately.
  - Proposed format: per-finding minimum and maximum, the count of band changes, N runs, the exact model ID, the effort, the date and the input digest.
  - https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.800-2.ipd.pdf

## Recommendations for Spec

1. **The rules whose places conflict today:**
   - FR-1: three code places, plus the fixture generator.
   - FR-3: the router, which serves the planner and the renderer.
   - FR-6: `_label_level` against `trust-zones.md`.
   - FR-12: `orchestrator.md` against `baseline-correlation.md`.
   - FR-20: `AGP-01` against the high-water mark.
   
   The spec names the winning statement, and FR-23's sweep removes the other.
2. **PR 1 can tell whether the architecture changed.** Every run folder has `architecture.md`, and the risk-score stage resolves the baseline folder. A shared helper that compares the two copies and reports which known components the changed lines name serves FR-5 in PR 1 and FR-13 in PR 2. A missing copy means "can't tell", which counts as unchanged.
3. **"Written before this rule":** decide it from the baseline's provenance stamp (`read_stamp`). A missing or malformed stamp counts as before.
4. **Borrowed scores:** identify them by equal values only in baselines written before PR 1. From PR 1 on, the flag is written and read back, so an independent peer with equal values is never flagged.
5. **FR-11's message needs its own channel.** Any warning from `check-threat-model.py` today makes the run `success-with-warnings`.
6. **The inventory has no trust level per zone.** FR-13's trust-level comparison needs a source before Phase 2 (a plan input).
7. **FR-9:** use the variance format above, and attribute FR-7's rule to tachi, not to a standard.

## Plan-stage decisions (Phase 0)

The plan resolves the spec's plan inputs P-1 to P-16 as Decision / Rationale / Alternatives in [plan.md](plan.md), "Phase 0: Plan-stage decisions". It also records three corrections to the spec's wording, PL-1 to PL-3. Two plan-stage facts came from reading the code:
- **The stamp can't serve as the rules marker.** The stamp's version is the package version, which stays at the last release on the feature branch, so PL-1 uses a separate rules marker.
- **An UPDATED finding keeps its owner and overrides** (`governance_for`), so P-11's cost is the clock restart on a band change only (PL-3).
