"""MAESTRO layers, agentic patterns, ``AGP-`` planning and re-assessment routing (F-488 PR 2, pr2 §3).

Every function is pure over its arguments, reads no file and builds no regex from input. The same inputs give
byte-identical outputs. The data restates ``maestro-agentic-patterns-shared.md``, the AI dispatch keywords of
``dispatch-rules.md`` and the agents' declared OWASP tokens, which drift tests compare. The layer word lists are
this module's, for ``maestro-layers-shared.md`` to state word for word.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, NamedTuple, Sequence, Tuple


class Component(NamedTuple):
    name: str
    dfd_type: str
    description: str = ""


class Flow(NamedTuple):
    source: str
    destination: str
    data: str = ""
    protocol: str = ""


class FindingText(NamedTuple):
    finding_id: str
    description: str  # the Threat cell


class Architecture(NamedTuple):
    components: Sequence[Component]
    flows: Sequence[Flow]


class BaselineAgp(NamedTuple):
    carried: Sequence[Tuple[str, str]] = ()  # the baseline's open AGP- findings, as (ID, pattern)
    high_water: int = 0  # its highest AGP- number, resolved findings included
    architecture_state: str = "unknown"  # changed, unchanged or unknown


class LayerAssignment(NamedTuple):
    layer: str  # L1 to L7, or Unclassified
    keyword: str
    rule: str  # name, type-description or none


class GateResult(NamedTuple):
    passed: bool
    agents: Tuple[str, ...]  # component names, in inventory order
    reason: str
    persistent_state: bool = False  # architecture-wide, so that classify_pattern needs one component only


class AgpPlan(NamedTuple):
    new: List[Dict[str, str]]
    cells: Dict[str, Dict[str, str]]
    kept: List[str]
    resolved: List[Dict[str, str]]


# --- Layers (FR-18) ----------------------------------------------------------------------------------------------
# A keyword is a whole word or a phrase of whole words. A final "*" makes its last word a stem.

LAYER_KEYWORDS: Tuple[Tuple[str, Tuple[str, ...]], ...] = (
    ("L1", ("llm*", "language model*", "gpt*", "claude", "gemini", "base model*", "fine-tuned model*",
            "model weights", "foundation model*", "inference engine*")),
    ("L2", ("vector*", "rag", "embedding*", "training data", "data pipeline*", "knowledge base*", "vector db",
            "vector store*", "fine-tuning", "dataset*", "corpus", "corpora", "index", "indexes", "indexing",
            "indices", "database*", "cache*")),
    ("L3", ("orchestrator*", "orchestration", "planner*", "executor*", "tool dispatch*", "agent framework*",
            "tool server*", "mcp server*", "function calling", "chain", "chains", "workflow engine*")),
    ("L4", ("container*", "runtime*", "api gateway*", "load balancer*", "reverse proxy", "cdn", "dns", "ingress",
            "kubernetes", "docker", "serverless", "network*", "queue*", "registry", "registries")),
    ("L5", ("audit log*", "log", "logs", "logger*", "logging", "monitor*", "siem", "anomaly detect*", "telemetry",
            "metrics", "tracing", "forensic*", "alerting", "observability")),
    ("L6", ("auth", "authn", "authz", "oauth*", "authentic*", "authoriz*", "authoris*", "waf", "firewall*",
            "secrets manager", "guardrail*", "content filter*", "rate limit*", "encrypt*", "rbac", "iam",
            "access control*", "security")),
    ("L7", ("multi-agent", "agent-to-agent", "swarm*", "delegation", "coordination", "supervisor*", "sub-agent*",
            "agent registry", "agent mesh", "chat ui", "dashboard*", "admin console*", "web interface*",
            "frontend", "front end", "user portal*", "api endpoint*", "rest api*", "graphql", "graph ql",
            "client*", "user", "users")),
)

_CASE_BOUNDARY = re.compile(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z]{2})")


def _words(text: str) -> List[str]:
    """Lower-case words. ``VectorDB`` and ``LLMGateway`` are two words each."""
    return re.findall(r"[a-z0-9]+", _CASE_BOUNDARY.sub(" ", text).lower())


def _ends(words: List[str], keyword: str) -> List[int]:
    """The index after each place where ``keyword`` stands in ``words``."""
    stem = keyword.endswith("*")
    parts = _words(keyword)
    size = len(parts)
    return [start + size for start in range(len(words) - size + 1)
            if words[start:start + size - 1] == parts[:-1]
            and (words[start + size - 1].startswith(parts[-1]) if stem else words[start + size - 1] == parts[-1])]


def assign_layer(name: str, dfd_type: str, description: str) -> LayerAssignment:
    """The name decides. Of several keywords the one that ends last wins, then the longer, then the lower layer.
    A name with no keyword leaves it to the type and description, where the first layer from L1 wins."""
    words = _words(name)
    found = [((end, len(_words(keyword)), -order), layer, keyword)
             for order, (layer, keywords) in enumerate(LAYER_KEYWORDS)
             for keyword in keywords for end in _ends(words, keyword)]
    if found:
        _, layer, keyword = max(found, key=lambda match: match[0])
        return LayerAssignment(layer, keyword.rstrip("*"), "name")
    texts = (_words(dfd_type), _words(description))
    for layer, keywords in LAYER_KEYWORDS:
        for keyword in keywords:
            if any(_ends(text, keyword) for text in texts):
                return LayerAssignment(layer, keyword.rstrip("*"), "type-description")
    return LayerAssignment("Unclassified", "", "none")


# --- The multi-agent test and the pattern rules (FR-17) ----------------------------------------------------------

AGENT_KEYWORDS = ("llm", "model", "gpt", "claude",  # LLM dispatch
                  "agent", "autonomous", "orchestrator", "mcp server", "tool server", "plugin")  # AG dispatch
TOOL_SERVERS = ("tool server*", "mcp server*", "mcp", "plugin host*", "function server*")
GATE_KEYWORDS = ("multi-agent", "swarm", "supervisor", "delegation", "agent mesh")
COMPONENT_TOKENS: Dict[str, Tuple[str, ...]] = {
    "persistent_state": (
        "fine-tuning pipeline", "fine tuning pipeline", "training pipeline", "fine-tune pipeline",
        "agent memory", "persistent memory", "memory store", "long-term memory", "agent state store",
        "learning loop", "feedback loop", "continual learning", "RLHF loop", "reward model loop",
        "self-improvement loop"),
    "inter_agent_channel": (
        "inter-agent channel", "message bus", "agent communication channel", "shared queue", "shared memory"),
}
# Stems: the one rule token that isn't matched as a whole word.
_STEMS = ("monopol",)

# The YAML of maestro-agentic-patterns-shared.md, Section 3, in priority order. R-02 and R-04 take their definitions'
# "Keyword indicators" as their finding-level condition (FR-17).
RULES: Tuple[Dict[str, Any], ...] = (
    {"rule_id": "R-01", "pattern": "agent_collusion", "priority": 10,
     "match_conditions": {
         "category_in": ["agentic", "llm"],
         "architecture_has": {"topology": ["inter_agent_data_flow"]},
         "description_contains": ["coordinate", "joint", "collude", "cross-agent", "inter-agent", "shared channel",
                                  "shared memory"]},
     "generates_finding_when_no_match": True,
     "generation_template": """\
