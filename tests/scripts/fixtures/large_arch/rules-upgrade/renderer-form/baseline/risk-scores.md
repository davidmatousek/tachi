---
schema_version: "1.1"
date: "2026-11-09"
source_file: "baseline/threats.md"
classification: "confidential"
scoring_weights:
  cvss_base: 0.35
  exploitability: 0.30
  scalability: 0.15
  reachability: 0.20
baseline:
  source: null
  inherited_count: null
  fresh_count: null
---

# Risk Scores Report

## 1. Executive Summary

2 open findings were scored on 2026-11-09: 0 Critical, 0 High, 2 Medium and 0 Low.

**Highest-Risk Component**: intake-agent — 1 finding(s), max composite 5.6

**Resolved findings** (Section 2a, outside the distribution below): 0

| Metric | Value |
|--------|-------|
| Scoring date | 2026-11-09 |
| Source file | `baseline/threats.md` |
| Schema version | 1.1 |

**Severity Distribution:**

| Severity | Count | Percentage |
|----------|-------|------------|
| Critical | 0 | 0% |
| High | 0 | 0% |
| Medium | 2 | 100% |
| Low | 0 | 0% |
| **Total** | **2** | **100%** |

> Trust zone data was available for every component, so no reachability value was defaulted.

---

## 2. Scored Threat Table

Findings sorted by Composite score descending (highest risk first), and by finding ID within equal scores. Boundary values map to the higher severity band (e.g., 7.0 = High, 9.0 = Critical).

| ID | Source | Component | Threat | CVSS | Exploit. | Scale. | Reach. | Composite | Severity | SLA | Disposition | Flags |
|----|--------|-----------|--------|------|----------|--------|--------|-----------|----------|-----|-------------|-------|
| T-1 | fresh | intake-agent | Replay of an earlier valid update to free-text shipment... | 7.1 | 7.5 | 4.3 | 1.0 | 5.6 | Medium | 30d | Review | — |
| T-3 | fresh | tool-server-1 | An update to tool-server-1 is pulled without provenance... | 8.1 | 3.0 | 3.5 | 2.5 | 4.8 | Medium | 30d | Review | — |

> **Correlated findings**: For correlation groups (Section 4a of the source threat model), the primary finding is scored independently. A NEW or UPDATED peer takes its primary's assessment, and is scored with its own asset tags, only when both are in the same scoring category and the scorer assessed the primary in this run. Every other NEW or UPDATED peer is scored on its own. An UNCHANGED peer keeps its own score, and is flagged `divergent` when it is in its primary's category and that score differs from its primary's.

---

## 3. Dimensional Breakdown

Per-finding detail showing the full scoring rationale for each dimension. One subsection per open finding, ordered by composite score descending (matching Section 2 sort order).

### T-1 — intake-agent

**Threat**: Replay of an earlier valid update to free-text shipment requests reaches intake-agent because updates carry no nonce or expiry, restoring a state the owner already corrected. The weakness sits at layer Agent Framework of the stack, so every workflow that depends on free-text shipment requests inherits the exposure. Altered data is then treated as authoritative by every consumer, so the damage spreads before anyone compares it with the source. Rated MEDIUM likelihood because the path needs a foothold on a neighbouring service or a prepared request, and HIGH impact because the affected data or action is central to shipment handling and hard to reverse.

**Category**: tampering | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: High | **Composite**: 5.6 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 7.5 | 0.30 | 2.25 |
| Scalability | 4.3 | 0.15 | 0.65 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.6** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:H/PR:L/UI:N/S:C/C:H/I:N/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | High | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | Low | — |

The vector follows the category default with a network attack path and the stated privileges.

#### Exploitability

**Score**: 7.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 8 | — |
| Attack Complexity | 8 | — |
| Tooling Availability | 7 | — |
| Skill Level | 7 | — |

The sub-scores reflect documented techniques and common tooling for this kind of weakness.

#### Scalability

