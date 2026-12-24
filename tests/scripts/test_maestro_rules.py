"""The layer, pattern, AGP- and routing rules of ``scripts/tachi_maestro_rules.py`` (pr2 §3, T043).

Expected labels are written out here, derived by hand from the contract, ``maestro-layers-shared.md``,
``maestro-agentic-patterns-shared.md`` and the agents' declared tokens. They are never taken from the module's
output, nor from the shipped examples' committed layer and pattern cells, which the older rules wrote.
"""
from __future__ import annotations

import itertools
import json
import os
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SCRIPTS = ROOT / "scripts"
sys.path.insert(0, str(SCRIPTS))

import tachi_maestro_rules as rules  # noqa: E402
import tachi_parsers  # noqa: E402
import tachi_parts  # noqa: E402

PATTERN_REFERENCE = ROOT / ".claude/skills/tachi-shared/references/maestro-agentic-patterns-shared.md"
LAYER_REFERENCE = ROOT / ".claude/skills/tachi-shared/references/maestro-layers-shared.md"
DISPATCH_REFERENCE = ROOT / ".claude/skills/tachi-orchestration/references/dispatch-rules.md"
CORRELATION_REFERENCE = ROOT / ".claude/skills/tachi-orchestration/references/baseline-correlation.md"
AGENTS = ROOT / ".claude/agents/tachi"

# Every shipped threat model (the dated test output is a test artifact, not an example).
EXAMPLES = sorted(str(p.relative_to(ROOT / "examples").parent)
                  for pattern in ("*/threats.md", "*/sample-report/threats.md")
                  for p in (ROOT / "examples").glob(pattern))

FINDING_ID = re.compile(r"(S|T|R|I|D|E|AG|LLM|OI|MI|TE)-\d+")


# =============================================================================
# Readers for the shipped examples
# =============================================================================

def _cells(line):
    return [cell.strip() for cell in re.split(r"(?<!\\)\|", line.strip().strip("|"))]


def _example(name):
    """``(components, flows, findings)``; a finding is ``(ID, component, threat, OWASP cell)``."""
    text = (ROOT / "examples" / name / "threats.md").read_text(encoding="utf-8")
    components = [rules.Component(row["Component"], row["Type"], row["Description"])
                  for row in tachi_parsers.parse_markdown_table(text, section_header="### Components")]
    flows = [rules.Flow(row["Source"], row["Destination"])
             for row in tachi_parsers.parse_markdown_table(text, section_header="### Data Flows")]
    findings, header, block = [], None, None
    for line in text.splitlines():
        heading = re.match(r"#### (\S+) ", line)
        if heading and FINDING_ID.fullmatch(heading.group(1)):
            block = {"id": heading.group(1)}
            findings.append(block)
            continue
        if not line.startswith("|"):
            header = None
            continue
        cells = _cells(line)
        if {"ID", "Component", "Threat"} <= set(cells):
            header, block = cells, None
        elif header and FINDING_ID.fullmatch(cells[0]):
            row = dict(zip(header, cells))
            findings.append({"id": cells[0], "component": row["Component"], "threat": row["Threat"],
                             "references": row.get("OWASP Reference", "")})
        elif block is not None and len(cells) == 2:
            block[cells[0].strip("*")] = cells[1]
    return components, flows, [(f["id"], f["component"], f["threat"], f.get("references", "")) for f in findings]


def _labels(name):
    components, flows, findings = _example(name)
    gate = rules.multi_agent(components, flows)
    by_name = {c.name: c for c in components}
    return {finding: rules.classify_pattern(rules.FindingText(finding, threat), gate, by_name[component], flows)
            for finding, component, threat, _ in findings}


# =============================================================================
# Layers (FR-18, US-7 #3)
# =============================================================================

# Names from the shipped examples. None: the name matches no layer keyword.
LAYER_TABLE = {
    "User": "L7",
    "External User": "L7",
    "External Clients": "L7",
    "Web Client": "L7",
    "Client Application": "L7",
    "WellnessBank Android Client": "L7",
    "Clinical Advisory Sub-Agent": "L7",
    "LLM Agent Orchestrator": "L3",
    "Supervisor Orchestrator": "L3",
    "MCP Tool Server": "L3",
    "Clinical MCP Tool Server": "L3",
    "Clinical LLM": "L1",
    "Knowledge Base": "L2",
    "User Database": "L2",
    "Inventory Database": "L2",
    "Order Database": "L2",
    "Clinical Guideline RAG Corpus": "L2",
    "Medical Literature Vector Index": "L2",
    "WellnessBankCredentialCache": "L2",
    "Public Dataset Repository": "L2",
    "Fine-Tuning Service": "L2",
    "API Gateway": "L4",
    "Model Inference API Gateway": "L4",
    "Static CDN": "L4",
    "Message Queue": "L4",
    "EHR Ingestion Queue": "L4",
    "Service Registry": "L4",
    "MLflow Model Registry": "L4",
    "Audit Logger": "L5",
    "Interaction Audit Log": "L5",
    "Clinical Audit Log": "L5",
    "Outcomes Telemetry and Physician Override Audit Store": "L5",
    "Auth Service": "L6",
    "Guardrails Service": "L6",
    "HIPAA RBAC + Policy Engine": "L6",
    "Consent and De-identification Guardrail": "L6",
    "Order Service": None,
    "Payment Service": None,
    "Session Store": None,
    "External Payment Provider": None,
    "Feast Feature Store": None,
    "Weight Checkpoint Storage": None,
}