Two or more agentic components in {component} coordinate over an inter-agent
data flow, creating a potential for coordinated malicious action. Compromised
agents could jointly exfiltrate data, split prohibited actions across peers,
or issue coordinated tool calls that individually fall below per-agent
detection thresholds. Recommended controls: inter-agent rate limits,
coordination throttles, and per-flow audit logging.
"""},
    {"rule_id": "R-02", "pattern": "temporal_attack", "priority": 20,
     "match_conditions": {
         "architecture_has": {"topology": ["persistent_state"]},
         "description_contains": ["sleeper", "time-delayed", "gradual", "seasonal", "drift", "persistent state",
                                  "dormant", "re-training"]},
     "generates_finding_when_no_match": True,
     "generation_template": """\
The architecture includes {component} \u2014 a persistent-state component
(fine-tuning pipeline, persistent agent memory, or long-running learning
loop) that enables temporal attacks: sleeper agents activated by delayed
triggers, gradual corruption below detection thresholds, and seasonal
exploitation patterns. Recommended controls: training-data provenance
attestation, memory-write audit trails, and periodic behavioral
baselining against pre-training snapshots.
"""},
    {"rule_id": "R-03", "pattern": "emergent_behavior", "priority": 30,
     "match_conditions": {
         "category_in": ["agentic", "llm"],
         "architecture_has": {"topology": ["multi_agent"]},
         "description_contains": ["cascade", "unpredictable", "interaction", "emergent"]},
     "generates_finding_when_no_match": True,
     "generation_template": """\
