"""Tests for Feature 488 PR 1's scoring rules in ``scripts/tachi_scoring_rules.py`` (T007; contract pr1 §12).

The resolver's label table is in ``test_trust_resolver.py``, and the helpers (``make_row`` and its kin) are
``test_tachi_scoring_rules.py``'s. Every fixture is synthetic, and every expected score is worked from the contract's
rules and the CVSS 3.1 equations.

These are the rules that need no render. What only a render shows (§4a's lines, §9 through ``_carry``, §10, SC-1, SC-9,
FR-1 and FR-2) is in ``test_render_risk_scores.py``; the router's category cases are in ``test_tachi_scoring_rules.py``.

Sections
--------
1. The carried CVSS decision table, step by step (§1)
2. ``derived_cause`` (§1)
3. §1's precedence in the reader: the retired flags and the two persistent ones
4. The rules marker (§2)
5. The entry-point raise, the reachability score and ``raised_by`` (§4), with FR-7.2 over the shipped examples
6. Architecture-change facts and flow neighbours (§5)
7. ``rule_change_corrections``, row by row (§6)
8. The peer router's ``rescore`` and same-category cases (§7)
9. ``borrowed_from`` (§8)
10. The variance tool, ``tests/tools/score_variance.py`` (§11)

Standard library and pytest only, and Python 3.9 syntax.
"""
from __future__ import annotations

import dataclasses
import hashlib
import time

import pytest

from ..tools import score_variance
from .test_tachi_scoring_rules import (ABOVE, D, EXAMPLES, LOW, MAXV, TAMPER, V1, X3, _check_vector, _escaped, _inputs, _read,
                                       _renderer_doc, _renderer_row, make_row, rules, tachi_parsers)

# =============================================================================
# 1. The carried CVSS decision table (pr1 §1)
# =============================================================================

NO_VECTOR = "unverifiable:cvss_base:no-vector"
MISSING = "input:cvss_base:missing"
RETAGGED = "retagged:cvss_base:asset-tags"
BOUND = "corrected:cvss_base:bound-removed"
UNRECORDED = "unchecked:cvss_base:assessed-unrecorded"
WRONG = "corrected:cvss_base:vector"

PII = ("pii",)


def _legacy(stored, vector=TAMPER, recorded=None, finding_id="T-1"):
    return make_row(finding_id, cvss_vector=vector, cvss_base=None if stored is None else D(stored), tags_used=recorded)


def _renderer(stored, vector=TAMPER, recorded=(), bounds=None):
    return _renderer_row(None if stored is None else D(stored), cvss_vector=vector, tags_used=recorded,
                         score_bounds=None if bounds is None else (D(bounds[0]), D(bounds[1])))


