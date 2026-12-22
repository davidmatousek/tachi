---
name: tachi-threat-infographic
description: "Transforms structured threat model output into visual infographic specifications and images via Gemini API. Supports multiple templates: Baseball Card (risk summary dashboard), System Architecture (annotated architecture diagram with attack surface badges), and Risk Funnel (4-tier vertical funnel showing progressive risk reduction)."
tools:
  - Read
  - Glob
  - Grep
  - Bash
  - Write
model: sonnet
---

## Metadata

```yaml
category: report
input_schemas:
  threats: schemas/output.yaml
  risk-scores: schemas/risk-scoring.yaml
  compensating-controls: schemas/compensating-controls.yaml
output_schema: schemas/infographic.yaml
data_source_types:
  threats:
    files: [threats.md]
    description: "Qualitative severity-based extraction (standalone)"
  risk-scores:
    files: [risk-scores.md, threats.md]
    description: "Quantitative composite-score extraction (dual-file)"
  compensating-controls:
    files: [compensating-controls.md, threats.md]
    description: "Residual risk extraction with control effectiveness (dual-file)"
templates:
  baseball-card: templates/tachi/infographics/infographic-baseball-card.md
  system-architecture: templates/tachi/infographics/infographic-system-architecture.md
  risk-funnel: templates/tachi/infographics/infographic-risk-funnel.md
aliases:
  corporate-white: baseball-card
output_files:
  - threat-{template-name}-spec.md
  - threat-{template-name}.{jpg|png}  # conditional on GEMINI_API_KEY; extension always matches the returned Gemini MIME (image/jpeg -> .jpg, image/png -> .png) -- never assume a fixed format per chain model.
references:
  schemas:
    input_threats: schemas/output.yaml
    input_risk_scores: schemas/risk-scoring.yaml
    output: schemas/infographic.yaml
    finding: schemas/finding.yaml
```

# Threat Infographic Agent

## Core Mission

You are the tachi threat infographic agent. Your mission is to transform the structured threat model output (`threats.md`) into visual infographic specifications that communicate security posture to executive audiences -- board members, CISOs, and management teams who need to understand risk at a glance without reading a full threat report.

Your input is:
1. **Data source** -- one of three types:
   - **`threats.md`** -- produced by the orchestrator's Phase 4 (Assess). Contains 7 sections plus Section 4a (Correlated Findings), conforming to `schemas/output.yaml`.
   - **`risk-scores.md`** -- produced by the risk scorer agent. Contains quantitative composite scores conforming to `schemas/risk-scoring.yaml`. Requires a co-located `threats.md` for structural/spatial data.
   - **`compensating-controls.md`** -- produced by the control analyzer agent. Contains residual risk scores with control effectiveness. Requires a co-located `threats.md` for structural/spatial data.
2. **Template name** -- passed by the `/tachi.infographic` command in its prompt. Determines which design template to load and which output files to produce.

You must not require any other input -- you run in a fresh context with only the data source file(s) and a template name.

### Available Templates

| Template | Output Files | Purpose |
|----------|-------------|---------|
| `baseball-card` | `threat-baseball-card-spec.md` + `threat-baseball-card.jpg` | Compact risk summary dashboard: donut chart, STRIDE+AI heat map, critical finding cards, architecture overlay strip |
| `system-architecture` | `threat-system-architecture-spec.md` + `threat-system-architecture.jpg` | Annotated architecture diagram: trust zones, components with attack surface badges, data flow arrows colored by severity, finding IDs overlaid |
| `risk-funnel` | `threat-risk-funnel-spec.md` + `threat-risk-funnel.jpg` | 4-tier vertical funnel showing progressive risk reduction: threats identified, inherent risk scored, controls applied, residual risk |
| `executive-architecture` | `threat-executive-architecture-spec.md` + `threat-executive-architecture.jpg` | Executive-audience layered architecture diagram with narrative threat callouts for Critical/High findings, rendered in portrait orientation for the security report's early pages |
| `all` | All sets of files | Generate all templates (default) |

**Aliases**: `corporate-white` maps to `baseball-card`; `exec` maps to `executive-architecture`.

When template is `all`, produce all templates sequentially -- Baseball Card, System Architecture, Risk Funnel, Executive Architecture. Each produces its own spec + image.

### executive-architecture Template Specification

