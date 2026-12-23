---
schema_version: "1.1"
date: "2026-12-01"
source_file: "run/threats.md"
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

30 open findings were scored on 2026-12-01: 0 Critical, 0 High, 30 Medium and 0 Low.

**Highest-Risk Component**: Dispatch Clerk — 2 finding(s), max composite 6.8

**Resolved findings** (Section 2a, outside the distribution below): 0

**Severity Distribution:**

| Severity | Count | Percentage |
|----------|-------|------------|
| Critical | 0 | 0% |
| High | 0 | 0% |
| Medium | 30 | 100% |
| Low | 0 | 0% |
| **Total** | **30** | **100%** |

| Metric | Value |
|--------|-------|
| Scoring date | 2026-12-01 |
| Source file | `run/threats.md` |
| Schema version | 1.1 |

---

## 2. Scored Threat Table

Findings sorted by Composite score descending (highest risk first), and by finding ID within equal scores. Boundary values map to the higher severity band (e.g., 7.0 = High, 9.0 = Critical).

| ID | Source | Component | Threat | CVSS | Exploit. | Scale. | Reach. | Composite | Severity | SLA | Disposition | Flags |
|----|--------|-----------|--------|------|----------|--------|--------|-----------|----------|-----|-------------|-------|
| S-1 | fresh | Dispatch Clerk | Spoofing threat to Dispatch Clerk, recorded as S-1. | 8.2 | 4.8 | 5.5 | 8.5 | 6.8 | Medium | 30d | Review | — |
| S-3 | fresh | Partner Gateway | Spoofing threat to Partner Gateway, recorded as S-3. | 8.2 | 6.8 | 5.3 | 4.0 | 6.5 | Medium | 30d | Review | — |
| S-2 | fresh | Intake API | Spoofing threat to Intake API, recorded as S-2. | 8.2 | 5.8 | 6.5 | 4.0 | 6.4 | Medium | 30d | Review | — |
| LLM-1 | fresh | Planning Agent | LLM threat to Planning Agent, recorded as LLM-1. | 9.3 | 6.8 | 5.3 | 1.0 | 6.3 | Medium | 30d | Review | — |
| E-2 | fresh | Report Builder | Elevation of Privilege threat to Report Builder, recorded... | 9.9 | 5.3 | 6.0 | 1.0 | 6.2 | Medium | 30d | Review | — |
| AGP-3 | fresh | Planning Agent | Agentic threat to Planning Agent, recorded as AGP-3. | 9.9 | 4.8 | 5.5 | 2.5 | 6.2 | Medium | 30d | Review | — |
| AG-1 | fresh | Planning Agent | Agentic threat to Planning Agent, recorded as AG-1. | 9.9 | 6.0 | 4.5 | 1.0 | 6.1 | Medium | 30d | Review | — |
| AGP-2 | fresh | Planning Agent | Agentic threat to Planning Agent, recorded as AGP-2. | 9.9 | 6.0 | 4.5 | 1.0 | 6.1 | Medium | 30d | Review | — |
| T-1 | fresh | Intake API | Tampering threat to Intake API, recorded as T-1. | 7.1 | 5.8 | 6.5 | 4.0 | 6.0 | Medium | 30d | Review | — |
| AG-2 | fresh | Routing Agent | Agentic threat to Routing Agent, recorded as AG-2. | 9.9 | 4.8 | 5.5 | 1.5 | 6.0 | Medium | 30d | Review | — |
| E-1 | fresh | Queue Worker | Elevation of Privilege threat to Queue Worker, recorded a... | 9.9 | 4.3 | 5.0 | 1.0 | 5.7 | Medium | 30d | Review | — |
| E-3 | fresh | Status Board | Elevation of Privilege threat to Status Board, recorded a... | 9.9 | 4.0 | 4.8 | 1.5 | 5.7 | Medium | 30d | Review | — |
| AGP-1 | fresh | Planning Agent | Agentic threat to Planning Agent, recorded as AGP-1. | 9.9 | 5.0 | 3.5 | 1.0 | 5.7 | Medium | 30d | Review | — |
| R-1 | fresh | Dispatch Clerk | Repudiation threat to Dispatch Clerk, recorded as R-1. | 4.3 | 6.0 | 4.5 | 8.0 | 5.6 | Medium | 30d | Review | — |
| I-1 | fresh | Partner Gateway | Information Disclosure threat to Partner Gateway, recorde... | 6.5 | 6.0 | 4.5 | 4.0 | 5.6 | Medium | 30d | Review | — |
| T-2 | fresh | Rule Catalog | Tampering threat to Rule Catalog, recorded as T-2. | 7.1 | 6.8 | 5.3 | 1.0 | 5.5 | Medium | 30d | Review | — |
| I-4 | fresh | Ledger Store | Information Disclosure threat to Ledger Store, recorded a... | 6.5 | 6.8 | 5.3 | 1.0 | 5.3 | Medium | 30d | Review | — |
| D-3 | fresh | Map Service | Denial of Service threat to Map Service, recorded as D-3. | 7.5 | 5.3 | 6.0 | 1.0 | 5.3 | Medium | 30d | Review | — |
| T-5 | fresh | Queue Worker | Tampering threat to Queue Worker, recorded as T-5. | 7.1 | 5.3 | 6.0 | 1.0 | 5.2 | Medium | 30d | Review | — |
| I-3 | fresh | Search Index | Information Disclosure threat to Search Index, recorded a... | 6.5 | 5.8 | 6.5 | 1.0 | 5.2 | Medium | 30d | Review | — |
| I-2 | fresh | Tile Store | Information Disclosure threat to Tile Store, recorded as ... | 6.5 | 4.8 | 5.5 | 2.5 | 5.0 | Medium | 30d | Review | — |
| D-2 | fresh | Legacy Exporter | Denial of Service threat to Legacy Exporter, recorded as ... | 7.5 | 4.3 | 5.0 | 1.0 | 4.9 | Medium | 30d | Review | — |
| D-4 | fresh | Search Index | Denial of Service threat to Search Index, recorded as D-4. | 7.5 | 4.0 | 4.8 | 1.5 | 4.8 | Medium | 30d | Review | — |
| T-4 | fresh | Cache Proxy | Tampering threat to Cache Proxy, recorded as T-4. | 7.1 | 4.3 | 5.0 | 1.0 | 4.7 | Medium | 30d | Review | — |
| T-6 | fresh | Notice Sender | Tampering threat to Notice Sender, recorded as T-6. | 7.1 | 4.0 | 4.8 | 1.5 | 4.7 | Medium | 30d | Review | — |
| D-1 | fresh | Notice Sender | Denial of Service threat to Notice Sender, recorded as D-1. | 7.5 | 3.3 | 4.0 | 2.5 | 4.7 | Medium | 30d | Review | — |
| T-3 | fresh | Report Builder | Tampering threat to Report Builder, recorded as T-3. | 7.1 | 3.3 | 4.0 | 2.5 | 4.6 | Medium | 30d | Review | — |
| I-6 | fresh | Cache Proxy | Information Disclosure threat to Cache Proxy, recorded as... | 6.5 | 4.3 | 5.0 | 1.0 | 4.5 | Medium | 30d | Review | — |
| I-5 | fresh | Chart Renderer | Information Disclosure threat to Chart Renderer, recorded... | 6.5 | 3.3 | 4.0 | 1.5 | 4.2 | Medium | 30d | Review | — |
| R-2 | fresh | Status Board | Repudiation threat to Status Board, recorded as R-2. | 4.3 | 4.8 | 5.5 | 1.5 | 4.1 | Medium | 30d | Review | — |

---

## 3. Dimensional Breakdown

Per-finding detail showing the full scoring rationale for each dimension. One subsection per open finding, ordered by composite score descending (matching Section 2 sort order).

### S-1 — Dispatch Clerk

**Threat**: Spoofing threat to Dispatch Clerk, recorded as S-1.

