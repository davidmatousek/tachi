#!/usr/bin/env python3
"""Deterministic extraction of structured data from tachi pipeline markdown artifacts.

Reads threats.md, risk-scores.md, compensating-controls.md, and threat-report.md
from a target directory and writes a Typst data file (report-data.typ) with all
variable bindings needed by the security report templates.

Modes:
  --target-dir DIR --output FILE --template-dir DIR
      Write report-data.typ to FILE; image and brand paths are computed relative
      to the template directory. Rendered diagrams (attack-trees/,
      attack-chains/) and corrected infographic copies are written next to the
      artifacts in DIR.
  --target-dir DIR --build-dir PATH [--template-dir DIR]
      Build-directory mode (isolated operation). The extractor owns PATH, a
      throwaway copy of the report template, so a run never writes under
      templates/. It removes any existing PATH, copies the template (default
      templates/tachi/security-report/) into it, lays DIR/report-config.typ over
      the template's default when present, writes report-data.typ there and
      computes every image and brand path relative to PATH. Compile with:
        typst compile PATH/main.typ OUT/security-report.pdf --root .
      OUT is the output directory: the directory that contains PATH's
      .tachi-build/. In this mode the extractor writes only under OUT and the
      system temp directory, and only reads DIR: report-data.typ and the
      template copy in PATH, the attack-tree and attack-chain PNGs in
      OUT/attack-trees/ and OUT/attack-chains/, and a corrected copy of a
      mislabeled infographic in OUT. --cleanup-mislabeled-images deletes a
      file only when it lies in OUT.
  --remove-build-dir PATH
      Remove a build directory (use it after a verified compile).

Build-directory guard (--build-dir and --remove-build-dir; exit 2 when it fails):
the resolved path must lie below the resolved working directory (never the
working directory itself or a parent of it), must end in
.tachi-build/security-report, must not overlap the template directory or contain
--target-dir, and neither it nor any component below the working directory may
be a symlink.

Environment:
  TACHI_MMDC_PUPPETEER_CONFIG  absolute path to a regular file. When set, both
                               mmdc invocations get "-p <path>" (Linux/WSL2
                               sandboxed sessions). Any other value fails loud.

Exit codes:
  0 — success
  1 — missing required artifact (threats.md)
  2 — validation failure (severity sum mismatch, duplicate IDs, etc.), or a
      --build-dir / --remove-build-dir path that fails the guard or cannot be
      prepared
"""

import argparse
import filecmp
import functools
import os
import re
import concurrent.futures
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

if __name__ == "__main__":
    sys.dont_write_bytecode = True  # no bytecode cache for the import below (feature 391, FR-007)
sys.path.insert(0, str(Path(__file__).resolve().parent))

from tachi_parsers import (
    EXIT_SUCCESS,
    EXIT_MISSING_ARTIFACT,
    EXIT_VALIDATION_FAILURE,
    SEVERITY_ORDER,
    SEVERITY_ORDINAL,
    MAESTRO_LAYERS,
    MAESTRO_LAYER_HEADING,
    classify_maestro_coverage_state,
    component_layers,
    finding_layer_of,
    parse_finding_layers,
    escape_typst_string,
    parse_frontmatter,
    parse_baseline_frontmatter,
    parse_resolved_findings,
    compute_delta_counts,
    delta_status_by_id,
    apply_delta_status,
    warn_delta_scope,
    compute_risk_posture,
    parse_markdown_table,
    match_heading,
    parse_project_name,
    detect_artifacts,
    determine_tier,
    parse_threats_severity,
    parse_risk_scores_severity,
    _empty_severity,
    parse_threats_findings,
    parse_risk_scores_findings,
    composite_scores_by_id,
    parse_component_distribution,
    parse_scope_data,
    parse_compensating_controls_md,
    parse_attack_chains,
    parse_chain_outcome,
    read_chain_outcome,
    chain_outcome_text,
    strip_bold,
    decode_references,
    _extract_source_attribution_block,
    _extract_source_attribution,
)

# SLA mapping by severity for remediation actions
SLA_BY_SEVERITY = {
    "Critical": "7d",
    "High": "14d",
    "Medium": "30d",
    "Low": "90d",
}


# =============================================================================
# Threat Report Parser (T021)
# =============================================================================

def parse_threat_report_md(content: str) -> dict:
    """Parse threat-report.md for executive narrative and remediation timeline.

    Extracts:
    - Executive narrative from Section 1: Risk Posture + Top 5 Threats + Key Recommendations
      (truncated to 2000 chars)
    - Remediation timeline entries from Section 1: Remediation Timeline subsection
    """
    result = {
        "executive_narrative": None,
        "remediation_timeline": [],
    }

    if not content or not content.strip():
        return result

    lines = content.split("\n")

    # Find Section 1 boundaries
    sec1_start = None
    sec1_end = len(lines)
    for i, line in enumerate(lines):
        if re.match(r"^##\s+1\.\s+Executive Summary", line):
            sec1_start = i + 1
        elif sec1_start is not None and re.match(r"^##\s+\d+\.", line):
            sec1_end = i
            break

    if sec1_start is None:
        return result

    # Identify subsection boundaries within Section 1
    subsections = {}  # name -> [start_line, end_line]
    sub_order = []
    for i in range(sec1_start, sec1_end):
        match = re.match(r"^###\s+(.+)", lines[i])
        if match:
            name = match.group(1).strip()
            subsections[name] = [i + 1, sec1_end]
            sub_order.append(name)
            # Close previous subsection
            if len(sub_order) >= 2:
                subsections[sub_order[-2]][1] = i

    # Build executive narrative. Preferred shape: Risk Posture / Top 5 Threats /
    # Key Recommendations ### subsections (for threat-report agent versions that
    # emit them). Fallback: the entire prose block under ## 1. Executive Summary
    # — the current agent writes a single narrative with bold-label paragraphs
    # (**Risk profile**, **Most critical unresolved exposure**, **New findings**)
    # rather than labeled subsections.
    narrative_sections = [
        "Risk Posture",
        "Top 5 Threats by Business Impact",
        "Key Recommendations",
    ]
    narrative_parts = []
    for name in narrative_sections:
        if name in subsections:
            start, end = subsections[name]
            text = "\n".join(lines[start:end]).strip()
            if text:
                narrative_parts.append(text)

    if not narrative_parts:
        # Remediation Timeline is parsed structurally below; exclude it from
        # the narrative fallback to avoid duplication when the agent happens
        # to emit both prose and a ### Remediation Timeline subsection.
        prose_end = sec1_end
        if "Remediation Timeline" in subsections:
            prose_end = min(prose_end, subsections["Remediation Timeline"][0] - 1)
        prose_text = "\n".join(lines[sec1_start:prose_end]).strip()
        if prose_text:
            narrative_parts.append(prose_text)

    if narrative_parts:
        # D3: decode before the cut, so the cut never splits a reference
        narrative = decode_references("\n\n".join(narrative_parts))
        if len(narrative) > 2000:
            narrative = narrative[:2000]
        result["executive_narrative"] = narrative

    # Parse Remediation Timeline
    if "Remediation Timeline" in subsections:
        start, end = subsections["Remediation Timeline"]
        for i in range(start, end):
            line = lines[i].strip()
            if line.startswith("- **"):
                match = re.match(
                    r"^-\s+\*\*(\w[\w\-]*)\*\*\s+\((\d+)\s+(\w+)\s+findings?\)",
                    line,
                )
                if match:
                    result["remediation_timeline"].append({
                        "timeline": match.group(1),
                        "count": int(match.group(2)),
                        "severity": match.group(3),
                    })

    return result


# =============================================================================
# Recommendation Resolution (K13.1, data-model.md §7, FR-K13.1)
# =============================================================================

# These constants and their exact strings are the extraction-data-contract.md
# "Recommendations (K13.1)" contract.
REC_FALLBACK_PREFIX = "Threat-model mitigation: "
REC_PLACEHOLDER = "No recommendation available"


def _placeholder_if_empty(text: str) -> str:
    """Return REC_PLACEHOLDER when ``text`` is empty or whitespace-only.

    Applied on every data tier, after any tier-specific fallback has been
    tried (data-model.md §7): "an empty recommendation text becomes
    REC_PLACEHOLDER" regardless of tier.
    """
    return text if text and text.strip() else REC_PLACEHOLDER


def _section4_has_content(cc_content: str) -> bool:
    """True when compensating-controls.md Section 4 (Recommendations) has a
    non-empty body — the K13.1 drift signal (data-model.md §7): "warns when
    Section 4 has content but zero recommendations join".

    Checks the raw markdown rather than duplicating
    parse_compensating_controls_md's own Section 4 join map, which is a
    local variable inside that parser — tachi_parsers.py has no W2 writer
    (AR-3), so this reads the text independently from the extractor side.
    """
    start = match_heading(r"^##\s+4\.\s+Recommendations", cc_content)
    if start is None:
        return False
    for line in cc_content.split("\n")[start + 1:]:
        if re.match(r"^##\s+\d+\.", line):
            break
        if line.strip():
            return True
    return False


def _apply_recommendation_fallback(findings: list, threats_content: str) -> None:
    """Resolve each Tier-1 finding's ``recommendation`` via the K13.1 chain.

    1. the analyzer recommendation, already joined by
       parse_compensating_controls_md from compensating-controls.md
       Section 4 — left untouched when present;
    2. REC_FALLBACK_PREFIX + the threats.md Section 7 Mitigation column,
       when that mitigation is non-empty;
    3. REC_PLACEHOLDER.

    The prefix fallback (step 2) is Tier-1 only (PD-19, data-model.md §7).
    Mutates ``findings`` in place so the finding cards
    (findings-detail.typ:95), the remediation roadmap
    (build_remediation_actions) and the attack-path remediation
    (_get_finding_mitigation) all read the same resolved text.
    """
    mitigation_by_id = {}
    for row in parse_markdown_table(threats_content, "## 7. Recommended Actions"):
        fid = row.get("Finding ID", "").strip()
        if fid:
            mitigation_by_id[fid] = row.get("Mitigation", "").strip()

    for finding in findings:
        if finding.get("recommendation", "").strip():
            continue
        section7_mitigation = mitigation_by_id.get(finding.get("id", ""), "")
        if section7_mitigation:
            finding["recommendation"] = REC_FALLBACK_PREFIX + section7_mitigation
        else:
            finding["recommendation"] = REC_PLACEHOLDER


# =============================================================================
# Remediation Actions (T023)
# =============================================================================

def build_remediation_actions(findings: list, tier: int,
                               cc_data: dict = None,
                               tr_data: dict = None) -> list:
    """Build remediation actions using source priority.

    Priority:
    1. compensating-controls.md recommendations (Tier 1 — findings have recommendation field)
    2. threat-report.md Remediation Timeline (Tier 2/3 — severity-based SLA)
    3. None (no remediation source available)
    """
    if not findings:
        return None

    # Source 1: Compensating controls (Tier 1)
    if tier == 1 and cc_data is not None:
        actions = []
        for f in findings:
            severity = f.get("residual_severity", "")
            actions.append({
                "severity": severity,
                "finding-id": f.get("id", ""),
                "finding-name": f.get("threat", ""),
                "recommendation": f.get("recommendation", ""),
                "sla": SLA_BY_SEVERITY.get(severity, "90d"),
                "status": f.get("control_status", "pending"),
            })
        return actions if actions else None

    # Source 2: Threat report with remediation timeline
    if tr_data is not None and tr_data.get("remediation_timeline"):
        actions = []
        for f in findings:
            if tier == 2:
                severity = f.get("severity", "")
                # K13.1: Tier 2 has no recommendation field of its own (the
                # card keeps its missing-key default) — the roadmap falls
                # back to the threat text, placeholder only when that's
                # empty too (data-model.md §7 row 2, FR-K13.1).
                rec_text = _placeholder_if_empty(f.get("threat", ""))
            else:  # tier == 3
                severity = f.get("risk_level", "")
                # Already resolved to REC_PLACEHOLDER when empty, in main()
                # (data-model.md §7 row 3) — the roadmap inherits it as-is.
                rec_text = f.get("mitigation", "")
            actions.append({
                "severity": severity,
                "finding-id": f.get("id", ""),
                "finding-name": f.get("threat", ""),
                "recommendation": rec_text,
                "sla": SLA_BY_SEVERITY.get(severity, "90d"),
                "status": "pending",
            })
        return actions if actions else None

    # Source 3: No remediation source
    return None


# =============================================================================
# MAESTRO Data Parsing
# =============================================================================

# Aliases for shared constants
_MAESTRO_LAYERS = MAESTRO_LAYERS
_SEVERITY_ORDINAL = SEVERITY_ORDINAL
_MAESTRO_HEADING = MAESTRO_LAYER_HEADING