Multi-agent interactions in {component} exhibit the potential for emergent
behavior \u2014 cascading failures, feedback amplification, or collective
optimization that bypasses per-agent safety evaluation. Recommended
controls: fail-safe shutdown circuits, bounded action scopes per agent,
and behavioral baselining of the collective agent system.
"""},
    {"rule_id": "R-04", "pattern": "trust_exploitation", "priority": 40,
     "match_conditions": {
         "category_in": ["spoofing", "agentic"],
         "architecture_has": {"topology": ["multi_agent"]},
         "description_contains": ["impersonate", "trust", "identity", "peer", "supervisor", "reputation",
                                  "credential forgery", "inter-agent identity"]},
     "generates_finding_when_no_match": False},
    {"rule_id": "R-05", "pattern": "communication_vulnerability", "priority": 50,
     "match_conditions": {
         "category_in": ["agentic", "info-disclosure"],
         "target_component_matches": {
             "type_or_name_regex": "(?i)(inter.?agent.?channel|message.?bus|agent.?communication.?channel"
                                   "|shared.?(queue|memory))"},
         "architecture_has": {"topology": ["inter_agent_channel"]}},
     "generates_finding_when_no_match": False},
    {"rule_id": "R-06", "pattern": "resource_competition", "priority": 60,
     "match_conditions": {
         "category_in": ["denial-of-service", "agentic"],
         "architecture_has": {"topology": ["multi_agent"]},
         "description_contains": ["resource", "monopol", "competition", "priority"]},
     "generates_finding_when_no_match": False},
)

# finding.yaml's category of each ID prefix.
_CATEGORIES = {"S": "spoofing", "T": "tampering", "R": "repudiation", "I": "info-disclosure",
               "D": "denial-of-service", "E": "privilege-escalation", "AG": "agentic", "AGP": "agentic",
               "TE": "agentic", "LLM": "llm", "OI": "llm", "MI": "llm"}
_FINDING_ID = re.compile(r"(AGP|AG|LLM|OI|MI|TE|S|T|R|I|D|E)-[0-9]{1,6}")


def _prefix(finding_id: str) -> str:
    match = _FINDING_ID.fullmatch(finding_id)
    if match is None:
        raise ValueError("not a finding ID: %r" % (finding_id,))
    return match.group(1)


def _key(name: str) -> str:
    return " ".join(name.split()).casefold()


def _has_token(component: Component, indicator: str) -> bool:
    return any(token.lower() in field.lower() for field in (component.name, component.dfd_type)
               for token in COMPONENT_TOKENS[indicator])


def _is_agent(component: Component) -> bool:
    """A process that a dispatch keyword names, unless it is a tool or MCP server (M-3)."""
    text = (component.name + "\n" + component.description).lower()
    return (component.dfd_type == "Process" and any(keyword in text for keyword in AGENT_KEYWORDS)
            and not any(_ends(_words(field), server) for field in (component.name, component.dfd_type)
                        for server in TOOL_SERVERS))


def _agent_flow(agents: Sequence[str], flows: Sequence[Flow]) -> bool:
    names = {_key(name) for name in agents}
    return any(_key(flow.source) in names and _key(flow.destination) in names
               and _key(flow.source) != _key(flow.destination) for flow in flows)


def multi_agent(components: Sequence[Component], flows: Sequence[Flow]) -> GateResult:
    """Passes on two agents, a flow between two agents, or a multi-agent keyword in a name or description."""
    agents = tuple(component.name for component in components if _is_agent(component))
    text = "\n".join(component.name + "\n" + component.description for component in components).lower()
    reasons = []
    if len(agents) >= 2:
        reasons.append("%d agents" % len(agents))
    if _agent_flow(agents, flows):
        reasons.append("inter-agent data flow")
    keywords = [keyword for keyword in GATE_KEYWORDS if keyword in text]
    if keywords:
        reasons.append("keywords: " + ", ".join(keywords))
    return GateResult(bool(reasons), agents, "; ".join(reasons) or "no condition holds",
                      any(_has_token(component, "persistent_state") for component in components))


def _architecture_has(rule: Dict[str, Any], gate: GateResult, components: Sequence[Component],
                      flows: Sequence[Flow]) -> bool:
    several = len(gate.agents) >= 2
    holds = {
        "multi_agent": several,
        "inter_agent_data_flow": _agent_flow(gate.agents, flows),
        "persistent_state": gate.persistent_state,
        "inter_agent_channel": several and any(_has_token(c, "inter_agent_channel") for c in components),
    }
    return any(holds[indicator] for indicator in rule["match_conditions"]["architecture_has"]["topology"])


def _says(description: str, token: str) -> bool:
    end = "" if token in _STEMS else r"(?![a-z0-9])"
    return re.search(r"(?<![a-z0-9])" + re.escape(token) + end, description) is not None


def classify_pattern(finding: FindingText, gate: GateResult, component: Component, flows: Sequence[Flow]) -> str:
    """The first rule, by priority, whose conditions all hold, or ``none``. No two rules share a priority."""
    category = _CATEGORIES[_prefix(finding.finding_id)]
    if not gate.passed:
        return "none"
    description = finding.description.lower()
    for rule in RULES:
        conditions = rule["match_conditions"]
        target = conditions.get("target_component_matches")
        tokens = conditions.get("description_contains")
        if (category in conditions.get("category_in", (category,))
                and (target is None or any(re.search(target["type_or_name_regex"], field)
                                           for field in (component.name, component.dfd_type)))
                and _architecture_has(rule, gate, (component,), flows)
                and (tokens is None or any(_says(description, token) for token in tokens))):
            return rule["pattern"]
    return "none"


# --- AGP- generation (FR-20, S-15) -------------------------------------------------------------------------------

_AGP_OWASP = {"agent_collusion": "ASI-07", "temporal_attack": "ASI-06", "emergent_behavior": "ASI-08"}
_CONTROLS = "Recommended controls:"


def _agp_cells(rule: Dict[str, Any], target: str) -> Dict[str, str]:
    # The label wraps across two template lines, so fold before splitting.
    threat, controls = " ".join(rule["generation_template"].split()).split(" " + _CONTROLS + " ")
    return {"component": target, "threat": threat.replace("{component}", target),
            "likelihood": "MEDIUM", "impact": "HIGH", "risk_level": "High",
            "mitigation": _CONTROLS + " " + controls,
            "owasp_reference": _AGP_OWASP[rule["pattern"]]}


def generate_agp(gate: GateResult, architecture: Architecture, baseline: BaselineAgp) -> AgpPlan:
    """One new finding per generating pattern that the architecture meets and the baseline doesn't carry. A carried
    finding whose pattern's architectural conditions fail is resolved, with the cause."""
    if baseline.architecture_state not in ("changed", "unchanged", "unknown"):
        raise ValueError("unknown architecture state: %r" % (baseline.architecture_state,))
    cause = "architecture-change" if baseline.architecture_state == "changed" else "rule-change"
    holds = {rule["pattern"]: gate.passed and _architecture_has(rule, gate, architecture.components,
                                                                architecture.flows)
             for rule in RULES}
    carried: Dict[int, str] = {}
    for finding_id, pattern in baseline.carried:
        if _prefix(finding_id) != "AGP":
            raise ValueError("not an AGP- ID: %r" % (finding_id,))
        carried.setdefault(int(finding_id[4:]), pattern)
    plan = AgpPlan([], {}, [], [])
    for number in sorted(carried):
        # A carried finding with no rule's pattern (none, multiple) has only the multi-agent test to meet.
        if holds.get(carried[number], gate.passed):
            plan.kept.append("AGP-%d" % number)
        else:
            plan.resolved.append({"id": "AGP-%d" % number, "cause": cause})
    top = max([baseline.high_water] + list(carried))
    for rule in RULES:
        pattern = rule["pattern"]
        if not (rule["generates_finding_when_no_match"] and holds[pattern]) or pattern in carried.values():
            continue
        if "persistent_state" in rule["match_conditions"]["architecture_has"]["topology"]:
            target = next(c.name for c in architecture.components if _has_token(c, "persistent_state"))
        else:
            target = gate.agents[0]
        top += 1
        plan.new.append({"id": "AGP-%d" % top, "pattern": pattern})
        plan.cells["AGP-%d" % top] = _agp_cells(rule, target)
    return plan


