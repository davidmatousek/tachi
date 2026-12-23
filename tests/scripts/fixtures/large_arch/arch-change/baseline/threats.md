---
schema_version: "1.4"
date: "2026-12-01"
input_format: "mermaid"
classification: "confidential"
run_id: "2026-12-01T09-00-00"
baseline:
  source: null
  date: null
  finding_count: null
  run_id: null
coverage_gate:
  status: "pass"
  gaps: []
---

# Threat Model Report

## 1. System Overview

### Components

| Component | Type | MAESTRO Layer | Description |
|-----------|------|---------------|-------------|
| Dispatch Clerk | External Entity | L7 — Agent Ecosystem | books deliveries through a web form. |
| Intake API | Process | L4 — Deployment Infrastructure | accepts booking requests over HTTPS. |
| Partner Gateway | Process | L4 — Deployment Infrastructure | exchanges booking updates with carriers. |
| Planning Agent | Process | L3 — Agent Framework | plans delivery routes from an agent memory of past runs. |
| Routing Agent | Process | L3 — Agent Framework | assigns each planned route to a depot. |
| Rule Catalog | Data Store | L2 — Data Operations | holds the delivery rules. |
| Report Builder | Process | L5 — Evaluation and Observability | compiles the daily delivery report. |
| Chart Renderer | Process | L5 — Evaluation and Observability | draws the charts of the daily report. |
| Ledger Store | Data Store | L2 — Data Operations | keeps the delivery ledger. |
| Search Index | Data Store | L2 — Data Operations | answers lookups over past deliveries. |
| Tile Store | Data Store | L2 — Data Operations | holds the map tiles. |
| Map Service | Process | L4 — Deployment Infrastructure | looks up distances between depots. |
| Cache Proxy | Data Store | L2 — Data Operations | caches recent distance lookups. |
| Queue Worker | Process | L4 — Deployment Infrastructure | runs the queued background jobs. |
| Status Board | Process | L5 — Evaluation and Observability | shows the state of each delivery. |
| Notice Sender | Process | L4 — Deployment Infrastructure | sends arrival notices to customers. |
| Legacy Exporter | Process | L4 — Deployment Infrastructure | writes a nightly export file. |

### Data Flows

| Source | Destination | Data | Protocol |
|--------|-------------|------|----------|
| Dispatch Clerk | Intake API | delivery data | HTTPS |
| Intake API | Planning Agent | delivery data | HTTPS |
| Planning Agent | Routing Agent | delivery data | HTTPS |
| Rule Catalog | Planning Agent | delivery data | HTTPS |
| Partner Gateway | Routing Agent | delivery data | HTTPS |
| Ledger Store | Report Builder | delivery data | HTTPS |
| Report Builder | Chart Renderer | delivery data | HTTPS |
| Search Index | Report Builder | delivery data | HTTPS |
| Map Service | Search Index | delivery data | HTTPS |
| Map Service | Cache Proxy | delivery data | HTTPS |
| Queue Worker | Tile Store | delivery data | HTTPS |
| Queue Worker | Status Board | delivery data | HTTPS |
| Status Board | Notice Sender | delivery data | HTTPS |

## 2. Trust Boundaries

### Trust Zones

| Zone | Trust Level | Components |
|------|-------------|------------|
| Public zone | Untrusted | Dispatch Clerk |
| Edge zone | Semi-Trusted | Intake API, Partner Gateway |
| Reasoning zone | Trusted | Planning Agent, Routing Agent, Rule Catalog |
| Reporting zone | Trusted | Report Builder, Chart Renderer |
| Data zone | Trusted | Ledger Store, Search Index, Tile Store, Map Service, Cache Proxy |
| Operations zone | Trusted | Queue Worker, Status Board, Notice Sender, Legacy Exporter |

## 3. STRIDE Tables

### 3.1 Spoofing (S)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| S-1 | NEW | Dispatch Clerk | L7 — Agent Ecosystem | Spoofing threat to Dispatch Clerk, recorded as S-1. | MEDIUM | MEDIUM | Medium | Apply the spoofing safeguard for Dispatch Clerk. |
| S-2 | NEW | Intake API | L4 — Deployment Infrastructure | Spoofing threat to Intake API, recorded as S-2. | HIGH | HIGH | Critical | Apply the spoofing safeguard for Intake API. |
| S-3 | NEW | Partner Gateway | L4 — Deployment Infrastructure | Spoofing threat to Partner Gateway, recorded as S-3. | MEDIUM | HIGH | High | Apply the spoofing safeguard for Partner Gateway. |