def test_layer_table_names_come_from_the_shipped_examples():
    shipped = {c.name for name in EXAMPLES for c in _example(name)[0]}
    assert len(LAYER_TABLE) >= 25
    assert set(LAYER_TABLE) <= shipped


@pytest.mark.parametrize("name", sorted(LAYER_TABLE))
def test_layer_by_name(name):
    got = rules.assign_layer(name, "Process", "")
    expected = LAYER_TABLE[name]
    assert (got.layer, got.rule) == ((expected, "name") if expected else ("Unclassified", "none"))
    assert bool(got.keyword) == bool(expected)


@pytest.mark.parametrize("name", ["Object Storage", "Confirmation Dialog", "Login Service", "Catalog",
                                  "Author Service", "Drag Handler", "Blockchain Bridge"])
def test_no_keyword_matches_inside_a_word(name):
    assert rules.assign_layer(name, "Process", "") == ("Unclassified", "", "none")


@pytest.mark.parametrize("name, layer", [
    ("Audit Logger", "L5"), ("OAuth Provider", "L6"), ("Authentication Service", "L6"),
    ("LLM Agent Orchestrator", "L3"),          # orchestrator is nearer the end than LLM
    ("Orchestrator LLM", "L1"),
    ("Vector DB Dashboard", "L7"),
    ("Agent Registry", "L7"),                  # the longer keyword at the same end beats "registry"
    ("VectorDB", "L2"), ("LLMGateway", "L1"), ("MCPServer", "L3"), ("GraphQL Endpoint", "L7"),
    ("LLMs Router", "L1"), ("Multi-Agent Supervisor", "L7"), ("Fine-Tuned Model", "L1"), ("Ops Dashboards", "L7"),
])
def test_tie_break_and_word_forms(name, layer):
    assert rules.assign_layer(name, "Process", "").layer == layer


def _keyword_ties(table):
    """The pairs of keywords of two layers that can end at one word with the same number of words, so that only the layer's order tells them apart."""
    entries = [(layer, keyword, keyword.endswith("*"), rules._words(keyword)) for layer, keywords in table for keyword in keywords]
    return [(first, second)
            for (layer, first, stem, words), (other, second, other_stem, others) in itertools.combinations(entries, 2)
            if layer != other and len(words) == len(others) and words[:-1] == others[:-1]
            and (words[-1] == others[-1] or (stem and others[-1].startswith(words[-1])) or (other_stem and words[-1].startswith(others[-1])))]


def test_no_two_layers_keywords_can_tie_at_the_same_end():
    for planted in ((("L4", ("queue*",)), ("L5", ("queues",))), (("L1", ("model log",)), ("L5", ("model log*",)))):
        assert _keyword_ties(planted), "premise: the search finds a tie that is there"
    assert not _keyword_ties(rules.LAYER_KEYWORDS), (
        'a pair that ties makes "then the lower layer" live, so add a test of it: %s' % _keyword_ties(rules.LAYER_KEYWORDS))


def test_the_name_beats_the_description_and_the_description_is_the_fallback():
    named = rules.assign_layer("Message Queue", "Data Store", "Vector store for the LLM")
    assert named == ("L4", "queue", "name")
    # Among description matches, the first layer from L1 wins: the reference's evaluation order.
    fallback = rules.assign_layer("Session Store", "Data Store", "Redis-backed cache behind the LLM")
    assert fallback == ("L1", "llm", "type-description")
    assert rules.assign_layer("Billing", "Data Store", "Queue of invoices") == ("L4", "queue", "type-description")


def test_a_phrase_does_not_span_the_type_and_the_description():
    assert rules.assign_layer("Billing", "rate", "limit of invoices").rule == "none"


# =============================================================================
# Patterns on every shipped example (R-01 to R-06)
# =============================================================================

AGENTIC_APP_AGENTS = ("LLM Agent Orchestrator", "Specialist Agent", "Inter-Agent Communication Channel",
                      "Long-Running Learning Loop", "Clinical Advisory Sub-Agent")
EXPECTED_AGENTS = {
    "agentic-app": AGENTIC_APP_AGENTS,
    "agentic-app/sample-report": AGENTIC_APP_AGENTS,
    # A mention of another component doesn't make an agent (pr2 §3).
    "maestro-reference": (
        "Inter-Agent Communication Channel", "Supervisor Orchestrator", "Diagnostic Agent", "Treatment Planner Agent",
        "Clinical LLM", "Risk Stratification Model", "Model Inference API Gateway"),
    "mermaid-agentic-app": ("LLM Agent Orchestrator",),
    "predictive-ml-app/sample-report": ("Model Training Pipeline",),
    "ascii-web-api": (), "consumer-agent-app/sample-report": (), "free-text-microservice": (),
    "microservices": (), "mobile-banking-app/sample-report": (), "web-app": (),
}
PASSING = ("agentic-app", "agentic-app/sample-report", "maestro-reference")

