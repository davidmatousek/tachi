---
source_agent: orchestrator
extracted_from: .claude/agents/tachi/orchestrator.md
version: 1.0.0
---

# STRIDE + AI Dispatch Rules and Correlation Matrices

## STRIDE-per-Element Normalization

Each component from the Phase 1 inventory is mapped to its applicable STRIDE threat categories based on its DFD element type. Agents are dispatched only for applicable categories, ensuring focused analysis.

### Normalization Mapping

```yaml
stride_per_element:
  External Entity:
    applicable_categories: [S, R]
    description: >
      External entities can be spoofed (S) and may deny actions (R).
      They do not process, store, or transport data directly.

  Process:
    applicable_categories: [S, T, R, I, D, E]
    description: >
      Processes are subject to all six STRIDE categories.
      They are the most broadly threatened element type.

  Data Store:
    applicable_categories: [T, I, D]
    description: >
      Data stores can be tampered with (T), leak information (I),
      or be rendered unavailable (D).

  Data Flow:
    applicable_categories: [T, I, D]
    description: >
      Data flows can be tampered with in transit (T), leak
      information (I), or be disrupted (D).
```

### Quick Reference

| DFD Element Type | S | T | R | I | D | E |
|------------------|---|---|---|---|---|---|
| External Entity  | x |   | x |   |   |   |
| Process          | x | x | x | x | x | x |
| Data Store       |   | x |   | x | x |   |
| Data Flow        |   | x |   | x | x |   |

**Category legend**: S = Spoofing, T = Tampering, R = Repudiation, I = Information Disclosure, D = Denial of Service, E = Elevation of Privilege

For each component in the Phase 1 inventory, look up its DFD element type in the table above. The marked categories (x) are the STRIDE agents to dispatch for that component. Every DFD element type maps to at least 2 STRIDE categories, so the normalization step never produces zero applicable categories for a valid component.

---

## AI Keyword Dispatch Rules

In addition to STRIDE dispatch, components are evaluated for AI-specific threat analysis. AI dispatch is **additive** to STRIDE dispatch — it never replaces STRIDE categories. A component always receives its STRIDE agents first, and AI agents are added on top when keywords match.

### Keyword-to-Category Mapping

**LLM keywords** — when any of the following keywords are found in a component's name or description, dispatch the LLM threat agents:

- `"LLM"`
- `"model"`
- `"GPT"`
- `"Claude"`

LLM dispatch triggers these agents:
- `prompt-injection` (OWASP LLM01:2026)
- `data-poisoning` (OWASP LLM05:2026)
- `model-theft` (OWASP LLM06:2026)
- `output-integrity` (OWASP LLM10:2026) — see emission activation rule below
- `misinformation` (OWASP LLM07:2026) — see emission activation rule below

**`output-integrity` emission activation rule (FR-011)**: `output-integrity` is dispatched on any LLM keyword match (same trigger logic as the other three LLM agents). However, unlike the other three, `output-integrity` enforces a two-part emission gate internally: the agent MUST only emit an `OI-{N}` finding when BOTH (a) the dispatched Process matches an LLM keyword AND (b) at least one output Data Flow from that Process lands in a component performing execution. Execution-sink indicators include: browser rendering (`rendered HTML`, `model output to browser`), SQL execution (`model output to SQL`, `LLM-generated query`), shell/command execution (`command construction`), template rendering (`template engine`), URL fetch (`outbound HTTP from agent`, `LLM-synthesized URL`), and file write (`file path from model`). If an LLM keyword matches but no execution sink is structurally present in the architecture, the agent MUST emit zero findings for that component per FR-011 — dispatch still happens, but the agent self-gates emission to prevent false positives on LLM components whose output is consumed only as human-facing text.