### 3.2 Tampering (T)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| T-1 | NEW | Intake API | L4 — Deployment Infrastructure | Tampering threat to Intake API, recorded as T-1. | HIGH | MEDIUM | High | Apply the tampering safeguard for Intake API. |
| T-2 | NEW | Rule Catalog | L2 — Data Operations | Tampering threat to Rule Catalog, recorded as T-2. | MEDIUM | HIGH | High | Apply the tampering safeguard for Rule Catalog. |
| T-3 | NEW | Report Builder | L5 — Evaluation and Observability | Tampering threat to Report Builder, recorded as T-3. | LOW | MEDIUM | Low | Apply the tampering safeguard for Report Builder. |
| T-4 | NEW | Cache Proxy | L2 — Data Operations | Tampering threat to Cache Proxy, recorded as T-4. | MEDIUM | MEDIUM | Medium | Apply the tampering safeguard for Cache Proxy. |
| T-5 | NEW | Queue Worker | L4 — Deployment Infrastructure | Tampering threat to Queue Worker, recorded as T-5. | MEDIUM | MEDIUM | Medium | Apply the tampering safeguard for Queue Worker. |
| T-6 | NEW | Notice Sender | L4 — Deployment Infrastructure | Tampering threat to Notice Sender, recorded as T-6. | LOW | HIGH | Medium | Apply the tampering safeguard for Notice Sender. |

### 3.3 Repudiation (R)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| R-1 | NEW | Dispatch Clerk | L7 — Agent Ecosystem | Repudiation threat to Dispatch Clerk, recorded as R-1. | LOW | MEDIUM | Low | Apply the repudiation safeguard for Dispatch Clerk. |
| R-2 | NEW | Status Board | L5 — Evaluation and Observability | Repudiation threat to Status Board, recorded as R-2. | LOW | LOW | Note | Apply the repudiation safeguard for Status Board. |

### 3.4 Information Disclosure (I)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| I-1 | NEW | Partner Gateway | L4 — Deployment Infrastructure | Information Disclosure threat to Partner Gateway, recorded as I-1. | MEDIUM | HIGH | High | Apply the information disclosure safeguard for Partner Gateway. |
| I-2 | NEW | Tile Store | L2 — Data Operations | Information Disclosure threat to Tile Store, recorded as I-2. | LOW | LOW | Note | Apply the information disclosure safeguard for Tile Store. |
| I-3 | NEW | Search Index | L2 — Data Operations | Information Disclosure threat to Search Index, recorded as I-3. | MEDIUM | MEDIUM | Medium | Apply the information disclosure safeguard for Search Index. |
| I-4 | NEW | Ledger Store | L2 — Data Operations | Information Disclosure threat to Ledger Store, recorded as I-4. | MEDIUM | HIGH | High | Apply the information disclosure safeguard for Ledger Store. |
| I-5 | NEW | Chart Renderer | L5 — Evaluation and Observability | Information Disclosure threat to Chart Renderer, recorded as I-5. | LOW | MEDIUM | Low | Apply the information disclosure safeguard for Chart Renderer. |
| I-6 | NEW | Cache Proxy | L2 — Data Operations | Information Disclosure threat to Cache Proxy, recorded as I-6. | LOW | MEDIUM | Low | Apply the information disclosure safeguard for Cache Proxy. |

### 3.5 Denial of Service (D)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| D-1 | NEW | Notice Sender | L4 — Deployment Infrastructure | Denial of Service threat to Notice Sender, recorded as D-1. | MEDIUM | LOW | Low | Apply the denial of service safeguard for Notice Sender. |
| D-2 | NEW | Legacy Exporter | L4 — Deployment Infrastructure | Denial of Service threat to Legacy Exporter, recorded as D-2. | LOW | LOW | Note | Apply the denial of service safeguard for Legacy Exporter. |
| D-3 | NEW | Map Service | L4 — Deployment Infrastructure | Denial of Service threat to Map Service, recorded as D-3. | MEDIUM | MEDIUM | Medium | Apply the denial of service safeguard for Map Service. |
| D-4 | NEW | Search Index | L2 — Data Operations | Denial of Service threat to Search Index, recorded as D-4. | MEDIUM | LOW | Low | Apply the denial of service safeguard for Search Index. |

### 3.6 Elevation of Privilege (E)

| ID | Status | Component | MAESTRO Layer | Threat | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|------------|--------|------------|------------|
| E-1 | NEW | Queue Worker | L4 — Deployment Infrastructure | Elevation of Privilege threat to Queue Worker, recorded as E-1. | LOW | HIGH | Medium | Apply the elevation of privilege safeguard for Queue Worker. |
| E-2 | NEW | Report Builder | L5 — Evaluation and Observability | Elevation of Privilege threat to Report Builder, recorded as E-2. | LOW | HIGH | Medium | Apply the elevation of privilege safeguard for Report Builder. |
| E-3 | NEW | Status Board | L5 — Evaluation and Observability | Elevation of Privilege threat to Status Board, recorded as E-3. | LOW | MEDIUM | Low | Apply the elevation of privilege safeguard for Status Board. |