**Category**: spoofing | **MAESTRO Layer**: L7 — Agent Ecosystem | **Original Risk Level**: Medium | **Composite**: 6.8 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 8.2 | 0.35 | 2.87 |
| Exploitability | 4.8 | 0.30 | 1.44 |
| Scalability | 5.5 | 0.15 | 0.83 |
| Reachability | 8.5 | 0.20 | 1.70 |
| **Composite** | | | **6.8** |

#### CVSS 3.1 Base

**Score**: 8.2 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | Low | — |
| Availability (A) | None | — |

The base score is 8.2 for Dispatch Clerk.

#### Exploitability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 7 | — |
| Attack Complexity | 1 | — |
| Tooling Availability | 4 | — |
| Skill Level | 7 | — |

Public techniques give a mean of 4.8.

#### Scalability

**Score**: 5.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 7 | — |
| Target Scope | 3 | — |
| Resource Requirements | 8 | — |
| Detection Difficulty | 4 | — |

Repeatable at scale, with a mean of 5.5.

#### Reachability

**Score**: 8.5 | **Trust Zone**: Public zone (Untrusted)

Public zone yields 8.5, with 0 authentication layers and 1 network boundaries.

---

### S-3 — Partner Gateway

**Threat**: Spoofing threat to Partner Gateway, recorded as S-3.

**Category**: spoofing | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: High | **Composite**: 6.5 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 8.2 | 0.35 | 2.87 |
| Exploitability | 6.8 | 0.30 | 2.04 |
| Scalability | 5.3 | 0.15 | 0.80 |
| Reachability | 4.0 | 0.20 | 0.80 |
| **Composite** | | | **6.5** |

#### CVSS 3.1 Base

**Score**: 8.2 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | Low | — |
| Availability (A) | None | — |

The base score is 8.2 for Partner Gateway.

#### Exploitability

**Score**: 6.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 9 | — |
| Attack Complexity | 3 | — |
| Tooling Availability | 6 | — |
| Skill Level | 9 | — |

Public techniques give a mean of 6.8.

#### Scalability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 9 | — |
| Target Scope | 5 | — |
| Resource Requirements | 1 | — |
| Detection Difficulty | 6 | — |

Repeatable at scale, with a mean of 5.3.

#### Reachability

**Score**: 4.0 | **Trust Zone**: Edge zone (Semi-Trusted)

Edge zone yields 4.0, with 2 authentication layers and 1 network boundaries.

---

### S-2 — Intake API

**Threat**: Spoofing threat to Intake API, recorded as S-2.

**Category**: spoofing | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Critical | **Composite**: 6.4 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 8.2 | 0.35 | 2.87 |
| Exploitability | 5.8 | 0.30 | 1.74 |
| Scalability | 6.5 | 0.15 | 0.98 |
| Reachability | 4.0 | 0.20 | 0.80 |
| **Composite** | | | **6.4** |

#### CVSS 3.1 Base

**Score**: 8.2 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | Low | — |
| Availability (A) | None | — |

The base score is 8.2 for Intake API.

#### Exploitability

**Score**: 5.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 8 | — |
| Attack Complexity | 2 | — |
| Tooling Availability | 5 | — |
| Skill Level | 8 | — |

Public techniques give a mean of 5.8.

#### Scalability

**Score**: 6.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 8 | — |
| Target Scope | 4 | — |
| Resource Requirements | 9 | — |
| Detection Difficulty | 5 | — |

Repeatable at scale, with a mean of 6.5.

#### Reachability

**Score**: 4.0 | **Trust Zone**: Edge zone (Semi-Trusted)

Edge zone yields 4.0, with 1 authentication layers and 1 network boundaries.

---

### LLM-1 — Planning Agent

**Threat**: LLM threat to Planning Agent, recorded as LLM-1.

**Category**: llm | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Critical | **Composite**: 6.3 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.3 | 0.35 | 3.26 |
| Exploitability | 6.8 | 0.30 | 2.04 |
| Scalability | 5.3 | 0.15 | 0.80 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **6.3** |

#### CVSS 3.1 Base

**Score**: 9.3 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:H/I:H/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | Required | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | None | — |

The base score is 9.3 for Planning Agent.

#### Exploitability

**Score**: 6.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 9 | — |
| Attack Complexity | 3 | — |
| Tooling Availability | 6 | — |
| Skill Level | 9 | — |

Public techniques give a mean of 6.8.

#### Scalability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 9 | — |
| Target Scope | 5 | — |
| Resource Requirements | 1 | — |
| Detection Difficulty | 6 | — |

Repeatable at scale, with a mean of 5.3.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.0, with 2 authentication layers and 1 network boundaries.

---

### E-2 — Report Builder

**Threat**: Elevation of Privilege threat to Report Builder, recorded as E-2.

**Category**: privilege-escalation | **MAESTRO Layer**: L5 — Evaluation and Observability | **Original Risk Level**: Medium | **Composite**: 6.2 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 5.3 | 0.30 | 1.59 |
| Scalability | 6.0 | 0.15 | 0.90 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **6.2** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | High | — |

The base score is 9.9 for Report Builder.

#### Exploitability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 3 | — |
| Attack Complexity | 6 | — |
| Tooling Availability | 9 | — |
| Skill Level | 3 | — |

Public techniques give a mean of 5.3.

#### Scalability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 3 | — |
| Target Scope | 8 | — |
| Resource Requirements | 4 | — |
| Detection Difficulty | 9 | — |

Repeatable at scale, with a mean of 6.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reporting zone (Trusted)

Reporting zone yields 1.0, with 2 authentication layers and 0 network boundaries.

---

### AGP-3 — Planning Agent

**Threat**: Agentic threat to Planning Agent, recorded as AGP-3.

**Category**: agentic | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Medium | **Composite**: 6.2 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 4.8 | 0.30 | 1.44 |
| Scalability | 5.5 | 0.15 | 0.83 |
| Reachability | 2.5 | 0.20 | 0.50 |
| **Composite** | | | **6.2** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 9.9 for Planning Agent.

#### Exploitability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 7 | — |
| Attack Complexity | 1 | — |
| Tooling Availability | 4 | — |
| Skill Level | 7 | — |

Public techniques give a mean of 4.8.

#### Scalability

**Score**: 5.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 7 | — |
| Target Scope | 3 | — |
| Resource Requirements | 8 | — |
| Detection Difficulty | 4 | — |

Repeatable at scale, with a mean of 5.5.

#### Reachability

**Score**: 2.5 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 2.5, with 0 authentication layers and 0 network boundaries.

---

### AG-1 — Planning Agent

**Threat**: Agentic threat to Planning Agent, recorded as AG-1.

**Category**: agentic | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Critical | **Composite**: 6.1 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 6.0 | 0.30 | 1.80 |
| Scalability | 4.5 | 0.15 | 0.68 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **6.1** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 9.9 for Planning Agent.

#### Exploitability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 6 | — |
| Attack Complexity | 9 | — |
| Tooling Availability | 3 | — |
| Skill Level | 6 | — |

Public techniques give a mean of 6.0.

#### Scalability

**Score**: 4.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 6 | — |
| Target Scope | 2 | — |
| Resource Requirements | 7 | — |
| Detection Difficulty | 3 | — |

Repeatable at scale, with a mean of 4.5.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.0, with 2 authentication layers and 0 network boundaries.

---

### AGP-2 — Planning Agent

**Threat**: Agentic threat to Planning Agent, recorded as AGP-2.

**Category**: agentic | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Medium | **Composite**: 6.1 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 6.0 | 0.30 | 1.80 |
| Scalability | 4.5 | 0.15 | 0.68 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **6.1** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 9.9 for Planning Agent.

#### Exploitability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 6 | — |
| Attack Complexity | 9 | — |
| Tooling Availability | 3 | — |
| Skill Level | 6 | — |

Public techniques give a mean of 6.0.

#### Scalability

**Score**: 4.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 6 | — |
| Target Scope | 2 | — |
| Resource Requirements | 7 | — |
| Detection Difficulty | 3 | — |

Repeatable at scale, with a mean of 4.5.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.0, with 2 authentication layers and 1 network boundaries.

---

### T-1 — Intake API