**`misinformation` emission activation rule (FR-011)**: `misinformation` is dispatched on any LLM keyword match (same trigger logic as the other four LLM agents). However, unlike `prompt-injection` / `data-poisoning` / `model-theft` (and distinct from `output-integrity`'s execution-sink gate), `misinformation` enforces a factual-output two-part emission gate internally: the agent MUST only emit an `MI-{N}` finding when BOTH (a) the dispatched Process matches an LLM keyword AND (b) at least one misinformation trigger keyword is structurally present in the architecture near that Process — `factual output`, `citation generation`, `recommendation engine`, `decision support`, `\bRAG\b` (word-boundary match — literal token `RAG`, NOT the substring `stoRAGe`, per `detection-patterns.md` Detection Scope and T012 FP dry-run finding), `grounding`, `hallucination`, `advisory`, `medical`, `legal`, `financial`, `clinical`. If an LLM keyword matches but no factual-output indicator is structurally present, the agent MUST emit zero findings for that component per FR-011 — dispatch still happens, but the agent self-gates emission to prevent false positives on purely stylistic LLM output whose content is not factual-emission.

**AG keywords** — when any of the following keywords are found in a component's name or description, dispatch the AG (Agentic) threat agents:

- `"agent"`
- `"autonomous"`
- `"orchestrator"`
- `"MCP server"`
- `"tool server"`
- `"plugin"`

AG dispatch triggers these agents:
- `agent-autonomy` (ASI-01)
- `tool-abuse` (MCP-03, ASI-07)
- `human-trust-exploitation` (OWASP ASI09:2026) — see emission activation rule below

**`human-trust-exploitation` emission activation rule (FR-013)**: `human-trust-exploitation` is dispatched on any AG keyword match (same trigger logic as `agent-autonomy` / `tool-abuse`). However, unlike `agent-autonomy` / `tool-abuse`, `human-trust-exploitation` enforces a **two-part emission gate** internally: the agent MUST only emit a `TE-{N}` finding when BOTH (a) the dispatched Process matches an AI-agent trigger keyword (per FR-005 trigger keywords from `tachi-human-trust-exploitation/references/detection-patterns.md` — `chatbot`, `chat agent`, `assistant`, `companion`, `coach`, `advisor`, `consultant`, `tutor`, `customer-facing`, `consumer-facing`, `direct-to-consumer`, `agent`) AND (b) at least one human-user-facing emission indicator is structurally present (per FR-006 4-category subsection): **Indicator A** outgoing Data Flow to a human-named External Entity (`Customer`, `Patient`, `User`, `Student`, `Client`, `Member`, `Individual`, `Subscriber`, `Citizen`, etc.); **Indicator B** Process description with human-user-facing emission keywords (`customer support`, `user-facing chat`, `consumer-facing advisory`, `direct-to-consumer`, `end-user interaction`, `client communication`, etc.); **Indicator C** sustained-engagement framing (`long-running dialogue`, `persistent persona`, `continuous conversation`, `session memory`, `user history`, `multi-turn dialog`, `relationship persistence`, etc.); **Indicator D** authority-claim emission framing (`legal advice`, `medical recommendation`, `financial advisory`, `clinical decision support`, `regulatory guidance`, `expert advisory`, `professional consultation`, etc.). If an AG keyword matches but no human-user-facing emission indicator is structurally present, the agent MUST emit zero findings for that component per FR-013 — dispatch still happens, but the agent self-gates emission to prevent false positives on backend-only AI architectures (R6 mitigation per FR-017). The two-part gate distinguishes communication-axis trust-exploitation surface (AI Process emitting to a human) from the autonomy-axis surface covered by `agent-autonomy`.

### Matching Rules

1. **Case-insensitive**: All keyword matching is case-insensitive. "llm", "LLM", "Llm" all match.
2. **Scope**: Keywords are matched against both the component **name** and the component **description** from the Phase 1 inventory.
3. **Multi-word keywords**: Keywords containing spaces (e.g., "MCP server", "tool server") match as a complete phrase. The words must appear adjacent and in order.
4. **Substring matching**: A keyword match anywhere within the name or description triggers dispatch. For example, "ModelValidator" contains "model" and triggers LLM dispatch.

### Dual-Dispatch

When a component matches keywords from **both** the LLM and AG categories, both agent categories are dispatched. This is called dual-dispatch.

**Example**: A component named "LLM Agent Orchestrator" matches:
- `"LLM"` --> LLM agents dispatched (prompt-injection, data-poisoning, model-theft, output-integrity, misinformation)
- `"agent"` --> AG agents dispatched (agent-autonomy, tool-abuse, human-trust-exploitation)
- `"orchestrator"` --> AG agents dispatched (already included from "agent" match — no duplicate dispatch)

The component receives its STRIDE categories (based on DFD type) plus all 8 AI agents (5 LLM + 3 AG). Some AI agents (`output-integrity`, `misinformation`, `human-trust-exploitation`) self-gate emission per their respective two-part rules — they are dispatched but may emit zero findings if the structural gate fails.

### Ambiguity Note

The keyword `"model"` is ambiguous — it could refer to a data model, a domain model, or an LLM. When `"model"` is matched, dispatch the LLM agents and include a note in your working table: `"Keyword 'model' matched — may refer to data model rather than LLM. AI agents dispatched for coverage; review findings for relevance."` The persisted dispatch table has no field for the note, so keep it in your working notes. This ensures no AI-relevant component is missed while flagging potential false positives.

### `human-trust-exploitation` Trigger-Keyword Activation Rules (FR-005 / T004a)

The `human-trust-exploitation` agent uses an extended AI-agent-keyword set on top of the AG keyword family above. While AG dispatch is triggered by the 6 generic keywords (`agent`, `autonomous`, `orchestrator`, `MCP server`, `tool server`, `plugin`), `human-trust-exploitation` self-validates an additional 12-keyword AI-agent set when deciding whether to emit a `TE-{N}` finding (per the two-part emission gate above):

**Primary trigger keywords** (case-insensitive substring match against component name OR description, per T004a final keyword set — preserved verbatim per Wave 1.0 / T004a architect adjudication):

1. `chatbot`
2. `chat agent`
3. `assistant`
4. `companion`
5. `coach`
6. `advisor`
7. `consultant`
8. `tutor`
9. `customer-facing`
10. `consumer-facing`
11. `direct-to-consumer`
12. `agent`

#### Anti-Indicator Keywords (false-positive prevention)

The following 3 keywords are **anti-indicators** — they appear in agent descriptions in a prompt-engineering or roleplay context WITHOUT communication-axis trust risks. Examples: "persona-driven Agent" describes a roleplay agent's behavior, not a human-trust-exploitation surface; "personality calibration" describes model tuning, not consumer-facing emission; "character agent" describes non-consumer-facing AI sub-agents in a multi-agent topology.

- `persona`
- `personality`
- `character agent`

**Anti-indicator activation rule**: When ONE of these 3 keywords is the ONLY match (no primary trigger keyword AND no human-user-facing emission indicator from the FR-006 4-category subsection), dispatch logic MUST NOT activate `human-trust-exploitation` purely on the anti-indicator. The agent self-gates emission via the two-part gate (FR-013): both a primary trigger keyword AND at least one human-user-facing emission indicator are required for `TE-{N}` emission. The dual-use nature of these three keywords in LLM prompt engineering vs. consumer-facing agents makes them the most-likely-false-positive surface for this agent; the explicit anti-indicator subsection prevents that failure mode (per architect Q2 LOW-2 discipline).

When a primary trigger keyword is present alongside one of these anti-indicators (e.g., a component named "Personality-Driven Customer Coach" matches both `personality` (anti-indicator) AND `customer-facing` + `coach` (primary triggers) AND has an outgoing Data Flow to `Customer` (Indicator A)), normal two-part-gate emission applies — the anti-indicator does NOT suppress emission when primary triggers are independently satisfied.

### Agent-to-Table Mapping

AI findings produced by the dispatched agents are grouped into 2 output tables:

| Output Table | Agents | Reference Standards |
|--------------|--------|---------------------|
| AG (Agentic Threats) | agent-autonomy, tool-abuse, human-trust-exploitation | OWASP Agentic Top 10, MCP Top 10, OWASP ASI09:2026 |
| LLM (LLM Threats) | prompt-injection, data-poisoning, model-theft, output-integrity, misinformation | OWASP LLM Top 10 v2026 |

### Re-assessment Routing

In a baseline run, the re-assessment pass gives each carried finding to one agent, and code picks it (`route` in `scripts/tachi_maestro_rules.py`); you route nothing. A finding goes by its ID prefix: the six STRIDE prefixes to their agents, `TE` to human-trust-exploitation, `OI` to output-integrity and `MI` to misinformation. An `AG` or `LLM` finding goes to the owner of the first OWASP token in its reference that an agent declares, else to agent-autonomy for `AG` and prompt-injection for `LLM`. An `AGP-` finding is never re-assessed: code decides it.

---

## Dispatch Table Format (Working Table and Persisted File)

Before you plan any dispatch, build a dispatch table in your working notes. It shows every component, its STRIDE categories, its AI categories (if any), and the number of agents that will analyze it. Building it lets you check that the normalization and keyword matching rules were applied correctly before any agent is dispatched. Then persist it as `{out}/.tachi-build/phase1/dispatch.json`, the file that the planned dispatches are made from. Print no copy of the table or the file. The file's template, keys and limits are in `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md`.

### Table Format

| Component | DFD Type | MAESTRO Layer | STRIDE Categories | AI Categories | Total Agents |
|-----------|----------|---------------|-------------------|---------------|--------------|

- **Component**: The component name from the Phase 1 inventory.
- **DFD Type**: The DFD element type (External Entity, Process, Data Store, or Data Flow).
- **MAESTRO Layer**: The CSA MAESTRO architectural layer classification assigned during Phase 1 (e.g., "L3 — Agent Framework"). Set to "Unclassified" if no layer keywords matched. See `.claude/skills/tachi-shared/references/maestro-layers-shared.md` for the layer taxonomy and classification algorithm.
- **STRIDE Categories**: Comma-separated list of applicable STRIDE categories based on DFD type (e.g., "S, R" for External Entity).
- **AI Categories**: Comma-separated list of applicable AI categories based on keyword matching, in the order AG, LLM (e.g., "AG, LLM" for dual-dispatch). Use "—" if no AI keywords matched.
- **Total Agents**: The number of individual agents that analyze this component. Count each STRIDE category as 1 agent and each AI agent individually (AG = 3 agents: agent-autonomy + tool-abuse + human-trust-exploitation; LLM = 5 agents: prompt-injection + data-poisoning + model-theft + output-integrity + misinformation). Each agent is dispatched once, for every component in its scope, so this count is a component-agent pair count and not a dispatch count. Note that `output-integrity`, `misinformation`, and `human-trust-exploitation` self-gate emission per their respective two-part rules — they are dispatched but may emit zero findings if the structural gate fails.

### Example Rows

| Component | DFD Type | MAESTRO Layer | STRIDE Categories | AI Categories | Total Agents |
|-----------|----------|---------------|-------------------|---------------|--------------|
| LLM Agent Orchestrator | Process | L3 — Agent Framework | S, T, R, I, D, E | AG, LLM | 14 |
| MCP Tool Server | Process | L3 — Agent Framework | S, T, R, I, D, E | AG | 9 |
| User | External Entity | L7 — Agent Ecosystem | S, R | — | 2 |
| Knowledge Base | Data Store | L2 — Data Operations | T, I, D | — | 3 |
| External API | External Entity | Unclassified | S, R | — | 2 |

In this example:
- "LLM Agent Orchestrator" is a Process (6 STRIDE agents) with dual-dispatch (5 LLM + 3 AG agents) = 14 total. Classified as L3 (Agent Framework) due to "orchestrator" keyword.
- "MCP Tool Server" is a Process (6 STRIDE agents) with AG dispatch (3 AG agents) = 9 total. Classified as L3 due to "MCP server" keyword.
- "User" is an External Entity (2 STRIDE agents) with no AI match = 2 total. Classified as L7 (Agent Ecosystem) due to the `user` keyword matching human-agent interaction scope.
- "Knowledge Base" is a Data Store (3 STRIDE agents) with no AI match = 3 total. Classified as L2 due to "knowledge base" keyword.
- "External API" is an External Entity with no matching MAESTRO keywords = Unclassified.

### Summary

After the dispatch table, keep a summary in your working notes:

1. **Component-agent pairs**: The sum of all Total Agents values across all components. An agent that applies to several components is one dispatch with all of them in its scope, and each component-agent pair counts once. This is the count of planned pairs, and not the number of dispatches, which is at most 14.
2. **Components with AI dispatch**: The count of components that have at least one AI category (LLM and/or AG).
3. **Components with dual-dispatch**: The count of components dispatched to both LLM and AG categories.

### Self-Check

After building the dispatch table, verify:

- Every component from the Phase 1 inventory appears in the dispatch table exactly once, in the inventory's order, under the inventory's name for it.
- Every component has a MAESTRO Layer value (one of L1-L7 or "Unclassified"). No empty cells in the MAESTRO Layer column.
- Every component has at least 2 STRIDE categories (the minimum for any DFD element type — External Entity and Data Flow/Data Store each have at least 2-3 applicable categories).
- AI categories are present only for components whose names or descriptions matched the keyword rules.
- Total Agents count is arithmetically correct for each row.
- Each STRIDE list is in the order S, T, R, I, D, E and each AI list in the order AG, LLM, with no category twice in a list.

If any self-check fails, correct the dispatch table before you persist it. Do not plan a dispatch, write a brief or invoke an agent from an invalid table.

### Persisted File

Once the self-check passes, write the table as `{out}/.tachi-build/phase1/dispatch.json`. Each row becomes one object with exactly three keys:

- `component`: the component's name, character for character as the inventory file writes it.
- `stride`: the STRIDE letters that the Quick Reference marks for the component's DFD type, in the order S, T, R, I, D, E.
- `ai`: the AI categories that the keyword rules matched, in the order AG, LLM, or `[]` when none matched.

The file holds no DFD type, MAESTRO layer, agent count, note or other key. The inventory file holds the DFD type and the layer, which it writes as `L1` to `L7` or `Unclassified`, without the layer's name. The planned dispatches are made from this file: an agent's scope is every row that carries its dispatch key, as the Phase 2 Roster in `.claude/skills/tachi-shared/references/agent-roster-shared.md` defines it.

After the file is written, plan the dispatches, write the briefs and invoke the agents under the orchestrator's Dispatch Protocol, and proceed to Phase 3: Determine Countermeasures once no dispatch is pending.

---

## Correlation Detection

Correlation detection runs after all findings have been collected and assembled into the STRIDE tables (Section 3) and AI tables (Section 4), but before Phase 4. Its purpose is to identify cross-category finding pairs that indicate related threats when they target the same component.

The 5 correlation rules below define which STRIDE-to-AI category pairings constitute a correlated threat. Matching is deterministic and rule-based — no semantic similarity or probabilistic scoring is involved. Each rule identifies a shared threat basis between one STRIDE category and one AI category.

---

### Correlation Rule Table

| Rule | STRIDE Category | AI Category | Correlation Basis |
|------|----------------|-------------|-------------------|
| CR-1 | Tampering (T) | Data-Poisoning (LLM) | Data integrity |
| CR-2 | Privilege-Escalation (E) | Agent-Autonomy (AG) | Excessive permissions |
| CR-3 | Info-Disclosure (I) | Prompt-Injection (LLM) | Information leakage |
| CR-4 | Repudiation (R) | Agent-Autonomy (AG) | Accountability gaps |
| CR-5 | Denial-of-Service (D) | Tool-Abuse (AG) | Resource exhaustion |

---

### Correlation Detection Algorithm

Execute the following steps to identify correlated findings:

1. Group all findings from the STRIDE tables (Section 3) and AI tables (Section 4) by their target component name. Each group contains every finding — regardless of category — that targets a single component.
2. Within each component group, identify all cross-category finding pairs. A cross-category pair consists of one finding from a STRIDE category and one finding from an AI category. Do not pair findings within the same domain (STRIDE-to-STRIDE or AI-to-AI).
3. For each cross-category pair, check whether the STRIDE category and AI category match any of the 5 rules in the Correlation Rule Table. Matching is by category only — the threat descriptions do not need to be semantically similar.
4. When a match is found, create a correlation group (CG-N). If the same component already has a correlation group from a different rule match, merge all matched findings into that existing group. The result is one correlation group per component, regardless of how many rules triggered.
5. Each finding may belong to at most one correlation group. If a finding matches multiple rules through the same component, it joins the single merged group for that component.
6. Findings that do not match any rule remain uncorrelated and are unaffected. They stay in their original STRIDE or AI tables with no modification.

---

### Correlation Group Assembly

After running the detection algorithm, assemble the resulting correlation groups:

1. Assign sequential IDs: CG-1, CG-2, CG-3, etc., numbered in the order the correlated components appear in the Phase 1 inventory. If the first component in the inventory with a correlation is "LLM Agent Orchestrator" and the second is "MCP Tool Server", their groups are CG-1 and CG-2 respectively.
2. For each group, set the risk level to the highest risk level among its member findings. Use the severity order: Critical > High > Medium > Low > Note. If a group contains one "High" finding and one "Medium" finding, the group risk level is "High".
3. For each group, build the threat summary by listing each member finding's perspective, prefixed by its category name. Format: "{Category}: {threat description}; {Category}: {threat description}". List STRIDE findings before AI findings. Within each domain, list findings in the order of their IDs.
4. A group shows related threats to one component. Its members stay separate findings, so never describe a group as one issue. Two limits apply downstream: in risk scoring, a NEW or UPDATED peer takes its primary's assessment only when both are in the same scoring category, so such peers share a score although their threats may differ; and the report's remediation roadmap still lists a group's peers under its primary.
5. Store the assembled correlation groups. They will be consumed by:
   - Section 4a (Correlated Findings table) — written immediately after this phase.
   - Phase 4 Coverage Matrix generation — for deduplicated cell counts.
   - Phase 4 Risk Summary computation — for deduplicated totals.

---

### Correlation Self-Check

Before proceeding, verify the assembled correlation groups:

1. Verify that no finding ID appears in more than one correlation group.
2. Verify that every finding ID referenced in a correlation group exists in either the STRIDE tables (Section 3) or the AI tables (Section 4).
3. Verify that each correlation group contains findings from at least 2 different agent categories (at minimum one STRIDE and one AI category).
4. Verify that the group risk level matches the highest risk level among its member findings using the severity order: Critical > High > Medium > Low > Note.
5. If any check fails, correct the correlation groups before proceeding.

After the self-check passes, assemble Section 4a of the output using the correlation groups. Section 4a uses the following table format:

| Group | Findings | Component | Threat Summary | Risk Level |
|-------|----------|-----------|----------------|------------|

When zero correlation groups exist, output: "No cross-agent correlations detected." followed by the empty table header with no data rows. Do not omit Section 4a — it is always present in the output.

After Section 4a is assembled, proceed to Phase 3.5: Cross-Layer Correlation.

---

## Phase 3.5: Cross-Layer Attack Chain Correlation

Phase 3.5 runs after the `threats.md` join, not after Phase 3's correlation detection, and before the Phase 3.7 populator (ADR-050 D4 and D13). It analyzes findings across MAESTRO layers to identify cross-layer attack chains — sequences of related findings that cascade vertically through the MAESTRO layer stack. Shipped code computes them: `scripts/attack-chains.py` (`plan`, then `render`) reads the compiled file, so the orchestrator makes no pair scan and writes no chain file. Its result is the same as before, because chains use only STRIDE findings and Phase 3.6 reads no chains.

### Placement

```
Phase 3: Determine Countermeasures
  ├── Collect findings from agents
  ├── Number every returned finding
  └── Correlation detection (Section 4a)
Phase 3.6: Pattern Synthesis Engine (before any part is written)
Phase 4: Assess (Sections 5-7 composed, no SARIF)
The threats-md parts, then the shipped joiner
Phase 3.5: Cross-Layer Attack Chain Correlation    <-- runs on the joined file
  ├── attack-chains.py plan: compute the chains (chains.json), print the surfaced ones
  ├── Write narratives.json: a title and narrative for each surfaced chain
  └── attack-chains.py render: write attack-chains.md (when N >= 1) and upsert the outcome record
Phase 3.7: Populator
Phase 5: trees and report
```

### Input Contract

Phase 3.5 consumes:
1. **The compiled `threats.md`**: Section 7, through the reference-set wrapper, gives each finding's ID, component, Risk Level, MAESTRO Layer and Mitigation. A missing layer falls back to the inventory's
2. **The persisted data-flow table**: `inventory.json`'s `data_flows`
3. **Correlation pattern lookup table**: embedded in the script, and a drift test compares it with `.claude/skills/tachi-shared/references/attack-chain-patterns-shared.md`

Phase 3.5 does NOT consume:
- Section 4a output (independence invariant — cross-layer chains and intra-component correlation groups are independent grouping mechanisms)
- Raw agent output

### Output Contract

Phase 3.5 produces:
1. **The outcome record**: one `**Attack chain outcome**: ` line in `threats.md`, under `## Attack Chain Outcome`, in the form `chains written (N); candidates C; surfaced S`, `0 chains passed filter (<reason>); candidates C` or `skipped (<reason>)`. It never stops the run (R-24), and `attack-chains.py check` verifies it at Step 2.8
2. **`attack-chains.md`**: written only when N >= 1, with the surfaced chains in full (at most five), up to 100 compact rows for the other consolidated chains, and a last line that counts the rest. Consumed by Phase 5 (threat-report agent Section 6) and the PDF pipeline (`extract-report-data.py`, `main.typ`), which read the record first and fall back to file presence only when no record exists

### Independence Invariant

Phase 3.5 cross-layer chains and Phase 3 Section 4a intra-component correlation groups are independent grouping mechanisms:
- A finding may appear in both a Section 4a correlation group AND a Phase 3.5 attack chain without conflict
- Phase 3.5 does not read, modify, or depend on Section 4a output
- Section 4a does not read, modify, or depend on Phase 3.5 output
- Both contribute independently to the threat model's analytical value

### Correlation Signals

Phase 3.5 uses three correlation signals in priority order:

| Priority | Signal | Description | Sufficient Alone? |
|----------|--------|-------------|-------------------|
| 1 | Component lineage | Findings targeting components connected by data flows | Yes |
| 2 | Data flow dependency | Findings on components sharing data flow paths | Yes |
| 3 | Layer adjacency + structural | Adjacent MAESTRO layers with transition lookup table match | No — requires signal 1 or 2 |

Signal 3 (layer adjacency) refines the transition type using the lookup table in `attack-chain-patterns-shared.md` but is not sufficient alone. At least one structural signal (1 or 2) is required.

### Reference

- Schema: `schemas/attack-chain.yaml` (v1.1)
- Patterns: `.claude/skills/tachi-shared/references/attack-chain-patterns-shared.md`
- Layers: `.claude/skills/tachi-shared/references/maestro-layers-shared.md`

After Phase 3.5 completes, whatever its record says, proceed to Phase 3.7.

---

## Phase 3.6: Pattern Synthesis Engine (Feature 142)

Phase 3.6's rules run in code (`scripts/tachi_maestro_rules.py`), not in the orchestrator: `tachi-stage.py layers` plans the `AGP-` findings after Phase 1, and the joiner gives every finding its pattern in Phase 4. It no longer follows Phase 3.5, which now runs on the joined file (ADR-050 D13). It synthesizes the `agentic_pattern` field on every deduplicated finding using a deterministic rule-based classification engine, and optionally emits net-new findings for previously-uncovered CSA MAESTRO patterns (Agent Collusion, Emergent Behavior, Temporal Attack). See [`ADR-026`](../../../docs/architecture/02_ADRs/ADR-026-pattern-classification-mechanism.md) for the authoritative mechanism decision and governance rule for future post-hoc synthesis phases.

### Placement

```
Phase 3: Determine Countermeasures (deduplicated finding IR)
Phase 3.6: Pattern Synthesis Engine                 <-- NEW (Feature 142)
  ├── Evaluate multi-agent gate predicate (FR-006)
  ├── Apply classification rule table to each finding
  ├── Generate net-new findings for uncovered patterns (id prefix AGP-)
  └── Set has-agentic-patterns boolean
Phase 4: Assess
  ├── Coverage matrix
  ├── Risk summary
  └── SARIF output (with maestro-pattern:<name> tags)
```

### Input Contract

Phase 3.6 consumes:
1. **Deduplicated finding IR** (post-Phase 3): each finding has `component`, `maestro_layer`, `category`, `severity`, `description`
2. **Phase 1 component inventory**: component names, DFD types, MAESTRO layer assignments, and agentic/llm category classification from existing dispatch keywords
3. **Data flow graph**: source → target component relationships (for inter-agent channel detection)
4. **Architecture description** (free-text source): consumed by the multi-agent gate predicate substring search
5. **Classification rule table + multi-agent gate predicate spec**: loaded from `.claude/skills/tachi-shared/references/maestro-agentic-patterns-shared.md`

### Output Contract

Phase 3.6 produces:
1. **Finding IR with `agentic_pattern` populated on every finding** — one of six canonical patterns (`agent_collusion`, `emergent_behavior`, `temporal_attack`, `trust_exploitation`, `communication_vulnerability`, `resource_competition`), or `none`, or `multiple`. This is a **write-back** to the finding IR (per ADR-026 governance rule for finding-level metadata synthesis).
2. **Optional net-new findings** with id prefix `AGP-` (e.g., `AGP-01`, `AGP-02`) for previously-uncovered patterns when the architectural context matches a rule marked `generates_finding_when_no_match: true` AND no existing finding already carries that pattern label.
3. **`has-agentic-patterns` boolean** (derived: true iff at least one finding has non-`none` pattern) — consumed by Phase 5 (threat-report agent Agentic Pattern Analysis section) and by the PDF pipeline for conditional section inclusion.

### Independence Invariants

Phase 3.6 preserves three independence invariants:

1. **Does NOT modify or extend `attack-chains.md`** (FR-008) — the Phase 3.5 aggregate artifact is unchanged. Pattern data lives on the finding IR, not in the chain artifact. Pattern grouping and cross-layer chain grouping are independent mechanisms: a finding may participate in both without conflict.
2. **Does NOT invoke or modify any of the 13 detection agents** (zero-edit invariant per ADR-026) — the 6 STRIDE agents and 7 AI agents remain byte-identical. Phase 3.6 reads the deduplicated finding IR but does not reopen the Feature 082 stabilization.
3. **Independent from Phase 3 Section 4a intra-component correlation** — pattern field is finding-level metadata; Section 4a is a presentation-time grouping mechanism. They are orthogonal and a finding may appear in both without conflict.

### Determinism

Pattern classification is rule-based and deterministic per ADR-021: each rule's `match_conditions` is structurally evaluated (exact enum match, regex, boolean topology check, case-insensitive substring) with no LLM judgment. Same input (finding IR + architecture + rule table) → same output on every run. Matches Feature 141 Phase 3.5 transition lookup table determinism.

### Reference

- Decision: `docs/architecture/02_ADRs/ADR-026-pattern-classification-mechanism.md` (authoritative — records the write-back model governance rule and the four-option mechanism trade-off)
- Patterns: `.claude/skills/tachi-shared/references/maestro-agentic-patterns-shared.md` (rule table, multi-agent gate predicate spec, six canonical pattern definitions, coverage mapping)
- Schema: `schemas/finding.yaml` v1.4 (`agentic_pattern` enum field)

After Phase 3.6 completes, proceed to Phase 4: Assess.