_AGENTIC_APP = {
    "trust_exploitation": "S-1 S-2 S-3 S-4 S-5 S-8 S-9",   # S-4, S-5, S-9: the stem "impersonat"
    "temporal_attack": "T-8 AG-7",                         # AG-7: the stem "gradual"
    "communication_vulnerability": "I-4 AG-4",
    "resource_competition": "D-1 D-2 D-8",
    "agent_collusion": "AG-2 LLM-8",
    "emergent_behavior": "LLM-4 LLM-11 LLM-14 MI-1",
}
# Every finding that isn't listed gets "none", and so does every finding of an example that isn't listed.
EXPECTED_PATTERNS = {
    "agentic-app": _AGENTIC_APP,
    "agentic-app/sample-report": dict(
        _AGENTIC_APP,
        temporal_attack="T-8 AG-7 LLM-16",
        resource_competition="D-1 D-2 D-8 D-11",           # D-11: the stem "monopol"
        agent_collusion="AG-2 AG-8 LLM-8 LLM-15"),         # AG-8: R-01 comes before R-05
    "maestro-reference": {
        "trust_exploitation": "S-1 S-2 S-3 S-5 S-6 S-7 AG-1 AG-2",
        "communication_vulnerability": "I-3",
        "resource_competition": "D-4 D-5 D-10",
        "agent_collusion": "AG-8",
        "temporal_attack": "T-16 D-16 LLM-2 LLM-5",        # its learning loop is named in a description only
    },
}


def test_every_shipped_example_has_an_expectation():
    assert set(EXPECTED_AGENTS) == set(EXAMPLES)


@pytest.mark.parametrize("name", EXAMPLES)
def test_gate_on_shipped_examples(name):
    components, flows, _ = _example(name)
    gate = rules.multi_agent(components, flows)
    assert gate.agents == EXPECTED_AGENTS[name]
    assert gate.passed == (name in PASSING)
    assert gate.reason


@pytest.mark.parametrize("name", EXAMPLES)
def test_patterns_on_shipped_examples(name):
    labels = _labels(name)
    assert labels, "no findings read from %s" % name
    expected = {finding: pattern for pattern, ids in EXPECTED_PATTERNS.get(name, {}).items() for finding in ids.split()}
    assert set(expected) <= set(labels)
    assert labels == {finding: expected.get(finding, "none") for finding in labels}


def test_sc6_mermaid_agentic_app_has_no_pattern_even_for_loaded_text():
    components, flows, findings = _example("mermaid-agentic-app")
    assert len(findings) >= 14
    assert set(_labels("mermaid-agentic-app").values()) == {"none"}
    every_token = " ".join(token for rule in rules.RULES
                           for token in rule["match_conditions"].get("description_contains", []))
    gate = rules.multi_agent(components, flows)
    for component in components:
        for finding in ("S-1", "I-1", "D-1", "AG-1", "LLM-1"):
            assert rules.classify_pattern(rules.FindingText(finding, every_token), gate, component, flows) == "none"


# =============================================================================
# The rules one by one, on a small multi-agent system
# =============================================================================

PLANNER = rules.Component("Planner Agent", "Process", "Plans the work")
WORKER = rules.Component("Worker Agent", "Process", "Does the work")
BUS = rules.Component("Message Bus", "Process", "Carries agent messages")
MEMORY = rules.Component("Agent Memory", "Data Store", "Notes kept between sessions")
SYSTEM = [PLANNER, WORKER, BUS, MEMORY]
FLOWS = [rules.Flow("Planner Agent", "Worker Agent"), rules.Flow("Planner Agent", "Message Bus")]


def _pattern(finding, text, component=PLANNER, components=SYSTEM, flows=FLOWS):
    gate = rules.multi_agent(components, flows)
    return rules.classify_pattern(rules.FindingText(finding, text), gate, component, flows)


@pytest.mark.parametrize("finding, text, component, pattern", [
    ("AG-1", "Agents collude over a shared channel", PLANNER, "agent_collusion"),
    ("LLM-1", "A cross-agent payload", PLANNER, "agent_collusion"),
    ("T-1", "A dormant trigger in stored notes", MEMORY, "temporal_attack"),
    ("MI-1", "An emergent loop", PLANNER, "emergent_behavior"),
    ("S-1", "A forged identity", PLANNER, "trust_exploitation"),
    ("TE-1", "Users over-trust the reply", PLANNER, "trust_exploitation"),   # a hyphen ends a word
    ("I-1", "Traffic is readable", BUS, "communication_vulnerability"),
    ("AG-2", "Traffic is readable", BUS, "communication_vulnerability"),
    ("D-1", "One caller takes every resource", PLANNER, "resource_competition"),
    ("D-2", "One caller can monopolize the pool", PLANNER, "resource_competition"),
])
def test_each_rule(finding, text, component, pattern):
    assert _pattern(finding, text, component) == pattern


@pytest.mark.parametrize("finding, text", [
    ("S-1", "A stolen password"),            # R-04 needs a finding-level token
    ("AG-1", "The action runs unreviewed"),  # R-04 and R-02 need one too
    ("T-1", "A row is changed"),             # R-02 has no category filter, only the token
    ("S-2", "An untrusted caller"),          # whole words: "untrusted" isn't "trust"
    ("LLM-1", "Unsupervised interactions"),  # whole words: "interactions" isn't "interaction"
    ("D-1", "The clockwork stalls"),
    ("T-2", "Agents collude"),               # R-01 is for agentic and llm findings
    ("E-1", "A forged identity"),            # R-04 is for spoofing and agentic findings
])
def test_no_rule_matches(finding, text):
    assert _pattern(finding, text) == "none"


