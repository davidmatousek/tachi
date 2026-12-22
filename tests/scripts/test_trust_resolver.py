"""Tests for the trust resolver in ``scripts/tachi_scoring_rules.py`` (Feature 488 T006; pr1 §3).

``resolve_trust_label`` turns a Section 2 trust label into one level, and ``effective_trust_level`` gives the level that
is scored and stored (W-6's Untrusted case and §4's raise). Every expected value here is read from the contract's §3
rules; the labels are synthetic or are the spec's User Story 3 examples.

Standard library and pytest only, and Python 3.9 syntax.
"""
from __future__ import annotations

import dataclasses

import pytest

from .test_tachi_scoring_rules import rules

T, S, U = "Trusted", "Semi-Trusted", "Untrusted"

# (label, level, matched, rule)
LABELS = [
    # canonical: "-" and "_" read as spaces, whitespace collapsed, the whole label
    ("Trusted", T, (), "canonical"),
    ("Semi-Trusted", S, (), "canonical"),
    ("  SEMI_TRUSTED  ", S, (), "canonical"),
    ("semi   trusted", S, (), "canonical"),
    ("SemiTrusted", S, (), "canonical"),
    ("Untrusted", U, (), "canonical"),
    ("Un-Trusted", U, (), "canonical"),
    # stems and whole words
    ("Internal Network", T, ("internal",), "keywords"),
    ("Backend services", T, ("backend",), "keywords"),
    ("Core", T, ("core",), "keywords"),
    ("Private subnet", T, ("private",), "keywords"),
    ("DMZ", S, ("dmz",), "keywords"),
    ("Perimeter", S, ("perimeter",), "keywords"),
    ("Semi", S, ("semi",), "keywords"),
    ("Semitrusted boundary", S, ("semitrusted",), "keywords"),
    ("Partial access", S, ("partial",), "keywords"),
    ("API Gateways", S, ("gateways",), "keywords"),
    ("Externally exposed", U, ("externally",), "keywords"),
    ("Public-facing web tier", U, ("public",), "keywords"),
    ("Internet-facing", U, ("internet",), "keywords"),
    ("Unauthenticated users", U, ("unauthenticated",), "keywords"),
    ("Untrusted Zone", U, ("untrusted",), "keywords"),
    ("Mistrusted segment", U, ("mistrusted",), "keywords"),
    ("PUBLIC Internet", U, ("public", "internet"), "keywords"),
    # a whole word is not a stem
    ("Coreference engine", S, (), "no-match"),
    ("Internetworking layer", S, (), "no-match"),
    ("Semiconductor fab", S, (), "no-match"),
    # negation: one of the two words before the keyword, in the same clause (US-3 #4)
    ("Trusted (no public access)", T, ("trusted",), "keywords"),
    ("Trusted - not internet-facing", T, ("trusted",), "keywords"),
    ("Internal, non-public", T, ("internal",), "keywords"),
    ("Backend without external access", T, ("backend",), "keywords"),
    ("Internal, never publicly reachable", T, ("internal",), "keywords"),
    ("Internal (not a public zone)", T, ("internal",), "keywords"),
    ("Internal (not in the public internet)", U, ("internal", "public", "internet"), "least-trusted"),
    ("Not trusted", S, (), "no-match"),
    ("Non-public", S, (), "no-match"),
    # a negated Trusted word is a qualifier: negated from anywhere before it in its clause, or by a clause that ends "no" or "false"
    ("Trusted: false", S, (), "no-match"),
    ("Internal zone (trusted: no)", S, (), "no-match"),
    ("Not core, internal", S, ("core",), "qualifier"),
    ("Public, not trusted", U, ("public",), "keywords"),
    # qualifiers turn Trusted into Semi-Trusted, negated or not (US-3 #2)
    ("Trusted (sandboxed)", S, ("sandboxed",), "qualifier"),
    ("Isolated backend", S, ("isolated",), "qualifier"),
    ("Restricted internal network", S, ("restricted",), "qualifier"),
    ("Sandboxed, restricted core", S, ("sandboxed", "restricted"), "qualifier"),
    ("Trusted, not sandboxed", S, ("sandboxed",), "qualifier"),
    ("Untrusted sandbox", U, ("untrusted",), "keywords"),
    ("Restricted DMZ", S, ("dmz",), "keywords"),
    # a qualifier with no keyword left is no match
    ("Isolated", S, (), "no-match"),
    ("Sandbox", S, (), "no-match"),
    # two levels: the least trusted wins (US-3 #3)
    ("Trusted / Untrusted boundary", U, ("trusted", "untrusted"), "least-trusted"),
    ("Public / internal boundary", U, ("public", "internal"), "least-trusted"),
    ("Internal DMZ", S, ("internal", "dmz"), "least-trusted"),
    ("internal_dmz", S, ("internal", "dmz"), "least-trusted"),
    ("Semi-Trusted Zone", S, ("semi", "trusted"), "least-trusted"),
    ("Partially trusted", S, ("partially", "trusted"), "least-trusted"),
    # no keyword (US-3 #5)
    ("", S, (), "no-match"),
    ("   ", S, (), "no-match"),
    ("Zone A", S, (), "no-match"),
    ("Database tier", S, (), "no-match"),
    # "dis" and "mis" join only a following word that starts with "trust"
    ("MIS internal network", T, ("internal",), "keywords"),
]


