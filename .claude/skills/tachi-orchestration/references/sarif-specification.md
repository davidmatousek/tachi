---
source_agent: orchestrator
extracted_from: .claude/agents/tachi/orchestrator.md
generated_by: scripts/generate-threats-sarif.py
version: 2.0.0
---

# SARIF 2.1.0 Generation Specification

`threats.sarif` is written by shipped code. `scripts/generate-threats-sarif.py` reads the compiled `threats.md` and writes the file through the shared emitter, `scripts/sarif_common.py`, at Step 2.10 of `/tachi.threat-model`, after every step that writes `threats.md`. No agent authors it, and the orchestrator writes no SARIF (ADR-050 D1, D4). The file holds the same findings as `threats.md`, in SARIF 2.1.0, for GitHub Code Scanning, VS Code SARIF Viewer, Azure DevOps and other SARIF-compatible security tools.

This reference is the contract for what the generator writes. It has two parts:

- **Identity and membership** are in `.claude/skills/tachi-shared/references/sarif-identity-shared.md` and nowhere else: the tool and upload category, the rule IDs, `primaryLocationLineHash`, `artifactLocation.uri`, `region`, `partialFingerprints`, the member set and counting rule, and the correlation properties. Where this file and that one differ on them, that one governs, and a drift test keeps it equal to the emitter.
- **Everything else** is below: the severity table, the driver, the rules, the taxonomies, and the result's other fields and properties. `tests/scripts/test_threats_sarif.py` pins them.

## Category to Rule ID Mapping Table

Map each finding's `category` value (from the finding IR) to a SARIF `reportingDescriptor` rule ID using this canonical mapping. The mapping resolves naming differences between the finding IR enum values and SARIF rule ID conventions.

| Finding IR `category` | Finding ID Prefix | SARIF Rule ID | Short Description |
|----------------------|-------------------|---------------|-------------------|
| `spoofing` | S | `tachi/stride/spoofing` | Identity spoofing threats |
| `tampering` | T | `tachi/stride/tampering` | Data tampering threats |
| `repudiation` | R | `tachi/stride/repudiation` | Repudiation threats |
| `info-disclosure` | I | `tachi/stride/information-disclosure` | Information disclosure threats |
| `denial-of-service` | D | `tachi/stride/denial-of-service` | Denial of service threats |
| `privilege-escalation` | E | `tachi/stride/elevation-of-privilege` | Privilege escalation threats |
| `agentic` | AG | `tachi/ai/agentic-threats` | AI agent autonomy and misuse threats |
| `llm` | LLM | `tachi/ai/llm-threats` | LLM-specific threats |

**Naming normalization note**: Two categories use different names in SARIF rule IDs than in the finding IR:
- `info-disclosure` → `information-disclosure` (expanded form)
- `privilege-escalation` → `elevation-of-privilege` (STRIDE canonical term)

The shared reference's Rule IDs table is the one map from a finding ID's prefix to its rule. It has twelve prefixes for these eight rule IDs: `AGP` and `TE` map to `agentic`, and `OI` and `MI` map to `llm`. No short form (`tachi/ai/agentic`, `tachi/ai/llm`) is ever emitted.

Only include rules for categories that produced findings in the current run. If the architecture has no AI components and only STRIDE findings were generated, omit AI rules from `tool.driver.rules[]`.

## Severity Mapping Table

Map each finding's `risk_level` to SARIF severity using this CVSS alignment table. The `security-severity` value MUST be a numeric string (e.g., `"8.0"`, not `8.0`) for GitHub Code Scanning compatibility.

| Tachi Risk Level | SARIF `level` | `security-severity` (numeric string) | GitHub Display |
|-----------------|---------------|--------------------------------------|----------------|
| Critical | `error` | `"9.0"` | Critical |
| High | `error` | `"8.0"` | High |
| Medium | `warning` | `"5.0"` | Medium |
| Low | `note` | `"2.0"` | Low |
| Note | `note` | `"0.1"` | Low (informational) |

**Note-level mapping**: The Note level maps to `note`/`"0.1"` (not `none`/`"0.0"`) to keep informational findings visible in GitHub Code Scanning within the Low severity band. A value of `"0.0"` would cause GitHub to hide the finding entirely.

## SARIF Tool Metadata

Populate the `tool.driver` object at the top of the SARIF file with the following fields:

- `name`: `"Tachi"`, with a capital T. The name is a hash input, so a different spelling re-keys every alert in the file.
- `semanticVersion`: tachi's release version, the value that the file's provenance stamp carries
- `informationUri`: `"https://github.com/davidmatousek/tachi"`, never a placeholder
- `rules`: An array of `reportingDescriptor` objects — one per threat category that produced findings in the current run. See Rule Definition Templates below.
- `supportedTaxonomies`: See SARIF Taxonomies below.

The run carries no `automationDetails`: the upload step's `category` input governs, and tachi recommends `threat-model` in its upload snippets.

## Rule Definition Templates

For each threat category that produced at least one finding, create a `reportingDescriptor` object in the `tool.driver.rules[]` array. Use the rule ID from the Category to Rule ID Mapping Table above.

Each `reportingDescriptor` MUST include these fields:

```json
{
  "id": "<rule-id-from-mapping-table>",
  "shortDescription": {
    "text": "<max 255 characters — category short description from mapping table>"
  },
  "fullDescription": {
    "text": "<max 1024 characters — expanded description of the threat category, what it covers, and why it matters>"
  },
  "help": {
    "text": "<plain text detection guidance — what to review to detect threats in this category>",
    "markdown": "<markdown with detection guidance AND framework references from the finding IR `references` field — include OWASP Top 10, CWE, and MITRE references where applicable>"
  },
  "properties": {
    "tags": ["security", "<category-family>", "<category-name>", "<additional-tags>"],
    "security-severity": "<numeric-string-from-severity-table>"
  }
}
```

**Tag constraints**: Maximum 20 tags per rule. Always include `"security"` as the first tag. Include the category family (`"stride"` or `"ai"`) and the specific category name. Add relevant framework identifiers (e.g., `"owasp"`, `"cwe"`, `"authentication"`) up to the 20-tag limit.

**`security-severity` on rules**: Set to the highest `security-severity` value among all findings in that category. For example, if a category has both High (`"8.0"`) and Medium (`"5.0"`) findings, set the rule's `security-severity` to `"8.0"`.

**Reference examples** for three categories:

**Spoofing** (`tachi/stride/spoofing`):
- `shortDescription.text`: `"Identity spoofing threats"`
- `help.markdown` references: OWASP A07 (Identification and Authentication Failures), CWE-287 (Improper Authentication)
- `tags`: `["security", "stride", "spoofing", "authentication"]`

**Information Disclosure** (`tachi/stride/information-disclosure`):
- `shortDescription.text`: `"Information disclosure threats"`
- `help.markdown` references: OWASP A01 (Broken Access Control), CWE-200 (Exposure of Sensitive Information)
- `tags`: `["security", "stride", "information-disclosure", "data-exposure"]`

**Agentic Threats** (`tachi/ai/agentic-threats`):
- `shortDescription.text`: `"AI agent autonomy and misuse threats"`
- `help.markdown` references: OWASP Agentic Security Initiative (ASI), MITRE ATLAS
- `tags`: `["security", "ai", "agentic", "autonomy", "tool-use"]`

## Finding IR to SARIF Result Mapping

The generator makes one `result` for each open finding in Section 7 of `threats.md` (statuses NEW, UPDATED and UNCHANGED), correlated peers included. A finding in Section 4c, RESOLVED, is a result nowhere. Zero open findings are lost in the translation from `threats.md` to `threats.sarif`.

**Step-by-step mapping for each finding**:

1. **`ruleId`**: The rule of the finding ID's prefix, from the Category to Rule ID Mapping Table and the shared Rule IDs table.

2. **`message.text`**: Section 7's Threat cell, the finding's `threat`. A correlated finding's text ends with the shared reference's one sentence that names its group, so a regroup changes the text and never a key. A finding with no threat text takes the placeholder `No threat description.`

3. **`message.markdown`**: Section 7's Mitigation cell, the finding's `mitigation`, written on every result and `""` when the cell is blank.

4. **`level`**: Look up the finding's `risk_level` in the Severity Mapping Table. A value that is none of the five words, a blank one included, gives `warning` and counts as Medium, `"5.0"`, toward its rule's `security-severity`.

5. **`locations[]`**: One location entry with both physical and logical location (see Dual-Location Instructions below).

6. **`partialFingerprints`**: Exactly two keys, `primaryLocationLineHash` and `findingId/v1`, as the shared reference defines them (see Fingerprint Computation below).