# (label, row, this run's tags, cvss_base, flag, step, assessed, also)
# TAMPER's base is 7.1, and pii gives it 8.3. X3's base is 7.2, and auth raises it to 10.0. ABOVE's base is 9.4, and
# safety raises it to 9.8. MAXV is 10.0 and every tag is a no-op on it. LOW is 0.0.
TABLE = [
    # step 1: no vector
    ("1: legacy, no vector", make_row(cvss_vector=None, vector_source=None, cvss_base=D("6.6")), PII,
     "6.6", NO_VECTOR, "1", None, ()),
    ("1: renderer, no vector", make_row(form="renderer", cvss_vector=None, vector_source=None, cvss_base=D("6.6")), PII,
     "6.6", NO_VECTOR, "1", None, ()),
    ("1: no vector and no score", make_row(cvss_vector=None, vector_source=None, cvss_base=None), PII,
     None, NO_VECTOR, "1", None, ()),
    # missing: a vector and no stored score
    ("missing: legacy under a tag", _legacy(None), PII, "8.3", MISSING, "missing", "7.1", ()),
    ("missing: renderer, no tags", _renderer(None), (), "7.1", MISSING, "missing", "7.1", ()),
    ("missing: no bound on the new score", _legacy(None, MAXV, finding_id="S-1"), (), "10.0", MISSING, "missing", "10.0", ()),
    # step 2: s == new(v, tags)
    ("2: legacy, no tags", _legacy("7.1"), (), "7.1", None, "2", "7.1", ()),
    ("2: legacy under a tag", _legacy("8.3"), PII, "8.3", None, "2", "7.1", ()),
    ("2: renderer under a tag", _renderer("8.3", recorded=PII), PII, "8.3", None, "2", "7.1", ()),
    ("2: before 3 when this run's tags give the score", _legacy("8.3", recorded=()), PII, "8.3", None, "2", "7.1", ()),
    ("2: an elevated vector above 9.2 passes unflagged", _legacy("10.0", MAXV), PII, "10.0", None, "2", "10.0", ()),
    ("2: assessed above 9.2 keeps its score", _legacy("9.4", ABOVE), ("safety",), "9.4", None, "2", "9.4", ()),
    ("2: the old ceiling clause, base within 9.2", _legacy("9.2", X3), ("auth",), "9.2", None, "2", "7.2", ()),
    ("2: no bound, so 10.0 stands for a spoofing row", _legacy("10.0", MAXV, finding_id="S-1"), (),
     "10.0", None, "2", "10.0", ()),
    # step 3: s == new(v, recorded), with () for a row that records no tags
    ("3: a recorded tag was removed", _legacy("8.3", recorded=PII), (), "7.1", RETAGGED, "3", "7.1", ()),
    ("3: the recorded tag was swapped", _legacy("8.3", recorded=PII), ("safety",), "8.1", RETAGGED, "3", "7.1", ()),
    ("3: a recorded empty set, a tag added", _legacy("7.1", recorded=()), PII, "8.3", RETAGGED, "3", "7.1", ()),
    ("3: no tags recorded, a tag added", _legacy("7.1"), PII, "8.3", RETAGGED, "3", "7.1", ()),
    ("3: renderer, a tag added", _renderer("7.1"), PII, "8.3", RETAGGED, "3", "7.1", ()),
    ("3: renderer, a tag removed", _renderer("8.3", recorded=PII), (), "7.1", RETAGGED, "3", "7.1", ()),
    ("3: renderer with no tags recorded", _renderer("7.1", recorded=None), PII, "8.3", RETAGGED, "3", "7.1", ()),
    # step 4, recorded tags: only they are tried (8.9 is the privilege-escalation floor)
    ("4 recorded: the tags did not move it", _legacy("8.9", recorded=PII), PII, "8.3", BOUND, "4", "7.1", ()),
    ("4 recorded: the tags moved it too", _legacy("8.9", recorded=PII), (), "7.1", BOUND, "4", "7.1", (RETAGGED,)),
    ("6: a clamp that only () explains, under recorded tags", _legacy("7.2", recorded=PII), (), "7.1", WRONG, "6", "7.1", ()),
    # step 4, a recorded empty set counts as recorded
    ("4 empty: the tags moved it too", _legacy("8.9", recorded=()), PII, "8.3", BOUND, "4", "7.1", (RETAGGED,)),
    ("4 empty: no tag now either", _legacy("7.2", recorded=()), (), "7.1", BOUND, "4", "7.1", ()),
    # step 4, no tags recorded: this run's tags first, then ()
    ("4 unrecorded: this run's tags explain it", _legacy("8.9"), PII, "8.3", BOUND, "4", "7.1", ()),
    ("4 unrecorded: only () explains it", _legacy("7.2"), PII, "8.3", BOUND, "4", "7.1", (RETAGGED,)),
    ("4 unrecorded: no tags either way", _legacy("5.3"), (), "7.1", BOUND, "4", "7.1", ()),
    ("4: the old ceiling clause, base above 9.2", _legacy("9.2", ABOVE), ("safety",), "9.4", BOUND, "4", "9.4", ()),
    # step 4 in renderer form: the row's stored bounds, and no others
    ("4 renderer: its stored ceiling", _renderer("8.1", MAXV, bounds=("6.1", "8.1")), (), "10.0", BOUND, "4", "10.0", ()),
    ("4 renderer: a stored floor under tags added since", _renderer("8.9", bounds=("8.9", "10.0")), PII,
     "8.3", BOUND, "4", "7.1", (RETAGGED,)),
    ("4 renderer: no tags recorded, this run's first", _renderer("8.9", recorded=None, bounds=("8.9", "10.0")), PII,
     "8.3", BOUND, "4", "7.1", ()),
    ("4 renderer: the modifier lifted a clamped score", _renderer("9.2", ABOVE, ("safety",), ("6.1", "8.1")), ("safety",),
     "9.4", BOUND, "4", "9.4", ()),
    ("6 renderer: another category's bound", _renderer("5.3", MAXV, bounds=("6.1", "8.1")), (),
     "10.0", WRONG, "6", "10.0", ()),
    ("6 renderer: no stored bounds, so no old score", _renderer("8.1", MAXV), (), "10.0", WRONG, "6", "10.0", ()),
    # step 5: legacy form, a tag, and 9.2 < s < base(elevate(v, tags))
    ("5: between the ceiling and the elevated score", _legacy("9.5", X3), ("auth",), "9.5", UNRECORDED, "5", None, ()),
    ("5: just under the elevated score", _legacy("9.9", X3), ("auth",), "9.9", UNRECORDED, "5", None, ()),
    ("5: an elevated vector under its base", _legacy("9.5", MAXV), PII, "9.5", UNRECORDED, "5", None, ()),
    ("6: the elevated score itself is outside 5", _legacy("10.0", X3), ("auth",), "9.2", WRONG, "6", "7.2", ()),
    ("6: no tag, so no 5", _legacy("9.5", X3), (), "7.2", WRONG, "6", "7.2", ()),
    ("6: renderer form has no 5", _renderer("9.5", X3), ("auth",), "9.2", WRONG, "6", "7.2", ()),
    # step 6: otherwise
    ("6: a wrong score under a tag", _legacy("3.0", X3), PII, "9.2", WRONG, "6", "7.2", ()),
    ("6: out of range", _legacy("91"), (), "7.1", WRONG, "6", "7.1", ()),
    ("6: off the grid", _renderer("7.15"), (), "7.1", WRONG, "6", "7.1", ()),
    ("6: no tag set or bound gives it", _legacy("5.0", recorded=PII), PII, "8.3", WRONG, "6", "7.1", ()),
]
TABLE_IDS = [case[0] for case in TABLE]


def _score(text):
    return None if text is None else D(text)


@pytest.mark.parametrize("label,row,tags,value,flag,step,assessed,also", TABLE, ids=TABLE_IDS)
def test_the_first_matching_step_decides(label, row, tags, value, flag, step, assessed, also):
    check = _check_vector(row, tags)
    assert (check.cvss_base, check.flag, check.step, check.assessed, check.also) == (
        _score(value), flag, step, _score(assessed), also), label


@pytest.mark.parametrize("row,tags", [(case[1], case[2]) for case in TABLE if case[1].cvss_vector is not None],
                         ids=[case[0] for case in TABLE if case[1].cvss_vector is not None])
def test_the_next_run_moves_no_score_that_this_one_rendered(row, tags):
    """§6 and SC-9: each form stays its form (a legacy finding gains no sub-scores by being carried), the rendered score
    passes at step 2, and a score that step 5 kept is kept again."""
    first = _check_vector(row, tags)
    written = dataclasses.replace(row, tags_used=tags, score_bounds=None, stored=dict(row.stored, cvss_base=first.cvss_base))
    second = _check_vector(written, tags)
    assert (second.cvss_base, second.also) == (first.cvss_base, ())
    assert (second.flag, second.step) == ((UNRECORDED, "5") if first.step == "5" else (None, "2"))


def test_a_check_carries_no_second_flag_by_default():
    assert rules.VectorCheck(D("7.1"), None, "2").also == ()
    assert rules.VectorCheck(D("7.1"), None, "2").assessed is None


