# Narrative Templates

Reference templates for narrative structure in the tachi threat report. Each section below defines the required elements, structure, and conventions for a specific report section.

The report agent writes its narrative as the fragments and items of a part file, never as markdown. `scripts/assemble-report.py report` writes every heading, table, lead line and fixed sentence around it. In every template below, **the narrative is the agent's and the structure is code's**: where a template names a heading, a table, a list or a count line, code writes it. Every number comes from a slot (`{{count:open}}`, `{{pct:high}}`, `{{band:risk:S-1}}`), every finding ID from `{{finding:S-1}}`, every digit-bearing component or taxonomy ID from `{{name:component:S-1}}` or `{{ref:L3}}`, and no digit appears outside a slot.

---

## Executive Summary (Section 1)

Write the Executive Summary's fragments (`risk_posture`, `top_threats`, `key_recommendations` and optionally `compliance`) for Section 1 of the report. This section communicates risk posture to non-technical stakeholders. Maximum ~500 words across the fragments.

### 5 Required Elements

1. **Risk Posture** (1-2 sentences): Summarize the overall security health of the system. State the total finding count, risk distribution (Critical/High/Medium/Low), and an overall assessment, each count through a slot (`{{count:open}}`, `{{count:critical}}`). Acknowledge what is working well alongside concerns.

2. **Top 3-5 Threats by Business Impact**: Select the most consequential threats from the findings. Rank by business impact (not just risk level) -- a High finding on a payment system may matter more than a Critical finding on a non-production component. For each threat: state the component, the risk, and why it matters to the business in plain language.

3. **Key Recommendations**: Provide 3-5 actionable recommendations. State what to do, not how to do it (implementation details belong in the Remediation Roadmap). Recommendations should be understandable by a board member without security expertise.

4. **Compliance Relevance**: Map findings to applicable compliance frameworks where relevant:
   - SOC2 Trust Services Criteria (CC6.1 access controls, CC7.2 system monitoring, etc.)
   - ISO 27001 control mapping (A.9 access control, A.12 operations security, etc.)
   - CWE identifiers from finding `references` field
   - OWASP references from finding `references` field
   Only include mappings where the finding's `references` field contains relevant identifiers. Do not fabricate compliance mappings.

5. **Remediation Timeline by Priority Tier** (code writes it; the agent writes no fragment for it): code prints one line for each risk level that has open findings, from the run's counts:
   - **Immediate** (Critical findings): Address before next deployment
   - **Short-term** (High findings): Address within current development cycle
   - **Medium-term** (Medium findings): Schedule for next planning cycle
   - **Backlog** (Low/Note findings): Track for future consideration

---

## Architecture Overview (Section 2)

Write the Architecture Overview's two fragments, `system_context` and `trust_boundaries`, for Section 2 of the report. This section derives system context from the `threats.md` Section 1 and 2 tables that the units carry.

### System Context (from Section 1: System Overview)

Extract and present in narrative form:
- **Components**: List all components from the Components table with their DFD element types and descriptions. Group by function (e.g., "user-facing services," "data stores," "external integrations").
- **Data Flows**: Describe key data movement patterns between components. Highlight flows that cross trust boundaries.
- **Technologies**: Note the technology stack identified in the Technologies table.

Present this as a narrative paragraph, not as raw tables. The audience is a non-technical reader who needs to understand what the system does and how data moves through it. A component name that carries a digit can't be a slot in these fragments, so write it without the digit or describe it by its role.

### Trust Boundary Summary (from Section 2: Trust Boundaries)

Extract and present:
- **Trust Zones**: Describe each zone and what components it contains.
- **Boundary Crossings**: Explain which data flows cross trust boundaries and what security controls are in place.
- Highlight any crossings without documented controls -- these are areas of concern.

If `threats.md` Section 2 contains the note "No trust boundaries were identified in the architecture input," state this in the Architecture Overview and note that the absence of explicit boundaries is itself a finding worth considering.

---

## Threat Analysis (Section 3)

### Per-Category Subsection Headers