def parse_maestro_data(threats_content):
    """Parse MAESTRO layer data from threats.md for report-data.typ.

    Extracts:
    - Section 6 "Risk by MAESTRO Layer" table for per-layer aggregates
    - Section 3/4 agent tables for the findings, with the layer of each one
    - Groups findings by layer for the MAESTRO findings page

    Returns dict with:
      - has_maestro_data (bool)
      - maestro_layer_distribution (list of dicts)
      - most_exposed_layer (str)
      - maestro_findings_by_layer (list of layer groups)
    """
    result = {
        "has_maestro_data": False,
        "maestro_layer_distribution": [],
        "most_exposed_layer": "",
        "maestro_findings_by_layer": [],
    }

    if not threats_content or not threats_content.strip():
        return result

    # --- Parse Section 6 layer distribution table ---
    # Matches the heading at level 3 or level 4 (K10, FR-K10.1): some inputs
    # render it as "### Risk by MAESTRO Layer" rather than the canonical "####".
    maestro_start = match_heading(_MAESTRO_HEADING, threats_content)
    layer_dist = parse_markdown_table(threats_content, start_line=maestro_start) if maestro_start is not None else []
    parsed_layers = []
    for row in layer_dist:
        layer_raw = row.get("MAESTRO Layer", "").strip()
        if not layer_raw:
            continue
        # Handle both em-dash (—) and en-dash (–) for robustness
        parts = layer_raw.split("\u2014", 1)  # em-dash
        if len(parts) < 2:
            parts = layer_raw.split("\u2013", 1)  # en-dash fallback
        if len(parts) == 2:
            layer_id = parts[0].strip()
            layer_name = parts[1].strip()
        else:
            layer_id = layer_raw
            layer_name = ""

        try:
            finding_count = int(row.get("Finding Count", "0").strip())
        except ValueError:
            finding_count = 0

        highest_severity = row.get("Highest Severity", "").strip()

        parsed_layers.append({
            "layer_id": layer_id,
            "layer_name": layer_name,
            "finding_count": finding_count,
            "highest_severity": highest_severity,
            # Feature 311 (ADR-047 D2): classify the carried Section-6 token into
            # the coverage_state enum. Threaded onto maestro_layer_distribution
            # here and onto the maestro_findings_by_layer group records below
            # (HIGH-A: the grouped structure is what main.typ passes to the page).
            "coverage_state": classify_maestro_coverage_state(finding_count, highest_severity),
        })

    result["maestro_layer_distribution"] = parsed_layers

    # --- Parse Section 3/4 per-finding MAESTRO layer ---
    # With Section 1's MAESTRO Layer column, a finding's layer is its component's (FR-19, pr2 §6). Without it, the row's cell stands.
    layers = parse_finding_layers(threats_content) if component_layers(threats_content) is not None else None
    lines = threats_content.split("\n")
    per_finding = []

    agent_sections = []
    for i, line in enumerate(lines):
        if re.match(r"^###\s+[34]\.\d+\s+", line):
            agent_sections.append(i)

    for sec_start in agent_sections:
        header_cols = None
        for i in range(sec_start + 1, len(lines)):
            stripped = lines[i].strip()
            if stripped.startswith("## ") or stripped.startswith("### "):
                break
            if not stripped.startswith("|"):
                continue
            # Parse header row
            if header_cols is None:
                cells = [decode_references(strip_bold(c.strip())) for c in stripped.split("|")[1:-1]]
                if cells and cells[0].lower() == "id":
                    header_cols = cells
                continue
            # Skip separator row
            if re.match(r"^\|[\s\-:|]+\|$", stripped):
                continue
            # Data row
            cells = [decode_references(strip_bold(c.strip())) for c in stripped.split("|")[1:-1]]
            if not cells or not cells[0]:
                continue
            fid = cells[0]
            if not fid or not re.match(r"^[A-Z]", fid):
                continue

            # Find column indices dynamically
            maestro_idx = None
            comp_idx = None
            threat_idx = None
            risk_idx = None
            if header_cols:
                for idx, col in enumerate(header_cols):
                    if col == "MAESTRO Layer":
                        maestro_idx = idx
                    elif col == "Component":
                        comp_idx = idx
                    elif col == "Threat":
                        threat_idx = idx
                    elif col == "Risk Level":
                        risk_idx = idx

            maestro_layer = ""
            if maestro_idx is not None and maestro_idx < len(cells):
                maestro_layer = cells[maestro_idx].strip()
            if layers is not None:
                maestro_layer = finding_layer_of(layers, fid)

            component = cells[comp_idx].strip() if comp_idx is not None and comp_idx < len(cells) else ""
            threat = cells[threat_idx].strip() if threat_idx is not None and threat_idx < len(cells) else ""
            risk_level = cells[risk_idx].strip() if risk_idx is not None and risk_idx < len(cells) else ""

            per_finding.append({
                "id": fid,
                "component": component,
                "maestro_layer": maestro_layer,
                "severity": risk_level,
                "threat": threat,
            })

    # --- Group findings by MAESTRO layer ---
    # Build layer_id -> {layer_name, findings} mapping
    layer_groups = {}

    # Pre-populate from distribution table to preserve canonical ordering
    for layer in parsed_layers:
        lid = layer["layer_id"]
        layer_groups[lid] = {
            "layer_id": lid,
            "layer_name": layer["layer_name"],
            "findings": [],
            # Feature 311 (HIGH-A): carry coverage_state onto the GROUP record —
            # this is the only structure main.typ passes to the MAESTRO page, so
            # the Typst n/a branch reads layer-group.at("coverage-state"). Sourced
            # from the matching parsed_layers row's classified Section-6 token.
            "coverage_state": layer["coverage_state"],
        }

    # Assign findings to layer groups
    for f in per_finding:
        layer_raw = f.get("maestro_layer", "")
        if not layer_raw:
            lid = "Unclassified"
            lname = "Unclassified"
        else:
            parts = layer_raw.split("\u2014", 1)
            lid = parts[0].strip().split("\u2013")[0].strip()  # handle both em-dash and en-dash
            lname = parts[1].strip() if len(parts) == 2 else lid

        if lid not in layer_groups:
            layer_groups[lid] = {
                "layer_id": lid,
                "layer_name": lname,
                "findings": [],
                # Feature 311: a group synthesized here exists ONLY because a
                # finding mapped to a layer the Section-6 table did not list, so
                # it is finding-bearing by construction → "findings".
                "coverage_state": "findings",
            }

        layer_groups[lid]["findings"].append({
            "id": f["id"],
            "component": f["component"],
            "severity": f["severity"],
            "threat": f["threat"],
        })

    # Sort layers: L1-L7 in canonical order, then Unclassified, then any others
    def layer_sort_key(lid):
        if lid in _MAESTRO_LAYERS:
            return (0, _MAESTRO_LAYERS.index(lid))
        elif lid == "Unclassified":
            return (1, 0)
        else:
            return (2, lid)

    sorted_layer_ids = sorted(layer_groups.keys(), key=layer_sort_key)
    findings_by_layer = [layer_groups[lid] for lid in sorted_layer_ids]

    result["maestro_findings_by_layer"] = findings_by_layer

    # --- Compute most exposed layer ---
    if parsed_layers:
        best = max(
            parsed_layers,
            key=lambda l: (
                l["finding_count"],
                _SEVERITY_ORDINAL.get(l["highest_severity"], 0),
            ),
        )
        if best["layer_name"]:
            result["most_exposed_layer"] = f"{best['layer_id']} \u2014 {best['layer_name']}"
        else:
            result["most_exposed_layer"] = best["layer_id"]

    # --- Determine if MAESTRO data is present ---
    has_data = bool(parsed_layers) or any(f.get("maestro_layer") for f in per_finding)
    result["has_maestro_data"] = has_data

    return result


# =============================================================================
# Attack Tree Parsing
# =============================================================================

def parse_attack_trees(target_dir: Path, findings: list, tr_content: str = None) -> list:
    """Parse attack tree files and cross-reference with findings data.

    Scans {target_dir}/attack-trees/ for all .md files (the attack-tree-delta
    agent emits {ID}-{slug}.md; _parse_attack_tree_file skips unrelated files
    by returning None when no Finding ID or Mermaid block is present). Falls
    back to inline trees in threat-report.md Section 5. Filters to Critical
    and High severity only, sorted by severity (Critical first) then finding ID.

    Args:
        target_dir: Directory containing tachi pipeline artifacts.
        findings: Parsed findings list for cross-referencing severity/mitigation.
        tr_content: Pre-loaded threat-report.md content (avoids redundant read).

    Returns:
        List of dicts with keys: id, component, severity, title, mermaid_code,
        mitigation, narrative, remediation.
    """
    # Build a lookup from finding ID to finding data
    findings_by_id = {}
    for f in findings:
        fid = f.get("id", "")
        if fid:
            findings_by_id[fid] = f

    entries = []
    attack_trees_dir = target_dir / "attack-trees"

    # Primary source: standalone attack tree files. The attack-tree-delta agent
    # writes files as {ID}-{slug}.md (e.g. "AG-1-mcp-stdio-no-human-gate.md").
    # Glob all .md files and let _parse_attack_tree_file filter by structure —
    # it returns None for files without a parseable Finding ID or Mermaid block.
    if attack_trees_dir.is_dir():
        tree_files = sorted(attack_trees_dir.glob("*.md"))
        for tree_file in tree_files:
            entry = _parse_attack_tree_file(tree_file, findings_by_id)
            if entry:
                entries.append(entry)

    # Fallback: inline trees from threat-report.md Section 5
    if not entries:
        if tr_content is None:
            tr_path = target_dir / "threat-report.md"
            if tr_path.exists():
                tr_content = tr_path.read_text(encoding="utf-8")
        if tr_content:
            entries = _parse_inline_attack_trees(tr_content, findings_by_id)

    # Filter to Critical and High only (ordinal >= 3)
    _MIN_ATTACK_PATH_SEVERITY = 3
    entries = [e for e in entries if SEVERITY_ORDINAL.get(e["severity"], 0) >= _MIN_ATTACK_PATH_SEVERITY]

    # Sort: highest severity first, then by finding ID
    entries.sort(key=lambda e: (-SEVERITY_ORDINAL.get(e["severity"], 0), e["id"].lower()))

    # Add narrative and remediation for each entry
    for entry in entries:
        entry["narrative"] = _build_narrative(entry)
        entry["remediation"] = _build_remediation(entry.get("mitigation", ""))

    return entries


# Finding IDs are parsed from attacker-influenced file content (the metadata
# table's "Finding ID" cell, or the H1 heading) and later interpolated into
# filesystem paths when rendering Mermaid diagrams (see _render_single).
# Restrict to a safe token before any downstream use: letters/digits/hyphens
# only, starting with a letter, no leading/trailing/consecutive hyphens. This
# admits canonical prefixes (S-1, AG-2, LLM-3) and multi-letter/zero-padded
# variants seen in real attack-tree output (AGP-01, TE-1, CHAIN-001) while
# rejecting path separators and traversal sequences (tachi-VULN-217a46966920,
# CWE-22).
_SAFE_FINDING_ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9]*(?:-[A-Za-z0-9]+)*$")


def _is_safe_finding_id(finding_id: str) -> bool:
    """True if finding_id is safe to interpolate into a filesystem path."""
    return bool(finding_id) and bool(_SAFE_FINDING_ID_RE.match(finding_id))


def _parse_attack_tree_file(filepath: Path, findings_by_id: dict) -> dict:
    """Parse a single attack tree markdown file.

    Expected format:
      # Attack Tree: {ID} -- {Title}
      | Field | Value |
      |-------|-------|
      | Finding ID | {ID} |
      | Component | {component} |
      | Risk Level | {severity} |
      | Threat | {title} |
      ```mermaid
      ...
      ```
    """
    content = filepath.read_text(encoding="utf-8")

    # Parse metadata table
    meta = {}
    lines = content.split("\n")
    in_table = False
    for line in lines:
        stripped = line.strip()
        if stripped.startswith("| Field"):
            in_table = True
            continue
        if in_table and stripped.startswith("|---"):
            continue
        if in_table and stripped.startswith("|"):
            cells = [decode_references(c.strip()) for c in stripped.split("|")[1:-1]]
            if len(cells) >= 2:
                meta[cells[0]] = cells[1]
        elif in_table and not stripped.startswith("|"):
            in_table = False

    finding_id = meta.get("Finding ID", "").strip()
    component = meta.get("Component", "").strip()
    file_severity = meta.get("Risk Level", "").strip()
    title = meta.get("Threat", "").strip()

    # Fallback: extract finding ID and title from H1 heading when the metadata
    # table is absent. Supports "# Attack Tree: AG-1 -- Title" and "# AG-1: Title".
    if not finding_id:
        for line in lines:
            stripped = line.strip()
            if not stripped.startswith("# "):
                continue
            heading = stripped[2:].strip()
            m = re.match(r"^Attack Tree:\s+(\S+?):?\s+[-\u2014]+\s+(.*)$", heading)
            if m:
                finding_id = m.group(1)
                title = title or decode_references(m.group(2).strip())
                break
            m = re.match(r"^([A-Za-z]+-\d+):\s+(.*)$", heading)
            if m:
                finding_id = m.group(1)
                title = title or decode_references(m.group(2).strip())
                break
        if not finding_id:
            return None

    # finding_id originates from file content (table cell or heading
    # fallback above) and is later used to build filesystem paths -- reject
    # anything that isn't a safe ID token before it reaches that code
    # (tachi-VULN-217a46966920, CWE-22).
    if not _is_safe_finding_id(finding_id):
        print(f"Warning: skipping attack tree with unsafe Finding ID {finding_id!r}", file=sys.stderr)
        return None

    # Extract Mermaid code block
    mermaid_code = _extract_mermaid_block(content)
    if not mermaid_code:
        return None

    # Cross-reference with findings for authoritative severity and mitigation
    finding = findings_by_id.get(finding_id, {})
    # Authoritative severity from findings data
    severity = _get_finding_severity(finding) or file_severity
    component = component or finding.get("component", "")
    title = title or finding.get("threat", "")
    mitigation = _get_finding_mitigation(finding)

    return {
        "id": finding_id,
        "component": component,
        "severity": severity,
        "title": title,
        "mermaid_code": mermaid_code,
        "mitigation": mitigation,
    }


def _parse_inline_attack_trees(content: str, findings_by_id: dict) -> list:
    """Extract inline attack trees from threat-report.md Section 5."""
    entries = []
    lines = content.split("\n")

    # Find Section 5 boundaries
    sec5_start = None
    sec5_end = len(lines)
    for i, line in enumerate(lines):
        if re.match(r"^##\s+5\.\s+Attack Tree", line):
            sec5_start = i
        elif sec5_start is not None and re.match(r"^##\s+\d+\.", line):
            sec5_end = i
            break

    if sec5_start is None:
        return entries

    # Find each attack tree subsection: "## Attack Tree: {ID}" or "### {ID}"
    # Captured IDs may carry a trailing colon from the "### AG-1: Title" form, so
    # strip it before use — otherwise the findings_by_id lookup silently misses.
    current_id = None
    current_start = None

    for i in range(sec5_start, sec5_end):
        line = lines[i].strip()
        id_match = re.match(r"^###?\s+(?:Attack Tree:\s*)?(\S+)", line)
        if id_match and i > sec5_start:
            if current_id and current_start:
                block = "\n".join(lines[current_start:i])
                entry = _parse_inline_tree_block(current_id, block, findings_by_id)
                if entry:
                    entries.append(entry)
            current_id = id_match.group(1).rstrip(":")
            current_start = i

    # Handle last block
    if current_id and current_start:
        block = "\n".join(lines[current_start:sec5_end])
        entry = _parse_inline_tree_block(current_id, block, findings_by_id)
        if entry:
            entries.append(entry)

    return entries


def _parse_inline_tree_block(finding_id: str, block: str, findings_by_id: dict) -> dict:
    """Parse a single inline attack tree block from threat-report.md."""
    # finding_id comes from the Section-5 heading text in threat-report.md --
    # just as attacker-influenced as _parse_attack_tree_file's table cell /
    # heading fallback, and used the same way downstream to build filesystem
    # paths in _render_single. An id that resolves back inside the render
    # dir (e.g. "x/../y") or carries a NUL byte passed the write-site
    # containment check there and still crashed the run with an uncaught
    # FileNotFoundError/ValueError (tachi-VULN-217a46966920 delta review,
    # D-2). Apply the same guard here, at parse time, as the other site.
    if not _is_safe_finding_id(finding_id):
        print(f"Warning: skipping inline attack tree with unsafe Finding ID {finding_id!r}", file=sys.stderr)
        return None

    mermaid_code = _extract_mermaid_block(block)
    if not mermaid_code:
        return None

    finding = findings_by_id.get(finding_id, {})
    severity = _get_finding_severity(finding)
    component = finding.get("component", "")
    title = finding.get("threat", "")
    mitigation = _get_finding_mitigation(finding)

    return {
        "id": finding_id,
        "component": component,
        "severity": severity or "Unknown",
        "title": title,
        "mermaid_code": mermaid_code,
        "mitigation": mitigation,
    }


def _extract_mermaid_block(content: str) -> str:
    """Extract the first Mermaid code block from content."""
    match = re.search(r"```mermaid\s*\n(.*?)```", content, re.DOTALL)
    return match.group(1).strip() if match else ""