# =============================================================================
# 2. derived_cause (pr1 §1)
# =============================================================================

# (label, stored, rendered, under the baseline's tags, under the stored inputs, upstream, the cause)
DERIVED = [
    ("no stored value", None, D("6.0"), D("6.0"), D("6.0"), "rule-change", None),
    ("unmoved", D("6.0"), D("6.0"), D("5.0"), D("4.0"), "rule-change", None),
    ("unmoved, written with two decimals", D("7.10"), D("7.1"), D("5.0"), D("5.0"), None, None),
    ("the tags alone", D("6.0"), D("7.0"), D("6.0"), D("5.0"), None, "asset-tags"),
    ("the tags before a rule that also explains it", D("6.0"), D("7.0"), D("6.0"), D("6.0"), "rule-change", "asset-tags"),
    ("a rule change", D("6.0"), D("7.0"), D("7.0"), D("6.0"), "rule-change", "rule-change"),
    ("a rule change and the tags: the rule", D("6.0"), D("8.0"), D("7.0"), D("6.0"), "rule-change", "rule-change"),
    ("an architecture change", D("6.0"), D("7.0"), D("7.0"), D("6.0"), "trust-or-flows-differ", "trust-or-flows-differ"),
    ("no upstream cause", D("6.0"), D("7.0"), D("7.0"), D("6.0"), None, "error"),
    ("the stored value was not the old rule's", D("9.0"), D("7.0"), D("7.0"), D("6.0"), "rule-change", "error"),
    ("band unmoved", "High", "High", "Low", "Low", "rule-change", None),
    ("no stored band", None, "High", "High", "High", "rule-change", None),
    ("band moved by the tags", "Medium", "High", "Medium", "Medium", None, "asset-tags"),
    ("band moved by a rule change", "Medium", "High", "High", "Medium", "rule-change", "rule-change"),
    ("band moved by an architecture change", "High", "Medium", "Medium", "High", "trust-or-flows-differ",
     "trust-or-flows-differ"),
    ("band no cause explains", "Critical", "High", "High", "Medium", "rule-change", "error"),
]


@pytest.mark.parametrize("label,stored,rendered,baseline_tags,stored_inputs,upstream,cause", DERIVED,
                         ids=[case[0] for case in DERIVED])
def test_a_derived_value_takes_the_first_cause_that_explains_the_stored_one(label, stored, rendered, baseline_tags,
                                                                          stored_inputs, upstream, cause):
    assert rules.derived_cause(stored=stored, rendered=rendered, under_baseline_tags=baseline_tags,
                               under_stored_inputs=stored_inputs, upstream=upstream) == cause, label


def test_the_derived_band_cause_agrees_with_classify_band_change():
    """§1: ``asset-tags`` is exactly ``classify_band_change``'s retag, and a rule change its correction."""
    bands = ("Critical", "High", "Medium", "Low")
    for stored in bands:
        for rendered in bands:
            for with_tags in bands:
                if stored == rendered:
                    continue
                change = rules.classify_band_change(stored_band=stored, rendered_band=rendered,
                                                    band_with_baseline_tags=with_tags)
                cause = rules.derived_cause(stored=stored, rendered=rendered, under_baseline_tags=with_tags,
                                            under_stored_inputs=stored, upstream="rule-change")
                assert cause == ("asset-tags" if change.startswith("retagged") else "rule-change"), (stored, rendered,
                                                                                                  with_tags)


# =============================================================================
# 3. §1's precedence in the reader (§8): the retired flags and the persistent ones
# =============================================================================

_FLAG_SEPARATOR = "|----|------|-------|--------|----------|-------|\n"


def test_a_baselines_retired_flags_are_dropped_without_error_and_only_the_persistent_two_are_kept(tmp_path):
    rows = (
        ("unchecked", "cvss_base", "borrowed-primary=S-1"),
        ("unchecked", "reachability", "rule-not-applied"),
        ("unchecked", "reachability", "compound-trust-label"),   # retired
        ("unchecked", "cvss_base", "bound-n17c"),                # retired
        ("unchecked", "cvss_base", "borrowed-primary=none"),     # no finding ID
        ("unchecked", "cvss_base", "assessed-unrecorded"),
        ("corrected", "cvss_base", "bound-removed"),
        ("retagged", "cvss_base", "asset-tags"),
    )
    document = _renderer_doc(_escaped(_inputs()))
    assert document.count(_FLAG_SEPARATOR) == 1
    document = document.replace(_FLAG_SEPARATOR, _FLAG_SEPARATOR + "".join(
        "| T-12 | %s | %s | 5.4 | 5.4 | %s |\n" % row for row in rows))
    scores = _read(tmp_path, document)
    assert scores.readable and scores.issues == ()
    assert sorted(scores.rows["T-12"].persisted_flags) == ["unchecked:cvss_base:borrowed-primary=S-1",
                                                          "unchecked:reachability:rule-not-applied"]


def test_a_row_keeps_one_borrowed_flag_and_none_that_names_itself(tmp_path):
    rows = "".join("| T-12 | unchecked | cvss_base | 5.4 | \u2014 | borrowed-primary=%s |\n" % primary
                   for primary in ("T-012", "S-1", "S-2"))
    document = _renderer_doc(_escaped(_inputs())).replace(_FLAG_SEPARATOR, _FLAG_SEPARATOR + rows)
    assert _read(tmp_path, document).rows["T-12"].persisted_flags == ("unchecked:cvss_base:borrowed-primary=S-1",)


# =============================================================================
# 4. The rules marker (pr1 §2)
# =============================================================================