## 4. AI Threat Tables

### 4.1 Agentic Threats (AG)

| ID | Status | Component | MAESTRO Layer | Threat | OWASP Reference | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|-----------------|------------|--------|------------|------------|
| AG-1 | NEW | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AG-1. | ASI-01 | HIGH | HIGH | Critical | Apply the agentic safeguard for Planning Agent. |
| AG-2 | NEW | Routing Agent | L3 — Agent Framework | Agentic threat to Routing Agent, recorded as AG-2. | ASI-02 | MEDIUM | HIGH | High | Apply the agentic safeguard for Routing Agent. |
| AGP-1 | NEW | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-1. | ASI-07 | MEDIUM | MEDIUM | Medium | Apply the agentic safeguard for Planning Agent. |
| AGP-2 | NEW | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-2. | ASI-06 | MEDIUM | MEDIUM | Medium | Apply the agentic safeguard for Planning Agent. |
| AGP-3 | NEW | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-3. | ASI-08 | MEDIUM | MEDIUM | Medium | Apply the agentic safeguard for Planning Agent. |

### 4.2 LLM Threats (LLM)

| ID | Status | Component | MAESTRO Layer | Threat | OWASP Reference | Likelihood | Impact | Risk Level | Mitigation |
|----|--------|-----------|---------------|--------|-----------------|------------|--------|------------|------------|
| LLM-1 | NEW | Planning Agent | L3 — Agent Framework | LLM threat to Planning Agent, recorded as LLM-1. | LLM01:2025 | HIGH | HIGH | Critical | Apply the llm safeguard for Planning Agent. |

## 7. Recommended Actions