Code writes the eight subsection headings, `3.1` to `3.8`, on every run, and a category with no findings gets the sentence "No {category} threats were identified in this threat model." The agent writes each category's overview (`category.<key>`), its narrated findings' items and, in a large run, its summary (`summary.<key>`). The subsections are:
- 3.1 Spoofing (S-*)
- 3.2 Tampering (T-*)
- 3.3 Repudiation (R-*)
- 3.4 Information Disclosure (I-*)
- 3.5 Denial of Service (D-*)
- 3.6 Elevation of Privilege (E-*)
- 3.7 Agentic Threats (AG-*)
- 3.8 LLM Threats (LLM-*)

Each category's narrated findings are the units of the `threat_analysis` part, in S-2 order. The assembler places them under their category.

### Per-Finding Narrative Pattern

Code writes each narrated finding's **lead line** (the finding's ID, component, MAESTRO layer, likelihood, impact and risk level, and its status in a baseline run), so the narrative does not repeat it as a list. For each finding, the narrative provides:
1. **Finding reference**: Cite the finding ID through a `finding` slot (e.g., `{{finding:S-1}}`), never as typed text
2. **MAESTRO layer context**: On first mention of each finding, include its MAESTRO architectural layer from the `maestro_layer` field of its `category_row`, through a `ref` slot. Integrate naturally into the sentence — for example: "`{{finding:S-1}}` targets the Agent Framework layer (`{{ref:L3}}`), where..." or "Operating at the Data Operations layer (`{{ref:L2}}`), `{{finding:T-3}}` exploits...". Every finding MUST include its MAESTRO layer on first reference.
3. **Component annotation**: Name the affected component, through `{{name:component:S-1}}` when its name carries a digit
4. **Threat description**: Explain the threat in context -- what could happen, how, and why it matters
5. **Risk context**: State the risk level through a `band` slot (`{{band:risk:S-1}}`) when the narrative needs it. Likelihood and impact are in the lead line
6. **Mitigation summary**: Reference the recommended mitigation (the full mitigation text appears in the Remediation Roadmap)
7. **Tree summary**: For a Critical or High finding, a one-sentence `tree_summary` of its attack tree's path (at most 300 characters). Code prints it under the finding's heading in Section 5, above the tree

### Progressive Technical Depth Rules

- Start each category subsection with a general overview of the threat class
- Progress from general threats to specific findings
- For Critical and High findings: provide deeper analysis including potential attack scenarios
- For Medium findings: provide standard analysis
- For categories with no findings: code writes the subsection heading with a note: "No {category} threats were identified in this threat model." The agent writes nothing for it

### Large Threat Model Handling (>30 findings)

When the run has more than 30 open findings, the planner applies this rule, so a unit tells the agent which findings are narrated and which are summarized:
- Critical and High findings always receive full individual narrative (an item in the `threat_analysis` part)
- Medium, Low and Note findings are summarized by category rather than individually narrated, in that category's `summary.<key>` fragment
- A summary mentions the findings in aggregate, with the count from a slot (e.g., "`{{count:information_disclosure.low}}` low-severity information disclosure findings were identified affecting logging components")

---

## Cross-Cutting Theme Detection (Section 4)

### 4 Detection Criteria

Scan the findings in your `themes` unit for these patterns:

**(a) Component Convergence**: Multiple findings from different threat agents (different categories) targeting the same component. Example: A component has both a Spoofing finding (`{{finding:S-1}}`) and an Agentic finding (`{{finding:AG-2}}`), suggesting it is a high-risk nexus.

**(b) Mitigation Similarity**: Similar mitigation recommendations appearing across different threat categories. Example: Multiple findings recommend "implement input validation" -- this suggests a systemic input handling gap rather than isolated issues.

**(c) Attack Chain Formation**: Findings where one finding's impact enables another finding's precondition. Example: An Information Disclosure finding (`{{finding:I-1}}`) leaks credentials that enable a Spoofing finding (`{{finding:S-2}}`). These form logical attack chains that are more severe than either finding alone.

**(d) Component Cluster Density**: Components with disproportionately high finding counts relative to other components. If one component has significantly more findings than the system average, it represents a concentration of risk.

### Theme Presentation