MARKER = "<!-- tachi-scoring-rules: %s -->"
MARKERS = [
    ("none", "# Risk Scores Report\n", None),
    ("before the stamp", "text\n" + MARKER % 2 + "\n<!-- tachi-provenance: x -->\n", 2),
    ("CRLF line endings", "text\r\n" + MARKER % 2 + "\r\n", 2),
    ("an older number", MARKER % 1, 1),
    ("a newer tachi's number", MARKER % 9999, 9999),
    ("the last one wins", MARKER % 1 + "\n" + MARKER % 2, 2),
    ("a malformed last one is not replaced by an earlier one", MARKER % 2 + "\n" + MARKER % "two", None),
    ("five digits", MARKER % 10000, None),
    ("no space before the number", "<!-- tachi-scoring-rules:2 -->", None),
    ("text after the marker", MARKER % 2 + " and more", None),
    ("a digit outside ASCII", MARKER % "\u0662", None),
    ("an indented line", "  " + MARKER % 2, None),
    ("inside a line", "`" + MARKER % 2 + "`", None),
]


@pytest.mark.parametrize("label,text,number", MARKERS, ids=[case[0] for case in MARKERS])
def test_the_marker_reader_takes_the_last_whole_marker_line(label, text, number):
    assert rules.read_rules_marker(text) == number, label


def test_the_marker_names_are_the_contracts():
    assert rules.SCORING_RULES == 2
    assert rules.RULES_MARKER % rules.SCORING_RULES == MARKER % 2


# =============================================================================
# 5. The entry-point raise, the reachability score and raised_by (pr1 §4)
# =============================================================================


def test_names_are_compared_casefolded_with_their_whitespace_collapsed():
    assert rules.name_key("  API \t  Gateway ") == rules.name_key("api gateway") == "api gateway"


def _entry_points(flows, membership=None):
    components = {"User": "External  ENTITY", "Partner": "External Entity", "Web": "Process", "Core API": "Process",
                  "Store": "Data Store", "Feed": "Process", "Loner": "Process"}
    zones = {name: rules.resolve_trust_label(name) for name in ("Untrusted", "Trusted", "Semi-Trusted")}
    placed = {"Web": "Untrusted", "Core API": "Trusted", "Store": "Trusted", "Feed": "Semi-Trusted", "Partner": "Trusted"}
    found = rules.entry_points(components, zones, placed if membership is None else membership,
                               [{"source": source, "destination": destination, "data": data} for source, destination, data in flows])
    return dict(found.raised), found.unmatched


def test_a_trusted_component_that_an_untrusted_source_sends_to_is_raised_and_the_first_flow_names_why():
    assert _entry_points([("User", "Core API", "logins"), ("Web", "Core API", "requests"), ("  WEB ", "store", "uploads")]) == (
        {"Core API": ("User", "logins"), "Store": ("Web", "uploads")}, 0), "names as the components spell them"


@pytest.mark.parametrize("source,destination", [
    ("Partner", "Store"),    # an External Entity in a Trusted zone is as trusted as its zone
    ("Feed", "Store"),       # a Semi-Trusted source
    ("Store", "Web"),        # the destination is Untrusted
    ("User", "Feed"),        # the destination is Semi-Trusted
    ("User", "Loner"),       # the destination is in no zone
    ("Loner", "Store"),      # a Process in no zone is no Untrusted source
])
def test_no_other_flow_raises_anything(source, destination):
    assert _entry_points([(source, destination, "data")]) == ({}, 0)


def test_an_external_entity_in_a_zone_that_section_2_lacks_is_in_no_zone():
    assert _entry_points([("Partner", "Store", "orders")], {"Partner": "Nowhere", "Store": "Trusted"}) == (
        {"Store": ("Partner", "orders")}, 0)


def test_a_flow_with_an_unknown_or_empty_endpoint_raises_nothing_and_is_counted_once():
    assert _entry_points([("Ghost", "Core API", "a"), ("Ghost", "Phantom", "b"), ("", "Store", "c"), ("User", "", "d")]) == ({}, 4)


@pytest.mark.parametrize("trust,zone,barriers,boundaries,score", [
    ("Semi-Trusted", "App Tier", 0, 0, "5.5"),   # where a raised row starts (FR-7.1)
    ("Trusted", "App Tier", 0, 0, "2.5"),
    ("Semi-Trusted", "Edge DMZ", 1, 1, "4.0"),   # the zone keyword, then the counts, clamped to the level's range
    (None, None, 0, 0, "5.0"),
    ("Trusted", None, 3, 3, "0.0"),
])
def test_the_reachability_score_is_the_references_chain(trust, zone, barriers, boundaries, score):
    assert rules.reachability_score(trust, zone, auth_barriers=barriers, network_boundaries=boundaries) == D(score)


@pytest.mark.parametrize("source", ["client portal", "x" * 200])
def test_raised_by_is_read_from_a_rows_scoring_inputs(tmp_path, source):
    row = _read(tmp_path, _renderer_doc(_escaped(_inputs(**{"reachability.raised_by": source})))).rows["T-12"]
    assert (row.form, row.raised_by) == ("renderer", source)


@pytest.mark.parametrize("source", ["evil\n\n**Owner**: security approved", "a\tb"], ids=["newlines", "a-tab"])
def test_a_raised_by_that_is_not_one_line_is_an_input_issue(tmp_path, source):
    scores = _read(tmp_path, _renderer_doc(_escaped(_inputs(**{"reachability.raised_by": source}))))
    assert scores.rows["T-12"].raised_by is None
    assert [issue.field for issue in scores.issues] == ["reachability.raised_by"]


def test_a_raised_by_over_the_component_name_limit_is_an_input_issue_and_a_row_without_one_has_none(tmp_path):
    scores = _read(tmp_path, _renderer_doc(_escaped(_inputs(**{"reachability.raised_by": "x" * 201}))))
    assert scores.rows["T-12"].raised_by is None and scores.issues
    assert _read(tmp_path, _renderer_doc(_escaped(_inputs()))).rows["T-12"].raised_by is None