# A stem matches a word that starts with it. Each pair is (the words it takes, its near misses).
STEMS = {
    "impersonat*": ("S-1", "impersonate impersonates impersonating impersonation", "impersonal reimpersonate"),
    "collud*": ("AG-1", "collude colludes colluding", "collide collusive colloquial"),
    "cascad*": ("MI-1", "cascade cascades cascading", "cascara cascara-like"),
    "gradual*": ("T-1", "gradual gradually", "graduate graduated"),
    "monopol*": ("D-1", "monopolize monopolises monopoly", "monopod monolith"),
}
STEM_PATTERNS = {"impersonat*": "trust_exploitation", "collud*": "agent_collusion", "cascad*": "emergent_behavior",
                 "gradual*": "temporal_attack", "monopol*": "resource_competition"}


@pytest.mark.parametrize("stem", sorted(STEMS))
def test_each_stem_and_its_near_misses(stem):
    finding, words, near = STEMS[stem]
    for word in words.split():
        assert _pattern(finding, "It can %s here" % word) == STEM_PATTERNS[stem], word
    for word in near.split():
        assert _pattern(finding, "It can %s here" % word) == "none", word


@pytest.mark.parametrize("finding, word, pattern", [
    ("AG-1", "coordinated", "agent_collusion"), ("AG-1", "jointly", "agent_collusion"),
    ("AG-1", "collusion", "agent_collusion"),
    ("AG-1", "coordinates", "none"), ("AG-1", "coordination", "none"), ("AG-1", "jointed", "none"),
    ("D-1", "resources", "none"),                                      # plurals stay out
])
def test_the_added_words(finding, word, pattern):
    assert _pattern(finding, "A %s step" % word) == pattern


def test_the_token_lists_are_the_contracts():
    tokens = {rule["rule_id"]: rule["match_conditions"].get("description_contains") for rule in rules.RULES}
    assert tokens["R-01"] == ["coordinate", "coordinated", "joint", "jointly", "collud*", "collusion", "cross-agent",
                              "inter-agent", "shared channel", "shared memory"]
    assert sorted(token for listed in tokens.values() if listed for token in listed if token.endswith("*")) == [
        "cascad*", "collud*", "gradual*", "impersonat*", "monopol*"]


def test_the_earlier_priority_wins():
    assert _pattern("AG-1", "Agents collude on identity over a gradual drift") == "agent_collusion"
    assert _pattern("AG-1", "Identity drift") == "temporal_attack"


def test_conditions_of_the_architecture():
    no_memory = [PLANNER, WORKER, BUS]
    assert _pattern("T-1", "A gradual change", components=no_memory) == "none"
    assert _pattern("AG-1", "Agents collude", flows=[rules.Flow("Planner Agent", "Agent Memory")]) == "none"
    one_agent = [PLANNER, rules.Component("Message Bus", "Data Store", "Carries messages")]
    assert _pattern("I-1", "Traffic is readable", one_agent[1], one_agent) == "none"


def test_an_unknown_finding_id_is_refused():
    with pytest.raises(ValueError):
        _pattern("X-1", "anything")


# =============================================================================
# The multi-agent test: M-3 and the keyword exception (S-15)
# =============================================================================

@pytest.mark.parametrize("name", ["MCP Tool Server", "Tool Server Agent", "MCP Gateway", "Plugin Host",
                                  "Function Server", "ToolServer Agent", "MCPServer"])
def test_a_tool_or_mcp_server_is_not_an_agent(name):
    components = [PLANNER, rules.Component(name, "Process", "An agent's MCP server and plugin")]
    gate = rules.multi_agent(components, [rules.Flow("Planner Agent", name)])
    assert gate.agents == ("Planner Agent",)
    assert not gate.passed


def _process(name, description=""):
    return rules.Component(name, "Process", description)


def _agents(*components):
    return rules.multi_agent(components, []).agents


@pytest.mark.parametrize("description", [
    "Sends queries to Planner Agent",
    "Sends queries to the  PLANNER\nagent.",        # casefolded, with whitespace collapsed
    "(Planner Agent) asks; Planner Agent answers",  # every occurrence
])
def test_a_mention_of_another_component_does_not_make_an_agent(description):
    assert _agents(PLANNER, _process("Portal", description)) == ("Planner Agent",)


def test_a_shortened_mention_still_counts():
    orchestrator = _process("LLM Agent Orchestrator")
    assert _agents(orchestrator, _process("Portal", "Calls the Orchestrator")) == (orchestrator.name, "Portal")


def test_longer_names_are_taken_out_first():
    # "Planner" first would leave "agent" behind.
    others = (_process("Planner"), _process("Planner Agent"))
    assert _agents(*others, _process("Portal", "Calls the Planner Agent")) == ("Planner Agent",)


