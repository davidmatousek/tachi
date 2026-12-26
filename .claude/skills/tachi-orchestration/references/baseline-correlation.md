---
source_agent: orchestrator
extracted_from: .claude/agents/tachi/orchestrator.md
version: 1.0.0
---

# Baseline Correlation Reference

Reference material for baseline handling and carry-forward logic in the baseline-aware pipeline. Loaded on-demand by the orchestrator when entering Phase 1a+ (Baseline Handling).

## Baseline File Detection

### Priority Order

1. **Explicit `--baseline <path>`**: Use the specified file directly.
2. **Auto-detection**: Scan the output directory's **parent** for the most recent sibling directory containing a `threats.md`. Since each run creates a timestamped subfolder (e.g., `docs/security/2026-04-08T15-16-21/`), list all sibling directories, sort lexicographically (ISO timestamps sort naturally), exclude the current run's directory, and use the `threats.md` from the most recent match.
3. **No baseline found**: Operate in stateless mode (identical to pre-baseline behavior).

### Validation

A valid baseline must:
- Be a markdown file with YAML frontmatter
- Contain at least one finding table (Sections 3 or 4)
- Parse without errors

If validation fails, log a warning and fall back to stateless mode:
```
Warning: Baseline file found but unparseable — falling back to stateless mode.
```

## Finding Registry Extraction

Build the finding registry from the shipped projection, never from a whole-file Read of the baseline:

```bash
python3 scripts/tachi-stage.py baseline-index --baseline '<path to the baseline threats.md>'
```

It prints one compact JSON line per baseline finding: ID, table, component, likelihood, impact, risk level, MAESTRO layer, OWASP reference, pattern and the location key defined under Fingerprint Correlation. It prints no `threat` or `mitigation` text, so the registry holds none: the joiner copies those cells from the baseline for an UNCHANGED or UPDATED finding, and lays an UPDATED finding's new fields over them. Phase 3a's similarity step is skipped when the carried text isn't in context.

### Table Parsing Order

The projection reads the tables in this order:

1. Section 3: STRIDE tables (3.1 Spoofing through 3.6 Elevation of Privilege)
2. Section 4: AI threat tables (4.1 Agentic, 4.2 LLM)
3. Section 4a: Correlated Findings (not part of the projection)

### Per-Finding Fields

Each row of the projection carries these fields, except `threat` and `mitigation`, which it leaves out:

| Field | Source Column | Notes |
|-------|-------------|-------|
| `id` | ID | Finding identifier (e.g., "S-3") |
| `category` | Derived from ID prefix | S→spoofing, T→tampering, etc. |
| `component` | Component | Target component name |
| `threat` | Threat | Full threat description |
| `likelihood` | Likelihood | LOW, MEDIUM, or HIGH |
| `impact` | Impact | LOW, MEDIUM, or HIGH |
| `risk_level` | Risk Level | Critical, High, Medium, Low, or Note |
| `mitigation` | Mitigation | Recommended countermeasure |
| `owasp_ref` | OWASP Reference | AI tables only; null for STRIDE. Carried-forward `LLM<NN>:2025` tokens are re-keyed to 2026 (see Delta Classification) |

### ID Prefix Mapping

| Prefix | Category |
|--------|----------|
| S | spoofing |
| T | tampering |
| R | repudiation |
| I | info-disclosure |
| D | denial-of-service |
| E | privilege-escalation |
| AG | agentic |
| LLM | llm |

## Fingerprint Correlation

### Computing Fingerprints

For each finding in the registry, compute:

1. **`findingId/v1`**: The finding ID itself (e.g., "S-3"). This is the primary correlation key.

2. **Location key**: SHA-256 of `{ruleId}|{component_name}`, truncated to 16 hexadecimal characters. This is the secondary match key, and it is local to this correlation step: it is computed from `threats.md`, never written to a SARIF file, and no stage reads a baseline SARIF's hashes (ADR-050 D7, S-7). It is not the `primaryLocationLineHash` that `threats.sarif` carries, whose recipe is in `.claude/skills/tachi-shared/references/sarif-identity-shared.md` and is a function of the tool and the finding ID. A change to that recipe changes no match here. Where:
   - `ruleId` = category prefix + sequential number (matches finding ID)
   - `component_name` = exact component name from the finding

### Matching Algorithm

Phase 2's findings are matched against the carried findings that stay open: those that `reassess/checked.json` doesn't resolve. A Phase 2 finding that matches only a resolved finding is NEW, with an ID above the high-water mark. A match never changes a carried finding's status.

```
FOR each current_finding IN current_run:
    match = carried_open.find_by_id(current_finding.id)
    
    IF match found:
        IF match.location_key == current_finding.location_key:
            → High-confidence match (same finding, same location)
        ELSE:
            → Match with location change (component may have been renamed)
            → Flag for review but still correlate
    ELSE:
        → Candidate for NEW finding
        
FOR each baseline_finding IN baseline_registry:
    Its status is the one that checked.json gives it, matched or not
```

### Tie-Breaking Rules

When multiple current findings could match a single baseline finding:

1. **Exact location key match** — highest confidence, always wins.
2. **Same component name** — next highest confidence.
3. **Highest description similarity** — lowest confidence, use as final tiebreaker only.

Tie-breaking is deterministic: given the same inputs, the same matches are produced.