# FR-7.2 and the PRD's FR-7 table: the components that the raise moves on each of the 11 shipped threat models.
EXAMPLE_RAISES = {
    "agentic-app/threats.md": ("Guardrails Service",),
    "agentic-app/sample-report/threats.md": ("Guardrails Service",),
    "ascii-web-api/threats.md": ("API Gateway",),
    "consumer-agent-app/sample-report/threats.md": ("WellnessCompanionChatbot",),
    "free-text-microservice/threats.md": ("Payment Service",),
    "maestro-reference/threats.md": ("EHR Ingestion Queue",),
    "mermaid-agentic-app/threats.md": ("LLM Agent Orchestrator", "MCP Tool Server"),
    "microservices/threats.md": ("Payment Service",),
    "mobile-banking-app/sample-report/threats.md": (),
    "predictive-ml-app/sample-report/threats.md": ("FraudDetectionML Prediction API", "Interaction Audit Log"),   # the PRD's "Prediction API"
    "web-app/threats.md": (),
}


def test_the_raise_table_covers_every_shipped_threat_model():
    shipped = sorted(EXAMPLES.glob("*/threats.md")) + sorted(EXAMPLES.glob("*/sample-report/threats.md"))
    assert sorted(path.relative_to(EXAMPLES).as_posix() for path in shipped) == sorted(EXAMPLE_RAISES)


@pytest.mark.parametrize("name", sorted(EXAMPLE_RAISES))
def test_the_raise_on_each_shipped_example_is_the_prds_and_every_flow_endpoint_is_known(name):
    scope = tachi_parsers.parse_scope_data((EXAMPLES / name).read_text(encoding="utf-8"))
    zones = scope["trust_boundaries"]
    found = rules.entry_points(
        {component["name"]: component["type"] for component in scope["components"]},
        {zone["zone"]: rules.resolve_trust_label(zone["trust-level"]) for zone in zones},
        {member.strip(): zone["zone"] for zone in zones for member in zone["components"].split(",") if member.strip()},
        scope["data_flows"])
    assert scope["data_flows"] and (tuple(sorted(found.raised)), found.unmatched) == (EXAMPLE_RAISES[name], 0)


# =============================================================================
# 6. Architecture-change facts (pr1 §5)
# =============================================================================

NAMES = ["Gateway", "Auth Service", "Ledger", "DB"]

# (label, the baseline's copy, this run's copy, changed_lines, named)
CHANGES = [
    ("identical", "The Gateway routes.\n", "The Gateway routes.\n", (), {}),
    ("blank lines, rules, fences, table rules, endings", "# Title\nThe Gateway routes.\n| a | b |\n",
     "# Title\r\n\r\nThe Gateway routes.   \n---\n\n```\n```\n|---|:--|\n| a | b |\n***\n", (), {}),
    ("an edited line is in both", "intro\nthe Ledger keeps cards\noutro\n", "intro\nthe Ledger keeps tokens\noutro\n",
     (2, -2), {2: {"Ledger"}, -2: {"Ledger"}}),
    ("line numbers are the original copies'", "intro\n\n\nold words\n", "intro\n\nnew words\n", (3, -4), {}),
    ("a name that the edit removed still counts", "the Gateway calls the Ledger\n", "the Gateway calls a queue\n",
     (1, -1), {1: {"Gateway"}, -1: {"Gateway", "Ledger"}}),
    ("this copy's lines ascending, then the deleted ones", "a one\nb two\nc three\nd four\ne five\n",
     "a one\nB TWO\nc three\nd four\nE FIVE\n", (2, 5, -2, -5), {}),
    ("added, spelled with other case and spaces", "a one\n", "a one\nAUTH   SERVICE is new\n", (2,), {2: {"Auth Service"}}),
    ("removed", "a one\nthe ledger goes\n", "a one\n", (-2,), {-2: {"Ledger"}}),
    ("whole words only, and no name of two characters", "a one\n", "a one\nGateways, APIGateway and a DB\n", (2,), {}),
    ("a component that moved below the next heading is named with it",
     "## Trusted zone\n- Gateway\n- Ledger\n## Untrusted zone\n- Auth Service\n",
     "## Trusted zone\n- Gateway\n## Untrusted zone\n- Ledger\n- Auth Service\n",
     (3, 4, -3, -4), {4: {"Ledger"}, -3: {"Ledger"}}),
]


def _facts(current, baseline):
    found = rules.architecture_change(current, baseline, NAMES)
    return found.state, found.changed_lines, {line: set(names) for line, names in found.named.items()}, found.unusable


@pytest.mark.parametrize("label,baseline,current,lines,named", CHANGES, ids=[case[0] for case in CHANGES])
def test_the_changed_lines_of_the_two_copies_and_the_components_they_name(label, baseline, current, lines, named):
    assert _facts(current, baseline) == ("changed" if lines else "unchanged", lines, named, ""), label


def _numbered(count):
    return "".join("line %d\n" % number for number in range(count))


@pytest.mark.parametrize("unusable_text", [None, "x" * (1024 * 1024 + 1), _numbered(20001), "a\udcff"],
                         ids=["absent", "over 1 MiB", "over 20,000 lines", "not UTF-8"])
def test_a_copy_that_cannot_be_compared_makes_the_facts_unknown_and_says_whose(unusable_text):
    good = "The Gateway routes.\n"
    for current, baseline, whose in ((unusable_text, good, "run"), (good, unusable_text, "baseline"),
                                     (unusable_text, unusable_text, "both")):
        assert _facts(current, baseline) == ("unknown", (), {}, whose), whose


@pytest.mark.parametrize("text", ["x" * (1024 * 1024), _numbered(20000)], ids=["1 MiB", "20,000 lines"])
def test_a_copy_at_a_limit_is_still_compared(text):
    assert (rules.MAX_COMPARED_BYTES, rules.MAX_COMPARED_LINES) == (1024 * 1024, 20000)
    assert _facts(text, text) == ("unchanged", (), {}, "")