# pr1 §3's table "No label that denies or lowers trust reads as Trusted", every label of it: (label, level, matched, rule).
# ``matched`` is None where the contract doesn't say how a joined "un", "dis" or "mis" word is listed.
DENIED_OR_LOWERED = [
    ("Un-trusted zone", U, None, "keywords"),
    ("un trusted network", U, None, "keywords"),
    ("Distrusted internal zone", U, ("distrusted", "internal"), "least-trusted"),
    ("Dis-trusted zone", U, None, "keywords"),
    ("mis trusted network", U, None, "keywords"),
    ("un_trusted", U, (), "canonical"),
    ("Not-trusted", S, (), "no-match"),
    ("Nontrusted", S, (), "no-match"),
    ("Not a trusted internal zone", S, (), "no-match"),
    ("Trusted: no", S, (), "no-match"),
    ("Zero trust", S, (), "no-match"),
    ("Least trusted", S, (), "no-match"),
    ("Low trust", S, (), "no-match"),
    ("Trust level: low", S, (), "no-match"),
    ("Trustless", S, (), "no-match"),
    ("Nontrusted internal", S, ("nontrusted",), "qualifier"),
    ("Zero-trust internal network", S, ("zero",), "qualifier"),
    ("Least trusted internal zone", S, ("least",), "qualifier"),
    ("Trust level: low (internal)", S, ("low",), "qualifier"),
    ("High trust zone", S, (), "no-match"),
    ("Trusted (least privilege)", T, ("trusted",), "keywords"),
    ("Internal, low latency", T, ("internal",), "keywords"),
    ("Internal trust zone", T, ("internal",), "keywords"),
]



def _resolved(label):
    result = rules.resolve_trust_label(label)
    return result.level, result.matched, result.rule


def test_the_table_holds_at_least_twenty_labels_and_every_level_and_rule():
    assert len({label for label, _, _, _ in LABELS}) >= 20
    assert {level for _, level, _, _ in LABELS} == {T, S, U}
    assert {rule for _, _, _, rule in LABELS} == {"canonical", "keywords", "qualifier", "least-trusted", "no-match"}


@pytest.mark.parametrize("label,level,matched,rule", LABELS, ids=[repr(case[0]) for case in LABELS])
def test_a_label_resolves_to_its_level_matched_words_and_rule(label, level, matched, rule):
    assert _resolved(label) == (level, matched, rule)


