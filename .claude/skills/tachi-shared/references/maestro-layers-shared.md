---
type: shared-reference
name: maestro-layers-shared
version: 1.1.0
source_schema: schemas/finding.yaml
consumers:
  - orchestrator
  - risk-scorer
  - control-analyzer
  - threat-report
---

# MAESTRO Layers — Shared Reference

Canonical CSA MAESTRO seven-layer taxonomy definitions for agentic AI architectures. This is the single source of truth for layer identifiers, descriptions, keyword mappings, and the classification algorithm. All consuming agents should Read this file rather than maintaining inline definitions.

**Source**: Cloud Security Alliance — MAESTRO (Multi-Agent Environment, Security, Threat, Risk, and Outcome), February 2025.

---

## Classification Algorithm

Code assigns the layers: `scripts/tachi_maestro_rules.py` (`assign_layer`), which `tachi-stage.py layers` runs over the Phase 1 inventory. No agent classifies a component or writes a layer cell. This file states the rules and the word lists that the code applies, word for word, and a test keeps the two the same. Each component receives exactly one layer.

### Rules

1. **Words**: A component's name, DFD type and description are each read as lower-case words, which are runs of the letters `a` to `z` and digits. Any other character separates two words, so `multi-agent` is the two words `multi` and `agent`. A word written in capitals is split where a new word starts: `VectorDB` reads as `vector db`, and `LLMGateway` as `llm gateway`.
2. **Matching**: A keyword matches whole words only, never part of a word: `log` doesn't match `catalog` or `login`. A keyword of several words matches them next to each other and in order. A keyword that ends in `*` is a stem: its last word matches any word that starts with it, so `orchestrator*` matches `orchestrators`.
3. **The name decides first**: Every layer's keywords are looked for in the component's name. When several match, the keyword that ends nearest the end of the name wins. Of two that end at the same word, the longer keyword (more words) wins, and then the lower layer.
4. **Type and description**: These are used only when the name matches nothing. They are read separately, so a keyword doesn't span the two. Here the first layer from L1 to L7 with a match wins.
5. **Default**: A component that matches nothing is `"Unclassified"`, without error.

### Why These Rules

- **The name comes first** because a description often mentions other components. A message queue whose description names the vector store it feeds is still a queue.
- **The last keyword wins** because the last word of a name usually says what the component is: an `LLM Agent Orchestrator` is an orchestrator, and a `Vector DB Dashboard` is a dashboard.
- **In the type and description, L5 comes before L6**, so that detective controls (audit log, monitoring, SIEM, telemetry) classify as observability and not as security. A `security audit log` is L5.

A change to a keyword or a rule changes the labels of existing threat models. Change the module and this file together.

---

## Seven-Layer Taxonomy

| Layer ID | Layer Name | Description | Example Components |
|----------|-----------|-------------|-------------------|
| L1 | Foundation Model | Pre-trained or fine-tuned large language models and their inference engines | GPT-4o, Claude, Gemini, fine-tuned model, inference endpoint |
| L2 | Data Operations | Data pipelines, vector stores, embedding indexes, and training/retrieval data management | Vector DB, RAG pipeline, training dataset, embedding index, knowledge base |
| L3 | Agent Framework | Orchestration layers, planning engines, tool dispatch, and agent execution frameworks | Agent orchestrator, tool server, MCP server, workflow engine, planner |
| L4 | Deployment Infrastructure | Runtime environments, networking, and infrastructure services | API gateway, load balancer, Kubernetes cluster, container runtime, CDN |
| L5 | Evaluation and Observability | Detective controls, logging, monitoring, anomaly detection, forensics, and telemetry collection | Audit logger, SIEM, observability stack, metrics collector, alerting system, forensic log store |
| L6 | Security and Compliance | Authentication, authorization, content filtering, preventive controls, and compliance enforcement | WAF, auth service, secrets manager, guardrail, rate limiter, IAM, RBAC, encryption service |
| L7 | Agent Ecosystem | Multi-agent coordination, delegation, agent-to-agent communication, and human-agent interaction surfaces | Multi-agent supervisor, agent mesh, delegation broker, swarm coordinator, chat UI, admin dashboard, REST API |