def test_only_a_whole_word_name_is_taken_out():
    model = rules.Component("Model", "Data Store")
    assert _agents(model, _process("Portal", "Reads the Model")) == ()
    assert _agents(model, _process("Portal", "Does modelling")) == ("Portal",)


def test_own_words_ignore_names_of_two_characters_or_fewer():
    components = [_process("Portal", "Writes to DB and Ledger"), _process("DB"), _process("Ledger")]
    assert rules._own_words(components[0], rules._names(components)).split() == ["writes", "to", "db", "and"]


def test_own_words_keep_the_components_own_name():
    components = [_process("Portal", "The Portal calls the Ledger"), _process("Ledger")]
    assert rules._own_words(components[0], rules._names(components)).split() == ["the", "portal", "calls", "the"]


def test_own_words_show_that_a_component_keeps_state():
    telemetry = rules.Component("Telemetry", "Data Store", "Carries the learning loop")
    assert rules.multi_agent([PLANNER, telemetry], []).persistent_state
    # Naming another stateful component says nothing about this one: without that component, it does.
    logger = rules.Component("Logger", "Data Store", "Records the Reward Store writes of the Feedback Loop")
    loop = rules.Component("Feedback Loop", "Process")
    assert list(c.name for c in rules._stateful([logger, loop])) == ["Feedback Loop"]
    assert list(c.name for c in rules._stateful([logger])) == ["Logger"]
    # The channel indicator reads names and types only.
    carrier = rules.Component("Relay", "Data Store", "A message bus")
    assert _pattern("I-1", "Traffic is readable", carrier, [PLANNER, WORKER, carrier]) == "none"


def test_only_processes_are_agents():
    gate = rules.multi_agent([PLANNER, MEMORY, rules.Component("Human Agent", "External Entity", "")], [])
    assert gate.agents == ("Planner Agent",) and not gate.passed


def test_keyword_exception_one_agent_matches_only_r02():
    components = [rules.Component("Support Agent", "Process", "Built to join a multi-agent swarm later"),
                  rules.Component("MCP Tool Server", "Process", "Runs tools"),
                  rules.Component("Shared Memory", "Data Store", "Scratch space"),
                  rules.Component("Agent Memory Store", "Data Store", "Notes kept between sessions")]
    flows = [rules.Flow("Support Agent", "MCP Tool Server"), rules.Flow("Support Agent", "Shared Memory")]
    gate = rules.multi_agent(components, flows)
    assert gate.passed and gate.agents == ("Support Agent",)
    every_token = " ".join(token for rule in rules.RULES
                           for token in rule["match_conditions"].get("description_contains", []))
    found = {rules.classify_pattern(rules.FindingText(finding, every_token), gate, component, flows)
             for finding in ("S-1", "I-1", "D-1", "AG-1", "LLM-1") for component in components}
    assert found == {"temporal_attack"}
    # Without a temporal token nothing matches, not even R-05 on the shared memory: it needs two agents.
    rest = " ".join(token for rule in rules.RULES if rule["rule_id"] != "R-02"
                    for token in rule["match_conditions"].get("description_contains", []))
    assert {rules.classify_pattern(rules.FindingText(finding, rest), gate, component, flows)
            for finding in ("S-1", "I-1", "D-1", "AG-1", "LLM-1") for component in components} == {"none"}


# =============================================================================
# AGP- generation (FR-20, S-15)
# =============================================================================

def _plan(components, flows, carried=(), high_water=0, state="unknown"):
    gate = rules.multi_agent(components, flows)
    return rules.generate_agp(gate, rules.Architecture(components, flows),
                              rules.BaselineAgp(tuple(carried), high_water, state))


GENERATORS = ("agent_collusion", "temporal_attack", "emergent_behavior")


def test_agp_without_a_baseline():
    components, flows, _ = _example("agentic-app")
    plan = _plan(components, flows)
    assert plan.new == [{"id": "AGP-%d" % n, "pattern": pattern} for n, pattern in enumerate(GENERATORS, 1)]
    assert [plan.cells[item["id"]]["component"] for item in plan.new] == [
        "LLM Agent Orchestrator", "Long-Running Learning Loop", "LLM Agent Orchestrator"]
    assert plan.kept == [] and plan.resolved == []


def test_agp_cells():
    components, flows, _ = _example("agentic-app")
    plan = _plan(components, flows)
    tokens = {"agent_collusion": "ASI-07", "temporal_attack": "ASI-06", "emergent_behavior": "ASI-08"}
    for item in plan.new:
        cells = plan.cells[item["id"]]
        assert set(cells) == {"component", "threat", "likelihood", "impact", "risk_level", "mitigation",
                              "owasp_reference"}
        assert (cells["likelihood"], cells["impact"], cells["risk_level"]) == ("MEDIUM", "MEDIUM", "Medium")
        assert cells["owasp_reference"] == tokens[item["pattern"]]
        assert cells["component"] in cells["threat"] and "{" not in cells["threat"]
        assert "\n" not in cells["threat"] + cells["mitigation"]
        assert cells["mitigation"].startswith("Recommended controls: ")
        assert "Recommended controls" not in cells["threat"]