| Finding ID | Status | Category | Pattern | Component | MAESTRO Layer | Threat | Risk Level | Mitigation |
|------------|--------|----------|---------|-----------|---------------|--------|------------|------------|
| S-2 | NEW | Spoofing | — | Intake API | L4 — Deployment Infrastructure | Spoofing threat to Intake API, recorded as S-2. | Critical | Apply the spoofing safeguard for Intake API. |
| AG-1 | NEW | Agentic | — | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AG-1. | Critical | Apply the agentic safeguard for Planning Agent. |
| LLM-1 | NEW | LLM | — | Planning Agent | L3 — Agent Framework | LLM threat to Planning Agent, recorded as LLM-1. | Critical | Apply the llm safeguard for Planning Agent. |
| S-3 | NEW | Spoofing | — | Partner Gateway | L4 — Deployment Infrastructure | Spoofing threat to Partner Gateway, recorded as S-3. | High | Apply the spoofing safeguard for Partner Gateway. |
| T-1 | NEW | Tampering | — | Intake API | L4 — Deployment Infrastructure | Tampering threat to Intake API, recorded as T-1. | High | Apply the tampering safeguard for Intake API. |
| T-2 | NEW | Tampering | — | Rule Catalog | L2 — Data Operations | Tampering threat to Rule Catalog, recorded as T-2. | High | Apply the tampering safeguard for Rule Catalog. |
| I-1 | NEW | Information Disclosure | — | Partner Gateway | L4 — Deployment Infrastructure | Information Disclosure threat to Partner Gateway, recorded as I-1. | High | Apply the information disclosure safeguard for Partner Gateway. |
| I-4 | NEW | Information Disclosure | — | Ledger Store | L2 — Data Operations | Information Disclosure threat to Ledger Store, recorded as I-4. | High | Apply the information disclosure safeguard for Ledger Store. |
| AG-2 | NEW | Agentic | — | Routing Agent | L3 — Agent Framework | Agentic threat to Routing Agent, recorded as AG-2. | High | Apply the agentic safeguard for Routing Agent. |
| S-1 | NEW | Spoofing | — | Dispatch Clerk | L7 — Agent Ecosystem | Spoofing threat to Dispatch Clerk, recorded as S-1. | Medium | Apply the spoofing safeguard for Dispatch Clerk. |
| T-4 | NEW | Tampering | — | Cache Proxy | L2 — Data Operations | Tampering threat to Cache Proxy, recorded as T-4. | Medium | Apply the tampering safeguard for Cache Proxy. |
| T-5 | NEW | Tampering | — | Queue Worker | L4 — Deployment Infrastructure | Tampering threat to Queue Worker, recorded as T-5. | Medium | Apply the tampering safeguard for Queue Worker. |
| T-6 | NEW | Tampering | — | Notice Sender | L4 — Deployment Infrastructure | Tampering threat to Notice Sender, recorded as T-6. | Medium | Apply the tampering safeguard for Notice Sender. |
| I-3 | NEW | Information Disclosure | — | Search Index | L2 — Data Operations | Information Disclosure threat to Search Index, recorded as I-3. | Medium | Apply the information disclosure safeguard for Search Index. |
| D-3 | NEW | Denial of Service | — | Map Service | L4 — Deployment Infrastructure | Denial of Service threat to Map Service, recorded as D-3. | Medium | Apply the denial of service safeguard for Map Service. |
| E-1 | NEW | Elevation of Privilege | — | Queue Worker | L4 — Deployment Infrastructure | Elevation of Privilege threat to Queue Worker, recorded as E-1. | Medium | Apply the elevation of privilege safeguard for Queue Worker. |
| E-2 | NEW | Elevation of Privilege | — | Report Builder | L5 — Evaluation and Observability | Elevation of Privilege threat to Report Builder, recorded as E-2. | Medium | Apply the elevation of privilege safeguard for Report Builder. |
| AGP-1 | NEW | Agentic | agent_collusion | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-1. | Medium | Apply the agentic safeguard for Planning Agent. |
| AGP-2 | NEW | Agentic | temporal_attack | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-2. | Medium | Apply the agentic safeguard for Planning Agent. |
| AGP-3 | NEW | Agentic | emergent_behavior | Planning Agent | L3 — Agent Framework | Agentic threat to Planning Agent, recorded as AGP-3. | Medium | Apply the agentic safeguard for Planning Agent. |
| T-3 | NEW | Tampering | — | Report Builder | L5 — Evaluation and Observability | Tampering threat to Report Builder, recorded as T-3. | Low | Apply the tampering safeguard for Report Builder. |
| R-1 | NEW | Repudiation | — | Dispatch Clerk | L7 — Agent Ecosystem | Repudiation threat to Dispatch Clerk, recorded as R-1. | Low | Apply the repudiation safeguard for Dispatch Clerk. |
| I-5 | NEW | Information Disclosure | — | Chart Renderer | L5 — Evaluation and Observability | Information Disclosure threat to Chart Renderer, recorded as I-5. | Low | Apply the information disclosure safeguard for Chart Renderer. |
| I-6 | NEW | Information Disclosure | — | Cache Proxy | L2 — Data Operations | Information Disclosure threat to Cache Proxy, recorded as I-6. | Low | Apply the information disclosure safeguard for Cache Proxy. |
| D-1 | NEW | Denial of Service | — | Notice Sender | L4 — Deployment Infrastructure | Denial of Service threat to Notice Sender, recorded as D-1. | Low | Apply the denial of service safeguard for Notice Sender. |
| D-4 | NEW | Denial of Service | — | Search Index | L2 — Data Operations | Denial of Service threat to Search Index, recorded as D-4. | Low | Apply the denial of service safeguard for Search Index. |
| E-3 | NEW | Elevation of Privilege | — | Status Board | L5 — Evaluation and Observability | Elevation of Privilege threat to Status Board, recorded as E-3. | Low | Apply the elevation of privilege safeguard for Status Board. |
| R-2 | NEW | Repudiation | — | Status Board | L5 — Evaluation and Observability | Repudiation threat to Status Board, recorded as R-2. | Note | Apply the repudiation safeguard for Status Board. |
| I-2 | NEW | Information Disclosure | — | Tile Store | L2 — Data Operations | Information Disclosure threat to Tile Store, recorded as I-2. | Note | Apply the information disclosure safeguard for Tile Store. |
| D-2 | NEW | Denial of Service | — | Legacy Exporter | L4 — Deployment Infrastructure | Denial of Service threat to Legacy Exporter, recorded as D-2. | Note | Apply the denial of service safeguard for Legacy Exporter. |

## Affected Assets

| Finding ID | Affected Assets |
|------------|-----------------|
| S-1 | [] |
| S-2 | [] |
| S-3 | [] |
| T-1 | [] |
| T-2 | [] |
| T-3 | [] |
| T-4 | [] |
| T-5 | [] |
| T-6 | [] |
| R-1 | [] |
| R-2 | [] |
| I-1 | [] |
| I-2 | [] |
| I-3 | [] |
| I-4 | [] |
| I-5 | [] |
| I-6 | [] |
| D-1 | [] |
| D-2 | [] |
| D-3 | [] |
| D-4 | [] |
| E-1 | [] |
| E-2 | [] |
| E-3 | [] |
| AG-1 | [] |
| AG-2 | [] |
| LLM-1 | [] |
| AGP-1 | [] |
| AGP-2 | [] |
| AGP-3 | [] |