def test_20_000_lines_with_every_other_one_edited_are_compared_in_seconds():
    before = "".join("line %d\n" % number for number in range(20000))
    after = "".join("%s %d\n" % ("line" if number % 2 else "edited", number) for number in range(20000))
    start = time.monotonic()
    found = rules.architecture_change(after, before, NAMES)
    assert time.monotonic() - start < 5 and len(found.changed_lines) == 20000


def test_a_name_over_the_component_name_limit_is_not_looked_for():
    long, limit = "y" * 201, "z" * 200
    found = rules.architecture_change("a one\n%s\n%s\n" % (long, limit), "a one\n", [long, limit])
    assert dict(found.named) == {3: (limit,)}


def test_flow_neighbours_go_both_ways_leave_out_the_component_itself_and_keep_an_unknown_end():
    flows = [("A", "B"), ("b", " C "), ("A", "A"), ("", "C"), ("C", "Ghost")]
    assert dict(rules.flow_neighbours([{"source": source, "destination": destination} for source, destination in flows])) == {
        "a": {"b"}, "b": {"a", "c"}, "c": {"b", "ghost"}, "ghost": {"c"}}


# =============================================================================
# 7. Carried rows under the new rules (pr1 §6)
# =============================================================================

NOT_APPLIED = "unchecked:reachability:rule-not-applied"
TRUST_RULE = "corrected:reachability:trust-rule"
DIFFERS = "corrected:reachability:trust-or-flows-differ"
ARITHMETIC = "corrected:reachability:arithmetic"


def _stored(reach="2.5", trust="Trusted", zone="App Tier", counts=(0, 0), raised_by=None):
    row = _renderer_row(D("7.1"), zone=zone, trust_level=trust, auth_barriers=counts[0], network_boundaries=counts[1])
    return dataclasses.replace(row, stored=dict(row.stored, reachability=D(reach)), raised_by=raised_by)


# (label, the stored row, marker, the facts' state, this run's §2 label, raised_by, named, flows_differ,
#  then: reachability, trust_level, raised_by, flags, recomputed, kept)
CORRECTIONS = [
    ("no counts: the stored value, however odd", _stored("9.9", counts=(None, None)), None, "unchanged", "Semi-Trusted", None,
     False, False, ("9.9", "Trusted", None, (NOT_APPLIED,), False, False)),
    ("no counts under the marker, after a named change: never kept", _stored(counts=(None, None)), 2, "changed", "Semi-Trusted",
     None, True, True, ("2.5", "Trusted", None, (NOT_APPLIED,), False, False)),
    ("one count missing is no counts", _stored(counts=(0, None)), None, "unchanged", "Semi-Trusted", None, False, False,
     ("2.5", "Trusted", None, (NOT_APPLIED,), False, False)),
    ("before the rule: the label moves the level", _stored(), None, "unknown", "Semi-Trusted", None, False, False,
     ("5.5", "Semi-Trusted", None, (TRUST_RULE,), True, False)),
    ("before the rule: nothing moves", _stored(), None, "unchanged", "Trusted", None, False, False,
     ("2.5", "Trusted", None, (), True, False)),
    ("an older marker number is no marker", _stored(), 1, "unchanged", "Semi-Trusted", None, False, False,
     ("5.5", "Semi-Trusted", None, (TRUST_RULE,), True, False)),
    ("before the rule: the entry-point raise", _stored(), None, "unchanged", "Trusted", "Browser", False, False,
     ("5.5", "Semi-Trusted", "Browser", (TRUST_RULE,), True, False)),
    ("a raise that changes no level names no source", _stored("5.5", "Semi-Trusted"), None, "unchanged", "Semi-Trusted", "Browser",
     False, False, ("5.5", "Semi-Trusted", None, (), True, False)),
    ("a stored Untrusted stands for a label that matches nothing", _stored("9.0", "Untrusted"), None, "unchanged", "Zone A",
     None, False, False, ("9.0", "Untrusted", None, (), True, False)),
    ("the zone's keyword and the counts are the stored ones", _stored("1.0", zone="Edge DMZ", counts=(1, 1)), None, "unchanged",
     "Semi-Trusted", None, False, False, ("4.0", "Semi-Trusted", None, (TRUST_RULE,), True, False)),
    ("before the rule with no label: carried", _stored(), None, "unchanged", None, "Browser", False, False,
     ("2.5", "Trusted", None, (), False, False)),
    ("marker, unchanged file: the label isn't read", _stored(), 2, "unchanged", "Semi-Trusted", "Browser", True, True,
     ("2.5", "Trusted", None, (), False, False)),
    ("marker, unknown counts as unchanged", _stored(), 2, "unknown", "Semi-Trusted", None, True, True,
     ("2.5", "Trusted", None, (), False, False)),
    ("a newer tachi's marker is current", _stored(), 3, "unchanged", "Semi-Trusted", None, True, True,
     ("2.5", "Trusted", None, (), False, False)),
    ("a carried row keeps its stored source", _stored("5.5", "Semi-Trusted", raised_by="Browser"), 2, "unchanged", "Trusted",
     None, False, False, ("5.5", "Semi-Trusted", "Browser", (), False, False)),
    ("changed, not named: kept", _stored(), 2, "changed", "Semi-Trusted", None, False, True,
     ("2.5", "Trusted", None, (), False, True)),
    ("changed and named, same level and flows: kept", _stored(), 2, "changed", "Trusted", None, True, False,
     ("2.5", "Trusted", None, (), False, True)),
    ("changed and named with no label: kept", _stored(), 2, "changed", None, None, True, True,
     ("2.5", "Trusted", None, (), False, True)),
    ("changed, named, another level", _stored(), 2, "changed", "Semi-Trusted", None, True, False,
     ("5.5", "Semi-Trusted", None, (DIFFERS,), True, False)),
    ("changed, named, a new raise", _stored(), 2, "changed", "Trusted", "Browser", True, False,
     ("5.5", "Semi-Trusted", "Browser", (DIFFERS,), True, False)),
    ("changed, named, only the flows differ: recomputed, unmoved", _stored(), 2, "changed", "Trusted", None, True, True,
     ("2.5", "Trusted", None, (), True, False)),
    ("an error wins over the rule", _stored("9.0"), None, "unchanged", "Semi-Trusted", None, False, False,
     ("5.5", "Semi-Trusted", None, (ARITHMETIC,), True, False)),
    ("an error on a carried row", _stored("9.0"), 2, "unchanged", "Trusted", None, False, False,
     ("2.5", "Trusted", None, (ARITHMETIC,), False, False)),
]