# --- Routing (P-6) -----------------------------------------------------------------------------------------------

ROUTE_NAMES = ("spoofing", "tampering", "repudiation", "info-disclosure", "denial-of-service",
               "privilege-escalation", "agent-autonomy", "tool-abuse", "human-trust-exploitation",
               "prompt-injection", "data-poisoning", "model-theft", "output-integrity", "misinformation")

# Each token that an agent declares, with one owner. A shared token's other declarer is named beside it.
TOKEN_ROUTES: Dict[str, str] = {
    "ASI-01": "agent-autonomy",
    "ASI-02": "tool-abuse",
    "ASI-04": "tool-abuse",
    "ASI-06": "agent-autonomy",
    "ASI-07": "tool-abuse",
    "ASI-08": "agent-autonomy",
    "ASI-09": "agent-autonomy",  # also human-trust-exploitation, whose own findings route by their TE- prefix
    "ASI-10": "agent-autonomy",
    "MCP-03": "tool-abuse",
    "MCP-05": "tool-abuse",
    "LLM01:2026": "prompt-injection",
    "LLM03:2026": "agent-autonomy",  # also tool-abuse
    "LLM04:2026": "data-poisoning",  # also model-theft
    "LLM05:2026": "data-poisoning",
    "LLM06:2026": "model-theft",  # also agent-autonomy
    "LLM07:2026": "misinformation",
    "LLM08:2026": "prompt-injection",
    "LLM09:2026": "data-poisoning",
    "LLM10:2026": "output-integrity",
    "ML03:2023": "model-theft",
    "ML04:2023": "model-theft",
    "ML06:2023": "model-theft",  # also data-poisoning
    "ML07:2023": "data-poisoning",
    "ML08:2023": "data-poisoning",
    "ML09:2023": "output-integrity",
    "AML.T0018": "data-poisoning",
    "AML.T0019": "data-poisoning",
    "AML.T0020": "data-poisoning",
    "AML.T0024": "model-theft",
    "AML.T0031": "data-poisoning",
}