For each identified theme, write a `theme.<n>.title` fragment (at most 120 characters) and a `theme.<n>.body` fragment (at most 2,000), numbered from 1 with no gap, at most six themes. Code writes the heading `### Theme <n>: <title>` and the body under it. The title is a descriptive name (e.g., "Concentrated Risk in the Agent Orchestrator", with no digit). The body holds:
1. **Description**: Explain the pattern and why it matters
2. **Contributing findings**: Cite all finding IDs that contribute to this theme through `finding` slots (e.g., "Contributing findings: `{{finding:S-1}}`, `{{finding:AG-2}}`, `{{finding:LLM-3}}`"). Code's appendix uses these citations
3. **Affected components**: List components involved
4. **Synthesized recommendation**: A higher-level recommendation that addresses the systemic issue

### Minimum Thresholds

- Report at least 1 theme when the threat model has >5 findings on any single component
- Do not report themes with fewer than 2 contributing findings
- If no themes are detected (unlikely for models with >10 findings), write no theme fragment. Code then writes the template's note, "No cross-cutting themes identified. All findings represent independent threats without shared patterns across agent categories."

---

## Language Rules

These rules apply to all narrative sections of the report:

- Define every acronym on first use (e.g., "STRIDE (Spoofing, Tampering, Repudiation, Information Disclosure, Denial of Service, Elevation of Privilege)")
- No jargon without explanation
- Write for a CISO presenting to a board -- authoritative but accessible
- Use active voice
- Every number comes from a slot, and no digit stands outside one: write terms that carry digits (versions, ports) without their digits

---

## Remediation Roadmap (Section 7)

The roadmap's table is code's. The agent writes one item for each roadmap row (`finding_id`, `effort`, `dependencies`), and code copies the Finding ID, Component and Mitigation cells from Section 7 of `threats.md`. The agent writes no table, introduction or tier legend.

### Priority Ordering

Code lists all findings in strict priority order by risk level (the agent does not order anything):

| Priority Tier | Risk Level | Timeline Guidance | Action |
|--------------|-----------|-------------------|--------|
| Immediate | Critical | Address before next deployment | Block release until resolved |
| Short-term | High | Address within current development cycle | Schedule in current sprint/iteration |
| Medium-term | Medium | Schedule for next planning cycle | Add to backlog with priority |
| Backlog | Low / Note | Track for future consideration | Document and revisit periodically |

Within the same priority tier, code groups findings by **component**, then by their order in `threats.md`. This enables project managers to assign related items to the same team or developer.

### Roadmap Item Format

Code presents each item as a row in a structured table:

| Finding ID | Component | Mitigation | Effort | Dependencies |
|------------|-----------|------------|--------|--------------|
| AG-1 | LLM Agent Orchestrator | {mitigation text from threats.md -- preserved verbatim} | High | Requires tool risk classification framework |
| AG-2 | MCP Tool Server | {mitigation text} | Medium | Depends on AG-1 risk tier implementation |

**Field rules**:
- **Finding ID**: Code's. The exact ID from `threats.md` (e.g., AG-1, S-1, LLM-3)
- **Component**: Code's. The exact component name from `threats.md`, with no renaming or abbreviation
- **Mitigation**: Code's. The mitigation text from `threats.md` Section 7 (Recommended Actions), verbatim, so the roadmap item is traceable back to the original finding
- **Effort**: The agent's item key `effort`: `Low`, `Medium` or `High` -- see Effort Estimation below
- **Dependencies**: The agent's item key `dependencies`: any prerequisites, related findings, or implementation ordering constraints, in at most 400 characters, citing findings through `finding` slots. If there are no dependencies, the agent writes `null` and code prints "None". For a correlation group's row, code begins the cell with `Correlated: <member IDs> (<group>).`, and the agent writes only the rest

### Section Introduction

Code writes a brief introduction before the table, from the rows: the number of remediation items, the rows per priority tier, and the most impacted component (the component with the most open findings, ties broken by name). The agent writes no introduction.

### Effort Estimation Heuristics

Assign a qualitative effort estimate (Low / Medium / High) to each roadmap item based on the mitigation's implementation complexity. For a correlation group's row, estimate the combined scope of the group's mitigations.

| Effort | Characteristics | Examples |
|--------|----------------|----------|
| **Low** | Configuration changes, parameter tuning, enabling existing features, policy updates | Enable rate limiting on existing API gateway; adjust token budget caps; update logging verbosity; add TLS certificate pinning configuration |
| **Medium** | New validation logic, access control additions, monitoring implementation, new middleware, schema changes | Implement input validation on tool call parameters; add role-based access control checks; deploy query pattern analysis; add document-level access controls to knowledge base |
| **High** | Architectural changes, new components, protocol redesign, new frameworks, cross-cutting infrastructure | Implement tool risk-tier classification framework; build human-in-the-loop approval workflow; deploy structured prompt template system with boundary enforcement; implement provenance tracking across RAG pipeline |