## Delta Classification

**The delta rule** (FR-12): a carried finding is UPDATED only when a change affects its threat, likelihood, impact or mitigation. A change of its layer, pattern, OWASP token or component name alone doesn't count. Code decides it, in `reassess/checked.json`.

`tachi-stage.py reassess-check` writes that file after Phase 2, from the verdicts of the re-assessment pass (`dispatch-record-brief-shared.md`, "Re-assessment Pass"). The status of each finding is:

| Status | Condition | ID Assignment | Score Treatment |
|--------|-----------|---------------|-----------------|
| `UNCHANGED` | A carried finding that `checked.json` leaves unchanged: no candidate, a verdict `unchanged`, or not re-assessed | Inherit baseline ID | Inherit all scores |
| `UPDATED` | A carried finding with the outcome `updated` | Inherit baseline ID | Re-score fresh |
| `RESOLVED` | A carried finding with a `resolved:` outcome: its verdict, a removed component, or an `AGP-` condition that no longer holds | Retain baseline ID | Retain last-known score |
| `NEW` | A Phase 2 finding that matches no carried finding that stays open | Assign new sequential ID | Score fresh |

**MAESTRO layer handling**: `maestro_layer` is a classification field, not a score. Code assigns each component's layer (`tachi-stage.py layers`), and the joiner writes it on every finding row, carried rows included, so no layer is inherited from the baseline. This keeps a stale layer label from persisting across MAESTRO taxonomy revisions (schema version bumps or keyword table changes).

**OWASP edition re-keying**: `owasp_ref` is also a classification field. For every carried-forward finding (`UNCHANGED`, `UPDATED` and `RESOLVED`), replace each `LLM<NN>:2025` token in `owasp_ref` with its 2026 token from the table below. This is the OWASP LLM Top 10 2025 → 2026 mapping adopted in ADR-048, which bars re-emitting 2025 tokens. The change between editions is a permutation, not a renumbering, so a token copied verbatim would name a different category than a NEW finding's token with the same number: `LLM07:2025` is System Prompt Leakage, while `LLM07:2026` is Misinformation. Replace only the token and keep the rest of the cell, so `OWASP LLM07:2025` becomes `OWASP LLM08:2026`, and `OWASP LLM01:2025, ASI-01` becomes `OWASP LLM01:2026, ASI-01`. Leave `:2026`, ASI and MCP tokens unchanged. Re-keying is not a change of assessment: it never changes a finding's delta status, so an `UNCHANGED` finding stays `UNCHANGED`.

| 2025 token | 2026 token | Category (2026 name) |
|------------|------------|----------------------|
| `LLM01:2025` | `LLM01:2026` | Prompt Injection |
| `LLM02:2025` | `LLM02:2026` | Sensitive Information Disclosure |
| `LLM03:2025` | `LLM04:2026` | Supply Chain |
| `LLM04:2025` | `LLM05:2026` | Data and Model Poisoning |
| `LLM05:2025` | `LLM10:2026` | Improper Output Handling |
| `LLM06:2025` | `LLM03:2026` | Excessive Agency |
| `LLM07:2025` | `LLM08:2026` | Hidden Context Exposure |
| `LLM08:2025` | `LLM09:2026` | Vector and Embedding Weaknesses |
| `LLM09:2025` | `LLM07:2026` | Misinformation |
| `LLM10:2025` | `LLM06:2026` | Unbounded Consumption |

### Sequential ID Assignment for NEW Findings

New findings receive IDs that continue above the baseline's **ID high-water mark** for their prefix, never above the baseline's live IDs alone. A finding's ID is also its SARIF alert's key, so an ID that was resolved and then issued again would give a NEW finding the resolved finding's alert, dismissal included (ADR-050 D7, ruling B; FR-E.19).

The mark is the `**ID high-water mark**` body line of the baseline `threats.md`: one `PREFIX-N` for each prefix in use. It sits between the frontmatter and the first `## ` heading, outside code fences, and zero matches or several read as absent. Shipped code writes it (`tachi-stage.py id-mark`, Step 2.7 of `/tachi.threat-model`), so a model never edits it.

```
highest_existing = the baseline's mark for the prefix,
                   or, where the baseline has no mark line,
                   the highest of its live IDs and its Section 4c IDs for the prefix
new_id = category_prefix + "-" + (highest_existing_number + 1)
```

Example: If the baseline's mark reads `S-5`, a new spoofing finding gets S-6, whether or not S-5 is still live. If S-5 was resolved in the baseline run, S-6 is still the next ID.

Numbering can therefore skip: a run whose baseline resolved the top ID leaves a gap. `check-threat-model.py` reports any NEW finding whose ID the baseline used, or that sits at or below the mark, as a warning (exit 5) and counts it (FR-E.19). One limit remains: an ID that was resolved before the baseline run, and that the baseline no longer lists, can still be reissued once, in the first run that has no mark to read.

## Baseline Metadata

Extract from frontmatter or compute from file:

| Field | Primary Source | Fallback |
|-------|---------------|----------|
| `source` | Filename | N/A |
| `date` | frontmatter `date` | File modification date |
| `finding_count` | frontmatter or count parsed findings | Count all finding rows |
| `run_id` | frontmatter `run_id` | Generate from file modification timestamp |