**Score**: 4.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 5 | — |
| Target Scope | 4 | — |
| Resource Requirements | 4 | — |
| Detection Difficulty | 4 | — |

The weakness can be scripted and repeated across instances with modest resources.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Agent Runtime Zone (Trusted)

The component sits in a trusted zone with no extra barriers recorded.

---

### T-3 — tool-server-1

**Threat**: An update to tool-server-1 is pulled without provenance checks, so a poisoned package can alter how tool call arguments and results are handled at run time. tool-server-1 runs in the Agent Runtime Zone and exchanges tool call arguments and results with worker-2 over HTTPS (TLS 1.3), so anything able to reach worker-2 can also reach this weakness. Altered data is then treated as authoritative by every consumer, so the damage spreads before anyone compares it with the source. Rated MEDIUM likelihood because the path needs a foothold on a neighbouring service or a prepared request, and MEDIUM impact because the effect is bounded to one workflow or one tenant and can be corrected with effort.

**Category**: tampering | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Medium | **Composite**: 4.8 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 8.1 | 0.35 | 2.84 |
| Exploitability | 3.0 | 0.30 | 0.90 |
| Scalability | 3.5 | 0.15 | 0.53 |
| Reachability | 2.5 | 0.20 | 0.50 |
| **Composite** | | | **4.8** |

#### CVSS 3.1 Base

**Score**: 8.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:L/I:H/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | Low | — |
| Integrity (I) | High | — |
| Availability (A) | None | — |

The vector follows the category default with a network attack path and the stated privileges.

#### Exploitability

**Score**: 3.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 3 | — |
| Attack Complexity | 3 | — |
| Tooling Availability | 3 | — |
| Skill Level | 3 | — |

The sub-scores reflect documented techniques and common tooling for this kind of weakness.

#### Scalability

**Score**: 3.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 4 | — |
| Target Scope | 4 | — |
| Resource Requirements | 3 | — |
| Detection Difficulty | 3 | — |

The weakness can be scripted and repeated across instances with modest resources.

#### Reachability

**Score**: 2.5 | **Trust Zone**: Agent Runtime Zone (Trusted)

The component sits in a trusted zone with no extra barriers recorded.

---

## 4. Governance Fields

Remediation tracking metadata for each scored finding. Default values are severity-driven and intended for manual override by security managers during risk review.

| ID | Severity | Owner | SLA | Disposition | Review Date |
|----|----------|-------|-----|-------------|-------------|
| T-1 | Medium | Unassigned | 30d | Review | 2026-12-09 |
| T-3 | Medium | Unassigned | 30d | Review | 2026-12-09 |

---

## 5. Scoring Methodology

This section documents the quantitative scoring model used to produce the risk scores in this report. All scores are derived from the threat findings identified during threat modeling and are intended to replace qualitative risk ratings with data-backed, reproducible numeric assessments.

### 5.1 Scoring Dimensions

Each threat finding is assessed across four independent dimensions, each producing a score on a 0.0 to 10.0 scale.

| Dimension | Weight | What It Measures |
|-----------|--------|------------------|
| **CVSS Base** | 35% | Intrinsic severity of the vulnerability using CVSS 3.1 base metrics: attack vector, attack complexity, privileges required, user interaction, scope, and confidentiality/integrity/availability impact. Each finding includes the full CVSS vector string for auditability. |
| **Exploitability** | 30% | Practical likelihood of exploitation based on known attack techniques, tooling availability, required skill level, and attack complexity. Higher scores indicate threats with well-documented exploit paths and readily available tooling. |
| **Scalability** | 15% | Potential for automated, large-scale exploitation based on scriptability, breadth of target scope, resource requirements for the attacker, and difficulty of detection. Higher scores indicate threats that can be weaponized across many targets with minimal effort. |
| **Reachability** | 20% | Exposure of the targeted component within the system's trust boundary architecture. Derived from trust zone data in the threat model and supplemented by architecture documentation when available. Higher scores indicate components directly exposed to untrusted networks. |

