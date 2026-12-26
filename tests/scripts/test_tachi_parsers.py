"""Unit tests for the shared ``scripts/tachi_parsers.py`` helpers.

Exercises :func:`classify_maestro_coverage_state` and the
:data:`SEVERITY_ORDINAL` ordinal-0 invariant introduced by Feature 311
(MAESTRO Matrix Model B — clean vs. n/a), plus Feature 373's K9/K10/K12
shared-parser fixes (adopter install + output fidelity).

``classify_maestro_coverage_state`` is the single inheritance point both
extractors call to translate the Section-6 "Highest Severity" carried token
into the ``coverage_state`` enum. It is pure (reads only its two arguments),
does NOT read Section 1, and does NOT decide applicability — it classifies the
orchestrator's already-authored decision. See
``specs/311-maestro-matrix-model-b-clean-vs-na/contracts/coverage-state-classifier.contract.md``
and ADR-047 (D2/D3/D5).

Feature 373 additions (tasks.md T016; data-model.md §3/§6; contracts/
extraction-data-contract.md):
  - K9: ``normalize_header``/``HEADER_ALIASES``, the level-aware stop rule in
    ``parse_markdown_table``, ``is_placeholder_id``, ``parse_score``.
  - K10: ``match_heading``-based MAESTRO heading matching (level 3 or 4) in
    both extractors.
  - K12: ``normalize_delta_status``, ``delta_status_by_id``,
    ``compute_delta_counts`` (new signature, counts the normalized Section 7
    map), ``apply_delta_status``, ``warn_delta_scope``, and the
    4b|4c-accepting ``parse_resolved_findings``.

Fixtures live under ``tests/scripts/fixtures/fidelity_373/`` — see that
directory's README.md for hand-computed expected values and the buggy
reads the pre-Feature-373 parsers produced.

Stdlib-only per PAT-014 — no PyYAML, no Path operations beyond importlib.
"""

from __future__ import annotations

import ast
import inspect
import itertools
import json
import random
import re
import sys
import time
from decimal import Decimal
from pathlib import Path

import pytest


REPO_ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO_ROOT / "scripts"))

import sarif_common  # noqa: E402  -- correlation_assignments re-applies D8's rules, and one test runs both
import tachi_parsers  # noqa: E402  -- for the private fence scan (T079)
import tachi_parts  # noqa: E402  -- the escapers whose references the decoder reverses

from tachi_parsers import (  # noqa: E402  -- import after sys.path mutation
    SEVERITY_ORDINAL,
    CHAIN_OUTCOME_LABEL,
    HEADER_ALIASES,
    classify_maestro_coverage_state,
    normalize_header,
    is_placeholder_id,
    parse_score,
    match_heading,
    parse_markdown_table,
    parse_compensating_controls_md,
    parse_risk_scores_findings,
    composite_scores_by_id,
    parse_threats_findings,
    classify_control_status,
    normalize_delta_status,
    delta_status_by_id,
    compute_delta_counts,
    apply_delta_status,
    warn_delta_scope,
    parse_resolved_findings,
    compute_risk_posture,
    ReferenceSetError,
    parse_reference_set,
    decode_references,
    attack_tree_source,
    parse_attack_chains,
    parse_chain_outcome,
    read_chain_outcome,
    chain_outcome_text,
    detect_artifacts,
    parse_correlation_groups,
    parse_controls_assessment_inputs,
    parse_sarif_member_set,
    FORM_LACKS_CAUSE,
    FORM_LACKS_FLAG,
    strip_bold,
    recommendation_text,
    parse_finding_layers,
    component_layers,
    finding_layer_of,
    carried_agp_patterns,
    _assign_correlation_groups,
    _section_4b_patterns,
    _find_table_with_column,
    _ids_of_a_bolded_lead,
    _per_finding_layers,
    _fence_roles,
    _unfenced_lines,
    _FIRST_CELL,
    _TITLE_SEPARATOR,
)

FIXTURES_DIR = REPO_ROOT / "tests" / "scripts" / "fixtures" / "fidelity_373"


def _composites_from_fixture(subdir: str) -> dict:
    """Build a K11 ``composites_by_id`` map from a fixture's risk-scores.md."""
    return composite_scores_by_id(parse_risk_scores_findings(_read_fixture(subdir, "risk-scores.md")))


def _read_fixture(subdir: str, filename: str) -> str:
    return (FIXTURES_DIR / subdir / filename).read_text(encoding="utf-8")


# Canonical Section-6 zero-finding tokens (ADR-047 D1; data-model.md Entity 1).
# Authored with U+2014 (em-dash); no trailing period in the markdown cell.
_CLEAN_TOKEN = "Analyzed — no findings this scan"
_NA_TOKEN = "Not applicable — no components map to this layer"
# Same n/a phrase written with U+2013 (en-dash) — must still classify as n/a
# (INV-2 dash tolerance; the populator/extractor read-robustness parity).
_NA_TOKEN_ENDASH = "Not applicable – no components map to this layer"


# =============================================================================
# classify_maestro_coverage_state — mapping table (contract T-1..T-5)
# =============================================================================

# T-1: any positive finding count is "findings" regardless of severity.
def test_positive_finding_count_is_findings():
    assert classify_maestro_coverage_state(8, "Critical") == "findings"
    assert classify_maestro_coverage_state(2, "High") == "findings"


# T-2: zero findings + the clean token → "clean".
def test_zero_findings_clean_token_is_clean():
    assert classify_maestro_coverage_state(0, _CLEAN_TOKEN) == "clean"


# T-3: zero findings + the n/a token → "not_applicable".
def test_zero_findings_na_token_is_not_applicable():
    assert classify_maestro_coverage_state(0, _NA_TOKEN) == "not_applicable"


# T-4: zero findings + empty / unrecognized → "clean" (backfill default; INV-4).
def test_zero_findings_empty_is_clean_backfill_default():
    assert classify_maestro_coverage_state(0, "") == "clean"


def test_zero_findings_unrecognized_is_clean():
    assert classify_maestro_coverage_state(0, "n/a-ish unknown") == "clean"


# T-5: en-dash (U+2013) tolerance on the n/a phrase → "not_applicable".
def test_na_token_endash_tolerated_is_not_applicable():
    assert classify_maestro_coverage_state(0, _NA_TOKEN_ENDASH) == "not_applicable"


# =============================================================================
# INV-3 / D5: zero-finding tokens resolve to severity ordinal 0
# =============================================================================

# T-6: neither the n/a nor the clean token is in SEVERITY_ORDINAL, so both
# dict-miss to rank 0 — compute_most_exposed_layer never selects them.
def test_zero_finding_tokens_resolve_to_ordinal_zero():
    assert SEVERITY_ORDINAL.get(_NA_TOKEN, 0) == 0
    assert SEVERITY_ORDINAL.get(_CLEAN_TOKEN, 0) == 0


# =============================================================================
# Feature 373 K9: normalize_header / HEADER_ALIASES, is_placeholder_id,
# parse_score
# =============================================================================

def test_normalize_header_casefolds_strips_trailing_dot_collapses_whitespace():
    assert normalize_header("Residual  Sev.") == "residual sev"
    assert normalize_header("RESIDUAL SCORE") == "residual score"
    assert normalize_header("Inherent") == "inherent"


def test_header_aliases_resolve_all_four_canonical_fields():
    # FR-K9.1's alias table (data-model.md §3): both the long and short
    # spelling of every field resolve to the same canonical name. Inherent
    # Score/Control Status are consumed starting with K11 (T020); the table
    # itself is complete from K9 (T016) on.
    assert HEADER_ALIASES[normalize_header("Residual Score")] == "residual_score"
    assert HEADER_ALIASES[normalize_header("Residual")] == "residual_score"
    assert HEADER_ALIASES[normalize_header("Residual Severity")] == "residual_severity"
    assert HEADER_ALIASES[normalize_header("Residual Sev.")] == "residual_severity"
    assert HEADER_ALIASES[normalize_header("Inherent Score")] == "inherent_score"
    assert HEADER_ALIASES[normalize_header("Inherent")] == "inherent_score"
    assert HEADER_ALIASES[normalize_header("Control Status")] == "control_status"
    assert HEADER_ALIASES[normalize_header("Status")] == "control_status"


def test_is_placeholder_id():
    assert is_placeholder_id("") is True
    assert is_placeholder_id("   ") is True
    assert is_placeholder_id("-") is True
    assert is_placeholder_id("--") is True
    assert is_placeholder_id("–") is True  # en dash
    assert is_placeholder_id("—") is True  # em dash
    assert is_placeholder_id("T-1") is False
    assert is_placeholder_id("F-7") is False


def test_parse_score_valid():
    assert parse_score("8.0") == Decimal("8.0")
    assert parse_score(" 4.5 ") == Decimal("4.5")


def test_parse_score_unparseable_returns_none():
    # data-model.md §3: "", "—", "8.5 (High)" are all unparseable.
    assert parse_score("") is None
    assert parse_score("—") is None  # em dash
    assert parse_score("8.5 (High)") is None


def test_parse_score_rejects_non_finite():
    # Decimal("NaN") parses without raising; only the finiteness check
    # rejects it (K9's explicit NaN/Infinity rule; do not confuse with a
    # parse failure).
    assert parse_score("NaN") is None
    assert parse_score("Infinity") is None
    assert parse_score("-Infinity") is None


def test_parse_score_never_raises_on_non_string_input():
    # T036 L-5 (code-reviewer-373.md, extraction-data-contract.md's
    # parse_score row): the contract says parse_score returns None on
    # failure and never raises. `s.strip()` has no fallback on an object
    # with no `.strip()` method -- None.strip() (and int/float/list, none
    # of which define `.strip()`) raised an uncaught AttributeError before
    # this fix, rather than returning None like any other unparseable
    # value. Latent today because every current caller passes a string.
    assert parse_score(None) is None
    assert parse_score(5) is None
    assert parse_score(5.0) is None
    assert parse_score([1, 2]) is None
    assert parse_score({}) is None


# =============================================================================
# Feature 373 K9: the level-aware parse_markdown_table stop rule, and
# parse_compensating_controls_md's short-form/empty-band fidelity
# =============================================================================

def test_parse_markdown_table_empty_h3_band_yields_no_phantom_rows():
    # Direct regression for the stop-rule fix: querying an empty "### Critical
    # Residual Severity" section must not scan across "### High Residual
    # Severity" into its real row (the pre-fix "adopts the next band's table"
    # bug), nor across the empty "### Low..." into "### Summary Statistics"'s
    # unrelated table (the "phantom rows" bug — fixtures README).
    content = _read_fixture("controls_bands_shortform", "compensating-controls.md")
    assert parse_markdown_table(content, "### Critical Residual Severity") == []
    assert parse_markdown_table(content, "### Low Residual Severity") == []
    high_rows = parse_markdown_table(content, "### High Residual Severity")
    assert len(high_rows) == 1
    assert high_rows[0]["Threat ID"] == "T-1"


_RISK_SUMMARY_TITLE_SNIPPET = """\
# Threat Model Risk Summary

Some narrative text under the document title. No table here.

## 1. Components

| Component | Type |
|-----------|------|
| API | service |
"""


def test_pin_risk_summary_matching_document_title_stops_at_next_h2():
    # RC-3 (K9, P0 architect finding F-1): the bare-substring "Risk
    # Summary" fallback can match a document TITLE line ("# Threat Model
    # Risk Summary") when the title contains the search string and
    # precedes the real "## 6. Risk Summary" section. With the pre-fix
    # stop rule (`level <= matched_level`, matched_level=1), the scan
    # never stops at the next "##" and wrongly adopts this later
    # "## 1. Components" table. After the fix (`level <= max(matched_level,
    # 2)`), a level-1 match stops at the next "##"/"#" line exactly like a
    # level-2 match, so this returns [] (W0 behavior) — never a later
    # section's table.
    assert parse_markdown_table(_RISK_SUMMARY_TITLE_SNIPPET, "Risk Summary") == []


def test_shortform_headers_and_empty_bands_yield_exactly_two_findings():
    # US-3a #1/#2 (K9/FR-K9.1-K9.2): short-form Coverage Matrix headers
    # resolve via HEADER_ALIASES, and the empty Critical/Low bands yield no
    # rows — exactly 2 findings, not the pre-fix 7 (2 real + 5 phantom).
    content = _read_fixture("controls_bands_shortform", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    assert [f["id"] for f in data["findings"]] == ["T-1", "T-2"]
    t1, t2 = data["findings"]
    assert t1["residual_score"] == "8.0"
    assert t1["residual_severity"] == "High"
    assert t2["residual_score"] == "4.5"
    assert t2["residual_severity"] == "Medium"
    assert data["severity"] == {
        "critical": 0, "high": 1, "medium": 1, "low": 0, "note": 0, "total": 2,
    }


# =============================================================================
# Feature 373 K10: MAESTRO heading matched at level 3 or level 4
# =============================================================================

def test_infographic_maestro_h3_heading_parses(extract_infographic_data):
    # US-3a #4 (K10/FR-K10.1): a "###" MAESTRO heading (3 hashes) instead of
    # the canonical "####" must still be found.
    content = _read_fixture("maestro_heading_h3", "threats.md")
    layers = extract_infographic_data.parse_maestro_layer_distribution(content)
    assert len(layers) == 2
    assert layers[0]["layer_id"] == "L1"
    assert layers[0]["finding_count"] == 3
    assert layers[0]["highest_severity"] == "Critical"
    assert layers[1]["layer_id"] == "L4"
    assert layers[1]["finding_count"] == 2
    assert layers[1]["highest_severity"] == "High"


def test_report_maestro_h3_heading_parses(extract_report_data):
    content = _read_fixture("maestro_heading_h3", "threats.md")
    result = extract_report_data.parse_maestro_data(content)
    assert result["has_maestro_data"] is True
    assert [l["layer_id"] for l in result["maestro_layer_distribution"]] == ["L1", "L4"]
    # Critical (L1, 3 findings) outranks High (L4, 2 findings) on count alone.
    assert result["most_exposed_layer"] == "L1 — Foundation Model"


# =============================================================================
# Feature 373 K12: normalize_delta_status, delta_status_by_id,
# compute_delta_counts (new signature), apply_delta_status, warn_delta_scope,
# and the 4b|4c-accepting parse_resolved_findings
# =============================================================================

def test_normalize_delta_status_bracket_and_emphasis_variants():
    # N6 order (data-model.md §6): strip backtick/emphasis/whitespace run,
    # then one [...] pair, then the run again, then upper-case.
    assert normalize_delta_status("NEW") == "NEW"
    assert normalize_delta_status("[NEW]") == "NEW"
    assert normalize_delta_status("**[NEW]**") == "NEW"
    assert normalize_delta_status("`[NEW]`") == "NEW"
    assert normalize_delta_status(" new ") == "NEW"
    assert normalize_delta_status("UPDATED") == "UPDATED"
    assert normalize_delta_status("[UNCHANGED]") == "UNCHANGED"


def test_baseline_resolved_4c_exact_delta_counts():
    # US-3a #5: a `## 4c.` baseline with every bracketed Status spelling
    # (bare NEW, [NEW], **[NEW]**, `[NEW]`) plus UPDATED/UNCHANGED, and one
    # placeholder resolved row that must not be counted.
    content = _read_fixture("baseline_resolved_4c", "threats.md")
    status_by_id, has_status_column, row_count = delta_status_by_id(content)
    assert has_status_column is True
    assert row_count == 6
    assert status_by_id == {
        "F-1": "NEW", "F-2": "NEW", "F-3": "NEW", "F-4": "NEW",
        "F-5": "UPDATED", "F-6": "UNCHANGED",
    }
    resolved = parse_resolved_findings(content)
    assert [f["id"] for f in resolved] == ["F-7", "F-8"]  # placeholder row skipped
    counts = compute_delta_counts(status_by_id, resolved)
    assert counts == {"new": 4, "updated": 1, "unchanged": 1, "resolved": 2}


def test_tier3_parse_threats_findings_normalizes_bracket_and_emphasis_variants():
    # K12 (T016 gap): tier-3 parse_threats_findings must normalize Status at
    # parse, same as delta_status_by_id's Section 7 map, so tier-3 badges
    # and top_findings[].delta_status never show a raw "[NEW]"-style value.
    # Reuses baseline_resolved_4c's bracket/emphasis matrix (bare NEW,
    # [NEW], **[NEW]**, `[NEW]`, UPDATED, UNCHANGED) — the same fixture
    # test_baseline_resolved_4c_exact_delta_counts reads above.
    content = _read_fixture("baseline_resolved_4c", "threats.md")
    findings = parse_threats_findings(content)
    delta_status_by_finding_id = {f["id"]: f["delta_status"] for f in findings}
    assert delta_status_by_finding_id == {
        "F-1": "NEW", "F-2": "NEW", "F-3": "NEW", "F-4": "NEW",
        "F-5": "UPDATED", "F-6": "UNCHANGED",
    }


def test_baseline_resolved_4b_legacy_matches_4c_resolved_count():
    # US-3a #6: the legacy `## 4b. Resolved Findings` heading yields the
    # same resolved count (2) as its `## 4c.` twin, proving heading-spelling
    # parity (FR-K12.4).
    content = _read_fixture("baseline_resolved_4b_legacy", "threats.md")
    status_by_id, has_status_column, row_count = delta_status_by_id(content)
    assert has_status_column is True
    assert row_count == 3
    assert status_by_id == {"F-1": "NEW", "F-5": "UPDATED", "F-6": "UNCHANGED"}
    resolved = parse_resolved_findings(content)
    assert [f["id"] for f in resolved] == ["F-7", "F-8"]
    counts = compute_delta_counts(status_by_id, resolved)
    assert counts == {"new": 1, "updated": 1, "unchanged": 1, "resolved": 2}


def test_non_baseline_no_status_column_yields_empty_map_and_no_warning(capsys):
    # US-3a #7 (second half): a Status-less Section 7 on a non-baseline run
    # (the real maestro-reference/mobile-banking-app shape) must not warn,
    # and delta_counts comes back all zero.
    content = _read_fixture("non_baseline_no_status_column", "threats.md")
    status_by_id, has_status_column, row_count = delta_status_by_id(content)
    assert has_status_column is False
    assert row_count == 2
    assert status_by_id == {}
    counts = compute_delta_counts(status_by_id, [])
    assert counts == {"new": 0, "updated": 0, "unchanged": 0, "resolved": 0}
    warn_delta_scope(False, has_status_column, status_by_id, row_count, {"B-1", "B-2"})
    assert capsys.readouterr().err == ""


def test_baseline_status_id_mismatch_warns_but_counts_unrestricted(capsys):
    # US-3a #7 (first half); architect F1/NM-1: the map's ID set differs
    # from the tier's finding-ID set. delta_counts is computed over the
    # normalized map, unrestricted by the tier's IDs — the warning is
    # informational only.
    threats_content = _read_fixture("baseline_status_id_mismatch", "threats.md")
    controls_content = _read_fixture("baseline_status_id_mismatch", "compensating-controls.md")
    status_by_id, has_status_column, row_count = delta_status_by_id(threats_content)
    assert has_status_column is True
    assert status_by_id == {"A-1": "NEW", "A-2": "UNCHANGED", "A-3": "UPDATED"}

    tier1_data = parse_compensating_controls_md(controls_content)
    tier_ids = {f["id"] for f in tier1_data["findings"]}
    assert tier_ids == {"A-1", "A-2", "A-4"}

    counts = compute_delta_counts(status_by_id, [])
    assert counts == {"new": 1, "updated": 1, "unchanged": 1, "resolved": 0}

    warn_delta_scope(True, has_status_column, status_by_id, row_count, tier_ids)
    err = capsys.readouterr().err
    assert (
        "Section 7 status IDs differ from tier finding IDs "
        "(1 only-in-map, 1 only-in-tier)"
    ) in err


def test_warn_delta_scope_missing_status_column_on_baseline(capsys):
    warn_delta_scope(True, False, {}, 0, set())
    err = capsys.readouterr().err
    assert "baseline run but threats.md Section 7 has no Status column" in err


def test_warn_delta_scope_empty_map_with_rows(capsys):
    warn_delta_scope(True, True, {}, 3, {"X-1"})
    err = capsys.readouterr().err
    assert "Section 7 has 3 rows but no readable Finding ID/Status pairs" in err


def test_warn_delta_scope_unknown_status_after_normalization(capsys):
    warn_delta_scope(True, True, {"Z-9": "RESOLVED"}, 1, {"Z-9"})
    err = capsys.readouterr().err
    assert "1 Section 7 statuses are not NEW/UPDATED/UNCHANGED after normalization" in err
    assert "Z-9='RESOLVED'" in err


def test_warn_delta_scope_never_raises_and_is_silent_when_not_baseline(capsys):
    # Never raises, even on ragged input; silent unless has_baseline.
    warn_delta_scope(False, False, {}, 0, None)
    warn_delta_scope(False, True, {"A": "NEW"}, 1, None)
    assert capsys.readouterr().err == ""


def test_apply_delta_status_stamps_badges_only_not_counts():
    # AR-3/NM-1: apply_delta_status writes per-finding delta_status for
    # badge/top_findings display only; it must play no part in
    # compute_delta_counts, which reads the map directly.
    findings = [{"id": "F-1", "threat": "x"}, {"id": "F-9", "threat": "y"}]
    status_by_id = {"F-1": "NEW"}
    apply_delta_status(findings, status_by_id)
    assert findings[0]["delta_status"] == "NEW"
    assert "delta_status" not in findings[1]


def test_parse_resolved_findings_accepts_4b_and_4c_and_skips_placeholder():
    for subdir in ("baseline_resolved_4c", "baseline_resolved_4b_legacy"):
        content = _read_fixture(subdir, "threats.md")
        resolved = parse_resolved_findings(content)
        assert [f["id"] for f in resolved] == ["F-7", "F-8"]
        assert all(f["delta_status"] == "RESOLVED" for f in resolved)


def test_parse_resolved_findings_absent_returns_empty_list():
    assert parse_resolved_findings("# Threat Model\n\nno resolved section here\n") == []


# =============================================================================
# Pins (L4): parse_markdown_table's level-aware stop rule leaves every
# pre-existing caller unaffected. For a match on a non-heading line (the
# three bare-substring callers below), the rule is byte-for-byte the old
# one. For a match on a level-2 heading (the representative "##" caller
# and the two callers that FR-K9.2 named explicitly in the retired
# scripts/generate-risk-scores-sarif.py, which F-374 (T054, #357) replaced:
# scripts/render-risk-scores.py's read-back took them over), "stop at the
# next heading of level <= max(matched_level, 2)"
# reduces to "stop at the next '##'/'#' line" — the old hardcoded rule —
# so these are unaffected by construction, proven here even across an
# intervening deeper heading. A level-1 match (a document title) is NOT
# the same reduction: RC-3 clamps it to level 2 as well, but for a
# different reason (architect finding F-1) — see
# test_pin_risk_summary_matching_document_title_stops_at_next_h2, beside
# the empty-H3-band test above.
# =============================================================================

_SEVERITY_DISTRIBUTION_SNIPPET = """\
## 1. Executive Summary

Some narrative text.

**Severity Distribution:**

| Severity | Count |
|----------|-------|
| Critical | 1 |
| High | 2 |

### Column Definitions

Prose under a deeper heading that must not be mistaken for a stop boundary.

## 2. Scored Threat Table
"""


def test_pin_severity_distribution_bold_paragraph_caller_unaffected():
    # tachi_parsers.parse_risk_scores_severity's "Severity Distribution"
    # fallback (risk-scores.md:64 renders it as bold paragraph text, never
    # a heading).
    rows = parse_markdown_table(_SEVERITY_DISTRIBUTION_SNIPPET, "Severity Distribution")
    assert [r["Severity"] for r in rows] == ["Critical", "High"]


_COVERAGE_DISTRIBUTION_SNIPPET = """\
## 1. Executive Summary

**Coverage Distribution:**

| Status | Count |
|--------|-------|
| Found | 2 |
| Partial | 1 |

### Some Subheading

Prose under a deeper heading that must not be mistaken for a stop boundary.

## 2. Coverage Matrix
"""


def test_pin_coverage_distribution_bold_paragraph_caller_unaffected():
    # tachi_parsers.parse_compensating_controls_md's "Coverage Distribution"
    # fallback (compensating-controls.md:62 renders it as bold paragraph
    # text, never a heading).
    rows = parse_markdown_table(_COVERAGE_DISTRIBUTION_SNIPPET, "Coverage Distribution")
    assert [r["Status"] for r in rows] == ["Found", "Partial"]


_RISK_SUMMARY_BARE_SNIPPET = """\
## Risk Summary

### A Deeper Note Before The Table

Prose under a deeper heading that must not be mistaken for a stop boundary.

| Risk Level | Count |
|------------|-------|
| Critical | 0 |
| High | 1 |
| Medium | 0 |
| Low | 0 |

## 7. Recommended Actions
"""


def test_pin_risk_summary_bare_substring_caller_unaffected():
    # tachi_parsers.parse_threats_severity's last-resort "Risk Summary"
    # fallback (a bare substring, no "##"/"6." prefix) — for a non-numbered
    # heading spelling. It must still find the table beyond an intervening
    # "### A Deeper Note..." heading, exactly as before this fix (a
    # level-2 match reduces to the old hardcoded rule).
    rows = parse_markdown_table(_RISK_SUMMARY_BARE_SNIPPET, "Risk Summary")
    assert [r["Risk Level"] for r in rows] == ["Critical", "High", "Medium", "Low"]


_HASH2_CALLER_SNIPPET = """\
## 7. Recommended Actions

| Finding ID | Status |
|------------|--------|
| F-1 | NEW |
| F-2 | UPDATED |

### Some Deeper Note

Prose under a deeper heading that must not be mistaken for a stop boundary.

## 8. Delta Summary
"""


def test_pin_representative_hash2_caller_unaffected_by_intervening_h3():
    # A representative existing "##" caller — data-model.md's own "## 7.
    # Recommended Actions", used by parse_threats_findings and
    # delta_status_by_id.
    rows = parse_markdown_table(_HASH2_CALLER_SNIPPET, "## 7. Recommended Actions")
    assert [r["Finding ID"] for r in rows] == ["F-1", "F-2"]


_SARIF_RISK_SCORES_SNIPPET = """\
## 2. Scored Threat Table

Findings sorted by Composite score descending.

### A Deeper Note Before The Table

Prose a future template revision might insert here, between the section
heading and its table.

| ID | Composite |
|----|-----------|
| T-1 | 8.0 |
| T-2 | 6.0 |

## 3. Dimensional Breakdown

Per-finding detail.

## 4. Governance Fields

Remediation tracking metadata.

### A Deeper Note Before The Table

More such prose.

| ID | Owner |
|----|-------|
| F-1 | alice |

## 5. Scoring Methodology
"""


# Each pin runs in both call forms: the default one, which the retired generator used and
# parse_risk_scores_findings still uses for Section 2, and keep_bold=True, which the renderer's read-back uses.
_KEEP_BOLD_FORMS = pytest.mark.parametrize("keep_bold", [False, True], ids=["default", "keep-bold"])


@_KEEP_BOLD_FORMS
def test_pin_render_risk_scores_scored_threat_table_unaffected(keep_bold):
    # scripts/render-risk-scores.py, _check_staged — the read-back of Section 2
    # that took over the retired generate-risk-scores-sarif.py's first call
    # (the fourth consumer of parse_markdown_table that FR-K9.2 named, F-374
    # T054 and ADR-050 D16). Not imported here (a hyphenated filename, and it
    # adds no logic of its own beyond this call); the shared function this fix
    # touches is exercised directly, with the exact header string that the
    # call sites use.
    rows = parse_markdown_table(_SARIF_RISK_SCORES_SNIPPET, "## 2. Scored Threat Table", keep_bold=keep_bold)
    assert [r["ID"] for r in rows] == ["T-1", "T-2"]


@_KEEP_BOLD_FORMS
def test_pin_render_risk_scores_governance_fields_unaffected(keep_bold):
    # scripts/render-risk-scores.py, _check_staged — the read-back of Section 4
    # that took over the retired generator's second call, same rationale.
    rows = parse_markdown_table(_SARIF_RISK_SCORES_SNIPPET, "## 4. Governance Fields", keep_bold=keep_bold)
    assert [r["ID"] for r in rows] == ["F-1"]


# =============================================================================
# Feature 373 K11: classify_control_status, the inherent read + join, the
# residual clamp, and band fallbacks (data-model.md §3; T020)
# =============================================================================

def test_classify_control_status_application_order():
    # Application order (data-model.md §3; spec ruling S-5): partial-prefix,
    # then the silent whole-string set, then found-with-no-negation, then
    # else-warns.
    assert classify_control_status("Partially Found") == ("partial", False)  # prefix wins
    assert classify_control_status("Partial Control") == ("partial", False)
    assert classify_control_status("No Control Found") == ("none", False)  # silent set
    assert classify_control_status("Missing") == ("none", False)
    assert classify_control_status("Not Found") == ("none", False)
    assert classify_control_status("None") == ("none", False)
    assert classify_control_status("Control Found") == ("found", False)
    assert classify_control_status("Control Found (implemented)") == ("found", False)
    assert classify_control_status("None found") == ("none", True)  # found + negation token
    assert classify_control_status("") == ("none", True)
    assert classify_control_status("Foobar") == ("none", True)  # no whole "found" token


def test_shortform_fixture_inherent_and_control_status_now_resolve():
    # Extends the K9 short-form fixture (T016) with K11's aliases: "Inherent"
    # and "Status" now resolve too, and classify_control_status replaces the
    # raw substring reads.
    content = _read_fixture("controls_bands_shortform", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    t1, t2 = data["findings"]
    assert t1["id"] == "T-1"
    assert t1["inherent"] == Decimal("8.0")
    assert t1["inherent_severity"] == "High"
    assert t1["status_class"] == "none"  # "No Control Found" -> silent
    assert t2["id"] == "T-2"
    assert t2["inherent"] == Decimal("6.5")
    assert t2["inherent_severity"] == "Medium"
    assert t2["status_class"] == "found"  # "Control Found"


def test_funnel_join_inherent_less_fills_inherent_by_id_join():
    # US-3b #6; architect finding F2: a Coverage Matrix with no Inherent
    # Score/Inherent column at all is filled by ID join to the sibling
    # risk-scores.md composites.
    content = _read_fixture("funnel_join_inherent_less", "compensating-controls.md")
    composites = _composites_from_fixture("funnel_join_inherent_less")
    assert composites == {"T-1": Decimal("8.0"), "T-2": Decimal("7.0")}

    data = parse_compensating_controls_md(content, composites_by_id=composites)
    t1, t2 = data["findings"]
    assert t1["id"] == "T-1"
    assert t1["status_class"] == "found"
    assert t1["inherent"] == Decimal("8.0")
    assert t1["residual_score"] == "7.5"
    assert t1["residual_severity"] == "High"
    assert t2["id"] == "T-2"
    assert t2["status_class"] == "partial"
    assert t2["inherent"] == Decimal("7.0")
    assert t2["residual_score"] == "6.6"
    assert t2["residual_severity"] == "Medium"


def test_funnel_join_inherent_less_without_composites_leaves_inherent_none():
    # Without a composites_by_id, the join simply can't happen — inherent
    # stays None (no crash), matching today's pre-K11 gap being closed.
    content = _read_fixture("funnel_join_inherent_less", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    assert all(f["inherent"] is None for f in data["findings"])


def test_funnel_step_bound_row_level_fields():
    # US-3b #1 fixture, at the row level (T021's funnel computation is
    # pinned in test_extract_infographic_data.py; this only proves T020's
    # parsed rows are what T021 needs).
    content = _read_fixture("funnel_step_bound", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    t1, t2 = data["findings"]
    assert t1["status_class"] == "found"
    assert t1["inherent"] == Decimal("8.0")
    assert t1["residual_score"] == "7.9"
    assert t2["status_class"] == "partial"
    assert t2["inherent"] == Decimal("8.0")
    assert t2["residual_score"] == "7.8"


def test_controls_warnings_kitchen_sink_status_classification_and_clamp(capsys):
    # The five T003 warning bullets combined (data-model.md §3, §4.5):
    # control-status variants, unparseable scores, residual above inherent,
    # and the join-miss path. Section 1 comparand / row-count-mismatch
    # warnings belong to T021 (the funnel), not this parser-level test.
    content = _read_fixture("controls_warnings_kitchen_sink", "compensating-controls.md")
    composites = _composites_from_fixture("controls_warnings_kitchen_sink")
    data = parse_compensating_controls_md(content, composites_by_id=composites)
    by_id = {f["id"]: f for f in data["findings"]}

    # by classify_control_status outcome (fixtures README's own table):
    assert by_id["W-1"]["status_class"] == "none"       # "Missing" (silent)
    assert by_id["W-2"]["status_class"] == "none"        # empty (warns)
    assert by_id["W-3"]["status_class"] == "none"        # "Foobar" (warns)
    assert by_id["W-4"]["status_class"] == "partial"      # "Partially Found"
    assert by_id["W-5"]["status_class"] == "none"        # "None found" (warns)
    assert by_id["W-6"]["status_class"] == "found"        # "Control Found"
    assert by_id["W-7"]["status_class"] == "none"        # "No Control Found" (silent)
    assert by_id["W-8"]["status_class"] == "partial"      # "Partial Control"
    assert by_id["W-9"]["status_class"] == "none"        # "No Control Found" (silent)
    assert by_id["W-10"]["status_class"] == "found"       # "Control Found"

    # W-6/W-7: unparseable residual (em dash / trailing text) defaults to
    # the (parseable) inherent score, no credit.
    assert by_id["W-6"]["inherent"] == Decimal("8.0")
    assert by_id["W-6"]["residual_score"] == "8.0"
    assert by_id["W-7"]["inherent"] == Decimal("7.2")
    assert by_id["W-7"]["residual_score"] == "7.2"

    # W-9: residual (9.5) clamped to inherent (8.0), band from the clamped
    # value.
    assert by_id["W-9"]["inherent"] == Decimal("8.0")
    assert by_id["W-9"]["residual_score"] == "8.0"
    assert by_id["W-9"]["residual_severity"] == "High"

    # W-8: unparseable inherent ("NaN") with no risk-scores.md entry to join
    # (row-count mismatch by design) — stays None, band falls back to the
    # (also blank) Inherent Severity column.
    assert by_id["W-8"]["inherent"] is None
    assert by_id["W-8"]["inherent_severity"] is None
    assert by_id["W-8"]["residual_score"] == "5.0"  # its own residual parses fine

    err = capsys.readouterr().err
    assert "3 controls rows have an unrecognized or empty status (first: W-2, W-3, W-5)" in err
    assert (
        "3 unparseable scores (first: W-6:Residual Score, W-7:Residual Score, "
        "W-8:Inherent Score)"
    ) in err
    assert "1 controls rows have a residual above the inherent score (first: W-9); clamped" in err
    assert (
        "2 controls rows have no residual score (first: W-6, W-7); "
        "defaulted to the inherent score (no credit)"
    ) in err
    assert (
        "1 controls rows have no inherent score (first: W-8); "
        "excluded from funnel volumes"
    ) in err


def test_posture_mmdc_free_residual_severity_counts():
    # K11's own row-level output on the fixture T025's stale-data gate also
    # uses (test_report_posture_contract.py); compute_risk_posture is
    # exercised on it below (T024).
    content = _read_fixture("posture_mmdc_free", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    assert data["severity"] == {
        "critical": 0, "high": 1, "medium": 1, "low": 1, "note": 0, "total": 3,
    }


# =============================================================================
# Feature 373 K13-posture: compute_risk_posture (data-model.md §5; T024)
# =============================================================================

def test_compute_risk_posture_zero_findings_is_low():
    # D-3: zero findings (an all-zero counts dict) gives low/LOW RISK.
    counts = {"critical": 0, "high": 0, "medium": 0, "low": 0, "note": 0, "total": 0}
    assert compute_risk_posture(counts) == ("low", "LOW RISK")


def test_compute_risk_posture_takes_the_highest_non_zero_band():
    assert compute_risk_posture({"critical": 1, "high": 5, "medium": 5}) == ("critical", "CRITICAL RISK")
    assert compute_risk_posture({"critical": 0, "high": 1, "medium": 5}) == ("high", "HIGH RISK")
    assert compute_risk_posture({"critical": 0, "high": 0, "medium": 1}) == ("medium", "MODERATE RISK")
    assert compute_risk_posture({"critical": 0, "high": 0, "medium": 0, "low": 9}) == ("low", "LOW RISK")


def test_compute_risk_posture_runs_on_post_clamp_counts_from_a_real_parse():
    # End-to-end: posture_mmdc_free's residual severity counts (post-clamp,
    # since K11 ships) give critical=0, high=1 -> the highest non-zero band
    # is High.
    content = _read_fixture("posture_mmdc_free", "compensating-controls.md")
    data = parse_compensating_controls_md(content)
    assert compute_risk_posture(data["severity"]) == ("high", "HIGH RISK")


# =============================================================================
# Feature 374 (W1, T018): the reference finding set (S-12, FR-E.16)
#
# parse_reference_set wraps parse_threats_findings. It reads Section 7's table form (T032 adds the
# drift forms), checks every ID against tachi_parts' allow-list, builds each finding once, and raises
# ReferenceSetError on anything it can't read, so a run ends before any agent is dispatched.
# =============================================================================

_REF_HEADER = (
    "| Finding ID | Status | Category | Pattern | Component | MAESTRO Layer | Threat | Risk Level | Mitigation |\n"
    "|---|---|---|---|---|---|---|---|---|"
)


def _ref_row(finding_id, status="NEW", component="Gateway", threat="A threat", risk="High"):
    return "| %s | %s | Spoofing | \u2014 | %s | L4 | %s | %s | A fix |" % (finding_id, status, component, threat, risk)


def _ref_md(rows, resolved=(), header=_REF_HEADER, heading="## 7. Recommended Actions"):
    """A small threats.md: Section 4c (when ``resolved`` is given) and Section 7 over ``rows``."""
    parts = ["# Report\n\n## 1. Overview\n\nText.\n"]
    if resolved:
        parts.append("## 4c. Resolved Findings\n\n| ID | Component | Threat | Last Risk Level | Resolution Reason |\n"
                     "|----|-----------|--------|-----------------|-------------------|\n" + "\n".join(
                         "| %s | Old | An old threat | High | Removed |" % fid for fid in resolved) + "\n")
    if heading is not None:
        parts.append(heading + "\n\n" + (header + "\n" + "\n".join(rows) + "\n" if header else "Nothing is listed here.\n"))
    return "\n".join(parts)


def test_markdown_table_reports_the_rows_it_drops_only_when_asked(capsys):
    content = "## 7. Recommended Actions\n\n| A | B | C |\n|---|---|---|\n| 1 | 2 | 3 |\n| short |\n| 4 | 5 | 6 |\n| also | short |\n"
    skipped = []
    rows = parse_markdown_table(content, "## 7. Recommended Actions", skipped=skipped)
    assert [row["A"] for row in rows] == ["1", "4"]
    assert skipped == [6, 8], "1-based line numbers of the rows that were dropped"
    assert capsys.readouterr().err.count("skipping malformed row") == 2
    assert parse_markdown_table(content, "## 7. Recommended Actions") == rows, "the default is as it always was"


def test_reference_set_reads_section_7_and_section_4c_in_s2_order(capsys):
    """Open findings come in S-2 order, with each ID spelled as the file spells it. Section 4c's come as resolved."""
    content = _ref_md([_ref_row("T-10", "UNCHANGED"), _ref_row("S-2", "[UPDATED]"), _ref_row("AGP-01", "NEW", "Agent"),
                       _ref_row("T-9", "NEW"), _ref_row("LLM-3", "NEW")], resolved=["R-4", "E-1"])
    reference = parse_reference_set(content, source="run/threats.md")
    assert [finding["id"] for finding in reference["open"]] == ["S-2", "T-9", "T-10", "AGP-01", "LLM-3"]
    assert [finding["id"] for finding in reference["resolved"]] == ["R-4", "E-1"]
    assert reference["duplicates"] == []
    first = reference["open"][0]
    assert (first["component"], first["threat"], first["risk_level"], first["mitigation"]) == ("Gateway", "A threat", "High", "A fix")
    assert first["delta_status"] == "UPDATED", "the Status cell is normalized, as the other readers do"
    assert reference["open"][3]["agentic_pattern"] == "none" and reference["open"][3]["component"] == "Agent"
    assert capsys.readouterr().err == "", "a readable file prints nothing"


def test_reference_set_resolved_is_empty_without_section_4c_and_accepts_the_legacy_4b_heading():
    assert parse_reference_set(_ref_md([_ref_row("S-1")]))["resolved"] == []
    legacy = _ref_md([_ref_row("S-1")]).replace("## 1. Overview", "## 4b. Resolved Findings\n\n| ID | Component | Threat | Last Risk Level | Resolution Reason |\n"
                                                 "|----|---|---|---|---|\n| T-2 | Old | Old | Low | Gone |\n\n## 1. Overview")
    assert [finding["id"] for finding in parse_reference_set(legacy)["resolved"]] == ["T-2"]


def test_reference_set_reads_the_older_six_column_table_and_a_table_with_no_status_column():
    content = _ref_md(["| S-1 | Gateway | A threat | High | A fix |", "| T-1 | Gateway | Another | Low | Another fix |"],
                      header="| Finding ID | Component | Threat | Risk Level | Mitigation |\n|---|---|---|---|---|")
    reference = parse_reference_set(content)
    assert [finding["id"] for finding in reference["open"]] == ["S-1", "T-1"]
    assert all("delta_status" not in finding for finding in reference["open"]), "no Status column, no delta_status"


def test_reference_set_drops_placeholder_rows_and_keeps_the_rest():
    content = _ref_md([_ref_row("S-1"), _ref_row("\u2014"), _ref_row(""), _ref_row("T-1")])
    assert [finding["id"] for finding in parse_reference_set(content)["open"]] == ["S-1", "T-1"]


@pytest.mark.parametrize("problem,content", [
    ("is missing", _ref_md([], heading=None)),
    ("holds no table rows", _ref_md([], header=None)),
    ("holds no table rows", _ref_md([])),
    ("has no 'Finding ID' column", _ref_md(["| S-1 | NEW | x | y | z |"], header="| ID | Status | Component | Threat | Mitigation |\n|---|---|---|---|---|")),
    ("lists no findings", _ref_md([_ref_row("\u2014"), _ref_row("-")])),
    ("which is not a finding ID", _ref_md([_ref_row("S-1"), _ref_row("X-9")])),
    ("which is not a finding ID", _ref_md([_ref_row("S-1a")])),
    ("which is not a finding ID", _ref_md([_ref_row("S-\u0661")])),
    ("which is not a finding ID", _ref_md([_ref_row("S-1234567")])),
    ("has a malformed row", _ref_md([_ref_row("S-1"), "| T-1 | NEW | too few cells |"])),
], ids=["no-section", "no-table", "header-only", "no-id-column", "only-placeholders", "unknown-prefix",
        "trailing-letter", "unicode-digit", "seven-digits", "short-row"])
def test_reference_set_raises_on_anything_it_cannot_read(problem, content):
    """S-12(c): the run ends before dispatch. An empty extraction is an error, never a pass (KB 22)."""
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(content, source="run/threats.md")
    error = raised.value
    assert problem in error.reason
    assert error.reason.startswith("run/threats.md: Section 7 (Recommended Actions) ")
    assert "'Finding ID' column" in error.expected and error.remedy
    assert str(error) == "%s. Expected %s. Remedy: %s" % (error.reason, error.expected, error.remedy)


def test_reference_set_raises_on_a_resolved_id_that_is_not_a_finding_id():
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(_ref_md([_ref_row("S-1")], resolved=["T-2", "bogus"]))
    assert "Section 4c (Resolved Findings)" in raised.value.reason and "'bogus'" in raised.value.reason


def test_reference_set_error_never_echoes_a_long_id():
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(_ref_md([_ref_row("S-" + "9" * 500)]))
    assert len(raised.value.reason) < 300


def test_reference_set_holds_each_finding_once_the_first_row_wins_and_the_repeats_are_reported():
    """D-4. Two spellings of one canonical ID are one finding. An open finding beats a resolved one."""
    content = _ref_md([_ref_row("AGP-01", threat="first"), _ref_row("T-1"), _ref_row("AGP-1", threat="second"),
                       _ref_row("T-1", threat="third")], resolved=["T-1", "R-1", "R-01"])
    reference = parse_reference_set(content)
    assert [(finding["id"], finding["threat"]) for finding in reference["open"]] == [("T-1", "A threat"), ("AGP-01", "first")]
    assert [finding["id"] for finding in reference["resolved"]] == ["R-1"]
    assert reference["duplicates"] == ["T-1", "R-1", "AGP-1"], "each repeated canonical ID once, in S-2 order"


def test_reference_set_agrees_with_the_wrapped_parser_on_a_shipped_sample():
    content = (REPO_ROOT / "examples" / "agentic-app" / "sample-report" / "threats.md").read_text(encoding="utf-8")
    reference = parse_reference_set(content, source="sample")
    wrapped = [finding for finding in parse_threats_findings(content) if not is_placeholder_id(finding["id"])]
    assert len(reference["open"]) == len(wrapped) > 20
    assert {finding["id"] for finding in reference["open"]} == {finding["id"] for finding in wrapped}
    assert sorted(reference["open"], key=lambda finding: finding["id"]) == sorted(wrapped, key=lambda finding: finding["id"])
    assert reference["duplicates"] == []


def test_reference_set_uses_the_first_row_of_a_shipped_sample_that_lists_one_finding_twice():
    """``maestro-reference``'s Section 7 lists I-17 twice. A shipped example must keep working (NFR-1), so the wrapper
    reports the repeat instead of refusing the file."""
    content = (REPO_ROOT / "examples" / "maestro-reference" / "threats.md").read_text(encoding="utf-8")
    reference = parse_reference_set(content, source="maestro-reference")
    assert reference["duplicates"] == ["I-17"]
    ids = [finding["id"] for finding in reference["open"]]
    assert ids.count("I-17") == 1 and len(ids) == len(set(ids))
    kept = next(finding for finding in reference["open"] if finding["id"] == "I-17")
    assert "detailed error messages" in kept["threat"], "the first of the two rows"


def test_the_wrapped_parser_keeps_its_empty_list_and_warning_for_the_extractors(capsys):
    """S-12: ``parse_threats_findings`` is unchanged, because the extractors rely on ``[]`` with a warning."""
    assert parse_threats_findings("# no section seven here\n") == []
    assert "could not find Recommended Actions table" in capsys.readouterr().err


# =============================================================================
# Feature 374 (W2, T033): the shared reference decoder (ADR-050 D3)
#
# decode_references reverses exactly the references that tachi_parts escapes (ESCAPE_REFERENCES), in one pass. A
# reader runs it once on each value, after the row is split on raw "|": parse_markdown_table and every other
# reader of rendered text, the extractors' own table readers included. GFM's "\|" is not decoded, so today's
# examples parse as they always did (NFR-1).
# =============================================================================

# The closed set as D3 lists it, written out here so that a change to tachi_parts.ESCAPE_REFERENCES fails this file.
_CLOSED_REFERENCES = {
    "&amp;": "&", "&lt;": "<", "&gt;": ">", "&#124;": "|", "&#96;": "`", "&#123;": "{", "&#10;": "\n", "&#35;": "#",
    "&#126;": "~"}
_ESCAPERS = {
    "cell": lambda text: tachi_parts.escape_cell(text),
    "cell-keeping-slots": lambda text: tachi_parts.escape_cell(text, keep_slots=True),
    "prose": lambda text: tachi_parts.escape_prose(text),
    "prose-keeping-slots": lambda text: tachi_parts.escape_prose(text, keep_slots=True),
}
_ROUND_TRIP_TEXTS = [
    "", "plain words", "a & b", "a | b || c", "if a < b && b > c", "`code` {{7*7}} {{{x}}", "two\nlines\n# not a heading",
    "# heading first\n  # indented\n\t# tabbed\n| row", "{{score:cvss_base}}", "{{{score:cvss_base}}", "{{score:", "}}{{",
    "a literal &lt; here", "tail &amp;lt; tail", "&#124; &#10; &#35; &#96; &#123; spelled out", "&amp;", "\n", "&", "<<>>",
    "```", "||", "{{", "{", "#", "x {{name:component}} y {{score:cvss_base}}",
    # P0-1: a prose line that starts with `~` is written `&#126;`; a `~` anywhere else, and a literal reference, are not
    "~~~", " ~~~", "\t~~~\nx", "first\n~~~\n  ~~~ tail", "~", "a ~ b", "x~~~", "~~~\n# h\n| row\n~~~",
    "&#126; and &amp;#126; spelled out",
]


def _generated_texts(count=400):
    """Texts built from the characters the escapers care about, with literal references among them. Seeded."""
    rng = random.Random(374)
    tokens = ["a", "b", "x", " ", "\t", "\n", "&", "<", ">", "|", "`", "{", "{{", "}", "}}", ":", "#", ";", "amp", "lt",
              "#124", "#10", "&amp;", "&lt;", "&#124;", "&#35;", "{{score:cvss_base}}", "{{name:component}}"]
    return ["".join(rng.choice(tokens) for _ in range(rng.randint(1, 12))) for _ in range(count)]


def test_the_decoder_reads_the_closed_set_that_tachi_parts_escapes():
    assert tachi_parts.ESCAPE_REFERENCES == _CLOSED_REFERENCES
    for reference, char in _CLOSED_REFERENCES.items():
        assert decode_references(reference) == char
        assert decode_references("a%sb%sc" % (reference, reference)) == "a%sb%sc" % (char, char)
    assert decode_references("&lt;b&gt;x&lt;/b&gt; &amp;&amp;") == "<b>x</b> &&"
    assert decode_references("") == ""


def test_the_decoder_reads_the_tilde_reference_through_the_same_closed_table():
    """P0-1: ``&#126;`` is the ninth reference. The decoder takes it from ``tachi_parts``, so it has no table of its own."""
    assert len(tachi_parts.ESCAPE_REFERENCES) == 9 and tachi_parts.ESCAPE_REFERENCES["&#126;"] == "~"
    assert decode_references("&#126;") == "~"
    assert decode_references("&#126;~~") == "~~~"
    assert decode_references("&#126;&#126;&#126;") == "~~~"
    assert decode_references("approx &#126;5 users, &#126; and &amp; &#124;") == "approx ~5 users, ~ and & |"
    assert decode_references("first\n  &#126;~~ fence\nlast") == "first\n  ~~~ fence\nlast"


def test_the_references_the_escapers_write_are_exactly_the_ones_the_decoder_reads():
    """No more and no fewer: between them, escape_cell and escape_prose write each reference of the set, and no other."""
    probe = "&<>|`{{\n# x\n~ y"
    written = set()
    for escape in (tachi_parts.escape_cell, tachi_parts.escape_prose):
        written.update(re.findall(r"&[#A-Za-z0-9]+;", escape(probe)))
    assert written == set(_CLOSED_REFERENCES)


@pytest.mark.parametrize("text,expected", [
    ("&amp;lt;", "&lt;"), ("&amp;amp;", "&amp;"), ("&amp;#124;", "&#124;"), ("&amp;#10;", "&#10;"),
    ("&amp;gt;&amp;lt;", "&gt;&lt;"), ("&#38;lt;", "&#38;lt;"), ("&&lt;", "&<"), ("&amp;&lt;", "&<"),
    ("&amp;#126;", "&#126;"), ("&amp;&#126;", "&~"), ("&#126;&amp;#126;", "~&#126;"),
])
def test_the_decoder_is_one_pass_and_never_scans_replaced_text(text, expected):
    assert decode_references(text) == expected


@pytest.mark.parametrize("text", [
    "&AMP;", "&Lt;", "&GT;", "&quot;", "&apos;", "&nbsp;", "&copy;", "&#x7c;", "&#X7C;", "&#0124;", "&#124", "&#12;", "&#1;",
    "&#38;", "&#60;", "&#62;", "&#x26;", "&#036;", "&#35", "&#x23;", "&#9;", "&amp", "&lt", "& amp;", "&;", "&#;", "&",
    ";", "#", "\\|", "a \\| b",
    "&#126", "&#x7e;", "&#X7E;", "&#0126;", "&#1260;", "&#127;", "&tilde;", "&Tilde;", "~", "~~~", "a ~ b",
])
def test_the_decoder_leaves_every_other_text_as_written(text):
    assert decode_references(text) == text


@pytest.mark.parametrize("name", sorted(_ESCAPERS))
def test_decoding_what_tachi_parts_escapes_gives_the_text_back(name):
    """The round trip: escape, then decode, is the identity. So escaping never compounds across two runs either."""
    escape = _ESCAPERS[name]
    for text in _ROUND_TRIP_TEXTS + _generated_texts():
        escaped = escape(text)
        assert decode_references(escaped) == text, repr(text)
        assert escape(decode_references(escaped)) == escaped, "a carried value is written the same bytes again: %r" % text
        for ampersand in re.finditer("&", escaped):
            assert escaped.startswith(tuple(_CLOSED_REFERENCES), ampersand.start()), \
                "every & the escapers write starts one reference of the set: %r" % text


def test_a_second_decode_corrupts_a_literal_reference():
    """ADR-050 D16: the round trip includes a literal ``&lt;`` in agent text, so a double decode fails it."""
    text = "compare a &lt; b before the &amp; step"
    escaped = tachi_parts.escape_cell(text)
    assert escaped == "compare a &amp;lt; b before the &amp;amp; step"
    once = decode_references(escaped)
    assert once == text
    assert decode_references(once) == "compare a < b before the & step" != text


def test_resolved_slot_values_decode_to_the_values():
    """``resolve_narrative`` escapes the value it fills in. Reading it back gives the value, and a slot-like value stays text."""
    values = {("name", "component"): "Gate & <Way> | “edge”", ("score", "cvss_base"): "9.1"}
    resolved = tachi_parts.resolve_narrative("Reaches {{name:component}} at {{score:cvss_base}} now", "risk-score",
                                             lambda kind, argument: values.get((kind, argument)))
    assert "&amp;" in resolved and "&lt;Way&gt;" in resolved and "&#124;" in resolved
    assert decode_references(resolved) == "Reaches Gate & <Way> | “edge” at 9.1 now"


# ---- the table readers ---------------------------------------------------------------------------------------

_TABLE_VALUES = [
    "plain words", "a | b || c", "if a < b && b > c", "two\nlines\nof text", "`code` and {{7*7}} and {{{x}}",
    "already &lt;escaped&gt; &amp; &#124; &#10; text", "tail &amp;lt; tail", "# looks like a heading", "&", "{{score:cvss_base}}",
    "&#35;", "~~~ in a cell", "&#126;",
]


def test_a_table_read_back_gives_each_cell_as_it_was_written():
    rows = [("S-%d" % (index + 1), value, "fix: " + value) for index, value in enumerate(_TABLE_VALUES)]
    content = "## 7. Recommended Actions\n\n| ID | Threat | Mitigation |\n|----|--------|------------|\n" + "\n".join(
        "| %s | %s | %s |" % (finding_id, tachi_parts.escape_cell(threat), tachi_parts.escape_cell(mitigation))
        for finding_id, threat, mitigation in rows) + "\n"
    parsed = parse_markdown_table(content, "## 7. Recommended Actions")
    assert [(row["ID"], row["Threat"], row["Mitigation"]) for row in parsed] == rows
    assert parse_markdown_table(content, "## 7. Recommended Actions") == parsed, "reading twice is reading once"


def test_a_reference_never_splits_a_row_and_decoding_never_changes_its_cell_count(capsys):
    content = "## 7. X\n\n| ID | Threat | Mitigation |\n|---|---|---|\n| S-1 | a &#124; b &#124;&#124; c | &#124; |\n"
    skipped = []
    rows = parse_markdown_table(content, "## 7. X", skipped=skipped)
    assert rows == [{"ID": "S-1", "Threat": "a | b || c", "Mitigation": "|"}]
    assert skipped == [] and capsys.readouterr().err == ""


def test_a_header_cell_is_a_cell_and_is_decoded_too():
    content = "## 7. X\n\n| ID | Threat &amp; Impact |\n|---|---|\n| S-1 | text |\n"
    assert parse_markdown_table(content, "## 7. X") == [{"ID": "S-1", "Threat & Impact": "text"}]


def test_gfm_escaped_pipe_is_not_decoded_the_row_splits_there_as_it_always_has():
    content = "## 7. X\n\n| ID | Threat | Mitigation |\n|---|---|---|\n| S-1 | not {{ a\\|safe }} | fix |\n"
    assert parse_markdown_table(content, "## 7. X") == [{"ID": "S-1", "Threat": "not {{ a\\", "Mitigation": "safe }}"}]


@pytest.mark.parametrize("relative", ["agentic-app/sample-report/threats.md", "agentic-app/threats.md"])
def test_the_shipped_rows_that_hold_a_gfm_pipe_parse_as_they_always_did(relative):
    """NFR-1, ADR-050 D3: LLM-5's Mitigation holds ``{{ value\\|safe }}`` (sample-report/threats.md:315, threats.md:230).

    The row has 12 raw cells for 11 columns. Its Mitigation ends at the backslash, the 12th cell is dropped, and no
    cell is changed by the decoder."""
    content = (REPO_ROOT / "examples" / relative).read_text(encoding="utf-8")
    lines = content.split("\n")
    at = [index for index, line in enumerate(lines) if "{{ value\\|safe }}" in line]
    assert len(at) == 1 and lines[at[0]].startswith("| LLM-5 |")
    heading = max(index for index in range(at[0]) if lines[index].startswith("#"))
    row = next(row for row in parse_markdown_table(content, start_line=heading) if row["ID"] == "LLM-5")
    raw = [strip_bold(cell.strip()) for cell in lines[at[0]].split("|")[1:-1]]
    assert len(raw) == 12 and raw[10].endswith("not `{{ value\\") and raw[11].startswith("safe }}`)")
    assert list(row.values()) == raw[:11]


def test_find_table_with_column_decodes_its_cells_and_skips_the_table_without_the_column():
    content = ("## 6. Risk Summary\n\n| Calibration | Note |\n|---|---|\n| a | b |\n\n"
               "| Risk Level | Count | Note |\n|---|---|---|\n| Critical | 2 | x &lt; y |\n| High | 1 | a &#124; b |\n")
    assert _find_table_with_column(content, "## 6. Risk Summary", "Risk Level") == [
        {"Risk Level": "Critical", "Count": "2", "Note": "x < y"}, {"Risk Level": "High", "Count": "1", "Note": "a | b"}]


# ---- the other readers of rendered text ----------------------------------------------------------------------

_CONTROLS_WITH_REFERENCES = """\
## 2. Coverage Matrix

### High Residual Severity

| Threat ID | CF | Component | Threat | Inherent | Inherent Severity | Status | Residual | Residual Sev. |
|-----------|-----|-----------|--------|----------|--------------------|--------|----------|---------------|
| T-1 | — | API &amp; Gateway | Input &lt;script&gt; reaches a &#96;sink&#96; &#124; unsanitized | 8.0 | High | No Control Found | 8.0 | High |

## 3. Control Details

### Input Validation

#### CTRL-1 — Allow-list validation

**Category**: Input Validation | **Status**: Found | **Effectiveness**: Medium

**Detected in**: `src/a&amp;b&#96;c.py:12`

**Threats Mitigated by This Control**:

| Threat ID | Component | Threat | Inherent Score | Reduction Factor | Residual Score |
|-----------|-----------|--------|----------------|------------------|----------------|
| T-1 | Gate &amp; Way | A threat | 8.0 | 0.5 | 4.0 |
| T-9 | Other | Another threat | 6.0 | 0.5 | 3.0 |

---

## 4. Recommendations

#### 1. T-1 — API &amp; Gateway (Composite: 8.0, High)

**What to Implement**: Check against an &lt;allow-list&gt; and escape the &#124; character.
A second line keeps &amp;lt; as it was written.

**Where to Implement**: `src/a.py`
"""


def test_the_controls_reader_decodes_the_text_it_takes_from_every_section():
    data = parse_compensating_controls_md(_CONTROLS_WITH_REFERENCES)
    (finding,) = data["findings"]
    assert finding["component"] == "API & Gateway"
    assert finding["threat"] == "Input <script> reaches a `sink` | unsanitized"
    assert finding["recommendation"] == ("Check against an <allow-list> and escape the | character. "
                                         "A second line keeps &lt; as it was written.")
    assert data["controls"] == [{"component": "Gate & Way", "category": "Input Validation", "status": "Found",
                                 "evidence": "src/a&b`c.py:12", "effectiveness": "Medium"}]


_CHAINS_WITH_REFERENCES = """\
# Attack Chains

### CHAIN-001: Prompt &lt;injection&gt; to data theft

**Layers**: L2 → L3
**Max Severity**: High
**Surfaced**: Yes

#### Member Findings

| Finding ID | MAESTRO Layer | Role | Component | Category | Severity |
|------------|---------------|------|-----------|----------|----------|
| S-1 | L2 | Entry | Web &amp; API | Spoofing | High |

#### Attack Progression

The attacker sends a &lt;payload&gt; and then &amp;lt; stays as written.
It continues &#124; here.

#### Chain-Breaking Controls

**Target**: S-1 (L2)
**Rationale**: Stops the &lt;entry&gt; step.
**Recommendation**: Add an allow-list &#124; filter.
"""


def test_the_chain_reader_decodes_its_prose_and_its_member_table():
    (chain,) = parse_attack_chains(_CHAINS_WITH_REFERENCES)
    assert chain["title"] == "Prompt <injection> to data theft"
    assert chain["findings"][0]["component"] == "Web & API"
    assert chain["narrative"] == "The attacker sends a <payload> and then &lt; stays as written. It continues | here."
    assert chain["chain_breaking_controls"] == [{
        "target_finding_id": "S-1", "target_layer": "L2", "rationale": "Stops the <entry> step.",
        "recommendation": "Add an allow-list | filter."}]


_AGENT_TABLE_WITH_REFERENCES = """\
### 3.1 Spoofing (S)

| ID | Status | Component | MAESTRO Layer | Risk Level | Threat |
|----|--------|-----------|---------------|------------|--------|
| S-1 | NEW | API &amp; Gateway | L2 — Data Operations | High | Token &lt;replay&gt; &#124; theft |
| S-2 | NEW | Web | L2 — Data Operations | Low | Not {{ a\\|safe }} |
"""


def test_the_report_extractors_maestro_reader_decodes_its_cells_and_keeps_a_gfm_pipe(extract_report_data):
    result = extract_report_data.parse_maestro_data(_AGENT_TABLE_WITH_REFERENCES)
    (layer,) = result["maestro_findings_by_layer"]
    assert layer["findings"] == [
        {"id": "S-1", "component": "API & Gateway", "severity": "High", "threat": "Token <replay> | theft"},
        {"id": "S-2", "component": "Web", "severity": "Low", "threat": "Not {{ a\\"}]


def test_the_infographic_extractors_readers_decode_their_cells(extract_infographic_data):
    findings = extract_infographic_data.parse_per_finding_maestro(_AGENT_TABLE_WITH_REFERENCES)
    assert [(f["id"], f["component"], f["threat"], f["risk_level"]) for f in findings] == [
        ("S-1", "API & Gateway", "Token <replay> | theft", "High"), ("S-2", "Web", "Not {{ a\\", "Low")]
    deduplicated = extract_infographic_data.deduplicate_findings(
        _AGENT_TABLE_WITH_REFERENCES + "\n## 4a. Correlation Groups\n\n| Group | Findings | Description |\n|---|---|---|\n"
        "| CG-1 | S-1, T-2 | An &amp; B |\n")
    assert deduplicated["unique_ids"] == {"S-1", "S-2", "T-2"} and deduplicated["has_correlations"] is True


def test_the_report_extractors_attack_tree_reader_decodes_the_metadata_table(extract_report_data, tmp_path):
    tree = tmp_path / "AG-1-tree.md"
    tree.write_text("# Attack Tree: AG-1 -- A title\n\n| Field | Value |\n|-------|-------|\n| Finding ID | AG-1 |\n"
                    "| Component | Web &amp; API |\n| Risk Level | High |\n| Threat | Prompt &lt;injection&gt; &#124; theft |\n\n"
                    "```mermaid\ngraph TD\n  A[\"Root\"]\n```\n", encoding="utf-8")
    entry = extract_report_data._parse_attack_tree_file(tree, {})
    assert (entry["id"], entry["component"], entry["title"], entry["severity"]) == (
        "AG-1", "Web & API", "Prompt <injection> | theft", "High")
    heading_only = tmp_path / "AG-2-tree.md"
    heading_only.write_text("# Attack Tree: AG-2 -- Prompt &lt;injection&gt;\n\n```mermaid\ngraph TD\n  A[\"Root\"]\n```\n",
                            encoding="utf-8")
    assert extract_report_data._parse_attack_tree_file(heading_only, {})["title"] == "Prompt <injection>"


def test_the_report_narrative_is_decoded_before_its_cut_so_the_cut_never_splits_a_reference(extract_report_data):
    short = "## 1. Executive Summary\n\nExposed to &lt;script&gt; &amp; more.\n\n### Remediation Timeline\n\n- **Now** (2 High findings)\n"
    result = extract_report_data.parse_threat_report_md(short)
    assert result["executive_narrative"] == "Exposed to <script> & more."
    assert result["remediation_timeline"] == [{"timeline": "Now", "count": 2, "severity": "High"}]
    long = "## 1. Executive Summary\n\n" + "x" * 1993 + "&amp;" * 4 + "\n"
    narrative = extract_report_data.parse_threat_report_md(long)["executive_narrative"]
    assert narrative == "x" * 1993 + "&" * 4, "2,013 characters written, 1,997 read: one decode, then the cut at 2,000"


# ---- every reader decodes -------------------------------------------------------------------------------------

_BINARY_EXAMPLE_SUFFIXES = {".png", ".jpg", ".jpeg", ".pdf", ".baseline"}


def test_no_shipped_example_holds_a_reference_the_decoder_would_change():
    """ADR-050 D3: every shipped example parses as before, because none holds one of the references. Reads files only."""
    scanned, holding = [], []
    for path in sorted((REPO_ROOT / "examples").rglob("*")):
        if not path.is_file() or path.suffix.lower() in _BINARY_EXAMPLE_SUFFIXES:
            continue
        text = path.read_bytes().decode("utf-8")  # strict: a text example that isn't UTF-8 is a failure, not a skip
        scanned.append(path.relative_to(REPO_ROOT).as_posix())
        if decode_references(text) != text:
            for match in re.finditer("|".join(re.escape(reference) for reference in _CLOSED_REFERENCES), text):
                holding.append("%s:%d %s" % (scanned[-1], text.count("\n", 0, match.start()) + 1, match.group(0)))
    assert "examples/agentic-app/threats.md" in scanned and "examples/agentic-app/sample-report/threats.md" in scanned
    assert len(scanned) > 100, "the scan found the examples' text files"
    assert holding == []


def test_the_extractors_take_the_decoder_from_tachi_parsers_and_carry_no_copy(extract_report_data, extract_infographic_data):
    """One decoder. Not an identity check on the function: other modules load their own copy of ``tachi_parsers``
    under the same name, so in a mixed session the extractors can hold that copy's function."""
    for extractor in (extract_report_data, extract_infographic_data):
        assert extractor.decode_references.__module__ == "tachi_parsers"
        assert extractor.decode_references("&lt;&#124;&gt;") == "<|>"


def _is_a_split_on_a_raw_pipe(node):
    return (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "split"
            and len(node.args) == 1 and isinstance(node.args[0], ast.Constant) and node.args[0].value == "|")


def _raw_pipe_splits(source):
    """``(splits, undecoded)``: the line of every ``.split("|")`` in ``source``, and those whose comprehension doesn't
    wrap its cells in ``decode_references``."""
    tree = ast.parse(source)
    decoded = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.ListComp, ast.SetComp, ast.GeneratorExp)) and any(
                isinstance(inner, ast.Call) and getattr(inner.func, "id", None) == "decode_references"
                for inner in ast.walk(node.elt)):
            decoded.update(id(inner) for generator in node.generators for inner in ast.walk(generator.iter))
    splits = [node for node in ast.walk(tree) if _is_a_split_on_a_raw_pipe(node)]
    return [node.lineno for node in splits], [node.lineno for node in splits if id(node) not in decoded]


@pytest.mark.parametrize("module,at_least", [("tachi_parsers.py", 5), ("extract-report-data.py", 3), ("extract-infographic-data.py", 4)])
def test_every_table_reader_decodes_its_cells_after_the_split_on_a_raw_pipe(module, at_least):
    """D3: the decoder runs in every reader of rendered text. A reader that splits a row on ``|`` must decode each cell."""
    splits, undecoded = _raw_pipe_splits((REPO_ROOT / "scripts" / module).read_text(encoding="utf-8"))
    assert len(splits) >= at_least, "the guard still sees this module's table readers"
    assert undecoded == [], "%s splits a row on a raw | without decode_references (lines %s)" % (module, undecoded)


def test_the_guard_flags_a_row_split_that_is_not_decoded():
    """The guard above is not vacuous: it passes a decoded comprehension and flags every other way to split a row."""
    assert _raw_pipe_splits('cells = [decode_references(c.strip()) for c in line.split("|")[1:-1]]') == ([1], [])
    assert _raw_pipe_splits('cells = [c.strip() for c in line.split("|")[1:-1]]') == ([1], [1])
    assert _raw_pipe_splits('cells = line.split("|")') == ([1], [1])
    assert _raw_pipe_splits('cells = [decode_references(c) for c in other]\nparts = line.split(",")') == ([], [])


# =============================================================================
# Feature 374 (W2, T048): the Section 4a reader, parse_correlation_groups (ADR-050 D8)
#
# One authority for D8's four rules: order, the claim, the primary and the two-member minimum. The scorer's routing
# and both renderers' SARIF correlation use its result, and sarif_common.correlation_assignments re-applies the same
# rules to the groups it is given, so one test runs the same edge cases through both.
# =============================================================================

_GROUP_HEADER = "| Group | Findings | Component | Threat Summary | Risk Level |\n|---|---|---|---|---|"


def _group_row(group, findings):
    return "| %s | %s | Gateway | Tampering: a summary | High |" % (group, findings)


def _section_4a(rows, heading="## 4a. Correlated Findings", prose="Correlation rules applied: CR-1.", header=_GROUP_HEADER):
    """A small threats.md around Section 4a. The tables before and after it must never be read as groups."""
    return "\n".join([
        "# Report", "", "## 3. Findings", "", "| Group | Findings |", "|---|---|", "| CG-90 | S-90, T-90 |", "",
        heading, "", prose, "", header] + list(rows) + [
        "", "## 5. Risk Summary", "", "| Group | Findings |", "|---|---|", "| CG-91 | S-91, T-91 |", ""])


def _group(group_id, members):
    return {"group_id": group_id, "primary": members[0], "members": members}


def test_groups_keep_section_4as_order_and_members_their_listed_order_with_the_primary_first():
    content = _section_4a([_group_row("CG-2", "T-2, LLM-4"), _group_row("CG-1", "E-2, R-3, AG-1"), _group_row("CG-3", "I-1, S-5")])
    assert parse_correlation_groups(content) == {
        "groups": [_group("CG-2", ["T-2", "LLM-4"]), _group("CG-1", ["E-2", "R-3", "AG-1"]), _group("CG-3", ["I-1", "S-5"])],
        "errors": [], "repeated": []}, "file order, not number order; listed order, not S-2 order"


def test_members_are_canonical_and_the_group_id_is_kept_as_written():
    content = _section_4a([_group_row("CG-01", "AGP-01, T-2"), _group_row("CG-2", "**LLM-3**, I-04")])
    assert parse_correlation_groups(content)["groups"] == [_group("CG-01", ["AGP-1", "T-2"]), _group("CG-2", ["LLM-3", "I-4"])]


def test_members_are_filtered_to_the_member_set_and_the_first_one_left_is_the_primary():
    content = _section_4a([_group_row("CG-1", "S-1, T-2, I-3"), _group_row("CG-2", "E-4, D-5"), _group_row("CG-3", "R-6, AG-7, LLM-8")])
    groups = parse_correlation_groups(content, ["T-2", "I-3", "E-4", "R-6", "LLM-8", "S-99"])["groups"]
    assert groups == [_group("CG-1", ["T-2", "I-3"]), _group("CG-3", ["R-6", "LLM-8"])], \
        "S-1 is not a member, so T-2 is the primary; CG-2 keeps only E-4 and is omitted"
    assert parse_correlation_groups(content, [])["groups"] == [], "an empty member set leaves no group, unlike None"
    assert len(parse_correlation_groups(content, None)["groups"]) == 3 and len(parse_correlation_groups(content)["groups"]) == 3
    assert parse_correlation_groups(content, ["AGP-01"])["groups"] == [], "a member set takes any spelling of an ID"
    assert parse_correlation_groups(_section_4a([_group_row("CG-1", "AGP-1, S-1")]), ["AGP-01", "S-01"])["groups"] == [
        _group("CG-1", ["AGP-1", "S-1"])]
    with pytest.raises(ValueError):
        parse_correlation_groups(content, ["S-1", "not an ID"])


def test_a_group_of_fewer_than_two_emits_nothing_and_it_is_not_an_error():
    result = parse_correlation_groups(_section_4a([_group_row("CG-1", "S-1"), _group_row("CG-2", "T-2, T-2")]))
    assert result == {"groups": [], "errors": [], "repeated": []}, "a group's own repeat of an ID is no second group"


def test_a_member_listed_in_two_groups_stays_in_the_first():
    """The shipped maestro-reference shape: AG-7 is in CG-1 and CG-2, so CG-2 is left with E-7 alone and falls away."""
    content = _section_4a([_group_row("CG-1", "T-7, AG-7"), _group_row("CG-2", "E-7, AG-7"), _group_row("CG-3", "I-7, LLM-1, AG-7")])
    assert parse_correlation_groups(content)["groups"] == [_group("CG-1", ["T-7", "AG-7"]), _group("CG-3", ["I-7", "LLM-1"])]


def test_a_first_group_that_falls_away_still_claims_its_ids():
    """D8's literal reading, ruled at W1: a later group never takes the ID over, and the ID stays uncorrelated."""
    alone = _section_4a([_group_row("CG-1", "S-1"), _group_row("CG-2", "S-1, T-2")])
    assert parse_correlation_groups(alone)["groups"] == [], "CG-1 has one member and omits itself, but S-1 is claimed"
    filtered = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "S-1, I-3, E-4")])
    assert parse_correlation_groups(filtered, ["S-1", "I-3", "E-4"])["groups"] == [_group("CG-2", ["I-3", "E-4"])], \
        "T-2 is not a member, so CG-1 falls away; it still claims S-1"
    chain = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "T-2, I-3"), _group_row("CG-3", "I-3, E-4, D-5")])
    assert parse_correlation_groups(chain)["groups"] == [_group("CG-1", ["S-1", "T-2"]), _group("CG-3", ["E-4", "D-5"])], \
        "CG-2 falls away, and still claims I-3"


def test_an_id_listed_twice_in_one_group_counts_once_even_under_two_spellings():
    content = _section_4a([_group_row("CG-1", "AGP-01, AGP-1, S-1, S-1")])
    assert parse_correlation_groups(content)["groups"] == [_group("CG-1", ["AGP-1", "S-1"])]
    assert parse_correlation_groups(content)["repeated"] == [], "a group's own repeat of an ID is no second group, so nothing is reported"


# ---- never silent (PM W4 ruling R-F): an ID that two groups list is reported, and the groups are what they were ------------------------

def _repeat(finding_id, claimed_by, also_in, falls_away, reason):
    return {"id": finding_id, "claimed_by": claimed_by, "also_in": also_in, "falls_away": falls_away, "reason": reason}


def test_an_id_listed_in_two_groups_is_reported_with_the_group_that_claims_it_and_each_group_it_leaves():
    """The shipped maestro-reference shape, with a third group: AG-7 is in CG-1, CG-2 and CG-3. CG-1 claims it. CG-2 is left with E-7 alone and falls
    away, and CG-3 keeps two findings. The groups are the ones that D8's rules always gave."""
    content = _section_4a([_group_row("CG-1", "T-7, AG-7"), _group_row("CG-2", "E-7, AG-7"), _group_row("CG-3", "I-7, LLM-1, AG-7")])
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-1", ["T-7", "AG-7"]), _group("CG-3", ["I-7", "LLM-1"])], "the first-group rule is unchanged"
    assert result["repeated"] == [_repeat("AG-7", "CG-1", ["CG-2", "CG-3"], ["CG-2"],
                                          "AG-7 is listed in CG-1, CG-2 and CG-3. CG-1 claims it, and CG-2 and CG-3 do not. "
                                          "CG-2 is left with fewer than two findings and emits no correlation.")]
    assert result["errors"] == []


def test_two_groups_give_the_short_form_and_a_group_that_keeps_two_findings_does_not_fall_away():
    content = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "T-2, I-3, E-4")])
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"]), _group("CG-2", ["I-3", "E-4"])]
    assert result["repeated"] == [_repeat("T-2", "CG-1", ["CG-2"], [], "T-2 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not.")]


def test_each_repeated_id_has_one_entry_in_s_2_order_under_its_canonical_spelling():
    content = _section_4a([_group_row("CG-1", "AGP-01, I-3, S-1"), _group_row("CG-2", "S-1, E-4, I-03"), _group_row("CG-3", "AGP-1, E-4, T-9")])
    result = parse_correlation_groups(content)
    assert [(entry["id"], entry["claimed_by"], entry["also_in"]) for entry in result["repeated"]] == [
        ("S-1", "CG-1", ["CG-2"]), ("I-3", "CG-1", ["CG-2"]), ("E-4", "CG-2", ["CG-3"]), ("AGP-1", "CG-1", ["CG-3"])], "S-2's order, canonical IDs"
    assert [group["group_id"] for group in result["groups"]] == ["CG-1"], "CG-2 and CG-3 keep one finding each"
    assert [entry["falls_away"] for entry in result["repeated"]] == [["CG-2"], ["CG-2"], ["CG-3"], ["CG-3"]]


def test_a_group_that_claims_an_id_and_emits_nothing_is_named_as_such():
    """D8's literal reading: the first group claims an ID even if it then falls away. CG-1 has one member in the set, so it emits nothing, and S-1 is in
    no group. The report says so, which the two groups alone would not."""
    content = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "S-1, I-3, E-4")])
    result = parse_correlation_groups(content, ["S-1", "I-3", "E-4"])
    assert result["groups"] == [_group("CG-2", ["I-3", "E-4"])]
    assert result["repeated"] == [_repeat("S-1", "CG-1", ["CG-2"], [],
                                          "S-1 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not. CG-1 emits no correlation either, so S-1 is in no group.")]


def test_a_chain_of_groups_reports_each_hand_over():
    content = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "T-2, I-3"), _group_row("CG-3", "I-3, E-4, D-5")])
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"]), _group("CG-3", ["E-4", "D-5"])]
    assert result["repeated"] == [
        _repeat("T-2", "CG-1", ["CG-2"], ["CG-2"], "T-2 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not. "
                                                    "CG-2 is left with fewer than two findings and emits no correlation."),
        _repeat("I-3", "CG-2", ["CG-3"], [], "I-3 is listed in CG-2 and CG-3. CG-2 claims it, and CG-3 does not. CG-2 emits no correlation either, "
                                              "so I-3 is in no group.")]


def test_an_id_that_is_not_a_member_is_reported_too_and_a_group_that_it_does_not_decide_is_unchanged():
    """The report is about Section 4a, not about this run's findings: D-9 is no member, and two groups list it."""
    content = _section_4a([_group_row("CG-1", "S-1, T-2, D-9"), _group_row("CG-2", "I-3, E-4, D-9")])
    result = parse_correlation_groups(content, ["S-1", "T-2", "I-3", "E-4"])
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"]), _group("CG-2", ["I-3", "E-4"])]
    assert result["repeated"] == [_repeat("D-9", "CG-1", ["CG-2"], [], "D-9 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not. "
                                          "It is not one of the run's open findings, so no group holds it.")]
    assert [entry["id"] for entry in parse_correlation_groups(content)["repeated"]] == ["D-9"], "no member set gives the same report"


def test_an_id_that_is_not_a_member_never_takes_the_blame_for_a_group_that_falls_away():
    """ADR-050 D8 (W4): CG-2 falls away because CG-1 claimed S-1, not because of D-9, which is no member. So S-1's entry names
    CG-2's fall, and D-9's names none and says that no group holds it."""
    content = _section_4a([_group_row("CG-1", "S-1, D-9"), _group_row("CG-2", "S-1, D-9, T-2")])
    result = parse_correlation_groups(content, ["S-1", "T-2"])
    assert result["groups"] == []
    by_id = {entry["id"]: entry for entry in result["repeated"]}
    assert by_id["S-1"]["falls_away"] == ["CG-2"]
    assert by_id["D-9"]["falls_away"] == []
    assert by_id["D-9"]["reason"].endswith("It is not one of the run's open findings, so no group holds it.")
    assert "falls" not in by_id["D-9"]["reason"] and "left with fewer" not in by_id["D-9"]["reason"]


def test_a_group_that_would_not_have_been_one_anyway_does_not_fall_away_as_a_result():
    """CG-2 lists S-1 and E-4, and E-4 is no member. With S-1 claimed it has nothing left, but it had one eligible finding before, so the loss isn't why it is gone."""
    content = _section_4a([_group_row("CG-1", "S-1, T-2"), _group_row("CG-2", "S-1, E-4")])
    result = parse_correlation_groups(content, ["S-1", "T-2"])
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"])]
    assert result["repeated"] == [_repeat("S-1", "CG-1", ["CG-2"], [], "S-1 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not.")]


def test_a_row_that_is_skipped_claims_nothing_and_so_repeats_nothing():
    skipped = [_group_row("CG-2", "S-1, X-9"), _group_row("not-a-group", "S-1, I-3")]
    content = _section_4a([_group_row("CG-1", "S-1, T-2")] + skipped)
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"])]
    lines = content.split("\n")
    assert [error["line"] for error in result["errors"]] == [lines.index(row) + 1 for row in skipped], "both rows are errors"
    assert result["repeated"] == [], "and neither lists S-1 as a second group"


def test_the_report_changes_no_group_and_no_error_that_the_rules_gave():
    """The claim rule, the primary, the two-member minimum and the order give what ``_assign_correlation_groups`` gives for the same rows."""
    rows = [_group_row("CG-1", "S-1, T-2, I-3"), _group_row("CG-2", "I-3, E-4"), _group_row("CG-3", "E-4, D-5, S-1"), _group_row("CG-1", "R-1, R-2")]
    content = _section_4a(rows)
    result = parse_correlation_groups(content)
    raw = [("CG-1", ["S-1", "T-2", "I-3"]), ("CG-2", ["I-3", "E-4"]), ("CG-3", ["E-4", "D-5", "S-1"])]
    assert result["groups"] == _assign_correlation_groups(raw, None) == [_group("CG-1", ["S-1", "T-2", "I-3"])]
    first = content.split("\n").index(rows[0]) + 1
    assert [error["reason"] for error in result["errors"]] == ["repeats group ID CG-1, first listed at line %d" % first]
    assert [entry["id"] for entry in result["repeated"]] == ["S-1", "I-3", "E-4"], "the repeated group ID's row claims nothing, so R-1 and R-2 are not reported"


@pytest.mark.parametrize("row,reason", [
    (_group_row("CG-X", "S-1, T-2"), "names 'CG-X', which is not a correlation group ID"),
    (_group_row("CG-1234567", "S-1, T-2"), "names 'CG-1234567', which is not a correlation group ID"),
    (_group_row("cg-1", "S-1, T-2"), "names 'cg-1', which is not a correlation group ID"),
    (_group_row("_{CG-N}_", "_{comma-separated finding IDs}_"), "names '_{CG-N}_', which is not a correlation group ID"),
    (_group_row("", "S-1, T-2"), "names '', which is not a correlation group ID"),
    (_group_row("CG-1", "S-1, X-2"), "names 'X-2', which is not a finding ID"),
    (_group_row("CG-1", "S-1, T-2,"), "names '', which is not a finding ID"),
    (_group_row("CG-1", "S-1 T-2"), "names 'S-1 T-2', which is not a finding ID"),
    (_group_row("CG-1", "S-1, T-" + chr(0x661)), "names 'T-" + chr(0x661) + "', which is not a finding ID"),
    (_group_row("CG-1", "S-1, T-1234567"), "names 'T-1234567', which is not a finding ID"),
    (_group_row("CG-1", ""), "lists no findings"),
    (_group_row("CG-1", "—"), "lists no findings"),
    ("| CG-1 |", "has fewer cells than the table's header"),
], ids=["bad-group", "seven-digit-group", "lower-case-group", "template-placeholder", "empty-group", "bad-member", "trailing-comma",
        "no-separator", "unicode-digit", "seven-digit-member", "empty-findings", "dash-findings", "short-row"])
def test_a_malformed_row_is_skipped_and_listed_with_its_line_and_the_other_rows_still_parse(row, reason, capsys):
    content = _section_4a([_group_row("CG-5", "S-5, T-5"), row, _group_row("CG-6", "I-6, E-6")])
    lines = content.split("\n")
    at = lines.index(row) + 1
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-5", ["S-5", "T-5"]), _group("CG-6", ["I-6", "E-6"])]
    assert result["errors"] == [{"line": at, "row": row, "reason": reason}]
    assert lines[at - 1] == row, "the line is 1-based"
    capsys.readouterr()


def test_a_skipped_row_claims_nothing_and_a_repeated_group_id_is_reported():
    content = _section_4a([_group_row("CG-1", "S-1, X-9"), _group_row("CG-2", "S-1, T-2"), _group_row("CG-2", "I-3, E-4"),
                           _group_row("CG-3", "I-3, E-4")])
    lines = content.split("\n")
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-2", ["S-1", "T-2"]), _group("CG-3", ["I-3", "E-4"])], \
        "the bad row lost nothing to a claim, and the repeat of CG-2 is out, so I-3 and E-4 are CG-3's"
    assert [(e["line"], e["reason"]) for e in result["errors"]] == [
        (lines.index(_group_row("CG-1", "S-1, X-9")) + 1, "names 'X-9', which is not a finding ID"),
        (lines.index(_group_row("CG-2", "I-3, E-4")) + 1,
         "repeats group ID CG-2, first listed at line %d" % (lines.index(_group_row("CG-2", "S-1, T-2")) + 1))]


def test_a_placeholder_row_is_dropped_without_a_report_and_a_long_row_is_cut():
    content = _section_4a(["| — | — | — | — | — |", "|  |  | | | |", _group_row("CG-1", "S-1, T-2"),
                           _group_row("CG-2", "S-3, " + "T-" * 300)])
    result = parse_correlation_groups(content)
    assert result["groups"] == [_group("CG-1", ["S-1", "T-2"])]
    (error,) = result["errors"]
    assert len(error["row"]) == 200 and len(error["reason"]) < 80, "nothing long is echoed, in the row or in the reason"


@pytest.mark.parametrize("content", [
    "", "# Report\n\n## 7. Recommended Actions\n\n| ID | X |\n|---|---|\n| S-1 | y |\n",
    _section_4a([]), _section_4a([], prose="> No cross-agent correlations detected."),
    "## 4a. Correlated Findings\n\nNo table here at all.\n\n## 5. Next\n\n| Group | Findings |\n|---|---|\n| CG-1 | S-1, T-2 |\n",
    "## Section 4a: Correlated Findings\n\n**Cross-agent correlations detected**: NONE in this baseline.\n\n---\n\n## Section 5: Risk\n",
    "## 4a. Correlated Findings\n",
], ids=["empty", "no-section", "header-only-table", "zero-correlation-form", "prose-only-then-a-later-table", "section-form-prose-only", "heading-only"])
def test_a_missing_or_empty_section_4a_means_no_groups_and_no_errors(content):
    assert parse_correlation_groups(content) == {"groups": [], "errors": [], "repeated": []}
    assert parse_correlation_groups(content, ["S-1", "T-2"]) == {"groups": [], "errors": [], "repeated": []}


def test_section_4a_is_not_a_group_table_when_the_text_is_not_a_string():
    assert parse_correlation_groups(None) == {"groups": [], "errors": [], "repeated": []}


@pytest.mark.parametrize("heading", ["## 4a. Correlated Findings", "### 4a. Correlated Findings", "## Section 4a: Correlated Findings",
                                     "## 4a. Correlation Groups", "### Section 4a. Correlated Findings"])
def test_the_three_heading_forms_that_the_shipped_samples_show_are_read(heading):
    content = _section_4a([_group_row("CG-1", "T-10, LLM-1, LLM-2")], heading=heading)
    assert parse_correlation_groups(content)["groups"] == [_group("CG-1", ["T-10", "LLM-1", "LLM-2"])]


@pytest.mark.parametrize("heading", ["#### 4a. Correlated Findings", "## 4b. Findings by Agentic Pattern", "## 4ab. Other", "## 4. Coverage",
                                     "## Correlated Findings"])
def test_a_heading_that_is_not_section_4a_is_not_read(heading):
    assert parse_correlation_groups(_section_4a([_group_row("CG-1", "S-1, T-2")], heading=heading)) == {"groups": [], "errors": [], "repeated": []}


def test_only_the_first_table_of_the_section_is_read_and_a_level_three_section_stops_at_the_next_level_three_heading():
    two = _section_4a([_group_row("CG-1", "S-1, T-2"), "", "| Group | Findings |", "|---|---|", "| CG-2 | I-3, E-4 |"])
    assert [g["group_id"] for g in parse_correlation_groups(two)["groups"]] == ["CG-1"]
    stops = _section_4a([], heading="### 4a. Correlated Findings").replace("## 5. Risk Summary", "### 4b. Patterns")
    assert parse_correlation_groups(stops) == {"groups": [], "errors": [], "repeated": []}, "the later table is another section's"


def test_a_section_4a_table_with_one_column_has_no_group_and_no_findings_cells_and_every_row_is_listed():
    content = _section_4a(["| CG-1 |", "| CG-2 |"], header="| Group |\n|---|")
    result = parse_correlation_groups(content)
    assert result["groups"] == [] and [e["reason"] for e in result["errors"]] == ["has no Group and Findings cells"] * 2
    assert [e["row"] for e in result["errors"]] == ["| CG-1 |", "| CG-2 |"]


def test_the_section_4a_cells_are_decoded_like_every_other_table():
    content = _section_4a(["| **CG-1** | S-1, T-2 | Gate &amp; Way | A &lt; B | High |"])
    assert parse_correlation_groups(content)["groups"] == [_group("CG-1", ["S-1", "T-2"])]


def test_parse_markdown_table_reports_the_line_of_each_row_it_returns(capsys):
    content = "## X\n\n| A | B |\n|---|---|\n| 1 | 2 |\n| short |\n| 3 | 4 |\n"
    at, skipped = [], []
    rows = parse_markdown_table(content, "## X", skipped=skipped, row_lines=at)
    assert [row["A"] for row in rows] == ["1", "3"] and at == [5, 7] and skipped == [6]
    assert parse_markdown_table(content, "## X") == rows, "the default is as it always was"
    capsys.readouterr()


# ---- the same edge cases through both implementations --------------------------------------------------------

_AGREEMENT_CASES = {
    "plain": ([("CG-1", ["S-1", "T-2"]), ("CG-2", ["I-3", "E-4", "AG-5"])], None),
    "a-member-in-two-groups": ([("CG-1", ["T-7", "AG-7"]), ("CG-2", ["E-7", "AG-7"]), ("CG-3", ["I-7", "LLM-1", "AG-7"])], None),
    "first-group-falls-away-on-the-member-set": ([("CG-1", ["S-1", "T-2"]), ("CG-2", ["S-1", "I-3", "E-4"])], ["S-1", "I-3", "E-4"]),
    "first-group-falls-away-alone": ([("CG-1", ["S-1"]), ("CG-2", ["S-1", "T-2"])], None),
    "an-id-outside-the-member-set-claims": ([("CG-1", ["D-9", "S-1"]), ("CG-2", ["S-1", "T-2", "I-3"])], ["S-1", "T-2", "I-3"]),
    "a-chain-of-falling-groups": ([("CG-1", ["S-1", "T-2"]), ("CG-2", ["T-2", "I-3"]), ("CG-3", ["I-3", "E-4", "D-5"])], None),
    "repeats-in-one-group": ([("CG-1", ["S-1", "S-1", "T-2"])], None),
    "two-spellings": ([("CG-1", ["AGP-01", "T-2"]), ("CG-2", ["AGP-1", "I-3"])], ["AGP-1", "T-2", "I-3"]),
    "the-primary-is-not-a-member": ([("CG-1", ["S-1", "T-2", "I-3"])], ["T-2", "I-3"]),
    "file-order-not-number-order": ([("CG-2", ["S-1", "T-2"]), ("CG-1", ["T-2", "I-3"])], None),
    "every-member-filtered": ([("CG-1", ["S-1", "T-2"])], []),
    "no-groups": ([], None),
}


def _as_assignments(groups):
    """What each group gives each member, the way correlation_assignments keys it."""
    out = {}
    for group in groups:
        peers = tuple(group["members"][1:])
        out[group["primary"]] = sarif_common.Correlation(group["group_id"], "primary", group["primary"], peers)
        for peer in peers:
            out[peer] = sarif_common.Correlation(group["group_id"], "peer", group["primary"], ())
    return out


@pytest.mark.parametrize("name", sorted(_AGREEMENT_CASES))
def test_the_section_4a_reader_and_the_sarif_emitters_assignments_agree(name):
    """The architect's W1 ruling: parse_correlation_groups is the one authority, and correlation_assignments, which
    only assigns roles, re-applies the same rules and must give the same answer on the same input."""
    raw_groups, member_ids = _AGREEMENT_CASES[name]
    content = _section_4a([_group_row(group_id, ", ".join(listed)) for group_id, listed in raw_groups])
    everyone = member_ids if member_ids is not None else sorted({tachi_parts.canonical_finding_id(i) for _, ids in raw_groups for i in ids})
    parsed = parse_correlation_groups(content, member_ids)
    assert parsed["errors"] == []
    from_the_file = _as_assignments(parsed["groups"])
    assert sarif_common.correlation_assignments(raw_groups, everyone) == from_the_file, "the same raw groups, in the emitter"
    assert sarif_common.correlation_assignments([(g["group_id"], g["members"]) for g in parsed["groups"]], everyone) == from_the_file, \
        "what the parser returns goes through the emitter unchanged"


def test_the_edge_cases_come_out_as_d8_reads_them():
    """Pins what the two implementations agree on, so a change to both together is still a decision."""
    by_name = {name: parse_correlation_groups(
        _section_4a([_group_row(group_id, ", ".join(listed)) for group_id, listed in raw]), member_ids)["groups"]
        for name, (raw, member_ids) in _AGREEMENT_CASES.items()}
    assert by_name["a-member-in-two-groups"] == [_group("CG-1", ["T-7", "AG-7"]), _group("CG-3", ["I-7", "LLM-1"])]
    assert by_name["first-group-falls-away-on-the-member-set"] == [_group("CG-2", ["I-3", "E-4"])]
    assert by_name["first-group-falls-away-alone"] == []
    assert by_name["an-id-outside-the-member-set-claims"] == [_group("CG-2", ["T-2", "I-3"])]
    assert by_name["a-chain-of-falling-groups"] == [_group("CG-1", ["S-1", "T-2"]), _group("CG-3", ["E-4", "D-5"])]
    assert by_name["two-spellings"] == [_group("CG-1", ["AGP-1", "T-2"])]
    assert by_name["the-primary-is-not-a-member"] == [_group("CG-1", ["T-2", "I-3"])]
    assert by_name["file-order-not-number-order"] == [_group("CG-2", ["S-1", "T-2"])]
    assert by_name["every-member-filtered"] == [] and by_name["no-groups"] == []


# ---- the shipped samples ---------------------------------------------------------------------------------------

def _example_threats(relative):
    return (REPO_ROOT / "examples" / relative / "threats.md").read_text(encoding="utf-8")


def test_every_shipped_section_4a_reads_without_an_error():
    paths = sorted((REPO_ROOT / "examples").rglob("threats.md"))
    assert len(paths) >= 10
    for path in paths:
        assert parse_correlation_groups(path.read_text(encoding="utf-8"))["errors"] == [], path.relative_to(REPO_ROOT).as_posix()


def test_the_shipped_samples_that_show_the_drift_forms_and_a_shared_member():
    maestro = parse_correlation_groups(_example_threats("maestro-reference"))["groups"]
    assert [g["group_id"] for g in maestro] == ["CG-1", "CG-3", "CG-4", "CG-5", "CG-6"], \
        "AG-7 is listed in CG-1 and CG-2, so CG-2 is left with E-7 and falls away"
    assert maestro[0] == _group("CG-1", ["T-7", "AG-7"])
    predictive = parse_correlation_groups(_example_threats("predictive-ml-app/sample-report"))["groups"]
    assert predictive[0] == _group("CG-1", ["T-10", "LLM-1", "LLM-2"]) and len(predictive) == 4, "a level-3 heading"
    assert parse_correlation_groups(_example_threats("consumer-agent-app/sample-report")) == {"groups": [], "errors": [], "repeated": []}, \
        "`## Section 4a:` with prose and no table"
    agentic = parse_correlation_groups(_example_threats("agentic-app"))["groups"]
    assert agentic[2] == _group("CG-3", ["E-2", "R-3", "AG-1"]), "listed order, not S-2 order"
    for relative in ("web-app", "microservices", "ascii-web-api", "mermaid-agentic-app", "free-text-microservice"):
        assert parse_correlation_groups(_example_threats(relative)) == {"groups": [], "errors": [], "repeated": []}, relative


def test_only_the_maestro_reference_sample_lists_an_id_in_two_groups_and_the_report_names_it():
    """PM W4 ruling R-F, read-only: the sample's AG-7 is in CG-1 and CG-2. CG-1 claims it and CG-2, left with one finding, falls away. T066's oracle
    saw two correlation diffs here and no trace in the run. No other tracked threat model lists an ID twice."""
    text = _example_threats("maestro-reference")
    open_ids = [finding["id"] for finding in parse_reference_set(text)["open"]]
    expected = [_repeat("AG-7", "CG-1", ["CG-2"], ["CG-2"], "AG-7 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not. "
                                                            "CG-2 is left with fewer than two findings and emits no correlation.")]
    assert parse_correlation_groups(text)["repeated"] == parse_correlation_groups(text, open_ids)["repeated"] == expected
    others = [path for path in sorted((REPO_ROOT / "examples").rglob("threats.md")) + sorted((REPO_ROOT / "tests" / "scripts" / "fixtures").rglob("threats.md"))
              if path != REPO_ROOT / "examples" / "maestro-reference" / "threats.md"]
    assert len(others) >= 30
    assert [path.relative_to(REPO_ROOT).as_posix() for path in others if parse_correlation_groups(path.read_text(encoding="utf-8"))["repeated"]] == []


# =============================================================================
# Feature 374 (W2, T142): the SARIF fallback reader, parse_sarif_member_set (ADR-050 D8, AR-T2)
#
# The member set, the groups and (for risk-scores.sarif) the scores of a SARIF file, for a stage whose markdown input
# is absent. It reads the new form (correlation properties), the form older samples show (a peer names its primary)
# and the legacy form (peer references in relatedLocations). A hash is never read, and an empty extraction raises.
# =============================================================================

def _result(finding_id, properties=None, related=None, fingerprints=None, **extra):
    result = {"ruleId": "tachi/stride/tampering", "message": {"text": "A finding."}, "level": "error",
              "partialFingerprints": {"primaryLocationLineHash": "0123456789abcdef:1", "findingId/v1": finding_id}}
    if fingerprints is not None:
        result["partialFingerprints"].update(fingerprints)
    if properties is not None:
        result["properties"] = properties
    if related is not None:
        result["relatedLocations"] = [{"id": index, "message": {"text": text}} for index, text in enumerate(related)]
    result.update(extra)
    return result


def _sarif(*results, **run):
    return json.dumps({"version": "2.1.0", "runs": [dict({"results": list(results)}, **run)]})


def _correlated(group, role, primary):
    return {"correlation-group": group, "correlation-role": role, "correlation-primary": primary}


def test_the_new_form_gives_members_in_result_order_and_its_groups_from_the_correlation_properties():
    text = _sarif(
        _result("S-1", _correlated("CG-1", "primary", "S-1")), _result("T-2"), _result("I-3", _correlated("CG-1", "peer", "S-1")),
        _result("AGP-01", _correlated("CG-2", "peer", "LLM-4")), _result("LLM-4", _correlated("CG-2", "primary", "LLM-4")))
    assert parse_sarif_member_set(text) == {
        "members": ["S-1", "T-2", "I-3", "AGP-1", "LLM-4"],
        "groups": [_group("CG-1", ["S-1", "I-3"]), _group("CG-2", ["LLM-4", "AGP-1"])],
        "scores": {}}


def test_the_legacy_form_groups_each_peer_reference_under_its_result():
    text = _sarif(
        _result("S-1", fingerprints={"correlationGroup": "CG-1"},
                related=["T-3: API Gateway session data may be tampered with", "I-2: may leak tokens", "Control evidence: auth in a.py"]),
        _result("E-5"))
    assert parse_sarif_member_set(text) == {
        "members": ["S-1", "T-3", "I-2", "E-5"], "groups": [_group("CG-1", ["S-1", "T-3", "I-2"])], "scores": {}}
    unnamed = parse_sarif_member_set(_sarif(_result("S-1", related=["T-3: a threat"])))
    assert unnamed["groups"] == [_group(None, ["S-1", "T-3"])], "`None` where the file names no group"


@pytest.mark.parametrize("text,is_a_reference", [
    ("T-3: a summary", True), ("AGP-12: a summary", True), ("AGP-012: a summary", True), ("LLM-1: x", True),
    ("T-3:no space", False), ("T-3 : space before", False), ("see T-3: later", False), (" T-3: leading space", False),
    ("t-3: lower case", False), ("X-3: unknown prefix", False), ("T-1234567: seven digits", False), ("T-: no number", False),
    ("T-" + chr(0x663) + ": unicode digit", False), ("Control evidence: authentication detected in a.py", False), ("", False),
])
def test_a_legacy_peer_reference_is_an_allow_listed_id_at_the_start_followed_by_a_colon_and_a_space(text, is_a_reference):
    members = parse_sarif_member_set(_sarif(_result("S-1", related=[text])))["members"]
    assert (len(members) == 2) is is_a_reference, members


def test_the_form_that_older_samples_show_has_a_peer_name_its_primary_with_no_group_id():
    text = _sarif(_result("E-2"), _result("AG-1", {"correlation-primary": "E-2"}), _result("R-3", {"correlation-primary": "E-2"}),
                  _result("D-1"))
    assert parse_sarif_member_set(text)["groups"] == [_group(None, ["E-2", "AG-1", "R-3"])]


def test_a_result_that_names_only_its_group_is_grouped_under_the_first_member_as_primary():
    text = _sarif(_result("T-2", {"correlation-group": "CG-4"}), _result("S-1", {"correlation-group": "CG-4"}), _result("E-3"))
    assert parse_sarif_member_set(text)["groups"] == [_group("CG-4", ["T-2", "S-1"])]


def test_a_bad_group_role_or_primary_is_ignored_not_an_error():
    text = _sarif(_result("S-1", _correlated("group-1", "boss", "S-1")), _result("T-2", _correlated("CG-1", "peer", "nope")),
                  _result("I-3", _correlated("CG-1", "peer", "T-2")))
    assert parse_sarif_member_set(text)["groups"] == [_group("CG-1", ["T-2", "I-3"])]


@pytest.mark.parametrize("marker", [
    {"properties": {"baselineState": "absent"}}, {"properties": {"baseline-state": "absent"}}, {"baselineState": "absent"},
    {"properties": {"baselineState": " Absent "}},
], ids=["property", "hyphenated-property", "result-key", "case-and-space"])
def test_an_absent_result_is_resolved_and_appears_nowhere(marker):
    gone = _result("S-1", dict(_correlated("CG-1", "primary", "S-1"), **marker.get("properties", {})))
    gone.update({key: value for key, value in marker.items() if key != "properties"})
    text = _sarif(gone, _result("T-2", _correlated("CG-1", "peer", "S-1")), _result("I-3", _correlated("CG-1", "peer", "S-1")),
                  _result("E-4", related=["S-1: a resolved finding", "D-5: still open"]),
                  _result("R-6", {"baselineState": "new"}), _result("AG-7", {"baselineState": "unchanged", "baseline-state": "updated"}))
    result = parse_sarif_member_set(text, with_scores=True)
    assert result["members"] == ["T-2", "I-3", "E-4", "D-5", "R-6", "AG-7"], "S-1 is neither a result nor a reference"
    assert result["groups"] == [_group("CG-1", ["T-2", "I-3"]), _group(None, ["E-4", "D-5"])], \
        "S-1 was the primary: T-2 is the first member left. E-4 keeps D-5 and loses the reference to S-1"
    assert "S-1" not in result["scores"] and set(result["scores"]) == {"T-2", "I-3", "E-4", "R-6", "AG-7"}
    assert "S-1" not in json.dumps(result)


def test_an_id_with_one_absent_result_and_one_that_is_not_stays():
    text = _sarif(_result("S-1", {"baselineState": "absent"}), _result("S-1", {"baselineState": "new"}), _result("T-2"))
    assert parse_sarif_member_set(text)["members"] == ["S-1", "T-2"]


@pytest.mark.parametrize("properties,composite,band", [
    ({"composite": 8.2, "security-severity": "8.2", "severity_band": "High"}, Decimal("8.2"), "High"),
    ({"security-severity": "7.8", "severity-band": "high"}, Decimal("7.8"), "High"),
    ({"composite": 8.4, "security-severity": "8.4", "severity": "Critical"}, Decimal("8.4"), "Critical"),
    ({"composite": "n/a", "security-severity": "6.1", "severity": "MEDIUM"}, Decimal("6.1"), "Medium"),
    ({"composite": 11, "security-severity": "3.4", "severity-band": "weird", "severity_band": "Low"}, Decimal("3.4"), "Low"),
    ({"composite": 9}, Decimal(9), None),
    ({"composite": 0}, Decimal(0), None),
    ({"composite": 10.0}, Decimal(10), None),
    ({"composite": True, "severity-band": True}, None, None),
    ({"security-severity": "NaN"}, None, None),
    ({"security-severity": "Infinity"}, None, None),
    ({"security-severity": "-0.1"}, None, None),
    ({"composite": 10.1}, None, None),
    ({"security-severity": "1e999"}, None, None),
    ({"composite": [8.2], "severity-band": "Note"}, None, None),
    ({"cvss-base-score": "9.8"}, None, None),
    ({}, None, None),
])
def test_scores_read_the_property_names_the_shipped_files_use(properties, composite, band):
    result = parse_sarif_member_set(_sarif(_result("S-1", properties)), with_scores=True)
    score = result["scores"]["S-1"]
    assert score == {"composite": composite, "band": band}
    assert composite is None or isinstance(score["composite"], Decimal)


def test_scores_are_only_for_the_results_that_exist_and_the_first_result_of_an_id_wins():
    text = _sarif(_result("S-1", {"security-severity": "8.2"}, related=["T-3: a peer with no result"]),
                  _result("S-1", {"security-severity": "1.0"}), _result("AGP-01", {"security-severity": "5.5"}))
    assert parse_sarif_member_set(text, with_scores=True)["scores"] == {
        "S-1": {"composite": Decimal("8.2"), "band": None}, "AGP-1": {"composite": Decimal("5.5"), "band": None}}
    assert parse_sarif_member_set(text)["scores"] == {}, "no scores unless asked"
    assert parse_sarif_member_set(text, with_scores=False)["scores"] == {}


def test_a_hash_is_never_read_and_a_result_has_an_id_only_from_its_fingerprint_or_its_id_property():
    kept = _result("S-1", fingerprints={"primaryLocationLineHash": "not even a hash"})
    only_a_hash = {"ruleId": "x", "message": {"text": "m"}, "partialFingerprints": {"primaryLocationLineHash": "0123456789abcdef:1"}}
    other_properties = {"ruleId": "x", "message": {"text": "m"}, "properties": {"findingId": "I-3", "finding_id": "E-4", "ID": "D-5"}}
    bad_ids = [_result(bad) for bad in (1, "", "S-1a", "S-" + chr(0x661), "S-1234567", "X-1", " S-1", "S-1\n", ["S-1"])]
    bad_ids.append(_result(None, {"id": "S-1a"}))
    result = parse_sarif_member_set(_sarif(kept, only_a_hash, other_properties, *bad_ids))
    assert result["members"] == ["S-1"], "no hash, and no property but `id`, names a finding"
    assert "0123456789abcdef" not in json.dumps(result)


def test_a_result_with_no_finding_id_fingerprint_takes_its_id_from_properties_id():
    """ADR-050 D8, option (b): tachi's older SARIF has no fingerprint and carries the ID as ``properties.id``."""
    older = {"ruleId": "tachi/risk/spoofing", "message": {"text": "m"}, "properties": {"id": "S-1"}}
    assert parse_sarif_member_set(_sarif(older))["members"] == ["S-1"]
    assert parse_sarif_member_set(_sarif({**older, "partialFingerprints": {}}))["members"] == ["S-1"]
    assert parse_sarif_member_set(_sarif({**older, "properties": {"id": "AGP-01"}}))["members"] == ["AGP-1"], "canonical"
    null_fingerprint = _result(None, {"id": "T-2"})
    assert parse_sarif_member_set(_sarif(null_fingerprint))["members"] == ["T-2"], "a null fingerprint is no fingerprint"
    both = _result("S-1", {"id": "T-2"})
    assert parse_sarif_member_set(_sarif(both))["members"] == ["S-1"], "findingId/v1 wins when both are present"
    mixed = parse_sarif_member_set(_sarif(older, _result("E-3"), {**older, "properties": {"id": "T-4"}}, both))
    assert mixed["members"] == ["S-1", "E-3", "T-4"]


@pytest.mark.parametrize("result", [
    _result("S-1a", {"id": "T-2"}), _result("", {"id": "T-2"}), _result(7, {"id": "T-2"}),
    {"message": {"text": "m"}, "properties": {"id": "X-9"}}, {"message": {"text": "m"}, "properties": {"id": "T-2\n"}},
    {"message": {"text": "m"}, "properties": {"id": "T-" + chr(0x661)}}, {"message": {"text": "m"}, "properties": {"id": 12}},
    {"message": {"text": "m"}, "properties": {"id": ["T-2"]}}, {"message": {"text": "m"}, "properties": {"Id": "T-2"}},
    {"message": {"text": "m"}, "properties": ["id", "T-2"]}, {"message": {"text": "m"}, "properties": {"baselineState": "absent", "id": "T-2"}},
], ids=["fingerprint-invalid-wins", "fingerprint-empty-wins", "fingerprint-number-wins", "unknown-prefix", "trailing-newline",
        "unicode-digit", "number", "list", "other-spelling", "properties-a-list", "absent"])
def test_a_result_that_names_no_allow_listed_id_is_ignored_and_an_extraction_of_only_those_is_empty(result):
    assert parse_sarif_member_set(_sarif(result, _result("S-1")))["members"] == ["S-1"]
    with pytest.raises(ValueError):
        parse_sarif_member_set(_sarif(result))


def test_the_properties_id_form_reads_its_scores_and_groups_like_the_other_forms():
    text = _sarif({"message": {"text": "m"}, "properties": {"id": "S-1", "composite": 8.4, "severity": "Critical", **_correlated("CG-1", "primary", "S-1")}},
                  {"message": {"text": "m"}, "properties": {"id": "T-2", "security-severity": "7.6", **_correlated("CG-1", "peer", "S-1")}})
    assert parse_sarif_member_set(text, with_scores=True) == {
        "members": ["S-1", "T-2"], "groups": [_group("CG-1", ["S-1", "T-2"])],
        "scores": {"S-1": {"composite": Decimal("8.4"), "band": "Critical"}, "T-2": {"composite": Decimal("7.6"), "band": None}}}


def test_an_id_is_one_member_under_any_spelling_and_only_the_first_run_counts():
    text = json.dumps({"runs": [{"results": [_result("AGP-01"), _result("AGP-1"), _result("T-2"), _result("T-2")]},
                                {"results": [_result("S-1")]}]})
    assert parse_sarif_member_set(text)["members"] == ["AGP-1", "T-2"]


def test_a_result_of_any_other_shape_is_skipped_and_never_raises():
    with_odd_locations = _result("T-2")
    with_odd_locations["relatedLocations"] = [None, 5, {"message": "T-3: x"}, {"message": {"text": 4}}, {"message": {"text": "I-4: ok"}}]
    odd = [None, 3, "S-1", [], {"partialFingerprints": "S-1"}, {"partialFingerprints": {"findingId/v1": "S-1"}, "properties": ["x"],
                                                                  "relatedLocations": {"a": 1}}, with_odd_locations]
    result = parse_sarif_member_set(json.dumps({"runs": [{"results": odd}]}), with_scores=True)
    assert result["members"] == ["S-1", "T-2", "I-4"]
    assert result["scores"]["S-1"] == {"composite": None, "band": None}


def test_named_groups_come_in_number_order_then_the_unnamed_in_first_appearance_order_and_a_group_id_names_one_group():
    text = _sarif(
        _result("T-2", _correlated("CG-2", "primary", "T-2")), _result("I-3", _correlated("CG-2", "peer", "T-2")),
        _result("D-8", {"correlation-primary": "R-9"}), _result("R-9"),
        _result("S-1", _correlated("CG-10", "primary", "S-1")), _result("E-4", _correlated("CG-10", "peer", "S-1")),
        _result("AG-5", _correlated("CG-1", "primary", "AG-5")), _result("LLM-6", _correlated("CG-1", "peer", "AG-5")),
        _result("OI-7", _correlated("CG-10", "primary", "OI-7")))
    assert parse_sarif_member_set(text)["groups"] == [
        _group("CG-1", ["AG-5", "LLM-6"]), _group("CG-2", ["T-2", "I-3"]), _group("CG-10", ["S-1", "E-4", "OI-7"]),
        _group(None, ["R-9", "D-8"])], "CG-10 has two primaries in the file, and is one group with the first"


def test_the_claim_rule_holds_in_the_fallback_with_the_groups_in_section_order():
    """Two legacy primaries both list AG-7. The lower group number claims it, as the Section 4a reader gives it."""
    text = _sarif(_result("E-7", fingerprints={"correlationGroup": "CG-2"}, related=["AG-7: x", "I-7: y"]),
                  _result("T-7", fingerprints={"correlationGroup": "CG-1"}, related=["AG-7: z"]))
    assert parse_sarif_member_set(text)["groups"] == [_group("CG-1", ["T-7", "AG-7"]), _group("CG-2", ["E-7", "I-7"])]
    only_one = _sarif(_result("E-7", fingerprints={"correlationGroup": "CG-2"}, related=["AG-7: x"]),
                      _result("T-7", fingerprints={"correlationGroup": "CG-1"}, related=["AG-7: z"]))
    assert parse_sarif_member_set(only_one)["groups"] == [_group("CG-1", ["T-7", "AG-7"])], "CG-2 is left with E-7 and falls away"


@pytest.mark.parametrize("text", [
    "", "   ", "not json", "{", '{"runs": [', "[1, 2", "{'runs': []}", '{"a": NaN}', '{"a": Infinity}', '{"a": -Infinity}',
    '{"a": ' + "9" * 25 + "}", pytest.param("[" * 200000, id="200000-open-brackets"), '{"a":' * 5000 + "1" + "}" * 5000, '{"a": 1e999999999999999999999999}',
])
def test_text_that_is_not_json_raises_value_error_and_never_echoes_it(text):
    with pytest.raises(ValueError) as raised:
        parse_sarif_member_set(text)
    assert len(str(raised.value)) < 120


def test_the_error_for_bad_text_does_not_echo_it():
    with pytest.raises(ValueError) as raised:
        parse_sarif_member_set("SECRET-TOKEN {")
    assert "SECRET" not in str(raised.value)


def test_text_over_the_size_cap_raises_value_error(monkeypatch):
    text = _sarif(_result("S-1"))
    assert parse_sarif_member_set(text)["members"] == ["S-1"]
    monkeypatch.setattr(tachi_parts, "MAX_AGENT_INPUT_BYTES", len(text) - 1)
    with pytest.raises(ValueError) as raised:
        parse_sarif_member_set(text)
    assert "cap" in str(raised.value)


@pytest.mark.parametrize("value", [None, 5, b"{}", ["runs"], {"runs": []}])
def test_a_value_that_is_not_text_raises_value_error(value):
    with pytest.raises(ValueError):
        parse_sarif_member_set(value)


@pytest.mark.parametrize("document", [
    {}, [], "text", 5, None, {"runs": []}, {"runs": {}}, {"runs": [None]}, {"runs": [{}]}, {"runs": [{"results": []}]},
    {"runs": [{"results": {}}]}, {"runs": [{"results": [None, 3, "x"]}]},
    {"runs": [{"results": [{"partialFingerprints": {"primaryLocationLineHash": "0123456789abcdef:1"}}]}]},
    {"runs": [{"results": [_result("S-1", {"baselineState": "absent"}), _result("T-2", {"baseline-state": "absent"})]}]},
    {"runs": [{"results": []}, {"results": [_result("S-1")]}]},
], ids=["empty-object", "list", "string", "number", "null", "no-runs", "runs-object", "null-run", "run-without-results", "empty-results",
        "results-object", "results-of-junk", "hash-only", "all-absent", "results-only-in-run-two"])
def test_an_empty_extraction_raises_so_the_stage_stops_before_dispatch(document):
    with pytest.raises(ValueError) as raised:
        parse_sarif_member_set(json.dumps(document, default=str))
    message = str(raised.value)
    assert "no open finding" in message and "findingId/v1" in message and "properties.id" in message and len(message) < 250
    assert message.endswith("Remedy: regenerate the markdown input")


def test_the_reader_is_deterministic_and_returns_fresh_objects():
    text = _sarif(_result("S-1", {"security-severity": "8.2"}), _result("T-2", _correlated("CG-1", "peer", "S-1")))
    first, second = parse_sarif_member_set(text, with_scores=True), parse_sarif_member_set(text, with_scores=True)
    assert first == second and first is not second and first["members"] is not second["members"]


# ---- the shipped samples ---------------------------------------------------------------------------------------

def _shipped_sarif(relative):
    return (REPO_ROOT / "examples" / relative).read_text(encoding="utf-8")


@pytest.mark.parametrize("relative", [
    "agentic-app/sample-report/risk-scores.sarif", "agentic-app/sample-report/compensating-controls.sarif",
    "agentic-app/sample-report/threats.sarif", "consumer-agent-app/sample-report/risk-scores.sarif",
    "maestro-reference/risk-scores.sarif", "maestro-reference/compensating-controls.sarif", "maestro-reference/threats.sarif",
    "mobile-banking-app/sample-report/risk-scores.sarif", "mobile-banking-app/sample-report/compensating-controls.sarif",
    "agentic-app/test-output/2026-03-25T12-53-57/threats.sarif",
])
def test_a_shipped_sarif_that_carries_finding_ids_reads_as_the_distinct_ids_plus_its_legacy_references(relative):
    text = _shipped_sarif(relative)
    results = json.loads(text)["runs"][0]["results"]
    distinct = {tachi_parts.canonical_finding_id(r["partialFingerprints"]["findingId/v1"]) for r in results}
    references = set()
    for result in results:
        for location in result.get("relatedLocations", []):
            match = re.match(r"([A-Z]+-[0-9]+): ", location["message"]["text"])
            if match:
                references.add(tachi_parts.canonical_finding_id(match.group(1)))
    members = parse_sarif_member_set(text, with_scores=relative.endswith("risk-scores.sarif"))["members"]
    assert len(members) == len(set(members)) == len(distinct | references)
    assert set(members) == distinct | references


_PROPERTIES_ID_SAMPLES = [
    ("mobile-banking-app/sample-report/threats.sarif", 31, ["S-1", "S-2", "S-3", "S-4", "S-5", "T-1"]),
    ("predictive-ml-app/sample-report/threats.sarif", 49, ["S-1", "S-2", "S-3", "S-4", "S-5", "S-6"]),
    ("predictive-ml-app/sample-report/risk-scores.sarif", 12, ["S-1", "T-10", "LLM-1", "LLM-2", "LLM-3", "LLM-4", "D-8", "D-9", "D-10", "D-11", "S-5", "S-2"]),
    ("predictive-ml-app/sample-report/compensating-controls.sarif", 10, ["S-1", "T-10", "LLM-1", "LLM-2", "LLM-3", "LLM-4", "D-8", "D-9"]),
]


@pytest.mark.parametrize("relative,count,first", _PROPERTIES_ID_SAMPLES, ids=[sample[0].split("/")[0] + "-" + sample[0].rsplit("/", 1)[1]
                                                                            for sample in _PROPERTIES_ID_SAMPLES])
def test_a_shipped_sarif_that_carries_the_id_only_as_properties_id_yields_its_member_set(relative, count, first):
    """D8 option (b): `mobile-banking-app`'s `threats.sarif` and all three of `predictive-ml-app`'s files have no
    fingerprint and no correlation, and every result's `properties.id` is an allow-listed finding ID."""
    text = _shipped_sarif(relative)
    results = json.loads(text)["runs"][0]["results"]
    assert all("partialFingerprints" not in result for result in results)
    expected = [tachi_parts.canonical_finding_id(result["properties"]["id"]) for result in results]
    parsed = parse_sarif_member_set(text, with_scores=relative.endswith("risk-scores.sarif"))
    assert parsed["members"] == expected and len(expected) == len(set(expected)) == count
    assert parsed["members"][:len(first)] == first
    assert parsed["groups"] == []
    if relative.endswith("risk-scores.sarif"):
        assert set(parsed["scores"]) == set(expected) and all(s["composite"] is not None for s in parsed["scores"].values())


def test_the_older_sample_that_matches_its_markdown_reads_the_same_member_set():
    """`mobile-banking-app`'s `threats.sarif` has one result per Section 7 row, so the two readers agree. (The
    `predictive-ml-app` SARIF files are partial: 12 results for a 28-row `risk-scores.md`, and no N/N.)"""
    sarif = parse_sarif_member_set(_shipped_sarif("mobile-banking-app/sample-report/threats.sarif"))["members"]
    reference = parse_reference_set(_example_threats("mobile-banking-app/sample-report"))
    assert sorted(sarif, key=tachi_parts.finding_sort_key) == [finding["id"] for finding in reference["open"]]


def test_the_scores_of_a_shipped_risk_scores_sarif_read_for_every_result():
    for relative, count in (("agentic-app/sample-report/risk-scores.sarif", 86), ("consumer-agent-app/sample-report/risk-scores.sarif", 19),
                            ("maestro-reference/risk-scores.sarif", 35), ("mobile-banking-app/sample-report/risk-scores.sarif", 31)):
        scores = parse_sarif_member_set(_shipped_sarif(relative), with_scores=True)["scores"]
        assert len(scores) == count and all(s["composite"] is not None and s["band"] is not None for s in scores.values()), relative
    agentic = parse_sarif_member_set(_shipped_sarif("agentic-app/sample-report/risk-scores.sarif"), with_scores=True)["scores"]
    assert agentic["S-1"] == {"composite": Decimal("8.2"), "band": "High"}
    maestro = parse_sarif_member_set(_shipped_sarif("maestro-reference/risk-scores.sarif"), with_scores=True)["scores"]
    assert maestro["S-1"] == {"composite": Decimal("8.4"), "band": "High"}


@pytest.mark.parametrize("sample", ["agentic-app/sample-report", "maestro-reference"])
def test_the_fallback_reads_the_groups_that_section_4a_gives_on_a_shipped_sample(sample):
    """One authority: the SARIF reader and the Section 4a reader apply the same rules, so on a sample whose
    risk-scores.sarif was written from its threats.md they find the same groups (the SARIF may not name them)."""
    sarif = parse_sarif_member_set(_shipped_sarif(sample + "/risk-scores.sarif"))
    from_markdown = parse_correlation_groups(_example_threats(sample), sarif["members"])["groups"]
    assert from_markdown and len(from_markdown) == len(sarif["groups"])
    assert sorted((g["primary"], sorted(g["members"])) for g in sarif["groups"]) == \
        sorted((g["primary"], sorted(g["members"])) for g in from_markdown)


# =============================================================================
# Feature 374 (W3, lane FX0, P0-3): D8's fallback details, parse_sarif_member_set(..., with_details=True)
#
# A fallback member's text comes from its own result, whichever ID form the result uses: the component, the threat, the
# mitigation, the risk level and the layer, and the logical location's kind, which the renderer reads from the same
# result. So a legacy-form member keeps its identity text (P0-3 (b)), and the planner's fallback units and the renderer's
# reference set read one reader. An unnamed group keeps the shape it always had, with a `group_id` of `None`, so the
# renderer can route its peers and hand `correlation_assignments` only the named groups (P0-3 (a)). The default call
# returns what it always did: the three whole-dict comparisons above (`== {"members", "groups", "scores"}`) fail if it
# gains a key.
# =============================================================================

_DETAIL_KEYS = {"component", "threat", "mitigation", "risk_level", "layer", "kind"}
_NO_DETAILS = dict.fromkeys(_DETAIL_KEYS)
# (the sample, the form its results carry their ID in, the number of results where it is fixed). The two legacy samples are
# the ones whose results have no `findingId/v1` at all.
_DETAIL_SAMPLES = [
    ("agentic-app/sample-report/threats.sarif", "findingId/v1", None),
    ("maestro-reference/threats.sarif", "findingId/v1", None),
    ("mobile-banking-app/sample-report/threats.sarif", "properties.id", 31),
    ("predictive-ml-app/sample-report/threats.sarif", "properties.id", 49),
]


def _own_id(result):
    """A shipped result's canonical ID: ``findingId/v1``, else ``properties.id``."""
    fingerprint = (result.get("partialFingerprints") or {}).get("findingId/v1")
    return tachi_parts.canonical_finding_id(fingerprint or result["properties"]["id"])


def _result_says(result):
    """What a shipped result says, by plain lookups on the shapes the samples show: D8's reading, restated. The logical
    location is the plural form's first entry, else the singular form, and the risk level is `risk_level`, else `severity`,
    else `security-severity` (both ADR-050 D8, ruled at W3)."""
    properties = result.get("properties") or {}
    location = (result.get("locations") or [{}])[0]
    logical = (location.get("logicalLocations") or [location.get("logicalLocation") or {}])[0]
    message = result["message"]
    return {"component": logical.get("name") or properties.get("component"), "threat": message.get("text"),
            "mitigation": message.get("markdown") or None,
            "risk_level": properties.get("risk_level") or properties.get("severity") or properties.get("security-severity"),
            "layer": properties.get("maestro-layer"), "kind": logical.get("kind")}


def _at(name, kind=None):
    """``locations`` as tachi's threats.sarif writes them: one logical location, with a name and, here, a kind."""
    logical = {"name": name}
    if kind is not None:
        logical["kind"] = kind
    return [{"physicalLocation": {"artifactLocation": {"uri": "architecture.md"}, "region": {"startLine": 1}}, "logicalLocations": [logical]}]


def _referring(result, *references):
    """``result`` with legacy peer references: each ``(text, logicalLocations or None)``."""
    result["relatedLocations"] = [dict({"message": {"text": text}}, **({} if logical is None else {"logicalLocations": logical}))
                                  for text, logical in references]
    return result


def _says(component=None, threat=None, kind=None):
    return {"component": component, "threat": threat, "mitigation": None, "risk_level": None, "layer": None, "kind": kind}


def test_a_member_with_no_result_of_its_own_takes_what_the_first_reference_to_it_says():
    """pr1 §7: ``details`` keeps its meaning, a member's own result, and ``reference_details`` is the last key, for the rest."""
    text = _sarif(
        _referring(_result("S-1"), ("E-1: the ledger can be taken over", [{"name": "Ledger", "kind": "process"}, {"name": "Other"}]),
                   ("AGP-01: a canonical ID", None), ("T-2: it has a result of its own", [{"name": "Gateway"}]),
                   ("I-9: it is resolved", None), ("E-1: a second entry", [{"name": "Elsewhere"}])),
        _referring(_result("T-2"), ("E-1: a later result's entry", None), ("D-1: told by the second result", [{"name": "Queue"}])),
        _result("I-9", baselineState="absent"))
    got = parse_sarif_member_set(text, with_details=True)
    assert list(got) == ["members", "groups", "scores", "details", "reference_details"]
    assert got["reference_details"] == {"E-1": _says("Ledger", "the ledger can be taken over", "process"),
                                        "AGP-1": _says(threat="a canonical ID"),
                                        "D-1": _says("Queue", "told by the second result")}
    assert set(got["details"]) == {"S-1", "T-2"} and set(got["members"]) == set(got["details"]) | set(got["reference_details"])
    assert all(set(entry) == _DETAIL_KEYS for entry in got["reference_details"].values())
    assert "reference_details" not in parse_sarif_member_set(text), "only with details, as `details` is"


@pytest.mark.parametrize("logical", [None, [], {}, "Ledger", [None], ["Ledger"], [{}], [{"name": "  ", "kind": ""}], [{"name": 7, "kind": []}]],
                         ids=["absent", "empty", "object", "text", "null-entry", "text-entry", "no-keys", "blank", "not-text"])
def test_a_reference_with_no_usable_location_or_text_holds_none(logical):
    got = parse_sarif_member_set(_sarif(_referring(_result("S-1"), ("E-1:   ", logical))), with_details=True)
    assert got["reference_details"] == {"E-1": _says()}


def test_the_shipped_samples_name_no_member_by_reference_alone():
    for relative, _, _ in _DETAIL_SAMPLES:
        assert parse_sarif_member_set(_shipped_sarif(relative), with_details=True)["reference_details"] == {}, relative


def _details_of(*results, **kwargs):
    return parse_sarif_member_set(_sarif(*results), with_details=True, **kwargs)["details"]


@pytest.mark.parametrize("relative,form,count", _DETAIL_SAMPLES, ids=[sample[0].split("/")[0] for sample in _DETAIL_SAMPLES])
def test_a_fallback_member_takes_its_details_from_its_own_result_in_either_id_form(relative, form, count):
    text = _shipped_sarif(relative)
    results = json.loads(text)["runs"][0]["results"]
    has_fingerprint = ["findingId/v1" in (result.get("partialFingerprints") or {}) for result in results]
    assert all(has_fingerprint) if form == "findingId/v1" else not any(has_fingerprint), "the sample shows the form it is here for"
    assert count is None or len(results) == count
    expected = {_own_id(result): _result_says(result) for result in results}
    assert len(expected) == len(results), "one result per ID, so each member's own result is unambiguous"
    got = parse_sarif_member_set(text, with_details=True)
    assert got["details"] == expected
    assert set(got["details"]) <= set(got["members"]) and all(set(entry) == _DETAIL_KEYS for entry in got["details"].values())


def test_the_legacy_form_samples_keep_their_identity_text_instead_of_blanking_it():
    """P0-3 (b): the renderer read its details from `findingId/v1` alone, so the 31 and the 49 results that carry only
    `properties.id` all rendered with no component, no threat and no risk level, and no warning said so."""
    for relative, count in (("mobile-banking-app/sample-report/threats.sarif", 31), ("predictive-ml-app/sample-report/threats.sarif", 49)):
        details = parse_sarif_member_set(_shipped_sarif(relative), with_details=True)["details"]
        assert len(details) == count, relative
        for finding_id, entry in details.items():
            assert entry["component"] and entry["threat"], (relative, finding_id)
            assert entry["risk_level"] in ("Critical", "High", "Medium", "Low", "Note"), (relative, finding_id)
            assert entry["mitigation"] is None and entry["layer"] is None, "these files carry neither: " + finding_id


def test_a_result_with_no_location_takes_its_component_from_properties_component():
    """23 of `predictive-ml-app`'s 49 results have no `locations`, so only `properties.component` names their component."""
    text = _shipped_sarif("predictive-ml-app/sample-report/threats.sarif")
    results = json.loads(text)["runs"][0]["results"]
    bare = [result for result in results if "locations" not in result]
    assert len(bare) == 23
    details = parse_sarif_member_set(text, with_details=True)["details"]
    assert all(details[_own_id(r)]["component"] == r["properties"]["component"] and details[_own_id(r)]["kind"] is None for r in bare)
    located = [result for result in results if "locations" in result]
    assert located and all(details[_own_id(r)]["component"] == r["locations"][0]["logicalLocations"][0]["name"] for r in located)


def test_the_modern_form_sample_reads_its_mitigation_and_kind_as_written():
    text = _shipped_sarif("agentic-app/sample-report/threats.sarif")
    results = json.loads(text)["runs"][0]["results"]
    details = parse_sarif_member_set(text, with_details=True)["details"]
    assert all(details[_own_id(result)]["mitigation"] == result["message"]["markdown"] for result in results)
    assert {entry["kind"] for entry in details.values()} == {"external-entity", "process", "data-store"}, "the kind is not mapped here"


def test_the_modern_form_sample_takes_its_risk_level_from_severity_on_every_result():
    """ADR-050 D8, ruled at W3: `generate-threats-sarif.py` writes Section 7's risk level as `properties.severity`, and `agentic-app`'s modern
    `threats.sarif` carries no other level property, so its 85 members read none before the chain took `severity`."""
    text = _shipped_sarif("agentic-app/sample-report/threats.sarif")
    results = json.loads(text)["runs"][0]["results"]
    assert len(results) == 85
    assert all("risk_level" not in r["properties"] and "security-severity" not in r["properties"] for r in results)
    details = parse_sarif_member_set(text, with_details=True)["details"]
    assert all(details[_own_id(result)]["risk_level"] == result["properties"]["severity"] for result in results)
    assert {entry["risk_level"] for entry in details.values()} == {"Critical", "High", "Medium", "Low"}, "the words, as written"
    assert details["S-1"]["risk_level"] == "Critical"


# The controls fallback's input: the shipped `risk-scores.sarif` files. Two write the singular `logicalLocation` on every result,
# one has neither location form and writes both `severity` and `security-severity`, and none has `properties.component`.
# (the sample, the number of results)
_SCORES_FILE_SAMPLES = [
    ("agentic-app/sample-report/risk-scores.sarif", 86),
    ("mobile-banking-app/sample-report/risk-scores.sarif", 31),
    ("predictive-ml-app/sample-report/risk-scores.sarif", 12),
]


@pytest.mark.parametrize("relative,count", _SCORES_FILE_SAMPLES, ids=[sample[0].split("/")[0] for sample in _SCORES_FILE_SAMPLES])
def test_a_scores_file_member_takes_its_details_from_its_own_result(relative, count):
    text = _shipped_sarif(relative)
    results = json.loads(text)["runs"][0]["results"]
    assert len(results) == count
    expected = {_own_id(result): _result_says(result) for result in results}
    assert len(expected) == count, "one result per ID"
    assert parse_sarif_member_set(text, with_scores=True, with_details=True)["details"] == expected


@pytest.mark.parametrize("relative,count,kinds", [
    ("agentic-app/sample-report/risk-scores.sarif", 86, {"external-entity", "process", "data"}),
    ("mobile-banking-app/sample-report/risk-scores.sarif", 31, {"process", "data-store"}),
], ids=["agentic-app", "mobile-banking-app"])
def test_a_scores_file_that_writes_the_singular_location_gives_every_member_its_component_and_kind(relative, count, kinds):
    """ADR-050 D8, ruled at W3: these two files write `locations[0].logicalLocation` on every result and no plural form, so before the reader took
    the singular form every one of their members read no component and no kind, and the controls planner's units held none."""
    results = json.loads(_shipped_sarif(relative))["runs"][0]["results"]
    assert len(results) == count
    assert all("logicalLocation" in r["locations"][0] and "logicalLocations" not in r["locations"][0] for r in results)
    assert not any((r.get("properties") or {}).get("component") for r in results), "so no other source names a component"
    details = parse_sarif_member_set(_shipped_sarif(relative), with_details=True)["details"]
    assert len(details) == count
    for result in results:
        logical = result["locations"][0]["logicalLocation"]
        entry = details[_own_id(result)]
        assert entry["component"] == logical["name"] and entry["kind"] == logical["kind"], _own_id(result)
    assert {entry["kind"] for entry in details.values()} == kinds, "the kind is as written: `data-store` is not mapped here"


def test_a_scores_file_that_writes_a_word_and_a_score_reads_the_word_first():
    """ADR-050 D8, ruled at W3: `predictive-ml-app`'s `risk-scores.sarif` writes `severity` and `security-severity` on all 12 results. The word comes
    first, so S-1 reads `Critical` although its score, 8.4, bands as High. A file with only a score still reads the score."""
    text = _shipped_sarif("predictive-ml-app/sample-report/risk-scores.sarif")
    results = json.loads(text)["runs"][0]["results"]
    assert len(results) == 12 and all({"severity", "security-severity"} <= set(r["properties"]) for r in results)
    details = parse_sarif_member_set(text, with_details=True)["details"]
    assert all(details[_own_id(result)]["risk_level"] == result["properties"]["severity"] for result in results)
    assert (details["S-1"]["risk_level"], next(r for r in results if _own_id(r) == "S-1")["properties"]["security-severity"]) == ("Critical", "8.4")
    only_a_score = parse_sarif_member_set(_shipped_sarif("agentic-app/sample-report/risk-scores.sarif"), with_details=True)["details"]
    assert only_a_score["S-1"]["risk_level"] == "8.2", "a score as the file writes it, not a band"


@pytest.mark.parametrize("relative", [sample[0] for sample in _DETAIL_SAMPLES] + ["agentic-app/sample-report/risk-scores.sarif"],
                         ids=[sample[0].split("/")[0] for sample in _DETAIL_SAMPLES] + ["a-scores-file"])
def test_the_default_call_returns_what_it_always_did_and_the_flag_only_adds_the_details(relative):
    text = _shipped_sarif(relative)
    scored = relative.endswith("risk-scores.sarif")
    default = parse_sarif_member_set(text, with_scores=scored)
    assert set(default) == {"members", "groups", "scores"}
    assert parse_sarif_member_set(text, with_scores=scored, with_details=False) == default
    asked = parse_sarif_member_set(text, with_scores=scored, with_details=True)
    assert set(asked) == {"members", "groups", "scores", "details", "reference_details"}
    added = ("details", "reference_details")
    assert {key: value for key, value in asked.items() if key not in added} == default, "members, groups and scores are not touched"


def test_the_unnamed_groups_of_a_shipped_sample_keep_their_shape_and_every_member_has_details():
    """`maestro-reference`'s `threats.sarif` names no group: it has three pairs of legacy peer references, each reciprocal.
    They come back as groups with a `group_id` of `None`, each with a primary and its peers, and every member has a result
    of its own, so the renderer can route the peers (D9) and pass only the named groups on (P0-3 (a))."""
    text = _shipped_sarif("maestro-reference/threats.sarif")
    got = parse_sarif_member_set(text, with_details=True)
    assert got["groups"] == [_group(None, ["T-7", "AG-7"]), _group(None, ["R-6", "AG-1"]), _group(None, ["I-7", "LLM-1"])]
    assert got["groups"] == parse_sarif_member_set(text)["groups"], "the flag leaves the groups as they were"
    assert all(member in got["details"] for group in got["groups"] for member in group["members"])
    pairs = [(group["group_id"], group["members"]) for group in got["groups"]]
    with pytest.raises(ValueError):  # the crash that P0-3 (a) found: the emitter's role assignment refuses a group with no ID
        sarif_common.correlation_assignments(pairs, got["members"])
    assert sarif_common.correlation_assignments([pair for pair in pairs if pair[0] is not None], got["members"]) == {}


def test_an_unnamed_group_beside_a_named_one_is_routable_and_only_the_named_one_goes_to_the_emitter():
    text = _sarif(_result("S-1", _correlated("CG-1", "primary", "S-1")), _result("T-2", _correlated("CG-1", "peer", "S-1")),
                  _result("E-3", related=["D-4: a peer"]), _result("D-4"), _result("R-5"))
    got = parse_sarif_member_set(text, with_details=True)
    assert got["groups"] == [_group("CG-1", ["S-1", "T-2"]), _group(None, ["E-3", "D-4"])], "the named ones first"
    assert all(member in got["details"] for group in got["groups"] for member in group["members"])
    named = [(group["group_id"], group["members"]) for group in got["groups"] if group["group_id"] is not None]
    assert set(sarif_common.correlation_assignments(named, got["members"])) == {"S-1", "T-2"}


def test_details_come_from_the_result_whichever_id_form_it_uses():
    modern = _result("S-1", {"maestro-layer": "L3", "security-severity": "8.2"}, locations=_at("Gateway", "process"),
                     message={"text": "A threat.", "markdown": "A mitigation."})
    legacy = {"ruleId": "tachi/risk/spoofing", "message": {"text": "Another threat."},
              "properties": {"id": "AGP-01", "component": "Store", "risk_level": "Low"}}
    assert _details_of(modern, legacy) == {
        "S-1": {"component": "Gateway", "threat": "A threat.", "mitigation": "A mitigation.", "risk_level": "8.2", "layer": "L3",
                "kind": "process"},
        "AGP-1": {"component": "Store", "threat": "Another threat.", "mitigation": None, "risk_level": "Low", "layer": None, "kind": None}}


@pytest.mark.parametrize("name,component,expected", [
    ("Gateway", "Store", "Gateway"), (None, "Store", "Store"), ("", "Store", "Store"), ("   ", "Store", "Store"),
    (7, "Store", "Store"), (["Gateway"], "Store", "Store"), ("Gateway", None, "Gateway"), ("Gateway", 7, "Gateway"),
    (None, None, None), ("", "", None), (7, 7, None),
])
def test_the_component_is_the_logical_location_name_else_properties_component(name, component, expected):
    logical = {} if name is None else {"name": name}
    properties = {} if component is None else {"component": component}
    result = _result("S-1", properties, locations=[{"logicalLocations": [logical]}])
    assert _details_of(result)["S-1"]["component"] == expected


@pytest.mark.parametrize("risk_level,severity,security_severity,expected", [
    # each source alone: `severity` is the word that `generate-threats-sarif.py` writes (ADR-050 D8, ruled at W3)
    ("High", None, None, "High"), (None, "Critical", None, "Critical"), (None, None, "8.2", "8.2"),
    # the order is `risk_level`, then `severity`, then `security-severity`: a word before a score, and the legacy name first
    ("High", "Critical", None, "High"), ("High", "Critical", "8.2", "High"), ("High", None, "8.2", "High"),
    (None, "Critical", "8.2", "Critical"), (None, "Low", "9.9", "Low"), (None, "Note", "0.5", "Note"),
    # a source that holds nothing falls through to the next: a blank string, or a value that isn't a string
    ("", None, "8.2", "8.2"), (3, None, "8.2", "8.2"), ("High", None, 8.2, "High"),
    ("", "Critical", None, "Critical"), ("  ", "Critical", "8.2", "Critical"), (3, "Critical", None, "Critical"),
    (None, "", "8.2", "8.2"), (None, "  ", "8.2", "8.2"), (None, 3, "8.2", "8.2"), (None, ["High"], "8.2", "8.2"),
    (None, 8.2, "7.0", "7.0"), ("", "", "7.0", "7.0"),
    (None, None, 8.2, None), (None, 8.2, None, None), (None, None, None, None), ("", None, "  ", None), ("", "  ", "", None),
])
def test_the_risk_level_is_risk_level_else_severity_else_security_severity_as_the_file_writes_it(
        risk_level, severity, security_severity, expected):
    properties = {}
    for name, value in (("risk_level", risk_level), ("severity", severity), ("security-severity", security_severity)):
        if value is not None:
            properties[name] = value
    assert _details_of(_result("S-1", properties))["S-1"]["risk_level"] == expected, "a score is not turned into a band here"


def test_a_risk_level_word_is_kept_as_written_and_a_severity_word_beats_the_score_it_disagrees_with():
    """No label is derived here (ADR-050 D8). A word comes back unstripped and in its own case, `Note` included, and the word wins
    over a score that would band differently, so a caller that labels a finding sees the file's own word."""
    assert _details_of(_result("S-1", {"severity": " critical "}))["S-1"]["risk_level"] == " critical "
    assert _details_of(_result("S-1", {"severity": "Critical", "security-severity": "8.4"}))["S-1"]["risk_level"] == "Critical"
    assert _details_of(_result("S-1", {"risk_level": "Medium", "severity": "Critical", "security-severity": "8.4"}))["S-1"]["risk_level"] == "Medium"


@pytest.mark.parametrize("parts", [
    {}, {"locations": "x"}, {"locations": []}, {"locations": [None]}, {"locations": [5]}, {"locations": [{}]}, {"locations": {"a": 1}},
    {"locations": [{"logicalLocations": "x"}]}, {"locations": [{"logicalLocations": []}]}, {"locations": [{"logicalLocations": [None]}]},
    {"locations": [{"logicalLocations": ["x"]}]}, {"locations": [{"logicalLocations": {"name": "Gateway", "kind": "process"}}]},
    # the singular form is read (below), but only as an object: any other value of it, with or without a plural form beside it, is none
    {"locations": [{"logicalLocation": "x"}]}, {"locations": [{"logicalLocation": ["Gateway"]}]},
    {"locations": [{"logicalLocation": None}]}, {"locations": [{"logicalLocation": []}]}, {"locations": [{"logicalLocation": 5}]},
    {"locations": [{"logicalLocations": [None], "logicalLocation": "x"}]}, {"locations": [{"logicalLocations": [], "logicalLocation": []}]},
    # only the first location is read, in either form
    {"locations": [{}, {"logicalLocations": [{"name": "Second", "kind": "process"}]}]},
    {"locations": [{}, {"logicalLocation": {"name": "Second", "kind": "process"}}]},
    {"message": "text"}, {"message": None}, {"message": ["text"]}, {"message": {}}, {"message": {"text": 5, "markdown": ["x"]}},
    {"message": {"text": "", "markdown": "  "}}, {"properties": ["id", "S-1"]}, {"properties": "x"},
    {"properties": {"component": ["x"], "risk_level": 3, "security-severity": 8.2, "maestro-layer": 4}},
], ids=lambda parts: json.dumps(parts)[:60])
def test_a_result_of_any_other_shape_has_no_details_and_never_raises(parts):
    """Nothing here raises, and a result that has no usable value reads as holding none. The singular `logicalLocation` is a
    usable source (below), so only a value of it that isn't an object belongs here."""
    result = dict({"partialFingerprints": {"findingId/v1": "S-1"}}, **parts)
    got = parse_sarif_member_set(_sarif(result), with_details=True)
    assert got["members"] == ["S-1"] and got["details"] == {"S-1": _NO_DETAILS}


# The logical location (ADR-050 D8, ruled at W3) is `locations[0].logicalLocations[0]`, else the singular `locations[0].logicalLocation`, which
# tachi's older scorer and controls SARIF write. It is one object either way, and the plural form wins as a whole.
_PLURAL = {"logicalLocations": [{"name": "Plural", "fullyQualifiedName": "Zone/Plural", "kind": "data"}]}
_SINGULAR = {"logicalLocation": {"name": "Singular", "fullyQualifiedName": "Zone/Singular", "kind": "process"}}


def _location_with(**members):
    """``locations`` with one entry: a physical location, as the writers give, and the given logical-location members."""
    return [dict({"physicalLocation": {"artifactLocation": {"uri": "architecture.md"}, "region": {"startLine": 1}}}, **members)]


@pytest.mark.parametrize("members,component,kind", [
    (_PLURAL, "Plural", "data"),            # each form alone
    (_SINGULAR, "Singular", "process"),
    (dict(_PLURAL, **_SINGULAR), "Plural", "data"),                         # both present: the plural form wins
    (dict(_SINGULAR, **_PLURAL), "Plural", "data"),                         # whichever order the keys stand in
    (dict(_SINGULAR, logicalLocations=[]), "Singular", "process"),          # the plural form holds no object, so the singular one is the location
    (dict(_SINGULAR, logicalLocations=None), "Singular", "process"),
    (dict(_SINGULAR, logicalLocations="x"), "Singular", "process"),
    (dict(_SINGULAR, logicalLocations=[None]), "Singular", "process"),
    (dict(_SINGULAR, logicalLocations=["x"]), "Singular", "process"),
    (dict(_SINGULAR, logicalLocations={"name": "Plural", "kind": "data"}), "Singular", "process"),  # an object, not the list the form is
    # the plural form's first entry is an object, so it is the location as a whole, even when it holds less: the singular
    # form doesn't fill in what it lacks, and a later entry of the plural list isn't read
    (dict(_SINGULAR, logicalLocations=[{"name": "Plural"}]), "Plural", None),
    (dict(_SINGULAR, logicalLocations=[{"kind": "data"}]), None, "data"),
    (dict(_SINGULAR, logicalLocations=[{}]), None, None),
    (dict(_SINGULAR, logicalLocations=[None, {"name": "Later", "kind": "data"}]), "Singular", "process"),
    (dict(_PLURAL, logicalLocation="x"), "Plural", "data"),                 # a singular form that is no object changes nothing
    (dict(_PLURAL, logicalLocation=None), "Plural", "data"),
    ({"logicalLocation": {"name": "Singular"}}, "Singular", None),          # each field as written: a missing kind is none
    ({"logicalLocation": {"kind": "data-store"}}, None, "data-store"),
    ({"logicalLocation": {"name": "  ", "kind": ""}}, None, None),          # blank is none, as for the plural form
    ({"logicalLocation": {"name": 7, "kind": ["process"]}}, None, None),
], ids=lambda value: json.dumps(value)[:70] if isinstance(value, dict) else None)
def test_the_logical_location_is_the_plural_form_else_the_singular_form(members, component, kind):
    got = _details_of(_result("S-1", locations=_location_with(**members)))["S-1"]
    assert (got["component"], got["kind"]) == (component, kind)


def test_each_form_of_the_logical_location_gives_the_same_details_as_the_other_for_the_same_object():
    """It is the same object (`name`, `fullyQualifiedName`, `kind`) in either form, so a result differs only in where the object
    stands: the reader gives the same component and kind, and the other fields don't depend on the form."""
    logical = {"name": "Gateway", "fullyQualifiedName": "Edge/Gateway", "kind": "process"}
    properties = {"maestro-layer": "L3", "severity": "High"}
    message = {"text": "A threat.", "markdown": "A mitigation."}
    plural = _result("S-1", properties, locations=_location_with(logicalLocations=[logical]), message=message)
    singular = _result("S-1", properties, locations=_location_with(logicalLocation=logical), message=message)
    both = _result("S-1", properties, locations=_location_with(logicalLocations=[logical], logicalLocation=dict(logical, name="Other")),
                   message=message)
    got = [_details_of(result)["S-1"] for result in (plural, singular, both)]
    assert got[0] == got[1] == got[2] == {"component": "Gateway", "threat": "A threat.", "mitigation": "A mitigation.",
                                          "risk_level": "High", "layer": "L3", "kind": "process"}


def test_a_singular_location_without_a_name_falls_back_to_properties_component_and_keeps_its_kind():
    result = _result("S-1", {"component": "Store"}, locations=_location_with(logicalLocation={"kind": "data-store"}))
    assert _details_of(result)["S-1"]["component"] == "Store" and _details_of(result)["S-1"]["kind"] == "data-store"
    named = _result("S-1", {"component": "Store"}, locations=_location_with(logicalLocation={"name": "Gateway"}))
    assert _details_of(named)["S-1"]["component"] == "Gateway", "the location's name comes first, in the singular form too"


def test_the_singular_location_is_read_in_either_id_form():
    """A result with only `properties.id` (the legacy member form) reads the singular location as one with `findingId/v1` does."""
    modern = _result("S-1", locations=_location_with(logicalLocation=_SINGULAR["logicalLocation"]))
    legacy = {"ruleId": "tachi/risk/spoofing", "message": {"text": "Another threat."}, "properties": {"id": "T-2"},
              "locations": _location_with(logicalLocation=_SINGULAR["logicalLocation"])}
    got = _details_of(modern, legacy)
    assert (got["S-1"]["component"], got["S-1"]["kind"]) == ("Singular", "process")
    assert (got["T-2"]["component"], got["T-2"]["kind"]) == ("Singular", "process")


def test_details_are_the_first_open_result_of_an_id_and_a_resolved_or_peer_only_member_has_none():
    gone = _result("S-1", {"baselineState": "absent"}, message={"text": "Resolved."}, locations=_at("Old"))
    first = _result("S-1", {"baselineState": "new"}, message={"text": "First."}, locations=_at("Gateway"))
    again = _result("S-1", message={"text": "Second."}, locations=_at("Other"))
    resolved_only = _result("T-2", {"baselineState": "absent"})
    referring = _result("E-3", related=["D-4: a peer with no result of its own", "T-2: a resolved one"])
    got = parse_sarif_member_set(_sarif(gone, first, again, resolved_only, referring), with_details=True)
    assert got["members"] == ["S-1", "E-3", "D-4"], "T-2 is resolved, so neither a result nor a reference"
    assert set(got["details"]) == {"S-1", "E-3"}, "D-4 is named only by a reference, so it has no entry"
    assert got["details"]["S-1"]["threat"] == "First." and got["details"]["S-1"]["component"] == "Gateway"


def test_details_come_back_as_written_so_the_renderer_checks_them_where_it_takes_them():
    """The reader escapes nothing, drops nothing and refuses nothing (P0-4): a control character in a result's text reaches
    the caller, whose intake check names the finding and the field."""
    nasty = " a | b <i> & `c` {{x}}\x1b[0m\r## Forged" + chr(0x202E) + " "
    entry = _details_of(_result("S-1", locations=_at("  Gateway | A & B  "), message={"text": nasty, "markdown": nasty}))["S-1"]
    assert entry["threat"] == nasty and entry["mitigation"] == nasty and entry["component"] == "  Gateway | A & B  "


def test_details_and_scores_can_be_asked_for_together_and_an_empty_extraction_still_raises():
    got = parse_sarif_member_set(_sarif(_result("S-1", {"composite": 8.2, "security-severity": "8.2"}, locations=_at("Gateway"))),
                                 with_scores=True, with_details=True)
    assert got["scores"]["S-1"]["composite"] == Decimal("8.2")
    assert got["details"]["S-1"]["component"] == "Gateway" and got["details"]["S-1"]["risk_level"] == "8.2"
    with pytest.raises(ValueError) as raised:
        parse_sarif_member_set(json.dumps({"runs": [{"results": []}]}), with_details=True)
    assert "no open finding" in str(raised.value) and str(raised.value).endswith("Remedy: regenerate the markdown input")


def test_details_are_fresh_objects_on_every_call():
    text = _sarif(_result("S-1", locations=_at("Gateway")), _result("T-2"))
    first, second = parse_sarif_member_set(text, with_details=True), parse_sarif_member_set(text, with_details=True)
    assert first == second and first["details"] is not second["details"] and first["details"]["S-1"] is not second["details"]["S-1"]


# =============================================================================
# Feature 374 (W2, T032): the drift forms of Section 7 (S-12, FR-E.16)
#
# The reference-set wrapper reads Section 7 under `## 7. Recommended Actions` or `## Section 7: Recommended Actions`, as a
# table or, when there is none, as the numbered list of bolded IDs that two shipped samples show. A value the form lacks is
# listed in `lacking`, so a stage can derive it from the baseline or score the finding fresh, flag it and list it (S-12(b)).
# Any other unreadable Section 7 raises, naming the file, the section, the expected forms and the remedy (S-12(c)).
# =============================================================================

_FINDING_TABLES = ("## 3. Findings\n\n| ID | Component | Threat |\n|----|-----------|--------|\n" + "\n".join(
    "| %s | Gateway | A threat |" % finding_id for finding_id in ("S-1", "T-1", "T-2", "T-3", "T-5", "E-1", "AGP-01", "LLM-1")) + "\n\n")


def _list_md(section_7, heading="## 7. Recommended Actions", tables=_FINDING_TABLES):
    """A small threats.md whose Section 7 is ``section_7``, after finding tables that a range is checked against."""
    return "# Report\n\n" + tables + heading + "\n\n" + section_7 + "\n\n## 9. Source Attribution\n\nNothing here.\n"


_LIST_SECTION = """\
### Critical Priority

1. **S-1**: Fix the first thing.
2. **T-1 + E-1**: Fix two things together.

### High Priority (within sprint)

3. **LLM-1 — A titled action**: Fix with a title.

### Medium / Low Priority

4. **T-2 through T-5**: Fix a span.
"""


def test_the_numbered_list_form_reads_ids_text_and_priority_in_s2_order():
    reference = parse_reference_set(_list_md(_LIST_SECTION), source="run/threats.md")
    assert reference["form"] == "list" and reference["resolved"] == [] and reference["duplicates"] == []
    rows = {finding["id"]: finding for finding in reference["open"]}
    assert [finding["id"] for finding in reference["open"]] == ["S-1", "T-1", "T-2", "T-3", "T-5", "E-1", "LLM-1"], \
        "S-2 order, and T-4 is not in the file's tables, so the range keeps T-2, T-3 and T-5"
    assert rows["S-1"] == {"id": "S-1", "component": "", "threat": "", "likelihood": "—", "impact": "—",
                           "risk_level": "Critical", "mitigation": "Fix the first thing.", "agentic_pattern": "none"}
    assert rows["T-1"]["mitigation"] == rows["E-1"]["mitigation"] == "Fix two things together." and rows["E-1"]["risk_level"] == "Critical"
    assert rows["LLM-1"]["risk_level"] == "High" and rows["LLM-1"]["mitigation"] == "Fix with a title.", "the bold title is dropped"
    assert rows["T-3"]["risk_level"] == "" and rows["T-3"]["mitigation"] == "Fix a span."
    assert all("delta_status" not in finding for finding in reference["open"]), "the form has no Status"


def test_what_the_list_form_lacks_is_listed_for_every_finding():
    reference = parse_reference_set(_list_md(_LIST_SECTION))
    everything = ["component", "threat", "delta_status"]
    assert reference["lacking"] == {"S-1": everything, "T-1": everything, "E-1": everything, "LLM-1": everything,
                                    "T-2": everything + ["risk_level"], "T-3": everything + ["risk_level"], "T-5": everything + ["risk_level"]}


def test_each_lacking_value_has_the_flag_that_the_closed_vocabulary_gives_it():
    """S-12(b): `input:<field>:not-in-form`, one for each value the form lacks, sorted, on each finding that lacks any."""
    reference = parse_reference_set(_list_md(_LIST_SECTION))
    assert (FORM_LACKS_CAUSE, FORM_LACKS_FLAG) == ("not-in-form", "input:%s:not-in-form")
    assert reference["flags"]["S-1"] == ["input:component:not-in-form", "input:delta_status:not-in-form", "input:threat:not-in-form"]
    assert reference["flags"]["T-3"] == ["input:component:not-in-form", "input:delta_status:not-in-form", "input:risk_level:not-in-form",
                                         "input:threat:not-in-form"]
    assert set(reference["flags"]) == set(reference["lacking"]), "the same findings"
    assert all(flags == sorted(FORM_LACKS_FLAG % name for name in reference["lacking"][finding_id]) for finding_id, flags in reference["flags"].items())
    no_status = parse_reference_set(_ref_md(["| S-1 | Gateway | A threat | High | A fix |"], header="| Finding ID | Component | Threat | Risk Level | Mitigation |\n|---|---|---|---|---|"))
    assert no_status["flags"] == {"S-1": ["input:delta_status:not-in-form"]}
    assert parse_reference_set(_ref_md([_ref_row("S-1", "NEW")]))["flags"] == {}, "a table with every column lacks nothing"


def test_the_flag_fits_the_scorers_closed_vocabulary_in_kind_field_and_cause():
    """`<kind>:<field>:<cause>`: the kind is one of the stage record's flag kinds, the field a finding-schema name (as
    `severity_band` and `remediation_sla` are), the cause kebab-case; and a finding has at most one flag for a kind and field."""
    finding_fields = {"component", "threat", "delta_status", "risk_level"}
    for sample in ("consumer-agent-app/sample-report", "predictive-ml-app/sample-report", "maestro-reference", "mobile-banking-app/sample-report"):
        for finding_id, flags in parse_reference_set(_example_threats(sample))["flags"].items():
            assert flags == sorted(flags) and len(flags) == len({flag.rsplit(":", 1)[0] for flag in flags}), finding_id
            for flag in flags:
                kind, field, cause = flag.split(":")
                assert kind in tachi_parts.COUNT_KEYS and field in finding_fields and re.fullmatch(r"[a-z]+(-[a-z0-9]+)*", cause), flag
                assert (kind, cause) == ("input", "not-in-form")


@pytest.mark.parametrize("heading", ["Critical Priority", "CRITICAL Priority (immediate action)", "### high priority", "MEDIUM Priority (next quarter)",
                                     "LOW Priority (backlog)"])
def test_a_subheading_that_names_one_band_gives_that_risk_level(heading):
    text = _list_md("### %s\n\n1. **S-1**: Fix.\n" % heading.lstrip("# "))
    assert parse_reference_set(text)["open"][0]["risk_level"] == heading.lstrip("# ").split()[0].capitalize()


@pytest.mark.parametrize("heading", ["Medium / Low Priority", "High-impact fixes (low effort)", "Notes", "Quick wins"])
def test_a_subheading_that_names_no_band_or_several_gives_no_risk_level(heading):
    reference = parse_reference_set(_list_md("### %s\n\n1. **S-1**: Fix.\n" % heading))
    assert reference["open"][0]["risk_level"] == "" and "risk_level" in reference["lacking"]["S-1"]


@pytest.mark.parametrize("heading", ["## 7. Recommended Actions", "## Section 7: Recommended Actions", "## 7. Recommended Actions (Prioritized)",
                                     "## Section 7: Recommended Actions (Prioritized)", "### 7. Recommended Actions", "## Section 7. Recommended Actions"])
def test_section_7_is_read_under_each_heading_for_a_list_and_for_a_table(heading):
    list_reference = parse_reference_set(_list_md("1. **S-1**: Fix.\n2. **T-1**: Fix.\n", heading=heading))
    assert (list_reference["form"], [f["id"] for f in list_reference["open"]]) == ("list", ["S-1", "T-1"])
    table_reference = parse_reference_set(_ref_md([_ref_row("S-1", "NEW"), _ref_row("T-1", "UPDATED")], heading=heading))
    assert (table_reference["form"], [f["id"] for f in table_reference["open"]]) == ("table", ["S-1", "T-1"])
    assert [f["delta_status"] for f in table_reference["open"]] == ["NEW", "UPDATED"] and table_reference["lacking"] == {}


@pytest.mark.parametrize("bold,ids", [
    ("S-1", ["S-1"]), ("S-1 + T-1", ["S-1", "T-1"]), ("S-1+T-1+E-1", ["S-1", "T-1", "E-1"]), ("T-2 through T-5", ["T-2", "T-3", "T-5"]),
    ("T-2 through T-2", ["T-2"]), ("S-1 — A title", ["S-1"]), ("S-1 – A title", ["S-1"]), ("S-1 - A title", ["S-1"]),
    ("S-1 + T-1 — A title", ["S-1", "T-1"]), ("T-2 through T-5 — A title", ["T-2", "T-3", "T-5"]), ("AGP-01", ["AGP-01"]),
])
def test_the_three_spellings_of_the_bold_text_and_an_optional_title(bold, ids):
    reference = parse_reference_set(_list_md("1. **%s**: Fix.\n" % bold))
    assert sorted(f["id"] for f in reference["open"]) == sorted(ids)
    assert all(f["mitigation"] == "Fix." for f in reference["open"])


def test_a_range_is_kept_to_the_ids_the_files_tables_list_and_never_to_a_resolved_one():
    tables = _FINDING_TABLES + "## 4c. Resolved Findings\n\n| ID | Component | Threat | Last Risk Level | Resolution Reason |\n|---|---|---|---|---|\n| T-3 | Old | Gone | High | Fixed |\n\n"
    reference = parse_reference_set(_list_md("1. **T-1 through T-5**: Fix.\n", tables=tables))
    assert [f["id"] for f in reference["open"]] == ["T-1", "T-2", "T-5"], "T-3 is resolved and T-4 is in no table"
    assert [f["id"] for f in reference["resolved"]] == ["T-3"]


def test_an_id_the_list_names_twice_is_one_finding_and_the_first_item_wins():
    reference = parse_reference_set(_list_md("1. **S-1**: First.\n2. **S-1 + T-1**: Second.\n3. **AGP-01**: Third.\n4. **AGP-1**: Fourth.\n"))
    assert [(f["id"], f["mitigation"]) for f in reference["open"]] == [("S-1", "First."), ("T-1", "Second."), ("AGP-01", "Third.")]
    assert reference["duplicates"] == ["S-1", "AGP-1"]
    assert sorted(reference["lacking"]) == ["AGP-1", "S-1", "T-1"], "the lacking map is keyed by canonical ID"


def test_only_a_numbered_item_counts_and_an_indented_line_is_a_continuation():
    section = ("Some prose before the list.\n\n1. **S-1**: Fix it\n   and then keep going.\n    1. a sub-item that is not bold\n\n"
               "- a bullet note\n\n2. **T-1**: Fix.\n\n---\n")
    assert [f["id"] for f in parse_reference_set(_list_md(section))["open"]] == ["S-1", "T-1"]


def test_a_table_wins_over_a_list_in_the_same_section_and_a_list_item_never_turns_into_a_row():
    mixed = _list_md("| Finding ID | Component | Threat | Risk Level | Mitigation |\n|---|---|---|---|---|\n| S-1 | G | T | High | Fix |\n\n1. **T-1**: List.\n")
    reference = parse_reference_set(mixed)
    assert (reference["form"], [f["id"] for f in reference["open"]]) == ("table", ["S-1"])


@pytest.mark.parametrize("section,problem", [
    ("1. S-1: not bold.\n", "has a numbered item that doesn't start with a bolded finding ID (line {0})"),
    ("1. **Note**: not an ID.\n", "names 'Note', which is not a finding ID (line {0})"),
    ("1. **S-1 + X-9**: unknown prefix.\n", "names 'X-9', which is not a finding ID (line {0})"),
    ("1. **S-1**: ok.\n2. **T-1:** colon inside the bold.\n", "names 'T-1:', which is not a finding ID (line {1})"),
    ("1. **S-1, T-1**: comma-joined.\n", "names 'S-1, T-1', which is not a finding ID (line {0})"),
    ("1. **T-2 through E-1**: two prefixes.\n", "has a range that can't be read (line {0})"),
    ("1. **T-5 through T-2**: descending.\n", "has a range that can't be read (line {0})"),
    ("1. **T-1 through T-9999**: too wide.\n", "has a range that can't be read (line {0})"),
    ("1. **T-1 through X-9**: unknown.\n", "names 'X-9', which is not a finding ID (line {0})"),
    ("1. **E-5 through E-9**: none listed.\n", "has a range that names no finding the file's tables list (line {0})"),
    ("- **S-1**: a bullet list.\n- **T-1**: another.\n", "holds no table rows and no numbered list of bolded finding IDs"),
    ("Fix everything soon.\n", "holds no table rows and no numbered list of bolded finding IDs"),
    ("", "holds no table rows and no numbered list of bolded finding IDs"),
    ("1. **\u2014**: a dash placeholder.\n", "names '\u2014', which is not a finding ID (line {0})"),
], ids=["not-bold", "bold-not-an-id", "unknown-prefix", "colon-in-bold", "comma-joined", "two-prefixes", "descending", "too-wide", "unknown-range-end",
        "range-confirms-nothing", "bullets", "prose", "empty", "dash-placeholder"])
def test_any_other_section_7_raises_naming_the_file_the_section_the_forms_and_the_remedy(section, problem):
    """S-12(c): the run ends before any agent is dispatched. A finding is never lost without a word."""
    content = _list_md(section)
    first = content.split("\n").index(section.split("\n")[0]) + 1 if section else 0
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(content, source="run/threats.md")
    error = raised.value
    assert error.reason == "run/threats.md: Section 7 (Recommended Actions) " + problem.format(first, first + 1)
    assert "'Finding ID' column" in error.expected and "numbered list" in error.expected and "bolded finding ID" in error.expected
    assert "table form" in error.remedy and "numbered-list form" in error.remedy and "/tachi.threat-model" in error.remedy
    assert str(error) == "%s. Expected %s. Remedy: %s" % (error.reason, error.expected, error.remedy)


def test_a_range_with_no_finding_tables_to_check_it_against_raises():
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(_list_md("1. **T-2 through T-3**: Fix.\n", tables=""))
    assert "has a range, and the file has no finding tables to check it against (line 5)" in raised.value.reason, raised.value.reason


def test_a_table_section_7_that_the_old_reader_read_is_read_the_same_and_nothing_it_lacks_is_a_surprise():
    full = parse_reference_set(_ref_md([_ref_row("S-1", "NEW"), _ref_row("T-1", "UNCHANGED")]))
    assert full["form"] == "table" and full["lacking"] == {}
    no_status = parse_reference_set(_ref_md(["| S-1 | Gateway | A threat | High | A fix |"], header="| Finding ID | Component | Threat | Risk Level | Mitigation |\n|---|---|---|---|---|"))
    assert no_status["lacking"] == {"S-1": ["delta_status"]}
    bare = parse_reference_set(_ref_md(["| S-1 | High | A fix |"], header="| Finding ID | Risk Level | Mitigation |\n|---|---|---|"))
    assert bare["lacking"] == {"S-1": ["component", "threat", "delta_status"]}


def test_the_unchanged_parsers_still_say_nothing_for_a_list_form_file(capsys):
    """FR-E.16: `parse_threats_findings` is unchanged for the extractors, which rely on `[]` and its warning."""
    content = _list_md(_LIST_SECTION)
    assert parse_threats_findings(content) == []
    assert "could not find Recommended Actions table" in capsys.readouterr().err
    assert delta_status_by_id(content) == ({}, False, 0)


# ---- the shipped drift-form samples, as read-only inputs --------------------------------------------------------------

_CONSUMER_IDS = ["S-1", "S-2", "T-1", "T-2", "T-3", "R-1", "R-2", "I-1", "I-2", "I-3", "D-1", "D-2", "D-3", "E-1", "TE-1", "TE-2", "TE-3", "TE-4", "TE-5"]


def test_the_consumer_agent_app_sample_reads_as_a_list_under_a_section_7_heading():
    """`## Section 7: Recommended Actions (Prioritized)`, items `N. **ID — Title**: text` under CRITICAL, HIGH, MEDIUM and LOW."""
    reference = parse_reference_set(_example_threats("consumer-agent-app/sample-report"), source="threats.md")
    assert reference["form"] == "list" and reference["resolved"] == [] and reference["duplicates"] == []
    assert [finding["id"] for finding in reference["open"]] == _CONSUMER_IDS
    levels = {finding["id"]: finding["risk_level"] for finding in reference["open"]}
    assert levels["TE-5"] == "Critical" and levels["TE-1"] == levels["S-1"] == "High" and levels["S-2"] == "Medium" and levels["R-2"] == "Low"
    assert reference["lacking"] == {finding_id: ["component", "threat", "delta_status"] for finding_id in _CONSUMER_IDS}
    assert reference["flags"] == {finding_id: ["input:component:not-in-form", "input:delta_status:not-in-form", "input:threat:not-in-form"]
                                  for finding_id in _CONSUMER_IDS}
    rows = {finding["id"]: finding for finding in reference["open"]}
    assert rows["TE-5"]["mitigation"].startswith("implement vulnerable-population safeguards layer")
    assert rows["S-1"]["mitigation"].startswith("deploy multi-factor authentication")
    members = parse_sarif_member_set(_shipped_sarif("consumer-agent-app/sample-report/threats.sarif"))["members"]
    assert sorted(members, key=tachi_parts.finding_sort_key) == _CONSUMER_IDS, "the same 19 findings as the sample's own SARIF"


def test_the_predictive_ml_app_sample_reads_as_a_list_with_ranges_and_joined_ids():
    """`## 7. Recommended Actions (Prioritized)`: `**T-10**`, `**LLM-3 + LLM-4**` and `**T-2 through T-9**` under Critical,
    High and `Medium / Low` subheadings. Section 7 lists 37 of the file's 49 findings, and that is the reference set."""
    reference = parse_reference_set(_example_threats("predictive-ml-app/sample-report"))
    ids = [finding["id"] for finding in reference["open"]]
    assert reference["form"] == "list" and len(ids) == len(set(ids)) == 37
    for span in (["T-2", "T-3", "T-4", "T-5", "T-6", "T-7", "T-8", "T-9"], ["E-1", "E-2", "E-3", "E-4", "E-5"],
                 ["R-1", "R-2", "R-3", "R-4", "R-5", "R-6", "R-7"], ["D-1", "D-2", "D-3", "D-4", "D-5", "D-6"]):
        assert set(span) <= set(ids), span
    rows = {finding["id"]: finding for finding in reference["open"]}
    assert rows["T-10"]["risk_level"] == "Critical" and rows["S-5"]["risk_level"] == rows["T-7"]["risk_level"] == "High"
    assert rows["LLM-3"]["mitigation"] == rows["LLM-4"]["mitigation"] and rows["D-10"]["mitigation"] == rows["D-11"]["mitigation"]
    assert rows["T-10"]["source_attribution"][0] == {"taxonomy": "owasp", "id": "ML01", "relationship": "primary"}
    unleveled = sorted(finding_id for finding_id, finding in rows.items() if not finding["risk_level"])
    assert unleveled == ["D-1", "D-2", "D-3", "D-4", "D-5", "D-6", "R-1", "R-2", "R-3", "R-4", "R-5", "R-6", "R-7"], "`Medium / Low Priority`"
    assert all(names == ["component", "threat", "delta_status"] + (["risk_level"] if finding_id in unleveled else [])
               for finding_id, names in reference["lacking"].items()) and len(reference["lacking"]) == 37
    assert sum(len(flags) for flags in reference["flags"].values()) == 37 * 3 + 13, "four flags on the 13 with no risk level, three on the rest"
    absent = {"I-1", "I-2", "I-3", "I-4", "I-5", "I-6", "I-7", "S-1", "S-2", "S-3", "S-4", "T-1"}
    members = set(parse_sarif_member_set(_shipped_sarif("predictive-ml-app/sample-report/threats.sarif"))["members"])
    assert members == set(ids) | absent and not (absent & set(ids)), "the other 12 of the file's 49 findings are not in its Section 7"


def test_the_maestro_reference_sample_is_a_table_without_a_status_column_and_lists_one_finding_twice():
    reference = parse_reference_set(_example_threats("maestro-reference"))
    assert reference["form"] == "table" and reference["duplicates"] == ["I-17"] and len(reference["open"]) == 110
    assert set(tuple(names) for names in reference["lacking"].values()) == {("delta_status",)} and len(reference["lacking"]) == 110


def test_the_shipped_table_samples_with_every_column_lack_nothing():
    for relative in ("agentic-app", "web-app", "microservices"):
        reference = parse_reference_set(_example_threats(relative))
        assert reference["form"] == "table" and reference["lacking"] == {}, relative


# =============================================================================
# Feature 374 (W2, T057): the controls file in K8's corrected format and in the pre-fix format (FR-K8.1, FR-K8.2)
#
# Both parse to the same rows. K8's one Section 2 schema adds MAESTRO Layer and Control Category to the pre-fix columns
# (CF is in both), and the parser reads each by header name, per band table. A row only gains keys.
# =============================================================================

# id, CF, component, MAESTRO layer, control category, threat, inherent, inherent band, control status, residual, residual band
_CONTROL_ROWS = [
    ("T-1", "—", "API Gateway", "L4 — Deployment and Infrastructure", "Rate Limiting", "A denial of service threat", "7.5", "High",
     "No Control Found", "7.5", "High"),
    ("S-2", "CF", "Auth Service", "L3 — Agent Frameworks", "Authentication", "A spoofing threat", "9.1", "Critical",
     "Partial Control", "5.5", "Medium"),
    ("E-3", "—", "Admin UI", "L7 — Agent Ecosystem", "Access Control", "An elevation threat", "6.0", "Medium",
     "Control Found", "3.0", "Low"),
]
_PREFIX_HEADER = ["Threat ID", "CF", "Component", "Threat", "Inherent Score", "Inherent Severity", "Control Status", "Residual Score", "Residual Severity"]
_K8_HEADER = ["Threat ID", "CF", "Component", "MAESTRO Layer", "Threat", "Inherent Score", "Inherent Severity", "Control Status",
              "Control Category", "Residual Score", "Residual Severity"]
_ROW_FIELDS = ["Threat ID", "CF", "Component", "MAESTRO Layer", "Control Category", "Threat", "Inherent Score", "Inherent Severity",
               "Control Status", "Residual Score", "Residual Severity"]


def _control_table(header, rows):
    cells = lambda values: "| " + " | ".join(values) + " |"  # noqa: E731
    named = [dict(zip(_ROW_FIELDS, row)) for row in rows]
    return "\n".join([cells(header), cells(["---"] * len(header))] + [cells([row[name] for name in header]) for row in named])


def _controls_md(header, rows=_CONTROL_ROWS, omit_empty_bands=False, tail=""):
    """A compensating-controls.md with ``header`` for every band table. The pre-fix file lists all four bands."""
    by_band = {band: [row for row in rows if row[10] == band] for band in ("Critical", "High", "Medium", "Low")}
    sections = []
    for band, in_band in by_band.items():
        if not in_band and omit_empty_bands:
            continue
        sections.append("### %s Residual Severity\n\n%s\n" % (band, _control_table(header, in_band)))
    return ("---\nschema_version: \"1.0\"\n---\n\n# Compensating Controls Report\n\n## 1. Executive Summary\n\n"
            "**3** threats analyzed\n\n**Risk Reduction**: 22.6 inherent -> 16.0 residual (**29.2%** reduction)\n\n"
            "**Coverage Distribution:**\n\n| Status | Count | Percentage |\n|---|---|---|\n| Control Found | 1 | 33% |\n"
            "| Partial Control | 1 | 33% |\n| No Control Found | 1 | 33% |\n\n---\n\n## 2. Coverage Matrix\n\n" + "\n".join(sections) +
            "\n### Summary Statistics\n\n| Residual Severity | Count | Percentage |\n|---|---|---|\n| High | 1 | 33% |\n\n---\n\n"
            "## 3. Control Details\n\n### Authentication\n\n#### CTRL-1 — Token validation\n\n"
            "**Category**: Authentication | **Status**: Found | **Effectiveness**: Medium\n\n**Detected in**: `src/auth.py:12`\n\n"
            "**Threats Mitigated by This Control**:\n\n| Threat ID | Component | Threat | Inherent Score |\n|---|---|---|---|\n"
            "| S-2 | Auth Service | A spoofing threat | 9.1 |\n\n---\n\n## 4. Recommendations\n\nActionable recommendations.\n\n"
            "### Critical / High Risk Gaps\n\n#### 1. S-2 — Auth Service (Composite: 9.1, Critical)\n\n**Current Status**: Partial Control\n\n"
            "**What to Implement**: Harden the token check.\n\n**Where to Implement**: `src/auth.py`\n\n**Effort Estimate**: Medium\n\n"
            "#### 2. T-1 — API Gateway (Composite: 7.5, High)\n\n**Current Status**: No Control Found\n\n"
            "**What to Implement**: Add a rate limit.\n\n**Effort Estimate**: Low\n\n---\n\n## 5. Residual Risk Summary\n\nText.\n" + tail)


_K8_SECTION_7 = ("\n## 7. Analysis Integrity\n\n### Input Issues\n\nNone.\n\n### Assessment Inputs\n\n| ID | Field | Value |\n|---|---|---|\n"
                 "| S-2 | control_status | partial |\n")
_NEW_CONTROL_KEYS = ("maestro_layer", "control_category")


def _without_k8_cells(result):
    return dict(result, findings=[{key: value for key, value in finding.items() if key not in _NEW_CONTROL_KEYS} for finding in result["findings"]])


def test_a_controls_file_in_either_format_parses_to_the_same_rows():
    pre_fix = parse_compensating_controls_md(_controls_md(_PREFIX_HEADER))
    corrected = parse_compensating_controls_md(_controls_md(_K8_HEADER, omit_empty_bands=True, tail=_K8_SECTION_7))
    assert [f["id"] for f in pre_fix["findings"]] == ["T-1", "S-2", "E-3"], "by residual band: High, Medium, Low"
    assert _without_k8_cells(corrected) == _without_k8_cells(pre_fix), "the same findings, totals, matrix, controls and recommendations"
    by_id = {finding["id"]: finding for finding in corrected["findings"]}
    assert by_id["S-2"]["recommendation"] == "Harden the token check." and by_id["T-1"]["recommendation"] == "Add a rate limit."
    assert by_id["E-3"]["recommendation"] == "" and by_id["S-2"]["status_class"] == "partial"
    assert pre_fix["controls"] == corrected["controls"] and len(corrected["controls"]) == 1


def test_the_corrected_format_adds_maestro_layer_and_control_category_and_the_pre_fix_format_leaves_them_empty():
    corrected = {f["id"]: f for f in parse_compensating_controls_md(_controls_md(_K8_HEADER))["findings"]}
    pre_fix = {f["id"]: f for f in parse_compensating_controls_md(_controls_md(_PREFIX_HEADER))["findings"]}
    for row in _CONTROL_ROWS:
        assert corrected[row[0]]["maestro_layer"] == row[3] and corrected[row[0]]["control_category"] == row[4]
        assert pre_fix[row[0]]["maestro_layer"] == "" and pre_fix[row[0]]["control_category"] == ""


@pytest.mark.parametrize("order", [
    ["Threat ID", "CF", "Component", "MAESTRO Layer", "Threat", "Inherent Score", "Inherent Severity", "Control Status", "Control Category",
     "Residual Score", "Residual Severity"],
    ["Control Category", "MAESTRO Layer", "Threat ID", "Component", "Threat", "CF", "Inherent Score", "Inherent Severity", "Control Status",
     "Residual Score", "Residual Severity"],
], ids=["the-agent-spec-order", "another-order"])
def test_the_columns_are_read_by_header_name_wherever_they_sit(order):
    findings = {f["id"]: f for f in parse_compensating_controls_md(_controls_md(order))["findings"]}
    assert findings["S-2"]["maestro_layer"] == "L3 — Agent Frameworks" and findings["S-2"]["control_category"] == "Authentication"
    assert findings["S-2"]["carried_forward"] is True and findings["T-1"]["carried_forward"] is False
    assert findings["T-1"]["component"] == "API Gateway" and findings["T-1"]["residual_severity"] == "High"


@pytest.mark.parametrize("header", ["MAESTRO Layer.", "maestro layer", "MAESTRO  Layer", "**MAESTRO Layer**"])
def test_the_added_headers_are_matched_the_way_the_other_aliases_are(header):
    table = ("### High Residual Severity\n\n| Threat ID | %s | Control Category. | Threat | Inherent | Status | Residual |\n|---|---|---|---|---|---|---|\n"
             "| T-1 | L1 | Encryption | A threat | 7.5 | No Control Found | 7.5 |\n" % header)
    (finding,) = parse_compensating_controls_md("## 2. Coverage Matrix\n\n" + table)["findings"]
    assert (finding["maestro_layer"], finding["control_category"]) == ("L1", "Encryption")


@pytest.mark.parametrize("cell,carried", [("CF", True), ("cf", True), ("**CF**", True), (" CF ", True), ("—", False), ("-", False), ("", False),
                                          ("Y", False), ("carried", False), ("CF*", False)])
def test_the_cf_marker_is_a_carried_forward_row_only_when_the_cell_is_cf(cell, carried):
    table = ("### High Residual Severity\n\n| Threat ID | CF | Component | Threat | Inherent | Status | Residual |\n|---|---|---|---|---|---|---|\n"
             "| T-1 | %s | API | A threat | 7.5 | No Control Found | 7.5 |\n" % cell)
    (finding,) = parse_compensating_controls_md("## 2. Coverage Matrix\n\n" + table)["findings"]
    assert finding["carried_forward"] is carried


def test_a_table_with_no_cf_column_has_no_carried_rows():
    table = "### High Residual Severity\n\n| Threat ID | Component | Threat | Inherent | Status | Residual |\n|---|---|---|---|---|---|\n| T-1 | API | A threat | 7.5 | No Control Found | 7.5 |\n"
    (finding,) = parse_compensating_controls_md("## 2. Coverage Matrix\n\n" + table)["findings"]
    assert finding["carried_forward"] is False and finding["maestro_layer"] == ""


def test_a_drifted_file_that_mixes_the_two_schemas_between_bands_reads_each_table_by_its_own_header():
    """The drift K8 removes: before the fix, one file's band tables could carry different columns."""
    rows = _CONTROL_ROWS
    high_and_medium = _controls_md(_PREFIX_HEADER).replace(
        _control_table(_PREFIX_HEADER, [row for row in rows if row[10] == "Medium"]), _control_table(_K8_HEADER, [row for row in rows if row[10] == "Medium"]))
    findings = {f["id"]: f for f in parse_compensating_controls_md(high_and_medium)["findings"]}
    assert findings["S-2"]["control_category"] == "Authentication" and findings["T-1"]["control_category"] == ""
    assert _without_k8_cells(parse_compensating_controls_md(high_and_medium)) == _without_k8_cells(parse_compensating_controls_md(_controls_md(_PREFIX_HEADER)))


def test_an_empty_band_table_and_an_omitted_band_heading_read_the_same():
    kept = parse_compensating_controls_md(_controls_md(_K8_HEADER))
    omitted = parse_compensating_controls_md(_controls_md(_K8_HEADER, omit_empty_bands=True))
    assert kept == omitted and "### Critical Residual Severity" in _controls_md(_K8_HEADER) and "### Critical Residual Severity" not in _controls_md(_K8_HEADER, omit_empty_bands=True)


def test_the_corrected_formats_section_7_and_its_group_headings_change_nothing():
    plain = parse_compensating_controls_md(_controls_md(_K8_HEADER))
    with_integrity = parse_compensating_controls_md(_controls_md(_K8_HEADER, tail=_K8_SECTION_7))
    assert plain == with_integrity


def test_the_extractors_controls_readers_give_the_same_report_data_for_both_formats(extract_report_data):
    """Tier 1 reads the controls file through the parser, so the PDF's findings, recommendations and roadmap are the same."""
    outputs = []
    for header, md in ((_PREFIX_HEADER, _controls_md(_PREFIX_HEADER)), (_K8_HEADER, _controls_md(_K8_HEADER, omit_empty_bands=True, tail=_K8_SECTION_7))):
        data = parse_compensating_controls_md(md)
        findings = data["findings"]
        extract_report_data._apply_recommendation_fallback(findings, "")
        outputs.append({
            "section_4": extract_report_data._section4_has_content(md),
            "typst": [extract_report_data._format_finding(finding, 1) for finding in findings],
            "roadmap": extract_report_data.build_remediation_actions(findings, 1, cc_data=data),
            "controls": data["controls"], "matrix": data["coverage_matrix"], "summary": data["coverage_summary"], "severity": data["severity"]})
    assert outputs[0] == outputs[1]
    assert outputs[0]["section_4"] is True and len(outputs[0]["typst"]) == 3
    assert [action["recommendation"] for action in outputs[0]["roadmap"]] == [
        "Add a rate limit.", "Harden the token check.", extract_report_data.REC_PLACEHOLDER], "the §4 blocks joined their findings"


def test_every_shipped_controls_file_reads_as_the_pre_fix_format():
    paths = sorted((REPO_ROOT / "examples").rglob("compensating-controls.md"))
    assert len(paths) == 5
    for path in paths:
        findings = parse_compensating_controls_md(path.read_text(encoding="utf-8"))["findings"]
        assert findings and all(f["maestro_layer"] == f["control_category"] == "" and f["carried_forward"] is False for f in findings), path.parent.name


# =============================================================================
# Feature 374 (W2, T143): the controls file's persisted inputs, parse_controls_assessment_inputs (AR-T3)
#
# `### Assessment Inputs` holds each finding's whole controls result as `| ID | Field | Value |` rows (contracts/
# module-signatures.md): one row per value that exists, the field a dotted address (`evidence.0.summary`), each value
# escaped on write by D3's table-cell rule. The reader decodes it once, checks the closed values, and returns the
# items, so a carried result is escaped once per render and reads back byte for byte.
# =============================================================================

_RATINGS = {"coverage": "High", "configuration": "Medium", "currency": "Low", "completeness": "High"}

_PARTIAL_ITEM = {
    "control_status": "partial", "control_category": "input-validation", "confidence": "Medium", "carried_forward": False,
    "evidence": [
        {"file": "src/validate.py", "line": 42, "language": "python",
         "snippet": "if a < b && c > d:\n    run(\"x|y\")  # `tick` & {{7*7}}",
         "summary": "Checks a < b and a | b only",
         "assessment": {name: {"rating": rating, "rationale": "The %s check is {{count:evidence}} deep, &lt; kept" % name}
                        for name, rating in _RATINGS.items()}},
        {"file": "src/forms/parse.ts", "line": 7, "language": "typescript", "snippet": "const ok = a>b;", "summary": "A second place"},
    ],
    "matrix_row": "| S-2 | CF | Auth Service | L3 — Agent Frameworks | A <threat> | {{score:inherent}} | {{band:inherent}} | Partial Control | "
                  "input-validation | {{score:residual}} | {{band:residual}} |",
    "recommendation_body": "**What to Implement**: Validate `a` and `b`.\nAnd escape the | character, keeping &amp; as written.\n\n"
                           "**Effort Estimate**: Low",
}
_MISSING_ITEM = {
    "control_status": "missing", "control_category": "authentication", "confidence": None, "carried_forward": True, "evidence": [],
    "matrix_row": "| T-1 | — | API | L1 | A threat | {{score:inherent}} | {{band:inherent}} | No Control Found | authentication | "
                  "{{score:residual}} | {{band:residual}} |",
    "recommendation_body": "**What to Implement**: Add one.",
}
_FOUND_ITEM = {
    "control_status": "found", "control_category": "csp-security-headers", "confidence": "High", "carried_forward": False,
    "evidence": [{"file": "web/headers.py", "line": 3, "language": "python", "snippet": "set_csp()", "summary": "A CSP header"}],
    "matrix_row": "| E-3 | — | Web | L2 | A threat | {{score:inherent}} | {{band:inherent}} | Control Found | csp-security-headers | "
                  "{{score:residual}} | {{band:residual}} |",
    "recommendation_body": None,
}
_PERSISTED = {"S-2": _PARTIAL_ITEM, "T-1": _MISSING_ITEM, "E-3": _FOUND_ITEM}


def _addressed_values(item):
    """The (field address, text, kept slots?) of every value that exists, in the payload's key order."""
    out = []
    for name in ("control_status", "control_category", "confidence", "carried_forward"):
        value = item[name]
        if value is not None:
            out.append((name, ("true" if value else "false") if name == "carried_forward" else value, False))
    for index, entry in enumerate(item["evidence"]):
        for name in ("file", "line", "language", "snippet", "summary"):
            out.append(("evidence.%d.%s" % (index, name), str(entry[name]), False))
        for dimension in tachi_parts.ASSESSMENT_DIMENSIONS if "assessment" in entry else ():
            out.append(("evidence.%d.assessment.%s.rating" % (index, dimension), entry["assessment"][dimension]["rating"], False))
            out.append(("evidence.%d.assessment.%s.rationale" % (index, dimension), entry["assessment"][dimension]["rationale"], True))
    out.append(("matrix_row", item["matrix_row"], True))
    if item["recommendation_body"] is not None:
        out.append(("recommendation_body", item["recommendation_body"], False))
    return out


def _persisted_table(items, order=None, spelling=None):
    """What a renderer writes: rows in S-2 order of ID, then the payload's key order, each value escaped for a cell."""
    ids = order or sorted(items, key=tachi_parts.finding_sort_key)
    rows = ["| ID | Field | Value |", "|----|-------|-------|"]
    for finding_id in ids:
        for field, text, keep in _addressed_values(items[finding_id]):
            rows.append("| %s | %s | %s |" % ((spelling or {}).get(finding_id, finding_id), field, tachi_parts.escape_cell(text, keep_slots=keep)))
    return "\n".join(rows) + "\n"


def _controls_with_inputs(table, heading="### Assessment Inputs"):
    return "## 6. Methodology\n\nText.\n\n## 7. Analysis Integrity\n\n### Input Issues\n\nNone.\n\n" + heading + "\n\n" + table + "\n"


def test_the_persisted_inputs_read_back_each_controls_item_as_it_was_written():
    read = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table(_PERSISTED)))
    assert read["errors"] == []
    assert list(read["inputs"]) == ["S-2", "T-1", "E-3"], "S-2 order: the S prefix, then T, then E"
    for finding_id, item in _PERSISTED.items():
        assert read["inputs"][finding_id] == item, finding_id
    assert list(read["inputs"]["S-2"]) == ["control_status", "control_category", "confidence", "carried_forward", "evidence", "matrix_row",
                                           "recommendation_body"], "the payload's key order, without finding_id"


def test_a_carried_value_is_written_the_same_bytes_again_so_escaping_never_compounds():
    """AR-T3, D16: an UNCHANGED result whose evidence holds `&lt;` and `|` is carried across two runs byte for byte."""
    first = _persisted_table(_PERSISTED)
    second = _persisted_table(parse_controls_assessment_inputs(_controls_with_inputs(first))["inputs"])
    assert second == first
    third = _persisted_table(parse_controls_assessment_inputs(_controls_with_inputs(second))["inputs"])
    assert third == first
    assert "&amp;lt;" in first and "&#124;" in first and "&#10;" in first, "the carried text holds references of its own"
    snippet = parse_controls_assessment_inputs(_controls_with_inputs(first))["inputs"]["S-2"]["evidence"][0]["snippet"]
    assert snippet == _PARTIAL_ITEM["evidence"][0]["snippet"] and "a < b && c > d" in snippet and "{{7*7}}" in snippet


def test_narrative_and_matrix_row_slots_survive_and_a_value_is_never_decoded_twice():
    item = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table(_PERSISTED)))["inputs"]["S-2"]
    assert "{{score:inherent}}" in item["matrix_row"] and "{{band:residual}}" in item["matrix_row"]
    assert item["evidence"][0]["assessment"]["coverage"]["rationale"] == "The coverage check is {{count:evidence}} deep, &lt; kept"
    assert item["recommendation_body"].count("&amp;") == 1, "an `&amp;` the agent wrote stays one"


def test_a_value_may_hold_every_character_the_cell_escape_covers():
    nasty = "a & b < c > d | e ` f {{ g }} {{{score:x}}\nsecond & line # not a heading"
    item = dict(_FOUND_ITEM, evidence=[dict(_FOUND_ITEM["evidence"][0], summary=nasty, snippet=nasty)])
    read = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table({"E-3": item})))
    assert read["errors"] == [] and read["inputs"]["E-3"] == item


def test_a_pre_1_1_file_has_no_persisted_inputs():
    for text in ("", "# Report\n\n## 2. Coverage Matrix\n\n| Threat ID | CF |\n|---|---|\n| T-1 | — |\n", _controls_md(_PREFIX_HEADER),
                 _controls_md(_K8_HEADER, tail=_K8_SECTION_7.replace("### Assessment Inputs", "### Something Else"))):
        assert parse_controls_assessment_inputs(text) == {"inputs": {}, "errors": []}
    assert parse_controls_assessment_inputs(None) == {"inputs": {}, "errors": []}
    for path in sorted((REPO_ROOT / "examples").rglob("compensating-controls.md")):
        assert parse_controls_assessment_inputs(path.read_text(encoding="utf-8")) == {"inputs": {}, "errors": []}, path.parent.name


def test_a_heading_with_no_row_gives_nothing_and_the_other_parsers_leave_the_section_alone():
    assert parse_controls_assessment_inputs(_controls_with_inputs("| ID | Field | Value |\n|---|---|---|\n")) == {"inputs": {}, "errors": []}
    assert parse_controls_assessment_inputs(_controls_with_inputs("Nothing was persisted.\n")) == {"inputs": {}, "errors": []}
    persisted = _controls_md(_K8_HEADER, tail="\n## 7. Analysis Integrity\n\n### Assessment Inputs\n\n" + _persisted_table(_PERSISTED))
    assert parse_compensating_controls_md(persisted) == parse_compensating_controls_md(_controls_md(_K8_HEADER))
    assert set(parse_controls_assessment_inputs(persisted)["inputs"]) == {"T-1", "S-2", "E-3"}


def test_the_id_cell_takes_any_spelling_and_the_item_is_keyed_by_the_canonical_id():
    item = dict(_FOUND_ITEM)
    read = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table({"AGP-1": item}, spelling={"AGP-1": "AGP-01"})))
    assert list(read["inputs"]) == ["AGP-1"] and read["inputs"]["AGP-1"] == item


def test_findings_come_in_s2_order_whatever_order_the_rows_are_in():
    table = _persisted_table(_PERSISTED, order=["E-3", "T-1", "S-2"])
    assert list(parse_controls_assessment_inputs(_controls_with_inputs(table))["inputs"]) == ["S-2", "T-1", "E-3"]


@pytest.mark.parametrize("field,value,reason", [
    ("control_status", "sort-of", "control_status is not found, partial or missing"),
    ("control_category", "Authentication", "control_category is not one of the eight categories"),
    ("confidence", "Certain", "confidence is not High, Medium or Low"),
    ("carried_forward", "yes", "carried_forward is not true or false"),
    ("evidence.0.file", "/etc/passwd", "evidence.file breaks D7's relative path rule"),
    ("evidence.0.file", "a/../b.py", "evidence.file breaks D7's relative path rule"),
    ("evidence.0.file", "https://x.example/a.py", "evidence.file breaks D7's relative path rule"),
    ("evidence.0.file", "a" * 301, "evidence.file breaks D7's relative path rule"),
    ("evidence.0.line", "0", "evidence.line is not an integer of 1 or more"),
    ("evidence.0.line", "007", "evidence.line is not an integer of 1 or more"),
    ("evidence.0.line", "4.5", "evidence.line is not an integer of 1 or more"),
    ("evidence.0.line", "-3", "evidence.line is not an integer of 1 or more"),
    ("evidence.0.language", "Python 3", "evidence.language does not match the language pattern"),
    ("matrix", "x", "'matrix' is not a field of a controls item"),
    ("finding_id", "T-9", "'finding_id' is not a field of a controls item"),
    ("evidence.5.file", "a.py", "'evidence.5.file' is not a field of a controls item"),
    ("evidence.00.file", "a.py", "'evidence.00.file' is not a field of a controls item"),
    ("evidence.0.owner", "me", "'evidence.0.owner' is not a field of a controls item"),
    ("evidence.0.assessment.speed.rating", "High", "'evidence.0.assessment.speed.rating' is not a field of a controls item"),
    ("evidence.0.assessment.coverage.score", "High", "'evidence.0.assessment.coverage.score' is not a field of a controls item"),
    ("evidence.0.assessment.coverage.rating", "Great", "rating is not High, Medium or Low"),
    ("evidence..file", "a.py", "'evidence..file' is not a field of a controls item"),
    ("EVIDENCE.0.file", "a.py", "'EVIDENCE.0.file' is not a field of a controls item"),
])
def test_a_row_that_breaks_its_class_or_names_no_field_of_the_payload_is_an_error_and_its_item_is_left_out(field, value, reason, capsys):
    table = _persisted_table({"E-3": _FOUND_ITEM, "T-1": _MISSING_ITEM}).split("\n")
    at = next(index for index, row in enumerate(table) if row.startswith("| E-3 | evidence.0.summary |"))
    table[at] = "| E-3 | %s | %s |" % (field, value)
    text = _controls_with_inputs("\n".join(table))
    read = parse_controls_assessment_inputs(text)
    line = text.split("\n").index(table[at]) + 1
    assert [e["reason"] for e in read["errors"]] == [reason]
    assert read["errors"][0]["line"] == line and read["errors"][0]["row"] == table[at][:200], "the row is cut at 200 characters"
    assert list(read["inputs"]) == ["T-1"] and read["inputs"]["T-1"] == _MISSING_ITEM, "the other finding is unaffected"
    capsys.readouterr()


def test_a_row_with_a_bad_id_or_too_few_cells_is_an_error_and_a_repeated_value_spoils_its_item(capsys):
    table = _persisted_table({"E-3": _FOUND_ITEM, "T-1": _MISSING_ITEM}).rstrip("\n").split("\n") + [
        "| X-9 | control_status | found |", "| T-1 | control_status |", "| T-1 | control_status | partial |"]
    text = _controls_with_inputs("\n".join(table))
    read = parse_controls_assessment_inputs(text)
    lines = text.split("\n")
    assert [(e["row"], e["reason"]) for e in read["errors"]] == [
        ("| X-9 | control_status | found |", "names 'X-9', which is not a finding ID"),
        ("| T-1 | control_status |", "has fewer cells than the table's header"),
        ("| T-1 | control_status | partial |", "T-1 repeats the value control_status")]
    assert [e["line"] for e in read["errors"]] == [lines.index(e["row"]) + 1 for e in read["errors"]]
    assert list(read["inputs"]) == ["E-3"], "T-1 is left out"
    capsys.readouterr()


@pytest.mark.parametrize("drop,reason", [
    ("control_status", "it has no control_status row"), ("control_category", "it has no control_category row"),
    ("carried_forward", "it has no carried_forward row"), ("matrix_row", "it has no matrix_row row"),
    ("confidence", "confidence is written exactly when the status isn't missing"),
    ("recommendation_body", None),
    ("evidence.0.file", "evidence entry 0 has no file row"), ("evidence.0.summary", "evidence entry 0 has no summary row"),
])
def test_an_incomplete_item_is_left_out_with_one_error_at_its_first_row(drop, reason):
    """The part validator's rules, applied on read: a result that couldn't be a part's isn't carried. A found item has no
    recommendation_body, so dropping it changes nothing: that row doesn't exist."""
    rows = [row for row in _persisted_table({"E-3": _FOUND_ITEM}).split("\n") if not row.startswith("| E-3 | %s |" % drop)]
    read = parse_controls_assessment_inputs(_controls_with_inputs("\n".join(rows)))
    if reason is None:
        assert read["errors"] == [] and read["inputs"]["E-3"] == _FOUND_ITEM
        return
    assert list(read["inputs"]) == [] and len(read["errors"]) == 1
    assert read["errors"][0]["reason"] == "E-3: " + reason and read["errors"][0]["row"].startswith("| E-3 | ")


@pytest.mark.parametrize("items,target,extra_row,reason", [
    ({"E-3": _FOUND_ITEM}, "E-3", "| E-3 | recommendation_body | Do more. |", "recommendation_body is written exactly when the status isn't found"),
    ({"T-1": _MISSING_ITEM}, "T-1", "| T-1 | evidence.0.file | a.py |", "evidence has 1 to 5 entries for found or partial, and none for missing"),
    ({"T-1": _MISSING_ITEM}, "T-1", "| T-1 | confidence | High |", "confidence is written exactly when the status isn't missing"),
    ({"E-3": _FOUND_ITEM}, "E-3", "| E-3 | evidence.1.file | a.py |", "evidence entry 1 has no line row"),
], ids=["found-with-a-recommendation", "missing-with-evidence", "missing-with-a-confidence", "a-second-entry-with-only-a-file"])
def test_an_item_that_contradicts_its_own_status_is_left_out(items, target, extra_row, reason):
    rows = _persisted_table(items).rstrip("\n").split("\n") + [extra_row]
    read = parse_controls_assessment_inputs(_controls_with_inputs("\n".join(rows)))
    assert read["inputs"] == {} and [e["reason"] for e in read["errors"]] == ["%s: %s" % (target, reason)]
    assert read["errors"][0]["row"].startswith("| %s | " % target)


def test_a_partial_item_with_no_recommendation_is_left_out():
    rows = [row for row in _persisted_table({"S-2": _PARTIAL_ITEM}).split("\n") if "recommendation_body" not in row]
    read = parse_controls_assessment_inputs(_controls_with_inputs("\n".join(rows)))
    assert read["inputs"] == {} and [e["reason"] for e in read["errors"]] == ["S-2: recommendation_body is written exactly when the status isn't found"]


def test_evidence_entries_are_indexed_from_zero_without_a_gap_and_at_most_five():
    table = _persisted_table({"S-2": _PARTIAL_ITEM}).replace("evidence.1.", "evidence.2.")
    read = parse_controls_assessment_inputs(_controls_with_inputs(table))
    assert read["inputs"] == {} and read["errors"][0]["reason"] == "S-2: the evidence entries are not indexed from 0 without a gap"
    six = dict(_PARTIAL_ITEM, evidence=[_PARTIAL_ITEM["evidence"][1]] * 6)
    read = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table({"S-2": six})))
    assert read["inputs"] == {} and read["errors"] and all("not a field of a controls item" in e["reason"] for e in read["errors"])
    five = dict(_PARTIAL_ITEM, evidence=[_PARTIAL_ITEM["evidence"][1]] * 5)
    assert parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table({"S-2": five})))["inputs"]["S-2"] == five


def test_an_assessment_is_all_four_dimensions_or_none():
    rows = [row for row in _persisted_table({"S-2": _PARTIAL_ITEM}).split("\n") if "assessment.currency" not in row]
    read = parse_controls_assessment_inputs(_controls_with_inputs("\n".join(rows)))
    assert read["inputs"] == {} and read["errors"][0]["reason"] == "S-2: evidence entry 0 has an incomplete assessment"
    only_rating = [row for row in _persisted_table({"S-2": _PARTIAL_ITEM}).split("\n") if "assessment.coverage.rationale" not in row]
    assert parse_controls_assessment_inputs(_controls_with_inputs("\n".join(only_rating)))["inputs"] == {}


@pytest.mark.parametrize("header", ["| Finding | Field | Value |\n|---|---|---|", "| ID | Name | Value |\n|---|---|---|", "| ID | Field |\n|---|---|"])
def test_a_table_without_the_three_columns_is_one_error_and_no_input(header, capsys):
    text = _controls_with_inputs(header + "\n| T-1 | control_status | missing |\n")
    read = parse_controls_assessment_inputs(text)
    assert read["inputs"] == {} and len(read["errors"]) == 1
    assert read["errors"][0]["reason"] in ("the table has no ID, Field and Value columns", "has fewer cells than the table's header")
    capsys.readouterr()


def test_the_heading_may_stand_anywhere_and_only_the_first_table_after_it_is_read():
    elsewhere = "## 5. Notes\n\n### Assessment Inputs\n\n" + _persisted_table({"E-3": _FOUND_ITEM}) + "\n### Other\n\n| ID | Field | Value |\n|---|---|---|\n| T-1 | control_status | missing |\n"
    assert list(parse_controls_assessment_inputs(elsewhere)["inputs"]) == ["E-3"]
    assert list(parse_controls_assessment_inputs(elsewhere.replace("### Assessment Inputs", "### Assessment Inputs  "))["inputs"]) == ["E-3"]
    assert parse_controls_assessment_inputs(elsewhere.replace("### Assessment Inputs", "## Assessment Inputs")) == {"inputs": {}, "errors": []}


def test_keep_bold_keeps_the_markers_a_persisted_value_holds_and_the_default_strips_them_as_it_always_did():
    """The persisted tables hold `**What to Implement**: ...` as written, so a reader of them asks for the markers kept."""
    content = "## X\n\n| ID | **Field** | Value |\n|---|---|---|\n| S-1 | note | **bold** and &lt;b&gt; text |\n"
    assert parse_markdown_table(content, "## X") == [{"ID": "S-1", "Field": "note", "Value": "bold and <b> text"}]
    assert parse_markdown_table(content, "## X", keep_bold=True) == [{"ID": "S-1", "Field": "note", "Value": "**bold** and <b> text"}]
    assert parse_markdown_table(content, "## X", keep_bold=False) == parse_markdown_table(content, "## X")


def test_a_recommendation_body_keeps_its_bold_labels_through_the_persisted_table():
    body = parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table(_PERSISTED)))["inputs"]["S-2"]["recommendation_body"]
    assert body == _PARTIAL_ITEM["recommendation_body"] and body.startswith("**What to Implement**:") and "**Effort Estimate**: Low" in body


def test_an_empty_value_cell_is_a_value_the_writer_wrote_and_the_reader_returns_it_as_it_is():
    item = dict(_FOUND_ITEM, evidence=[dict(_FOUND_ITEM["evidence"][0], summary="")])
    assert parse_controls_assessment_inputs(_controls_with_inputs(_persisted_table({"E-3": item})))["inputs"]["E-3"] == item


# =============================================================================
# Feature 374 (W3, FX0): match_heading(outside_fences=True), a section found as a heading and never as quoted text
#
# The architect's W3 ruling on T087's observation (contracts/module-signatures.md, ADR-050 D3 "Finding a section"). A reader that a
# renderer's from-disk check or the next run relies on must not take a heading-like line of a fenced code block for a section: a
# controls evidence snippet is written raw inside a fence, and one that quotes a tachi report holds `### Assessment Inputs` and a table
# of its own. The default stays one `re.search` over the whole text, so every other caller is unchanged.
# =============================================================================

_QUOTED = r"^###\s+Assessment Inputs\s*$"  # the heading pattern that `parse_controls_assessment_inputs` uses
_HEADING_LINE = "### Assessment Inputs"
_NBSP = chr(0xA0)


def _quoting(*rows):
    return "\n".join(rows) + "\n"


# (id, the text, the 0-based line that outside_fences=True finds: the first `### Assessment Inputs` line that no fence covers)
FENCE_CASES = [
    ("no-fence", _quoting("intro", _HEADING_LINE, "tail"), 1),
    ("three-backticks", _quoting("```", _HEADING_LINE, "```", _HEADING_LINE), 3),
    ("four-backticks", _quoting("````", _HEADING_LINE, "````", _HEADING_LINE), 3),
    ("a-three-backtick-line-does-not-close-a-four-backtick-fence", _quoting("````", "```", _HEADING_LINE, "````", _HEADING_LINE), 4),
    ("a-shorter-closer-leaves-the-fence-open", _quoting("````", _HEADING_LINE, "```", _HEADING_LINE), None),
    ("a-longer-closer-closes", _quoting("```", _HEADING_LINE, "`````", _HEADING_LINE), 3),
    ("tildes", _quoting("~~~", _HEADING_LINE, "~~~", _HEADING_LINE), 3),
    ("a-tilde-line-does-not-close-a-backtick-fence", _quoting("```", "~~~", _HEADING_LINE, "```", _HEADING_LINE), 4),
    ("a-backtick-line-does-not-close-a-tilde-fence", _quoting("~~~", "```", _HEADING_LINE, "~~~", _HEADING_LINE), 4),
    ("a-fence-led-by-spaces", _quoting("   ```", _HEADING_LINE, "   ```", _HEADING_LINE), 3),
    ("a-fence-led-by-more-spaces-than-markdown-allows", _quoting("      ```", _HEADING_LINE, "      ```", _HEADING_LINE), 3),
    ("a-fence-led-by-a-tab", _quoting("\t```", _HEADING_LINE, "\t```", _HEADING_LINE), 3),
    ("a-closer-with-trailing-spaces-and-a-tab", _quoting("```", _HEADING_LINE, "```  \t", _HEADING_LINE), 3),
    ("a-closer-with-a-carriage-return", _quoting("```\r", _HEADING_LINE + "\r", "```\r", _HEADING_LINE + "\r"), 3),
    ("a-closer-with-text-after-it-does-not-close", _quoting("```", _HEADING_LINE, "``` done", _HEADING_LINE, "```", _HEADING_LINE), 5),
    ("a-closer-with-another-character-after-it-does-not-close", _quoting("```", _HEADING_LINE, "```~", _HEADING_LINE, "```", _HEADING_LINE), 5),
    ("an-info-string-after-an-opener", _quoting("```python title=x", _HEADING_LINE, "```", _HEADING_LINE), 3),
    ("a-backtick-in-the-info-string-opens-no-fence", _quoting("```a`b", _HEADING_LINE), 1),
    ("a-backtick-run-with-a-later-backtick-opens-no-fence", _quoting("```code``` and more", _HEADING_LINE), 1),
    ("a-backtick-in-a-tilde-info-string-is-fine", _quoting("~~~ a`b", _HEADING_LINE, "~~~", _HEADING_LINE), 3),
    ("a-run-of-two-opens-nothing", _quoting("``", _HEADING_LINE), 1),
    ("a-run-of-two-tildes-opens-nothing", _quoting("~~", _HEADING_LINE), 1),
    ("an-unclosed-fence-runs-to-the-end", _quoting("```", _HEADING_LINE, _HEADING_LINE), None),
    ("a-fence-led-by-another-whitespace-is-prose", _quoting(_NBSP + "```", _HEADING_LINE), 1),
    ("a-crlf-file", "intro\r\n```\r\n" + _HEADING_LINE + "\r\n```\r\n" + _HEADING_LINE + "\r\n", 4),
    ("two-fences", _quoting("```", _HEADING_LINE, "```", "~~~", _HEADING_LINE, "~~~", _HEADING_LINE), 6),
    ("no-heading", _quoting("```", "text", "```"), None),
]


def _first_heading_line(text):
    """What the default finds: the first line that is the heading, whatever fence holds it."""
    lines = text.split("\n")
    return next((index for index, line in enumerate(lines) if line.strip() == _HEADING_LINE), None)


@pytest.mark.parametrize("name,text,expected", FENCE_CASES, ids=[case[0] for case in FENCE_CASES])
def test_outside_fences_skips_every_line_of_a_fenced_block_and_the_default_is_the_one_search_it_always_was(name, text, expected):
    assert match_heading(_QUOTED, text, outside_fences=True) == expected, name
    assert match_heading(_QUOTED, text, outside_fences=False) == _first_heading_line(text), "the default finds the first line, fenced or not"
    assert match_heading(_QUOTED, text) == match_heading(_QUOTED, text, outside_fences=False)


@pytest.mark.parametrize("text", ["", "no heading\n", _HEADING_LINE, _HEADING_LINE + "\r\n", "a\n\n" + _HEADING_LINE + "  \nb\n", "x\r\ny\r\n" + _HEADING_LINE + "\r\n"],
                         ids=["empty", "none", "unterminated-line", "crlf", "trailing-spaces", "crlf-after-lines"])
def test_a_text_with_no_fence_gives_the_same_line_either_way(text):
    assert match_heading(_QUOTED, text, outside_fences=True) == match_heading(_QUOTED, text)


def test_a_fence_line_is_never_a_match_and_the_line_index_is_the_texts_own():
    text = _quoting("intro", "```", "body", "```", "## 2. After")
    assert match_heading(r"^```", text) == 1 and match_heading(r"^```", text, outside_fences=True) is None, "the fence lines are skipped, too"
    assert match_heading(r"^## 2\. After", text, outside_fences=True) == 4 == text.split("\n").index("## 2. After")
    assert parse_markdown_table(text + "\n| A | B |\n|---|---|\n| 1 | 2 |\n", start_line=match_heading(r"^## 2\. After", text, outside_fences=True)) == [{"A": "1", "B": "2"}], \
        "the index is a line index that parse_markdown_table takes as its start_line"


def test_the_keyword_is_keyword_only_and_a_bad_pattern_raises_either_way():
    with pytest.raises(TypeError):
        match_heading(_QUOTED, _HEADING_LINE, True)
    for flag in (False, True):
        with pytest.raises(re.error):
            match_heading("(", "", outside_fences=flag)


def test_a_pattern_is_tested_on_one_line_so_it_anchors_to_that_line_and_never_spans_two():
    text = _quoting("```", "x", "```", "###", "Assessment Inputs")
    assert match_heading(r"^###\s+Assessment Inputs\s*$", text) == 3, "the default's \\s runs across the line break"
    assert match_heading(r"^###\s+Assessment Inputs\s*$", text, outside_fences=True) is None


def _controls_quoting(snippet):
    """A 1.1 controls file whose Section 3 shows ``snippet`` as the evidence of one finding, in the fence that ``tachi_parts`` writes for it."""
    fence = tachi_parts.fence_for(snippet)
    return ("## 3. Evidence\n\n#### S-2\n\n**Evidence**:\n\n" + fence + "markdown\n" + snippet + "\n" + fence + "\n\n"
            + _controls_with_inputs(_persisted_table(_PERSISTED)))


_DECOY_TABLE = "| ID | Field | Value |\n|----|-------|-------|\n| E-3 | control_status | missing |"


@pytest.mark.parametrize("snippet", [_HEADING_LINE + "\n\n" + _DECOY_TABLE, "```\n" + _HEADING_LINE + "\n\n" + _DECOY_TABLE + "\n```"],
                         ids=["a-snippet-in-a-three-backtick-fence", "a-snippet-that-holds-a-fence-line-so-the-fence-is-four-backticks"])
def test_a_quoted_assessment_inputs_heading_in_section_3_does_not_stand_in_for_section_7(snippet, monkeypatch):
    text = _controls_quoting(snippet)
    assert tachi_parts.fence_for(snippet) == ("````" if "```" in snippet else "```"), "premise: the fence is the one the renderer writes"
    quoted_at = text.split("\n").index(_HEADING_LINE)
    assert match_heading(_QUOTED, text) == quoted_at < match_heading(_QUOTED, text, outside_fences=True), "premise: the default takes the quoted line"
    read = parse_controls_assessment_inputs(text)
    assert read["errors"] == []
    assert list(read["inputs"]) == ["S-2", "T-1", "E-3"] and read["inputs"] == _PERSISTED, "the real Section 7's inputs, whole"
    original = match_heading  # the mutation check: a reader that finds the heading as text reads the snippet's table, and no input survives

    def as_text(pattern, text, *, outside_fences=False):
        return original(pattern, text)

    monkeypatch.setattr("tachi_parsers.match_heading", as_text)
    mutated = parse_controls_assessment_inputs(text)
    assert mutated["inputs"] == {} and [e["reason"] for e in mutated["errors"]] == ["E-3: it has no control_category row"]


def test_a_heading_that_only_a_fenced_snippet_shows_is_no_section_and_so_is_one_after_an_unclosed_fence():
    snippet = _HEADING_LINE + "\n\n" + _DECOY_TABLE
    pre_1_1 = "## 3. Evidence\n\n```\n" + snippet + "\n```\n\n## 7. Analysis Integrity\n\nNothing was persisted.\n"
    assert parse_controls_assessment_inputs(pre_1_1) == {"inputs": {}, "errors": []}
    unclosed = "## 3. Evidence\n\n```\nA snippet that nothing closes.\n\n" + _controls_with_inputs(_persisted_table(_PERSISTED))
    assert parse_controls_assessment_inputs(unclosed) == {"inputs": {}, "errors": []}


# =============================================================================
# Feature 374 (W4, T146, FX-1): three fixes in the Section 7 reader and the controls reader
#
#   M1   (T067a)  parse_reference_set refuses a Section 7 row that has more cells than its header. A raw `|` splits the row and moves
#                 every value after it one column, and parse_markdown_table dropped the extra cell without a word, so an UNCHANGED
#                 finding read as NEW, with its risk level a word of its threat. (P1-3, W6: GFM's `\|` is no longer one of them. The
#                 reference set reads it as a pipe in its cell, through parse_markdown_table's `escaped_pipes`, and only it does.)
#   S7-1 (T068)   the Section 7 reader is linear in a whitespace run, so a line that the scanned repository writes can't stall a stage.
#   H1   (T067b)  recommendation_text is the What to Implement rule of one Section 4 block, factored out of the controls reader, so a
#                 renderer's from-disk check can derive the same text by its own route, not by the reader it checks.
# =============================================================================


# ---- M1: a row wider than its header -------------------------------------------------------------------------

def test_markdown_table_lists_the_rows_wider_than_its_header_only_when_asked(capsys):
    content = ("## 7. Recommended Actions\n\n| A | B | C |\n|---|---|---|\n| 1 | 2 | 3 |\n| 4 | 5 | 6 | 7 |\n| 8 | 9 | 10 |\n"
               "| 11 | 12 | 13 | |\n| a | b \\| c | d |\n| short | row |\n| e |  | f |\n")
    overlong, skipped = [], []
    rows = parse_markdown_table(content, "## 7. Recommended Actions", skipped=skipped, overlong=overlong)
    assert overlong == [6, 8, 9], "1-based lines of the rows with a fourth cell: a plain one, an empty trailing one and a GFM pipe"
    assert skipped == [10], "a row with fewer cells is still the skipped one, and is not a wide one"
    assert [row["A"] for row in rows] == ["1", "4", "8", "11", "a", "e"]
    assert rows[1] == {"A": "4", "B": "5", "C": "6"}, "a wide row keeps its first cells, as it always did"
    assert capsys.readouterr().err.count("skipping malformed row") == 1, "a wide row prints nothing"
    assert parse_markdown_table(content, "## 7. Recommended Actions") == rows, "the default is as it always was"


def test_a_header_cell_with_no_name_still_counts_toward_the_width_of_a_row():
    overlong = []
    parse_markdown_table("## X\n\n| A |  | C |\n|---|---|---|\n| 1 | 2 | 3 |\n| 4 | 5 | 6 | 7 |\n", "## X", overlong=overlong)
    assert overlong == [6], "the header has three cells, though one has no name"


@pytest.mark.parametrize("threat", ["Header smuggling via a | b split", "Output piped through cat \\\\| sh"],
                         ids=["raw-pipe", "raw-pipe-after-an-escaped-backslash"])
def test_reference_set_refuses_a_row_with_a_pipe_in_a_cell_instead_of_shifting_its_values(threat):
    """M1 (T067a). The row has a cell too many, so every value after the pipe moved one column: an UNCHANGED finding read as NEW, with
    part of its threat as its risk level. The run ends before any agent is dispatched, and the remedy says what works. The stop is for a
    pipe outside GitHub's ``\\|`` form: a raw one, and one after an even run of backslashes (here, one escaped backslash), which GitHub's own
    parser reads as escaped and this reader fails closed on (P2-1). P1-3 narrowed the stop to these: GitHub's ``\\|`` is a pipe in its cell
    now, and has a test of its own below."""
    row = _ref_row("T-1", "UNCHANGED", threat=threat)
    content = _ref_md([_ref_row("S-1"), row, _ref_row("T-2")])
    line = content.split("\n").index(row) + 1
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(content, source="run/threats.md")
    error = raised.value
    assert error.reason == ("run/threats.md: Section 7 (Recommended Actions) has a row with more cells than its header (line %d): "
                            "a '|' in a cell splits it, and every value after the split would shift" % line)
    assert "&#124;" in error.remedy and "/tachi.threat-model" in error.remedy and "table form" not in error.remedy
    assert "still splits" not in error.remedy, "the remedy no longer says that GFM's escaped pipe splits the row"
    assert threat not in str(error), "the error never echoes the cell"
    assert str(error) == "%s. Expected %s. Remedy: %s" % (error.reason, error.expected, error.remedy)


def test_the_remedys_spelling_of_a_pipe_reads_back_as_a_pipe_and_shifts_nothing():
    reference = parse_reference_set(_ref_md([_ref_row("S-1"), _ref_row("T-1", "UNCHANGED", threat="Output piped through cat &#124; sh")]))
    found = {finding["id"]: finding for finding in reference["open"]}["T-1"]
    assert (found["threat"], found["risk_level"], found["delta_status"], found["mitigation"]) == \
        ("Output piped through cat | sh", "High", "UNCHANGED", "A fix")


# ---- P1-3: GFM's escaped pipe in a Section 7 cell (the architect's ruling at T070; the PM moved it into PR 1, W6 Q1) -------------

_ESCAPED_PIPE_TABLE = (
    "## 7. Recommended Actions\n\n| A | B | C |\n|---|---|---|\n"
    "| 1 | a \\| b | 3 |\n"                # line 5: GFM's escaped pipe, a pipe inside the cell
    "| 4 | c \\\\| d | 6 |\n"               # line 6: an escaped backslash, then a raw pipe, so four cells (GitHub reads one cell here; this fails closed)
    "| 7 | e \\\\\\| f | 9 |\n"             # line 7: an escaped backslash, then an escaped pipe: one cell, two backslashes kept
    "| 10 | g \\* h | 12 |\n"               # line 8: another escape, no pipe in it
    "| 13 | i \\|\\| j | 15 |\n"            # line 9: two escaped pipes in a row
    "| 16 | k \\\\\\\\\\| l | 18 |\n")       # line 10: five backslashes and a pipe, an odd run, so the pipe is escaped and four backslashes stay


def test_markdown_table_reads_a_gfm_escaped_pipe_as_a_pipe_in_its_cell_only_when_asked():
    """P1-3: ``escaped_pipes`` reads a ``|`` that an odd run of backslashes ends as a pipe inside its cell, the one backslash that escapes it gone,
    as GitHub renders it (cmark-gfm's ``unescape_pipes``), and accepts nothing else (P2-1). A pipe after an even run, none included, is raw and
    splits the row, though GitHub's own parser reads one after a double backslash as escaped, so the reader is stricter there and its caller
    refuses the row. The default is as it always was: it splits at every ``|`` (NFR-1), and the reference set's Section 7 reader alone asks
    for the other reading."""
    overlong = []
    rows = parse_markdown_table(_ESCAPED_PIPE_TABLE, "## 7. Recommended Actions", overlong=overlong, escaped_pipes=True)
    assert [row["B"] for row in rows] == ["a | b", "c \\\\", "e \\\\| f", "g \\* h", "i || j", "k \\\\\\\\| l"]
    assert [row["C"] for row in rows] == ["3", "d", "9", "12", "15", "18"], "no value moved, whichever escape the row holds"
    assert overlong == [6], "only the raw pipe after an even run is a cell too many (line 6)"
    shifted = []
    legacy = parse_markdown_table(_ESCAPED_PIPE_TABLE, "## 7. Recommended Actions", overlong=shifted)
    assert shifted == [5, 6, 7, 9, 10] and legacy[0] == {"A": "1", "B": "a \\", "C": "b"}, "the default splits at the pipe of an escape, as it always has"


def test_without_a_backslash_pipe_the_two_readings_are_one_reading(capsys):
    content = ("## 7. X\n\n| ID | Threat &amp; More | Mitigation |\n|---|---|---|\n| S-1 | one &#124; two | **bold** |\n"
               "| S-2 | a\\b | a path C:\\x\\ |\n| S-3 | only two |\n| S-4 | no closing pipe | tail\n| S-5 | extra | cells | here |\n")
    readings = []
    for asked in (False, True):
        skipped, overlong, at = [], [], []
        rows = parse_markdown_table(content, "## 7. X", skipped=skipped, overlong=overlong, row_lines=at, escaped_pipes=asked)
        readings.append((rows, skipped, overlong, at))
    assert readings[0] == readings[1]
    assert readings[0][0][0] == {"ID": "S-1", "Threat & More": "one | two", "Mitigation": "bold"}
    assert readings[0][1:] == ([7, 8], [9], [5, 6, 9]), "short rows are skipped, a wide row is listed, and the rows kept are in step with their lines"


def test_a_pipe_that_ends_a_row_after_an_escaped_one_ends_it_as_it_always_did():
    content = "## 7. X\n\n| ID | Note |\n|---|---|\n| S-1 | ends in a pipe \\| |\n| S-2 | closing pipe is escaped \\|\n"
    rows = parse_markdown_table(content, "## 7. X", escaped_pipes=True)
    assert rows == [{"ID": "S-1", "Note": "ends in a pipe |"}], "a row whose last pipe is escaped has no closing pipe, so it has one cell too few, as the default says of such a row"


def test_the_header_row_is_read_by_the_rule_of_the_rows_under_it():
    content = "## X\n\n| A \\| 1 | B |\n|---|---|\n| x | y |\n"
    assert parse_markdown_table(content, "## X", escaped_pipes=True) == [{"A | 1": "x", "B": "y"}]
    skipped = []
    assert parse_markdown_table(content, "## X", skipped=skipped) == [] and skipped == [5], "the default has three header cells, so the two-cell row is short"


def test_a_line_that_is_one_long_run_of_backslashes_or_of_escaped_pipes_is_read_in_linear_time():
    """The row reader walks the pipes of a line that holds a ``\\|`` and counts the backslashes before each, so a hostile row (the planner reads a
    file that the scanned repository writes) costs a pass over its text. The bound only turns a slow pass into a failure."""
    started = time.perf_counter()
    for tail in ("|", "\\|", "x", "\\|" * 100000, "|" * 100000):
        line = "| " + "\\" * 400000 + tail + " |"
        assert parse_markdown_table("## X\n\n| A |\n|---|\n%s\n" % line, "## X", escaped_pipes=True) is not None
    assert time.perf_counter() - started < 5


@pytest.mark.parametrize("cell", ["component", "threat", "mitigation"])
def test_reference_set_reads_a_gfm_escaped_pipe_in_a_cell_as_a_pipe_and_shifts_no_value(cell):
    """P1-3. GFM, and GitHub's rendering of ``threats.md``, read ``\\|`` as a pipe inside its cell, and the threat-model contract never tells its
    writer to avoid one: a threat that quotes a shell pipeline is a plausible thing for it to write. Section 7's reader reads it so now. Every
    value after the pipe stays in its own column (the component's cell comes before the layer's, the threat's and the mitigation's after it)."""
    row = _ref_row("T-1", "UNCHANGED").replace({"component": "Gateway", "threat": "A threat", "mitigation": "A fix"}[cell], "Output piped through cat \\| sh", 1)
    reference = parse_reference_set(_ref_md([_ref_row("S-1"), row, _ref_row("T-2")]))
    found = {finding["id"]: finding for finding in reference["open"]}["T-1"]
    expected = {"component": "Gateway", "threat": "A threat", "risk_level": "High", "mitigation": "A fix", "delta_status": "UNCHANGED"}
    expected[cell] = "Output piped through cat | sh"
    assert {key: found[key] for key in expected} == expected
    assert [finding["id"] for finding in reference["open"]] == ["S-1", "T-1", "T-2"]
    assert parse_finding_layers(_ref_md([row])) == {"T-1": "L4"}, "the layer cell, which a pipe before it would have moved, is where it was"


def test_reference_set_still_refuses_a_raw_pipe_in_a_row_that_also_has_an_escaped_one():
    content = _ref_md([_ref_row("S-1"), _ref_row("T-1", "UNCHANGED", threat="cat \\| sh | tee x")])
    with pytest.raises(ReferenceSetError, match="more cells than its header"):
        parse_reference_set(content)


def test_the_extractors_reader_keeps_the_gfm_pipe_as_it_always_read_it():
    """NFR-1, ADR-050 D3: the row that the reference set reads right is, for ``parse_threats_findings`` (the report and infographic extractors and the
    populator), the row that splits at the pipe, as it always was. The option is the reference set's alone."""
    content = _ref_md([_ref_row("T-1", "UNCHANGED", threat="Output piped through cat \\| sh")])
    legacy = {finding["id"]: finding for finding in parse_threats_findings(content)}["T-1"]
    assert (legacy["threat"], legacy["risk_level"]) == ("Output piped through cat \\", "sh"), "split at the pipe: the risk level is a word of the threat"
    assert parse_reference_set(content)["open"][0]["threat"] == "Output piped through cat | sh"


def test_a_per_finding_table_keeps_its_rule_where_section_7_reads_a_gfm_pipe():
    """The per-finding tables (§3 and §4) are read as the extractors read them (NFR-1), so the same row in one of them still splits at the pipe
    and is read by the header's positions, as ``examples/agentic-app``'s §4.2 rows are, and Section 7's own row reads its layer where it is."""
    row = ["S-1", "[NEW]", "Gate \\| way", _DATA_OPS, "A threat.", "High"]
    assert parse_finding_layers(_layers_doc(_gfm(_PER_FINDING_HEADER, [row]))) == {"S-1": "way"}, "the pipe split the component cell, so the layer is the next one"
    section_7 = _section_7_table([("S-1", _DATA_OPS)]).replace("| NEW | Gateway |", "| NEW | Gate \\| way |", 1)
    assert parse_finding_layers(section_7) == {"S-1": _DATA_OPS}
    assert parse_reference_set(section_7)["open"][0]["component"] == "Gate | way"


def test_reference_set_names_the_first_five_wide_rows_and_still_refuses_a_short_row_first():
    wide = [_ref_row("S-%d" % number, threat="a | b") for number in range(1, 8)]
    content = _ref_md(wide)
    at = [content.split("\n").index(row) + 1 for row in wide]
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(content)
    assert "(line %s):" % ", ".join(str(number) for number in at[:5]) in raised.value.reason, "five lines, and the sixth and seventh are not named"
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(_ref_md([_ref_row("S-1", threat="a | b"), "| T-1 | NEW | too few cells |"]))
    assert "has a malformed row" in raised.value.reason, "the check that was there first keeps its message"


def test_every_shipped_example_still_reads_as_a_reference_set():
    """NFR-1: refusing a wide row changes no shipped example, because none has one in its Section 7."""
    paths = sorted((REPO_ROOT / "examples").rglob("threats.md"))
    assert len(paths) >= 10
    for path in paths:
        reference = parse_reference_set(path.read_text(encoding="utf-8"), source=path.relative_to(REPO_ROOT).as_posix())
        assert reference["open"], path.relative_to(REPO_ROOT).as_posix()


# ---- S7-1: a whitespace run in the Section 7 reader --------------------------------------------------------------

_EM_SPACE = chr(0x2003)
# The patterns that S7-1 replaced. Each rescans a whitespace run from every start position, and the first cell was cubic.
_OLD_SEPARATOR = re.compile(r"\s+[—–-]\s+")
_OLD_FIRST_CELL = re.compile(r"^\|\s*(?:\*\*)?(?P<cell>[^|*]*?)(?:\*\*)?\s*\|")


def _old_reading_of_a_lead(bold):
    """What the old patterns made of a bold lead that holds no range: its IDs, or the first token that isn't one, as the error shows it."""
    head = _OLD_SEPARATOR.split(bold, 1)[0].strip()
    tokens = [token.strip() for token in re.split(r"\s*\+\s*", head)]
    wrong = next((token for token in tokens if not tachi_parts.id_matches("finding", token)), None)
    return ("ids", tokens) if wrong is None else ("not an ID", repr(wrong[:40]))


def _reading_of_a_lead(bold):
    try:
        return ("ids", _ids_of_a_bolded_lead(bold, 1, "", "t.md", "Section 7", []))
    except ReferenceSetError as error:
        return ("not an ID", re.search(r"names (.*), which is not a finding ID", error.reason).group(1))


def test_the_bold_lead_reads_as_the_quadratic_patterns_read_it_over_every_short_string():
    """S7-1 changed how the dash and the plus are found, not what they find: the same IDs, or the same first token that isn't one."""
    alphabet = [" ", _NBSP, "-", "—", "+", "T", "1"]
    for length in range(6):
        for chars in itertools.product(alphabet, repeat=length):
            bold = "".join(chars)
            assert _reading_of_a_lead(bold) == _old_reading_of_a_lead(bold), repr(bold)
    rng = random.Random(374)
    pieces = ["T-1", "S-2", "AGP-01", "LLM-3", "+", " ", "  ", "\t", _NBSP, _EM_SPACE, "—", "–", "-", "--", " - ", "x", "title words"]
    for _ in range(3000):
        bold = "".join(rng.choice(pieces) for _ in range(rng.randint(1, 8)))
        assert _reading_of_a_lead(bold) == _old_reading_of_a_lead(bold), repr(bold)


@pytest.mark.parametrize("bold,ids", [
    ("T-1 — A title", ["T-1"]),
    ("T-1 – A title", ["T-1"]),
    ("T-1 - A title", ["T-1"]),
    ("T-1" + _NBSP + "—" + _NBSP + "A title", ["T-1"]),
    ("T-1\t-\tA title", ["T-1"]),
    ("T-1 - A - B", ["T-1"]),
    ("S-1 + T-1 — Two together", ["S-1", "T-1"]),
    ("S-1+T-1", ["S-1", "T-1"]),
    ("  S-1   +   T-1  ", ["S-1", "T-1"]),
], ids=["em-dash", "en-dash", "hyphen", "no-break-spaces", "tabs", "the-first-separator-wins", "joined-then-titled", "joined-without-spaces", "padded"])
def test_a_bold_lead_ends_at_the_first_dash_that_has_whitespace_on_both_sides(bold, ids):
    assert [finding["id"] for finding in parse_reference_set(_list_md("1. **%s**: Fix.\n" % bold))["open"]] == ids


@pytest.mark.parametrize("bold", ["T-1 -A title", "T-1— A title", "T-1 -- A title"], ids=["no-space-after", "no-space-before", "two-hyphens"])
def test_a_dash_without_whitespace_on_both_sides_is_no_separator_and_the_lead_is_refused(bold):
    with pytest.raises(ReferenceSetError) as raised:
        parse_reference_set(_list_md("1. **%s**: Fix.\n" % bold))
    assert "names %r, which is not a finding ID" % bold in raised.value.reason


def _old_first_id(line):
    cell = _OLD_FIRST_CELL.match(line)
    return cell.group("cell") if cell is not None and tachi_parts.id_matches("finding", cell.group("cell")) else None


def _first_id(line):
    cell = _FIRST_CELL.match(line)
    return cell.group("cell") if cell is not None else None


def test_the_first_cell_pattern_finds_the_ids_that_the_lazy_pattern_found_over_every_short_line():
    """The first cell is the ID, so the new pattern is anchored on the allow-list. Every line that the old one took an ID from, the new one
    does, and no other, whatever bold marks, whitespace or pipes surround it."""
    for length in range(7):
        for chars in itertools.product(["|", "*", " ", "T", "-", "1", "x"], repeat=length):
            line = "".join(chars)
            assert _first_id(line) == _old_first_id(line), repr(line)
    rng = random.Random(374)
    pieces = ["|", "**", "*", " ", "  ", "\t", _NBSP, "T-1", "T-01", "T-1234567", "AGP-01", "AG-3", "LLM-12", "OI-1", "X-1", "S-", "-1", "x", _EM_SPACE, "a"]
    for _ in range(10000):
        line = "".join(rng.choice(pieces) for _ in range(rng.randint(1, 10)))
        assert _first_id(line) == _old_first_id(line), repr(line)


def test_the_title_separator_holds_no_whitespace_run_and_the_first_cell_is_the_allow_list():
    assert not re.search(r"\\s[+*{]", _TITLE_SEPARATOR.pattern), "a run of whitespace around the dash is rescanned from every start position"
    assert tachi_parts.ID_PATTERNS["finding"] in _FIRST_CELL.pattern, "the cell is the allow-list, not a lazy match between two runs of whitespace"


def test_a_whitespace_run_in_a_section_7_line_is_read_in_linear_time():
    """S7-1 (T068). The sizes are the test, not a stopwatch: at these sizes each of the patterns that were replaced took tens of seconds
    (the separator and the plus split, quadratic in the run) or more (the first cell, cubic), and the linear forms read each one in a few
    milliseconds. The bound is three orders of magnitude over that, and only turns a slow pass into a failure."""
    started = time.perf_counter()
    run = " " * 60000
    with pytest.raises(ReferenceSetError) as raised:  # the lead is no ID, so the run is read by the separator and then by the plus split
        parse_reference_set(_list_md("1. **T-1" + run + "x**: Fix.\n"))
    assert "which is not a finding ID" in raised.value.reason and len(raised.value.reason) < 300
    joined = parse_reference_set(_list_md("1. **T-1" + run + "+ S-1**: Fix.\n"))
    assert [finding["id"] for finding in joined["open"]] == ["S-1", "T-1"]
    wide_line = "| " + " " * 5000 + "x\n\n"  # no table row, in a file whose Section 7 has a range, so every line is read for its first cell
    ranged = parse_reference_set(_list_md("1. **T-1 through T-3**: Fix.\n", tables=_FINDING_TABLES + wide_line))
    assert [finding["id"] for finding in ranged["open"]] == ["T-1", "T-2", "T-3"]
    assert time.perf_counter() - started < 5, "a whitespace run is no longer read in linear time"


# ---- H1: recommendation_text, the What to Implement rule of one Section 4 block --------------------------------------

_SECTION_4_BLOCK = [
    "#### 1. S-2 — Auth Service (Composite: 9.1, Critical)", "",
    "**Current Status**: Partial Control", "",
    "**What to Implement**: Harden the token check", "so it covers the refresh path &lt;too&gt;.", "",
    "**Where to Implement**: `src/auth.py`", "",
    "**Effort Estimate**: Medium", "", "---", ""]


def test_recommendation_text_reads_the_marker_line_and_the_lines_that_continue_it():
    expected = "Harden the token check so it covers the refresh path <too>."
    assert recommendation_text(_SECTION_4_BLOCK) == expected, "a block with its heading line, as a renderer slices it"
    assert recommendation_text(_SECTION_4_BLOCK[1:]) == recommendation_text(_SECTION_4_BLOCK[4:]) == expected, "and without it, or without the status"
    assert recommendation_text(["   **What to Implement**:   spaced   ", "   next   "]) == "spaced next", "each line is stripped, and the pieces join with one space"
    assert recommendation_text(tuple(_SECTION_4_BLOCK)) == expected, "any sequence of lines will do"


@pytest.mark.parametrize("stop", ["", "   ", "**Where to Implement**: x", "  **Effort Estimate**: Low", "### Next group",
                                  "#### 2. T-2 — Gateway (Composite: 7.5, High)", "---", "  ---  "],
                         ids=["blank", "spaces", "a-bold-label", "an-indented-bold-label", "a-group-heading", "a-block-heading", "a-rule", "an-indented-rule"])
def test_the_text_runs_over_the_lines_that_follow_until_one_of_the_stops(stop):
    assert recommendation_text(["**What to Implement**: one", "two", stop, "three"]) == "one two"


def test_a_list_item_a_table_row_and_a_second_level_heading_do_not_end_the_text():
    """As the reader has always done: only a blank line, a bold label, a `###` heading or a rule ends it."""
    assert recommendation_text(["**What to Implement**: one", "- two", "| three |", "1. four", "## five"]) == "one - two | three | 1. four ## five"


def test_a_block_without_a_marker_has_no_text_and_the_first_marker_wins():
    assert recommendation_text([]) == ""
    assert recommendation_text(["#### 1. T-1 — x", "**Current Status**: None"]) == ""
    assert recommendation_text(["Some words **What to Implement**: not at the start of the line"]) == ""
    assert recommendation_text(["**What to Implement**: first", "", "**What to Implement**: second"]) == "first"


def test_a_marker_with_no_text_reads_the_lines_after_it_and_every_copy_of_the_marker_in_its_line_goes():
    assert recommendation_text(["**What to Implement**:", "  the next line  "]) == "the next line"
    assert recommendation_text(["**What to Implement**:", ""]) == ""
    assert recommendation_text(["**What to Implement**: a **What to Implement**: b"]) == "a  b", "kept as the reader had it (NFR-1)"


def test_the_text_is_decoded_once_and_a_string_is_not_the_lines_of_a_block():
    assert recommendation_text(["**What to Implement**: Check &lt;a&gt; &amp;lt; &#124; b"]) == "Check <a> &lt; | b"
    with pytest.raises(TypeError):
        recommendation_text("**What to Implement**: a string would read as one-character lines")


def _section_4_blocks(text):
    """``[(ID, lines)]`` of Section 4: the lines under each ``#### n. ID —`` heading, up to the next one or the end of the section."""
    lines = text.split("\n")
    start = next(index for index, line in enumerate(lines) if re.match(r"^##\s+4\.\s+Recommendations", line)) + 1
    end = next((index for index in range(start, len(lines)) if re.match(r"^##\s+\d+\.", lines[index])), len(lines))
    heads = []
    for index in range(start, end):
        heading = re.match(r"^####\s+\d+\.\s+(\S+)\s+[—\-]", lines[index].strip())
        if heading:
            heads.append((index, heading.group(1)))
    stops = [at for at, _ in heads[1:]] + [end]
    return [(finding_id, lines[at + 1:stop]) for (at, finding_id), stop in zip(heads, stops)]


def test_recommendation_text_reads_every_shipped_controls_block_as_the_controls_reader_does():
    paths = sorted((REPO_ROOT / "examples").rglob("compensating-controls.md"))
    assert len(paths) >= 5
    texts = 0
    for path in paths:
        name, text = path.relative_to(REPO_ROOT).as_posix(), path.read_text(encoding="utf-8")
        blocks = _section_4_blocks(text)
        assert len({finding_id for finding_id, _ in blocks}) == len(blocks) > 0, "premise: each ID has one block in %s" % name
        read = {finding["id"]: finding["recommendation"] for finding in parse_compensating_controls_md(text)["findings"]}
        for finding_id, lines in blocks:
            assert recommendation_text(lines) == read[finding_id], (name, finding_id)
            texts += bool(read[finding_id])
    assert texts >= 100, "the check read over a hundred texts, so it is not vacuous"


def _controls_with_section_4(section_4):
    return ("## 2. Coverage Matrix\n\n### High Residual Severity\n\n" + _control_table(_PREFIX_HEADER, _CONTROL_ROWS) + "\n\n## 3. Control Details\n\n"
            "## 4. Recommendations\n\n" + section_4 + "\n\n## 5. Residual Risk Summary\n\nText.\n")


def test_the_controls_reader_keeps_its_rules_for_the_blocks_it_hands_to_the_helper():
    """Per block: the first marker, a heading that names no ID, a repeated ID and a marker with no text. None of this moved with H1."""
    section_4 = "\n".join([
        "**What to Implement**: Before any heading, so nobody's.", "",
        "#### 1. T-1 — Gateway (Composite: 7.5, High)", "", "**What to Implement**: First text for T-1.", "",
        "#### Notes", "", "**What to Implement**: A second marker in the same block, so it is ignored.", "",
        "#### 2. S-2 — Auth (Composite: 9.1, Critical)", "", "#### Notes", "",
        "**What to Implement**: The text for S-2, under a heading that names no ID.", "",
        "#### 3. T-1 — Gateway again (Composite: 7.5, High)", "", "**Current Status**: No marker here, so T-1 keeps its text.", "",
        "#### 4. E-3 — Admin (Composite: 6.0, Medium)", "", "**What to Implement**: The text for E-3.", "",
        "#### 5. E-3 — Admin again (Composite: 6.0, Medium)", "", "**What to Implement**:", ""])
    found = {finding["id"]: finding["recommendation"] for finding in parse_compensating_controls_md(_controls_with_section_4(section_4))["findings"]}
    assert found == {"T-1": "First text for T-1.", "S-2": "The text for S-2, under a heading that names no ID.", "E-3": ""}


# =============================================================================
# Feature 374 (W4, T146, U-1): parse_finding_layers, a finding's MAESTRO layer from ADR-050 D2's two finding-level steps
#
# T066's oracle found 368 values where a render said `Unclassified` for a layer that a v4.48.4 threat model holds. The renderers took a
# finding's layer from Section 7's cell and from its component's Section 1 cell, and every shipped threat model keeps the layer in the
# MAESTRO Layer column of the per-finding tables (§3 and §4), where v4.48.4's scorer read it. One reader now gives steps 1 and 2 to the
# scorer renderer, the controls renderer and the planner's controls unit row, and each of those modules tests the chain end to end.
#
#   precedence  Section 7's MAESTRO Layer cell, then the finding's own row in a per-finding table. A blank cell gives nothing, and the
#               first row of an ID counts. The caller goes on to the component's Section 1 cell, then `Unclassified`.
#   tables      outside code fences, with `ID` as the header's first cell and a `MAESTRO Layer` column. Rows are read as
#               parse_markdown_table reads them.
#   not applied the reference set's refusal of a row wider than its header (T067a's M1): agentic-app's §4.2 has such rows, with the
#               GFM pipe after the layer cell, and a refusal there would stop that example's render.
# =============================================================================

_FOUNDATION = "L1 — Foundation Model"
_DATA_OPS = "L2 — Data Operations"
_FRAMEWORK = "L3 — Agent Framework"
_DEPLOYMENT = "L4 — Deployment Infrastructure"
_ECOSYSTEM = "L7 — Agent Ecosystem"
_POISON = "L9 — Poison"   # a layer that no test expects: a table that must not be read holds it

_PER_FINDING_HEADER = ["ID", "Status", "Component", "MAESTRO Layer", "Threat", "Risk Level"]
_SECTION_7_HEADER = ["Finding ID", "Status", "Component", "MAESTRO Layer", "Threat", "Risk Level", "Mitigation"]


def _gfm(header, rows):
    """A GFM table: the header, a separator row and one line for each of ``rows``."""
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(row) + " |" for row in rows])


def _per_finding_table(pairs, header=_PER_FINDING_HEADER):
    """A per-finding table (§3 or §4): one row for each ``(finding ID, layer cell)``."""
    return _gfm(header, [[finding_id, "[NEW]", "Gateway", layer, "A threat.", "High"] for finding_id, layer in pairs])


def _section_7_table(pairs, heading="## 7. Recommended Actions", with_layer=True):
    """Section 7 as a table: one row for each ``(finding ID, layer cell)``, and no MAESTRO Layer column when ``with_layer`` is false."""
    header = _SECTION_7_HEADER if with_layer else [name for name in _SECTION_7_HEADER if name != "MAESTRO Layer"]
    rows = [[finding_id, "NEW", "Gateway"] + ([layer] if with_layer else []) + ["A threat.", "High", "A fix."] for finding_id, layer in pairs]
    return heading + "\n\n" + _gfm(header, rows)


def _layers_doc(*blocks):
    return "\n\n".join(blocks) + "\n"


def test_parse_finding_layers_takes_one_text_and_an_empty_one_gives_nothing():
    assert list(inspect.signature(parse_finding_layers).parameters) == ["content"]
    for text in ("", "\n", "no tables here\n", "| ID |\n", "|", "||\n|--|\n", "| ID | MAESTRO Layer |\n"):
        assert parse_finding_layers(text) == {}, repr(text)


# ---- the chain's two steps ---------------------------------------------------------------------------------------

def test_section_7s_cell_beats_a_differing_row_of_a_per_finding_table_and_a_blank_cell_asks_the_next_source():
    doc = _layers_doc("### 3.1 Spoofing (S)", _per_finding_table([("S-1", _DEPLOYMENT), ("S-2", _DEPLOYMENT), ("S-3", _DEPLOYMENT)]),
                      _section_7_table([("S-1", _DATA_OPS), ("S-2", ""), ("S-4", _FOUNDATION)]))
    layers = parse_finding_layers(doc)
    assert layers == {"S-1": _DATA_OPS, "S-2": _DEPLOYMENT, "S-3": _DEPLOYMENT, "S-4": _FOUNDATION}
    assert list(layers) == ["S-1", "S-4", "S-2", "S-3"], "Section 7's findings first, then the tables', each in row order: a stable order for a refusal that names the first"


def test_a_row_of_a_per_finding_table_gives_the_layer_when_section_7_has_no_layer_column():
    """The v4.48.x form: no layer column in Section 7 and none in Section 1, so each finding's layer is in its own §3 or §4 row."""
    doc = _layers_doc("## 3. STRIDE Threat Tables", "### 3.1 Spoofing (S)", _per_finding_table([("S-1", _DEPLOYMENT)]),
                      "## 4. AI Threat Tables", "### 4.1 Agentic Threats (AG)", _per_finding_table([("AG-1", _FOUNDATION), ("AGP-01", _FRAMEWORK)]),
                      _section_7_table([("S-1", ""), ("AG-1", ""), ("AGP-01", "")], with_layer=False))
    assert parse_finding_layers(doc) == {"S-1": _DEPLOYMENT, "AG-1": _FOUNDATION, "AGP-1": _FRAMEWORK}, "AGP-01 is AGP-1, the canonical ID"


def test_a_finding_that_no_source_gives_has_no_entry_and_the_two_blanks_give_nothing():
    doc = _layers_doc(_per_finding_table([("S-1", ""), ("S-2", "   "), ("S-3", "**  **"), ("S-4", _DATA_OPS)]),
                      _section_7_table([("S-1", ""), ("S-5", "")]))
    assert parse_finding_layers(doc) == {"S-4": _DATA_OPS}, "a blank, a space-only and a bold-only cell are no layer, and the caller's chain goes on"


def test_the_unclassified_word_is_a_layer_like_any_other_when_a_cell_says_it():
    """The chain asks whether a cell is blank, never what it says. A finding that v4.48.4 left `Unclassified` keeps that, ahead of its component's layer."""
    assert parse_finding_layers(_layers_doc(_per_finding_table([("AG-3", "Unclassified")]))) == {"AG-3": "Unclassified"}


def test_a_bold_labelled_sub_table_under_a_section_4_heading_is_read():
    """agentic-app's §4.2: a bold label, a rule or a line of prose between the tables, and a table of the same shape under each."""
    doc = _layers_doc("### 4.2 LLM Threats (LLM)", _per_finding_table([("LLM-1", _FOUNDATION)]), "---",
                      "**OI Findings (Output Integrity — OWASP LLM05:2025)**:", _per_finding_table([("OI-1", _ECOSYSTEM)]), "---",
                      "**MI Findings (Misinformation)**:", "A line of prose, then the table.", _per_finding_table([("MI-1", _ECOSYSTEM), ("MI-2", _DEPLOYMENT)]))
    assert parse_finding_layers(doc) == {"LLM-1": _FOUNDATION, "OI-1": _ECOSYSTEM, "MI-1": _ECOSYSTEM, "MI-2": _DEPLOYMENT}


@pytest.mark.parametrize("heading", ["## 7. Recommended Actions", "## 7. Recommended Actions (Prioritized)", "## Section 7: Recommended Actions",
                                     "### Section 7. Recommended Actions"])
def test_a_table_form_section_7_is_read_under_each_heading_that_the_reference_set_reads(heading):
    doc = _layers_doc(_per_finding_table([("S-1", _DEPLOYMENT)]), _section_7_table([("S-1", _DATA_OPS), ("T-2", _FOUNDATION)], heading))
    assert parse_finding_layers(doc) == {"S-1": _DATA_OPS, "T-2": _FOUNDATION}
    assert [finding["id"] for finding in parse_reference_set(doc)["open"]] == ["S-1", "T-2"], "premise: the reference set finds the same section"


def test_a_list_form_section_7_has_no_layer_cell_and_the_per_finding_tables_give_them_all():
    doc = _layers_doc(_per_finding_table([("S-1", _DEPLOYMENT), ("T-2", _FOUNDATION)]),
                      "## 7. Recommended Actions", "1. **S-1** — Add authentication\n2. **T-2** — Validate input")
    assert parse_reference_set(doc)["form"] == "list", "premise"
    assert parse_finding_layers(doc) == {"S-1": _DEPLOYMENT, "T-2": _FOUNDATION}


def test_the_first_row_of_an_id_counts_in_each_source_blank_or_not():
    """A source answers for an ID with its first row, as the reference set does (D-4) and as the renderers' ``setdefault`` loops did. A blank first
    row is that answer, so a later row of the same ID in the same source is not asked, and the next source is."""
    section_7 = _section_7_table([("S-1", _DATA_OPS), ("S-1", _FOUNDATION), ("T-2", ""), ("T-2", _FOUNDATION)])
    tables = _layers_doc(_per_finding_table([("S-1", _DEPLOYMENT), ("S-2", _DEPLOYMENT), ("T-2", _FRAMEWORK)]),
                         _per_finding_table([("S-2", _FOUNDATION), ("S-3", _FRAMEWORK), ("S-3", _DATA_OPS)]))
    assert parse_finding_layers(tables + "\n\n" + section_7) == {"S-1": _DATA_OPS, "S-2": _DEPLOYMENT, "S-3": _FRAMEWORK, "T-2": _FRAMEWORK}
    assert parse_finding_layers(_layers_doc(_per_finding_table([("S-1", ""), ("S-1", _DATA_OPS)]))) == {}, "a blank first row in the tables is the answer, too"
    assert parse_finding_layers("\n".join(["| ID | MAESTRO Layer |", "|---|---|", "| AGP-01 | %s |" % _DATA_OPS, "| AGP-1 | %s |" % _FOUNDATION])) == {"AGP-1": _DATA_OPS}, \
        "two spellings of one canonical ID are one finding"


def test_a_cell_is_stripped_unbolded_and_decoded_as_parse_markdown_table_gives_it():
    rows = [["**S-1**", "[NEW]", "Gateway", "**" + _DATA_OPS + "**", "A threat.", "High"],
            ["S-2", "[NEW]", "Gateway", "   " + _FOUNDATION + "\t", "A threat.", "High"],
            ["S-3", "[NEW]", "Gateway", "L1 &#124; A &lt;b&gt; &amp;lt; &#35; x", "A threat.", "High"],
            ["S-4&#10;", "[NEW]", "Gateway", "&#10;L4 &#10;", "A threat.", "High"]]
    layers = parse_finding_layers(_gfm(_PER_FINDING_HEADER, rows))
    assert layers == {"S-1": _DATA_OPS, "S-2": _FOUNDATION, "S-3": "L1 | A <b> &lt; # x", "S-4": "L4"}, "one decode, never two"
    assert layers["S-4"] == "L4", "whitespace that a reference decodes to at a cell's edge is stripped, as every caller's own strip did"


@pytest.mark.parametrize("first_cell", ["S-1x", "TBD", "—", "", "S-1234567", "S 1", "ID", "S-١", "s-1", "X-1", "S-1 (NEW)"])
def test_a_row_whose_first_cell_is_not_an_allow_listed_finding_id_is_ignored(first_cell):
    doc = _layers_doc(_per_finding_table([(first_cell, _POISON), ("S-2", _DATA_OPS)]))
    assert parse_finding_layers(doc) == {"S-2": _DATA_OPS}


@pytest.mark.parametrize("text", ["| ID | MAESTRO Layer |\n| S-1 | L1 |\n", "x\n| ID | MAESTRO Layer |\n\n| S-1 | L1 |\n"],
                         ids=["no-separator-row", "a-blank-line-where-the-separator-goes"])
def test_a_header_with_no_separator_row_under_it_is_no_table(text):
    assert parse_finding_layers(text) == {}


# Each of these holds a row for T-9 that a reader which ignored the header rule would take, so none of them is read.
UNREAD_TABLES = [
    ("the-phase-1-inventory", _gfm(["Component", "DFD Type", "MAESTRO Layer", "Description"], [["T-9", "Process", _POISON, "A text."]])),
    ("sections-6-risk-by-layer", _gfm(["MAESTRO Layer", "Finding Count", "Highest Severity"], [["T-9", "3", "High"]])),
    ("sections-4b-finding-id-table", _gfm(["Finding ID", "MAESTRO Layer", "Composite"], [["T-9", _POISON, "3.1"]])),
    ("a-table-with-no-layer-column", _gfm(["ID", "Component", "Threat"], [["T-9", "Gateway", "A threat."]])),
    ("an-id-column-that-is-not-first", _gfm(["Status", "ID", "MAESTRO Layer"], [["[NEW]", "T-9", _POISON]])),
    ("a-lower-case-id-header", _gfm(["id", "MAESTRO Layer"], [["T-9", _POISON]])),
    ("a-key-value-block", _gfm(["Field", "Value"], [["**id**", "T-9"], ["**maestro layer**", _POISON]])),
    ("a-header-with-no-name-in-its-first-cell", _gfm(["", "ID", "MAESTRO Layer"], [["T-9", "T-9", _POISON]])),
]


@pytest.mark.parametrize("name,table", UNREAD_TABLES, ids=[case[0] for case in UNREAD_TABLES])
def test_a_table_whose_first_header_cell_is_not_id_or_that_has_no_layer_column_is_never_read(name, table):
    doc = _layers_doc(table, _per_finding_table([("S-1", _FOUNDATION)]))
    assert parse_finding_layers(doc) == {"S-1": _FOUNDATION}, name


# ---- code fences ---------------------------------------------------------------------------------------------------

_QUOTED_TABLE = _per_finding_table([("T-9", _POISON)])
_REAL_TABLE = _per_finding_table([("S-1", _FOUNDATION)])
_AFTER_FENCE = {"S-1": _FOUNDATION}
FENCED_TABLES = [
    ("a-backtick-fence", "```\n%s\n```\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), _AFTER_FENCE),
    ("a-tilde-fence", "~~~\n%s\n~~~\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), _AFTER_FENCE),
    ("a-longer-fence-with-an-info-string", "````markdown\n%s\n````\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), _AFTER_FENCE),
    ("a-fence-led-by-spaces", "   ```\n%s\n   ```\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), _AFTER_FENCE),
    ("the-table-starts-on-the-line-after-the-closing-fence", "```\n%s\n```\n%s" % (_QUOTED_TABLE, _REAL_TABLE), _AFTER_FENCE),
    ("a-closer-of-the-other-character-leaves-the-fence-open", "```\n%s\n~~~\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), {}),
    ("a-shorter-closer-leaves-the-fence-open", "````\n%s\n```\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), {}),
    ("an-unclosed-fence-hides-every-table-after-it", "```\n%s\n\n%s" % (_QUOTED_TABLE, _REAL_TABLE), {}),
    ("a-fence-ends-the-table-it-interrupts",
     "| ID | MAESTRO Layer |\n|---|---|\n| S-1 | %s |\n```\n| S-2 | %s |\n```\n| S-3 | %s |" % (_FOUNDATION, _POISON, _POISON), _AFTER_FENCE),
]


@pytest.mark.parametrize("name,fenced,expected", FENCED_TABLES, ids=[case[0] for case in FENCED_TABLES])
def test_a_per_finding_table_inside_a_code_fence_is_not_read(name, fenced, expected):
    assert parse_finding_layers(_layers_doc("### 3.1 Spoofing (S)", fenced)) == expected
    assert parse_finding_layers(_layers_doc("### 3.1 Spoofing (S)", fenced.replace("\n", "\r\n"))) == expected, "a CRLF file reads the same"


def test_the_fence_rule_is_the_one_that_match_heading_states_and_each_line_keeps_its_own_index():
    assert list(_unfenced_lines(["a", "```", "b", "```", "c", "~~~", "d"])) == [(0, "a"), (4, "c")], "an unclosed fence covers the rest"
    assert list(_unfenced_lines([])) == []
    for _name, text, expected in FENCE_CASES:
        again = next((index for index, line in _unfenced_lines(text.split("\n")) if re.search(_QUOTED, line)), None)
        assert again == expected == match_heading(_QUOTED, text, outside_fences=True), _name


# ---- rows ----------------------------------------------------------------------------------------------------------

def test_a_long_row_is_read_by_the_headers_positions_and_a_short_row_is_skipped_without_a_word(capsys):
    table = "\n".join(["| ID | Status | Component | MAESTRO Layer | Threat | Risk Level |", "|---|---|---|---|---|---|",
                       "| S-1 | [NEW] | Gateway | %s | Output piped through cat \\| sh | High |" % _FOUNDATION,   # GFM's \| splits the Threat cell: seven cells
                       "| S-2 | [NEW] | Gateway | %s |" % _DATA_OPS,                                           # four cells: short
                       "| S-3 | [NEW] | Gateway | %s | A threat. | High |" % _DEPLOYMENT,
                       "| S-4 | [NEW] | Gateway | %s | A threat. | High | one | two |" % _FRAMEWORK])           # two cells too many
    assert parse_finding_layers(_layers_doc(table)) == {"S-1": _FOUNDATION, "S-3": _DEPLOYMENT, "S-4": _FRAMEWORK}
    assert capsys.readouterr().err == "", "this reader flags nothing: no warning for a row that it skips"


def test_a_row_with_an_extra_pipe_is_read_by_position_where_the_reference_set_refuses_it():
    """T067a's M1 belongs to ``parse_reference_set``, and P1-3 narrowed it to a raw pipe. Here the same row, in Section 7, reads by position, and
    so does a row with GFM's pipe in a per-finding table."""
    wide = _section_7_table([("S-1", _DATA_OPS), ("T-2", _FOUNDATION)]).replace("| A threat. | High | A fix. |", "| Pipes | in a threat | High | A fix. |", 1)
    with pytest.raises(ReferenceSetError, match="more cells than its header"):
        parse_reference_set(wide)
    assert parse_finding_layers(wide) == {"S-1": _DATA_OPS, "T-2": _FOUNDATION}
    tables = _layers_doc(_per_finding_table([("LLM-5", _FOUNDATION)]).replace("| A threat. |", "| Output \\| sh |"), wide)
    assert parse_finding_layers(tables) == {"LLM-5": _FOUNDATION, "S-1": _DATA_OPS, "T-2": _FOUNDATION}


def test_a_table_on_the_first_line_of_the_file_that_runs_to_its_end_and_an_indented_one_are_read():
    assert parse_finding_layers("| ID | MAESTRO Layer |\n|---|---|\n| S-1 | %s |" % _DATA_OPS) == {"S-1": _DATA_OPS}
    assert parse_finding_layers("   | ID | MAESTRO Layer |   \n   |---|---|\n   | S-1 | %s |  \n" % _DATA_OPS) == {"S-1": _DATA_OPS}, "an indented table"


def test_a_crlf_file_reads_as_the_same_file_with_lf_line_ends():
    doc = _layers_doc("### 4.1 Agentic Threats (AG)", _per_finding_table([("AG-1", _FOUNDATION), ("AG-2", "")]), _section_7_table([("AG-2", _DATA_OPS)]))
    assert parse_finding_layers(doc.replace("\n", "\r\n")) == parse_finding_layers(doc) == {"AG-2": _DATA_OPS, "AG-1": _FOUNDATION}


# ---- one pass, and the same rows as parse_markdown_table ---------------------------------------------------------

def _by_one_call_per_table(content):
    """The per-finding tables read the way the spec describes: each through ``parse_markdown_table(content, start_line=<the line before its header>)``,
    the first row of each ID, blank or not. The table's header is found by the rule that ``_per_finding_layers`` documents."""
    lines = content.split("\n")
    found = {}
    for index, line in _unfenced_lines(lines):
        if (line.strip().startswith("|") and not (index > 0 and lines[index - 1].strip().startswith("|")) and index + 1 < len(lines)
                and re.match(r"^\|[\s\-:|]+\|$", lines[index + 1].strip())):
            header = [decode_references(strip_bold(cell.strip())) for cell in line.strip().split("|")[1:-1]]
            rows = parse_markdown_table(content, start_line=index - 1)
            if rows and header[:1] == ["ID"] and "MAESTRO Layer" in header:
                for row in rows:
                    if tachi_parts.id_matches("finding", row["ID"].strip()):
                        found.setdefault(tachi_parts.canonical_finding_id(row["ID"].strip()), row["MAESTRO Layer"].strip())
    return found


_FUZZ_LINES = [
    "", "A line of prose.", "### 3.1 Spoofing (S)", "**OI Findings**:", "---", "```", "~~~", "````", "```python",
    "| ID | Status | Component | MAESTRO Layer | Threat |", "|---|---|---|---|---|", "| ID | MAESTRO Layer |", "|:--|--:|",
    "| **ID** | Component | **MAESTRO Layer** |", "| Finding ID | MAESTRO Layer | x |", "| Component | MAESTRO Layer |", "|---|---|---|",
    "| S-1 | [NEW] | Gateway | L1 | A threat. |", "| T-2 | [NEW] | Gateway | | A threat. |", "| S-3 | L3 |", "| AGP-01 | L7 |", "| **E-4** | x | y |",
    "| **L4** | z | extra |", "| nope | x | y | L9 | z |", "| S-5 | [NEW] | Gateway | L2 \\| pipe | A threat. |", "| S-6 | x | y | &#124; | z | w |",
    "|", "||", "| ID |", "   | ID | MAESTRO Layer |   ", "| S-7 | L7 |   ", "\t| S-8 | L8 |", "| S-1 | [NEW] | Gateway | L5 | A threat. |",
]


def test_the_one_pass_reading_gives_what_one_parse_markdown_table_call_per_table_gives():
    """The rows are read here by a loop of their own (``_per_finding_layers`` says why), so this pins the two readings together: on every
    tracked ``threats.md`` and on random documents made of the lines that tell the two apart."""
    paths = sorted((REPO_ROOT / "examples").rglob("threats.md")) + sorted((REPO_ROOT / "tests" / "scripts" / "fixtures").rglob("threats.md"))
    assert len(paths) >= 30
    tables = 0
    for path in paths:
        text = path.read_text(encoding="utf-8")
        found = _per_finding_layers(text.split("\n"))
        assert found == _by_one_call_per_table(text), path.relative_to(REPO_ROOT).as_posix()
        tables += bool(found)
    assert tables >= 20, "the check read per-finding tables in a good number of files, so it is not vacuous"
    rng = random.Random(374)
    for _ in range(400):
        lines = [rng.choice(_FUZZ_LINES) for _ in range(rng.randint(0, 40))]
        text = "\n".join(lines)
        assert _per_finding_layers(lines) == _by_one_call_per_table(text), text
        parse_finding_layers(text)   # whatever the text, the reader raises nothing


def test_parse_finding_layers_reads_section_7_with_one_table_call_and_no_more_whatever_the_file_holds(monkeypatch):
    calls = []
    original = parse_markdown_table

    def counting(*args, **kwargs):
        calls.append(kwargs.get("start_line"))
        return original(*args, **kwargs)

    monkeypatch.setattr("tachi_parsers.parse_markdown_table", counting)
    tables = [_per_finding_table([("S-%d" % number, _FOUNDATION)]) for number in range(1, 201)]
    layers = parse_finding_layers(_layers_doc(*tables, _section_7_table([("T-1", _DATA_OPS)])))
    assert len(layers) == 201 and layers["T-1"] == _DATA_OPS and layers["S-200"] == _FOUNDATION
    assert len(calls) == 1, "one call for Section 7's table, none for the 200 per-finding tables: each call splits the whole text again"
    assert parse_finding_layers(_layers_doc(*tables)) == {"S-%d" % number: _FOUNDATION for number in range(1, 201)}
    assert len(calls) == 1, "a file with no Section 7 makes no call"
    parse_finding_layers(_layers_doc(_components_table([("Gateway", _DATA_OPS)]), *tables, _section_7_table([("T-1", _DATA_OPS)])))
    assert len(calls) == 3, "with Section 1's column: one call for its table and one for Section 7's"


def test_a_file_of_a_great_many_tables_is_read_in_linear_time():
    """The sizes are the test, as in S7-1's: one ``parse_markdown_table`` call per table would split these 120,000 lines 30,000 times, a
    few minutes. The loop reads them in a fraction of a second, and the bound only turns a slow pass into a failure."""
    started = time.perf_counter()
    text = "\n".join("| ID | MAESTRO Layer |\n|---|---|\n| S-%d | L1 |\n" % number for number in range(1, 30001))
    layers = parse_finding_layers(text)
    assert len(layers) == 30000 and layers["S-30000"] == "L1"
    assert parse_finding_layers("|" * 200000 + "\n" + "| ID | MAESTRO Layer |\n" * 20000) == {}
    assert time.perf_counter() - started < 5, "the per-finding tables are no longer read in one linear pass"


# ---- the shipped examples, as read-only inputs -------------------------------------------------------------------

def _shipped_layers(relative):
    """The ``maestro-layer`` of each result of a shipped SARIF file, by canonical finding ID, read with the standard library alone."""
    layers = {}
    for result in json.loads(_shipped_sarif(relative))["runs"][0]["results"]:
        properties = result.get("properties") or {}
        finding_id = (result.get("partialFingerprints") or {}).get("findingId/v1") or properties.get("id") or properties.get("findingId")
        if finding_id and tachi_parts.id_matches("finding", finding_id) and "maestro-layer" in properties:
            layers.setdefault(tachi_parts.canonical_finding_id(finding_id), properties["maestro-layer"])
    return layers


SHIPPED_LAYERS = [
    # (example, the open findings of its reference set, how many get a layer, the ones that don't, how many of the layers the shipped
    #  risk-scores.sarif also holds: each of them is equal to it)
    ("agentic-app/sample-report", 86, 85, ["AGP-1"], 85),
    ("maestro-reference", 110, 107, ["AGP-1", "AGP-2", "AGP-3"], 32),
    ("mobile-banking-app/sample-report", 31, 31, [], 31),
    ("predictive-ml-app/sample-report", 37, 37, [], 0),
    ("consumer-agent-app/sample-report", 19, 0, _CONSUMER_IDS, 0),
]


@pytest.mark.parametrize("example,open_count,with_layer,without,compared", SHIPPED_LAYERS, ids=[case[0] for case in SHIPPED_LAYERS])
def test_the_shipped_examples_give_each_finding_the_layer_that_their_own_scorer_wrote(example, open_count, with_layer, without, compared):
    """T066's U-1, read-only: the layer is in the per-finding tables of four examples and in no contract section of the fifth, whose findings
    are key-value blocks. Where the shipped scorer file holds a layer for a finding, it is the one that this reader gives."""
    text = _example_threats(example)
    open_ids = sorted({tachi_parts.canonical_finding_id(finding["id"]) for finding in parse_reference_set(text)["open"]}, key=tachi_parts.finding_sort_key)
    layers = parse_finding_layers(text)
    assert len(open_ids) == open_count
    assert len([finding_id for finding_id in open_ids if finding_id in layers]) == with_layer
    assert [finding_id for finding_id in open_ids if finding_id not in layers] == without
    shipped = _shipped_layers(example + "/risk-scores.sarif")
    shared = [finding_id for finding_id in open_ids if finding_id in layers and finding_id in shipped]
    assert len(shared) == compared
    assert [finding_id for finding_id in shared if shipped[finding_id] != layers[finding_id]] == [], "the layer that v4.48.4's scorer wrote"
    assert all(layer and layer == layer.strip() for layer in layers.values())


def test_the_agentic_app_rows_wider_than_their_header_give_the_layer_that_sits_before_the_pipe():
    """``sample-report/threats.md:315`` and ``threats.md:230`` (LLM-5): the GFM pipe is in the Threat cell, after the layer cell. A refusal of such a
    row, as the reference set's, would stop the render of the example."""
    for relative, line in (("agentic-app/sample-report", 315), ("agentic-app", 230)):
        text = _example_threats(relative)
        overlong = []
        parse_markdown_table(text, "### 4.2 LLM Threats (LLM)", overlong=overlong)
        assert line in overlong and text.split("\n")[line - 1].startswith("| LLM-5 |"), (relative, "premise: the row is wider than its header")
        assert parse_finding_layers(text)["LLM-5"] == _FOUNDATION, relative


# =============================================================================
# Feature 488 (PR 2, T056): component_layers, and parse_finding_layers as its per-finding form (contract pr2 §6, ruling 13)
# =============================================================================

_COMPONENTS_HEADER = ["Component", "Type", "MAESTRO Layer", "Description"]


def _components_table(pairs, header=_COMPONENTS_HEADER):
    """Section 1's components table: one row for each ``(component, layer cell)``."""
    rows = [[name, "Process"] + ([layer] if "MAESTRO Layer" in header else []) + ["A part."] for name, layer in pairs]
    return "## 1. System Overview\n\n### Components\n\n" + _gfm([cell for cell in header], rows)


def test_component_layers_keys_are_casefolded_and_collapsed_and_a_blank_cell_has_no_entry():
    assert list(inspect.signature(component_layers).parameters) == ["threats_md"]
    doc = _layers_doc(_components_table([("API   Gateway", "**" + _DEPLOYMENT + "**"), ("Stra\u00dfe", _DATA_OPS), ("Queue", ""), ("Cache", "&#10;"),
                                         ("Bot", "Unclassified"), ("", _POISON)]))
    assert component_layers(doc) == {"api gateway": _DEPLOYMENT, "strasse": _DATA_OPS, "bot": "Unclassified"}


def test_component_layers_takes_the_first_row_of_a_name_blank_or_not():
    doc = _layers_doc(_components_table([("Gateway", _DEPLOYMENT), ("gateway", _POISON), ("Store", ""), ("Store", _POISON)]))
    assert component_layers(doc) == {"gateway": _DEPLOYMENT}


@pytest.mark.parametrize("text", [
    "",
    "## 1. System Overview\n\nNo tables.\n",
    "### Components\n\nA line.\n\n## 2. Trust Boundaries\n\n| Component | MAESTRO Layer |\n|---|---|\n| A | L1 |\n",
    _components_table([("Gateway", "")], header=["Component", "Type", "Description"]),
    "```\n" + _components_table([("Gateway", _POISON)]) + "\n```\n",
], ids=["empty", "no-table", "the-table-of-a-later-section", "no-layer-column", "a-fenced-table"])
def test_component_layers_is_none_with_no_components_table_or_no_layer_column(text):
    assert component_layers(text) is None


def test_component_layers_is_empty_and_not_none_for_a_table_with_the_column_and_no_layer():
    assert component_layers(_layers_doc(_components_table([]))) == {}
    assert component_layers(_layers_doc(_components_table([("Gateway", "")]))) == {}


def test_a_findings_layer_is_its_components_and_not_the_cell_on_its_own_row():
    """The components of ``_per_finding_table`` and ``_section_7_table`` are all ``Gateway``."""
    doc = _layers_doc(_components_table([("gateway", _DATA_OPS)]), _per_finding_table([("S-1", _DEPLOYMENT), ("S-2", "")]),
                      _section_7_table([("S-1", _POISON), ("T-3", "")]))
    assert parse_finding_layers(doc) == {"S-1": _DATA_OPS, "T-3": _DATA_OPS, "S-2": _DATA_OPS}


def test_a_findings_component_is_section_7s_cell_else_the_one_on_its_own_row():
    tables = _gfm(_PER_FINDING_HEADER, [["S-1", "[NEW]", "Store", _POISON, "A threat.", "High"], ["S-2", "[NEW]", "Store", _POISON, "A threat.", "High"],
                                        ["S-3", "[NEW]", "Elsewhere", _POISON, "A threat.", "High"]])
    section_7 = _gfm(_SECTION_7_HEADER, [["S-1", "NEW", "Gateway", _POISON, "A threat.", "High", "A fix."],
                                         ["S-2", "NEW", "", _POISON, "A threat.", "High", "A fix."],
                                         ["S-3", "NEW", "Unlisted", _POISON, "A threat.", "High", "A fix."],
                                         ["S-4", "NEW", "Gateway \\| Store", _POISON, "A threat.", "High", "A fix."]])
    doc = _layers_doc(_components_table([("Gateway", _DEPLOYMENT), ("Store", _DATA_OPS), ("Elsewhere", _FRAMEWORK), ("Gateway | Store", _ECOSYSTEM)])
                      .replace("Gateway | Store", "Gateway &#124; Store"), tables, "## 7. Recommended Actions\n\n" + section_7)
    assert parse_finding_layers(doc) == {"S-1": _DEPLOYMENT, "S-2": _DATA_OPS, "S-4": _ECOSYSTEM}, "S-3's component is Section 7's, which has no entry"


def test_a_file_whose_section_1_has_the_column_never_uses_a_findings_own_cell():
    doc = _layers_doc(_components_table([("Gateway", "")]), _per_finding_table([("S-1", _DEPLOYMENT)]), _section_7_table([("S-1", _DATA_OPS)]))
    assert parse_finding_layers(doc) == {}


def test_a_file_whose_section_1_has_no_layer_column_keeps_the_two_finding_level_steps():
    doc = _layers_doc(_components_table([("Gateway", "")], header=["Component", "Type", "Description"]),
                      _per_finding_table([("S-1", _DEPLOYMENT), ("S-2", _DEPLOYMENT)]), _section_7_table([("S-1", _DATA_OPS)]))
    assert parse_finding_layers(doc) == {"S-1": _DATA_OPS, "S-2": _DEPLOYMENT}


def test_finding_layer_of_reads_any_spelling_of_an_id_and_gives_nothing_for_other_cells():
    layers = {"AGP-1": _FOUNDATION}
    assert finding_layer_of(layers, "AGP-01") == finding_layer_of(layers, "AGP-1") == _FOUNDATION
    assert [finding_layer_of(layers, cell) for cell in ("S-1", "ID", "", "AGP-1 (NEW)")] == ["", "", "", ""]


# ---- every reader of a finding's or a component's layer (FR-19, pr2 §6) -------------------------------------------

_LAYER_SOURCE = ("component_layers", "parse_finding_layers")

# Every function in scripts/ that names the MAESTRO Layer column or calls the one source, by file and function. A new reader goes
# through ``component_layers`` or ``parse_finding_layers`` and is added here with what it reads. ``<module>`` is a constant.
LAYER_READERS = {
    ("tachi_parsers.py", "<module>"): "the column's name",
    ("tachi_parsers.py", "component_layers"): "the source: Section 1's column",
    ("tachi_parsers.py", "parse_finding_layers"): "the source, per finding",
    ("tachi_parsers.py", "_section_7_layers"): "the source's cells for a file with no Section 1 column",
    ("tachi_parsers.py", "_per_finding_layers"): "the source's cells for a file with no Section 1 column",
    ("tachi_parsers.py", "_parse_chain_member_findings"): "attack-chains.md, which attack-chains.py wrote from the source",
    ("tachi_parts.py", "<module>"): "the headers of the tables that the join writes",
    ("attack-chains.py", "_read_section_7"): "the source",
    ("check-threat-model.py", "section_6_mismatches"): "the source, and Section 6's table",
    ("render-risk-scores.py", "<module>"): "the columns that the forbidden-character check names",
    ("render-risk-scores.py", "_prepare"): "the source; Section 1's cell only for that check",
    ("render-compensating-controls.py", "<module>"): "its own output's header",
    ("render-compensating-controls.py", "_read_reference"): "the source; and Section 1's cell beside it",
    ("generate-threats-sarif.py", "_prepare"): "the source; and Section 1's cell beside it",
    ("tachi-stage.py", "_category_rows"): "the source with a Section 1 column, else the finding's row",
    ("tachi-stage.py", "_finding_layers"): "the source; and Section 1's cell beside it",
    ("extract-report-data.py", "parse_maestro_data"): "Section 6's table, and the source with a Section 1 column, else the finding's row",
    ("extract-infographic-data.py", "parse_maestro_layer_distribution"): "Section 6's table",
    ("extract-infographic-data.py", "parse_per_finding_maestro"): "the source with a Section 1 column, else the finding's row",
    ("extract-infographic-data.py", "parse_component_layer_mapping"): "Section 1's column",
    ("populate-maestro-coverage.py", "_parse_mapped_layers"): "Section 1's column: which layers any component holds, no finding's layer",
}


def _layer_readers(path):
    """The functions of a script that name the MAESTRO Layer column, directly or by a constant, or call the one source."""
    tree = ast.parse(path.read_text(encoding="utf-8"))

    def is_column(node):
        return isinstance(node, ast.Constant) and isinstance(node.value, str) and node.value.casefold() == "maestro layer"

    constants = {target.id for node in tree.body if isinstance(node, ast.Assign) and is_column(node.value)
                 for target in node.targets if isinstance(target, ast.Name)}
    found = set()

    def walk(node, where):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            where = node.name
        if is_column(node) or (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in constants):
            found.add(where)
        if isinstance(node, ast.Call) and getattr(node.func, "attr", getattr(node.func, "id", "")) in _LAYER_SOURCE:
            found.add(where)
        for child in ast.iter_child_nodes(node):
            walk(child, where)

    walk(tree, "<module>")
    return found


def test_no_reader_of_layers_is_missing_from_the_list():
    found = {(path.name, where) for path in sorted((REPO_ROOT / "scripts").glob("*.py")) for where in _layer_readers(path)}
    assert found - set(LAYER_READERS) == set(), "a new reader of layers: read through component_layers or parse_finding_layers, and list it"
    assert set(LAYER_READERS) - found == set(), "a listed reader is gone: take it off the list"


# =============================================================================
# Feature 488 (PR 2, ruling 42): carried_agp_patterns, the pattern of a carried AGP- finding (contract pr2 §2)
# =============================================================================


def _patterns_table(rows, heading="## 4b. Findings by Agentic Pattern"):
    return heading + "\n\n" + _gfm(["Pattern", "Count", "Findings"], [[pattern, "1", findings] for pattern, findings in rows])


def _agp_section_7(ids, patterns=None):
    """Section 7 as a table, with a Pattern column only when ``patterns`` gives its cells."""
    header = ["Finding ID", "Status", "Component", "Threat", "Risk Level", "Mitigation"] + ([] if patterns is None else ["Pattern"])
    rows = [[finding_id, "NEW", "Gateway", "A threat.", "High", "A fix."] + ([] if patterns is None else [patterns[number]])
            for number, finding_id in enumerate(ids)]
    return "## 7. Recommended Actions\n\n" + _gfm(header, rows)


@pytest.mark.parametrize("example,expected", [
    ("maestro-reference", {"AGP-1": "agent_collusion", "AGP-2": "temporal_attack", "AGP-3": "emergent_behavior"}),
    ("agentic-app", {"AGP-1": "emergent_behavior"}),
    ("agentic-app/sample-report", {"AGP-1": "emergent_behavior"}),
])
def test_carried_agp_patterns_of_the_shipped_models_come_from_section_4b(example, expected):
    text = _example_threats(example)
    assert [finding["agentic_pattern"] for finding in parse_reference_set(text)["open"] if finding["id"].startswith("AGP")] == [
        "none"] * len(expected), "premise: Section 7 has no Pattern column"
    assert carried_agp_patterns(text) == expected


def test_carried_agp_patterns_takes_section_7s_cell_first_and_asks_section_4b_for_a_blank_or_a_dash():
    table = _patterns_table([("temporal_attack", "AGP-1, AGP-2, AGP-3, AGP-4"), ("agent_collusion", "S-1")])
    doc = _layers_doc(table, _agp_section_7(["AGP-01", "AGP-02", "AGP-03", "AGP-04", "AGP-05", "S-1"],
                                             ["resource_competition", "", "\u2014", "multiple", "", ""]))
    assert carried_agp_patterns(doc) == {"AGP-1": "resource_competition", "AGP-2": "temporal_attack", "AGP-3": "temporal_attack",
                                         "AGP-4": "multiple", "AGP-5": "none"}, "the open AGP- findings alone, each in canonical form"


@pytest.mark.parametrize("rows,patterns,expected", [
    ([("agent_collusion", "AGP-1, AGP-2"), ("emergent_behavior", "AGP-2")], None,
     {"AGP-1": "agent_collusion", "AGP-2": "emergent_behavior"}),
    ([("agent_collusion", "AGP-2"), ("emergent_behavior", "AGP-2")], ["agent_collusion", ""],
     {"AGP-1": "agent_collusion", "AGP-2": "emergent_behavior"}),
    ([("agent_collusion", "AGP-1, AGP-2"), ("emergent_behavior", "AGP-1, AGP-2")], None,
     {"AGP-1": "agent_collusion", "AGP-2": "agent_collusion"}),
    ([("emergent_behavior", "AGP-2"), ("agent_collusion", "AGP-2")], None,
     {"AGP-1": "none", "AGP-2": "emergent_behavior"}),
], ids=["another-is-listed-under-it", "another-holds-it-in-section-7", "every-one-is-taken-so-the-first", "row-order"])
def test_an_agp_finding_under_two_patterns_takes_the_first_that_no_other_has(rows, patterns, expected):
    assert carried_agp_patterns(_layers_doc(_patterns_table(rows), _agp_section_7(["AGP-1", "AGP-2"], patterns))) == expected


@pytest.mark.parametrize("heading", ["## 4b. Findings by Agentic Pattern", "## Section 4b: Findings by Agentic Pattern",
                                     "### 4b: Patterns"])
def test_each_section_4b_heading_is_read_and_its_first_table_past_any_prose(heading):
    doc = _layers_doc(_patterns_table([("Agent_Collusion", "**AGP-01**, TBD")], heading + "\n\nThe gate passes."),
                      _agp_section_7(["AGP-1"]))
    assert carried_agp_patterns(doc) == {"AGP-1": "agent_collusion"}


@pytest.mark.parametrize("section_4b", [
    "```\n" + _patterns_table([("agent_collusion", "AGP-1")]) + "\n```",
    "## 4b. Findings by Agentic Pattern\n\n```\n| Pattern | Findings |\n|---|---|\n| agent_collusion | AGP-1 |\n```",
    _patterns_table([("multiple", "AGP-1"), ("none", "AGP-1"), ("a_new_word", "AGP-1")]),
    "## 4b. Findings by Agentic Pattern\n\n| Pattern | Count |\n|---|---|\n| agent_collusion | AGP-1 |",
    "## 4b. Findings by Agentic Pattern\n\nNo table.\n\n## 5. Coverage\n\n| Pattern | Findings |\n|---|---|\n| agent_collusion | AGP-1 |",
], ids=["a-fenced-heading", "a-fenced-table", "no-pattern-word", "no-findings-column", "a-later-sections-table"])
def test_a_section_4b_that_gives_no_pattern_leaves_none(section_4b):
    assert carried_agp_patterns(_layers_doc(section_4b, _agp_section_7(["AGP-1"]))) == {"AGP-1": "none"}


@pytest.mark.parametrize("section_7", [
    "## 7. Recommended Actions\n\n1. **AGP-01** \u2014 Add a rate limit",
    "## 7. Recommended Actions\n\nNothing.",
    "",
    _agp_section_7(["AGP-1"]).replace("| A fix. |", "| A | fix. |"),
], ids=["list-form", "no-findings", "no-section-7", "a-refused-row"])
def test_carried_agp_patterns_is_empty_where_no_baseline_is_pinned_and_raises_nothing(section_7):
    assert carried_agp_patterns(_layers_doc(_patterns_table([("agent_collusion", "AGP-1")]), section_7)) == {}


def _carried_row_by_row(threats_md):
    """pr2 §2's rule as a loop that asks every other row, the reference for the counted form. Its cost is the square of the rows."""
    cells = {tachi_parts.canonical_finding_id(finding["id"]): finding["agentic_pattern"] for finding in parse_reference_set(threats_md)["open"]}
    cells = {finding_id: cell for finding_id, cell in cells.items() if finding_id.startswith("AGP-")}
    listed = _section_4b_patterns(threats_md)
    patterns = {}
    for finding_id, cell in cells.items():
        own = listed.get(finding_id, [])
        taken = {held for other in cells if other != finding_id for held in [cells[other]] + listed.get(other, [])}
        patterns[finding_id] = cell if cell != "none" else next((p for p in own if p not in taken), own[0] if own else "none")
    return patterns


def test_carried_agp_patterns_agrees_with_the_row_by_row_rule_over_random_baselines():
    """Few patterns and few IDs, so that they collide: a row's cell and its own 4b list name one pattern, a list repeats it, two
    spellings of an ID are one row, a cell reads ``none`` or ``multiple``, and 4b lists findings that Section 7 doesn't."""
    chosen = random.Random(488)
    words = ["agent_collusion", "emergent_behavior", "temporal_attack"]
    ids = ["AGP-1", "AGP-01", "AGP-2", "AGP-3", "AGP-4", "AGP-9", "S-1"]
    passed_over = 0
    for _ in range(1500):
        rows = chosen.sample(ids, chosen.randint(1, 6))
        cells = chosen.choice([None, chosen.choices(words + ["", "", "", "\u2014", "none", "multiple"], k=len(rows))])
        listed = [(chosen.choice(words + ["multiple", "none"]), ", ".join(chosen.choices(ids, k=chosen.randint(1, 6))))
                  for _ in range(chosen.randint(0, 6))]
        doc = _layers_doc(_patterns_table(listed), _agp_section_7(rows, cells))
        patterns = carried_agp_patterns(doc)
        assert patterns == _carried_row_by_row(doc), doc
        own = _section_4b_patterns(doc)
        passed_over += sum(finding_id in own and pattern in own[finding_id] and pattern != own[finding_id][0]
                           for finding_id, pattern in patterns.items())
    assert passed_over > 50, "premise: the search often passes over a taken pattern"


def test_carried_agp_patterns_of_20000_rows_is_read_in_linear_time():
    """The size is the test, as in S7-1's: a baseline is a file that the scanned repository writes, and asking every other row about each
    of these is 400 million steps, minutes. Counting each pattern's holders once takes about a second, and the bound only turns a slow
    pass into a failure."""
    ids = ["AGP-%d" % number for number in range(1, 20001)]
    doc = _layers_doc(_patterns_table([("temporal_attack", ", ".join(ids)), ("agent_collusion", ", ".join(ids[1:]))]), _agp_section_7(ids))
    started = time.perf_counter()
    patterns = carried_agp_patterns(doc)
    assert time.perf_counter() - started < 10, "the carried patterns are no longer read in linear time"
    assert patterns == dict.fromkeys(ids, "temporal_attack"), "every pattern is taken, so each finding keeps its first"


# =============================================================================
# Feature 374 (PR 2, W2', T116): parse_chain_outcome, the attack chain outcome record (ADR-050 D13, P-3)
#
# threats.md holds one line, `**Attack chain outcome**: OUTCOME`. `attack-chains.py render` writes it, and `check` rewrites it when the chain
# file disagrees with it (R-24). `detect_artifacts`, `prepare_attack_chains`, the check and the report assembly read it through this one
# function. The cases state the contract's grammar (contracts/threat-model-records.md, "The outcome record") from the contract, and not from
# the module's patterns:
#
#   forms      chains written (N); candidates C; surfaced S     N 1..999999, C 0..999999 and not below N, S 1..5 and not above N
#              0 chains passed filter (R); candidates C
#              skipped (R)                                      R is 1..80 characters of [A-Za-z0-9 .,:=-], and not blank
#   otherwise  no record line is "absent", two or more are "multiple", and one line that is no form is "malformed"
#   reading    lines outside code fences only (ADR-050 D3, "Finding a section"), split on "\n", trailing space, tab and CR ignored, and no
#              heading needed
# =============================================================================

_OUTCOME_KEYS = ["form", "chain_count", "candidate_count", "surfaced_count", "reason", "text", "lines"]
_OUTCOME_LABEL = "**Attack chain outcome**: "   # the contract's label, spelled out here, so that a change to the constant fails a test
_WRITTEN_VALUE = "chains written (3); candidates 5; surfaced 3"
_BODY_AT = 15   # the 0-based line of the first line that `_in_a_threat_model` puts under the outcome heading


def _outcome(form, chains=None, candidates=None, surfaced=None, reason=None, text=None, lines=()):
    """What ``parse_chain_outcome`` returns, spelled out: all seven keys, and ``None`` for what the record doesn't state."""
    return {"form": form, "chain_count": chains, "candidate_count": candidates, "surfaced_count": surfaced, "reason": reason, "text": text,
            "lines": list(lines)}


def _record_line(value):
    return _OUTCOME_LABEL + value


def _in_a_threat_model(*body):
    """A ``threats.md`` in the joiner's shape: frontmatter, Section 4, the ``body`` lines under the outcome heading, and Section 5."""
    return "\n".join(["---", 'schema_version: "1.4"', 'date: "2026-11-24"', "---", "", "# Threat Model", "", "## 4. Findings", "",
                      "| ID | Status | Component | MAESTRO Layer | Threat | Risk Level |", "|---|---|---|---|---|---|",
                      "| S-1 | NEW | Gateway | L3 | A threat. | High |", "", "## Attack Chain Outcome", ""] + list(body) + ["", "## 5. Coverage Matrix", ""])


def test_parse_chain_outcome_takes_one_text_and_its_label_is_the_contracts():
    assert list(inspect.signature(parse_chain_outcome).parameters) == ["content"]
    assert CHAIN_OUTCOME_LABEL == _OUTCOME_LABEL
    assert re.match(r"^\*\*Attack chain outcome\*\*: ", CHAIN_OUTCOME_LABEL), "the contract's pattern matches the label"
    assert _in_a_threat_model("x").split("\n")[_BODY_AT] == "x", "the helper puts its body where these cases say"


@pytest.mark.parametrize("text", ["", None, "no record", _record_line("skipped (x)"), _record_line("maybe"),
                                  _record_line("skipped (x)") + "\n" + _record_line("skipped (y)")],
                         ids=["empty", "none", "absent", "skipped", "malformed", "multiple"])
def test_every_result_has_the_same_seven_keys_and_is_a_new_dict_each_time(text):
    first = parse_chain_outcome(text)
    kept = dict(first, lines=list(first["lines"]))
    assert list(first) == _OUTCOME_KEYS
    first["lines"].append(99)
    first["form"] = "changed"
    again = parse_chain_outcome(text)
    assert again == kept and again is not first and again["lines"] is not first["lines"], "a caller's changes to a result reach no other result"


# ---- the three forms ---------------------------------------------------------------------------------------------

def _form_case(name, value, form, chains=None, candidates=None, surfaced=None, reason=None):
    """``(id, the text after the label, what it reads as)``: one record line, so line 0, and the whole of the value as its text."""
    return (name, value, _outcome(form, chains, candidates, surfaced, reason, text=value, lines=[0]))


OUTCOME_FORM_CASES = [
    _form_case("written", _WRITTEN_VALUE, "written", 3, 5, 3),
    _form_case("written-the-least", "chains written (1); candidates 1; surfaced 1", "written", 1, 1, 1),
    _form_case("written-the-most", "chains written (999999); candidates 999999; surfaced 5", "written", 999999, 999999, 5),
    _form_case("written-candidates-equal-chains", "chains written (5); candidates 5; surfaced 5", "written", 5, 5, 5),
    _form_case("written-fewer-than-five-all-surface", "chains written (4); candidates 9; surfaced 4", "written", 4, 9, 4),
    _form_case("written-five-surface-at-most", "chains written (120); candidates 340; surfaced 5", "written", 120, 340, 5),
    # S is not min(5, N): a chain that ends at a terminal-impact finding that a higher chain ends at doesn't surface (S-3(f)), so S <= N.
    _form_case("written-fewer-surface-than-the-cap-allows", "chains written (2); candidates 2; surfaced 1", "written", 2, 2, 1),
    _form_case("written-candidates-with-leading-zeros", "chains written (3); candidates 005; surfaced 3", "written", 3, 5, 3),
    _form_case("zero", "0 chains passed filter (no candidate links); candidates 4", "zero", 0, 4, 0, "no candidate links"),
    _form_case("zero-no-candidates", "0 chains passed filter (no STRIDE findings); candidates 0", "zero", 0, 0, 0, "no STRIDE findings"),
    _form_case("zero-the-most-candidates", "0 chains passed filter (no chain with a Critical or High finding); candidates 999999", "zero", 0, 999999, 0,
               "no chain with a Critical or High finding"),
    _form_case("skipped", "skipped (inventory missing)", "skipped", reason="inventory missing"),
    _form_case("skipped-a-reason-of-80-characters", "skipped (%s)" % ("r" * 80), "skipped", reason="r" * 80),
    _form_case("skipped-a-reason-of-one-character", "skipped (-)", "skipped", reason="-"),
    _form_case("skipped-every-mark-the-alphabet-has", "skipped (a.b,c:d=e-f g)", "skipped", reason="a.b,c:d=e-f g"),
    _form_case("skipped-a-reason-as-written", "skipped ( two  spaces )", "skipped", reason=" two  spaces "),
]


@pytest.mark.parametrize("name,value,expected", OUTCOME_FORM_CASES, ids=[case[0] for case in OUTCOME_FORM_CASES])
def test_the_three_forms_read_as_the_contract_gives_them(name, value, expected):
    assert parse_chain_outcome(_record_line(value)) == expected
    assert parse_chain_outcome(_record_line(value) + "\n") == expected, "a final newline changes nothing"


# "Reasons for 0 chains", "Reasons the script gives for skipped" and "Reasons the check gives for skipped", as the contract lists them. X and Y
# of the check's three count reasons are numerals.
OUTCOME_CONTRACT_REASONS = [
    "no STRIDE findings", "fewer than two layers with STRIDE findings", "no candidate links", "no chain with a Critical or High finding",
    "Section 7 unreadable", "inventory missing", "inventory invalid",
    "no outcome recorded", "outcome record malformed", "multiple outcome records", "attack-chains.md missing", "attack-chains.md unexpected",
    "attack-chains.md unreadable", "full chains 3 expected 4", "compact rows 98 expected 100", "remainder 7 expected 8", "frontmatter counts differ",
]


@pytest.mark.parametrize("reason", OUTCOME_CONTRACT_REASONS)
def test_every_reason_the_contract_lists_is_a_reason_in_both_forms_that_take_one(reason):
    skipped = "skipped (%s)" % reason
    zero = "0 chains passed filter (%s); candidates 2" % reason
    assert parse_chain_outcome(_record_line(skipped)) == _outcome("skipped", reason=reason, text=skipped, lines=[0])
    assert parse_chain_outcome(_record_line(zero)) == _outcome("zero", 0, 2, 0, reason, zero, [0])


_OUTCOME_ALPHABET = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 .,:=-")


def test_a_reason_takes_exactly_the_contracts_alphabet_in_both_forms_that_take_one():
    """The first 768 code points and some look-alikes of the line, space and dash characters, each put inside a reason. The text is split on
    ``\\n`` only, so the other line boundaries of ``str.splitlines`` are in the reason, and the alphabet refuses them."""
    for code in list(range(0x300)) + [0x2028, 0x2029, 0x2010, 0x2212, 0xFF0D, 0xFF1A, 0x3000, 0xFEFF]:
        char = chr(code)
        if char == "\n":
            continue   # it ends the line, so it is never in a reason
        assert parse_chain_outcome(_record_line("skipped (a%sb)" % char))["form"] == ("skipped" if char in _OUTCOME_ALPHABET else "malformed"), hex(code)
        assert parse_chain_outcome(_record_line("0 chains passed filter (a%sb); candidates 1" % char))["form"] == \
            ("zero" if char in _OUTCOME_ALPHABET else "malformed"), hex(code)


def test_the_counts_follow_the_contracts_limits_over_a_grid():
    """An oracle that is written from the contract: N is 1..999999, C is at most 999999 and not below N, and S is 1..5 and not above N."""
    numbers = (0, 1, 2, 3, 4, 5, 6, 7, 8, 99999, 100000, 999999, 1000000)
    for chains in numbers:
        for candidates in numbers:
            for surfaced in range(0, 8):
                value = "chains written (%d); candidates %d; surfaced %d" % (chains, candidates, surfaced)
                valid = 1 <= chains <= 999999 and chains <= candidates <= 999999 and 1 <= surfaced <= min(5, chains)
                found = parse_chain_outcome(_record_line(value))
                if valid:
                    assert found == _outcome("written", chains, candidates, surfaced, text=value, lines=[0]), value
                else:
                    assert found == _outcome("malformed", lines=[0]), value
    for candidates in numbers:
        value = "0 chains passed filter (no candidate links); candidates %d" % candidates
        assert parse_chain_outcome(_record_line(value))["form"] == ("zero" if candidates <= 999999 else "malformed"), value


# ---- one record line that is no form ------------------------------------------------------------------------------

OUTCOME_MALFORMED_VALUES = [
    ("nothing", ""),
    ("spaces-only", "   "),
    ("a-word", "ok"),
    ("the-shorthand-of-the-adr-for-written", "chains written (3)"),
    ("written-without-surfaced", "chains written (3); candidates 5"),
    ("written-without-candidates", "chains written (3); surfaced 3"),
    ("written-in-another-order", "chains written (3); surfaced 3; candidates 5"),
    ("written-with-no-numbers", "chains written"),
    ("written-with-zero-chains", "chains written (0); candidates 3; surfaced 0"),
    ("chains-with-a-leading-zero", "chains written (03); candidates 5; surfaced 3"),
    ("chains-with-seven-digits", "chains written (1000000); candidates 1000000; surfaced 5"),
    ("candidates-with-seven-digits", "chains written (3); candidates 1000000; surfaced 3"),
    ("candidates-below-chains", "chains written (3); candidates 2; surfaced 3"),
    ("surfaced-zero", "chains written (3); candidates 5; surfaced 0"),
    ("surfaced-six", "chains written (9); candidates 9; surfaced 6"),
    ("surfaced-above-chains", "chains written (3); candidates 5; surfaced 4"),
    ("surfaced-with-a-leading-zero", "chains written (3); candidates 5; surfaced 03"),
    ("negative-chains", "chains written (-3); candidates 5; surfaced 3"),
    ("fractional-chains", "chains written (3.0); candidates 5; surfaced 3"),
    ("signed-candidates", "chains written (3); candidates +5; surfaced 3"),
    ("written-with-a-full-stop", "chains written (3); candidates 5; surfaced 3."),
    ("written-with-trailing-words", "chains written (3); candidates 5; surfaced 3 chains"),
    ("written-with-two-spaces", "chains written (3);  candidates 5; surfaced 3"),
    ("written-without-a-space-before-the-parenthesis", "chains written(3); candidates 5; surfaced 3"),
    ("written-capitalised", "Chains written (3); candidates 5; surfaced 3"),
    ("a-fullwidth-digit", "chains written (３); candidates 5; surfaced 3"),
    ("an-arabic-indic-digit", "chains written (3); candidates ٥; surfaced 3"),
    ("written-then-skipped", _WRITTEN_VALUE + "; skipped (x)"),
    ("zero-without-candidates", "0 chains passed filter (no candidate links)"),
    ("zero-with-no-number-for-candidates", "0 chains passed filter (no candidate links); candidates"),
    ("zero-with-an-empty-reason", "0 chains passed filter (); candidates 4"),
    ("zero-with-a-blank-reason", "0 chains passed filter (   ); candidates 4"),
    ("zero-candidates-with-seven-digits", "0 chains passed filter (x); candidates 1000000"),
    ("zero-with-trailing-words", "0 chains passed filter (x); candidates 4 and more"),
    ("zero-with-a-leading-zero-before-the-count", "00 chains passed filter (x); candidates 4"),
    ("one-chain-passed-filter", "1 chains passed filter (x); candidates 4"),
    ("skipped-bare", "skipped"),
    ("skipped-with-an-empty-reason", "skipped ()"),
    ("skipped-with-a-blank-reason", "skipped ( )"),
    ("skipped-with-a-tab-for-a-reason", "skipped (\t)"),
    ("skipped-with-two-parentheses", "skipped (a)(b)"),
    ("skipped-with-trailing-words", "skipped (x) now"),
    ("skipped-capitalised", "Skipped (x)"),
    ("skipped-with-two-spaces", "skipped  (x)"),
    ("skipped-with-a-reason-of-81-characters", "skipped (%s)" % ("r" * 81)),
    ("skipped-with-a-semicolon", "skipped (a; b)"),
    ("skipped-with-markup", "skipped (**x**)"),
    ("skipped-with-a-pipe", "skipped (a|b)"),
    ("skipped-with-a-backslash", "skipped (a\\b)"),
    ("skipped-with-a-quote", 'skipped ("x")'),
    ("skipped-with-a-hash", "skipped (#x)"),
    ("skipped-with-an-accent", "skipped (café)"),
    ("a-second-space-after-the-label", " skipped (x)"),
    ("a-tab-after-the-label", "\tskipped (x)"),
    ("a-trailing-no-break-space", "skipped (x) "),
]


@pytest.mark.parametrize("name,value", OUTCOME_MALFORMED_VALUES, ids=[case[0] for case in OUTCOME_MALFORMED_VALUES])
def test_one_record_line_that_is_no_form_is_malformed_and_its_text_is_given_to_nobody(name, value):
    assert parse_chain_outcome(_record_line(value)) == _outcome("malformed", lines=[0])
    assert parse_chain_outcome(_in_a_threat_model(_record_line(value))) == _outcome("malformed", lines=[_BODY_AT])


# ---- no record line -----------------------------------------------------------------------------------------------

OUTCOME_ABSENT_TEXTS = [
    ("empty", ""),
    ("no-text-at-all", None),
    ("a-newline", "\n"),
    ("prose", "A threat model.\n\n## 5. Coverage Matrix\n"),
    ("the-heading-without-a-line", "## Attack Chain Outcome\n\n## 5. Coverage Matrix\n"),
    ("the-label-without-its-space", "**Attack chain outcome**:"),
    ("the-label-with-no-space-before-the-value", "**Attack chain outcome**:skipped (x)"),
    ("the-label-with-a-space-before-its-colon", "**Attack chain outcome** : skipped (x)"),
    ("another-case", "**Attack Chain Outcome**: skipped (x)"),
    ("lower-case", "**attack chain outcome**: skipped (x)"),
    ("not-bold", "Attack chain outcome: skipped (x)"),
    ("italic", "*Attack chain outcome*: skipped (x)"),
    ("indented", " **Attack chain outcome**: skipped (x)"),
    ("indented-by-a-tab", "\t**Attack chain outcome**: skipped (x)"),
    ("in-a-block-quote", "> **Attack chain outcome**: skipped (x)"),
    ("in-a-list", "- **Attack chain outcome**: skipped (x)"),
    ("in-a-table-cell", "| **Attack chain outcome**: skipped (x) |"),
    ("after-other-text", "A line. **Attack chain outcome**: skipped (x)"),
    ("the-flag-of-an-earlier-version", '---\nschema_version: "1.4"\nhas-attack-chains: true\n---\n'),
]


@pytest.mark.parametrize("name,text", OUTCOME_ABSENT_TEXTS, ids=[case[0] for case in OUTCOME_ABSENT_TEXTS])
def test_a_text_with_no_record_line_is_absent(name, text):
    assert parse_chain_outcome(text) == _outcome("absent")


# ---- two or more record lines -------------------------------------------------------------------------------------

OUTCOME_SECOND_LINES = [
    ("the-same-line-twice", _record_line(_WRITTEN_VALUE)),
    ("another-form", _record_line("skipped (inventory missing)")),
    ("a-malformed-line", _record_line("maybe")),
    ("an-empty-record", _OUTCOME_LABEL),
]


@pytest.mark.parametrize("name,second", OUTCOME_SECOND_LINES, ids=[case[0] for case in OUTCOME_SECOND_LINES])
def test_a_second_record_line_makes_multiple_whatever_it_says(name, second):
    text = _in_a_threat_model(_record_line(_WRITTEN_VALUE), second)
    assert parse_chain_outcome(text) == _outcome("multiple", lines=[_BODY_AT, _BODY_AT + 1])


def test_record_lines_apart_are_all_given_in_order_and_two_malformed_lines_are_multiple_too():
    text = "\n".join([_record_line("maybe"), "prose", _record_line("skipped (x)"), "", _record_line("nope"), "```", _record_line(_WRITTEN_VALUE), "```"])
    assert parse_chain_outcome(text) == _outcome("multiple", lines=[0, 2, 4]), "the fenced fourth line is not one"
    assert parse_chain_outcome("\n".join([_record_line("maybe"), _record_line("nope")])) == _outcome("multiple", lines=[0, 1])


# ---- code fences --------------------------------------------------------------------------------------------------

_OUTCOME_RECORD = _record_line(_WRITTEN_VALUE)


def _written_at(*lines):
    return _outcome("written", 3, 5, 3, text=_WRITTEN_VALUE, lines=lines)


OUTCOME_FENCED_CASES = [
    ("a-fenced-record-is-not-a-record", "```\n" + _OUTCOME_RECORD + "\n```\n", _outcome("absent")),
    ("a-record-in-tildes-is-not-a-record", "~~~\n" + _OUTCOME_RECORD + "\n~~~\n", _outcome("absent")),
    ("a-record-in-a-fence-with-an-info-string", "```text\n" + _OUTCOME_RECORD + "\n```\n", _outcome("absent")),
    ("a-shorter-line-does-not-close-a-longer-fence", "````\n```\n" + _OUTCOME_RECORD + "\n````\n", _outcome("absent")),
    ("a-fenced-copy-does-not-make-two", _OUTCOME_RECORD + "\n```\n" + _OUTCOME_RECORD + "\n```\n", _written_at(0)),
    ("a-record-after-the-fence-counts", "```\n" + _OUTCOME_RECORD + "\n```\n" + _OUTCOME_RECORD + "\n", _written_at(3)),
    ("a-record-before-the-fence-counts", _OUTCOME_RECORD + "\n```\nquoted\n```\n", _written_at(0)),
    ("an-unclosed-fence-hides-what-follows-it", "```\ntext\n" + _OUTCOME_RECORD + "\n", _outcome("absent")),
    ("a-fence-around-the-frontmatter-closes-before-the-record", "```yaml\n---\nx: 1\n---\n```\n" + _OUTCOME_RECORD + "\n", _written_at(5)),
    ("a-crlf-file-with-a-fenced-record", "```\r\n" + _OUTCOME_RECORD + "\r\n```\r\n", _outcome("absent")),
    ("a-fence-mark-inside-a-line-opens-no-fence", "text ``` text\n" + _OUTCOME_RECORD + "\n", _written_at(1)),
    ("a-run-of-two-backticks-opens-no-fence", "``\n" + _OUTCOME_RECORD + "\n", _written_at(1)),
]


@pytest.mark.parametrize("name,text,expected", OUTCOME_FENCED_CASES, ids=[case[0] for case in OUTCOME_FENCED_CASES])
def test_a_line_in_a_code_fence_is_not_a_record_line(name, text, expected):
    assert parse_chain_outcome(text) == expected


@pytest.mark.parametrize("name,text,expected", FENCE_CASES, ids=[case[0] for case in FENCE_CASES])
def test_the_record_is_found_by_the_one_fence_rule_of_match_heading(name, text, expected):
    """``FENCE_CASES`` is ``match_heading(outside_fences=True)``'s table, with a heading line in each. Each heading line is made a record line
    here, and the first record line outside a fence is the one that ``match_heading`` finds, so the two readers can't drift apart."""
    as_records = text.replace(_HEADING_LINE, _OUTCOME_RECORD)
    first = match_heading(r"^\*\*Attack chain outcome\*\*: ", as_records, outside_fences=True)
    assert first == expected, name
    assert parse_chain_outcome(as_records)["lines"][:1] == ([] if expected is None else [expected]), name


# ---- line endings, whitespace and placement -----------------------------------------------------------------------

def test_a_crlf_file_and_trailing_whitespace_read_as_the_lf_file_does():
    base = _in_a_threat_model(_record_line(_WRITTEN_VALUE))
    expected = _outcome("written", 3, 5, 3, text=_WRITTEN_VALUE, lines=[_BODY_AT])
    assert parse_chain_outcome(base) == expected
    assert parse_chain_outcome(base.replace("\n", "\r\n")) == expected
    for trailer in (" ", "  ", "\t", " \t ", "\r", " \r"):
        assert parse_chain_outcome(_in_a_threat_model(_record_line(_WRITTEN_VALUE) + trailer)) == expected, repr(trailer)


def test_a_record_is_found_as_the_first_line_and_as_the_last_with_no_final_newline():
    assert parse_chain_outcome(_OUTCOME_RECORD) == _written_at(0)
    assert parse_chain_outcome("a\nb\nc\n" + _OUTCOME_RECORD) == _written_at(3)
    assert parse_chain_outcome("a\nb\nc\n" + _OUTCOME_RECORD + "\n") == _written_at(3)


def test_the_record_is_the_line_so_the_heading_that_the_writer_puts_over_it_is_not_needed():
    reason = "fewer than two layers with STRIDE findings"
    zero = "0 chains passed filter (%s); candidates 0" % reason
    under_its_heading = _in_a_threat_model(_record_line(zero))
    found = parse_chain_outcome(under_its_heading)
    assert found == _outcome("zero", 0, 0, 0, reason, zero, [_BODY_AT])
    assert parse_chain_outcome(under_its_heading.replace("## Attack Chain Outcome", "## 6. Risk Summary")) == found, "another heading over the line"
    at_the_end = _in_a_threat_model() + _record_line(zero) + "\n"
    assert parse_chain_outcome(at_the_end) == _outcome("zero", 0, 0, 0, reason, zero, [at_the_end.split("\n").index(_record_line(zero))]), "no heading at all"


# ---- shipped inputs, and a hostile text ---------------------------------------------------------------------------

def test_every_shipped_threat_model_reads_cleanly():
    """A threats.md from before this feature has no record, so it reads as absent and the readers fall back to the chain file's presence (D13,
    US-2 #4). One that carries a record must carry it once, in a form."""
    paths = sorted((REPO_ROOT / "examples").rglob("threats.md"))
    assert len(paths) >= 10
    for path in paths:
        text = path.read_text(encoding="utf-8")
        found = parse_chain_outcome(text)
        assert found["form"] in ("absent", "written", "zero", "skipped"), path.relative_to(REPO_ROOT).as_posix()
        if _OUTCOME_LABEL not in text:
            assert found == _outcome("absent"), path.relative_to(REPO_ROOT).as_posix()


def test_a_hostile_text_is_read_in_one_linear_pass_and_a_long_value_is_refused_at_once():
    started = time.perf_counter()
    record = _record_line("skipped (x)")
    many = parse_chain_outcome("\n".join([record] * 100000))
    assert many["form"] == "multiple" and many["lines"] == list(range(100000))
    assert parse_chain_outcome("```\n" + "\n".join([record] * 100000) + "\n```\n") == _outcome("absent")
    for value in ("skipped (" + "a" * 5000000 + ")", "skipped (" + "a" * 80 + "(" * 1000000, "chains written (" + "9" * 1000000 + ")",
                  "0 chains passed filter (" + " " * 2000000 + ")", " " * 3000000):
        assert parse_chain_outcome(_record_line(value)) == _outcome("malformed", lines=[0])
    assert time.perf_counter() - started < 5, "the record is no longer read in one linear pass"


# =============================================================================
# Feature 374 (PR 2, W2', T159): attack_tree_source, one tree file's Mermaid source (ADR-050 D14, RD-16; S1P-A48)
#
# Two layers hold a tree file to the same content checks: `tachi-stage.py reconcile --stage trees` when a batch lands, and `assemble-report.py` when
# it copies the tree and when it takes Section 5's source from it. One function makes the checks (contracts/module-signatures.md), so the layers
# can't disagree. The cases state the contract's rule, and not the module's code:
#
#   input     the file's bytes, read as bytes. The caller allow-lists the ID, guards the path and caps the read, and none of that is here.
#   checks    in this order, and the first to fail names the problem:
#             not-utf-8                  the bytes are not strict UTF-8
#             forbidden-character        a character that tachi_parts.forbidden_character returns, a carriage return among them
#             no-block, several-blocks   the text doesn't hold exactly one fenced code block, by the one fence rule of _unfenced_lines. A block is
#                                        counted at its opening fence, so a closed block and then a fence that nothing closes are two (S1P-A73)
#             not-mermaid                the opening fence's info string, trimmed of the spaces and tabs at its two ends, isn't `mermaid`: it is
#                                        CommonMark's info string, compared exactly, so `mer maid` and `Mermaid` are not (S1P-A74)
#             unclosed                   nothing closes the fence, and a fence that nothing closes is never the tree's block (RD-16)
#             empty-block               no line between the fences holds anything but spaces and tabs: no diagram was written (S1P-A75)
#   result    (source, None), the lines strictly between the two fence lines, joined by "\n" as the file holds them, or (None, problem). The source
#             always holds a line that isn't blank.
# =============================================================================

# ---- the fence rule, as lines with a role ------------------------------------------------------------------------

# (id, the lines, the role of each: None outside every fence, else "open", "inside" or "close")
FENCE_ROLE_CASES = [
    ("no-fence", ["a", "b"], [None, None]),
    ("empty", [], []),
    ("one-block", ["a", "```", "b", "```", "c"], [None, "open", "inside", "close", None]),
    ("tildes", ["~~~", "b", "~~~"], ["open", "inside", "close"]),
    ("an-info-string-opens-and-an-empty-block-closes", ["```mermaid", "```"], ["open", "close"]),
    ("a-fence-that-nothing-closes-runs-to-the-end", ["a", "```", "b", "~~~", "c"], [None, "open", "inside", "inside", "inside"]),
    ("two-blocks-with-nothing-between", ["```", "a", "```", "~~~", "b", "~~~"], ["open", "inside", "close", "open", "inside", "close"]),
    ("a-shorter-closer-stays-inside", ["````", "```", "````"], ["open", "inside", "close"]),
    ("a-longer-closer-closes", ["```", "a", "`````"], ["open", "inside", "close"]),
    ("another-character-stays-inside", ["```", "~~~", "```"], ["open", "inside", "close"]),
    ("a-line-with-an-info-string-never-closes", ["```", "```mermaid", "```"], ["open", "inside", "close"]),
    ("a-line-with-text-after-the-run-never-closes", ["```", "``` x", "```~", "```"], ["open", "inside", "inside", "close"]),
    ("a-closer-may-end-in-spaces-tabs-and-a-carriage-return", ["```", "```  \t\r"], ["open", "close"]),
    ("a-fence-may-be-led-by-spaces-and-tabs", ["   ```", "x", "\t```"], ["open", "inside", "close"]),
    ("a-fence-led-by-another-whitespace-is-prose", [_NBSP + "```", "x"], [None, None]),
    ("a-backtick-in-a-backtick-info-string-opens-none", ["```a`b", "x"], [None, None]),
    ("a-backtick-in-a-tilde-info-string-is-fine", ["~~~ a`b", "x", "~~~"], ["open", "inside", "close"]),
    ("a-run-of-two-opens-none", ["``", "~~", "x"], [None, None, None]),
    ("a-fence-line-inside-a-fence-opens-nothing-more", ["~~~~", "```", "x", "~~~~", "y"], ["open", "inside", "inside", "close", None]),
]


@pytest.mark.parametrize("name,lines,roles", FENCE_ROLE_CASES, ids=[case[0] for case in FENCE_ROLE_CASES])
def test_fence_roles_marks_each_line_as_outside_every_fence_or_as_the_opening_inside_or_closing_line_of_one(name, lines, roles):
    found = list(_fence_roles(lines))
    assert [role for _, _, role in found] == roles, name
    assert [(index, line) for index, line, _ in found] == list(enumerate(lines)), "each line comes back with its own index, in order"


def test_the_lines_that_have_no_role_are_the_lines_that_unfenced_lines_gives():
    """``_unfenced_lines`` is what ``match_heading``, ``parse_finding_layers`` and ``parse_chain_outcome`` read, and ``attack_tree_source`` reads
    the blocks of the same rule from ``_fence_roles``, so the two can't read a text two ways."""
    for text in [case[1] for case in FENCE_CASES] + [case[1] for case in OUTCOME_FENCED_CASES]:
        lines = text.split("\n")
        assert list(_unfenced_lines(lines)) == [(index, line) for index, line, role in _fence_roles(lines) if role is None], repr(text)
    for name, lines, roles in FENCE_ROLE_CASES:
        assert [index for index, _ in _unfenced_lines(lines)] == [index for index, role in enumerate(roles) if role is None], name


# ---- the cases: a tree file as an agent writes it, and each way that it goes wrong ----------------------------------

_TREE_PROBLEMS = ["not-utf-8", "forbidden-character", "no-block", "several-blocks", "not-mermaid", "unclosed", "empty-block"]   # the contract's seven, in its order
_TREE_HEAD = ["# Attack Tree: S-1", "", "**Finding**: S-1 | Risk Level: Critical", ""]
_TREE_BODY = ["graph TD", '    Goal["[GOAL] A synthetic goal"]', '    Goal --> A["[OR] A step"]', "    classDef critical fill:#d32f2f,color:#fff"]
_TREE_SOURCE = "\n".join(_TREE_BODY)


def _tree_file(*lines, ending="\n"):
    """A tree file's bytes: ``lines`` joined by ``\\n``, then ``ending``."""
    return ("\n".join(lines) + ending).encode("utf-8")


def _fenced(opener="```mermaid", body=_TREE_BODY, closer="```", head=_TREE_HEAD, tail=(), ending="\n"):
    """A tree file in the agent's shape: the header lines, one fenced block and any ``tail`` lines. ``closer=None`` leaves the fence open."""
    closing = [] if closer is None else [closer]
    return _tree_file(*(list(head) + [opener] + list(body) + closing + list(tail)), ending=ending)


def _tree_bytes_with(extra):
    """Three tree files with ``extra`` (bytes) planted once: in the heading, inside the block and after the block."""
    head, block = b"# Attack Tree: S-1", b"```mermaid\ngraph TD\n    A --> B"
    return [head + b" " + extra + b"\n\n" + block + b"\n```\n", head + b"\n\n" + block + b" " + extra + b"\n```\n",
            head + b"\n\n" + block + b"\n```\nNotes " + extra + b"\n"]


# Four-backtick and four-tilde fences hold lines that are fence lines of a shorter run, or of the other character, or that carry text: none of them closes.
_INNER_BACKTICK_LINES = ["```", "```text", "``` ", "  ```", "\t```mermaid", "~~~", "``", "```` x"]
_INNER_TILDE_LINES = ["~~~", "~~~text", "```", "````", "  ~~~", "~~ "]
_MESSY_BODY = ["", "graph TD", "    A --> B   ", "\tC --> D\t", "", ""]   # blank lines at both ends, trailing spaces and a tab: kept exactly
_WIDE_BODY = ['    A["Café → leaf ☃ \U0001f600"]', '    B["a run ``` of backticks, and ````` more"]', "    C --> D\twith a tab"]

# (id, the file, the source it gives)
ATTACK_TREE_FORMS = [
    ("three-backticks", _fenced(), _TREE_SOURCE),
    ("three-tildes", _fenced("~~~mermaid", closer="~~~"), _TREE_SOURCE),
    ("four-backticks-hold-shorter-fence-lines", _fenced("````mermaid", _TREE_BODY[:2] + _INNER_BACKTICK_LINES + _TREE_BODY[2:], "````"),
     "\n".join(_TREE_BODY[:2] + _INNER_BACKTICK_LINES + _TREE_BODY[2:])),
    ("four-tildes-hold-shorter-fence-lines", _fenced("~~~~mermaid", _TREE_BODY[:2] + _INNER_TILDE_LINES + _TREE_BODY[2:], "~~~~"),
     "\n".join(_TREE_BODY[:2] + _INNER_TILDE_LINES + _TREE_BODY[2:])),
    ("a-longer-closer-closes", _fenced(closer="`````"), _TREE_SOURCE),
    ("a-longer-tilde-closer-closes", _fenced("~~~mermaid", closer="~~~~~~"), _TREE_SOURCE),
    ("tilde-lines-inside-a-backtick-block", _fenced(body=_TREE_BODY + ["~~~", "~~~~~"]), "\n".join(_TREE_BODY + ["~~~", "~~~~~"])),
    ("backtick-lines-inside-a-tilde-block", _fenced("~~~mermaid", _TREE_BODY + ["```", "`````"], "~~~"), "\n".join(_TREE_BODY + ["```", "`````"])),
    ("an-inner-line-that-starts-with-a-run-but-has-text-after-it", _fenced(body=_TREE_BODY + ["``` still inside", "```~"]),
     "\n".join(_TREE_BODY + ["``` still inside", "```~"])),
    ("spaces-around-the-info-string", _fenced("```  mermaid  "), _TREE_SOURCE),
    ("tabs-around-the-info-string", _fenced("```\tmermaid\t"), _TREE_SOURCE),
    ("a-space-before-the-info-string-in-tildes", _fenced("~~~ mermaid", closer="~~~"), _TREE_SOURCE),
    ("spaces-and-tabs-mixed-around-the-info-string", _fenced("``` \t mermaid \t  "), _TREE_SOURCE),   # trimmed at its two ends, and only there (S1P-A74)
    ("a-fence-led-by-spaces", _fenced("   ```mermaid", closer="   ```"), _TREE_SOURCE),
    ("a-fence-led-by-more-spaces-than-markdown-allows", _fenced("      ```mermaid", closer="      ```"), _TREE_SOURCE),
    ("a-fence-led-by-a-tab", _fenced("\t```mermaid", closer="\t```"), _TREE_SOURCE),
    ("an-opener-that-is-led-and-a-closer-that-is-not", _fenced("  ```mermaid"), _TREE_SOURCE),
    ("a-closer-with-trailing-spaces-and-a-tab", _fenced(closer="```  \t"), _TREE_SOURCE),
    ("no-final-newline", _fenced(ending=""), _TREE_SOURCE),
    ("the-fence-is-the-first-line", _fenced(head=()), _TREE_SOURCE),
    ("header-lines-that-hold-fence-marks-but-open-no-fence", _fenced(head=["# Attack Tree: S-1", "", "A ``` span ``` and a `` pair and ~~ tildes", "``a`b", ""]),
     _TREE_SOURCE),
    ("prose-headings-and-a-table-after-the-block", _fenced(tail=["", "## Notes", "", "Prose with a ``` mark inline.", "| a | b |", "|---|---|"]), _TREE_SOURCE),
    ("blank-lines-and-trailing-whitespace-are-kept-exactly", _fenced(body=_MESSY_BODY), "\n".join(_MESSY_BODY)),
    ("non-ascii-labels-and-inner-backtick-runs-are-kept", _fenced(body=_WIDE_BODY), "\n".join(_WIDE_BODY)),
    ("a-byte-order-mark-before-the-heading", b"\xef\xbb\xbf" + _fenced(), _TREE_SOURCE),
    # A block with nothing in it is `empty-block` (S1P-A75), so these are the other side of that edge: one line that holds anything else is a block
    # that the check passes, whatever else is blank around it. The check is structural, so another kind of whitespace is not blank.
    ("one-character-is-not-empty", _fenced(body=["x"]), "x"),
    ("one-line-after-blank-lines", _fenced(body=["", "  ", "\t", "x", ""]), "\n  \n\t\nx\n"),
    ("one-line-before-blank-lines", _fenced(body=["x", "  ", "\t"]), "x\n  \n\t"),
    ("a-line-that-ends-in-spaces-and-a-tab", _fenced(body=["x \t"]), "x \t"),
    ("a-no-break-space-is-not-blank", _fenced(body=[_NBSP]), _NBSP),
    ("an-ideographic-space-is-not-blank", _fenced(body=[chr(0x3000)]), chr(0x3000)),
    ("a-zero-width-space-is-not-blank", _fenced(body=[chr(0x200B)]), chr(0x200B)),
    ("a-shorter-fence-line-is-text-and-not-blank", _fenced("````mermaid", body=["```"], closer="````"), "```"),
]

ATTACK_TREE_NO_BLOCK = [
    ("empty", b""),
    ("a-newline", b"\n"),
    ("whitespace-only", b"  \n\t\n   "),
    ("prose-only", _tree_file(*_TREE_HEAD, "No diagram was written.")),
    ("the-diagram-with-no-fence", _tree_file(*_TREE_HEAD, *_TREE_BODY)),
    ("an-indented-code-block", _tree_file(*_TREE_HEAD, *["    " + line for line in _TREE_BODY])),
    ("a-fence-mark-inside-a-line", _tree_file(*_TREE_HEAD, "Use ```mermaid to open a block", "and ``` to end it")),
    ("a-backtick-in-the-info-string-opens-no-fence", _tree_file(*_TREE_HEAD, "```a`b", *_TREE_BODY)),
    ("a-code-span-on-one-line", _tree_file(*_TREE_HEAD, "```mermaid graph TD```")),
    ("a-run-of-two-backticks", _tree_file("``mermaid", *_TREE_BODY, "``")),
    ("a-run-of-two-tildes", _tree_file("~~mermaid", *_TREE_BODY, "~~")),
    ("a-fence-led-by-a-no-break-space", _tree_file(_NBSP + "```mermaid", *_TREE_BODY, _NBSP + "```")),
    ("an-html-block", _tree_file("<pre>", *_TREE_BODY, "</pre>")),
]

ATTACK_TREE_SEVERAL = [
    ("the-same-block-twice", _fenced(tail=["", "```mermaid", *_TREE_BODY, "```"])),
    ("a-mermaid-block-then-a-text-block", _fenced(tail=["", "```text", "x", "```"])),
    ("a-text-block-then-a-mermaid-block", _tree_file(*_TREE_HEAD, "```text", "x", "```", "", "```mermaid", *_TREE_BODY, "```")),
    ("two-blocks-with-no-line-between", _tree_file("```mermaid", *_TREE_BODY, "```", "```mermaid", *_TREE_BODY, "```")),
    ("a-backtick-block-then-a-tilde-block", _fenced(tail=["", "~~~mermaid", *_TREE_BODY, "~~~"])),
    ("three-blocks", _fenced(tail=["", "```text", "x", "```", "", "```text", "y", "```"])),
    # A block is counted at its opening fence, closed or not (S1P-A73, confirmed): a renderer runs a fence that nothing closes to the end of the file, so the
    # file shows two blocks, and the second one's text would reach the copied tree unchecked.
    ("a-closed-block-then-a-fence-that-nothing-closes", _fenced(tail=["", "```mermaid", "graph TD"])),
    ("a-closed-block-then-an-unclosed-fence-of-blank-lines", _fenced(tail=["", "```mermaid", "", "  "])),
    ("an-empty-closed-block-then-a-fence-that-nothing-closes", _fenced(body=[], tail=["", "```mermaid", "graph TD"])),
    ("a-closed-block-then-a-bare-fence-line", _fenced(tail=["```"])),
    ("a-closed-block-then-a-fence-line-with-text", _fenced(tail=["``` done"])),
    ("a-closed-block-then-a-tilde-fence-that-nothing-closes", _fenced(tail=["~~~"])),
    ("two-blocks-that-are-not-mermaid", _tree_file("```text", "a", "```", "```text", "b", "```")),
    ("two-blocks-and-the-second-is-neither-mermaid-nor-closed", _tree_file("```mermaid", "a", "```", "```text", "b")),
]

ATTACK_TREE_NOT_MERMAID = [
    ("text", _fenced("```text")),
    ("python", _fenced("```python")),
    ("no-info-string", _fenced("```")),
    ("no-info-string-in-tildes", _fenced("~~~", closer="~~~")),
    ("a-capital-first-letter", _fenced("```Mermaid")),
    ("all-capitals", _fenced("```MERMAID")),
    ("a-longer-word", _fenced("```mermaids")),
    ("a-prefixed-word", _fenced("```xmermaid")),
    ("a-hyphenated-name", _fenced("```mermaid-js")),
    ("a-digit-after-it", _fenced("```mermaid2")),
    ("a-second-word", _fenced("```mermaid title")),
    ("a-second-word-in-tildes", _fenced("~~~mermaid title", closer="~~~")),
    # The info string is trimmed at its two ends and no further (S1P-A74): a space or tab inside it stays, and a renderer takes its first word as the
    # language, so none of these draws a diagram.
    ("a-space-inside-it", _fenced("```mer maid")),
    ("a-tab-inside-it", _fenced("```mer\tmaid")),
    ("a-space-and-a-tab-inside-it", _fenced("``` mer \t maid")),
    ("a-space-after-each-letter", _fenced("```m e r m a i d")),
    ("a-space-inside-it-in-tildes", _fenced("~~~mer maid", closer="~~~")),
    ("a-space-inside-it-and-spaces-around-it", _fenced("```  mer maid  ")),
    ("a-space-inside-it-and-nothing-closes-it", _fenced("```mer maid", closer=None)),
    ("a-space-inside-it-and-an-empty-block", _fenced("```mer maid", body=[])),
    ("an-info-string-of-only-spaces-and-tabs", _fenced("```  \t ")),
    ("an-info-string-of-only-spaces-and-tabs-in-tildes", _fenced("~~~ \t", closer="~~~")),
    ("an-attribute-list", _fenced("```mermaid{theme: dark}")),
    ("braces-around-it", _fenced("```{mermaid}")),
    ("a-dot-before-it", _fenced("```.mermaid")),
    ("punctuation-after-it", _fenced("```mermaid,")),
    ("a-no-break-space-before-it", _fenced("```" + _NBSP + "mermaid")),
    ("a-zero-width-space-after-it", _fenced("```mermaid" + chr(0x200B))),
    ("an-ideographic-space-before-it", _fenced("```" + chr(0x3000) + "mermaid")),
    ("a-backtick-after-it-in-tildes", _fenced("~~~mermaid`", closer="~~~")),
    ("unclosed-and-not-mermaid", _fenced("```text", closer=None)),
    ("a-bare-fence-that-nothing-closes", _fenced("```", closer=None)),
    ("a-lone-fence-line", _tree_file(*_TREE_HEAD, "```")),
    ("a-mermaid-block-inside-another-fence", _tree_file(*_TREE_HEAD, "````text", "```mermaid", *_TREE_BODY, "```", "````")),
]

ATTACK_TREE_UNCLOSED = [
    ("the-closing-fence-is-missing", _fenced(closer=None)),
    ("no-closing-fence-and-no-final-newline", _fenced(closer=None, ending="")),
    ("the-opener-is-the-last-line", _tree_file(*_TREE_HEAD, "```mermaid")),
    ("the-opener-is-the-last-line-and-has-no-newline", _tree_file(*_TREE_HEAD, "```mermaid", ending="")),
    ("a-tilde-closer-for-a-backtick-fence", _fenced(closer="~~~")),
    ("a-backtick-closer-for-a-tilde-fence", _fenced("~~~mermaid", closer="```")),
    ("a-shorter-closer", _fenced("````mermaid", closer="```")),
    ("a-shorter-tilde-closer", _fenced("~~~~mermaid", closer="~~~")),
    ("a-closer-with-text-after-it", _fenced(closer="``` done")),
    ("a-closer-with-another-mark-after-it", _fenced(closer="```~")),
    ("a-closer-with-an-info-string", _fenced(closer="```mermaid")),
    ("a-closer-led-by-a-no-break-space", _fenced(closer=_NBSP + "```")),
    # `unclosed` is checked before `empty-block`: a fence that nothing closes holds no block, so there is no empty one to name (S1P-A75)
    ("an-opener-and-nothing-after-it-in-the-file", _fenced(body=[], closer=None)),
    ("blank-lines-after-the-opener-and-no-closer", _fenced(body=["", "  ", "\t"], closer=None)),
    ("an-empty-body-and-a-closer-with-text-after-it", _fenced(body=[], closer="``` done")),
    ("an-empty-body-and-a-shorter-closer", _fenced("````mermaid", body=[], closer="```")),
]

# A block with no line between its fences, or only blank ones (spaces and tabs only, CommonMark's blank line): the agent wrote no diagram (S1P-A75).
ATTACK_TREE_EMPTY_BLOCK = [
    ("nothing-between-the-fences", _fenced(body=[])),
    ("one-blank-line", _fenced(body=[""])),
    ("two-blank-lines", _fenced(body=["", ""])),
    ("a-line-of-spaces", _fenced(body=["    "])),
    ("a-line-of-a-tab", _fenced(body=["\t"])),
    ("spaces-and-tabs-on-several-lines", _fenced(body=["  ", "\t", " \t ", "", "\t\t"])),
    ("in-tildes", _fenced("~~~mermaid", body=[], closer="~~~")),
    ("blank-lines-in-tildes", _fenced("~~~mermaid", body=["", "  "], closer="~~~")),
    ("a-longer-closer", _fenced(body=[], closer="`````")),
    ("a-closer-with-trailing-spaces-and-a-tab", _fenced(body=["  "], closer="```  \t")),
    ("spaces-around-the-info-string", _fenced("```  mermaid  ", body=[])),
    ("a-fence-led-by-spaces", _fenced("   ```mermaid", body=[""], closer="   ```")),
    ("no-final-newline", _fenced(body=[], ending="")),
    ("the-fence-is-the-first-line", _fenced(head=(), body=[])),
    ("text-outside-the-block-does-not-fill-it", _fenced(body=[""], tail=["", "## Notes", "", *_TREE_BODY])),
    ("a-byte-order-mark-before-the-heading", b"\xef\xbb\xbf" + _fenced(body=[])),
]

ATTACK_TREE_BAD_UTF8 = [
    ("a-lone-continuation-byte", b"\x80"),
    ("a-truncated-two-byte-sequence", b"\xc3"),
    ("a-truncated-four-byte-sequence", b"\xf0\x9f\x98"),
    ("an-overlong-nul", b"\xc0\x80"),
    ("an-overlong-slash", b"\xc0\xaf"),
    ("an-encoded-surrogate", b"\xed\xa0\x80"),
    ("a-code-point-above-the-range", b"\xf4\x90\x80\x80"),
    ("a-latin-1-letter", b"caf\xe9"),
    ("a-byte-that-never-occurs", b"\xff"),
]

# The characters that tachi_parts.forbidden_character returns, from each of its classes and at the edge of each: C0 (a carriage return among
# them), DEL and C1, the separators, the bidi controls and the Unicode tag block. A lone surrogate is a UTF-8 error, and has its own case above.
_TREE_FORBIDDEN = [0x00, 0x01, 0x07, 0x08, 0x0B, 0x0C, 0x0D, 0x1B, 0x1F, 0x7F, 0x80, 0x85, 0x9F, 0x061C, 0x200E, 0x200F, 0x2028, 0x2029, 0x202A, 0x202E,
                   0x2066, 0x2069, 0xE0001, 0xE0041, 0xE007F]
_ALL_TREE_FILES = [case[1] for case in ATTACK_TREE_FORMS] + [case[1] for case in ATTACK_TREE_NO_BLOCK] + [case[1] for case in ATTACK_TREE_SEVERAL] + \
                  [case[1] for case in ATTACK_TREE_NOT_MERMAID] + [case[1] for case in ATTACK_TREE_UNCLOSED] + [case[1] for case in ATTACK_TREE_BAD_UTF8] + \
                  [case[1] for case in ATTACK_TREE_EMPTY_BLOCK] + \
                  [data for code in _TREE_FORBIDDEN for data in _tree_bytes_with(chr(code).encode("utf-8"))]   # forbidden-character: each one planted three ways
# Every character below U+0300 is tried by the sweeps below, and each edge of each class of tachi_parts.forbidden_character above that. A lone surrogate can't be encoded.
_TREE_SWEEP_EDGES = [0x061B, 0x061C, 0x061D, 0x200B, 0x200C, 0x200D, 0x200E, 0x200F, 0x2010, 0x2027, 0x2028, 0x2029, 0x202A, 0x202E, 0x202F, 0x2065, 0x2066,
                     0x2069, 0x206A, 0xD7FF, 0xE000, 0xFEFF, 0xFFFD, 0xFFFF, 0x10000, 0xDFFFF, 0xE0000, 0xE0001, 0xE007F, 0xE0080, 0x10FFFF]


def test_attack_tree_source_takes_the_files_bytes_and_a_text_is_a_callers_bug():
    assert list(inspect.signature(attack_tree_source).parameters) == ["data"]
    good = _fenced()
    assert attack_tree_source(good) == (_TREE_SOURCE, None)
    assert attack_tree_source(bytearray(good)) == (_TREE_SOURCE, None)
    for wrong in (good.decode("utf-8"), None, 7, [good], memoryview(good)):
        with pytest.raises(TypeError, match="bytes"):
            attack_tree_source(wrong)


def test_a_result_is_a_pair_of_a_source_and_no_problem_or_of_no_source_and_a_problem():
    assert len(_ALL_TREE_FILES) >= 200, "premise: every table is in the list, and the 75 files that plant a forbidden character"
    reached = set()
    for data in _ALL_TREE_FILES:
        result = attack_tree_source(data)
        assert type(result) is tuple and len(result) == 2
        source, problem = result
        assert (source is None) != (problem is None), "one of the two is None, and never both or neither"
        assert source is None or type(source) is str
        assert problem is None or problem in _TREE_PROBLEMS, "a problem is one of the contract's seven words, which never quote the file"
        assert source is None or set(source) - {" ", "\t", "\n"}, "a source always holds a line that isn't blank, because a block with none is empty-block (S1P-A75)"
        reached.add(problem)
    assert reached == set(_TREE_PROBLEMS) | {None}, "the tables reach each of the seven words and a source, and no other word is ever returned"


# ---- a file that passes -------------------------------------------------------------------------------------------

@pytest.mark.parametrize("name,data,source", ATTACK_TREE_FORMS, ids=[case[0] for case in ATTACK_TREE_FORMS])
def test_a_tree_file_with_one_closed_mermaid_block_gives_the_lines_between_its_fences(name, data, source):
    assert attack_tree_source(data) == (source, None), name


@pytest.mark.parametrize("name,data,source", ATTACK_TREE_FORMS, ids=[case[0] for case in ATTACK_TREE_FORMS])
def test_the_source_is_what_the_fence_rule_covers_between_the_two_fence_lines(name, data, source):
    """The oracle is ``_unfenced_lines``, the rule of ``match_heading``: one block covers one run of lines, and the source is that run without its
    first and last line."""
    lines = data.decode("utf-8").split("\n")
    outside = {index for index, _ in _unfenced_lines(lines)}
    covered = [index for index in range(len(lines)) if index not in outside]
    assert covered == list(range(covered[0], covered[-1] + 1)), name
    assert "\n".join(lines[covered[0] + 1:covered[-1]]) == source, name


def test_characters_outside_the_forbidden_set_pass_wherever_they_lie():
    """Tab, a no-break space, the joiners, a variation selector, a zero-width space, a soft hyphen, a byte order mark and an astral emoji are not in
    step 10's set, so a label may hold them."""
    for char in ("\t", _NBSP, "\u200c", "\u200d", "\ufe0f", "\u200b", "\u00ad", "\ufeff", "\u2060", "\U0001f600"):
        assert tachi_parts.forbidden_character(char) is None, "premise: %r is not forbidden" % char
        for data in _tree_bytes_with(char.encode("utf-8")):
            assert attack_tree_source(data)[1] is None, repr(char)
        assert attack_tree_source(_fenced(body=["a" + char + "b"])) == ("a" + char + "b", None), repr(char)


# ---- a file that has no block, or several -------------------------------------------------------------------------

@pytest.mark.parametrize("name,data", ATTACK_TREE_NO_BLOCK, ids=[case[0] for case in ATTACK_TREE_NO_BLOCK])
def test_a_text_that_opens_no_fence_is_no_block(name, data):
    assert attack_tree_source(data) == (None, "no-block"), name


@pytest.mark.parametrize("name,data", ATTACK_TREE_SEVERAL, ids=[case[0] for case in ATTACK_TREE_SEVERAL])
def test_a_text_that_opens_two_fences_is_several_blocks_whether_or_not_the_second_closes(name, data):
    assert attack_tree_source(data) == (None, "several-blocks"), name


# ---- a block that is not Mermaid, or not closed ------------------------------------------------------------------

@pytest.mark.parametrize("name,data", ATTACK_TREE_NOT_MERMAID, ids=[case[0] for case in ATTACK_TREE_NOT_MERMAID])
def test_one_block_whose_info_string_is_not_mermaid_is_not_mermaid_closed_or_not(name, data):
    assert attack_tree_source(data) == (None, "not-mermaid"), name


@pytest.mark.parametrize("name,data", ATTACK_TREE_UNCLOSED, ids=[case[0] for case in ATTACK_TREE_UNCLOSED])
def test_a_mermaid_fence_that_nothing_closes_is_unclosed_and_gives_no_source(name, data):
    assert attack_tree_source(data) == (None, "unclosed"), name


@pytest.mark.parametrize("name,data", ATTACK_TREE_EMPTY_BLOCK, ids=[case[0] for case in ATTACK_TREE_EMPTY_BLOCK])
def test_a_closed_mermaid_block_with_no_line_that_holds_more_than_spaces_and_tabs_is_an_empty_block(name, data):
    """The agent wrote no diagram. At ``reconcile`` that makes the batch invalid, so it is retried, and the file never ships a tree with nothing in it."""
    assert attack_tree_source(data) == (None, "empty-block"), name


# ---- a file that is not strict UTF-8, or holds a forbidden character ------------------------------------------------

@pytest.mark.parametrize("name,bad", ATTACK_TREE_BAD_UTF8, ids=[case[0] for case in ATTACK_TREE_BAD_UTF8])
def test_bytes_that_are_not_strict_utf_8_are_refused_wherever_they_lie(name, bad):
    assert attack_tree_source(bad) == (None, "not-utf-8"), name
    for data in _tree_bytes_with(bad):
        assert attack_tree_source(data) == (None, "not-utf-8"), name


def test_a_utf_16_file_is_not_utf_8():
    assert attack_tree_source(_fenced().decode("utf-8").encode("utf-16")) == (None, "not-utf-8")
    assert attack_tree_source(_fenced().decode("utf-8").encode("utf-16-le")) == (None, "forbidden-character"), "no byte order mark: the NULs are the first thing it hits"


@pytest.mark.parametrize("code", _TREE_FORBIDDEN, ids=[hex(code) for code in _TREE_FORBIDDEN])
def test_a_character_that_tachi_parts_forbids_is_refused_wherever_it_lies(code):
    assert tachi_parts.forbidden_character(chr(code)) is not None, "premise: the character is in step 10's set"
    for data in _tree_bytes_with(chr(code).encode("utf-8")):
        assert attack_tree_source(data) == (None, "forbidden-character"), hex(code)


def test_a_character_is_forbidden_in_a_tree_file_exactly_when_tachi_parts_forbids_it():
    """The set has one definition, ``tachi_parts.forbidden_character``, so a later amendment to it reaches the tree files, and the two layers hold
    them to the same set. Every character below U+0300 is tried, and each edge of each class above that. A lone surrogate can't be encoded."""
    forbidden, allowed = 0, 0
    for code in list(range(0x300)) + _TREE_SWEEP_EDGES:
        char = chr(code)
        result = attack_tree_source(_fenced(body=["a" + char + "b"]))
        if tachi_parts.forbidden_character(char) is not None:
            assert result == (None, "forbidden-character"), hex(code)
            forbidden += 1
        else:
            assert result == ("a" + char + "b", None), hex(code)
            allowed += 1
    assert forbidden > 60 and allowed > 700, "premise: the sweep holds both kinds"


def test_a_line_is_blank_only_when_it_holds_spaces_and_tabs_and_nothing_else():
    """CommonMark's blank line (S1P-A75). A block whose lines are all blank is ``empty-block``, and one character of any other kind, another kind of
    whitespace included, is a block that passes: the check is structural, and the diagram's syntax is the renderer's. The same characters as the sweep
    above and every Unicode space, each as the whole body of a block. A newline only ends a line, so it leaves two empty lines, and the block is empty
    all the same."""
    blank, other_whitespace = [], 0
    for code in list(range(0x300)) + _TREE_SWEEP_EDGES + list(range(0x2000, 0x200B)) + [0x1680, 0x205F, 0x3000]:
        char = chr(code)
        if tachi_parts.forbidden_character(char) is not None:
            continue
        result = attack_tree_source(_fenced(body=[char]))
        if char in (" ", "\t", "\n"):
            assert result == (None, "empty-block"), hex(code)
            blank.append(char)
        else:
            assert result == (char, None), hex(code)
            other_whitespace += char.isspace()
    assert blank == ["\t", "\n", " "], "premise: a tab, a newline and a space are the only characters that leave a block blank, and the sweep tries each"
    assert other_whitespace >= 12, "premise: the sweep holds other whitespace, a no-break space and the Unicode spaces among it"


def test_a_crlf_file_is_refused_for_its_carriage_returns_and_the_lf_file_reads():
    """A carriage return is in the set (S1P-A18), so a CRLF file is refused, and so is one carriage return anywhere. That is why the bytes are read as
    bytes: a text-mode read would turn each into a newline, and the file would pass."""
    lf = _fenced()
    assert attack_tree_source(lf) == (_TREE_SOURCE, None)
    assert attack_tree_source(lf.replace(b"\n", b"\r\n")) == (None, "forbidden-character")
    assert attack_tree_source(lf.replace(b"\n", b"\r")) == (None, "forbidden-character")
    assert attack_tree_source(lf.replace(b"\n```\n", b"\n```\r\n")) == (None, "forbidden-character"), "one carriage return, after the closing fence"
    assert attack_tree_source(lf.replace(b"\n```\n", b"\n```\r\n").decode("utf-8").replace("\r", "").encode("utf-8")) == (_TREE_SOURCE, None)


def test_the_checks_run_in_the_contracts_order_and_the_first_to_fail_names_the_problem():
    two_blocks = _fenced(tail=["```text", "x", "```"])
    assert attack_tree_source(two_blocks) == (None, "several-blocks")
    assert attack_tree_source(two_blocks + b"\x00") == (None, "forbidden-character"), "the characters are checked before the blocks are counted"
    assert attack_tree_source(two_blocks + b"\x00\xff") == (None, "not-utf-8"), "UTF-8 is checked before the characters"
    assert attack_tree_source(b"no block here\x00") == (None, "forbidden-character")
    assert attack_tree_source(b"no block here\x00\xff") == (None, "not-utf-8")
    assert attack_tree_source(_tree_file("```text", "a", "```", "```text", "b")) == (None, "several-blocks"), "two fences, whatever their info strings and closers"
    assert attack_tree_source(_fenced("```text", closer=None)) == (None, "not-mermaid"), "the info string is checked before the closer"
    assert attack_tree_source(_fenced(closer=None)) == (None, "unclosed")
    assert attack_tree_source(_fenced(closer=None, tail=["more prose"])) == (None, "unclosed"), "an unclosed fence runs to the end and covers the prose"
    # `empty-block` is the last check (S1P-A75): each earlier one names its problem first, whether or not the block has anything in it
    assert attack_tree_source(_fenced(body=[])) == (None, "empty-block")
    assert attack_tree_source(_fenced(body=[]) + b"\xff") == (None, "not-utf-8")
    assert attack_tree_source(_fenced(body=[]) + b"\x00") == (None, "forbidden-character")
    assert attack_tree_source(_fenced(body=[], tail=["```text", "x", "```"])) == (None, "several-blocks")
    assert attack_tree_source(_fenced("```text", body=[])) == (None, "not-mermaid")
    assert attack_tree_source(_fenced("```mer maid", body=[])) == (None, "not-mermaid")
    assert attack_tree_source(_fenced(body=[], closer=None)) == (None, "unclosed")
    assert attack_tree_source(_tree_file(*_TREE_HEAD, "```", "```")) == (None, "not-mermaid"), "a bare pair of fence lines has no info string"


def _faulty_tree(blocks, not_mermaid, unclosed, empty, forbidden, bad_utf8):
    """A tree file with the faults that are switched on. ``blocks`` is ``"none"``, ``"one"`` or ``"several"``: the second block is always a text block, and
    ``unclosed`` leaves the last block's fence open, so the second block is the one that is left open when there are two."""
    lines = list(_TREE_HEAD)
    if blocks == "none":
        lines.append("No diagram was written.")
    else:
        closing = [] if unclosed and blocks == "one" else ["```"]
        lines += ["```" + ("text" if not_mermaid else "mermaid")] + ([] if empty else ["graph TD"]) + closing
        if blocks == "several":
            lines += ["", "```text", "x"] + ([] if unclosed else ["```"])
    return _tree_file(*lines) + (b"\x00" if forbidden else b"") + (b"\xff" if bad_utf8 else b"")


def test_the_first_fault_in_the_contracts_order_names_the_problem_for_every_combination_of_faults():
    """All 96 files that six switches make: the bytes, the characters, the number of blocks, the info string, the closer and the content of the block.
    The contract's order is the one list below: the first fault that a file has is the one that is named."""
    checked = {}
    for blocks, not_mermaid, unclosed, empty, forbidden, bad_utf8 in itertools.product(("none", "one", "several"), *[(False, True)] * 5):
        if bad_utf8:
            expected = (None, "not-utf-8")
        elif forbidden:
            expected = (None, "forbidden-character")
        elif blocks == "none":
            expected = (None, "no-block")
        elif blocks == "several":
            expected = (None, "several-blocks")
        elif not_mermaid:
            expected = (None, "not-mermaid")
        elif unclosed:
            expected = (None, "unclosed")
        elif empty:
            expected = (None, "empty-block")
        else:
            expected = ("graph TD", None)
        data = _faulty_tree(blocks, not_mermaid, unclosed, empty, forbidden, bad_utf8)
        assert attack_tree_source(data) == expected, (blocks, not_mermaid, unclosed, empty, forbidden, bad_utf8)
        checked[expected[1]] = checked.get(expected[1], 0) + 1
    assert sorted(checked, key=str) == sorted(_TREE_PROBLEMS + [None], key=str), "premise: the 96 files name each problem and one is a pass"
    assert checked[None] == 1 and checked["empty-block"] == 1 and checked["unclosed"] == 2, checked


# ---- shipped files, a fuzz run and a hostile file ------------------------------------------------------------------

def test_every_shipped_tree_file_reads_as_one_mermaid_block():
    """The examples hold standalone tree files in the shape that agents write. Each one passes the checks that ``reconcile`` and ``trees`` hold a new
    tree to, so the rule refuses nothing that the pipeline has shipped, and the source is the diagram."""
    paths = sorted((REPO_ROOT / "examples").rglob("attack-trees/*-attack-tree.md"))
    assert len(paths) >= 100
    for path in paths:
        relative = path.relative_to(REPO_ROOT).as_posix()
        data = path.read_bytes()
        source, problem = attack_tree_source(data)
        assert problem is None, (relative, problem)
        assert source and source in data.decode("utf-8"), relative
        assert source.split()[0] in ("graph", "flowchart"), relative


_TREE_FUZZ_LINES = ["", "prose", "# A heading", "graph TD", "    A --> B", "```", "```mermaid", "```text", "```mermaid ", "``` mermaid", "````", "````mermaid",
                    "`````", "~~~", "~~~mermaid", "~~~~", "  ```mermaid", "\t```", "``` done", "```a`b", "``", "text ``` text", _NBSP + "```mermaid", "~~~ x`y",
                    "  ", " \t ", _NBSP]   # the last three: two blank lines, and a line of another kind of whitespace, which isn't blank


def test_a_fuzzed_file_gets_the_verdict_that_its_fences_give():
    """Random files from fence-shaped lines. The verdict is worked out again from the roles of the lines and from ``_unfenced_lines``, so the control
    flow of the function (its early return at a second fence, its order of checks) is held to the contract's wording."""
    rng = random.Random(374159)
    seen = {}
    for _ in range(6000):
        lines = [rng.choice(_TREE_FUZZ_LINES) for _ in range(rng.randint(0, 9))]
        data = ("\n".join(lines) + rng.choice(["", "\n"])).encode("utf-8")
        text_lines = data.decode("utf-8").split("\n")
        roles = [role for _, _, role in _fence_roles(text_lines)]
        if roles.count("open") == 0:
            expected = (None, "no-block")
        elif roles.count("open") > 1:
            expected = (None, "several-blocks")
        else:
            first = roles.index("open")
            opener = text_lines[first].lstrip(" \t")
            info = opener.lstrip(opener[0])
            if not re.fullmatch(r"[ \t]*mermaid[ \t]*", info):
                expected = (None, "not-mermaid")
            elif "close" not in roles:
                expected = (None, "unclosed")
            else:
                last = roles.index("close")
                outside = {index for index, _ in _unfenced_lines(text_lines)}
                assert [index for index in range(len(text_lines)) if index not in outside] == list(range(first, last + 1)), repr(data)
                block = text_lines[first + 1:last]
                expected = (None, "empty-block") if all(set(line) <= {" ", "\t"} for line in block) else ("\n".join(block), None)
        assert attack_tree_source(data) == expected, repr(data)
        seen[expected[1]] = seen.get(expected[1], 0) + 1
    assert all(seen.get(verdict, 0) >= 20 for verdict in (None, "no-block", "several-blocks", "not-mermaid", "unclosed", "empty-block")), seen


def test_a_hostile_file_at_the_cap_is_read_in_one_linear_pass():
    started = time.perf_counter()
    cap = tachi_parts.MAX_PART_BYTES
    assert attack_tree_source(b"```\n" * (cap // 4)) == (None, "several-blocks"), "the second fence ends the scan"
    assert attack_tree_source(b"```mermaid\n" + b"a" * (cap - 100) + b"\n```\n") == ("a" * (cap - 100), None), "one very long line"
    assert attack_tree_source(b"```" + b"x" * (cap - 100) + b"\n```\n") == (None, "not-mermaid"), "a very long info string"
    assert attack_tree_source(b"`" * (cap - 100)) == (None, "not-mermaid"), "a very long fence mark"
    assert attack_tree_source(b"\n" * cap) == (None, "no-block"), "a very long run of empty lines"
    assert attack_tree_source(b"```mermaid\n" + b"\n" * (cap - 100) + b"```\n") == (None, "empty-block"), "a very long block of empty lines"
    assert attack_tree_source(b"```mermaid\n" + b" \t" * ((cap - 100) // 2) + b"\n```\n") == (None, "empty-block"), "one very long blank line"
    assert attack_tree_source(b"```mermaid\n" + b" \n" * ((cap - 100) // 2) + b"x\n```\n") == (" \n" * ((cap - 100) // 2) + "x", None), "blank lines, then one"
    body = ["    A%d --> B%d" % (number, number) for number in range(30000)]
    assert attack_tree_source(_fenced(body=body)) == ("\n".join(body), None), "many lines in the block"
    assert time.perf_counter() - started < 5, "a tree file is no longer read in one linear pass"


# =============================================================================
# Feature 374 (PR 2, W3', T120): the readers of the outcome record (ADR-050 D13, FR-K4.1)
#
# `detect_artifacts` reads the record first and falls back to the chain file's presence only when there is none. `read_chain_outcome` is the
# readers' one entry to the record (it reads threats.md, then `parse_chain_outcome`), and `chain_outcome_text` is the line that a report prints.
# The chain heading's ID is `tachi_parts`' chain pattern, CHAIN-[0-9]{3,6}.
# =============================================================================

_CHAIN_FILE = "---\nschema_version: \"1.1\"\n---\n\n# Chains\n\n### CHAIN-001: A chain\n\n**Layers**: L2 \u2192 L3\n**Max Severity**: High\n**Surfaced**: Yes\n"


def _run_dir(tmp_path, record=None, chain_file=True, threats=True, raw=None):
    """A run directory: ``threats.md`` holding ``record`` (the text after the label) when there is one, and ``attack-chains.md``."""
    if threats:
        body = _in_a_threat_model(*([_record_line(record)] if record is not None else [])) if raw is None else raw
        (tmp_path / "threats.md").write_text(body, encoding="utf-8")
    if chain_file:
        (tmp_path / "attack-chains.md").write_text(_CHAIN_FILE if chain_file is True else chain_file, encoding="utf-8")
    return tmp_path


def test_read_chain_outcome_is_parse_chain_outcome_of_the_threats_file(tmp_path):
    _run_dir(tmp_path, _WRITTEN_VALUE, chain_file=False)
    text = (tmp_path / "threats.md").read_text(encoding="utf-8")
    assert read_chain_outcome(tmp_path) == parse_chain_outcome(text)
    assert read_chain_outcome(tmp_path)["form"] == "written"
    assert read_chain_outcome(str(tmp_path)) == parse_chain_outcome(text), "a path as text reads the same"


@pytest.mark.parametrize("make", ["missing", "not-utf-8", "a-directory"])
def test_read_chain_outcome_reads_a_file_it_cannot_use_as_no_record(tmp_path, make):
    if make == "not-utf-8":
        (tmp_path / "threats.md").write_bytes(b"\xff\xfe" + _record_line("skipped (x)").encode("ascii"))
    elif make == "a-directory":
        (tmp_path / "threats.md").mkdir()
    assert read_chain_outcome(tmp_path) == parse_chain_outcome("")
    assert read_chain_outcome(tmp_path)["form"] == "absent"


@pytest.mark.parametrize("value, shown", [
    (_WRITTEN_VALUE, _WRITTEN_VALUE),
    ("0 chains passed filter (no candidate links); candidates 4", "0 chains passed filter (no candidate links); candidates 4"),
    ("skipped (inventory missing)", "skipped (inventory missing)"),
])
def test_chain_outcome_text_is_the_records_own_text_for_the_three_forms(value, shown):
    assert chain_outcome_text(parse_chain_outcome(_record_line(value))) == shown


def test_chain_outcome_text_words_a_record_that_is_no_form_as_the_checks_rewrite_does():
    assert chain_outcome_text(parse_chain_outcome(_record_line("maybe"))) == "skipped (outcome record malformed)"
    assert chain_outcome_text(parse_chain_outcome(_record_line("chains written (9); candidates 5; surfaced 3"))) == "skipped (outcome record malformed)"
    two = _record_line("skipped (x)") + "\n" + _record_line(_WRITTEN_VALUE)
    assert chain_outcome_text(parse_chain_outcome(two)) == "skipped (multiple outcome records)"


@pytest.mark.parametrize("text", ["", "no record here", "```\n" + _record_line("skipped (x)") + "\n```\n", "```\n" + _record_line("skipped (x)")])
def test_chain_outcome_text_is_none_when_there_is_no_record(text):
    outcome = parse_chain_outcome(text)
    assert outcome["form"] == "absent"
    assert chain_outcome_text(outcome) is None, "a fenced line is no record, and a fence that nothing closes hides the rest"


def test_chain_outcome_text_never_carries_text_outside_the_contracts_alphabet():
    for value in ('skipped (a "quote")', "skipped (back\\slash)", "skipped (x;y)", "skipped ()", "0 chains passed filter ( ); candidates 1"):
        shown = chain_outcome_text(parse_chain_outcome(_record_line(value)))
        assert shown == "skipped (outcome record malformed)", value


# ---- detect_artifacts: the record first -----------------------------------------------------------------------------

def test_detect_artifacts_without_a_record_falls_back_to_the_files_presence(tmp_path):
    _run_dir(tmp_path)
    assert detect_artifacts(tmp_path)["has_attack_chains"] is True


def test_detect_artifacts_without_a_record_and_without_a_file_has_no_chains(tmp_path):
    _run_dir(tmp_path, chain_file=False)
    assert detect_artifacts(tmp_path)["has_attack_chains"] is False


def test_detect_artifacts_with_a_written_record_and_the_file_has_chains(tmp_path):
    _run_dir(tmp_path, _WRITTEN_VALUE)
    assert detect_artifacts(tmp_path)["has_attack_chains"] is True


def test_detect_artifacts_with_a_written_record_and_no_file_has_no_chains(tmp_path):
    _run_dir(tmp_path, _WRITTEN_VALUE, chain_file=False)
    assert detect_artifacts(tmp_path)["has_attack_chains"] is False


def test_detect_artifacts_with_a_written_record_and_an_empty_file_has_no_chains(tmp_path):
    _run_dir(tmp_path, _WRITTEN_VALUE, chain_file=False)
    (tmp_path / "attack-chains.md").write_text("", encoding="utf-8")
    assert detect_artifacts(tmp_path)["has_attack_chains"] is False


@pytest.mark.parametrize("value", ["0 chains passed filter (no candidate links); candidates 3", "skipped (inventory missing)",
                                   "maybe", "skipped (x)\n" + _record_line("skipped (y)")],
                         ids=["zero", "skipped", "malformed", "multiple"])
def test_detect_artifacts_never_takes_a_file_beside_any_other_record_for_complete_output(tmp_path, value):
    _run_dir(tmp_path, value)
    assert detect_artifacts(tmp_path)["has_attack_chains"] is False, "the record governs, whatever file lies beside it"


def test_detect_artifacts_reads_a_record_in_a_fence_as_no_record(tmp_path):
    _run_dir(tmp_path, raw="# T\n\n```\n" + _record_line("skipped (x)") + "\n```\n")
    assert detect_artifacts(tmp_path)["has_attack_chains"] is True, "a fenced line is no record, so the file's presence decides"


def test_detect_artifacts_leaves_its_other_keys_as_they_were(tmp_path):
    (tmp_path / "plain").mkdir()
    (tmp_path / "recorded").mkdir()
    plain = detect_artifacts(_run_dir(tmp_path / "plain"))
    recorded = detect_artifacts(_run_dir(tmp_path / "recorded", "skipped (x)"))
    assert sorted(plain) == sorted(recorded), "no key is added, so a caller's loop over them is unchanged"
    assert {key: value for key, value in plain.items() if key != "has_attack_chains"} == \
           {key: value for key, value in recorded.items() if key != "has_attack_chains"}


# ---- the chain heading's ID: CHAIN-[0-9]{3,6} -------------------------------------------------------------------------

def _chain_section(chain_id):
    return "# Chains\n\n## 2. Chain Details\n\n### %s: A title\n\n**Layers**: L2 \u2192 L3\n**Max Severity**: High\n**Surfaced**: Yes\n" % chain_id


@pytest.mark.parametrize("chain_id", ["CHAIN-001", "CHAIN-099", "CHAIN-100", "CHAIN-1000", "CHAIN-12345", "CHAIN-999999"])
def test_parse_attack_chains_reads_an_id_of_three_to_six_digits(chain_id):
    assert [chain["chain_id"] for chain in parse_attack_chains(_chain_section(chain_id))] == [chain_id]


@pytest.mark.parametrize("chain_id", ["CHAIN-1", "CHAIN-12", "CHAIN-1000000", "CHAIN-00x", "CHAIN-\u0661\u0662\u0663", "chain-001", "CHAIN-001-2"])
def test_parse_attack_chains_ignores_a_heading_whose_id_is_outside_the_pattern(chain_id):
    assert parse_attack_chains(_chain_section(chain_id)) == []


def test_parse_attack_chains_reads_wide_ids_in_file_order_and_ends_each_section_at_the_next():
    text = _chain_section("CHAIN-999").rstrip("\n") + "\n\n### CHAIN-1000: Next\n\n**Layers**: L1 \u2192 L4\n**Max Severity**: Low\n**Surfaced**: No\n"
    chains = parse_attack_chains(text)
    assert [(chain["chain_id"], chain["layers"], chain["surfaced"]) for chain in chains] == [("CHAIN-999", ["L2", "L3"], True),
                                                                                           ("CHAIN-1000", ["L1", "L4"], False)]


# =============================================================================
# Feature 488 (T079): Section 9's fence is found in linear time, with the old pattern's result
# =============================================================================

# The pattern that the reader used until T079. It backtracks over a run of blank lines that no closing fence follows, so it is kept here
# as the oracle only.
OLD_SECTION_9_FENCE = re.compile(r"```yaml\s*\n(.*?)\n```", re.DOTALL)
FENCE_PIECES = ("```yaml", "```", "\n", " ", "\t", "\x0b", "x", "A-1: []")


def _old_fence(text):
    found = OLD_SECTION_9_FENCE.search(text)
    return None if found is None else found.group(1)


def test_section_9_reader_matches_the_old_pattern():
    draw = random.Random(488)
    weights = (6, 4, 8, 3, 1, 1, 2, 2)
    found = 0
    for _ in range(20000):
        text = "".join(draw.choices(FENCE_PIECES, weights, k=draw.randint(0, 14)))
        expected = _old_fence(text)
        found += expected is not None
        assert tachi_parsers._first_yaml_fence(text) == expected, repr(text)
    assert 2000 < found < 18000, "premise: the draw gives texts with a block and texts without one"


@pytest.mark.parametrize("text", ["```yaml\n\n```", "```yaml \n```", "```yaml\n \n\t\n```", "```yaml\nA-1: []\n\n```", "```yaml\r\n\r\n```",
                                  "```yaml\u2028\n\u00a0\n```", "```yaml```yaml\n\n```", "```yaml x\n```yaml\nb\n```", "```yaml\n```", "```yaml"],
                         ids=lambda text: "len-%d" % len(text))
def test_section_9_reader_matches_the_old_pattern_where_the_blank_run_reaches_the_closing_fence(text):
    assert tachi_parsers._first_yaml_fence(text) == _old_fence(text), repr(text)


def test_section_9_reader_is_linear_on_an_unclosed_fence():
    content = "## 9. Source Attribution\n\n```yaml" + "\n" * 200000
    started = time.perf_counter()
    block = tachi_parsers._extract_source_attribution_block(content)
    elapsed = time.perf_counter() - started
    assert block == {}
    assert elapsed < 1.0, "%.1f s" % elapsed