7. **`properties`**: Exactly these keys, and no other, in this order:
   - `tags`: the category's tags (`security`, then `stride` or `ai`, then the category's own; `TE` takes the agentic tags plus `human-trust-exploitation`), then `maestro-layer:{layer-id}` (`L1` to `L7`, or `Unclassified`), then, when Section 7's Pattern cell is not `none`, `maestro-pattern:{value}`, `multiple` included. A Section 7 with no Pattern column reads `none` for every finding.
   - `maestro-layer`: the layer's full name from ADR-050 D2's chain (e.g., `"L3 — Agent Framework"`), or `"Unclassified"` when the finding's component matched no layer.
   - `severity`: Section 7's risk level, as the cell gives it, a blank one included.
   - `baselineState`: `new`, `unchanged` or `updated`, from the finding's status (see Fingerprint Computation below). SARIF's own top-level `baselineState` stays forbidden: this key sits in `properties`.
   - `affected_assets`: always present. See the Affected Assets Property section below.
   - `baseline-run-id`: baseline-aware runs only (see Fingerprint Computation below).
   - `may-repeat`: a linked NEW finding only, in a baseline-aware run: the ID of the carried finding that it may repeat, as Section 7 writes it. It comes from Section 8's `### Possible Repeats` table, and a row that breaks a link rule is ignored. It is a hint for a reader and not identity: it changes no key.
   - the three `correlation-*` keys, on group members only, as the shared reference defines them.

   The v4.48.x generator also wrote `likelihood`, `impact`, `owasp_id`, a `maestro-pattern` property, and AG-8's `asi07_emission`, `feature` and `pattern_category`. No contract names them, so they are dropped (PM W3 ruling 2, S1P-A28).

**Complete field mapping reference**:

| Finding IR Field | SARIF Object Path | Notes |
|-----------------|-------------------|-------|
| `id` | `result.partialFingerprints["findingId/v1"]` | Cross-reference to threats.md, as Section 7 writes it |
| `category` | `result.ruleId` | Via the Category to Rule ID Mapping Table |
| `component` | `result.locations[].logicalLocations[].name` | Component name |
| `component` + trust zone | `result.locations[].logicalLocations[].fullyQualifiedName` | `"{trust_zone}/{component_name}"` |
| `threat` | `result.message.text` | Threat description |
| `mitigation` | `result.message.markdown` | Mitigation as markdown |
| `risk_level` | `result.level`, `result.properties.severity` and rule `properties.security-severity` | Via the Severity Mapping Table |
| `dfd_element_type` | `result.locations[].logicalLocations[].kind` | `external-entity`, `process` or `data` |
| `references` | Rule `help.markdown` + `properties.tags` | OWASP, CWE, MITRE framework identifiers |
| `maestro_layer` | `result.properties.tags[]` + `result.properties["maestro-layer"]` | Tag: `"maestro-layer:{layer-id}"`, Property: full layer name |
| `affected_assets` | `result.properties.affected_assets` | Copied from the `threats.md` Affected Assets block, matched by finding ID. Sorted enum array; `[]` when none |
| Architecture file | `result.locations[].physicalLocation.artifactLocation.uri` | The shared resolver's canonical path |
| (fixed) | `result.locations[].physicalLocation.region.startLine` | Always `1` |

## Affected Assets Property

Every SARIF result MUST include an `affected_assets` key in its `properties` object recording the asset-sensitivity tags the finding inherits from its target component. This field carries asset-exposure context into SARIF consumers; GitHub Code Scanning ignores unknown properties gracefully, while richer viewers surface them.

**The `threats.md` Affected Assets block is the single value authority.** The block is authored deterministically by the populator (not by the orchestrator), written into `threats.md` at the Phase 3 → Phase 4 boundary (orchestrator Phase 3.7) and re-asserted at Step 2.5, so it exists when the generator runs at Step 2.10. The generator **copies** each finding's value from that block — it never re-derives the tags from the component asset map or any other source. Authoritative serialization contract: `.claude/skills/tachi-shared/references/finding-format-shared.md` → *`affected_assets` Block*.

**Per-result rules**:

- **Literal snake_case key**: The property key MUST be exactly `affected_assets` (snake_case). Do NOT adopt the kebab/camel casing used by neighboring keys (e.g., `maestro-layer`), and MUST NOT place the values in the reserved SARIF `tags` key.
- **Copied as the block has it, matched by finding ID**: The generator looks up the result's finding ID (the `findingId/v1` value, e.g. `"S-1"`, `"AG-2"`, `"LLM-3"`) in the `threats.md` Affected Assets block and copies that row's array exactly — same elements, same order.
- **Flat sorted enum array**: The value is a JSON array of strings drawn only from the frozen 6-value enum (`pii | phi | auth | secrets | financial | safety`), emitted in ascending lexicographic order (the block is already sorted; copy that order). Lexicographic order of the enum is fixed: `auth, financial, pii, phi, safety, secrets`.
- **Present on every result, `[]` when none**: The key is emitted for 100% of results. A finding whose target component carries no tags emits `"affected_assets": []` — never omitted, never `null`, never `"none"`.
- **Additive**: This key occupies a distinct slot from existing `properties` keys (`maestro-layer`, `baselineState`) and from `properties.tags[]`. No conflict with any existing SARIF property.

This is the production contract for `threats.sarif`. The risk-scores renderer applies the identical rule to `risk-scores.sarif`, and the `threats.md` block, both `.sarif` surfaces, and the `finding.yaml` schema shape MUST carry byte-identical `affected_assets` values per finding (cross-format equality invariant — verified downstream).

**Example — result with affected_assets (and surrounding properties)**:

```json
{
  "ruleId": "tachi/stride/spoofing",
  "partialFingerprints": {
    "primaryLocationLineHash": "a1b2c3d4e5f67890:1",
    "findingId/v1": "S-1"
  },
  "properties": {
    "maestro-layer": "L4 — Deployment Infrastructure",
    "affected_assets": ["auth", "pii"]
  }
}
```

**Example — untagged finding emits an empty array**:

```json
{
  "properties": {
    "affected_assets": []
  }
}
```

## Correlated Finding Mapping

Correlation groups come from Section 4a of `threats.md`, through the one shared parser, `tachi_parsers.parse_correlation_groups`. Correlation changes properties and message text, never membership or a key. The shared reference's Correlation Properties section governs, and this file adds nothing to it:

- **Every member of a group is a top-level result,** the primary and each peer. A correlated peer is no longer folded into its primary's `relatedLocations[]`, and `relatedLocations` never appears in `threats.sarif`: no entry names a finding.
- **Each member's `properties`** carry `correlation-group` (`CG-N`), `correlation-role` (`primary` or `peer`) and `correlation-primary` (the primary's finding ID). An uncorrelated result carries none of the three.
- **`partialFingerprints`** carries no `correlationGroup`: a key that changes on a regroup would re-key the alert.
- **Each correlated result's `message.text`** ends with the shared reference's sentence that names its group and its primary, or its peers.
- **The primary** is the first listed member that is in the member set. A group left with fewer than two members emits nothing, and an ID that two groups list stays in the first. A repeated member is reported once, at Step 2.8, by `check-threat-model.py`.

## Dual-Location Instructions

Every SARIF result MUST include both a `physicalLocation` and a `logicalLocations[]` array in its `locations[]` entry. This dual-location strategy satisfies different SARIF consumers: GitHub Code Scanning requires `physicalLocation` for display, while VS Code SARIF Viewer and Azure DevOps benefit from `logicalLocations` for semantic component navigation.

**1. `physicalLocation`** — required by GitHub Code Scanning:

- `artifactLocation.uri`: the user's architecture file, repo-relative, in one canonical spelling and identical on every result of the run. The shared resolver sets it, from the command's own path, then the `**Architecture source**` body line of `threats.md`, then `docs/security/architecture.md` (shared reference, `artifactLocation.uri`). No script takes a finished URI.
- `region.startLine`: the constant `1` — architecture-level threat analysis operates on the full document, not individual lines.

**2. `logicalLocations[]`** — one entry per finding with component-level semantics:

- `name`: The component name from the finding IR `component` field (e.g., `"API Gateway"`, `"User Database"`), or `Unspecified` when the finding has none
- `fullyQualifiedName`: `"{trust_zone}/{component_name}"` — the trust zone is the zone of the Section 2 Trust Zones row that lists the component (by name, case-folded), as Section 2 writes it, a layer note such as `(L7)` included. A component that no row lists takes `Application Zone`. For example, if Section 2 assigns `"API Gateway"` to the `"DMZ"` trust zone, then `fullyQualifiedName` is `"DMZ/API Gateway"`.
- `kind`: The component's Section 1 Type through a closed map:
  - `External Entity` → `external-entity`
  - `Process` → `process`
  - `Data Store` → `data`
  - any other type, or none → `process`

**Note**: `logicalLocations` is not displayed by GitHub Code Scanning but is rendered by VS Code SARIF Viewer (component tree navigation) and Azure DevOps (logical grouping in security reports). It is on every result regardless of the target consumer.