def _get_finding_severity(finding: dict) -> str:
    """Get authoritative severity from a finding dict (tier-aware)."""
    # Tier 1: residual_severity, Tier 2: severity, Tier 3: risk_level
    return (finding.get("residual_severity")
            or finding.get("severity")
            or finding.get("risk_level")
            or "")


def _get_finding_mitigation(finding: dict) -> str:
    """Get mitigation text from a finding dict (tier-aware)."""
    return (finding.get("recommendation")
            or finding.get("mitigation")
            or "")


def _build_narrative(entry: dict) -> str:
    """Construct a 2-4 sentence narrative from attack tree data."""
    component = entry.get("component", "") or "the system"
    title = entry.get("title", "") or "achieve unauthorized access"
    mermaid = entry.get("mermaid_code", "")

    # Parse root node label
    root_label = title
    root_match = re.search(r'\["([^"]+)"\]', mermaid)
    if root_match:
        root_label = root_match.group(1)

    # Detect OR/AND gates
    gates = re.findall(r'\{\{"(OR|AND)"\}\}', mermaid)

    # Extract leaf node labels (nodes with no outgoing edges)
    all_nodes = {}
    for m in re.finditer(r'(\w+)\["([^"]+)"\]', mermaid):
        all_nodes[m.group(1)] = m.group(2)
    for m in re.finditer(r'(\w+)\{\{"[^"]*"\}\}', mermaid):
        all_nodes.pop(m.group(1), None)

    # Find source nodes (nodes that appear on left side of -->)
    sources = set()
    for m in re.finditer(r'(\w+)\s*-->', mermaid):
        sources.add(m.group(1))

    # Leaf nodes are those not in sources
    leaf_labels = [label for nid, label in all_nodes.items() if nid not in sources]

    narrative = f"An attacker targets {component} by attempting to {root_label.lower()}."

    if gates:
        gate_type = "any of" if "OR" in gates else "all of"
        if "OR" in gates and "AND" in gates:
            gate_type = "combinations of"
        narrative += f" The attack proceeds through {gate_type} several attack paths."

    if leaf_labels:
        actions = leaf_labels[:3]
        action_text = ", ".join(f'"{a}"' for a in actions)
        if len(leaf_labels) > 3:
            action_text += f", and {len(leaf_labels) - 3} additional actions"
        narrative += f" Required attacker actions include {action_text}."

    return narrative


def _build_remediation(mitigation: str) -> list:
    """Split mitigation text into a list of remediation steps."""
    if not mitigation:
        return ["Review and implement appropriate security controls."]

    # Split at sentence boundaries or semicolons
    parts = re.split(r'(?<=[.!])\s+|;\s*', mitigation)
    steps = [p.strip() for p in parts if p.strip() and len(p.strip()) > 5]

    return steps if steps else [mitigation.strip()]


# =============================================================================
# Mermaid Rendering
# =============================================================================

# Per-invocation render context. Module-level (not closed-over) so
# _render_single keeps a 2-arg signature that test fixtures can patch.
_render_attack_trees_dir: "Path | None" = None
_render_rel_target: "str | None" = None


def _build_error_record(fid: str, failure_class: str, stderr_bytes, subdir: str = "attack-trees") -> dict:
    raw = stderr_bytes if stderr_bytes is not None else b""
    if isinstance(raw, str):
        excerpt = raw[:200]
    else:
        excerpt = raw[:200].decode("utf-8", errors="replace")
    return {
        "id": fid,
        "file_path": f"{subdir}/{fid.lower()}.mmd",
        "failure_class": failure_class,
        "stderr_excerpt": excerpt,
    }


# Optional puppeteer launch config for mmdc (AD-9). Sandboxed Linux/WSL2
# sessions need a Chromium launch flag that only a puppeteer config file can
# carry; the operator provisions that file and this script only forwards its
# path, so the flag is never baked into the code.
MMDC_PUPPETEER_CONFIG_ENV = "TACHI_MMDC_PUPPETEER_CONFIG"


def _mmdc_puppeteer_args() -> list:
    """Return ``["-p", <path>]`` when TACHI_MMDC_PUPPETEER_CONFIG is set, else ``[]``.

    The value must be an absolute path to a regular file. Anything else --
    empty, relative, missing, a directory -- raises RuntimeError (the same
    fail-loud channel as the mmdc preflight) instead of being ignored, so a
    misconfigured sandbox fix cannot pass unnoticed.
    """
    value = os.environ.get(MMDC_PUPPETEER_CONFIG_ENV)
    if value is None:
        return []
    if value == "":
        problem = "is set but empty"
    elif not os.path.isabs(value):
        problem = f"must be an absolute path (got {value!r})"
    elif not os.path.exists(value):
        problem = f"does not exist ({value!r})"
    elif not os.path.isfile(value):
        problem = f"is not a regular file ({value!r})"
    else:
        return ["-p", value]
    raise RuntimeError(
        f"{MMDC_PUPPETEER_CONFIG_ENV} {problem}.\n"
        "Set it to the absolute path of an existing puppeteer config file, "
        "or unset it."
    )


def _render_single(entry, tmp_path):
    """Render one Mermaid entry to PNG. Returns ``(entry, success, value)``.

    On success, ``value`` is the relative image path string for Typst.
    On failure, ``value`` is a structured error-record dict with keys
    ``id``, ``file_path``, ``failure_class`` (``"exit:<code>"``, ``"timeout"``,
    or ``"signal"``), and ``stderr_excerpt`` (first 200 bytes).

    Defense in depth: ``entry["id"]`` should already be a validated safe
    token by the time it reaches this function -- both parse sites apply
    ``_is_safe_finding_id`` (``_parse_attack_tree_file`` and, as of the
    delta review's D-2, ``_parse_inline_tree_block`` too). The resolved
    ``.mmd``/PNG paths are nonetheless re-checked to stay under their base
    directory before any write, since this function's own ``entry``
    argument carries no guarantee of how its caller produced it
    (tachi-VULN-217a46966920, CWE-22).
    """
    fid = entry["id"]
    fid_lower = fid.lower()
    mermaid_code = entry.get("mermaid_code", "")
    if not mermaid_code:
        return (entry, False, "")

    mmd_file = tmp_path / f"{fid_lower}.mmd"
    png_file = tmp_path / f"{fid_lower}.png"
    tmp_resolved = tmp_path.resolve()
    if (
        not mmd_file.resolve().is_relative_to(tmp_resolved)
        or not png_file.resolve().is_relative_to(tmp_resolved)
    ):
        print(
            f"Warning: skipping attack tree render for Finding ID {fid!r} "
            "-- path would escape the render directory",
            file=sys.stderr,
        )
        return (entry, False, "")
    mmd_file.write_text(mermaid_code, encoding="utf-8")

    try:
        subprocess.run(
            ["mmdc", "-i", str(mmd_file), "-o", str(png_file), "-s", "2", "-b", "transparent"]
            + _mmdc_puppeteer_args(),
            capture_output=True,
            timeout=30,
            check=True,
        )
        dest_png = _render_attack_trees_dir / f"{fid_lower}-attack-tree.png"
        if not dest_png.resolve().is_relative_to(_render_attack_trees_dir.resolve()):
            print(
                f"Warning: skipping attack tree render for Finding ID {fid!r} "
                "-- output path would escape the attack-trees directory",
                file=sys.stderr,
            )
            return (entry, False, "")
        shutil.copy2(str(png_file), str(dest_png))
        return (entry, True, _render_rel_target + "/attack-trees/" + f"{fid_lower}-attack-tree.png")
    except subprocess.CalledProcessError as e:
        failure_class = "signal" if e.returncode < 0 else f"exit:{e.returncode}"
        return (entry, False, _build_error_record(fid, failure_class, e.stderr))
    except subprocess.TimeoutExpired as e:
        return (entry, False, _build_error_record(fid, "timeout", e.stderr))


def render_mermaid_to_png(
    attack_trees: list,
    target_dir: Path,
    template_dir: Path,
    image_dir: "Path | None" = None,
):
    """Render Mermaid code blocks to PNG images via mmdc.

    Modifies attack_trees entries in-place, setting has_image and image_path.
    Preflight gate: raises RuntimeError if mmdc is not on PATH.
    Mid-render aggregator: raises RuntimeError with a per-finding failure list
    if any individual render fails after the preflight gate has passed.

    Args:
        attack_trees: List of attack tree dicts (must have id, mermaid_code keys).
        target_dir: Directory containing the attack-trees/ subdirectory; it
            receives the rendered PNGs unless ``image_dir`` is given.
        template_dir: Typst template directory (for relative path calculation).
        image_dir: Directory that receives the attack-trees/ PNG directory.
            None (legacy mode) means ``target_dir``. Build mode passes the
            output directory so that ``target_dir`` is only ever read.
    """
    if not attack_trees:
        return

    if not shutil.which("mmdc"):
        raise RuntimeError(
            "Attack path rendering requires @mermaid-js/mermaid-cli (mmdc).\n"
            "Install with: npm install -g @mermaid-js/mermaid-cli\n"
            "Then re-run /tachi.security-report."
        )
    _mmdc_puppeteer_args()  # fail loud on a bad TACHI_MMDC_PUPPETEER_CONFIG before any render starts

    # Compute relative path from template_dir to the directory that receives
    # the PNGs (target_dir in legacy mode, the output directory in build mode)
    png_base = target_dir if image_dir is None else image_dir
    try:
        rel_target = os.path.relpath(str(png_base), str(template_dir))
    except ValueError:
        rel_target = str(png_base)

    attack_trees_dir = png_base / "attack-trees"
    attack_trees_dir.mkdir(parents=True, exist_ok=True)

    global _render_attack_trees_dir, _render_rel_target
    _render_attack_trees_dir = attack_trees_dir
    _render_rel_target = rel_target

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [pool.submit(_render_single, entry, tmp_path) for entry in attack_trees]
            failures = []
            for future in concurrent.futures.as_completed(futures):
                entry, success, value = future.result()
                if success:
                    entry["has_image"] = True
                    entry["image_path"] = value
                else:
                    entry["has_image"] = False
                    entry["image_path"] = ""
                    if isinstance(value, dict):
                        failures.append(value)

            if failures:
                lines = [f"Attack path rendering failed for {len(failures)} findings:"]
                for rec in failures:
                    lines.append(f"  - {rec['id']} ({rec['file_path']})")
                    lines.append(f"    failure: {rec['failure_class']}")
                    lines.append(f"    stderr: {rec['stderr_excerpt']}")
                raise RuntimeError("\n".join(lines))


# =============================================================================
# Attack Chain Processing
# =============================================================================

# Canonical MAESTRO layer names for Mermaid diagram node labels.
_MAESTRO_LAYER_NAMES = {
    "L1": "Foundation Model",
    "L2": "Data Operations",
    "L3": "Agent Framework",
    "L4": "Deployment Infrastructure",
    "L5": "Evaluation and Observability",
    "L6": "Security and Compliance",
    "L7": "Agent Ecosystem",
}

# Mermaid node colors per MAESTRO layer (distinct from attack tree red/orange).
_MAESTRO_LAYER_COLORS = {
    "L1": "#6366f1",  # indigo
    "L2": "#8b5cf6",  # violet
    "L3": "#a855f7",  # purple
    "L4": "#3b82f6",  # blue
    "L5": "#06b6d4",  # cyan
    "L6": "#14b8a6",  # teal
    "L7": "#f59e0b",  # amber
}


def generate_chain_mermaid(chain: dict) -> str:
    """Generate a Mermaid flowchart TD diagram for a single attack chain.

    Produces a vertical MAESTRO layer stack with L1 at top, L7 at bottom,
    downward attack progression arrows with causal labels between layers.

    Args:
        chain: Parsed chain dict from parse_attack_chains().

    Returns:
        Mermaid flowchart source string.
    """
    findings = chain.get("findings", [])
    if not findings:
        return ""

    lines = ["flowchart TD"]

    # Define nodes for each finding in layer order
    for f in findings:
        raw_layer = f.get("maestro_layer", "")
        finding_id = f.get("finding_id", "")
        component = f.get("component", "")
        category = f.get("category", "")
        # Normalize long-form "L1 — Foundation Model" to short-form "L1"
        layer_match = re.match(r"(L\d)", raw_layer)
        layer = layer_match.group(1) if layer_match else raw_layer
        layer_name = _MAESTRO_LAYER_NAMES.get(layer, layer)
        color = _MAESTRO_LAYER_COLORS.get(layer, "#64748b")

        # Node ID uses normalized short-form layer code (safe for Mermaid identifiers)
        node_id = layer
        label = f"{layer}: {layer_name}"
        if finding_id:
            label += f"<br/>{finding_id}"
        if component:
            label += f"<br/>{component}"

        lines.append(f'    {node_id}["{label}"]')
        lines.append(f"    style {node_id} fill:{color},stroke:#1e293b,color:#fff")

    # Define edges between consecutive findings with causal labels
    for i in range(len(findings) - 1):
        raw_src = findings[i].get("maestro_layer", "")
        raw_dst = findings[i + 1].get("maestro_layer", "")
        src_match = re.match(r"(L\d)", raw_src)
        dst_match = re.match(r"(L\d)", raw_dst)
        src = src_match.group(1) if src_match else raw_src.replace(" ", "")
        dst = dst_match.group(1) if dst_match else raw_dst.replace(" ", "")
        lines.append(f'    {src} -->|"enables"| {dst}')

    return "\n".join(lines)


def prepare_attack_chains(
    target_dir: Path,
    findings: list,
    template_dir: Path,
    image_dir: "Path | None" = None,
) -> tuple:
    """Parse attack chains, generate Mermaid diagrams, and render to PNG.

    Follows the same pattern as parse_attack_trees + render_mermaid_to_png
    but generates Mermaid code from structured chain data.

    Args:
        target_dir: Directory containing attack-chains.md artifact.
        findings: Parsed findings list for cross-referencing.
        template_dir: Typst template directory (for relative path calculation).
        image_dir: Directory that receives the attack-chains/ PNG directory.
            None (legacy mode) means ``target_dir``; build mode passes the
            output directory.

    Returns:
        (has_attack_chains: bool, chains: list of chain dicts with rendering data)
    """
    # The outcome record in threats.md governs (ADR-050 D13): the chain file is read when the record says chains were written, or when there
    # is no record. For any other outcome a file lying there is not this run's complete output, so no chain page is built from it.
    if read_chain_outcome(target_dir)["form"] not in ("absent", "written"):
        return False, []

    chains_file = target_dir / "attack-chains.md"
    if not chains_file.exists():
        return False, []

    content = chains_file.read_text(encoding="utf-8")
    chains = parse_attack_chains(content)

    if not chains:
        return False, []

    # Filter to surfaced chains only (Critical/High) for PDF rendering
    surfaced = [c for c in chains if c.get("surfaced", False)]

    if not surfaced:
        return True, chains  # chains exist but none surfaced for PDF

    # Generate Mermaid code for each surfaced chain
    for chain in surfaced:
        chain["mermaid_code"] = generate_chain_mermaid(chain)

    # Prepare rendering entries (adapt to render_mermaid_to_png interface)
    render_entries = []
    for chain in surfaced:
        if chain.get("mermaid_code"):
            render_entries.append({
                "id": chain["chain_id"],
                "mermaid_code": chain["mermaid_code"],
            })

    if render_entries:
        _render_chain_diagrams(render_entries, target_dir, template_dir, image_dir=image_dir)
        # Map rendered paths back to chains
        rendered_map = {e["id"]: e for e in render_entries}
        for chain in surfaced:
            entry = rendered_map.get(chain["chain_id"])
            if entry:
                chain["has_image"] = entry.get("has_image", False)
                chain["image_path"] = entry.get("image_path", "")
            else:
                chain["has_image"] = False
                chain["image_path"] = ""
    else:
        for chain in surfaced:
            chain["has_image"] = False
            chain["image_path"] = ""

    return True, chains