### 5.2 Default Weights and Rationale

The default weight allocation reflects the following priorities:

- **CVSS Base (35%)** receives the highest weight because intrinsic vulnerability severity is the strongest predictor of potential damage. CVSS 3.1 is an industry-standard metric with well-understood interpretation.
- **Exploitability (30%)** is weighted second because a severe vulnerability that is difficult to exploit in practice poses less immediate risk than one with known, tooled attack paths.
- **Reachability (20%)** accounts for architectural context. A critical vulnerability behind multiple trust boundaries and authentication layers presents less operational risk than the same vulnerability on an internet-facing endpoint.
- **Scalability (15%)** receives the lowest weight because while automation potential increases aggregate risk, it is less deterministic than the other dimensions and often correlates with exploitability.

These weights are fixed for this scoring run and are recorded in the report frontmatter for reproducibility.

### 5.3 Composite Score Formula

The composite risk score for each finding is calculated as a weighted sum of the four dimension scores:

```
Composite = (0.35 x CVSS Base) + (0.30 x Exploitability) + (0.15 x Scalability) + (0.20 x Reachability)
```

The sum runs over the stored one-decimal values and is rounded half up to one decimal (a composite of 4.55 is 4.6). The composite score is bounded to the 0.0-10.0 range. Because each dimension is independently scored on a 0.0-10.0 scale and the weights sum to 1.0, the composite inherently falls within this range.

### 5.4 Severity Band Mapping

Composite scores are mapped to severity bands that drive default governance actions:

| Severity | Composite Score Range | Default SLA | Default Disposition |
|----------|-----------------------|-------------|---------------------|
| **Critical** | 9.0 -- 10.0 | 24 hours | Mitigate |
| **High** | 7.0 -- 8.9 | 7 days | Mitigate |
| **Medium** | 4.0 -- 6.9 | 30 days | Review |
| **Low** | 0.0 -- 3.9 | 90 days | Review |

Boundary values map to the higher band (e.g., a composite score of exactly 7.0 maps to High, not Medium). These bands are aligned with the severity classifications defined in `schemas/output.yaml` to maintain backward compatibility with existing tachi threat model output.

### 5.5 Data Sources

Scoring draws on the following inputs:

- **Threat findings**: Parsed from `threats.md` (markdown table format) or `threats.sarif` (SARIF 2.1.0 JSON). All original threat metadata (ID, component, category, description, likelihood, impact) is preserved through the scoring pipeline.
- **Trust zone data**: Extracted from `threats.md` Section 2 (trust zone table) as the primary source for reachability scoring. Components in Untrusted/External zones score 8.0-10.0 reachability; Semi-Trusted/Application zones score 4.0-7.0; Trusted/Internal zones score 1.0-4.0. A `Trusted` component that receives data from an Untrusted source in the Section 1 Data Flows is scored as `Semi-Trusted`.
- **Architecture documentation**: When `architecture.md` is available, it provides supplementary context such as authentication barriers and network exposure details that refine the baseline reachability score derived from trust zones.
- **Category default vectors**: CVSS 3.1 baseline vectors are defined per STRIDE threat category in `schemas/risk-scoring.yaml`. This includes tachi-specific defaults for AI threat categories (agentic and LLM) that lack standard CVSS mappings. Per-threat analysis may refine these baselines based on the specific threat description.
- **The baseline**: When a baseline `risk-scores.md` is available, a carried finding's inputs (its vector, sub-scores, reachability inputs and human governance fields) come from it, and Section 6 records which baseline was used.

When trust zone data is unavailable (no Section 2 in `threats.md` and no `architecture.md`), a default reachability score of 5.0 is applied with a warning in the output.

### 5.6 Reproducibility