**Example — result with both physicalLocation and logicalLocations**:

```json
{
  "locations": [
    {
      "physicalLocation": {
        "artifactLocation": {
          "uri": "docs/security/architecture.md"
        },
        "region": {
          "startLine": 1
        }
      },
      "logicalLocations": [
        {
          "name": "User Database",
          "fullyQualifiedName": "Internal/User Database",
          "kind": "data"
        }
      ]
    }
  ]
}
```

## Fingerprint Computation

Every SARIF result carries a `partialFingerprints` object with exactly two keys, in this order. **Same inputs MUST produce same outputs**: the hash is a function of the tool and the finding ID alone, so the file is byte-stable for a given `threats.md`. The shared reference's `primaryLocationLineHash` and `region and partialFingerprints` sections govern.

**1. `primaryLocationLineHash`** — the key GitHub uses for alert deduplication:

- tachi's own hash, over UTF-8: `sha256("tachi-plh/1|Tachi|" + id)`, the first 16 lowercase hex digits, then `:1`. `id` is the canonical finding ID, `{PREFIX}-{N}` with leading zeros dropped. Example: `S-1` gives `6a1fd93f275ff00b:1`.
- It never includes model prose, the component or the rule. Two findings never share a hash, and the generator fails the run when two would.
- A regroup, a new primary, a re-score, an UPDATED finding's new component or an upgrade leaves it alone, because carry-forward preserves the ID. A hash that changed would make GitHub close the old alert and open a new one, losing comment history and triage state.

**2. `findingId/v1`** — cross-reference to `threats.md`:

- The finding's ID as Section 7 writes it (e.g., `"S-1"`, `"AG-2"`, `"T-4"`). It lets users navigate from a SARIF alert to the finding, and it is a cross-reference, not a key: GitHub reads no key but the hash.

**3. Properties that were once fingerprints.** SARIF counts every partial fingerprint toward identity, so two keys that changed between runs moved out of `partialFingerprints`:

- `correlationGroup` is now the `correlation-group` property (see Correlated Finding Mapping above).
- `baselineRunId` is now the `baseline-run-id` property, written only in baseline-aware runs (`baseline.present == true` in `threats.md`'s frontmatter). Its value is the `baseline.run_id` that the frontmatter names (e.g., `"2026-03-25T12-53-57"`) for an UNCHANGED or UPDATED finding, and an empty string `""` for a NEW finding. In a run with no baseline the key is omitted.

**Baseline-aware result properties**:

Each result's `properties` carries a `baselineState`:

| `baselineState` Value | Maps From | SARIF Convention | Description |
|----------------------|-----------|------------------|-------------|
| `new` | `delta_status: NEW` | New finding | Discovered this run. It may repeat a finding carried from the baseline |
| `unchanged` | `delta_status: UNCHANGED` | Unchanged | Carried from the baseline, and not `UPDATED` by the delta rule (`baseline-correlation.md`) |
| `updated` | `delta_status: UPDATED` | Updated | Carried from the baseline, and changed as the delta rule in `baseline-correlation.md` says (re-scored) |

**RESOLVED findings are no result.** They appear in Section 4c of `threats.md` and in no SARIF file, so `absent` never occurs (ADR-050 D8; S1P-A28). When no baseline is present, `baselineState` is `"new"` for all findings, and so it is for a finding whose form gives no status.

**Example — result with baseline fields (UNCHANGED finding)**:

```json
{
  "partialFingerprints": {
    "primaryLocationLineHash": "6a1fd93f275ff00b:1",
    "findingId/v1": "S-1"
  },
  "properties": {
    "baselineState": "unchanged",
    "baseline-run-id": "2026-03-25T12-53-57"
  }
}
```

**Determinism note**: The `primaryLocationLineHash` is the primary mechanism GitHub Code Scanning uses to match alerts across runs. Treat hash stability as a correctness requirement.

## SARIF Taxonomies

This section is **enabled by default** — every generated `threats.sarif` file MUST include taxonomy declarations and rule-to-taxonomy relationships as described below.

Taxonomies enrich findings with references to industry-standard frameworks (OWASP Top 10 and CWE), enabling SARIF viewers to cross-reference threats against established vulnerability catalogs. While GitHub Code Scanning does not display taxonomy data, viewers such as Azure DevOps, VS Code SARIF Viewer, and SARIF Explorer surface taxonomy relationships in their UI.

**Step 1 — Declare taxonomy frameworks in `run.taxonomies[]`**

Add a `taxonomies` array to the `runs[0]` object. Each entry is a `toolComponent` object representing an external taxonomy framework. Declare exactly two entries:

```json
{
  "taxonomies": [
    {
      "name": "OWASP",
      "version": "2021",
      "informationUri": "https://owasp.org/Top10/",
      "organization": "OWASP Foundation",
      "shortDescription": {
        "text": "OWASP Top 10 Web Application Security Risks"
      }
    },
    {
      "name": "CWE",
      "version": "4.13",
      "informationUri": "https://cwe.mitre.org/",
      "organization": "MITRE",
      "shortDescription": {
        "text": "Common Weakness Enumeration"
      }
    }
  ]
}
```

**Step 2 — Register supported taxonomies in `tool.driver.supportedTaxonomies[]`**

Add a `supportedTaxonomies` array to the `tool.driver` object. Each entry references a declared taxonomy by name and index position in the `run.taxonomies[]` array:

```json
{
  "tool": {
    "driver": {
      "name": "Tachi",
      "supportedTaxonomies": [
        { "name": "OWASP", "index": 0 },
        { "name": "CWE", "index": 1 }
      ]
    }
  }
}
```

**Step 3 — Add `relationships[]` to each rule (reportingDescriptor)**

For each `reportingDescriptor` in `tool.driver.rules[]`, add a `relationships` array that maps the rule to its corresponding OWASP and CWE taxonomy entries. Each relationship object contains:

- `target.id` — the taxonomy entry identifier (e.g., `"A07"` for OWASP, `"CWE-287"` for CWE)
- `target.toolComponent.name` — the taxonomy name (`"OWASP"` or `"CWE"`)
- `kinds` — set to `["relevant"]` to indicate the relationship type

Use the following mapping table to determine the correct taxonomy entries for each STRIDE and AI threat category:

| Category               | OWASP Target ID | CWE Target ID | Notes                                                        |
|------------------------|-----------------|---------------|--------------------------------------------------------------|
| Spoofing               | A07             | CWE-287       | Identification and Authentication Failures / Improper Authentication |
| Tampering              | A08             | CWE-345       | Software and Data Integrity Failures / Insufficient Verification of Data Authenticity |
| Repudiation            | A09             | CWE-778       | Security Logging and Monitoring Failures / Insufficient Logging |
| Information Disclosure | A01             | CWE-200       | Broken Access Control / Exposure of Sensitive Information     |
| Denial of Service      | A05             | CWE-400       | Security Misconfiguration / Uncontrolled Resource Consumption |
| Elevation of Privilege | A01             | CWE-269       | Broken Access Control / Improper Privilege Management         |
| Agentic Threats        | —               | CWE-693       | No direct OWASP Top 10 mapping; CWE-693 Protection Mechanism Failure |
| LLM Threats            | —               | CWE-74        | No direct OWASP Top 10 mapping; CWE-74 Improper Neutralization of Special Elements in Output. Reference OWASP LLM Top 10 in the rule `help.markdown` field when applicable |

For categories with an OWASP mapping, include two relationship entries (one OWASP, one CWE). For categories without an OWASP mapping (Agentic Threats, LLM Threats), include only the CWE relationship entry.

**Example — rule with both OWASP and CWE relationships (Spoofing)**:

```json
{
  "id": "tachi/stride/spoofing",
  "shortDescription": {
    "text": "Identity spoofing threats"
  },
  "relationships": [
    {
      "target": {
        "id": "A07",
        "toolComponent": { "name": "OWASP" }
      },
      "kinds": ["relevant"]
    },
    {
      "target": {
        "id": "CWE-287",
        "toolComponent": { "name": "CWE" }
      },
      "kinds": ["relevant"]
    }
  ]
}
```

**Example — rule with CWE-only relationship (Agentic Threats)**:

```json
{
  "id": "tachi/ai/agentic-threats",
  "shortDescription": {
    "text": "AI agent autonomy and misuse threats"
  },
  "relationships": [
    {
      "target": {
        "id": "CWE-693",
        "toolComponent": { "name": "CWE" }
      },
      "kinds": ["relevant"]
    }
  ]
}
```

## SARIF Schema Compliance Structure

The generated `threats.sarif` file uses this top-level JSON structure, conforming to SARIF 2.1.0:

```json
{
  "$schema": "https://raw.githubusercontent.com/oasis-tcs/sarif-spec/main/sarif-2.1/schema/sarif-schema-2.1.0.json",
  "version": "2.1.0",
  "runs": [
    {
      "tool": {
        "driver": {
          "name": "Tachi",
          "semanticVersion": "<tachi release version>",
          "informationUri": "https://github.com/davidmatousek/tachi",
          "rules": [
            // One reportingDescriptor per active threat category
          ]
        }
      },
      "results": [
        // One result per open finding, correlated peers included
      ]
    }
  ]
}
```

**Structural requirements**:
- The file MUST contain exactly one `runs` entry (single run per invocation)
- `$schema` MUST use the exact OASIS URI shown above
- `version` MUST be `"2.1.0"`
- `results` holds one entry per open finding. N is the number of results, which equals the number of distinct `findingId/v1` values and the size of the member set. Correlated peers are results too (shared reference, Membership and the Counting Rule)
- `runs[0].properties.tachi_provenance` holds the generator's stamp: `renderer`, `version` and `input_digest`
- Empty findings: If the threat model has no open findings, `results` is an empty array `[]` and `rules` is an empty array `[]`

See `templates/tachi/output-schemas/threats.sarif` for a complete structural reference with example values.

## JSON Structural Self-Check

The generator runs these checks on the finished result list before it writes the file, and a failed check fails the run with exit 4 and writes nothing. The shared reference's Self-Check Before Any Write holds the identity checks, so only this file's own checks are listed here:

- [ ] **Required properties**: The JSON contains `$schema`, `version`, `runs` at the top level, and `tool`, `results` within `runs[0]`.
- [ ] **Result completeness**: Every result has `ruleId`, `message.text`, `level`, `locations[]` (with both `physicalLocation` and `logicalLocations`), and `partialFingerprints` with its two keys.
- [ ] **Rule-result consistency**: Every `ruleId` referenced by a result has a corresponding entry in `tool.driver.rules[]`. No orphan rule IDs.
- [ ] **Security-severity format**: Every `security-severity` value in `tool.driver.rules[].properties` is a numeric string (e.g., `"8.0"`) matching the Severity Mapping Table values.
- [ ] **MAESTRO layer properties**: Every result has `"maestro-layer"` in `properties` (full layer name or "Unclassified") and a `"maestro-layer:{layer-id}"` entry in `properties.tags[]`.
- [ ] **Affected assets property**: Every result has `affected_assets` (snake_case) in `properties` — a sorted enum array copied from the matching `threats.md` Affected Assets block row, or `[]` when the finding has no tags. The key is never omitted and never placed in `properties.tags[]`.
- [ ] **Result count**: The number of top-level results equals the number of open findings in Section 7.

The file is written to the output directory alongside `threats.md` only after every check passes.

---

## Fingerprint Preservation Rules

A finding keeps its alert from one run to the next when its identity keys stay put. The shared reference defines the keys, and this section keeps the rules that bear on a baseline-aware run.

### Field Roles

| Fingerprint Field | Path | Role | Stability Requirement |
|-------------------|------|------|----------------------|
| `findingId/v1` | `result.partialFingerprints["findingId/v1"]` | **Primary correlation key**: it identifies a carried finding, and its alert, across runs | Preserved exactly as `threats.md` assigns it (e.g., "S-1", "AG-2"). The generator copies it and never renumbers or reformats it. |
| `primaryLocationLineHash` | `result.partialFingerprints["primaryLocationLineHash"]` | **GitHub's alert key** | A function of the tool and the finding ID alone, so it is stable across runs. |
| `correlation-group` | `result.properties["correlation-group"]` | **Correlation group identifier** linking related findings | Not identity: a regroup changes the property and never a key. Present on group members only. |
| `baseline-run-id` | `result.properties["baseline-run-id"]` | **Provenance** of a baseline-aware run | Not identity. Written only when the threat model names a baseline run. |

### Preservation Rules

1. **`findingId/v1` is authoritative**: It identifies a carried finding between runs. A carried finding that took a new ID would lose its history and its alert. IDs are assigned once and carried forward, and the high-water mark that Step 2.7 writes keeps a later run from issuing one again. The generator copies the ID exactly.

2. **The hash can't drift from the ID.** `primaryLocationLineHash` is recomputed on every run from the tool and the canonical ID, and never read from an earlier file. A component rename changes no key. The baseline pipeline detects the rename through the rule in `baseline-correlation.md`, not through the hash.

3. **Correlation is membership-neutral.** A correlation group changes properties and message text. Every member stays a result with its own hash, and no result carries a `correlationGroup` fingerprint.

4. **`baseline-run-id` bridges runs.** It records which run originally discovered or last assessed each finding, in the baseline-aware property above. It is not an identity key.

### Cross-Run Consistency Guarantee

Given the same `threats.md`, the generator produces the same bytes. This guarantee enables:

- **GitHub Code Scanning**: Stable alert tracking across uploads. Changing keys causes GitHub to close old alerts and open new ones, losing triage state and comments.
- **Baseline correlation**: The next run reads the co-produced `threats.md` and uses the finding ID as the primary correlation key.
- **Downstream scoring**: The scoring and controls renderers consume `threats.md` findings by ID. SARIF and `threats.md` agree on finding IDs, so cross-format traceability holds.

---

## Taxonomy Passthrough Rules

When the generator writes SARIF output, taxonomy references from the finding IR (OWASP, CWE, MITRE identifiers in the `references` field) must be passed through into the SARIF taxonomy structures. This ensures that findings carry their framework references into SARIF viewers that display taxonomy data (Azure DevOps, VS Code SARIF Viewer, SARIF Explorer).

### Passthrough Pipeline

```
Finding IR `references` field
    ↓
Rule `help.markdown` (inline text references)
    ↓
Rule `properties.tags` (searchable tags)
    ↓
Rule `relationships[]` (structured taxonomy links)
    ↓
`run.taxonomies[]` (framework declarations)
```

Each finding's framework references flow through four SARIF structures. The generator keeps all four levels consistent.

### Rule 1: All referenced frameworks must be declared in `run.taxonomies[]`

Every taxonomy framework referenced by any rule's `relationships[]` MUST have a corresponding entry in `run.taxonomies[]`. The two standard taxonomies (OWASP and CWE) are always declared. If a finding references an additional framework (e.g., MITRE ATLAS for agentic threats), it is referenced in `help.markdown` and `tags` but does NOT require a `run.taxonomies[]` entry unless a formal `relationships[]` link is created.

### Rule 2: `relationships[]` entries must use the canonical mapping

The SARIF Taxonomies section above defines the canonical mapping from each threat category to its OWASP and CWE taxonomy entries. When generating `relationships[]` for a rule:

- Use the `target.id` values from the canonical mapping table (e.g., `"A07"` for Spoofing, `"CWE-287"` for Spoofing).
- Do NOT substitute finding-specific OWASP or CWE references that differ from the canonical mapping. The canonical mapping represents the category-level relationship; finding-specific references belong in `help.markdown`.
- For categories without an OWASP Top 10 mapping (Agentic Threats, LLM Threats), include only the CWE relationship entry. Reference the relevant OWASP initiative (e.g., OWASP Agentic Security Initiative, OWASP LLM Top 10) in `help.markdown` instead.

### Rule 3: `help.markdown` carries finding-specific references

The `help.markdown` field on each rule is the appropriate location for finding-specific framework references that go beyond the canonical category-level mapping. For example:

- A specific spoofing finding might reference CWE-290 (Authentication Bypass by Spoofing) in addition to the canonical CWE-287. This specific reference belongs in `help.markdown`, not in `relationships[]`.
- An LLM threat finding might reference OWASP LLM01:2026 (Prompt Injection). Since there is no formal OWASP Top 10 taxonomy entry for LLM threats, this reference belongs in `help.markdown`.

### Rule 4: `properties.tags` must include framework identifiers

Each rule's `tags` array must include searchable identifiers for all referenced frameworks. At minimum:

- `"security"` (always first)
- Category family: `"stride"` or `"ai"`
- Category name: e.g., `"spoofing"`, `"tampering"`, `"agentic"`
- Framework identifiers: `"owasp"`, `"cwe"`, and any additional identifiers relevant to the category (e.g., `"authentication"`, `"data-integrity"`)

Tags enable SARIF viewers and security dashboards to filter findings by framework. Maximum 20 tags per rule.

### Rule 5: Taxonomy index references must be stable

The `target.toolComponent.name` in `relationships[]` references the taxonomy by name (e.g., `"OWASP"`, `"CWE"`). The `supportedTaxonomies[]` array in `tool.driver` references taxonomies by name and index position. The index positions MUST remain stable:

| Index | Taxonomy Name |
|-------|---------------|
| 0 | OWASP |
| 1 | CWE |

If additional taxonomies are added in future versions, they MUST be appended (index 2, 3, etc.) -- never inserted before existing entries. Reordering would break `index` references in existing SARIF files used as baselines.