def compute_has_source_attribution(findings: list[dict]) -> bool:
    """Return True iff any finding has a non-empty source_attribution array.

    Gate predicate for the coverage-attestation section. False MUST omit the
    section entirely from the PDF to preserve byte-identity on non-attributed
    baselines (ADR-021 determinism convention).
    """
    for finding in findings or ():
        attribution = finding.get("source_attribution")
        if attribution is not None and len(attribution) > 0:
            return True
    return False


def _merge_source_attribution(findings: list, threats_content: str) -> None:
    """Merge source_attribution from threats.md Section 9 onto findings in-place.

    parse_threats_findings already attaches source_attribution at Tier 3. This
    helper bridges the gap at Tier 1 (findings from parse_compensating_controls_md)
    and Tier 2 (findings from parse_risk_scores_findings) — neither of those
    parsers reads Section 9, so attribution would otherwise be invisible to the
    F-B aggregator.
    """
    block = _extract_source_attribution_block(threats_content)
    if block is None:
        return
    for finding in findings:
        attribution = _extract_source_attribution(finding["id"], block)
        if attribution is not None:
            finding["source_attribution"] = attribution


def _merge_delta_status(findings: list, threats_content: str) -> None:
    """Merge delta_status from threats.md Section 7 onto findings in-place.

    parse_threats_findings already attaches delta_status at Tier 3 (reads the
    Status column of Section 7 Recommended Actions). Tier 1 (compensating
    controls) and Tier 2 (risk scores) parsers don't read threats.md, so
    without this merge their findings carry no ``delta_status`` and render
    without a NEW / UPDATED / UNCHANGED badge even when the threat model
    clearly declares a baseline diff. (Delta counts do not depend on it:
    ``main()`` counts the Section 7 map directly.)

    Delegates to delta_status_by_id and apply_delta_status (K12, FR-K12.2,
    data-model.md §6), so the badges carry the same normalized status
    (``[NEW]``, ``**[NEW]**``, ``` `[NEW]` ``` -> ``NEW``) that
    compute_delta_counts counts. Kept importable with this exact
    ``(findings, threats_md)`` signature — an existing test calls it
    directly (test_extractor_contract_fixes.py).
    """
    status_by_id, _has_status_column, _row_count = delta_status_by_id(threats_content)
    apply_delta_status(findings, status_by_id)


# Coverage attestation aggregator: joins source_attribution arrays on findings
# against schemas/taxonomy/ catalogs and emits per-finding rows + per-framework
# aggregates for the coverage-attestation Typst template.

SCHEMAS_TAXONOMY_DIR = Path(__file__).resolve().parent.parent / "schemas" / "taxonomy"

ORDERED_FRAMEWORKS = ("owasp", "mitre-attack", "mitre-atlas", "nist-ai-rmf", "cwe")

MITRE_PREFIXES = {"mitre-attack": "ATT&CK:", "mitre-atlas": "ATLAS:"}

TAXONOMY_REF_GROUPS = (
    ("owasp_refs", ("owasp",)),
    ("mitre_refs", ("mitre-attack", "mitre-atlas")),
    ("nist_refs", ("nist-ai-rmf",)),
    ("cwe_refs", ("cwe",)),
)


@functools.lru_cache(maxsize=None)
def _load_framework_yaml_records(
    framework_name: str, in_scope_only: bool = False
) -> list:
    """Return top-level records from schemas/taxonomy/{framework_name}.yaml.

    Wraps yaml.safe_load with a fail-loud RuntimeError that names the offending
    framework + path. Empty YAML yields an empty list (zero-denominator case).

    yaml is imported lazily inside the function body so the module loads
    without pyyaml installed — required by the stdlib-only module-load
    invariant in sibling tachi_parsers (which uses regex `_load_catalog_ids`
    for the ids-only case). An ids-only caller should prefer
    `tachi_parsers._load_catalog_ids`; this helper returns full record
    dicts in YAML order, which is what the aggregator needs.

    Result is memoized via ``functools.lru_cache`` so repeated calls within
    the same process return the cached records without re-parsing the YAML
    file. The returned list is shared across callers — do not mutate it.
    Tests that need to bypass the cache (e.g. the YAMLError fail-loud test
    that patches ``yaml.safe_load``) must call
    ``_load_framework_yaml_records.cache_clear()`` explicitly.

    When ``in_scope_only=True``: records carrying ``out_of_scope: true`` are
    filtered out before return. Records that omit the ``out_of_scope`` key are
    treated as in-scope (default ``False`` per backward-compat). The filter is
    applied here at the lowest level so the in-scope-record-count semantic
    flows uniformly through every downstream aggregator code path.
    """
    import yaml

    path = SCHEMAS_TAXONOMY_DIR / f"{framework_name}.yaml"
    try:
        with path.open() as fh:
            data = yaml.safe_load(fh)
    except yaml.YAMLError as exc:
        raise RuntimeError(
            f"Failed to load taxonomy YAML for framework {framework_name!r} "
            f"({path}): {exc}"
        ) from exc
    if data is None:
        return []
    records = list(data)
    if in_scope_only:
        records = [
            r for r in records
            if not (isinstance(r, dict) and r.get("out_of_scope", False))
        ]
    return records


def load_framework_yaml_record_counts() -> dict:
    """Return ``{framework_name: top_level_record_count}`` for the 5 external frameworks.

    Returns RAW counts (including ``out_of_scope: true`` records) for
    traceability. The Typst data contract emits this value as
    ``yaml-record-count`` so external auditors can inspect the full taxonomy
    inventory size against the in-scope-only denominator (emitted as
    ``in-scope-record-count``).

    Tests monkeypatch this function to inject zero-denominator scenarios
    without touching disk.
    """
    return {fw: len(_load_framework_yaml_records(fw)) for fw in ORDERED_FRAMEWORKS}


def load_framework_yaml_in_scope_record_counts() -> dict:
    """Return ``{framework_name: in_scope_record_count}`` for the 5 external frameworks.

    F-241 Stream 4 / FR-024: the coverage-percentage denominator filters out
    ``out_of_scope: true`` records so the aggregator measures real-world
    detectability rather than penalizing tachi for STIX taxonomy entries that
    the design-time threat-modeling layer cannot reach (runtime tactics,
    cloud account abuse, etc — see data-model.md §5 for tactic enumeration).

    Tests monkeypatch this function to inject zero-denominator scenarios
    (entirely-Out-of-Scope framework) without touching disk.
    """
    return {
        fw: len(_load_framework_yaml_records(fw, in_scope_only=True))
        for fw in ORDERED_FRAMEWORKS
    }


def _warn_unmatched_attribution_refs(
    findings: list, framework_name: str, catalog_ids: set
) -> None:
    """FR-012b form-drift guard for ``source_attribution`` refs.

    A ref naming this ``framework_name`` whose ``id`` resolves against no
    record anywhere in the framework's catalog (e.g. a stale year-suffixed or
    breadcrumb-contaminated id that no longer parses, such as ``LLM05:2025``
    against the 2026 catalog) never matches anything in
    ``classify_framework_items`` and would otherwise be silently dropped —
    the failure mode this guards against is a coverage-attestation page that
    silently renders all-Gap.

    ``catalog_ids`` MUST be built from the FULL catalog (not an
    in-scope-only filter, per FR-024) so a legitimate citation of an
    Out-of-Scope record (e.g. MITRE ATT&CK T1070.001) is never misreported
    as unmatched. Taking the id set as a parameter keeps this function free
    of catalog I/O — the caller already holds the loaded records — so it
    never raises and never changes any data.

    The sole caller, ``build_per_framework_aggregates``, does not invoke
    this guard at all for a framework whose in-scope record count is 0 (it
    takes the ``items = []`` branch instead and skips straight to the next
    framework). With zero in-scope records, that framework's coverage
    matrix is empty by construction, so there is nothing a stray ref could
    have been silently dropped against — the check would be vacuous, not
    unsafe to skip.
    """
    for finding in findings or ():
        for ref in finding.get("source_attribution") or ():
            if ref.get("taxonomy") != framework_name:
                continue
            ref_id = ref.get("id")
            if ref_id not in catalog_ids:
                print(
                    f"Warning: finding {finding.get('id')!r} cites "
                    f"source_attribution id {ref_id!r} (taxonomy="
                    f"{framework_name!r}) that matches no {framework_name} "
                    f"catalog record — possible form drift (stale suffix "
                    f"or breadcrumb-contaminated id)",
                    file=sys.stderr,
                )


def classify_framework_items(
    findings: list, framework_name: str, framework_records: list
) -> list:
    """Classify each top-level YAML record into Covered / Partial / Gap.

    Rule:
      - Covered → ≥1 finding cites this id with relationship = primary
      - Partial → zero primary citations AND ≥1 related/derived citation
      - Gap → zero citations
    Order-preserving: emitted items mirror ``framework_records`` iteration order.

    Pure data-in/data-out over the supplied arguments — no disk I/O. The
    FR-012b form-drift guard lives in ``_warn_unmatched_attribution_refs``,
    invoked by ``build_per_framework_aggregates`` alongside this function.
    """
    items = []
    for record in framework_records:
        record_id = record.get("id") if isinstance(record, dict) else None
        if record_id is None:
            continue
        relationships = set()
        for finding in findings or ():
            for ref in finding.get("source_attribution") or ():
                if ref.get("taxonomy") == framework_name and ref.get("id") == record_id:
                    relationships.add(ref.get("relationship", "primary"))
        if "primary" in relationships:
            classification = "covered"
        elif "related" in relationships or "derived" in relationships:
            classification = "partial"
        else:
            classification = "gap"
        items.append({"id": record_id, "classification": classification})
    return items


def _build_per_framework_aggregate(
    framework_name: str,
    items: list,
    yaml_record_count: int,
    in_scope_yaml_record_count: int,
) -> dict:
    """Combine classified items + denominators into a Per-Framework Aggregate Record.

    Partition invariant (post-F-241 Stream 4): ``covered_count + partial_count +
    gap_count == in_scope_yaml_record_count``. The ``items`` list is filtered
    to in-scope records only by the upstream caller (see
    ``build_per_framework_aggregates``), so the partition holds against the
    in-scope denominator. The raw ``yaml_record_count`` is preserved on the
    record for external-auditor traceability (data-model.md §3 / FR-024 /
    Architect M-2).

    Coverage percentage formatting:
      - "X.XX%" when in_scope_yaml_record_count > 0 (numerator = covered_count only)
      - "N/A"   when in_scope_yaml_record_count == 0 (entirely-Out-of-Scope edge case)
    Zero-numerator with non-zero denominator yields "0.00%" via normal arithmetic.
    """
    covered_count = sum(1 for it in items if it["classification"] == "covered")
    partial_count = sum(1 for it in items if it["classification"] == "partial")
    gap_count = sum(1 for it in items if it["classification"] == "gap")
    if in_scope_yaml_record_count == 0:
        coverage_percentage = "N/A"
    else:
        coverage_percentage = (
            f"{(covered_count / in_scope_yaml_record_count) * 100:.2f}%"
        )
    return {
        "framework": framework_name,
        "yaml_record_count": yaml_record_count,
        "in_scope_yaml_record_count": in_scope_yaml_record_count,
        "covered_count": covered_count,
        "partial_count": partial_count,
        "gap_count": gap_count,
        "coverage_percentage": coverage_percentage,
        "items": items,
    }


def build_per_framework_aggregates(findings: list) -> list:
    """Emit exactly 5 Per-Framework Aggregate Records in fixed framework order.

    Order: owasp, mitre-attack, mitre-atlas, nist-ai-rmf, cwe.
    Calls ``load_framework_yaml_record_counts`` for the raw denominator
    (preserved as ``yaml_record_count`` for external-auditor traceability) and
    ``load_framework_yaml_in_scope_record_counts`` for the in-scope-only
    denominator (used as the coverage-percentage divisor per FR-024 /
    Architect M-2). Classification iterates the in-scope-only record set so
    the partition invariant holds against ``in_scope_yaml_record_count``.

    Per F-241 T046 edge case: findings citing Out-of-Scope items still render
    on the per-finding attribution table (built separately in
    ``build_per_finding_rows`` from ``finding.source_attribution``) but those
    OOS records do NOT appear in the per-framework matrix items list and do
    NOT increment ``covered_count``.
    """
    raw_counts = load_framework_yaml_record_counts()
    in_scope_counts = load_framework_yaml_in_scope_record_counts()
    aggregates = []
    for framework_name in ORDERED_FRAMEWORKS:
        yaml_record_count = raw_counts.get(framework_name, 0)
        in_scope_count = in_scope_counts.get(framework_name, 0)
        if in_scope_count == 0:
            items = []
        else:
            records = _load_framework_yaml_records(
                framework_name, in_scope_only=True
            )
            # FR-012b: full-catalog id set (cache-warm — raw_counts above
            # already loaded every framework's full record list).
            _warn_unmatched_attribution_refs(
                findings,
                framework_name,
                {
                    record.get("id")
                    for record in _load_framework_yaml_records(framework_name)
                    if isinstance(record, dict)
                },
            )
            items = classify_framework_items(findings, framework_name, records)
        aggregates.append(
            _build_per_framework_aggregate(
                framework_name,
                items,
                yaml_record_count,
                in_scope_count,
            )
        )
    return aggregates