def test_each_generation_template_classifies_to_its_own_rule():
    components, flows, _ = _example("agentic-app")
    plan = _plan(components, flows)
    gate = rules.multi_agent(components, flows)
    by_name = {c.name: c for c in components}
    for item in plan.new:
        cells = plan.cells[item["id"]]
        finding = rules.FindingText(item["id"], cells["threat"])
        assert rules.classify_pattern(finding, gate, by_name[cells["component"]], flows) == item["pattern"]


def _targets(plan):
    return {item["pattern"]: plan.cells[item["id"]]["component"] for item in plan.new}


def test_agp_needs_the_architecture_only_of_its_own_pattern():
    assert [item["pattern"] for item in _plan([PLANNER, WORKER], FLOWS[:1]).new] == [
        "agent_collusion", "emergent_behavior"]                  # no component keeps state
    components, flows, _ = _example("maestro-reference")
    assert _targets(_plan(components, flows)) == {
        "agent_collusion": "Inter-Agent Communication Channel",
        "temporal_attack": "Outcomes Telemetry and Physician Override Audit Store",
        "emergent_behavior": "Inter-Agent Communication Channel"}
    components, flows, _ = _example("mermaid-agentic-app")      # fails the multi-agent test
    assert _plan(components, flows) == ([], {}, [], [])


@pytest.mark.parametrize("flow", [("Beta Agent", "Gamma Agent"), ("Gamma Agent", "Beta Agent")])
def test_collusion_targets_the_first_agent_on_an_inter_agent_flow(flow):
    components = [_process("Alpha Agent"), _process("Beta Agent"), _process("Gamma Agent"), MEMORY]
    flows = [rules.Flow("Alpha Agent", "Agent Memory"), rules.Flow(*flow)]
    targets = _targets(_plan(components, flows))
    assert targets["agent_collusion"] == "Beta Agent"
    assert targets["emergent_behavior"] == "Alpha Agent"


def test_temporal_targets_a_name_or_type_before_own_words():
    telemetry = rules.Component("Telemetry", "Data Store", "Carries the learning loop")
    assert _targets(_plan([PLANNER, WORKER, telemetry, MEMORY], []))["temporal_attack"] == "Agent Memory"
    assert _targets(_plan([PLANNER, WORKER, telemetry], []))["temporal_attack"] == "Telemetry"


ONE_AGENT = [_process("Support Agent", "Part of a swarm")]


@pytest.mark.parametrize("pattern, components, flows, condition", [
    ("agent_collusion", [PLANNER, WORKER], [], "inter-agent-flow"),
    ("temporal_attack", [PLANNER, WORKER], [], "persistent-state"),
    ("emergent_behavior", ONE_AGENT, [], "two-agents"),
    ("trust_exploitation", ONE_AGENT, [], "two-agents"),
    ("resource_competition", ONE_AGENT, [], "two-agents"),
    ("communication_vulnerability", [PLANNER, WORKER], [], "inter-agent-channel"),
    ("communication_vulnerability", ONE_AGENT + [rules.Component("Message Bus", "Data Store")], [],
     "inter-agent-channel"),
    # The multi-agent test is named before the pattern's own condition.
    ("agent_collusion", [PLANNER], [], "multi-agent-test"),
    ("temporal_attack", [PLANNER], [], "multi-agent-test"),
])
def test_the_first_failed_condition_is_named(pattern, components, flows, condition):
    plan = _plan(components, flows, carried=[("AGP-1", pattern)])
    assert plan.resolved == [{"id": "AGP-1", "cause": "rule-change", "condition": condition}]


def test_agp_ids_continue_above_the_high_water_mark_and_carried_patterns_are_not_repeated():
    components, flows, _ = _example("agentic-app")
    plan = _plan(components, flows, carried=[("AGP-02", "temporal_attack")], high_water=7)
    assert plan.new == [{"id": "AGP-8", "pattern": "agent_collusion"}, {"id": "AGP-9", "pattern": "emergent_behavior"}]
    assert plan.kept == ["AGP-2"] and plan.resolved == []
    plan = _plan(components, flows, carried=[("AGP-12", "trust_exploitation")])
    assert plan.new[0]["id"] == "AGP-13" and plan.kept == ["AGP-12"]


@pytest.mark.parametrize("state, cause", [("unchanged", "rule-change"), ("unknown", "rule-change"),
                                          ("changed", "architecture-change")])
def test_carried_agp_resolves_with_its_cause_when_the_gate_fails(state, cause):
    components, flows, _ = _example("mermaid-agentic-app")
    carried = [("AGP-10", "none"), ("AGP-2", "trust_exploitation"), ("AGP-1", "emergent_behavior")]
    plan = _plan(components, flows, carried=carried, state=state)
    assert plan.resolved == [{"id": identity, "cause": cause, "condition": "multi-agent-test"}
                             for identity in ("AGP-1", "AGP-2", "AGP-10")]
    assert plan.new == [] and plan.kept == []


def test_carried_agp_resolves_when_its_own_precondition_fails_and_is_not_replaced():
    # No component keeps state.
    plan = _plan([PLANNER, WORKER, BUS], FLOWS, carried=[
        ("AGP-1", "temporal_attack"), ("AGP-2", "communication_vulnerability"), ("AGP-3", "multiple")])
    assert plan.resolved == [{"id": "AGP-1", "cause": "rule-change", "condition": "persistent-state"}]
    assert plan.kept == ["AGP-2", "AGP-3"]
    assert [item["id"] for item in plan.new] == ["AGP-4", "AGP-5"]
    assert "temporal_attack" not in [item["pattern"] for item in plan.new]