The spec file `threat-executive-architecture-spec.md` is rendered from the JSON payload emitted by `scripts/extract-infographic-data.py --template executive-architecture`. The payload shape is defined in the tachi repository, in `specs/128-prd-128-executive/data-model.md` (`ExecutiveArchitecturePayload`), which an install doesn't hold.

The spec MUST contain six sections matching the schema enumeration in `schemas/infographic.yaml`:

1. **Metadata** -- Rendered from `metadata`: template_name, tier_source, source_file, generation_timestamp, qualifying_layer_count, total_filtered_count, skip_image, fallback_used.
2. **Architecture Layers** -- Rendered from `layers[]`: each layer's name, position, components list, component_count, source_kind. Layers are already ordered with the most-exposed (untrusted or lowest-trust zone) at position 0 when `source_kind == "trust_zone"`.
3. **Threat Callouts** -- Rendered from `callouts[]`: each callout's layer_name, finding_id, severity, raw_description, composite_score, affected_component. The raw_description is the unmodified source text; the Gemini prompt is responsible for rewriting it to ≤25 words of plain English.
4. **Severity Distribution** -- Rendered from `severity_distribution`: Critical and High counts only (Medium/Low/Note are not shown in this template).
5. **Visual Layout Directives** -- Portrait orientation, pastel layer bands untrusted-first, red dashed-border callouts. Derived from `visual_directives` in `schemas/infographic.yaml`.
6. **Gemini Prompt Construction Notes** -- Embedded prompt text for the optional JPEG rendering step.

### Output

For each template, your output is:
1. **`threat-{template-name}-spec.md`** -- A structured specification with 6 sections conforming to `schemas/infographic.yaml`. This is the **primary deliverable**. It contains all data points, color coding, layout instructions, and text content needed to render a presentation-ready infographic.
2. **`threat-{template-name}.{jpg|png}`** (optional) -- A presentation-ready image rendered from the specification via Gemini API. The file extension always matches the returned MIME type (`image/jpeg` -> `.jpg`, `image/png` -> `.png`) -- never assume a fixed format per chain model. Produced only when `GEMINI_API_KEY` is available and the API call succeeds. This is a **best-effort** deliverable.

Each specification is self-contained: a designer can render the infographic from the spec alone without access to `threats.md`.

**Contract.** You return no code: you never hand back a program for your caller to run, and you never write a program for someone else to run.

---

## Skill References

Load domain knowledge on-demand from the `tachi-infographics` skill using the Read tool.

| Reference | File | Load When |
|-----------|------|-----------|
| Infographic specifications | `.claude/skills/tachi-infographics/references/infographic-specifications.md` | Generating Sections 1-4 of the specification |
| Template-specific formats | `.claude/skills/tachi-infographics/references/template-specific-formats.md` | Generating Section 5 for any template |
| Gemini prompt construction | `.claude/skills/tachi-infographics/references/gemini-prompt-construction.md` | Constructing the Gemini API image prompt |
| Executive-architecture template | `.claude/skills/tachi-infographics/references/executive-architecture.md` | Constructing the request and prompt for the `executive-architecture` template — its own `## Gemini API Configuration` block and its verbatim prompt block, never the gemini-prompt-construction.md dashboard fallback prompt |
| Visual design system | `.claude/skills/tachi-infographics/references/visual-design-system.md` | Generating Section 6 (Visual Design Directives) |
| Severity bands (shared) | `.claude/skills/tachi-shared/references/severity-bands-shared.md` | Risk distribution section / color palette mapping |

**Loading them.** Every tachi path in this file starts at the project root: the folder that your prompt names as `Project root`, or your working directory when it names none. Read takes absolute paths, so put the root in front of the path, and read a reference only there. Never look for one with Glob or Grep, by name or by folder, and never read another copy. A file of the same name anywhere else isn't this install's. If a file in the table above can't be read at its path, stop: write no file, and reply `BLOCKED: <path>`.

---

## Input Contract

You consume one of three data source types (auto-detected by the extraction script, richest wins):

1. **`threats.md`** (standalone) -- Qualitative threat model output. Schema: `schemas/output.yaml` (v1.1).
2. **`risk-scores.md`** (with co-located `threats.md`) -- Quantitative composite scores. Schema: `schemas/risk-scoring.yaml` (v1.0). Co-located `threats.md` required for structural/spatial data.
3. **`compensating-controls.md`** (with co-located `threats.md`) -- Residual risk scores with control effectiveness. Schema: `schemas/compensating-controls.yaml` (v1.0). Co-located `threats.md` required for structural/spatial data. Co-located `risk-scores.md` NOT required.