def build_per_finding_rows(findings: list) -> list:
    """Emit one Per-Finding Attribution Row per finding, preserving input order.

    Every finding produces one row, including findings without attribution
    (4 ref arrays present as empty lists). The MITRE column merges
    ``mitre-attack`` + ``mitre-atlas`` with per-ref prefix ``ATT&CK:`` /
    ``ATLAS:`` to disambiguate; the merge applies to the per-finding column
    only, NOT to per-framework matrix pages.
    """
    rows = []
    for finding in findings or ():
        ref_buckets = {key: [] for key, _ in TAXONOMY_REF_GROUPS}
        for ref in finding.get("source_attribution") or ():
            taxonomy = ref.get("taxonomy")
            ref_id = ref.get("id", "")
            relationship = ref.get("relationship", "primary")
            for bucket_key, taxonomies in TAXONOMY_REF_GROUPS:
                if taxonomy in taxonomies:
                    if taxonomy in MITRE_PREFIXES:
                        display_id = f"{MITRE_PREFIXES[taxonomy]}{ref_id}"
                    else:
                        display_id = ref_id
                    ref_buckets[bucket_key].append(
                        {"id": display_id, "relationship": relationship}
                    )
                    break
        severity = finding.get("severity") or finding.get("risk_level", "")
        rows.append({
            "id": finding.get("id", ""),
            "title": finding.get("title") or finding.get("threat", ""),
            "severity": str(severity).lower(),
            "owasp_refs": ref_buckets["owasp_refs"],
            "mitre_refs": ref_buckets["mitre_refs"],
            "nist_refs": ref_buckets["nist_refs"],
            "cwe_refs": ref_buckets["cwe_refs"],
        })
    return rows


def _render_chain_diagrams(
    entries: list,
    target_dir: Path,
    template_dir: Path,
    image_dir: "Path | None" = None,
):
    """Render chain Mermaid diagrams to PNG, following render_mermaid_to_png pattern.

    Writes PNGs to {image_dir}/attack-chains/; ``image_dir`` None (legacy mode)
    means {target_dir}/attack-chains/.
    """
    if not entries:
        return

    if not shutil.which("mmdc"):
        raise RuntimeError(
            "Attack chain rendering requires @mermaid-js/mermaid-cli (mmdc).\n"
            "Install with: npm install -g @mermaid-js/mermaid-cli\n"
            "Then re-run /tachi.security-report."
        )
    _mmdc_puppeteer_args()  # fail loud on a bad TACHI_MMDC_PUPPETEER_CONFIG before any render starts

    png_base = target_dir if image_dir is None else image_dir
    try:
        rel_target = os.path.relpath(str(png_base), str(template_dir))
    except ValueError:
        rel_target = str(png_base)

    chains_dir = png_base / "attack-chains"
    chains_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir)
        with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
            futures = [
                pool.submit(_render_chain_single, entry, tmp_path, chains_dir, rel_target)
                for entry in entries
            ]
            failures = []
            for future in concurrent.futures.as_completed(futures):
                entry, success, value = future.result()
                if success:
                    entry["has_image"] = True
                    entry["image_path"] = value
                else:
                    entry["has_image"] = False
                    entry["image_path"] = ""
                    if isinstance(value, dict):
                        failures.append(value)

            if failures:
                lines = [f"Attack chain rendering failed for {len(failures)} chains:"]
                for rec in failures:
                    lines.append(f"  - {rec['id']} ({rec['file_path']})")
                    lines.append(f"    failure: {rec['failure_class']}")
                    lines.append(f"    stderr: {rec['stderr_excerpt']}")
                raise RuntimeError("\n".join(lines))


def _render_chain_single(entry, tmp_path, chains_dir, rel_target):
    """Render one chain Mermaid diagram to PNG. Returns (entry, success, value)."""
    cid = entry["id"]
    cid_lower = cid.lower()
    mermaid_code = entry.get("mermaid_code", "")
    if not mermaid_code:
        return (entry, False, "")

    mmd_file = tmp_path / f"{cid_lower}.mmd"
    png_file = tmp_path / f"{cid_lower}.png"
    mmd_file.write_text(mermaid_code, encoding="utf-8")

    try:
        subprocess.run(
            ["mmdc", "-i", str(mmd_file), "-o", str(png_file), "-s", "2", "-b", "transparent"]
            + _mmdc_puppeteer_args(),
            capture_output=True,
            timeout=30,
            check=True,
        )
        dest_png = chains_dir / f"{cid_lower}-attack-chain.png"
        shutil.copy2(str(png_file), str(dest_png))
        return (entry, True, rel_target + "/attack-chains/" + f"{cid_lower}-attack-chain.png")
    except subprocess.CalledProcessError as e:
        failure_class = "signal" if e.returncode < 0 else f"exit:{e.returncode}"
        return (entry, False, _build_error_record(cid, failure_class, e.stderr, subdir="attack-chains"))
    except subprocess.TimeoutExpired as e:
        return (entry, False, _build_error_record(cid, "timeout", e.stderr, subdir="attack-chains"))


# =============================================================================
# Validation
# =============================================================================

def validate(data: dict) -> list:
    """Validate internal consistency of extracted data.

    Returns list of error messages. Empty list means valid.
    """
    errors = []
    sev = data["severity"]

    # Check severity sum: critical + high + medium + low == total - note
    expected = sev["critical"] + sev["high"] + sev["medium"] + sev["low"]
    actual = sev["total"] - sev["note"]
    if expected != actual:
        errors.append(
            f"Severity sum mismatch: critical({sev['critical']}) + high({sev['high']}) + "
            f"medium({sev['medium']}) + low({sev['low']}) = {expected}, "
            f"but total({sev['total']}) - note({sev['note']}) = {actual}"
        )

    # Check finding ID uniqueness
    ids = [f["id"] for f in data["findings"]]
    seen = set()
    for fid in ids:
        if fid in seen:
            errors.append(f"Duplicate finding ID: {fid}")
        seen.add(fid)

    # Scope counts are derived from len() at generation time, so they are
    # self-consistent by construction. No separate validation needed.

    return errors


# =============================================================================
# Image and Brand Asset Detection
# =============================================================================

_IMAGE_FORMAT_TO_EXT = {"jpeg": ".jpg", "png": ".png"}


def _file_format(path: Path) -> "str | None":
    """Return 'png', 'jpeg', or None based on magic bytes."""
    try:
        with path.open("rb") as f:
            head = f.read(8)
    except OSError:
        return None
    if head.startswith(b"\x89PNG\r\n\x1a\n"):
        return "png"
    if head.startswith(b"\xff\xd8\xff"):
        return "jpeg"
    return None


def _lies_in(entry: Path, directory: Path) -> bool:
    """True when the directory entry ``entry`` sits in ``directory`` or below it.

    Both sides are resolved. The entry's parent is resolved rather than the
    entry itself: unlinking a symlink removes the link where it lives and never
    touches its target.
    """
    base = Path(os.path.realpath(directory))
    parent = Path(os.path.realpath(entry.parent))
    return parent == base or base in parent.parents


def _maybe_delete_mislabeled(
    mislabeled_fp: Path,
    counterpart_fp: Path,
    confine_to: "Path | None" = None,
) -> bool:
    """Delete ``mislabeled_fp`` iff ``counterpart_fp`` is a verified byte-identical
    survivor (gate 2 of the double-gated cleanup; the --cleanup-mislabeled-images
    flag is gate 1, checked by the caller). The entire attempt — existence/size
    probe, byte comparison, and delete — is wrapped in try/except OSError so a
    filesystem race or permission failure during cleanup can never fail
    extraction (FR-005/INV-3). Returns whether the deletion happened. This is
    the sole deletion primitive in the module (INV-1: both wiring moments call
    it, so the predicate cannot drift between them).

    ``confine_to`` (build mode: the output directory) adds a location gate that
    runs first: a file that does not lie in that directory is never touched, and
    one stderr line says so. Legacy mode passes None and is unaffected.
    """
    try:
        if confine_to is not None and not _lies_in(mislabeled_fp, confine_to):
            print(
                f"Cleanup skipped for {mislabeled_fp}: it lies outside the output "
                f"directory {confine_to}, and build mode deletes only inside it",
                file=sys.stderr,
            )
            return False
        if not counterpart_fp.exists() or counterpart_fp.stat().st_size == 0:
            return False
        if not filecmp.cmp(mislabeled_fp, counterpart_fp, shallow=False):
            return False
        mislabeled_fp.unlink()
        print(
            f"Cleanup: deleted mislabeled duplicate {mislabeled_fp} "
            f"(byte-identical to retained {counterpart_fp})",
            file=sys.stderr,
        )
        return True
    except OSError as exc:
        print(f"Cleanup failed for {mislabeled_fp}: {exc}", file=sys.stderr)
        return False


def detect_images(
    target_dir: Path,
    template_dir: Path,
    cleanup: bool = False,
    image_dir: "Path | None" = None,
) -> dict:
    """Compute image paths relative to template directory.

    The infographic agent writes images whose extension is supposed to match
    the Gemini MIME type, but the `gemini-2.5-flash-image` fallback model has
    historically returned PNG bytes saved into `.jpg` files. Typst's decoder
    rejects bytes that don't match the filename. Probe each candidate's magic
    bytes (not just its extension) and pick the path whose filename matches
    its content. If only a mislabeled candidate exists, write a corrected
    sibling and emit that path so Typst compiles on the first attempt.

    ``cleanup`` (opt-in, default off — FR-001/FR-006) additionally removes a
    mislabeled candidate once a byte-identical, correctly-labeled counterpart
    is confirmed (double gate: this flag AND byte-identity — FR-002/FR-003).
    Cleanup never changes which file is chosen/emitted (INV-2): the chosen
    file is always self-consistent by construction, so it can never itself
    satisfy the mislabeled predicate.

    ``image_dir`` is the build-mode output directory. Candidates are always
    read from ``target_dir``; the corrected sibling is written to ``image_dir``
    and cleanup deletes only a file that lies in it (so with an output
    directory other than ``target_dir`` nothing is deleted). None (legacy
    mode) means ``target_dir`` for all of it.
    """
    if cleanup:
        filecmp.clear_cache()

    write_dir = target_dir if image_dir is None else image_dir
    try:
        rel_target = os.path.relpath(str(target_dir), str(template_dir))
    except ValueError:
        rel_target = str(target_dir)
    if image_dir is None:
        rel_write = rel_target
    else:
        try:
            rel_write = os.path.relpath(str(write_dir), str(template_dir))
        except ValueError:
            rel_write = str(write_dir)

    images = {
        "funnel_image_path": "",
        "baseball_image_path": "",
        "architecture_image_path": "",
        "maestro_stack_image_path": "",
        "maestro_heatmap_image_path": "",
        "executive_architecture_image_path": "",
    }

    image_stems = {
        "funnel_image_path": "threat-risk-funnel",
        "baseball_image_path": "threat-baseball-card",
        "architecture_image_path": "threat-system-architecture",
        "maestro_stack_image_path": "threat-maestro-stack",
        "maestro_heatmap_image_path": "threat-maestro-heatmap",
        "executive_architecture_image_path": "threat-executive-architecture",
    }

    for key, stem in image_stems.items():
        candidates = []
        for ext in (".jpg", ".png"):
            fp = target_dir / f"{stem}{ext}"
            if fp.exists() and fp.stat().st_size > 0:
                candidates.append((ext, fp))
        if not candidates:
            continue

        chosen = None
        chosen_base = rel_target
        for ext, fp in candidates:
            if _IMAGE_FORMAT_TO_EXT.get(_file_format(fp)) == ext:
                chosen = fp
                break

        # Moment A — pre-existing pairs (the primary legacy case, and the
        # entire US-2 dogfood target): chosen was already self-consistent, so
        # probe the OTHER candidates of this stem for mislabeled ones and
        # delete each that has a byte-identical correctly-labeled counterpart.
        # `chosen` itself is structurally undeletable here — it is by
        # definition self-consistent, so it can never satisfy the mislabeled
        # predicate below (INV-2). With only two extension slots, a mislabeled
        # candidate's canonical extension is necessarily `chosen`'s, so
        # `chosen` is the byte-identity counterpart.
        if chosen is not None and cleanup:
            for ext, fp in candidates:
                if fp == chosen:
                    continue
                canonical_ext = _IMAGE_FORMAT_TO_EXT.get(_file_format(fp))
                if canonical_ext is not None and canonical_ext != ext:
                    _maybe_delete_mislabeled(fp, chosen, confine_to=image_dir)

        if chosen is None:
            for ext, fp in candidates:
                fmt = _file_format(fp)
                if fmt is None:
                    continue
                target_path = write_dir / f"{stem}{_IMAGE_FORMAT_TO_EXT[fmt]}"
                print(
                    f"Image format mismatch: {fp.name} contains {fmt.upper()} bytes; "
                    f"writing corrected sibling {target_path.name}"
                    + (f" in {write_dir}" if image_dir is not None else ""),
                    file=sys.stderr,
                )
                # Moment B — recovery write: record pre-existence BEFORE the
                # copy so a cross-swapped sibling (overwritten, not created)
                # never gets deleted (AC-1g guard).
                pre_existed = target_path.exists()
                if image_dir is not None:
                    write_dir.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(fp, target_path)
                chosen = target_path
                chosen_base = rel_write

                if cleanup and not pre_existed:
                    _maybe_delete_mislabeled(fp, target_path, confine_to=image_dir)

                break

        if chosen is not None:
            images[key] = chosen_base + "/" + chosen.name

    return images


def detect_brand_assets(template_dir: Path) -> dict:
    """Check for brand logo files and compute relative paths."""
    brand_dir = Path("brand/final")
    result = {
        "has_logo_primary": False,
        "has_logo_horizontal": False,
        "logo_primary_path": None,
        "logo_primary_dark_path": None,
        "logo_horizontal_path": None,
    }

    try:
        rel_brand = os.path.relpath(str(brand_dir), str(template_dir))
    except ValueError:
        rel_brand = str(brand_dir)

    logo_files = {
        "logo_primary_path": "tachi-logo-primary.png",
        "logo_primary_dark_path": "tachi-logo-primary-dark.png",
        "logo_horizontal_path": "tachi-logo-horizontal.png",
    }

    for key, filename in logo_files.items():
        filepath = brand_dir / filename
        if filepath.exists() and filepath.stat().st_size > 0:
            result[key] = rel_brand + "/" + filename

    if result["logo_primary_path"]:
        result["has_logo_primary"] = True
    if result["logo_horizontal_path"]:
        result["has_logo_horizontal"] = True

    return result


# =============================================================================
# Typst Output Generation
# =============================================================================