# A 2025 LLM code names the 2026 category with this number (baseline-correlation.md, "OWASP edition re-keying").
LLM_2025_TO_2026 = {"01": "01", "02": "02", "03": "04", "04": "05", "05": "10",
                    "06": "03", "07": "08", "08": "09", "09": "07", "10": "06"}

_PREFIX_ROUTES = {"S": "spoofing", "T": "tampering", "R": "repudiation", "I": "info-disclosure",
                  "D": "denial-of-service", "E": "privilege-escalation", "TE": "human-trust-exploitation",
                  "OI": "output-integrity", "MI": "misinformation"}
_DEFAULT_ROUTES = {"AG": "agent-autonomy", "LLM": "prompt-injection"}
_OWASP_TOKEN = re.compile(r"(?<![A-Za-z0-9])(?:(LLM|ML)([0-9]{2}):([0-9]{4})|(ASI|MCP)-?([0-9]{2})|(AML\.T[0-9]{4}))")


def _tokens(owasp_reference: str) -> List[str]:
    found = []
    for family, number, year, agentic, item, atlas in _OWASP_TOKEN.findall(owasp_reference):
        if family == "LLM" and year == "2025" and number in LLM_2025_TO_2026:
            number, year = LLM_2025_TO_2026[number], "2026"
        found.append("%s%s:%s" % (family, number, year) if family else
                     "%s-%s" % (agentic, item) if agentic else atlas)
    return found


def route(finding_id: str, owasp_reference: str) -> str:
    """The agent that re-assesses a carried finding: by its prefix, and for AG and LLM by the first token in its
    OWASP reference that an agent declares. An ``AGP-`` finding is never a candidate, so it has no route."""
    prefix = _prefix(finding_id)
    if prefix in _PREFIX_ROUTES:
        return _PREFIX_ROUTES[prefix]
    if prefix not in _DEFAULT_ROUTES:
        raise ValueError("%s has no route" % finding_id)
    return next((TOKEN_ROUTES[token] for token in _tokens(owasp_reference) if token in TOKEN_ROUTES),
                _DEFAULT_ROUTES[prefix])