def test_a_bad_baseline_is_refused():
    with pytest.raises(ValueError):
        _plan(SYSTEM, FLOWS, state="maybe")
    with pytest.raises(ValueError):
        _plan(SYSTEM, FLOWS, carried=[("AG-1", "temporal_attack")])


# =============================================================================
# Routing (P-6)
# =============================================================================

def test_route_names_are_the_roster():
    assert rules.ROUTE_NAMES == tuple(name[len("tachi-"):] for name in tachi_parts.ROSTER)


@pytest.mark.parametrize("finding, agent", [
    ("S-1", "spoofing"), ("T-1", "tampering"), ("R-1", "repudiation"), ("I-1", "info-disclosure"),
    ("D-1", "denial-of-service"), ("E-1", "privilege-escalation"), ("TE-1", "human-trust-exploitation"),
    ("OI-1", "output-integrity"), ("MI-1", "misinformation"),
])
def test_route_by_prefix(finding, agent):
    assert rules.route(finding, "OWASP LLM01:2026") == agent


# Each token that a shipped example's AG or LLM row names. 2025 codes are read as their 2026 category
# (baseline-correlation.md, "OWASP edition re-keying"). A token that no agent declares takes the default.
EXAMPLE_ROUTES = {
    ("AG", "ASI-01"): "agent-autonomy", ("AG", "ASI-02"): "tool-abuse", ("AG", "ASI-07"): "tool-abuse",
    ("AG", "ASI07:2026"): "tool-abuse", ("AG", "ASI-08"): "agent-autonomy", ("AG", "ASI-10"): "agent-autonomy",
    ("AG", "MCP-03"): "tool-abuse", ("AG", "AML.T0060"): "agent-autonomy",
    ("LLM", "LLM01:2025"): "prompt-injection", ("LLM", "LLM03:2025"): "data-poisoning",
    ("LLM", "LLM05:2025"): "output-integrity", ("LLM", "LLM10:2025"): "model-theft",
    ("LLM", "ML03:2023"): "model-theft", ("LLM", "ML04:2023"): "model-theft",
    ("LLM", "ML06:2023"): "model-theft", ("LLM", "AML.T0024"): "model-theft",
}
EXAMPLE_TOKEN = re.compile(r"LLM\d\d:\d{4}|ML\d\d:\d{4}|ASI-\d\d|ASI\d\d:\d{4}|MCP-\d\d|AML\.T\d{4}")


def test_route_over_every_token_of_the_shipped_examples():
    used = set()
    for name in EXAMPLES:
        for finding, _, _, references in _example(name)[2]:
            prefix = finding.split("-")[0]
            if prefix in ("AG", "LLM"):
                used.update((prefix, token) for token in EXAMPLE_TOKEN.findall(references))
    assert used and used <= set(EXAMPLE_ROUTES)
    for (prefix, token), agent in EXAMPLE_ROUTES.items():
        assert rules.route(prefix + "-1", "OWASP " + token) == agent, token


@pytest.mark.parametrize("finding, references, agent", [
    ("LLM-1", "OWASP LLM05:2026", "data-poisoning"),
    ("LLM-1", "OWASP LLM10:2026", "output-integrity"),
    ("LLM-1", "OWASP ML03:2023; AML.T0024", "model-theft"),
    ("LLM-1", "T1195, OWASP LLM08:2026", "prompt-injection"),
    ("AG-1", "OWASP LLM07:2026", "misinformation"),
    ("AG-1", "MCP-05, ASI-01", "tool-abuse"),           # the first declared token decides
    ("AG-1", "OWASP LLM02:2026", "agent-autonomy"),
    ("AG-1", "", "agent-autonomy"),
    ("LLM-1", "\u2014", "prompt-injection"),
])
def test_route_by_token(finding, references, agent):
    assert rules.route(finding, references) == agent


@pytest.mark.parametrize("finding", ["AGP-1", "X-1", "AG", "AG-1x", ""])
def test_route_refuses_what_has_no_route(finding):
    with pytest.raises(ValueError):
        rules.route(finding, "ASI-01")


def _declared_tokens():
    declared = {}
    for agent in ("prompt-injection", "data-poisoning", "model-theft", "output-integrity", "misinformation",
                  "agent-autonomy", "tool-abuse", "human-trust-exploitation"):
        text = (AGENTS / (agent + ".md")).read_text(encoding="utf-8")
        metadata = text.split("## Metadata")[1].split("```yaml")[1].split("```")[0]
        for reference in yaml.safe_load(metadata)["owasp_references"]:
            token = EXAMPLE_TOKEN.search(reference.replace("ASI09:2026", "ASI-09")).group(0)
            declared.setdefault(token, set()).add(agent)
    return declared


def test_token_routes_are_the_declared_tokens_and_each_owner_declares_its_token():
    declared = _declared_tokens()
    assert set(rules.TOKEN_ROUTES) == set(declared)
    for token, owner in rules.TOKEN_ROUTES.items():
        assert owner in declared[token], token


# =============================================================================
# Determinism (SC-5)
# =============================================================================