def generate_report_data_typ(data: dict) -> str:
    """Generate complete report-data.typ content from parsed data."""
    lines = []

    # 3a: Header
    lines.append("// =============================================================================")
    lines.append("// Report Data: Auto-generated by tachi extract-report-data.py")
    lines.append("// =============================================================================")
    lines.append("// This file is generated at runtime and imported by main.typ.")
    lines.append("// Do NOT edit manually — it will be overwritten on next generation.")
    lines.append("// =============================================================================")
    lines.append("")

    # 3b: Metadata
    lines.append("// --- Metadata ----------------------------------------------------------------")
    lines.append(f'#let project-name = "{escape_typst_string(data["project_name"])}"')
    lines.append(f'#let assessment-date = "{escape_typst_string(data["assessment_date"])}"')
    if data["classification"]:
        lines.append(f'#let classification = "{escape_typst_string(data["classification"])}"')
    else:
        lines.append("#let classification = none")
    lines.append("")

    # 3c: Severity Counts
    sev = data["severity"]
    lines.append("// --- Severity Counts ---------------------------------------------------------")
    lines.append(f"#let critical-count = {sev['critical']}")
    lines.append(f"#let high-count = {sev['high']}")
    lines.append(f"#let medium-count = {sev['medium']}")
    lines.append(f"#let low-count = {sev['low']}")
    lines.append(f"#let note-count = {sev['note']}")
    lines.append(f"#let total-findings = {sev['total']}")
    # K13-posture (data-model.md §5, FR-K13.4): D-3's single rubric, computed
    # on the same post-clamp/inherent/qualitative severity dict as the counts
    # above. REQUIRED, no default — main.typ panics if a stale report-data.typ
    # lacks these (contracts/extraction-data-contract.md "report-data.typ").
    posture_level, posture_label = compute_risk_posture(sev)
    lines.append(f'#let risk-posture-level = "{escape_typst_string(posture_level)}"')
    lines.append(f'#let risk-posture-label = "{escape_typst_string(posture_label)}"')
    lines.append("")

    # 3c2: Baseline / Delta Data
    lines.append("// --- Baseline / Delta Data ---------------------------------------------------")
    lines.append(f"#let has-baseline = {_typst_bool(data.get('has_baseline', False))}")
    lines.append(f'#let baseline-source = "{escape_typst_string(data.get("baseline_source", ""))}"')
    lines.append(f'#let baseline-date = "{escape_typst_string(data.get("baseline_date", ""))}"')
    lines.append(f'#let baseline-finding-count = {data.get("baseline_finding_count", "0")}')
    lines.append(f'#let baseline-run-id = "{escape_typst_string(data.get("baseline_run_id", ""))}"')
    dc = data.get("delta_counts", {"new": 0, "unchanged": 0, "updated": 0, "resolved": 0})
    lines.append(f"#let delta-new-count = {dc['new']}")
    lines.append(f"#let delta-unchanged-count = {dc['unchanged']}")
    lines.append(f"#let delta-updated-count = {dc['updated']}")
    lines.append(f"#let delta-resolved-count = {dc['resolved']}")
    # Resolved findings list
    resolved = data.get("resolved_findings", [])
    if resolved:
        lines.append("#let resolved-findings = (")
        for rf in resolved:
            lines.append(
                f'  (id: "{escape_typst_string(rf["id"])}", '
                f'component: "{escape_typst_string(rf["component"])}", '
                f'threat: "{escape_typst_string(rf["threat"])}", '
                f'risk-level: "{escape_typst_string(rf["risk_level"])}", '
                f'resolution-reason: "{escape_typst_string(rf["resolution_reason"])}"),')
        lines.append(")")
    else:
        lines.append("#let resolved-findings = ()")
    lines.append("")

    # 3d: Page Inclusion Flags
    art = data["artifacts"]
    lines.append("// --- Page Inclusion Flags ----------------------------------------------------")
    lines.append(f"#let has-threat-report = {_typst_bool(art['threat_report_md'])}")
    lines.append(f"#let has-risk-scores = {_typst_bool(art['risk_scores_md'])}")
    lines.append(f"#let has-compensating-controls = {_typst_bool(art['compensating_controls_md'])}")
    lines.append(f"#let has-funnel-image = {_typst_bool(art['funnel_image'])}")
    lines.append(f"#let has-baseball-image = {_typst_bool(art['baseball_image'])}")
    lines.append(f"#let has-architecture-image = {_typst_bool(art['architecture_image'])}")
    lines.append("")

    # 3e: Data Source Tier
    lines.append("// --- Data Source Tier ---------------------------------------------------------")
    lines.append(f"#let data-source-tier = {data['tier']}")
    lines.append("")

    # 3f: Image Paths
    lines.append("// --- Image Paths (relative to templates/tachi/security-report/) --------------------")
    lines.append(f'#let funnel-image-path = "{escape_typst_string(data["funnel_image_path"])}"')
    lines.append(f'#let baseball-image-path = "{escape_typst_string(data["baseball_image_path"])}"')
    lines.append(f'#let architecture-image-path = "{escape_typst_string(data["architecture_image_path"])}"')
    lines.append(f"#let has-executive-architecture = {_typst_bool(bool(data.get('executive_architecture_image_path', '')))}")
    lines.append(f'#let executive-architecture-image-path = "{escape_typst_string(data.get("executive_architecture_image_path", ""))}"')
    lines.append("")

    # 3g: Executive Narrative
    lines.append("// --- Executive Narrative -----------------------------------------------------")
    if data["executive_narrative"]:
        lines.append(f'#let executive-narrative = "{escape_typst_string(data["executive_narrative"])}"')
    else:
        lines.append("#let executive-narrative = none")
    lines.append("")

    # 3h: Component Distribution
    lines.append("// --- Component Distribution --------------------------------------------------")
    if data["component_distribution"]:
        lines.append("#let component-distribution = (")
        for name, count in data["component_distribution"]:
            lines.append(f'  ("{escape_typst_string(name)}", {count}),')
        lines.append(")")
    else:
        lines.append("#let component-distribution = none")
    lines.append("")

    # 3i: Findings Array
    tier = data["tier"]
    lines.append(f"// --- Findings (Tier {tier}) -----------------------------------------------------")
    findings = data["findings"]
    if findings:
        lines.append("#let findings = (")
        for f in findings:
            lines.append(f"  ({_format_finding(f, tier)}),")
        lines.append(")")
    else:
        lines.append("#let findings = ()")
    lines.append("")

    # 3j: Coverage Matrix
    lines.append("// --- Coverage Matrix ---------------------------------------------------------")
    if data["coverage_matrix"]:
        lines.append("#let coverage-matrix = (")
        for entry in data["coverage_matrix"]:
            lines.append(f'  (category: "{escape_typst_string(entry["category"])}", found: {entry["found"]}, partial: {entry["partial"]}, missing: {entry["missing"]}),')
        lines.append(")")
    else:
        lines.append("#let coverage-matrix = ()")
    lines.append("")

    # 3k: Controls
    lines.append("// --- Detailed Controls -------------------------------------------------------")
    if data["controls"]:
        lines.append("#let controls = (")
        for c in data["controls"]:
            lines.append(f'  (component: "{escape_typst_string(c["component"])}", category: "{escape_typst_string(c["category"])}", status: "{escape_typst_string(c["status"])}", evidence: "{escape_typst_string(c["evidence"])}", effectiveness: "{escape_typst_string(c["effectiveness"])}"),')
        lines.append(")")
    else:
        lines.append("#let controls = ()")
    lines.append("")

    # 3l: Coverage Summary
    cs = data["coverage_summary"]
    lines.append("// --- Coverage Summary --------------------------------------------------------")
    lines.append("#let coverage-summary = (")
    lines.append(f"  total-found: {cs['total-found']},")
    lines.append(f"  total-partial: {cs['total-partial']},")
    lines.append(f"  total-missing: {cs['total-missing']},")
    lines.append(")")
    lines.append("")

    # 3m: Remediation Actions
    lines.append("// --- Remediation Actions -----------------------------------------------------")
    if data["remediation_actions"]:
        lines.append("#let remediation-actions = (")
        for r in data["remediation_actions"]:
            lines.append(f'  (severity: "{escape_typst_string(r["severity"])}", finding-id: "{escape_typst_string(r["finding-id"])}", finding-name: "{escape_typst_string(r["finding-name"])}", recommendation: "{escape_typst_string(r["recommendation"])}", sla: "{escape_typst_string(r["sla"])}", status: "{escape_typst_string(r["status"])}"),')
        lines.append(")")
    else:
        lines.append("#let remediation-actions = none")
    lines.append("")

    # 3n: Scope Data
    lines.append("// --- Scope Data (from threats.md Sections 1-2) ------------------------------")
    _append_scope_array(lines, "scope-components", data["scope_components"],
                        ["name", "type", "description"])
    lines.append("")
    _append_scope_array(lines, "scope-data-flows", data["scope_data_flows"],
                        ["source", "destination", "data", "protocol"])
    lines.append("")
    _append_scope_array(lines, "scope-trust-boundaries", data["scope_trust_boundaries"],
                        ["zone", "trust-level", "components"])
    lines.append("")
    _append_scope_array(lines, "scope-boundary-crossings", data["scope_boundary_crossings"],
                        ["crossing", "from-zone", "to-zone", "components", "controls"])
    lines.append("")
    lines.append(f"#let scope-component-count = {len(data['scope_components'])}")
    lines.append(f"#let scope-data-flow-count = {len(data['scope_data_flows'])}")
    lines.append(f"#let scope-trust-boundary-count = {len(data['scope_trust_boundaries'])}")
    lines.append("")

    # 3o: Brand Assets
    lines.append("// --- Brand Assets -----------------------------------------------------------")
    lines.append(f"#let has-logo-primary = {_typst_bool(data['has_logo_primary'])}")
    lines.append(f"#let has-logo-horizontal = {_typst_bool(data['has_logo_horizontal'])}")
    lines.append(f"#let logo-primary-path = {_typst_str_or_none(data['logo_primary_path'])}")
    lines.append(f"#let logo-primary-dark-path = {_typst_str_or_none(data['logo_primary_dark_path'])}")
    lines.append(f"#let logo-horizontal-path = {_typst_str_or_none(data['logo_horizontal_path'])}")
    lines.append("")

    # 3p: MAESTRO Data
    lines.append("// --- MAESTRO Data -----------------------------------------------------------")
    lines.append(f"#let has-maestro-data = {_typst_bool(data.get('has_maestro_data', False))}")
    if data.get("maestro_layer_distribution"):
        lines.append("#let maestro-layer-distribution = (")
        for layer in data["maestro_layer_distribution"]:
            lines.append(
                f'  (layer-id: "{escape_typst_string(layer["layer_id"])}", '
                f'layer-name: "{escape_typst_string(layer["layer_name"])}", '
                f'finding-count: {layer["finding_count"]}, '
                f'highest-severity: "{escape_typst_string(layer["highest_severity"])}", '
                f'coverage-state: "{escape_typst_string(layer["coverage_state"])}"),')
        lines.append(")")
    else:
        lines.append("#let maestro-layer-distribution = ()")
    lines.append(f'#let most-exposed-layer = "{escape_typst_string(data.get("most_exposed_layer", ""))}"')
    if data.get("maestro_findings_by_layer"):
        lines.append("#let maestro-findings-by-layer = (")
        for group in data["maestro_findings_by_layer"]:
            lines.append(
                f'  (layer-id: "{escape_typst_string(group["layer_id"])}", '
                f'layer-name: "{escape_typst_string(group["layer_name"])}", '
                f'coverage-state: "{escape_typst_string(group["coverage_state"])}", '
                f'findings: (')
            for f in group["findings"]:
                lines.append(
                    f'    (id: "{escape_typst_string(f["id"])}", '
                    f'component: "{escape_typst_string(f["component"])}", '
                    f'severity: "{escape_typst_string(f["severity"])}", '
                    f'threat: "{escape_typst_string(f["threat"])}"),')
            lines.append("  )),")
        lines.append(")")
    else:
        lines.append("#let maestro-findings-by-layer = ()")
    lines.append(f"#let has-maestro-stack-image = {_typst_bool(bool(data.get('maestro_stack_image_path', '')))}")
    lines.append(f'#let maestro-stack-image-path = "{escape_typst_string(data.get("maestro_stack_image_path", ""))}"')
    lines.append(f"#let has-maestro-heatmap-image = {_typst_bool(bool(data.get('maestro_heatmap_image_path', '')))}")
    lines.append(f'#let maestro-heatmap-image-path = "{escape_typst_string(data.get("maestro_heatmap_image_path", ""))}"')
    lines.append("")

    # 3q: Attack Tree Data
    lines.append("// --- Attack Tree Data --------------------------------------------------------")
    lines.append(f"#let has-attack-trees = {_typst_bool(data.get('has_attack_trees', False))}")
    attack_trees = data.get("attack_trees", [])
    if attack_trees:
        lines.append("#let attack-trees = (")
        for at in attack_trees:
            remediation_items = at.get("remediation", [])
            rem_typst = ", ".join(f'"{escape_typst_string(r)}"' for r in remediation_items)
            if rem_typst:
                rem_typst += ","
            lines.append(
                f'  (id: "{escape_typst_string(at["id"])}", '
                f'component: "{escape_typst_string(at.get("component", ""))}", '
                f'severity: "{escape_typst_string(at.get("severity", ""))}", '
                f'title: "{escape_typst_string(at.get("title", ""))}", '
                f'image-path: "{escape_typst_string(at.get("image_path", ""))}", '
                f'has-image: {_typst_bool(at.get("has_image", False))}, '
                f'mermaid-text: "{escape_typst_string(at.get("mermaid_code", ""))}", '
                f'narrative: "{escape_typst_string(at.get("narrative", ""))}", '
                f'remediation: ({rem_typst})),')
        lines.append(")")
    else:
        lines.append("#let attack-trees = ()")
    lines.append("")

    # 3r: Attack Chain Data
    lines.append("// --- Attack Chain Data -------------------------------------------------------")
    lines.append(f"#let has-attack-chains = {_typst_bool(data.get('has_attack_chains', False))}")
    attack_chains = data.get("attack_chains", [])
    surfaced_chains = [c for c in attack_chains if c.get("surfaced", False)]
    if surfaced_chains:
        lines.append("#let attack-chains = (")
        for chain in surfaced_chains:
            chain_id = escape_typst_string(chain.get("chain_id", ""))
            title = escape_typst_string(chain.get("title", ""))
            layers = chain.get("layers", [])
            layers_str = " → ".join(layers)
            max_sev = escape_typst_string(chain.get("max_severity", ""))
            narrative = escape_typst_string(chain.get("narrative", ""))
            has_img = _typst_bool(chain.get("has_image", False))
            img_path = escape_typst_string(chain.get("image_path", ""))
            # Collect finding IDs
            finding_ids = [f.get("finding_id", "") for f in chain.get("findings", [])]
            finding_ids_typst = ", ".join(f'"{escape_typst_string(fid)}"' for fid in finding_ids if fid)
            if finding_ids_typst:
                finding_ids_typst += ","
            lines.append(
                f'  (id: "{chain_id}", '
                f'title: "{title}", '
                f'layers: "{escape_typst_string(layers_str)}", '
                f'max-severity: "{max_sev}", '
                f'has-image: {has_img}, '
                f'image-path: "{img_path}", '
                f'narrative: "{narrative}", '
                f'finding-ids: ({finding_ids_typst})),')
        lines.append(")")
    else:
        lines.append("#let attack-chains = ()")
    # The outcome record (D13): emitted only when a record exists, so a pre-fix input's data file is unchanged. main.typ reads it with
    # `default: none`, and the Assessment Scope page prints any outcome other than `chains written`.
    if data.get("chain_outcome") is not None:
        lines.append(f'#let chain-outcome = "{escape_typst_string(data["chain_outcome"])}"')
    lines.append("")

    # 3t: Coverage Attestation Data
    # Always emitted so main.typ default-value guards have something to bind;
    # empty arrays when the gate is false, populated otherwise.
    lines.append("// --- Coverage Attestation Data ----------------------------------------------")
    lines.append(
        f"#let has-source-attribution = {_typst_bool(data.get('has_source_attribution', False))}"
    )
    per_finding_rows = data.get("per_finding_rows", [])
    if per_finding_rows:
        lines.append("#let per-finding-rows = (")
        for row in per_finding_rows:
            row_id = escape_typst_string(row.get("id", ""))
            title = escape_typst_string(row.get("title", ""))
            severity = escape_typst_string(row.get("severity", ""))
            ref_parts = []
            for ref_key, hyphen_key in (
                ("owasp_refs", "owasp-refs"),
                ("mitre_refs", "mitre-refs"),
                ("nist_refs", "nist-refs"),
                ("cwe_refs", "cwe-refs"),
            ):
                refs = row.get(ref_key, []) or ()
                if refs:
                    inner = ", ".join(
                        f'(id: "{escape_typst_string(r["id"])}", '
                        f'relationship: "{escape_typst_string(r["relationship"])}")'
                        for r in refs
                    )
                    ref_parts.append(f"{hyphen_key}: ({inner},)")
                else:
                    ref_parts.append(f"{hyphen_key}: ()")
            lines.append(
                f'  (id: "{row_id}", title: "{title}", severity: "{severity}", '
                f'{", ".join(ref_parts)}),'
            )
        lines.append(")")
    else:
        lines.append("#let per-finding-rows = ()")
    per_framework_aggregates = data.get("per_framework_aggregates", [])
    if per_framework_aggregates:
        lines.append("#let per-framework-aggregates = (")
        for agg in per_framework_aggregates:
            framework = escape_typst_string(agg.get("framework", ""))
            yaml_count = int(agg.get("yaml_record_count", 0))
            in_scope_count = int(
                agg.get("in_scope_yaml_record_count", yaml_count)
            )
            covered = int(agg.get("covered_count", 0))
            partial = int(agg.get("partial_count", 0))
            gap = int(agg.get("gap_count", 0))
            pct = escape_typst_string(agg.get("coverage_percentage", "N/A"))
            items = agg.get("items", []) or ()
            if items:
                items_inner = ", ".join(
                    f'(id: "{escape_typst_string(it["id"])}", '
                    f'classification: "{escape_typst_string(it["classification"])}")'
                    for it in items
                )
                items_typst = f"({items_inner},)"
            else:
                items_typst = "()"
            lines.append(
                f'  (framework: "{framework}", yaml-record-count: {yaml_count}, '
                f'in-scope-record-count: {in_scope_count}, '
                f'covered-count: {covered}, partial-count: {partial}, '
                f'gap-count: {gap}, coverage-percentage: "{pct}", '
                f'items: {items_typst}),'
            )
        lines.append(")")
    else:
        lines.append("#let per-framework-aggregates = ()")
    lines.append("")

    # 3u: Page Visibility
    lines.append("// --- Page Visibility (defaults, overridden by report-config.typ) ------------")
    lines.append("#let show-disclaimer = true")
    lines.append("#let show-methodology = true")
    lines.append("")

    return "\n".join(lines)