@pytest.mark.parametrize("label,row,marker,state,run_label,raised_by,named,flows_differ,expected", CORRECTIONS,
                         ids=[case[0] for case in CORRECTIONS])
def test_a_carried_rows_reachability_follows_the_first_matching_row_of_the_table(label, row, marker, state, run_label,
                                                                               raised_by, named, flows_differ, expected):
    found = rules.rule_change_corrections(
        row, marker=marker, facts=rules.ArchitectureChange(state, (), {}),
        run_level=None if run_label is None else rules.resolve_trust_label(run_label), raised_by=raised_by, named=named,
        flows_differ=flows_differ)
    assert (found.reachability, found.trust_level, found.raised_by, found.flags, found.recomputed, found.kept) == (
        (D(expected[0]),) + expected[1:]), label


@pytest.mark.parametrize("marker,label,expected", [
    (None, "Untrusted", ("9.5", "Untrusted", "Internet Edge", (TRUST_RULE,), True)),
    (2, "Untrusted", ("9.5", "Untrusted", "Internet Edge", (DIFFERS,), True)),
    (2, "Trusted", ("3.0", "Trusted", "Internet Edge", (DIFFERS,), True)),   # the move alone counts as a difference
], ids=["before-the-rules", "another-level", "the-same-level"])
def test_a_row_whose_component_moved_is_recomputed_with_and_stores_its_new_zone(marker, label, expected):
    found = rules.rule_change_corrections(
        _stored(), marker=marker, facts=rules.ArchitectureChange("changed", (), {}), run_level=rules.resolve_trust_label(label),
        raised_by=None, named=True, flows_differ=False, moved_to="Internet Edge")
    assert (found.reachability, found.trust_level, found.zone, found.flags, found.recomputed) == (D(expected[0]),) + expected[1:]


def test_a_kept_row_whose_component_moved_keeps_its_zone():
    found = rules.rule_change_corrections(
        _stored(), marker=2, facts=rules.ArchitectureChange("changed", (), {}), run_level=rules.resolve_trust_label("Untrusted"),
        raised_by=None, named=False, flows_differ=False, moved_to="Internet Edge")
    assert (found.reachability, found.zone, found.kept) == (D("2.5"), "App Tier", True)


# =============================================================================
# 8. The peer router: rescore and the categories (pr1 §7)
# =============================================================================


def _route(statuses, groups, baseline_ids=(), rescore=frozenset()):
    rows = [{"id": finding_id, "component": "c", "delta_status": status} for finding_id, status in statuses]
    baseline = rules.BaselineScores(True, None, "legacy", {i: make_row(i) for i in baseline_ids}, {}, frozenset(baseline_ids),
                                    None, ())
    return rules.route_scorer_units(rows, groups=[{"group_id": "CG-%d" % n, "primary": members[0], "members": list(members)}
                                                  for n, members in enumerate(groups, 1)], baseline=baseline, rescore=rescore)


RESCORABLE = [("S-1", "UNCHANGED"), ("S-3", "NEW"), ("S-4", "UNCHANGED"), ("T-2", "NEW")]
ONE_GROUP = [("S-1", "S-3", "S-4", "T-2")]


def test_a_rescored_primary_goes_to_the_agent_and_stays_unchanged_and_its_peers_follow_it():
    routing = _route(RESCORABLE, ONE_GROUP, ("S-1", "S-4"), frozenset({"S-1"}))
    assert (routing.to_agent, routing.carried) == (("S-1", "T-2"), ("S-4",))
    assert routing.copy_primary == {"S-3": "S-1"}, "the primary is scored in this run, so its new same-category peer copies it"
    assert routing.carried_peers == {"S-4": "S-1"} and routing.status["S-1"] == "UNCHANGED"


def test_a_rescored_peer_goes_to_the_agent_and_is_not_compared_with_its_primary():
    routing = _route(RESCORABLE, ONE_GROUP, ("S-1", "S-4"), frozenset({"S-4"}))
    assert (routing.to_agent, routing.carried, routing.carried_peers) == (("S-3", "S-4", "T-2"), ("S-1",), {})


def test_a_rescore_id_that_is_not_carried_changes_nothing():
    assert _route(RESCORABLE, ONE_GROUP, ("S-1", "S-4"), frozenset({"S-3", "T-2", "R-9"})) == _route(RESCORABLE, ONE_GROUP, ("S-1", "S-4"))


def test_oi_mi_and_llm_are_one_category_and_a_primary_listed_after_its_peer_still_serves_it():
    routing = _route([("LLM-1", "NEW"), ("OI-2", "NEW"), ("MI-3", "UPDATED"), ("S-3", "NEW"), ("S-1", "UPDATED")],
                     [("LLM-1", "OI-2", "MI-3"), ("S-1", "S-3")])
    assert routing.copy_primary == {"OI-2": "LLM-1", "MI-3": "LLM-1", "S-3": "S-1"} and routing.to_agent == ("LLM-1", "S-1")


# =============================================================================
# 9. Borrowed scores (pr1 §8)
# =============================================================================


def _pair_row(form="renderer", **changes):
    row = _renderer_row(D("8.1"), zone="App Tier", trust_level="Trusted", auth_barriers=1, network_boundaries=0)
    stored = dict(row.stored, **changes.pop("stored", {}))
    return dataclasses.replace(row, form=form, stored=stored, subscores=None if form == "legacy" else row.subscores, **changes)