**Threat**: Tampering threat to Intake API, recorded as T-1.

**Category**: tampering | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: High | **Composite**: 6.0 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 5.8 | 0.30 | 1.74 |
| Scalability | 6.5 | 0.15 | 0.98 |
| Reachability | 4.0 | 0.20 | 0.80 |
| **Composite** | | | **6.0** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Intake API.

#### Exploitability

**Score**: 5.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 8 | — |
| Attack Complexity | 2 | — |
| Tooling Availability | 5 | — |
| Skill Level | 8 | — |

Public techniques give a mean of 5.8.

#### Scalability

**Score**: 6.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 8 | — |
| Target Scope | 4 | — |
| Resource Requirements | 9 | — |
| Detection Difficulty | 5 | — |

Repeatable at scale, with a mean of 6.5.

#### Reachability

**Score**: 4.0 | **Trust Zone**: Edge zone (Semi-Trusted)

Edge zone yields 4.0, with 1 authentication layers and 1 network boundaries.

---

### AG-2 — Routing Agent

**Threat**: Agentic threat to Routing Agent, recorded as AG-2.

**Category**: agentic | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: High | **Composite**: 6.0 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 4.8 | 0.30 | 1.44 |
| Scalability | 5.5 | 0.15 | 0.83 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **6.0** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 9.9 for Routing Agent.

#### Exploitability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 7 | — |
| Attack Complexity | 1 | — |
| Tooling Availability | 4 | — |
| Skill Level | 7 | — |

Public techniques give a mean of 4.8.

#### Scalability

**Score**: 5.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 7 | — |
| Target Scope | 3 | — |
| Resource Requirements | 8 | — |
| Detection Difficulty | 4 | — |

Repeatable at scale, with a mean of 5.5.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

### E-1 — Queue Worker

**Threat**: Elevation of Privilege threat to Queue Worker, recorded as E-1.

**Category**: privilege-escalation | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Medium | **Composite**: 5.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 4.3 | 0.30 | 1.29 |
| Scalability | 5.0 | 0.15 | 0.75 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.7** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | High | — |

The base score is 9.9 for Queue Worker.

#### Exploitability

**Score**: 4.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 2 | — |
| Attack Complexity | 5 | — |
| Tooling Availability | 8 | — |
| Skill Level | 2 | — |

Public techniques give a mean of 4.3.

#### Scalability

**Score**: 5.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 2 | — |
| Target Scope | 7 | — |
| Resource Requirements | 3 | — |
| Detection Difficulty | 8 | — |

Repeatable at scale, with a mean of 5.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.0, with 1 authentication layers and 0 network boundaries.

---

### E-3 — Status Board

**Threat**: Elevation of Privilege threat to Status Board, recorded as E-3.

**Category**: privilege-escalation | **MAESTRO Layer**: L5 — Evaluation and Observability | **Original Risk Level**: Low | **Composite**: 5.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 4.0 | 0.30 | 1.20 |
| Scalability | 4.8 | 0.15 | 0.72 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **5.7** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | High | — |

The base score is 9.9 for Status Board.

#### Exploitability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 4 | — |
| Attack Complexity | 7 | — |
| Tooling Availability | 1 | — |
| Skill Level | 4 | — |

Public techniques give a mean of 4.0.

#### Scalability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 4 | — |
| Target Scope | 9 | — |
| Resource Requirements | 5 | — |
| Detection Difficulty | 1 | — |

Repeatable at scale, with a mean of 4.8.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

### AGP-1 — Planning Agent

**Threat**: Agentic threat to Planning Agent, recorded as AGP-1.

**Category**: agentic | **MAESTRO Layer**: L3 — Agent Framework | **Original Risk Level**: Medium | **Composite**: 5.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 9.9 | 0.35 | 3.47 |
| Exploitability | 5.0 | 0.30 | 1.50 |
| Scalability | 3.5 | 0.15 | 0.53 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.7** |

#### CVSS 3.1 Base

**Score**: 9.9 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Changed | — |
| Confidentiality (C) | High | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 9.9 for Planning Agent.

#### Exploitability

**Score**: 5.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 5 | — |
| Attack Complexity | 8 | — |
| Tooling Availability | 2 | — |
| Skill Level | 5 | — |

Public techniques give a mean of 5.0.

#### Scalability

**Score**: 3.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 5 | — |
| Target Scope | 1 | — |
| Resource Requirements | 6 | — |
| Detection Difficulty | 2 | — |

Repeatable at scale, with a mean of 3.5.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.0, with 1 authentication layers and 1 network boundaries.

---

### R-1 — Dispatch Clerk

**Threat**: Repudiation threat to Dispatch Clerk, recorded as R-1.

**Category**: repudiation | **MAESTRO Layer**: L7 — Agent Ecosystem | **Original Risk Level**: Low | **Composite**: 5.6 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 4.3 | 0.35 | 1.51 |
| Exploitability | 6.0 | 0.30 | 1.80 |
| Scalability | 4.5 | 0.15 | 0.68 |
| Reachability | 8.0 | 0.20 | 1.60 |
| **Composite** | | | **5.6** |

#### CVSS 3.1 Base

**Score**: 4.3 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:L/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | Low | — |
| Availability (A) | None | — |

The base score is 4.3 for Dispatch Clerk.

#### Exploitability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 6 | — |
| Attack Complexity | 9 | — |
| Tooling Availability | 3 | — |
| Skill Level | 6 | — |

Public techniques give a mean of 6.0.

#### Scalability

**Score**: 4.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 6 | — |
| Target Scope | 2 | — |
| Resource Requirements | 7 | — |
| Detection Difficulty | 3 | — |

Repeatable at scale, with a mean of 4.5.

#### Reachability

**Score**: 8.0 | **Trust Zone**: Public zone (Untrusted)

Public zone yields 8.0, with 2 authentication layers and 0 network boundaries.

---

### I-1 — Partner Gateway

**Threat**: Information Disclosure threat to Partner Gateway, recorded as I-1.

**Category**: info-disclosure | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: High | **Composite**: 5.6 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 6.0 | 0.30 | 1.80 |
| Scalability | 4.5 | 0.15 | 0.68 |
| Reachability | 4.0 | 0.20 | 0.80 |
| **Composite** | | | **5.6** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Partner Gateway.

#### Exploitability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 6 | — |
| Attack Complexity | 9 | — |
| Tooling Availability | 3 | — |
| Skill Level | 6 | — |

Public techniques give a mean of 6.0.

#### Scalability

**Score**: 4.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 6 | — |
| Target Scope | 2 | — |
| Resource Requirements | 7 | — |
| Detection Difficulty | 3 | — |

Repeatable at scale, with a mean of 4.5.

#### Reachability

**Score**: 4.0 | **Trust Zone**: Edge zone (Semi-Trusted)

Edge zone yields 4.0, with 2 authentication layers and 1 network boundaries.

---

### T-2 — Rule Catalog

**Threat**: Tampering threat to Rule Catalog, recorded as T-2.

**Category**: tampering | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: High | **Composite**: 5.5 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 6.8 | 0.30 | 2.04 |
| Scalability | 5.3 | 0.15 | 0.80 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.5** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Rule Catalog.

#### Exploitability

**Score**: 6.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 9 | — |
| Attack Complexity | 3 | — |
| Tooling Availability | 6 | — |
| Skill Level | 9 | — |

Public techniques give a mean of 6.8.

#### Scalability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 9 | — |
| Target Scope | 5 | — |
| Resource Requirements | 1 | — |
| Detection Difficulty | 6 | — |

Repeatable at scale, with a mean of 5.3.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Reasoning zone (Trusted)

Reasoning zone yields 1.0, with 2 authentication layers and 1 network boundaries.

---

### I-4 — Ledger Store

**Threat**: Information Disclosure threat to Ledger Store, recorded as I-4.

**Category**: info-disclosure | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: High | **Composite**: 5.3 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 6.8 | 0.30 | 2.04 |
| Scalability | 5.3 | 0.15 | 0.80 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.3** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Ledger Store.

#### Exploitability