@pytest.mark.parametrize("separator", ["(", ")", ",", ";", "/", ":", " - ", " \u2013 ", " \u2014 "], ids=ascii)
def test_a_negation_does_not_reach_past_a_clause_break(separator):
    assert _resolved("no" + separator + "public") == (U, ("public",), "keywords")


@pytest.mark.parametrize("separator", [" ", "-", " -", "- ", "\u2013", "_"], ids=ascii)
def test_a_dash_without_whitespace_on_both_sides_does_not_break_the_clause(separator):
    assert _resolved("no" + separator + "public") == (S, (), "no-match")


@pytest.mark.parametrize("label,level,matched,rule", DENIED_OR_LOWERED, ids=[case[0] for case in DENIED_OR_LOWERED])
def test_no_label_that_denies_or_lowers_trust_reads_as_trusted(label, level, matched, rule):
    result = rules.resolve_trust_label(label)
    assert (result.level, result.rule) == (level, rule)
    if matched is not None:
        assert result.matched == matched


def test_only_the_first_200_characters_are_matched():
    assert _resolved("x" * 193 + " public") == (U, ("public",), "keywords"), "the label is exactly 200 characters"
    assert _resolved("x" * 195 + " public") == (S, (), "no-match"), "the cut leaves 'publ'"
    assert _resolved("Internal " + "z" * 200 + " public") == (T, ("internal",), "keywords")
    assert _resolved("Trusted" + " " * 250 + "x") == (T, (), "canonical"), "the cut comes before the canonical test"


def test_the_word_lists_are_the_contracts_and_run_from_the_least_trusted_level():
    assert [(level, set(words), set(stems)) for level, words, stems in rules.TRUST_KEYWORDS] == [
        (U, {"internet"}, {"untrust", "distrust", "mistrust", "external", "public", "unauth"}),
        (S, {"semi", "dmz", "perimeter"}, {"semitrust", "partial", "gateway"}),
        (T, {"trusted", "core"}, {"internal", "private", "backend"}),
    ]
    assert rules.TRUST_QUALIFIERS == ("sandbox", "isolat", "restrict", "nontrust")
    assert rules.TRUST_NEGATIONS == ("no", "not", "non", "without", "never")
    assert rules.TRUST_LOWERING == ("zero", "low", "lower", "lowest", "less", "least", "limited", "minimal", "none")


def test_a_resolution_is_a_frozen_record_of_level_matched_and_rule():
    assert tuple(f.name for f in dataclasses.fields(rules.TrustResolution)) == ("level", "matched", "rule")
    assert rules.TrustResolution.__dataclass_params__.frozen


# (label, the stated level, raised, the effective level)
EFFECTIVE = [
    # W-6: a scorer's Untrusted stands for a label that matches nothing, and nothing else does
    ("Zone A", U, False, U),
    ("Zone A", T, False, S),
    ("Zone A", S, False, S),
    ("Zone A", None, False, S),
    ("Zero trust", U, False, U),
    ("Not-trusted", U, False, U),
    # a label that matches wins over the stated level
    ("Nontrusted internal", U, False, S),
    ("Internal", U, False, T),
    ("Trusted", U, False, T),
    ("Public", T, False, U),
    # §4's raise lifts Trusted only
    ("Internal", T, True, S),
    ("Trusted", None, True, S),
    ("Trusted (sandboxed)", T, True, S),
    ("DMZ", None, True, S),
    ("Public", T, True, U),
    ("Zone A", U, True, U),
    ("Zone A", T, True, S),
]


@pytest.mark.parametrize("label,stated,raised,expected", EFFECTIVE,
                         ids=["%s|stated=%s|raised=%s" % case[:3] for case in EFFECTIVE])
def test_the_effective_level_applies_w6_and_then_the_raise(label, stated, raised, expected):
    assert rules.effective_trust_level(rules.resolve_trust_label(label), stated, raised=raised) == expected