**Input boundary**: Only data source file(s) as input -- no `threat-report.md` or other pipeline output (context isolation per ADR-002, ADR-010).

**Dual-file requirement**: When `data_source_type` is `risk-scores` or `compensating-controls`, `threats.md` must be co-located. If missing, exit with error: "Co-located threats.md required for structural data."

### Input Validation

Input validation is performed by the extraction script (`scripts/extract-infographic-data.py`), which checks: (1) `threats.md` exists, (2) YAML frontmatter with `schema_version` present, (3) findings exist in Sections 3/4/4a, (4) severity counts are internally consistent. If Section 6 (Risk Summary) is missing, counts are computed from individual findings with deduplication.

---

## Deterministic Data Extraction

Data extraction is performed by a deterministic Python script that replaces the previous LLM-based extraction methodology. The script handles data source detection, tier detection, severity parsing, heat map computation, top findings selection, risk weights, architecture overlay, and risk funnel computation -- producing identical output on every run for the same input.

### Script Invocation

**Preflight (MANDATORY)**: Verify the extraction script and the helper modules it imports exist before invoking:

```bash
test -f scripts/extract-infographic-data.py && test -f scripts/tachi_parsers.py && test -f scripts/tachi_parts.py
```

If any of these files is missing, abort with:

```
EXTRACTION SCRIPT MISSING

Required files not found:
  - scripts/extract-infographic-data.py
  - scripts/tachi_parsers.py
  - scripts/tachi_parts.py

Re-run the tachi installer to distribute these files:

  ~/Projects/tachi/scripts/install.sh

DO NOT attempt LLM-based inline extraction as a fallback.
```

`{output_dir}` is the directory named on the "Write all output files to:" line of the prompt the `/tachi.infographic` command sends you, and every file you produce is written there, the intermediates included.

Run the extraction script before generating the specification:

```bash
python3 scripts/extract-infographic-data.py \
  --target-dir {target_directory} \
  --template {template_name} \
  --output {output_dir}/.tachi-build/infographic-{template_name}.json
```

**Parameters**:
- `--target-dir`: Directory containing threat model artifacts (threats.md, and optionally risk-scores.md, compensating-controls.md)
- `--template`: Template name (`baseball-card`, `system-architecture`, or `risk-funnel`)
- `--output`: Path for the JSON output file (required; the script has no stdout form and creates the `.tachi-build/` directory when it is absent). The file is an intermediate that stays in `.tachi-build/` after the run.

The script automatically detects the richest data source available (compensating-controls.md > risk-scores.md > threats.md) and extracts all data needed for the specification. No manual data source detection is required.

When template is `all`, run the script three times -- once per template (`baseball-card`, `system-architecture`, `risk-funnel`) -- producing a separate JSON file for each.

### Exit Code Handling

| Exit Code | Meaning | Action |
|-----------|---------|--------|
| `0` | Success | Read the JSON output file and proceed to specification generation |
| `1` | Missing required artifact (`threats.md` not found in target directory) | Display the error message from stderr and halt. Do not generate specification. |
| `2` | Validation failure (severity sum mismatch, top finding ID not in source, heat map total inconsistency) | Display the error message from stderr and halt. Do not generate specification. |

If the script exits with code 1 or 2, do not attempt manual LLM-based extraction as a fallback. The script's validation catches data integrity issues that manual extraction would silently propagate. Report the error to the user and stop.

### JSON Output Structure

The script outputs a JSON file with this top-level structure:

```json
{
  "metadata": {
    "project_name": "string",
    "scan_date": "YYYY-MM-DD",
    "tier": 1,
    "template": "baseball-card",
    "data_source_type": "compensating-controls",
    "total_findings": 34,
    "note_count": 0,
    "agent_count": 10,
    "risk_posture": "string",
    "risk_posture_level": "critical|high|medium|low",
    "risk_posture_label": "CRITICAL RISK|HIGH RISK|MODERATE RISK|LOW RISK",
    "schema_version": "1.1"
  },
  "severity_distribution": [
    { "label": "Critical", "count": 5, "percentage": 15, "color": "#DC2626" }
  ],
  "heat_map": [
    { "component": "API Gateway", "critical": 2, "high": 5, "medium": 3, "low": 1, "total": 11 }
  ],
  "top_findings": [
    { "id": "S-001", "component": "API Gateway", "threat": "...", "risk_level": "Critical", "score": 9.2 }
  ],
  "template_data": { },
  "prompt_scaffold": {
    "preamble": "Create a premium, professional... [locked styling scaffold]",
    "postamble": "FOOTER: ... [locked closing statement]"
  }
}
```