---

## Keyword-to-Layer Mapping

The keywords of each layer, matched as the Rules above state.

### L1 — Foundation Model

| Keyword |
|---------|
| `llm*` |
| `language model*` |
| `gpt*` |
| `claude` |
| `gemini` |
| `base model*` |
| `fine-tuned model*` |
| `model weights` |
| `foundation model*` |
| `inference engine*` |

### L2 — Data Operations

| Keyword |
|---------|
| `vector*` |
| `rag` |
| `embedding*` |
| `training data` |
| `data pipeline*` |
| `knowledge base*` |
| `vector db` |
| `vector store*` |
| `fine-tuning` |
| `dataset*` |
| `corpus` |
| `corpora` |
| `index` |
| `indexes` |
| `indexing` |
| `indices` |
| `database*` |
| `cache*` |

### L3 — Agent Framework

| Keyword |
|---------|
| `orchestrator*` |
| `orchestration` |
| `planner*` |
| `executor*` |
| `tool dispatch*` |
| `agent framework*` |
| `tool server*` |
| `mcp server*` |
| `function calling` |
| `chain` |
| `chains` |
| `workflow engine*` |

### L4 — Deployment Infrastructure

| Keyword |
|---------|
| `container*` |
| `runtime*` |
| `api gateway*` |
| `load balancer*` |
| `reverse proxy` |
| `cdn` |
| `dns` |
| `ingress` |
| `kubernetes` |
| `docker` |
| `serverless` |
| `network*` |
| `queue*` |
| `registry` |
| `registries` |

### L5 — Evaluation and Observability

| Keyword |
|---------|
| `audit log*` |
| `log` |
| `logs` |
| `logger*` |
| `logging` |
| `monitor*` |
| `siem` |
| `anomaly detect*` |
| `telemetry` |
| `metrics` |
| `tracing` |
| `forensic*` |
| `alerting` |
| `observability` |

### L6 — Security and Compliance

| Keyword |
|---------|
| `auth` |
| `authn` |
| `authz` |
| `oauth*` |
| `authentic*` |
| `authoriz*` |
| `authoris*` |
| `waf` |
| `firewall*` |
| `secrets manager` |
| `guardrail*` |
| `content filter*` |
| `rate limit*` |
| `encrypt*` |
| `rbac` |
| `iam` |
| `access control*` |
| `security` |

### L7 — Agent Ecosystem

| Keyword |
|---------|
| `multi-agent` |
| `agent-to-agent` |
| `swarm*` |
| `delegation` |
| `coordination` |
| `supervisor*` |
| `sub-agent*` |
| `agent registry` |
| `agent mesh` |
| `chat ui` |
| `dashboard*` |
| `admin console*` |
| `web interface*` |
| `frontend` |
| `front end` |
| `user portal*` |
| `api endpoint*` |
| `rest api*` |
| `graphql` |
| `graph ql` |
| `client*` |
| `user` |
| `users` |

---

## Output Format

### Components Table (`threats.md` Section 1)

The join that writes `threats.md` fills the MAESTRO Layer column from the code's assignment. A cell is the layer ID, an em dash and the layer name, or `Unclassified`:

| Component | Type | MAESTRO Layer | Description |
|-----------|------|---------------|-------------|
| LLM Service | Process | L1 — Foundation Model | GPT-4o inference endpoint |
| Vector DB | Data Store | L2 — Data Operations | RAG vector store for document retrieval |
| Agent Orchestrator | Process | L3 — Agent Framework | Central planning and tool dispatch |

This column is the one stored source of a component's layer. A reader takes it through `tachi_parsers.component_layers`.

### Finding Inheritance

A finding's layer is its component's layer, and a carried finding takes it too. A finding whose component isn't in the table is `"Unclassified"`. A `threats.md` from an earlier version whose Section 1 has no MAESTRO Layer column keeps the layers on its findings' own rows.