RUN_ALL = """
import json, sys
sys.path.insert(0, sys.argv[1])
sys.path.insert(0, sys.argv[2])
import test_maestro_rules as t
out = []
for name in t.EXAMPLES:
    components, flows, _ = t._example(name)
    out.append([name, t.rules.multi_agent(components, flows), t._plan(components, flows), t._labels(name),
                [t.rules.assign_layer(*c) for c in components]])
sys.stdout.write(json.dumps(out))
"""


def test_two_processes_give_byte_identical_output():
    here = str(Path(__file__).resolve().parent)

    def run(seed):
        return subprocess.run([sys.executable, "-B", "-c", RUN_ALL, str(SCRIPTS), here],
                              capture_output=True, check=True, env=dict(os.environ, PYTHONHASHSEED=seed)).stdout

    first = run("1")
    assert json.loads(first) and first == run("2")


# =============================================================================
# Drift against the shared references
# =============================================================================

def _reference():
    return PATTERN_REFERENCE.read_text(encoding="utf-8")


def test_rules_equal_the_reference_yaml():
    text = _reference()
    stated = yaml.safe_load(re.search(r"```yaml\n(rules:.*?)```", text, re.S).group(1))["rules"]
    assert [dict(rule) for rule in rules.RULES] == stated
    assert [rule["priority"] for rule in rules.RULES] == sorted({rule["priority"] for rule in rules.RULES})
    # R-02's and R-04's finding-level tokens are the "Keyword indicators" of their patterns' definitions.
    for rule, section in (("R-02", "1.3"), ("R-04", "1.4")):
        body = text.split("### %s " % section)[1].split("### ")[0]
        indicators = re.findall(r"`([^`]+)`", re.search(r"\*\*Keyword indicators\*\*: (.*)", body).group(1))
        assert indicators == next(item for item in stated if item["rule_id"] == rule)["match_conditions"]["description_contains"]


def test_component_tokens_and_gate_keywords_equal_the_reference():
    text = _reference()
    for token, stated in (("persistent_state", ("fine_tuning_pipeline", "persistent_agent_memory",
                                                "long_running_learning_loop")),
                          ("inter_agent_channel", ("inter_agent_channel",))):
        found = []
        for name in stated:
            row = re.search(r"^\| `%s` \| (.*?) \| R-0" % name, text, re.M).group(1)
            found += re.findall(r'"([^"]+)"', re.sub(r"\([^)]*\)", "", row))
        assert list(rules.COMPONENT_TOKENS[token]) == found
    keywords = re.search(r"keywords=\[([^\]]+)\]", text).group(1)
    assert list(rules.GATE_KEYWORDS) == re.findall(r'"([^"]+)"', keywords)
    stated = re.search(r"The dispatch keywords are (.*?)\. Data stores", text).group(1)
    assert list(rules.AGENT_KEYWORDS) == re.findall(r"`([^`]+)`", stated)
    stated = re.search(r"a component whose name or type holds (.*?), as whole words", text).group(1)
    assert list(rules.TOOL_SERVERS) == re.findall(r"`([^`]+)`", stated)


def test_the_worked_examples_table_is_what_the_code_finds():
    rows = tachi_parsers.parse_markdown_table(_reference(), section_header="### Worked Examples on the Tachi Examples")
    assert len(rows) == 7
    for row in rows:
        components, flows, _ = _example(row["Example"])
        gate = rules.multi_agent(components, flows)
        text = "\n".join(c.name + "\n" + c.description for c in components).lower()
        found = (str(len(gate.agents)), "yes" if "inter-agent data flow" in gate.reason else "no",
                 ", ".join(k for k in rules.GATE_KEYWORDS if k in text) or "none", "yes" if gate.persistent_state else "no",
                 "true" if gate.passed else "false")
        assert found == tuple(row[column] for column in ("Agents (a)", "Inter-agent flow (b)", "Gate keywords (c)", "Persistent state",
                                                          "Result")), row["Example"]


def test_layer_keywords_are_the_references_word_for_word():
    text = LAYER_REFERENCE.read_text(encoding="utf-8")
    body = text.split("## Keyword-to-Layer Mapping")[1].split("## Output Format")[0]
    stated = [(layer, tuple(re.findall(r"^\| `([^`]+)` \|$", block, re.M)))
              for layer, block in re.findall(r"^### (L[1-7]) — [^\n]+\n(.*?)(?=^### |^---)", body, re.M | re.S)]
    assert stated == list(rules.LAYER_KEYWORDS)


def test_the_2025_rekey_equals_the_reference():
    text = CORRELATION_REFERENCE.read_text(encoding="utf-8")
    assert rules.LLM_2025_TO_2026 == dict(re.findall(r"^\| `LLM(\d\d):2025` \| `LLM(\d\d):2026` \|", text, re.M))


def test_dispatch_keywords_equal_the_reference():
    text = DISPATCH_REFERENCE.read_text(encoding="utf-8")
    found = []
    for family in ("LLM", "AG"):
        block = text.split("**%s keywords**" % family)[1].split("dispatch triggers")[0]
        found += re.findall(r'^- `"([^"]+)"`', block, re.M)
    assert list(rules.AGENT_KEYWORDS) == [keyword.lower() for keyword in found]