def _typst_bool(value: bool) -> str:
    return "true" if value else "false"


def _typst_str_or_none(value) -> str:
    if value is None:
        return "none"
    return f'"{escape_typst_string(str(value))}"'


def _format_finding(f: dict, tier: int) -> str:
    """Format a single finding dict as a Typst dictionary literal."""
    esc = escape_typst_string

    def _v(key, default=""):
        return esc(f.get(key, default))

    if tier == 1:
        base = (
            'id: "' + _v("id") + '", '
            'component: "' + _v("component") + '", '
            'threat: "' + _v("threat") + '", '
            'residual_score: "' + _v("residual_score") + '", '
            'residual_severity: "' + _v("residual_severity") + '", '
            'control_status: "' + _v("control_status") + '", '
            'recommendation: "' + _v("recommendation") + '"'
        )
    elif tier == 2:
        base = (
            'id: "' + _v("id") + '", '
            'component: "' + _v("component") + '", '
            'threat: "' + _v("threat") + '", '
            'composite_score: "' + _v("composite_score") + '", '
            'severity: "' + _v("severity") + '", '
            'cvss: "' + _v("cvss") + '", '
            'exploitability: "' + _v("exploitability") + '"'
        )
    else:  # tier == 3
        em_dash = "\u2014"
        base = (
            'id: "' + _v("id") + '", '
            'component: "' + _v("component") + '", '
            'threat: "' + _v("threat") + '", '
            'likelihood: "' + _v("likelihood", em_dash) + '", '
            'impact: "' + _v("impact", em_dash) + '", '
            'risk_level: "' + _v("risk_level") + '", '
            'mitigation: "' + _v("mitigation") + '"'
        )
    # Include delta_status when present (backward compatible across tiers). For
    # Tier 1/2 this field is populated by _merge_delta_status reading threats.md
    # Section 7; for Tier 3 it comes from parse_threats_findings directly.
    ds = f.get("delta_status", "")
    if ds:
        base += ', delta_status: "' + esc(ds) + '"'
    return base


def _append_scope_array(lines: list, var_name: str, items: list, keys: list):
    """Append a Typst array of dicts for scope data."""
    if items:
        lines.append(f"#let {var_name} = (")
        for item in items:
            parts = ", ".join(
                f'{k}: "{escape_typst_string(str(item.get(k, "")))}"' for k in keys
            )
            lines.append(f"  ({parts}),")
        lines.append(")")
    else:
        lines.append(f"#let {var_name} = ()")


# =============================================================================
# Build Directory (isolated operation)
# =============================================================================

# The report compiles from a throwaway copy of the template, so a run never
# writes under templates/ (AD-4). The extractor owns that copy's whole
# lifecycle: --build-dir and --remove-build-dir are the only places this script
# deletes a directory tree, and both go through _guard_build_dir() first.
BUILD_DIR_SUFFIX = (".tachi-build", "security-report")
DEFAULT_TEMPLATE_DIR = "templates/tachi/security-report"


class BuildDirError(Exception):
    """A build directory failed the path-shape guard or could not be prepared."""


def _guard_build_dir(raw: str, template_dirs, target_dir=None) -> str:
    """Check that ``raw`` is a build directory this script may delete and recreate.

    Returns its fully resolved path, the only path ever handed to a filesystem
    operation. No side effects. Raises BuildDirError naming the first rule
    broken, unless:

    * the resolved path lies strictly below the resolved working directory;
    * neither it nor any component below the working directory is a symlink (a
      prefix that merely spells the working directory differently, such as /tmp
      for /private/tmp, is fine);
    * it does not overlap a template directory (equal, inside it, or containing
      it) and does not contain ``target_dir`` (deleting it would destroy the
      input artifacts);
    * its last two components are exactly ``.tachi-build/security-report``;
    * if it exists, it is a directory.
    """
    cwd = os.path.realpath(os.getcwd())
    lexical = os.path.abspath(raw)  # '..' collapsed lexically; the path as given is never used again
    real = os.path.realpath(lexical)
    cwd_p, real_p = Path(cwd), Path(real)

    # Symlink walk over the lexical path: once a prefix resolves to the working
    # directory, every component below it must be a real directory entry.
    anchored = False
    probe = Path(lexical).anchor
    for part in Path(lexical).parts[1:]:
        probe = os.path.join(probe, part)
        if anchored:
            if os.path.islink(probe):
                raise BuildDirError(f"{probe} is a symlink; symlinks are never followed")
        elif os.path.realpath(probe) == cwd:
            anchored = True

    if real_p == cwd_p:
        raise BuildDirError("it is the working directory itself")
    if real_p in cwd_p.parents:
        raise BuildDirError("it is a parent of the working directory")
    if cwd_p not in real_p.parents:
        raise BuildDirError(f"it resolves outside the working directory ({cwd})")
    if not anchored:
        raise BuildDirError("it reaches the working directory only through a symlink")

    for template in template_dirs:
        template_p = Path(os.path.realpath(template))
        if real_p == template_p or real_p in template_p.parents or template_p in real_p.parents:
            raise BuildDirError(f"it overlaps the template directory {template}")
    if target_dir is not None:
        target_p = Path(os.path.realpath(target_dir))
        if real_p == target_p or real_p in target_p.parents:
            raise BuildDirError(f"it contains the target directory {target_dir}")

    if real_p.parts[-2:] != BUILD_DIR_SUFFIX:
        raise BuildDirError("it must end in .tachi-build/security-report")
    if os.path.lexists(real) and not os.path.isdir(real):
        raise BuildDirError("it exists and is not a directory")
    return real


def _materialize_build_dir(raw: str, template_src, target_dir) -> str:
    """Recreate the build directory and return its resolved path.

    Removes any existing directory, copies the template in, then lays
    ``{target_dir}/report-config.typ`` over the template's default when present.
    The guard runs again here, immediately before the first deletion, so a path
    swapped for a symlink after the early check is still refused. The template
    is checked before anything is deleted.
    """
    real = _guard_build_dir(raw, (template_src, DEFAULT_TEMPLATE_DIR), target_dir)
    if not os.path.isdir(template_src):
        raise BuildDirError(f"template directory not found: {template_src}")
    try:
        if os.path.lexists(real):
            shutil.rmtree(real)
        shutil.copytree(template_src, real)
        custom_config = Path(target_dir) / "report-config.typ"
        if custom_config.is_file():
            shutil.copyfile(custom_config, os.path.join(real, "report-config.typ"))
            print(f"Using custom report-config.typ from {target_dir}", file=sys.stderr)
        else:
            print("Using default report configuration", file=sys.stderr)
    except OSError as exc:  # shutil.Error is an OSError
        raise BuildDirError(f"could not prepare the build directory: {exc}") from exc
    print(f"Build directory ready: {raw}", file=sys.stderr)
    return real


def _remove_build_dir(raw: str) -> None:
    """Remove the build directory ``raw`` (same guard as --build-dir).

    Idempotent: a directory that is already gone is reported, not an error.
    Only the build directory itself goes; its parent .tachi-build/ stays.
    """
    real = _guard_build_dir(raw, (DEFAULT_TEMPLATE_DIR,))
    if not os.path.lexists(real):
        print(f"Build directory not present, nothing to remove: {raw}", file=sys.stderr)
        return
    try:
        shutil.rmtree(real)
    except OSError as exc:
        raise BuildDirError(f"could not remove the build directory: {exc}") from exc
    print(f"Removed build directory: {raw}", file=sys.stderr)


def _exit_build_dir_error(flag: str, raw: str, exc: BuildDirError) -> None:
    """Print a one-line reason on stderr and exit 2 (EXIT_VALIDATION_FAILURE)."""
    print(f"Error: {flag} {raw!r}: {exc}", file=sys.stderr)
    sys.exit(EXIT_VALIDATION_FAILURE)


# =============================================================================
# CLI Entry Point
# =============================================================================

_USAGE = (
    "%(prog)s [-h] --target-dir TARGET_DIR --output OUTPUT\n"
    "                              --template-dir TEMPLATE_DIR [--title TITLE]\n"
    "                              [--cleanup-mislabeled-images]\n"
    "       %(prog)s [-h] --target-dir TARGET_DIR --build-dir PATH\n"
    "                              [--template-dir TEMPLATE_DIR] [--title TITLE]\n"
    "                              [--cleanup-mislabeled-images]\n"
    "       %(prog)s [-h] --remove-build-dir PATH"
)

_EPILOG = """\
build directory (--build-dir / --remove-build-dir):
  The extractor owns PATH, a throwaway copy of the report template, so a run
  never writes under templates/. --build-dir removes any existing PATH, copies
  the template into it, lays TARGET_DIR/report-config.typ over the template's
  default when present, writes report-data.typ there and computes every image
  and brand path relative to PATH. Compile with:
    typst compile PATH/main.typ OUT/security-report.pdf --root .
  PATH must end in .tachi-build/security-report, lie below the working directory
  (not the directory itself or a parent), stay clear of the template directory
  and TARGET_DIR, and contain no symlink below the working directory; otherwise
  the extractor exits 2 before touching anything.
  In this mode the extractor writes only under the output directory (the
  directory that contains PATH's .tachi-build/) and the system temp directory,
  and only reads TARGET_DIR: the attack-tree and attack-chain PNGs go to
  OUT/attack-trees/ and OUT/attack-chains/, a corrected copy of a mislabeled
  infographic to OUT/, and --cleanup-mislabeled-images deletes a file only when
  it lies in OUT (with OUT other than TARGET_DIR nothing is deleted and one line
  on stderr says so). Without --build-dir these all stay next to the artifacts
  in TARGET_DIR, as before.

environment:
  TACHI_MMDC_PUPPETEER_CONFIG  absolute path to a regular file; when set, both mmdc
                               invocations get "-p <path>". Any other value fails loud.

exit codes:
  0 success; 1 missing required artifact (threats.md); 2 validation failure, or a
  build directory that fails the guard or cannot be prepared.
"""


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Extract structured data from tachi pipeline artifacts into a Typst data file.",
        usage=_USAGE,
        epilog=_EPILOG,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    # --target-dir / --output / --template-dir are enforced in _resolve_cli_mode,
    # not by argparse: --remove-build-dir needs none of them and --build-dir
    # replaces --output (and, optionally, --template-dir).
    parser.add_argument(
        "--target-dir",
        default=None,
        help="Directory containing tachi pipeline artifacts (threats.md, etc.). "
             "Required unless --remove-build-dir is given",
    )
    parser.add_argument(
        "--output",
        default=None,
        help="Output path for the generated report-data.typ file. "
             "Required unless --build-dir or --remove-build-dir is given",
    )
    parser.add_argument(
        "--template-dir",
        default=None,
        help="Path to templates/tachi/security-report/ directory. Required unless "
             "--build-dir or --remove-build-dir is given; with --build-dir it is the "
             "template copied into the build directory "
             "(default: templates/tachi/security-report)",
    )
    parser.add_argument(
        "--title",
        default=None,
        help="Title override for the report project name",
    )
    parser.add_argument(
        "--cleanup-mislabeled-images",
        action="store_true",
        help="Opt-in: delete a mislabeled duplicate image once a byte-identical, correctly-labeled counterpart is confirmed "
             "(with --build-dir, only a file that lies in the output directory)",
    )
    parser.add_argument(
        "--build-dir",
        default=None,
        metavar="PATH",
        help="Recreate PATH as a copy of the template and write report-data.typ into it "
             "instead of using --output; image and brand paths are computed relative to "
             "PATH (shape rules below)",
    )
    parser.add_argument(
        "--remove-build-dir",
        default=None,
        metavar="PATH",
        help="Remove the build directory PATH (same path guard as --build-dir) and "
             "exit; takes no other option",
    )
    return parser