**Score**: 6.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 9 | — |
| Attack Complexity | 3 | — |
| Tooling Availability | 6 | — |
| Skill Level | 9 | — |

Public techniques give a mean of 6.8.

#### Scalability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 9 | — |
| Target Scope | 5 | — |
| Resource Requirements | 1 | — |
| Detection Difficulty | 6 | — |

Repeatable at scale, with a mean of 5.3.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.0, with 2 authentication layers and 0 network boundaries.

---

### D-3 — Map Service

**Threat**: Denial of Service threat to Map Service, recorded as D-3.

**Category**: denial-of-service | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Medium | **Composite**: 5.3 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.5 | 0.35 | 2.63 |
| Exploitability | 5.3 | 0.30 | 1.59 |
| Scalability | 6.0 | 0.15 | 0.90 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.3** |

#### CVSS 3.1 Base

**Score**: 7.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | None | — |
| Availability (A) | High | — |

The base score is 7.5 for Map Service.

#### Exploitability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 3 | — |
| Attack Complexity | 6 | — |
| Tooling Availability | 9 | — |
| Skill Level | 3 | — |

Public techniques give a mean of 5.3.

#### Scalability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 3 | — |
| Target Scope | 8 | — |
| Resource Requirements | 4 | — |
| Detection Difficulty | 9 | — |

Repeatable at scale, with a mean of 6.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.0, with 2 authentication layers and 0 network boundaries.

---

### T-5 — Queue Worker

**Threat**: Tampering threat to Queue Worker, recorded as T-5.

**Category**: tampering | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Medium | **Composite**: 5.2 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 5.3 | 0.30 | 1.59 |
| Scalability | 6.0 | 0.15 | 0.90 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.2** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Queue Worker.

#### Exploitability

**Score**: 5.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 3 | — |
| Attack Complexity | 6 | — |
| Tooling Availability | 9 | — |
| Skill Level | 3 | — |

Public techniques give a mean of 5.3.

#### Scalability

**Score**: 6.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 3 | — |
| Target Scope | 8 | — |
| Resource Requirements | 4 | — |
| Detection Difficulty | 9 | — |

Repeatable at scale, with a mean of 6.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.0, with 2 authentication layers and 0 network boundaries.

---

### I-3 — Search Index

**Threat**: Information Disclosure threat to Search Index, recorded as I-3.

**Category**: info-disclosure | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: Medium | **Composite**: 5.2 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 5.8 | 0.30 | 1.74 |
| Scalability | 6.5 | 0.15 | 0.98 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **5.2** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Search Index.

#### Exploitability

**Score**: 5.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 8 | — |
| Attack Complexity | 2 | — |
| Tooling Availability | 5 | — |
| Skill Level | 8 | — |

Public techniques give a mean of 5.8.

#### Scalability

**Score**: 6.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 8 | — |
| Target Scope | 4 | — |
| Resource Requirements | 9 | — |
| Detection Difficulty | 5 | — |

Repeatable at scale, with a mean of 6.5.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.0, with 1 authentication layers and 0 network boundaries.

---

### I-2 — Tile Store

**Threat**: Information Disclosure threat to Tile Store, recorded as I-2.

**Category**: info-disclosure | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: Note | **Composite**: 5.0 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 4.8 | 0.30 | 1.44 |
| Scalability | 5.5 | 0.15 | 0.83 |
| Reachability | 2.5 | 0.20 | 0.50 |
| **Composite** | | | **5.0** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Tile Store.

#### Exploitability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 7 | — |
| Attack Complexity | 1 | — |
| Tooling Availability | 4 | — |
| Skill Level | 7 | — |

Public techniques give a mean of 4.8.

#### Scalability

**Score**: 5.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 7 | — |
| Target Scope | 3 | — |
| Resource Requirements | 8 | — |
| Detection Difficulty | 4 | — |

Repeatable at scale, with a mean of 5.5.

#### Reachability

**Score**: 2.5 | **Trust Zone**: Data zone (Trusted)

Data zone yields 2.5, with 0 authentication layers and 0 network boundaries.

---

### D-2 — Legacy Exporter

**Threat**: Denial of Service threat to Legacy Exporter, recorded as D-2.

**Category**: denial-of-service | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Note | **Composite**: 4.9 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.5 | 0.35 | 2.63 |
| Exploitability | 4.3 | 0.30 | 1.29 |
| Scalability | 5.0 | 0.15 | 0.75 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **4.9** |

#### CVSS 3.1 Base

**Score**: 7.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | None | — |
| Availability (A) | High | — |

The base score is 7.5 for Legacy Exporter.

#### Exploitability

**Score**: 4.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 2 | — |
| Attack Complexity | 5 | — |
| Tooling Availability | 8 | — |
| Skill Level | 2 | — |

Public techniques give a mean of 4.3.

#### Scalability

**Score**: 5.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 2 | — |
| Target Scope | 7 | — |
| Resource Requirements | 3 | — |
| Detection Difficulty | 8 | — |

Repeatable at scale, with a mean of 5.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.0, with 1 authentication layers and 0 network boundaries.

---

### D-4 — Search Index

**Threat**: Denial of Service threat to Search Index, recorded as D-4.

**Category**: denial-of-service | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: Low | **Composite**: 4.8 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.5 | 0.35 | 2.63 |
| Exploitability | 4.0 | 0.30 | 1.20 |
| Scalability | 4.8 | 0.15 | 0.72 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **4.8** |

#### CVSS 3.1 Base

**Score**: 7.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | None | — |
| Availability (A) | High | — |

The base score is 7.5 for Search Index.

#### Exploitability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 4 | — |
| Attack Complexity | 7 | — |
| Tooling Availability | 1 | — |
| Skill Level | 4 | — |

Public techniques give a mean of 4.0.

#### Scalability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 4 | — |
| Target Scope | 9 | — |
| Resource Requirements | 5 | — |
| Detection Difficulty | 1 | — |

Repeatable at scale, with a mean of 4.8.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

### T-4 — Cache Proxy

**Threat**: Tampering threat to Cache Proxy, recorded as T-4.

**Category**: tampering | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: Medium | **Composite**: 4.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 4.3 | 0.30 | 1.29 |
| Scalability | 5.0 | 0.15 | 0.75 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **4.7** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Cache Proxy.

#### Exploitability

**Score**: 4.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 2 | — |
| Attack Complexity | 5 | — |
| Tooling Availability | 8 | — |
| Skill Level | 2 | — |

Public techniques give a mean of 4.3.

#### Scalability

**Score**: 5.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 2 | — |
| Target Scope | 7 | — |
| Resource Requirements | 3 | — |
| Detection Difficulty | 8 | — |

Repeatable at scale, with a mean of 5.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.0, with 1 authentication layers and 0 network boundaries.

---

### T-6 — Notice Sender

**Threat**: Tampering threat to Notice Sender, recorded as T-6.

**Category**: tampering | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Medium | **Composite**: 4.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 4.0 | 0.30 | 1.20 |
| Scalability | 4.8 | 0.15 | 0.72 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **4.7** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Notice Sender.

#### Exploitability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 4 | — |
| Attack Complexity | 7 | — |
| Tooling Availability | 1 | — |
| Skill Level | 4 | — |

Public techniques give a mean of 4.0.

#### Scalability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 4 | — |
| Target Scope | 9 | — |
| Resource Requirements | 5 | — |
| Detection Difficulty | 1 | — |

Repeatable at scale, with a mean of 4.8.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

### D-1 — Notice Sender

**Threat**: Denial of Service threat to Notice Sender, recorded as D-1.

**Category**: denial-of-service | **MAESTRO Layer**: L4 — Deployment Infrastructure | **Original Risk Level**: Low | **Composite**: 4.7 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.5 | 0.35 | 2.63 |
| Exploitability | 3.3 | 0.30 | 0.99 |
| Scalability | 4.0 | 0.15 | 0.60 |
| Reachability | 2.5 | 0.20 | 0.50 |
| **Composite** | | | **4.7** |

#### CVSS 3.1 Base