**Assessment Rules**:
1. **Assess based on mitigation text**: Use the mitigation description from `threats.md` to determine effort. Do not infer additional work beyond what the mitigation states.
2. **Compound mitigations**: If a single finding's mitigation lists multiple actions (separated by semicolons or "and"), assess effort based on the **highest-effort individual action**.
3. **Architectural indicators**: Keywords suggesting High effort: "implement framework," "redesign," "new component," "pipeline," "workflow system," "classification framework," "provenance tracking."
4. **Configuration indicators**: Keywords suggesting Low effort: "configure," "enable," "set," "adjust," "update parameter," "add to allowlist."
5. **Do not estimate time**: Never convert effort levels to hours, days, or sprints. Effort is relative complexity only.

---

## Agentic Pattern Analysis Template

Code writes the Agentic Pattern Analysis as a conditional section of the report, and the agent writes one narrative fragment for each pattern (`pattern.<value>`) and, for multi-pattern findings, one `multi` fragment. The section is placed after Cross-Layer Attack Chains and before the Remediation Roadmap. Its number is not hardcoded: code numbers the sections present by position, so it is Section 7 whenever it is present, and the roadmap, the appendix and the Delta Summary follow it.

### Conditional Rendering Gate

The planner plans an `agentic_patterns` part only when an open finding carries a non-`none` pattern. When the run has none, there is no part, and code emits no heading, no placeholder and no announcement: the section is simply omitted from the report.

### Subsection Structure

One subsection per canonical pattern with a non-zero finding count, from the plan's `pattern.<value>` units. Each subsection is assembled in the following order, and the agent writes only the third element:

1. **Pattern name and canonical definition** (code: level 3 heading + 1 sentence): The pattern name as a level 3 heading, followed by the 1-sentence canonical definition, copied by code from `.claude/skills/tachi-shared/references/maestro-agentic-patterns-shared.md`.

2. **Severity counts** (code: single inline line): Rendered as `Critical: N | High: N | Medium: N | Low: N` on its own line, with all four tiers even when some counts are zero (consistent shape across subsections).

3. **Manifestation narrative** (the agent: a 100-200 word paragraph, in the `pattern.<value>` fragment): Describe how this pattern manifests in THIS specific architecture. Name the components involved, the coordination or state mechanism that enables the pattern, and the business impact. Use finding descriptions as raw material; do not simply restate individual findings. Cite findings through `finding` slots.

4. **Impacted findings list** (code: single line): Rendered as `Impacted findings: <comma-separated IDs>`, in the order the findings appear in Sections 3 and 4 of `threats.md`.

### Subsection Ordering Rules

Code orders the subsections. The agent's fragments carry no order.

1. **Primary sort**: max severity descending (Critical > High > Medium > Low > Note)
2. **Secondary sort**: finding count descending
3. **Tertiary sort**: pattern enum order — `agent_collusion` < `emergent_behavior` < `temporal_attack` < `trust_exploitation` < `communication_vulnerability` < `resource_competition`