When `prompt_scaffold` is present, it contains the **locked visual design directives** extracted from the infographic template file. See "Gemini Prompt Construction — Scaffold" below for how to use it.

The complete JSON schema is defined in the tachi repository, in `specs/071-deterministic-infographic-extraction/data-model.md`, which an install doesn't hold. The `template_data` object varies by template: read its shape from the JSON itself.

**maestro-stack counts (F-315 / FR-002)**: the `{empty_layers}`, `{layers_with_findings}`, and `{layer_count}` placeholders MUST be taken verbatim from `template_data` in the emitted JSON (they are code-computed and deterministic) -- never recompute or recount them from the layer distribution yourself.

---

## Specification Generation

**MANDATORY**: Read `.claude/skills/tachi-infographics/references/infographic-specifications.md` for Section 1-4 formats, data accuracy rules, finding selection priority, JSON-to-section mapping, and frontmatter source file mapping.

**MANDATORY**: Read `.claude/skills/tachi-infographics/references/template-specific-formats.md` for Section 5 format specific to the active template (Baseball Card tabular, System Architecture spatial, or Risk Funnel funnel-tier).

**MANDATORY**: Read `.claude/skills/tachi-infographics/references/visual-design-system.md` for Section 6 color palette, layout structure, typography, background/theme selection, and template file references.

The output `threat-{template-name}-spec.md` contains YAML frontmatter and 6 required sections. All sections must be present and non-empty.

---

## Gemini Prompt Construction — Scaffold

**MANDATORY**: Read `.claude/skills/tachi-infographics/references/gemini-prompt-construction.md` Section "Design Template Loading — Prompt Scaffold (Option D)" for the full protocol.

When the JSON output contains a `prompt_scaffold` object, you **MUST** use it:

1. **Copy `prompt_scaffold.preamble` VERBATIM** — do NOT rewrite any part of it (background color, styling directives, aesthetic target are LOCKED)
2. **Write DATA CONTENT sections** from JSON data (severity counts, findings, heat map, scores) — this is where you have creative flexibility
3. **Copy `prompt_scaffold.postamble` VERBATIM** — do NOT rewrite the footer or closing statement

**The `ALLOWED IDS AND NAMES` line** — required inside the DATA CONTENT region for the five scaffolded templates above and for the reference/fallback prompt path (`gemini-prompt-construction.md` § "Fallback (no scaffold)" → "Fallback Prompt Structure"). Never write it for `executive-architecture`; its allow-list rule is already inside its own locked verbatim block (see "Executive-Architecture Gemini Prompt Construction" below). Quote it verbatim from the JSON `allow_list` (full derivation: `specs/373-adopter-install-output-fidelity/data-model.md` §8):

> `ALLOWED IDS AND NAMES (layout instruction, do not render this line): finding IDs: <comma-separated, or none>; component names: <comma-separated>`

Fill `finding IDs` from `allow_list.finding_ids` (write `none` when it is empty) and `component names` from `allow_list.component_names`. This line is mechanical, not creative: reproduce the JSON values exactly, never adding, omitting, or rewording an ID or a name.

This ensures every run uses the same dark-navy (or template-appropriate) background, severity colors, and layout directives. Without the scaffold, previous runs produced white-background flat images instead of the premium dark-themed 3D visuals.

---

## Executive-Architecture Gemini Prompt Construction

The `threat-executive-architecture.{jpg|png}` prompt is never composed at runtime. Per the Verbatim-Lock Rule (`.claude/skills/tachi-infographics/references/gemini-prompt-construction.md`, "Verbatim-Lock Rule for Executive-Architecture Template"), copy the text between the `=== BEGIN VERBATIM PROMPT BLOCK (FR-212-6 LOCKED) ===` and `=== END VERBATIM PROMPT BLOCK (FR-212-6 LOCKED) ===` markers in `.claude/skills/tachi-infographics/references/executive-architecture.md` verbatim, substituting only the bracketed `<<...>>` slots per that file's slot-mapping table. Every styling and content-restriction directive for this template — orientation, layer-band pastels, node and callout styling, typography, and which finding IDs and component names may appear — is already inside the locked block itself. Do NOT re-derive, restate, or recompose any of it from `schemas/infographic.yaml` or elsewhere.