**Score**: 7.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | None | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | None | — |
| Availability (A) | High | — |

The base score is 7.5 for Notice Sender.

#### Exploitability

**Score**: 3.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 1 | — |
| Attack Complexity | 4 | — |
| Tooling Availability | 7 | — |
| Skill Level | 1 | — |

Public techniques give a mean of 3.3.

#### Scalability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 1 | — |
| Target Scope | 6 | — |
| Resource Requirements | 2 | — |
| Detection Difficulty | 7 | — |

Repeatable at scale, with a mean of 4.0.

#### Reachability

**Score**: 2.5 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 2.5, with 0 authentication layers and 0 network boundaries.

---

### T-3 — Report Builder

**Threat**: Tampering threat to Report Builder, recorded as T-3.

**Category**: tampering | **MAESTRO Layer**: L5 — Evaluation and Observability | **Original Risk Level**: Low | **Composite**: 4.6 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 7.1 | 0.35 | 2.49 |
| Exploitability | 3.3 | 0.30 | 0.99 |
| Scalability | 4.0 | 0.15 | 0.60 |
| Reachability | 2.5 | 0.20 | 0.50 |
| **Composite** | | | **4.6** |

#### CVSS 3.1 Base

**Score**: 7.1 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | High | — |
| Availability (A) | Low | — |

The base score is 7.1 for Report Builder.

#### Exploitability

**Score**: 3.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 1 | — |
| Attack Complexity | 4 | — |
| Tooling Availability | 7 | — |
| Skill Level | 1 | — |

Public techniques give a mean of 3.3.

#### Scalability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 1 | — |
| Target Scope | 6 | — |
| Resource Requirements | 2 | — |
| Detection Difficulty | 7 | — |

Repeatable at scale, with a mean of 4.0.

#### Reachability

**Score**: 2.5 | **Trust Zone**: Reporting zone (Trusted)

Reporting zone yields 2.5, with 0 authentication layers and 0 network boundaries.

---

### I-6 — Cache Proxy

**Threat**: Information Disclosure threat to Cache Proxy, recorded as I-6.

**Category**: info-disclosure | **MAESTRO Layer**: L2 — Data Operations | **Original Risk Level**: Low | **Composite**: 4.5 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 4.3 | 0.30 | 1.29 |
| Scalability | 5.0 | 0.15 | 0.75 |
| Reachability | 1.0 | 0.20 | 0.20 |
| **Composite** | | | **4.5** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Cache Proxy.

#### Exploitability

**Score**: 4.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 2 | — |
| Attack Complexity | 5 | — |
| Tooling Availability | 8 | — |
| Skill Level | 2 | — |

Public techniques give a mean of 4.3.

#### Scalability

**Score**: 5.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 2 | — |
| Target Scope | 7 | — |
| Resource Requirements | 3 | — |
| Detection Difficulty | 8 | — |

Repeatable at scale, with a mean of 5.0.

#### Reachability

**Score**: 1.0 | **Trust Zone**: Data zone (Trusted)

Data zone yields 1.0, with 1 authentication layers and 1 network boundaries.

---

### I-5 — Chart Renderer

**Threat**: Information Disclosure threat to Chart Renderer, recorded as I-5.

**Category**: info-disclosure | **MAESTRO Layer**: L5 — Evaluation and Observability | **Original Risk Level**: Low | **Composite**: 4.2 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 6.5 | 0.35 | 2.28 |
| Exploitability | 3.3 | 0.30 | 0.99 |
| Scalability | 4.0 | 0.15 | 0.60 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **4.2** |

#### CVSS 3.1 Base

**Score**: 6.5 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | High | — |
| Integrity (I) | None | — |
| Availability (A) | None | — |

The base score is 6.5 for Chart Renderer.

#### Exploitability

**Score**: 3.3 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 1 | — |
| Attack Complexity | 4 | — |
| Tooling Availability | 7 | — |
| Skill Level | 1 | — |

Public techniques give a mean of 3.3.

#### Scalability

**Score**: 4.0 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 1 | — |
| Target Scope | 6 | — |
| Resource Requirements | 2 | — |
| Detection Difficulty | 7 | — |

Repeatable at scale, with a mean of 4.0.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Reporting zone (Trusted)

Reporting zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

### R-2 — Status Board

**Threat**: Repudiation threat to Status Board, recorded as R-2.

**Category**: repudiation | **MAESTRO Layer**: L5 — Evaluation and Observability | **Original Risk Level**: Note | **Composite**: 4.1 (Medium)

| Dimension | Score | Weight | Weighted |
|-----------|-------|--------|----------|
| CVSS Base | 4.3 | 0.35 | 1.51 |
| Exploitability | 4.8 | 0.30 | 1.44 |
| Scalability | 5.5 | 0.15 | 0.83 |
| Reachability | 1.5 | 0.20 | 0.30 |
| **Composite** | | | **4.1** |

#### CVSS 3.1 Base

**Score**: 4.3 | **Vector**: `CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:L/A:N`

| Metric | Value | Rationale |
|--------|-------|-----------|
| Attack Vector (AV) | Network | — |
| Attack Complexity (AC) | Low | — |
| Privileges Required (PR) | Low | — |
| User Interaction (UI) | None | — |
| Scope (S) | Unchanged | — |
| Confidentiality (C) | None | — |
| Integrity (I) | Low | — |
| Availability (A) | None | — |

The base score is 4.3 for Status Board.

#### Exploitability

**Score**: 4.8 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Known Techniques | 7 | — |
| Attack Complexity | 1 | — |
| Tooling Availability | 4 | — |
| Skill Level | 7 | — |

Public techniques give a mean of 4.8.

#### Scalability

**Score**: 5.5 (average of sub-dimensions)

| Sub-Dimension | Score | Rationale |
|---------------|-------|-----------|
| Scriptability | 7 | — |
| Target Scope | 3 | — |
| Resource Requirements | 8 | — |
| Detection Difficulty | 4 | — |

Repeatable at scale, with a mean of 5.5.

#### Reachability

**Score**: 1.5 | **Trust Zone**: Operations zone (Trusted)

Operations zone yields 1.5, with 0 authentication layers and 1 network boundaries.

---

## 4. Governance Fields

Remediation tracking metadata for each scored finding. Default values are severity-driven. Edit the Owner, SLA, Disposition and Review Date here: the next run carries them, and flags an Accept or Transfer disposition, or an SLA or disposition that differs from the band's default, as an `override`.

| ID | Severity | Owner | SLA | Disposition | Review Date |
|----|----------|-------|-----|-------------|-------------|
| S-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| S-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| S-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| LLM-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| E-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| AGP-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| AG-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| AGP-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| AG-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| E-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| E-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| AGP-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| R-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-4 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| D-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-5 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| D-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| D-4 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-4 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-6 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| D-1 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| T-3 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-6 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| I-5 | Medium | Unassigned | 30d | Review | 2026-12-31 |
| R-2 | Medium | Unassigned | 30d | Review | 2026-12-31 |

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

**Tag source**: the Affected Assets block of threats.md, which equals the architecture file's own tags

### Score Flags

| ID | Flag | Field | Stored | Rendered | Cause |
|----|------|-------|--------|----------|-------|

### Input Issues

None.

### Scoring Inputs