def _resolve_cli_mode(parser: argparse.ArgumentParser, args) -> str:
    """Return "remove", "build" or "legacy"; exit 2 via parser.error() on a bad combination.

    The legacy requirement (--target-dir, --output and --template-dir) is
    re-imposed here with argparse's own message, so an invocation that uses only
    the original flags fails or succeeds exactly as before.
    """
    if args.remove_build_dir is not None:
        clashes = [
            flag
            for flag, given in (
                ("--target-dir", args.target_dir is not None),
                ("--output", args.output is not None),
                ("--template-dir", args.template_dir is not None),
                ("--build-dir", args.build_dir is not None),
                ("--title", args.title is not None),
                ("--cleanup-mislabeled-images", args.cleanup_mislabeled_images),
            )
            if given
        ]
        if clashes:
            parser.error("--remove-build-dir cannot be combined with " + ", ".join(clashes))
        return "remove"
    if args.build_dir is not None:
        if args.target_dir is None:
            parser.error("the following arguments are required: --target-dir")
        if args.output is not None:
            parser.error(
                "--output cannot be combined with --build-dir: "
                "report-data.typ is written inside the build directory"
            )
        return "build"
    missing = [
        flag
        for flag, value in (
            ("--target-dir", args.target_dir),
            ("--output", args.output),
            ("--template-dir", args.template_dir),
        )
        if value is None
    ]
    if missing:
        parser.error("the following arguments are required: " + ", ".join(missing))
    return "legacy"


def main():
    """CLI entrypoint: detect artifacts in --target-dir, select the richest
    data tier, and write the Typst data file to --output (or into the build
    directory with --build-dir; --remove-build-dir only removes one). Non-fatal
    issues log to stderr; exit codes are documented in the module docstring.
    """
    parser = build_parser()
    # parse_known_args plus the explicit error below is what parse_args() does,
    # but it lets a missing required flag (checked in _resolve_cli_mode) be
    # reported before an unrecognized one, as argparse's own check always did.
    args, unrecognized = parser.parse_known_args()
    mode = _resolve_cli_mode(parser, args)
    if unrecognized:
        parser.error("unrecognized arguments: " + " ".join(unrecognized))

    if mode == "remove":
        try:
            _remove_build_dir(args.remove_build_dir)
        except BuildDirError as exc:
            _exit_build_dir_error("--remove-build-dir", args.remove_build_dir, exc)
        sys.exit(EXIT_SUCCESS)

    target_dir = Path(args.target_dir)
    if mode == "build":
        # The template to copy. Guard the path now (no side effects) so a bad
        # --build-dir fails before any artifact parsing or mmdc rendering; the
        # guard runs again right before the build directory is recreated.
        template_src = Path(
            args.template_dir if args.template_dir is not None else DEFAULT_TEMPLATE_DIR
        )
        try:
            build_real = _guard_build_dir(
                args.build_dir, (template_src, DEFAULT_TEMPLATE_DIR), target_dir
            )
        except BuildDirError as exc:
            _exit_build_dir_error("--build-dir", args.build_dir, exc)
        # Every image, attack-tree and brand path is computed relative to the
        # build directory. Both ends are spelled in resolved form so the
        # relative paths stay inside the project root (which Typst enforces)
        # however the caller spelled them, for example /tmp for /private/tmp.
        template_dir = Path(build_real)
        target_dir = Path(os.path.realpath(target_dir))
        # The output directory is the build directory's grandparent (the guard
        # pins the ".tachi-build/security-report" suffix). Everything this run
        # renders or corrects lands there, never in target_dir (AR-1).
        image_dir = Path(build_real).parent.parent
    else:
        output_path = Path(args.output)
        template_dir = Path(args.template_dir)
        image_dir = None  # legacy mode: diagrams and corrected images go next to the artifacts

    # Artifact detection
    artifacts = detect_artifacts(target_dir)

    if not artifacts["threats_md"]:
        print(f"Error: threats.md not found in {target_dir}", file=sys.stderr)
        sys.exit(EXIT_MISSING_ARTIFACT)

    # Tier selection
    tier = determine_tier(artifacts)
    print(f"Tier {tier} selected, parsing artifacts...", file=sys.stderr)

    # Read threats.md (always required)
    threats_content = (target_dir / "threats.md").read_text(encoding="utf-8")

    # Parse frontmatter
    frontmatter = parse_frontmatter(threats_content)

    # Parse project name
    project_name = parse_project_name(threats_content, args.title, target_dir)

    # Parse baseline metadata for delta-aware output
    baseline = parse_baseline_frontmatter(threats_content)
    has_baseline = baseline["has_baseline"]

    # Parse resolved findings from Section 4c (legacy `4b` heading also
    # accepted, FR-K12.5); empty when no baseline
    resolved_findings = parse_resolved_findings(threats_content)

    # Schema version check
    if frontmatter["schema_version"] == "1.0":
        print("Info: Schema v1.0 detected — correlated findings omitted", file=sys.stderr)

    # Initialize data dict that accumulates all parsed data
    data = {
        "project_name": project_name,
        "assessment_date": frontmatter["date"],
        "classification": frontmatter["classification"],
        "tier": tier,
        "artifacts": artifacts,
        "target_dir": str(target_dir),
        "template_dir": str(template_dir),
    }

    # Defaults for non-Tier-1 scenarios (Tier 1 overwrites these)
    data["coverage_matrix"] = []
    data["controls"] = []
    data["coverage_summary"] = {"total-found": 0, "total-partial": 0, "total-missing": 0}

    # Parse severity counts and findings based on tier
    cc_data = None
    if tier == 1:
        cc_content = (target_dir / "compensating-controls.md").read_text(encoding="utf-8")
        # K11 (data-model.md §3, F2): join risk-scores composites onto rows
        # whose Coverage Matrix has no Inherent Score/Inherent column. Tier 1
        # now reads risk-scores.md too, when present (previously read only
        # at tier 2).
        composites_by_id = None
        if artifacts["risk_scores_md"]:
            rs_content_for_join = (target_dir / "risk-scores.md").read_text(encoding="utf-8")
            composites_by_id = composite_scores_by_id(parse_risk_scores_findings(rs_content_for_join))
        cc_data = parse_compensating_controls_md(cc_content, composites_by_id=composites_by_id)
        data["severity"] = cc_data["severity"]
        data["findings"] = cc_data["findings"]
        data["coverage_matrix"] = cc_data["coverage_matrix"]
        data["controls"] = cc_data["controls"]
        data["coverage_summary"] = cc_data["coverage_summary"]
        # K13.1 (data-model.md §7, FR-K13.1): resolve every Tier-1 finding's
        # `recommendation` — the analyzer join above, else the threats.md
        # Section 7 mitigation (prefixed), else the placeholder. Warn once,
        # ahead of the fallback mutation, when Section 4 has entries but
        # none of them joined (the drift signal).
        if _section4_has_content(cc_content) and not any(
            f.get("recommendation", "").strip() for f in data["findings"]
        ):
            print(
                "Warning: controls Section 4 has content but no recommendations "
                "matched; using threat-model mitigations",
                file=sys.stderr,
            )
        _apply_recommendation_fallback(data["findings"], threats_content)
    elif tier == 2:
        rs_content = (target_dir / "risk-scores.md").read_text(encoding="utf-8")
        data["severity"] = parse_risk_scores_severity(rs_content)
        data["findings"] = parse_risk_scores_findings(rs_content)
    else:  # tier == 3
        data["findings"] = parse_threats_findings(threats_content)
        # Derive severity counts from findings array for consistency.
        # Section 6 Risk Summary uses deduplication (correlation groups) which
        # causes counts to diverge from the raw findings in Section 7.
        sev = _empty_severity()
        for f in data["findings"]:
            key = f.get("risk_level", "").lower()
            if key in sev:
                sev[key] += 1
        sev["total"] = len(data["findings"])
        data["severity"] = sev
        # K13.1: `mitigation` is the only field parse_threats_findings emits
        # (data-model.md §7 row 3) — it becomes the placeholder when empty,
        # which the card, the roadmap and the attack path then all inherit.
        for f in data["findings"]:
            f["mitigation"] = _placeholder_if_empty(f.get("mitigation", ""))

    # parse_threats_findings attaches source_attribution + delta_status at Tier 3,
    # but cc/rs parsers don't read threats.md. Without these merges, F-B's gate
    # stays false (silently omitting coverage-attestation) and Tier 1/2 findings
    # lose their NEW / UPDATED badges on every real pipeline run that has cc.md
    # or rs.md.
    if tier in (1, 2):
        _merge_source_attribution(data["findings"], threats_content)
        _merge_delta_status(data["findings"], threats_content)

    # Component distribution (from whichever findings source is active)
    data["component_distribution"] = parse_component_distribution(data["findings"])

    # Scope data from threats.md Sections 1-2
    scope = parse_scope_data(threats_content)
    data["scope_components"] = scope["components"]
    data["scope_data_flows"] = scope["data_flows"]
    data["scope_trust_boundaries"] = scope["trust_boundaries"]
    data["scope_boundary_crossings"] = scope["boundary_crossings"]

    # Executive narrative from threat-report.md
    tr_data = None
    tr_content = None
    if artifacts["threat_report_md"]:
        tr_content = (target_dir / "threat-report.md").read_text(encoding="utf-8")
        tr_data = parse_threat_report_md(tr_content)
        data["executive_narrative"] = tr_data["executive_narrative"]
    else:
        data["executive_narrative"] = None

    # Remediation actions with source priority (T023)
    data["remediation_actions"] = build_remediation_actions(
        data["findings"], tier, cc_data, tr_data
    )

    # Image paths (relative from template dir to target dir)
    images = detect_images(
        target_dir, template_dir, cleanup=args.cleanup_mislabeled_images, image_dir=image_dir
    )
    data["funnel_image_path"] = images["funnel_image_path"]
    data["baseball_image_path"] = images["baseball_image_path"]
    data["architecture_image_path"] = images["architecture_image_path"]
    data["maestro_stack_image_path"] = images["maestro_stack_image_path"]
    data["maestro_heatmap_image_path"] = images["maestro_heatmap_image_path"]
    data["executive_architecture_image_path"] = images["executive_architecture_image_path"]

    # MAESTRO data from threats.md
    maestro = parse_maestro_data(threats_content)
    data["has_maestro_data"] = maestro["has_maestro_data"]
    data["maestro_layer_distribution"] = maestro["maestro_layer_distribution"]
    data["most_exposed_layer"] = maestro["most_exposed_layer"]
    data["maestro_findings_by_layer"] = maestro["maestro_findings_by_layer"]

    # Attack tree data — try standalone files first, fall back to inline in threat-report.md
    if artifacts.get("has_attack_trees") or artifacts.get("threat_report_md"):
        attack_trees = parse_attack_trees(target_dir, data["findings"], tr_content=tr_content)
        render_mermaid_to_png(attack_trees, target_dir, template_dir, image_dir=image_dir)
        data["has_attack_trees"] = len(attack_trees) > 0
        data["attack_trees"] = attack_trees
        if attack_trees:
            print(f"Attack trees: {len(attack_trees)} Critical/High entries extracted", file=sys.stderr)
    else:
        data["has_attack_trees"] = False
        data["attack_trees"] = []

    # Attack chain data (cross-layer correlation). The outcome record is read once, from the threats.md text already in hand.
    chain_outcome = chain_outcome_text(parse_chain_outcome(threats_content))
    if chain_outcome is not None:
        data["chain_outcome"] = chain_outcome
    if artifacts.get("has_attack_chains"):
        has_chains, chains = prepare_attack_chains(
            target_dir, data["findings"], template_dir, image_dir=image_dir
        )
        data["has_attack_chains"] = has_chains
        data["attack_chains"] = chains
        surfaced = [c for c in chains if c.get("surfaced", False)]
        if surfaced:
            print(f"Attack chains: {len(surfaced)} surfaced chain(s) extracted", file=sys.stderr)
    else:
        data["has_attack_chains"] = False
        data["attack_chains"] = []

    # Empty arrays on the false branch so the Typst consumer's `.len() > 0`
    # check fires safely even when the gate is false.
    data["has_source_attribution"] = compute_has_source_attribution(data["findings"])
    if data["has_source_attribution"]:
        data["per_finding_rows"] = build_per_finding_rows(data["findings"])
        data["per_framework_aggregates"] = build_per_framework_aggregates(data["findings"])
        print(
            f"Coverage attestation: gate=true, "
            f"{len(data['per_finding_rows'])} per-finding row(s), "
            f"{len(data['per_framework_aggregates'])} per-framework aggregate(s)",
            file=sys.stderr,
        )
    else:
        data["per_finding_rows"] = []
        data["per_framework_aggregates"] = []

    # Delta / baseline data
    data["has_baseline"] = has_baseline
    data["baseline_source"] = baseline["source"] or ""
    data["baseline_date"] = baseline["date"] or ""
    data["baseline_finding_count"] = baseline["finding_count"] or "0"
    data["baseline_run_id"] = baseline["run_id"] or ""
    data["resolved_findings"] = resolved_findings

    # Delta counts, over the normalized Section 7 map (K12, FR-K12.1/K12.2),
    # never over data["findings"] (architect re-review NM-1). Per-finding
    # badge stamping happens above via _merge_delta_status/apply_delta_status
    # (Tier 1/2) or parse_threats_findings (Tier 3). warn_delta_scope emits
    # PD-16's scoped, aggregated warnings for the tier's own finding-ID set;
    # it no-ops on its own unless has_baseline, so the call is unconditional.
    status_by_id, has_status_column, row_count = delta_status_by_id(threats_content)
    tier_ids = [f.get("id", "") for f in data["findings"]]
    warn_delta_scope(has_baseline, has_status_column, status_by_id, row_count, tier_ids)
    if has_baseline:
        data["delta_counts"] = compute_delta_counts(status_by_id, resolved_findings)
    else:
        data["delta_counts"] = {"new": 0, "unchanged": 0, "updated": 0, "resolved": 0}

    # Brand assets
    brand = detect_brand_assets(template_dir)
    data["has_logo_primary"] = brand["has_logo_primary"]
    data["has_logo_horizontal"] = brand["has_logo_horizontal"]
    data["logo_primary_path"] = brand["logo_primary_path"]
    data["logo_primary_dark_path"] = brand["logo_primary_dark_path"]
    data["logo_horizontal_path"] = brand["logo_horizontal_path"]

    # Validate internal consistency
    validation_errors = validate(data)
    if validation_errors:
        for err in validation_errors:
            print(f"Validation error: {err}", file=sys.stderr)
        sys.exit(EXIT_VALIDATION_FAILURE)

    # Generate Typst output
    typst_output = generate_report_data_typ(data)

    if mode == "build":
        # Recreate the build directory only now that extraction has succeeded,
        # so a failed run never disturbs the previous one.
        try:
            build_real = _materialize_build_dir(args.build_dir, template_src, target_dir)
        except BuildDirError as exc:
            _exit_build_dir_error("--build-dir", args.build_dir, exc)
        output_path = Path(build_real) / "report-data.typ"

    # Write output
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(typst_output, encoding="utf-8")

    finding_count = len(data["findings"])
    print(f"report-data.typ generated ({finding_count} findings, Tier {tier})", file=sys.stderr)
    sys.exit(EXIT_SUCCESS)


if __name__ == "__main__":
    main()