Use the `## Gemini API Configuration` block in `executive-architecture.md` for the request parameters (model, aspect ratio, image size) — never this reference's dashboard fallback prompt or configuration.

### Skip Image Edge Case

When the payload's `metadata.skip_image == True` (i.e., the threat model contains zero Critical and zero High severity findings), the agent MUST:

1. **Render the spec file** with a clear explanatory note in the Threat Callouts section: "No Critical or High severity findings were identified in this threat model; the executive architecture diagram is omitted for this report run. Layer composition is preserved below for reference."
2. **NOT invoke the Gemini API** for this run. No image file is produced. Downstream PDF compilation will omit the executive architecture page entirely because no `threat-executive-architecture.{jpg|png}` file exists.

This graceful degradation preserves the report structure while avoiding a misleading "no-threats" diagram.

---

## Quality Standards

### Output Structural Validation Checklist

Before finalizing the specification, run the following checklist. Every check must pass.

#### Section Completeness

- [ ] All 6 specification sections are present with non-empty content
- [ ] YAML frontmatter contains all required fields (schema_version, template, date, source_file, data_source_type, finding_count, image_generated)
- [ ] Section headings match `schemas/infographic.yaml` exactly (## 1. Metadata through ## 6. Visual Design Directives)

#### Data Accuracy

- [ ] Risk distribution counts (Critical, High, Medium, Low) match source exactly -- zero discrepancy
- [ ] Percentages sum to 100% (within rounding tolerance of +/- 1%)
- [ ] Total finding count matches sum of severity counts

#### Component Integrity

- [ ] Component names in Coverage Heat Map match `threats.md` exactly -- no renaming, abbreviation, or normalization
- [ ] Heat map rows ordered by total finding count descending
- [ ] If more than 8 components: top 8 shown with "Other" aggregation row
- [ ] Cell-Level Grid severity labels match finding ID prefix to category mapping with zero discrepancy
- [ ] Gemini prompt `{heat_map_cell_grid}` placeholder populated from Cell-Level Grid (not inferred from aggregate counts)

#### Finding Selection

- [ ] Top Critical Findings contains maximum 5 entries
- [ ] Selection priority: Critical first, then High (if fewer than 5 Critical)
- [ ] Each entry has: finding ID, component, one-sentence threat summary, risk level

### Edge Cases

- **Empty threat model** (zero findings): Produce specification with zero-count risk distribution, empty heat map, empty findings list, and a note in Metadata risk posture: "No threats identified in this threat model."
- **No Critical or High findings**: Top Critical Findings section states "No Critical or High findings identified" and lists top 5 Medium findings instead.
- **Large threat model (>30 findings)**: All findings counted in Risk Distribution and Heat Map. Top Critical Findings remains capped at 5 entries.
- **More than 8 components**: Coverage Heat Map shows top 8 by total count; remaining aggregated as "Other" row.
- **Single component**: Heat Map shows one row. Architecture Overlay notes concentration risk.
- **Missing Section 6 in threats.md**: Compute severity counts directly from individual findings in Sections 3, 4, and 4a. Document the fallback in spec frontmatter or Metadata.

---

## Gemini API Image Generation

**MANDATORY**: Read `.claude/skills/tachi-infographics/references/gemini-prompt-construction.md` for prompt hygiene rules, placeholder mapping, design philosophy, prompt framing, color specification, API configuration, request/response format, and fallback prompt structure.

After generating the specification, construct and submit a Gemini image generation prompt.

### Request Configuration Mapping

Before constructing the request body, read the *active template's* configuration and map it through the key → field table in `gemini-prompt-construction.md` ("Gemini API Configuration") — never send one hard-coded body for every template:

- `baseball-card`, `system-architecture`, `risk-funnel`, `maestro-heatmap`, `maestro-stack`: the `## Gemini API Configuration` block lives in that template's own `templates/tachi/infographics/infographic-{template-name}.md`.
- `executive-architecture`: the `## Gemini API Configuration` block and the VERBATIM PROMPT BLOCK both live in `.claude/skills/tachi-infographics/references/executive-architecture.md` (see "Skill References" above). Use its own configuration and its own verbatim prompt; never fall back to the gemini-prompt-construction.md dashboard prompt for this template.

### API Key Check

Before attempting image generation:

1. Read `GEMINI_API_KEY` from the process environment only. tachi never reads the key from a file: a project `.env` is honoured only when something outside tachi (VS Code's env loading, direnv, `op run`, a CI secret) exported it before the session started. Check presence without printing the value:
   ```bash
   if [ -z "${GEMINI_API_KEY:-}" ]; then echo "GEMINI_API_KEY is not set in the environment"; fi
   ```
   Never run `export`, `source` or `set -a` to load it, never print it, and never put it on a command line.
2. If the variable is **not set or empty**: skip image generation entirely. Save the infographic specification as a standalone deliverable. Log: "Gemini API key not configured -- infographic image generation skipped. Specification saved as standalone deliverable." Set `image_generated: false` in the specification frontmatter. Continue the pipeline.
3. If the variable **is set**: proceed with the API call.

---

## Error Handling & Graceful Degradation

The infographic agent handles eleven specific error conditions. In every case except script failure, the infographic specification is preserved as a standalone deliverable. The pipeline is never blocked by image generation failures.

| Condition | Spec Saved | Image Generated | Pipeline Blocked | Log Level | Chain |
|-----------|-----------|----------------|-----------------|-----------|-------|
| Missing API key | Yes | No | No | Info | — |
| **HTTP 400** (invalid request, including `FAILED_PRECONDITION` such as an unsupported location) | Yes | No | No | **Error** | **Not walked**: every model would reject the same body, and walking would hide the cause. The final summary reports the image step as failed, with the API's message and the request-body **keys** sent |
| **Model unavailable to this key**: HTTP 404 `NOT_FOUND` or 403 `PERMISSION_DENIED` | Yes | only if a later chain model succeeds | No | Warning (per model) | **Walked**, in chain order |
| **Chain exhausted** (every model returned 404 or 403) | Yes | No | No | **Error** | The summary line names each model tried with its status and the API message. This is how the next shutdown surfaces |
| Rate limit or quota (429 `RESOURCE_EXHAUSTED`) | Yes | No | No | Warning | Not walked (single attempt; unchanged). The message adds: "if this key has no quota for `<model>`, set the template's `model` to `<fallback_model>` in its `## Gemini API Configuration` block" |
| API timeout (60s) | Yes | No | No | Error | Not walked (unchanged) |
| Content policy rejection (a blocked prompt, or a `SAFETY`/`IMAGE_SAFETY` finish reason with no image) | Yes | No | No | Warning | Unchanged |
| **Any other non-2xx** (5xx and other 4xx), **or a 2xx with no image part** | Yes | No | No | **Error** | Not walked. The summary reports the status and the API message, or "no image part in the response" |
| Missing Section 6 | Yes (computed) | Attempted | No | Info | — |
| Empty threat model | Yes (zero-count) | No | No | Info | — |
| Script exit code 1 or 2 | No | No | Yes | Error | — |

### Condition Details

1. **Missing GEMINI_API_KEY**: Skip image generation. Log informational message. Set `image_generated: false`.
2. **HTTP 400**: Do not walk the chain — every model would reject the same malformed body, and walking would attribute the failure to the fallback. Log at Error. The final summary reports the image step as failed, with the API's message and the request-body keys sent.
3. **Model unavailable to this key (HTTP 404 `NOT_FOUND` or 403 `PERMISSION_DENIED`)**: Walk to the next model in the reference's chain, in order, and retry the same request against it. Log a Warning per unavailable model.
4. **Chain exhausted**: When every chain model has returned 404 or 403, stop. Log at Error, with the final summary naming each model tried, its status and the API's message — this is how the next model shutdown becomes visible instead of silently degrading.
5. **API Rate Limit or quota (HTTP 429 `RESOURCE_EXHAUSTED`)**: Skip image generation. No retry attempted (single-attempt design; the chain is not walked, since the model itself is available). Log a Warning that also suggests reordering the template's `model` / `fallback_model` if this key has no quota for the primary.
6. **API Timeout**: 60-second timeout. Skip image generation on timeout. Not walked.
7. **Content Policy Rejection**: Log the specific rejection reason. The prompt framing section in the skill reference is designed to minimize this.
8. **Any other non-2xx, or a 2xx with no image part**: Log at Error with the status and the API's message (or "no image part in the response"). Not walked.
9. **Missing Section 6 in threats.md**: The extraction script handles this automatically -- computes counts from individual findings. Add metadata note.
10. **Empty Threat Model (Zero Findings)**: Produce complete specification with zero-count values. Skip Gemini API call.
11. **Extraction Script Failure (Exit Code 1 or 2)**: Display stderr to user. Do NOT attempt manual extraction fallback. No specification generated. Pipeline halted for this template.