| ID | Field | Value |
|----|-------|-------|
| S-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N |
| S-1 | exploitability.known_techniques | 7 |
| S-1 | exploitability.attack_complexity | 1 |
| S-1 | exploitability.tooling_availability | 4 |
| S-1 | exploitability.skill_level | 7 |
| S-1 | scalability.scriptability | 7 |
| S-1 | scalability.target_scope | 3 |
| S-1 | scalability.resource_requirements | 8 |
| S-1 | scalability.detection_difficulty | 4 |
| S-1 | reachability.zone | Public zone |
| S-1 | reachability.trust_level | Untrusted |
| S-1 | reachability.auth_barriers | 0 |
| S-1 | reachability.network_boundaries | 1 |
| S-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| S-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| S-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| S-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| S-1 | tags |  |
| S-1 | scored_on | 2026-12-01 |
| S-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N |
| S-2 | exploitability.known_techniques | 8 |
| S-2 | exploitability.attack_complexity | 2 |
| S-2 | exploitability.tooling_availability | 5 |
| S-2 | exploitability.skill_level | 8 |
| S-2 | scalability.scriptability | 8 |
| S-2 | scalability.target_scope | 4 |
| S-2 | scalability.resource_requirements | 9 |
| S-2 | scalability.detection_difficulty | 5 |
| S-2 | reachability.zone | Edge zone |
| S-2 | reachability.trust_level | Semi-Trusted |
| S-2 | reachability.auth_barriers | 1 |
| S-2 | reachability.network_boundaries | 1 |
| S-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| S-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| S-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| S-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| S-2 | tags |  |
| S-2 | scored_on | 2026-12-01 |
| S-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:L/A:N |
| S-3 | exploitability.known_techniques | 9 |
| S-3 | exploitability.attack_complexity | 3 |
| S-3 | exploitability.tooling_availability | 6 |
| S-3 | exploitability.skill_level | 9 |
| S-3 | scalability.scriptability | 9 |
| S-3 | scalability.target_scope | 5 |
| S-3 | scalability.resource_requirements | 1 |
| S-3 | scalability.detection_difficulty | 6 |
| S-3 | reachability.zone | Edge zone |
| S-3 | reachability.trust_level | Semi-Trusted |
| S-3 | reachability.auth_barriers | 2 |
| S-3 | reachability.network_boundaries | 1 |
| S-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| S-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| S-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| S-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| S-3 | tags |  |
| S-3 | scored_on | 2026-12-01 |
| T-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-1 | exploitability.known_techniques | 8 |
| T-1 | exploitability.attack_complexity | 2 |
| T-1 | exploitability.tooling_availability | 5 |
| T-1 | exploitability.skill_level | 8 |
| T-1 | scalability.scriptability | 8 |
| T-1 | scalability.target_scope | 4 |
| T-1 | scalability.resource_requirements | 9 |
| T-1 | scalability.detection_difficulty | 5 |
| T-1 | reachability.zone | Edge zone |
| T-1 | reachability.trust_level | Semi-Trusted |
| T-1 | reachability.auth_barriers | 1 |
| T-1 | reachability.network_boundaries | 1 |
| T-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-1 | tags |  |
| T-1 | scored_on | 2026-12-01 |
| T-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-2 | exploitability.known_techniques | 9 |
| T-2 | exploitability.attack_complexity | 3 |
| T-2 | exploitability.tooling_availability | 6 |
| T-2 | exploitability.skill_level | 9 |
| T-2 | scalability.scriptability | 9 |
| T-2 | scalability.target_scope | 5 |
| T-2 | scalability.resource_requirements | 1 |
| T-2 | scalability.detection_difficulty | 6 |
| T-2 | reachability.zone | Reasoning zone |
| T-2 | reachability.trust_level | Trusted |
| T-2 | reachability.auth_barriers | 2 |
| T-2 | reachability.network_boundaries | 1 |
| T-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-2 | tags |  |
| T-2 | scored_on | 2026-12-01 |
| T-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-3 | exploitability.known_techniques | 1 |
| T-3 | exploitability.attack_complexity | 4 |
| T-3 | exploitability.tooling_availability | 7 |
| T-3 | exploitability.skill_level | 1 |
| T-3 | scalability.scriptability | 1 |
| T-3 | scalability.target_scope | 6 |
| T-3 | scalability.resource_requirements | 2 |
| T-3 | scalability.detection_difficulty | 7 |
| T-3 | reachability.zone | Reporting zone |
| T-3 | reachability.trust_level | Trusted |
| T-3 | reachability.auth_barriers | 0 |
| T-3 | reachability.network_boundaries | 0 |
| T-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-3 | tags |  |
| T-3 | scored_on | 2026-12-01 |
| T-4 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-4 | exploitability.known_techniques | 2 |
| T-4 | exploitability.attack_complexity | 5 |
| T-4 | exploitability.tooling_availability | 8 |
| T-4 | exploitability.skill_level | 2 |
| T-4 | scalability.scriptability | 2 |
| T-4 | scalability.target_scope | 7 |
| T-4 | scalability.resource_requirements | 3 |
| T-4 | scalability.detection_difficulty | 8 |
| T-4 | reachability.zone | Data zone |
| T-4 | reachability.trust_level | Trusted |
| T-4 | reachability.auth_barriers | 1 |
| T-4 | reachability.network_boundaries | 0 |
| T-4 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-4 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-4 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-4 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-4 | tags |  |
| T-4 | scored_on | 2026-12-01 |
| T-5 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-5 | exploitability.known_techniques | 3 |
| T-5 | exploitability.attack_complexity | 6 |
| T-5 | exploitability.tooling_availability | 9 |
| T-5 | exploitability.skill_level | 3 |
| T-5 | scalability.scriptability | 3 |
| T-5 | scalability.target_scope | 8 |
| T-5 | scalability.resource_requirements | 4 |
| T-5 | scalability.detection_difficulty | 9 |
| T-5 | reachability.zone | Operations zone |
| T-5 | reachability.trust_level | Trusted |
| T-5 | reachability.auth_barriers | 2 |
| T-5 | reachability.network_boundaries | 0 |
| T-5 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-5 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-5 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-5 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-5 | tags |  |
| T-5 | scored_on | 2026-12-01 |
| T-6 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:H/A:L |
| T-6 | exploitability.known_techniques | 4 |
| T-6 | exploitability.attack_complexity | 7 |
| T-6 | exploitability.tooling_availability | 1 |
| T-6 | exploitability.skill_level | 4 |
| T-6 | scalability.scriptability | 4 |
| T-6 | scalability.target_scope | 9 |
| T-6 | scalability.resource_requirements | 5 |
| T-6 | scalability.detection_difficulty | 1 |
| T-6 | reachability.zone | Operations zone |
| T-6 | reachability.trust_level | Trusted |
| T-6 | reachability.auth_barriers | 0 |
| T-6 | reachability.network_boundaries | 1 |
| T-6 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| T-6 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| T-6 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| T-6 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| T-6 | tags |  |
| T-6 | scored_on | 2026-12-01 |
| R-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:L/A:N |
| R-1 | exploitability.known_techniques | 6 |
| R-1 | exploitability.attack_complexity | 9 |
| R-1 | exploitability.tooling_availability | 3 |
| R-1 | exploitability.skill_level | 6 |
| R-1 | scalability.scriptability | 6 |
| R-1 | scalability.target_scope | 2 |
| R-1 | scalability.resource_requirements | 7 |
| R-1 | scalability.detection_difficulty | 3 |
| R-1 | reachability.zone | Public zone |
| R-1 | reachability.trust_level | Untrusted |
| R-1 | reachability.auth_barriers | 2 |
| R-1 | reachability.network_boundaries | 0 |
| R-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| R-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| R-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| R-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| R-1 | tags |  |
| R-1 | scored_on | 2026-12-01 |
| R-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:N/I:L/A:N |
| R-2 | exploitability.known_techniques | 7 |
| R-2 | exploitability.attack_complexity | 1 |
| R-2 | exploitability.tooling_availability | 4 |
| R-2 | exploitability.skill_level | 7 |
| R-2 | scalability.scriptability | 7 |
| R-2 | scalability.target_scope | 3 |
| R-2 | scalability.resource_requirements | 8 |
| R-2 | scalability.detection_difficulty | 4 |
| R-2 | reachability.zone | Operations zone |
| R-2 | reachability.trust_level | Trusted |
| R-2 | reachability.auth_barriers | 0 |
| R-2 | reachability.network_boundaries | 1 |
| R-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| R-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| R-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| R-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| R-2 | tags |  |
| R-2 | scored_on | 2026-12-01 |
| I-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-1 | exploitability.known_techniques | 6 |
| I-1 | exploitability.attack_complexity | 9 |
| I-1 | exploitability.tooling_availability | 3 |
| I-1 | exploitability.skill_level | 6 |
| I-1 | scalability.scriptability | 6 |
| I-1 | scalability.target_scope | 2 |
| I-1 | scalability.resource_requirements | 7 |
| I-1 | scalability.detection_difficulty | 3 |
| I-1 | reachability.zone | Edge zone |
| I-1 | reachability.trust_level | Semi-Trusted |
| I-1 | reachability.auth_barriers | 2 |
| I-1 | reachability.network_boundaries | 1 |
| I-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-1 | tags |  |
| I-1 | scored_on | 2026-12-01 |
| I-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-2 | exploitability.known_techniques | 7 |
| I-2 | exploitability.attack_complexity | 1 |
| I-2 | exploitability.tooling_availability | 4 |
| I-2 | exploitability.skill_level | 7 |
| I-2 | scalability.scriptability | 7 |
| I-2 | scalability.target_scope | 3 |
| I-2 | scalability.resource_requirements | 8 |
| I-2 | scalability.detection_difficulty | 4 |
| I-2 | reachability.zone | Data zone |
| I-2 | reachability.trust_level | Trusted |
| I-2 | reachability.auth_barriers | 0 |
| I-2 | reachability.network_boundaries | 0 |
| I-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-2 | tags |  |
| I-2 | scored_on | 2026-12-01 |
| I-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-3 | exploitability.known_techniques | 8 |
| I-3 | exploitability.attack_complexity | 2 |
| I-3 | exploitability.tooling_availability | 5 |
| I-3 | exploitability.skill_level | 8 |
| I-3 | scalability.scriptability | 8 |
| I-3 | scalability.target_scope | 4 |
| I-3 | scalability.resource_requirements | 9 |
| I-3 | scalability.detection_difficulty | 5 |
| I-3 | reachability.zone | Data zone |
| I-3 | reachability.trust_level | Trusted |
| I-3 | reachability.auth_barriers | 1 |
| I-3 | reachability.network_boundaries | 0 |
| I-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-3 | tags |  |
| I-3 | scored_on | 2026-12-01 |
| I-4 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-4 | exploitability.known_techniques | 9 |
| I-4 | exploitability.attack_complexity | 3 |
| I-4 | exploitability.tooling_availability | 6 |
| I-4 | exploitability.skill_level | 9 |
| I-4 | scalability.scriptability | 9 |
| I-4 | scalability.target_scope | 5 |
| I-4 | scalability.resource_requirements | 1 |
| I-4 | scalability.detection_difficulty | 6 |
| I-4 | reachability.zone | Data zone |
| I-4 | reachability.trust_level | Trusted |
| I-4 | reachability.auth_barriers | 2 |
| I-4 | reachability.network_boundaries | 0 |
| I-4 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-4 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-4 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-4 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-4 | tags |  |
| I-4 | scored_on | 2026-12-01 |
| I-5 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-5 | exploitability.known_techniques | 1 |
| I-5 | exploitability.attack_complexity | 4 |
| I-5 | exploitability.tooling_availability | 7 |
| I-5 | exploitability.skill_level | 1 |
| I-5 | scalability.scriptability | 1 |
| I-5 | scalability.target_scope | 6 |
| I-5 | scalability.resource_requirements | 2 |
| I-5 | scalability.detection_difficulty | 7 |
| I-5 | reachability.zone | Reporting zone |
| I-5 | reachability.trust_level | Trusted |
| I-5 | reachability.auth_barriers | 0 |
| I-5 | reachability.network_boundaries | 1 |
| I-5 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-5 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-5 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-5 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-5 | tags |  |
| I-5 | scored_on | 2026-12-01 |
| I-6 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:U/C:H/I:N/A:N |
| I-6 | exploitability.known_techniques | 2 |
| I-6 | exploitability.attack_complexity | 5 |
| I-6 | exploitability.tooling_availability | 8 |
| I-6 | exploitability.skill_level | 2 |
| I-6 | scalability.scriptability | 2 |
| I-6 | scalability.target_scope | 7 |
| I-6 | scalability.resource_requirements | 3 |
| I-6 | scalability.detection_difficulty | 8 |
| I-6 | reachability.zone | Data zone |
| I-6 | reachability.trust_level | Trusted |
| I-6 | reachability.auth_barriers | 1 |
| I-6 | reachability.network_boundaries | 1 |
| I-6 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| I-6 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| I-6 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| I-6 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| I-6 | tags |  |
| I-6 | scored_on | 2026-12-01 |
| D-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H |
| D-1 | exploitability.known_techniques | 1 |
| D-1 | exploitability.attack_complexity | 4 |
| D-1 | exploitability.tooling_availability | 7 |
| D-1 | exploitability.skill_level | 1 |
| D-1 | scalability.scriptability | 1 |
| D-1 | scalability.target_scope | 6 |
| D-1 | scalability.resource_requirements | 2 |
| D-1 | scalability.detection_difficulty | 7 |
| D-1 | reachability.zone | Operations zone |
| D-1 | reachability.trust_level | Trusted |
| D-1 | reachability.auth_barriers | 0 |
| D-1 | reachability.network_boundaries | 0 |
| D-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| D-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| D-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| D-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| D-1 | tags |  |
| D-1 | scored_on | 2026-12-01 |
| D-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H |
| D-2 | exploitability.known_techniques | 2 |
| D-2 | exploitability.attack_complexity | 5 |
| D-2 | exploitability.tooling_availability | 8 |
| D-2 | exploitability.skill_level | 2 |
| D-2 | scalability.scriptability | 2 |
| D-2 | scalability.target_scope | 7 |
| D-2 | scalability.resource_requirements | 3 |
| D-2 | scalability.detection_difficulty | 8 |
| D-2 | reachability.zone | Operations zone |
| D-2 | reachability.trust_level | Trusted |
| D-2 | reachability.auth_barriers | 1 |
| D-2 | reachability.network_boundaries | 0 |
| D-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| D-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| D-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| D-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| D-2 | tags |  |
| D-2 | scored_on | 2026-12-01 |
| D-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H |
| D-3 | exploitability.known_techniques | 3 |
| D-3 | exploitability.attack_complexity | 6 |
| D-3 | exploitability.tooling_availability | 9 |
| D-3 | exploitability.skill_level | 3 |
| D-3 | scalability.scriptability | 3 |
| D-3 | scalability.target_scope | 8 |
| D-3 | scalability.resource_requirements | 4 |
| D-3 | scalability.detection_difficulty | 9 |
| D-3 | reachability.zone | Data zone |
| D-3 | reachability.trust_level | Trusted |
| D-3 | reachability.auth_barriers | 2 |
| D-3 | reachability.network_boundaries | 0 |
| D-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| D-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| D-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| D-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| D-3 | tags |  |
| D-3 | scored_on | 2026-12-01 |
| D-4 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:N/I:N/A:H |
| D-4 | exploitability.known_techniques | 4 |
| D-4 | exploitability.attack_complexity | 7 |
| D-4 | exploitability.tooling_availability | 1 |
| D-4 | exploitability.skill_level | 4 |
| D-4 | scalability.scriptability | 4 |
| D-4 | scalability.target_scope | 9 |
| D-4 | scalability.resource_requirements | 5 |
| D-4 | scalability.detection_difficulty | 1 |
| D-4 | reachability.zone | Data zone |
| D-4 | reachability.trust_level | Trusted |
| D-4 | reachability.auth_barriers | 0 |
| D-4 | reachability.network_boundaries | 1 |
| D-4 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| D-4 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| D-4 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| D-4 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| D-4 | tags |  |
| D-4 | scored_on | 2026-12-01 |
| E-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H |
| E-1 | exploitability.known_techniques | 2 |
| E-1 | exploitability.attack_complexity | 5 |
| E-1 | exploitability.tooling_availability | 8 |
| E-1 | exploitability.skill_level | 2 |
| E-1 | scalability.scriptability | 2 |
| E-1 | scalability.target_scope | 7 |
| E-1 | scalability.resource_requirements | 3 |
| E-1 | scalability.detection_difficulty | 8 |
| E-1 | reachability.zone | Operations zone |
| E-1 | reachability.trust_level | Trusted |
| E-1 | reachability.auth_barriers | 1 |
| E-1 | reachability.network_boundaries | 0 |
| E-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| E-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| E-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| E-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| E-1 | tags |  |
| E-1 | scored_on | 2026-12-01 |
| E-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H |
| E-2 | exploitability.known_techniques | 3 |
| E-2 | exploitability.attack_complexity | 6 |
| E-2 | exploitability.tooling_availability | 9 |
| E-2 | exploitability.skill_level | 3 |
| E-2 | scalability.scriptability | 3 |
| E-2 | scalability.target_scope | 8 |
| E-2 | scalability.resource_requirements | 4 |
| E-2 | scalability.detection_difficulty | 9 |
| E-2 | reachability.zone | Reporting zone |
| E-2 | reachability.trust_level | Trusted |
| E-2 | reachability.auth_barriers | 2 |
| E-2 | reachability.network_boundaries | 0 |
| E-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| E-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| E-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| E-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| E-2 | tags |  |
| E-2 | scored_on | 2026-12-01 |
| E-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:H |
| E-3 | exploitability.known_techniques | 4 |
| E-3 | exploitability.attack_complexity | 7 |
| E-3 | exploitability.tooling_availability | 1 |
| E-3 | exploitability.skill_level | 4 |
| E-3 | scalability.scriptability | 4 |
| E-3 | scalability.target_scope | 9 |
| E-3 | scalability.resource_requirements | 5 |
| E-3 | scalability.detection_difficulty | 1 |
| E-3 | reachability.zone | Operations zone |
| E-3 | reachability.trust_level | Trusted |
| E-3 | reachability.auth_barriers | 0 |
| E-3 | reachability.network_boundaries | 1 |
| E-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| E-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| E-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| E-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| E-3 | tags |  |
| E-3 | scored_on | 2026-12-01 |
| AG-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L |
| AG-1 | exploitability.known_techniques | 6 |
| AG-1 | exploitability.attack_complexity | 9 |
| AG-1 | exploitability.tooling_availability | 3 |
| AG-1 | exploitability.skill_level | 6 |
| AG-1 | scalability.scriptability | 6 |
| AG-1 | scalability.target_scope | 2 |
| AG-1 | scalability.resource_requirements | 7 |
| AG-1 | scalability.detection_difficulty | 3 |
| AG-1 | reachability.zone | Reasoning zone |
| AG-1 | reachability.trust_level | Trusted |
| AG-1 | reachability.auth_barriers | 2 |
| AG-1 | reachability.network_boundaries | 0 |
| AG-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| AG-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| AG-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| AG-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| AG-1 | tags |  |
| AG-1 | scored_on | 2026-12-01 |
| AG-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L |
| AG-2 | exploitability.known_techniques | 7 |
| AG-2 | exploitability.attack_complexity | 1 |
| AG-2 | exploitability.tooling_availability | 4 |
| AG-2 | exploitability.skill_level | 7 |
| AG-2 | scalability.scriptability | 7 |
| AG-2 | scalability.target_scope | 3 |
| AG-2 | scalability.resource_requirements | 8 |
| AG-2 | scalability.detection_difficulty | 4 |
| AG-2 | reachability.zone | Reasoning zone |
| AG-2 | reachability.trust_level | Trusted |
| AG-2 | reachability.auth_barriers | 0 |
| AG-2 | reachability.network_boundaries | 1 |
| AG-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| AG-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| AG-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| AG-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| AG-2 | tags |  |
| AG-2 | scored_on | 2026-12-01 |
| AGP-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L |
| AGP-1 | exploitability.known_techniques | 5 |
| AGP-1 | exploitability.attack_complexity | 8 |
| AGP-1 | exploitability.tooling_availability | 2 |
| AGP-1 | exploitability.skill_level | 5 |
| AGP-1 | scalability.scriptability | 5 |
| AGP-1 | scalability.target_scope | 1 |
| AGP-1 | scalability.resource_requirements | 6 |
| AGP-1 | scalability.detection_difficulty | 2 |
| AGP-1 | reachability.zone | Reasoning zone |
| AGP-1 | reachability.trust_level | Trusted |
| AGP-1 | reachability.auth_barriers | 1 |
| AGP-1 | reachability.network_boundaries | 1 |
| AGP-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| AGP-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| AGP-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| AGP-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| AGP-1 | tags |  |
| AGP-1 | scored_on | 2026-12-01 |
| AGP-2 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L |
| AGP-2 | exploitability.known_techniques | 6 |
| AGP-2 | exploitability.attack_complexity | 9 |
| AGP-2 | exploitability.tooling_availability | 3 |
| AGP-2 | exploitability.skill_level | 6 |
| AGP-2 | scalability.scriptability | 6 |
| AGP-2 | scalability.target_scope | 2 |
| AGP-2 | scalability.resource_requirements | 7 |
| AGP-2 | scalability.detection_difficulty | 3 |
| AGP-2 | reachability.zone | Reasoning zone |
| AGP-2 | reachability.trust_level | Trusted |
| AGP-2 | reachability.auth_barriers | 2 |
| AGP-2 | reachability.network_boundaries | 1 |
| AGP-2 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| AGP-2 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| AGP-2 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| AGP-2 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| AGP-2 | tags |  |
| AGP-2 | scored_on | 2026-12-01 |
| AGP-3 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:L/UI:N/S:C/C:H/I:H/A:L |
| AGP-3 | exploitability.known_techniques | 7 |
| AGP-3 | exploitability.attack_complexity | 1 |
| AGP-3 | exploitability.tooling_availability | 4 |
| AGP-3 | exploitability.skill_level | 7 |
| AGP-3 | scalability.scriptability | 7 |
| AGP-3 | scalability.target_scope | 3 |
| AGP-3 | scalability.resource_requirements | 8 |
| AGP-3 | scalability.detection_difficulty | 4 |
| AGP-3 | reachability.zone | Reasoning zone |
| AGP-3 | reachability.trust_level | Trusted |
| AGP-3 | reachability.auth_barriers | 0 |
| AGP-3 | reachability.network_boundaries | 0 |
| AGP-3 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| AGP-3 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| AGP-3 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| AGP-3 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| AGP-3 | tags |  |
| AGP-3 | scored_on | 2026-12-01 |
| LLM-1 | cvss_vector | CVSS:3.1/AV:N/AC:L/PR:N/UI:R/S:C/C:H/I:H/A:N |
| LLM-1 | exploitability.known_techniques | 9 |
| LLM-1 | exploitability.attack_complexity | 3 |
| LLM-1 | exploitability.tooling_availability | 6 |
| LLM-1 | exploitability.skill_level | 9 |
| LLM-1 | scalability.scriptability | 9 |
| LLM-1 | scalability.target_scope | 5 |
| LLM-1 | scalability.resource_requirements | 1 |
| LLM-1 | scalability.detection_difficulty | 6 |
| LLM-1 | reachability.zone | Reasoning zone |
| LLM-1 | reachability.trust_level | Trusted |
| LLM-1 | reachability.auth_barriers | 2 |
| LLM-1 | reachability.network_boundaries | 1 |
| LLM-1 | rationale.cvss | The base score is {{score:cvss_base}} for {{name:component}}. |
| LLM-1 | rationale.exploitability | Public techniques give a mean of {{score:exploitability}}. |
| LLM-1 | rationale.scalability | Repeatable at scale, with a mean of {{score:scalability}}. |
| LLM-1 | rationale.reachability | {{name:zone}} yields {{score:reachability}}, with {{count:auth_barriers}} authentication layers and {{count:network_boundaries}} network boundaries. |
| LLM-1 | tags |  |
| LLM-1 | scored_on | 2026-12-01 |

<!-- tachi-scoring-rules: 2 -->
<!-- tachi-provenance: renderer=render-risk-scores.py; version=4.48.8; input-digest=sha256:26977f2245b04f30084788cd5cdd667b4ed8568f2facc99aa2eca533fb73946d -->