> **Note on tertiary tiebreaker**: Cross-Layer Attack Chains use `chain_id` alphabetic order as their tertiary tiebreaker. Agentic Pattern Analysis uses pattern enum order as its tertiary tiebreaker. The divergence is deliberate because pattern enum order is a **meaningful semantic ordering** (CSA MAESTRO canonical pattern order: agent_collusion → emergent_behavior → temporal_attack → trust_exploitation → communication_vulnerability → resource_competition — reflects CSA's category grouping from collaboration-originated threats to resource-competition threats), whereas `chain_id` alphabetic is an **arbitrary uniqueness tiebreaker** (chain IDs are sequential IDs with no semantic ordering). Do NOT homogenize the two tertiary rules — the divergence preserves meaningful ordering per pattern context.

### Suppression Rules

- **Zero-finding subsections**: The planner plans no unit for a pattern with no findings, so no subsection is rendered, with no heading and no "No findings in this pattern" line.
- **Full section**: Omitted when no finding carries a non-`none` pattern. See the Conditional Rendering Gate above.

### Multi-Pattern Findings Subsection

When at least one finding has `agentic_pattern: multiple`, the plan holds a `multi` unit, and code renders a dedicated "Multi-Pattern Findings" subsection as the **first** subsection of the Agentic Pattern Analysis (before any per-pattern subsection). The heading, `### Multi-Pattern Findings`, is code's (no canonical definition line, no severity counts line).

The agent's `multi` fragment (at most 3,000 characters) is plain prose: a one- or two-sentence introduction explaining that these findings exemplify two or more patterns equally, then one sentence for each multi-pattern finding that cites it through a `finding` slot and names its patterns in words, e.g.:

```
`{{finding:AG-1}}` combines collusion over the shared message bus with delayed activation through persistent memory.
```

Multi-pattern findings are listed only here, and code excludes them from the per-pattern impacted-findings lines.

### Chain-Membership Cross-Reference Format

A pattern narrative MAY mention a Cross-Layer Attack Chain in prose, but the unit carries no chain membership and no slot resolves a chain ID, so write about a chain only in words and never by its ID.

> **FR-008 independence invariant**: The threat-report agent MUST NOT modify `attack-chains.md` when it writes a pattern narrative. Pattern data placement is confined to the finding IR and `threats.md`; the chain artifact remains independent.

### Example Subsection

The assembled form, as a reader sees it. The third paragraph is the agent's fragment, with its slots resolved:

```
### Agent Collusion

Multiple compromised agents coordinating to achieve malicious objectives (DDoS, info gathering, policy circumvention).

Critical: 1 | High: 2 | Medium: 0 | Low: 0

The LLM Agent Orchestrator and Specialist Agent communicate over the shared message bus, enabling a compromised Orchestrator to recruit the Specialist Agent as an unwitting accomplice in data exfiltration. Controls addressing this pattern require inter-agent coordination throttles rather than per-component input validation.

Impacted findings: F-12, AGP-01, AG-3
```

---

## Section 5 Delta Annotations

Code writes Section 5, including the delta annotations, so neither the report agent nor the tree agents write one. When a baseline exists, `assemble-report.py report` annotates each tree's inline Section 5 content to indicate its provenance, from the merged manifest's per-tree `action`. These annotations help readers understand whether a tree reflects current fresh analysis or was carried forward from the prior run.

### Regenerated Trees

When a tree was freshly generated, because the findings changed since the baseline (Rule 2) or because Rule 3 reconciliation found the fresh version materially different from the baseline, code adds the following annotation immediately after the Mermaid block:

> _Context changed since baseline — attack tree regenerated._

Code applies it to every tree whose `action` is not `carried_forward`: `generated_fresh` (for NEW or UPDATED findings, and for an UNCHANGED finding whose baseline has no tree) or `regenerated` (for UNCHANGED findings where Rule 3 found the fresh tree materially different).

### Carried-Forward Trees

When a tree was carried forward verbatim from the baseline (Rule 1, or a Rule 3 structural-similarity match on an UNCHANGED finding), code adds the following annotation immediately after the Mermaid block:

> _Unchanged from baseline ({baseline_date})._

Where `{baseline_date}` is the ISO date from the `baseline.date` frontmatter field of `threats.md` (e.g., `2026-03-15`). Code applies it when the manifest records the per-tree `action` as `carried_forward`.

### No Baseline (First Run)

When no baseline exists (first run or baseline directory missing), code omits delta annotations entirely. Trees are presented without provenance context — the absence of a baseline is already conveyed by the frontmatter `baseline_source: null` and the absence of a Delta Summary section.

### Example Inline Block

```
### S-1: Credential Theft via Session Hijacking

**Risk Level**: Critical | **Component**: API Gateway | **Status**: UNCHANGED

One-sentence summary of the attack path (the report agent's `tree_summary`).

```mermaid
flowchart TD
    ...
```

> _Unchanged from baseline (2026-03-15)._
```

### Ordering with Annotations

Delta annotations do not affect ordering. Trees follow the merged manifest's order: Critical findings before High findings, alphabetical by finding ID within each severity tier. Carried-forward and regenerated trees are interleaved by severity and alphabetical order, not grouped by provenance.

<!-- tachi-reference-check: 109f9279 -->