The scorer's assessments (the CVSS vector, the eight sub-scores and the reachability inputs) are produced by an LLM, and can differ between runs on the same threat model. The range observed across repeated scorings of public inputs is published at https://github.com/davidmatousek/tachi/blob/main/docs/guides/RISK_SCORE_VARIANCE.md. It is the observed range on those inputs, not a guarantee, and it covers scoring only, not the variation of the threat model itself.

Everything the renderer computes from those assessments is deterministic: the averages, the CVSS base score, the composite, the severity band, the SLA and the review date. The renderer uses exact decimal arithmetic and takes the date as an input, so the same parts and the same date give the same file, byte for byte. The composite formula, weights, and severity band mappings carry no tolerance.

---

## 6. Score Integrity

What the renderer checked, corrected or could not check, and the inputs it scored from. A first run with no baseline has nothing to correct, so its Score Flags table holds no `corrected` baseline value.

### Integrity Summary

| Kind | Cause | Count |
|------|-------|-------|

**Normalized (rounding only)**: 0

**Baseline source**: none

**Tag source**: block

### Score Flags

| ID | Flag | Field | Stored | Rendered | Cause |
|----|------|-------|--------|----------|-------|

### Input Issues

None.

### Scoring Inputs

| ID | Field | Value |
|----|-------|-------|
| T-1 | cvss_vector | CVSS:3.1/AV:N/AC:H/PR:L/UI:N/S:C/C:H/I:N/A:L |
| T-1 | exploitability.known_techniques | 8 |
| T-1 | exploitability.attack_complexity | 8 |
| T-1 | exploitability.tooling_availability | 7 |
| T-1 | exploitability.skill_level | 7 |
| T-1 | scalability.scriptability | 5 |
| T-1 | scalability.target_scope | 4 |
| T-1 | scalability.resource_requirements | 4 |
| T-1 | scalability.detection_difficulty | 4 |
| T-1 | reachability.zone | Agent Runtime Zone |
| T-1 | reachability.trust_level | Trusted |
| T-1 | reachability.auth_barriers | 1 |
| T-1 | reachability.network_boundaries | 0 |
| T-1 | rationale.cvss | The vector follows the category default with a network attack path and the stated privileges. |
| T-1 | rationale.exploitability | The sub-scores reflect documented techniques and common tooling for this kind of weakness. |
| T-1 | rationale.scalability | The weakness can be scripted and repeated across instances with modest resources. |
| T-1 | rationale.reachability | The component sits in a trusted zone with no extra barriers recorded. |
| T-1 | score_bounds | 6.1,8.1 |
| T-1 | tags |  |
| T-1 | scored_on | 2026-11-09 |
| T-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:L/I:H/A:N |
| T-3 | exploitability.known_techniques | 3 |
| T-3 | exploitability.attack_complexity | 3 |
| T-3 | exploitability.tooling_availability | 3 |
| T-3 | exploitability.skill_level | 3 |
| T-3 | scalability.scriptability | 4 |
| T-3 | scalability.target_scope | 4 |
| T-3 | scalability.resource_requirements | 3 |
| T-3 | scalability.detection_difficulty | 3 |
| T-3 | reachability.zone | Agent Runtime Zone |
| T-3 | reachability.trust_level | Trusted |
| T-3 | reachability.auth_barriers | 0 |
| T-3 | reachability.network_boundaries | 0 |
| T-3 | rationale.cvss | The vector follows the category default with a network attack path and the stated privileges. |
| T-3 | rationale.exploitability | The sub-scores reflect documented techniques and common tooling for this kind of weakness. |
| T-3 | rationale.scalability | The weakness can be scripted and repeated across instances with modest resources. |
| T-3 | rationale.reachability | The component sits in a trusted zone with no extra barriers recorded. |
| T-3 | score_bounds | 6.1,8.1 |
| T-3 | tags |  |
| T-3 | scored_on | 2026-11-09 |

<!-- tachi-provenance: renderer=render-risk-scores.py; version=4.48.7; input-digest=sha256:04153ce1af3f854dc240db027e7b9ba99ed11b316652bd0bd63feb6b790d7557 -->