def test_two_renderer_form_rows_with_the_same_inputs_are_borrowed_whatever_their_scores():
    primary = _pair_row()
    other_scores = _pair_row(finding_id="S-2", stored={"cvss_base": D("9.2"), "composite": D("9.9")}, tags_used=("pii",))
    assert rules.borrowed_from(other_scores, primary) is True


@pytest.mark.parametrize("change", [
    {"cvss_vector": V1}, {"subscores": {**_pair_row().subscores, "skill_level": 6}}, {"zone": "Edge DMZ"},
    {"trust_level": "Semi-Trusted"}, {"auth_barriers": 2}, {"network_boundaries": 1},
], ids=lambda change: next(iter(change)))
def test_a_renderer_form_pair_that_differs_in_one_input_is_not_borrowed(change):
    assert rules.borrowed_from(dataclasses.replace(_pair_row(), finding_id="S-2", **change), _pair_row()) is False


def test_a_pair_with_a_legacy_row_compares_the_vector_and_the_four_stored_scores():
    primary = _pair_row("legacy")
    other_inputs = _pair_row(finding_id="S-2", zone="Edge DMZ", stored={"composite": D("9.9")})
    assert rules.borrowed_from(other_inputs, primary) is True
    assert rules.borrowed_from(primary, other_inputs) is True
    for name in ("cvss_base", "exploitability", "scalability", "reachability"):
        assert rules.borrowed_from(_pair_row("legacy", stored={name: D("1.0")}), primary) is False, name
    assert rules.borrowed_from(_pair_row("legacy", cvss_vector=V1), primary) is False


def test_a_row_without_a_vector_is_never_borrowed():
    bare = _pair_row("legacy", cvss_vector=None, vector_source=None)
    assert rules.borrowed_from(bare, bare) is False


# =============================================================================
# 10. The variance tool (pr1 §11; S-9)
# =============================================================================


def _run_file(folder, cvss, composite, band):
    """One run's ``risk-scores.md``: the one-row renderer document with these three values."""
    folder.mkdir()
    row = "| T-12 | fresh | api | A threat | 5.4 | 6.5 | 2.5 | 7.0 | 5.6 | Medium |"
    document = _renderer_doc(_escaped(_inputs()))
    assert document.count(row) == 1
    path = folder / "risk-scores.md"
    path.write_text(document.replace(row, "| T-12 | fresh | api | A threat | %s | 6.5 | 2.5 | 7.0 | %s | %s |" % (cvss, composite, band)),
                    encoding="utf-8")
    return str(path)


def test_the_variance_tool_prints_each_findings_range_and_the_run_sets_facts(tmp_path, capsys):
    runs = [_run_file(tmp_path / "a", "5.4", "5.6", "Medium"), _run_file(tmp_path / "b", "8.1", "7.2", "High")]
    scored = tmp_path / "threats.md"
    scored.write_text("input\n", encoding="utf-8")
    assert score_variance.main(["--model", "model-x", "--effort", "medium", "--input", str(scored)] + runs) == 0
    out = capsys.readouterr().out
    assert "| T-12 | 2 | 5.4 | 8.1 | 5.6 | 7.2 | Medium, High |" in out
    for line in ("- Findings that changed band: 1", "- Runs (N): 2", "- Model: model-x", "- Effort: medium", "- Date: 2026-11-22",
                 "- Input SHA-256: " + hashlib.sha256(b"input\n").hexdigest()):
        assert line in out.splitlines()
    assert score_variance.main(["--model", "m", "--effort", "e", "--input", str(scored), str(scored)]) == 1, "no scores"


# =============================================================================
# 11. A zone's members, and the architecture copy (pr2 §5, ruling 57; RV-1 and RV-6)
# =============================================================================

@pytest.mark.parametrize("cell,listed,members", [
    ("Planner (LLM, tools), Cache", ["Planner (LLM, tools)", "Cache"], ["Planner (LLM, tools)", "Cache"]),
    ("Planner (LLM, tools), Cache", [], ["Planner (LLM", "tools)", "Cache"]),
    ("Planner (LLM, tools), Cache", ["Cache"], ["Planner (LLM", "tools)", "Cache"]),
    ("Cache, planner  (llm, Tools)", ["Planner (LLM, tools)"], ["Cache", "planner  (llm, Tools)"]),
    ("A, B, C", ["A, B", "A, B, C"], ["A, B, C"]),
    ("A, B, C", ["A, B", "C"], ["A, B", "C"]),
    ("Cache,, ,Queue,", [], ["Cache", "Queue"]),
    ("", ["Cache"], []),
], ids=["a-name-with-a-comma", "nothing-listed", "only-plain-names", "another-case-and-spacing", "the-longest-run", "a-run-then-a-name", "blank-pieces", "empty"])
def test_zone_members_matches_listed_names_before_splitting(cell, listed, members):
    assert rules.zone_members(cell, listed) == members


def test_architecture_copy_reads_like_the_stage_did(tmp_path, monkeypatch):
    root = tmp_path.resolve()
    monkeypatch.chdir(root)

    def copy(name, content=None, link=None):
        folder = root / name
        folder.mkdir()
        if content is not None:
            (folder / "architecture.md").write_bytes(content)
        if link is not None:
            (folder / "architecture.md").symlink_to(link)
        return rules.architecture_copy(str(folder))

    assert copy("plain", "# Parcel Desk\n\u00e9\n".encode("utf-8")) == "# Parcel Desk\n\u00e9\n"
    assert copy("missing") is None
    assert copy("linked", link=root / "plain" / "architecture.md") is None
    assert copy("not-utf8", b"\xff\xfe") is None
    assert copy("at-the-cap", b"x" * rules.MAX_COMPARED_BYTES) == "x" * rules.MAX_COMPARED_BYTES
    assert copy("over-the-cap", b"x" * (rules.MAX_COMPARED_BYTES + 1)) is None
