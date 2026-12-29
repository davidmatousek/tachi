# PRD Index

**Last Updated**: 2026-12-29 (PRD-502 No New Finding Is Filed Under an Old One and PRD-511 Link a NEW Finding That May Repeat a Carried One DELIVERED 2026-12-28, together in v4.48.10 (#514): #512 `fix(502)` → `a910ef60`, 39/39 tasks; #513 `fix(511)` → `80d55d7d`, 38/38 tasks. #475 closes by withdrawal: the similarity step is gone, and #511 takes over its purpose. Known limitation shipped and disclosed: the report's rows shorten the agents' text and can leave out a detail that could change the fix (#515, high priority). Follow-ups #515–#519.)
**Legend**: ✓=APPROVED, ⚠=APPROVED_WITH_CONCERNS, 🔄=CHANGES_REQUESTED, ⛔=BLOCKED, ⚠⚡=OVERRIDDEN


| # | Feature | PM | Architect | Team-Lead | Status | Date |
|---|---------|----|-----------|-----------| -------|------|
| 511 | [Link a NEW Finding That May Repeat a Carried One — repeats follow-up to #502 (patch, `fix(511)`)](511-link-repeated-findings-2026-12-28.md) ([PR #513](https://github.com/davidmatousek/tachi/pull/513)) · [spec](../../../specs/511-link-repeated-findings/spec.md) · [feasibility](../../../specs/511-link-repeated-findings/feasibility-check.md) | ⚠ | ⚠ | ⚠ | Delivered | 2026-12-28 |
| 502 | [No New Finding Is Filed Under an Old One — baseline matching, folds in #475 (patch, `fix(502)`)](502-baseline-match-by-code-2026-12-27.md) ([PR #512](https://github.com/davidmatousek/tachi/pull/512)) · [spec](../../../specs/502-baseline-match-by-code/spec.md) · [feasibility](../../../specs/502-baseline-match-by-code/feasibility-check.md) · [reproduction](../../../specs/502-baseline-match-by-code/test-results/reproduction.md) | ⚠ | ⚠ | ⚠ | Delivered | 2026-12-28 |
| 488 | [Scoring and Delta Rules — #397 N9, N10, N11, N13's bound, N17(b)/(c), and #414 (patch, `fix(488)`, two PRs)](488-scoring-delta-rules-2026-12-21.md) ([PR #489](https://github.com/davidmatousek/tachi/pull/489), [PR #500](https://github.com/davidmatousek/tachi/pull/500)) · [spec](../../../specs/488-scoring-delta-rules/spec.md) · [feasibility](../../../specs/488-scoring-delta-rules/feasibility-check.md) | ⚠ | ⚠ | ⚠ | Delivered | 2026-12-26 |
| 374 | [Large-Architecture Pipeline Resilience — K4–K8 + #397 N4, N12, N14, N15, N16 (patch, `fix(374)`)](374-large-architecture-pipeline-resilience-2026-11-21.md) ([PR #423](https://github.com/davidmatousek/tachi/pull/423), [PR #425](https://github.com/davidmatousek/tachi/pull/425)) · [spec](../../../specs/374-large-architecture-pipeline-resilience/spec.md) · [feasibility](../../../specs/374-large-architecture-pipeline-resilience/feasibility-check.md) | ⚠ | ⚠ | ⚠ | Delivered | 2026-12-21 |
| 391 | [Isolated and Auditable Operation — egress disclosure, agent permission matrix, run provenance (CVP mapping; P1)](391-isolated-auditable-operation-2026-11-16.md) ([PR #392](https://github.com/davidmatousek/tachi/pull/392)) · [spec](../../../specs/391-isolated-auditable-operation/spec.md) · [feasibility](../../../specs/391-isolated-auditable-operation/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered (Part A) | 2026-11-21 |
| 373 | [Adopter Install + Output Fidelity Fixes — K1–K3, K9–K15 bundle (patch, `fix(373)`)](373-adopter-install-output-fidelity-2026-09-27.md) ([PR #375](https://github.com/davidmatousek/tachi/pull/375)) · [spec](../../../specs/373-adopter-install-output-fidelity/spec.md) · [feasibility](../../../specs/373-adopter-install-output-fidelity/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-10-10 |
| 362 | [Remap OWASP LLM Top 10 Coverage to the 2026 Edition (BLP-07 candidate, P1)](362-remap-owasp-llm-top10-2026-2026-08-05.md) ([PR #363](https://github.com/davidmatousek/tachi/pull/363)) · [spec](../../../specs/362-remap-owasp-llm-top10-2026/spec.md) · [feasibility](../../../specs/362-remap-owasp-llm-top10-2026/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-08-12 |
| 295 | [F-292 Post-Merge Verification Runs — T017 + T026 (BLP-06 Wave 3, P2)](295-f292-verification-runs-2026-07-02.md) ([PR #353](https://github.com/davidmatousek/tachi/pull/353)) · [spec](../../../specs/295-f292-verification-runs/spec.md) · [feasibility](../../../specs/295-f292-verification-runs/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-07-04 |
| 217 | [Detect-Images Duplicate Cleanup — Opt-In Mislabeled-Image Removal (BLP-06 Wave 3, P2)](217-detect-images-duplicate-cleanup-2026-07-01.md) ([PR #351](https://github.com/davidmatousek/tachi/pull/351)) · [spec](../../../specs/217-detect-images-duplicate-cleanup/spec.md) · [feasibility](../../../specs/217-detect-images-duplicate-cleanup/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-07-02 |
| 281 | [F-2 CI & Governance Hardening Tail — F-4/F-5 follow-ups bundle (BLP-06 Wave 2, P1)](281-ci-governance-hardening-tail-2026-06-30.md) ([PR #347](https://github.com/davidmatousek/tachi/pull/347)) · [feasibility](../../../specs/281-ci-governance-hardening-tail/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-07-01 |
| 329 | [CI-hardening-tail lead: ORDERED_FRAMEWORKS Catalog-Drift CI Guard (BLP-06 Wave 2, P1)](329-ordered-frameworks-ci-guard-2026-06-30.md) ([PR #344](https://github.com/davidmatousek/tachi/pull/344)) · [spec](../../../specs/329-ordered-frameworks-ci-guard/spec.md) · [feasibility](../../../specs/329-ordered-frameworks-ci-guard/feasibility-check.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-30 |
| 338 | [F-2 Restore F-248/F-256 Substitution Hardening (BLP-06 Wave 2, P0)](338-restore-substitution-hardening-2026-06-29.md) ([PR #340](https://github.com/davidmatousek/tachi/pull/340)) · [spec](../../../specs/338-restore-substitution-hardening/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-30 |
| 333 | [F-1 Citation-URL Remediation — Close the Link-Rot the Monitor Opened (BLP-06 Wave 1, P0)](333-citation-url-remediation-2026-06-29.md) ([Issue #333](https://github.com/davidmatousek/tachi/issues/333)) | ✓ | ⚠ | ⚠ | Approved | 2026-06-29 |
| 183 | [F-A1 follow-on: Citation-URL Link-Rot Monitoring — Scheduled CI Check (BLP-05 Wave 3, last open item — **closes BLP-05 6/6**)](183-citation-url-link-rot-monitoring-2026-06-14.md) ([PR #330](https://github.com/davidmatousek/tachi/pull/330)) · [spec](../../../specs/183-citation-url-link-rot-monitoring/spec.md) | ✓ | ✓ | ⚠ | Delivered | 2026-06-15 |
| 185 | [F-A1.2 CWE Catalog Expansion — T029 Drift-Edge Restoration (BLP-05 Wave 2)](185-cwe-catalog-expansion-2026-06-11.md) ([PR #328](https://github.com/davidmatousek/tachi/pull/328)) · [spec](../../../specs/185-cwe-catalog-expansion/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-12 |
| 184 | [F-A1.1 follow-on: NIST AI 600-1 GAI Risk Taxonomy — Surface C Transcription (BLP-05 Wave 2)](184-nist-ai-600-1-surface-c-transcription-2026-06-10.md) ([PR #324](https://github.com/davidmatousek/tachi/pull/324)) · [spec](../../../specs/184-nist-ai-600-1-surface-c-transcription/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-11 |
| 182 | [F-A1 follow-on: Crosswalk `related` + `superseded` Edge Expansion (BLP-05 Wave 3)](182-crosswalk-related-superseded-edges-2026-06-07.md) ([PR #323](https://github.com/davidmatousek/tachi/pull/323)) · [spec](../../../specs/182-crosswalk-related-superseded-edges/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-07 |
| 186 | [F-A1.3 MITRE ATT&CK + ATLAS Catalog Expansion (BLP-05 Wave 2)](186-mitre-catalog-expansion-2026-06-07.md) ([PR #321](https://github.com/davidmatousek/tachi/pull/321)) · [spec](../../../specs/186-mitre-catalog-expansion/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-07 |
| 311 | [F-1 MAESTRO Matrix Model B: Clean vs n/a (BLP-05 Wave 1)](311-maestro-matrix-model-b-clean-vs-na-2026-06-03.md) ([PR #318](https://github.com/davidmatousek/tachi/pull/318)) · [spec](../../../specs/311-maestro-matrix-model-b-clean-vs-na/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-04 |
| 315 | [F-315 MAESTRO Output Completeness (Round 2): Infographic + CI Durability (US-1 carved → #311)](315-maestro-output-completeness-round-2-2026-06-02.md) ([PR #316](https://github.com/davidmatousek/tachi/pull/316)) · [spec](../../../specs/315-maestro-output-completeness-round-2/spec.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-06-03 |
| 098 | [F-4 MAESTRO 7-Layer Output Polish (BLP-04 Wave 4 — closes BLP-04 4/4)](098-maestro-7-layer-output-polish-2026-06-01.md) ([PR #310](https://github.com/davidmatousek/tachi/pull/310)) · [spec](../../../specs/098-maestro-7-layer/spec.md) | ✓ | ✓ | ⚠ | Delivered | 2026-06-02 |
| 305 | [F-3 Adoption Signal Capture (BLP-04 Wave 3)](305-adoption-signal-capture-2026-06-01.md) ([PR #306](https://github.com/davidmatousek/tachi/pull/306)) | ⚠ | ⚠ | ⚠ | Delivered (MVP; post-merge tail pending) | 2026-06-01 |
| 302 | [F-2 (F-260b) Asset-Tag Output Wiring (BLP-04 Wave 2)](302-asset-tag-output-wiring-2026-05-30.md) ([PR #303](https://github.com/davidmatousek/tachi/pull/303)) | ⚠ | ⚠ | ⚠ | Delivered | 2026-06-01 |
| 296 | [F-1 50/50 OWASP Coverage Distribution Launch (BLP-04 Wave 1)](296-50-50-owasp-coverage-distribution-launch-2026-05-28.md) ([Issue #296](https://github.com/davidmatousek/tachi/issues/296)) | ⚠ | ⚠ | ⚠ | Approved | 2026-05-28 |
| 292 | [F-292 Output-Integrity Cross-Sink Refinement (community-feedback, follow-on to F-1)](292-output-integrity-cross-sink-refinement-2026-05-14.md) ([PR #293](https://github.com/davidmatousek/tachi/pull/293)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-14 |
| 282 | [F-5 Pre-commit Secret-Scanning Defaults (BLP-02 Wave 4+ — closes BLP-02 5/5)](282-pre-commit-secret-scanning-defaults-2026-05-09.md) ([PR #283](https://github.com/davidmatousek/tachi/pull/283)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-10 |
| 277 | [F-4 Claude Permissions Baseline (BLP-02 Wave 4)](277-claude-permissions-baseline-2026-05-08.md) ([PR #278](https://github.com/davidmatousek/tachi/pull/278)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-09 |
| 272 | [F-3 SECURITY.md and Private Disclosure Channel (BLP-02 Wave 3)](272-security-md-disclosure-2026-05-08.md) ([PR #273](https://github.com/davidmatousek/tachi/pull/273)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-08 |
| 256 | [F-2 Source-Pattern Hardening (BLP-02 Wave 2)](256-source-pattern-hardening-2026-05-04.md) ([PR #257](https://github.com/davidmatousek/tachi/pull/257)) | ✓ | ✓ | ⚠ | Delivered | 2026-05-05 |
| 250 | [Adversarial Unit Extraction Hot-Fix (BLP-02 follow-up)](250-adversarial-unit-extraction-hotfix-2026-05-04.md) ([PR #253](https://github.com/davidmatousek/tachi/pull/253)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-04 |
| 248 | [F-1 Substitution Surface Hardening (BLP-02 Wave 1)](248-substitution-surface-hardening-2026-05-03.md) ([PR #249](https://github.com/davidmatousek/tachi/pull/249)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-04 |
| 241 | [F-8 + F-A3 Web/API Coverage Attestation + Populator Wiring [Tier 3]](241-web-api-coverage-attestation-2026-04-29.md) ([PR #242](https://github.com/davidmatousek/tachi/pull/242)) | ✓ | ⚠ | ⚠ | Delivered | 2026-05-01 |
| 237 | [F-7 Mobile Top 10 Coverage Bundle [Tier 2]](237-mobile-top-10-coverage-bundle-2026-04-28.md) ([PR #238](https://github.com/davidmatousek/tachi/pull/238)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-29 |
| 232 | [F-6 ML Top 10 Coverage Bundle [Tier 2]](232-ml-top-10-coverage-bundle-2026-04-27.md) ([PR #235](https://github.com/davidmatousek/tachi/pull/235)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-28 |
| 229 | [F-5 LLM10 Unbounded Consumption Verification](229-llm10-unbounded-consumption-verification-2026-04-27.md) ([PR #230](https://github.com/davidmatousek/tachi/pull/230)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-27 |
| 224 | [F-4 ASI09 Human-Agent Trust Exploitation](224-trust-exploitation-threat-agent-2026-04-26.md) ([PR #225](https://github.com/davidmatousek/tachi/pull/225)) | ✓ | ✓ | ⚠ | Delivered | 2026-04-27 |
| 219 | [F-3 ASI07 Insecure Inter-Agent Communication](219-asi07-tool-abuse-enrichment-2026-04-25.md) ([PR #220](https://github.com/davidmatousek/tachi/pull/220)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-26 |
| 212 | [Improve Executive-Architecture Infographic](212-improve-executive-architecture-infographic-2026-04-24.md) ([PR #213](https://github.com/davidmatousek/tachi/pull/213)) | ⚠ | ⚠ | ⚠ | Delivered | 2026-04-25 |
| 206 | [F-2 Misinformation Threat Agent (LLM09)](206-misinformation-threat-agent-2026-04-23.md) ([PR #207](https://github.com/davidmatousek/tachi/pull/207)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-24 |
| 201 | [F-1 Output Integrity Threat Agent (LLM05)](201-output-integrity-threat-agent-2026-04-18.md) ([PR #202](https://github.com/davidmatousek/tachi/pull/202)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-19 |
| 194 | [F-B Coverage Attestation Report Section](194-coverage-attestation-report-section-2026-04-18.md) ([PR #195](https://github.com/davidmatousek/tachi/pull/195)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-18 |
| 189 | [F-A2 Source Attribution Schema Extension](189-source-attribution-schema-extension-2026-04-17.md) ([PR #190](https://github.com/davidmatousek/tachi/pull/190)) | ⚠ | ✓ | ⚠ | Delivered | 2026-04-17 |
| 180 | [F-A1 Taxonomy Crosswalk Collection](180-taxonomy-crosswalk-collection-2026-04-17.md) ([PR #181](https://github.com/davidmatousek/tachi/pull/181)) | ⚠ | ⚠ | ⚠ | Delivered | 2026-04-17 |
| 145 | [MAESTRO Canonical Worked Example: Multi-Agent Reference Architecture](145-maestro-canonical-worked-example-2026-04-16.md) ([PR #175](https://github.com/davidmatousek/tachi/pull/175)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-17 |
| 142 | [MAESTRO Phase 3: Agentic Threat Pattern Expansion](142-maestro-agentic-pattern-expansion-2026-04-16.md) ([PR #172](https://github.com/davidmatousek/tachi/pull/172)) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-16 |
| 144 | [MAESTRO Companion: NIST AI RMF Integration Evaluation ADR](144-nist-ai-rmf-evaluation-adr-2026-04-15.md) ([PR #169](https://github.com/davidmatousek/tachi/pull/169)) | ⚠ | ⚠ | ⚠ | Delivered | 2026-04-16 |
| 143 | [MAESTRO Phase 4: OWASP AIVSS Evaluation ADR](143-maestro-aivss-evaluation-adr-2026-04-14.md) | ⚠ | ⚠ | ⚠ | Delivered | 2026-04-15 |
| 129 | [Attack Tree Delta Sub-Agent](129-attack-tree-delta-sub-agent-2026-04-13.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-14 |
| 141 | [MAESTRO Phase 2: Cross-Layer Attack Chains](141-maestro-cross-layer-attack-chains-2026-04-12.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-12 |
| 082 | [Threat Agent Skill References](082-threat-agent-skill-references-2026-04-11.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-11 |
| 130 | [Fix Attack Path Mermaid Rendering](130-fix-attack-path-mermaid-rendering-2026-04-11.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-11 |
| 136 | [MAESTRO Canonical Layer Correctness Fix](136-maestro-canonical-layer-correctness-fix-2026-04-10.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-10 |
| 128 | [Executive Threat Architecture Infographic](128-executive-threat-architecture-2026-04-09.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-10 |
| 120 | [Architecture Lifecycle Command](120-architecture-lifecycle-command-2026-04-09.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-09 |
| 121 | [Rename Tachi Commands to tachi.* Namespace](121-rename-tachi-commands-to-namespace-2026-04-09.md) | ✓ | ⚠ | ⚠ | Delivered | 2026-04-09 |
| 112 | [Attack Path Pages in Security Report PDF](112-attack-path-pages-in-pdf-2026-04-09.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-09 |
| 104 | [Downstream Baseline Propagation](104-downstream-baseline-propagation-2026-04-08.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-08 |
| 091 | [MAESTRO Infographic Templates and PDF Report Section](091-maestro-infographic-templates-and-pdf-report-section-2026-04-08.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-08 |
| 084 | [MAESTRO Layer Mapping](084-maestro-layer-mapping-2026-04-07.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-08 |
| 086 | [Automated Release Tagging via GitHub Actions](086-automated-release-tagging-via-github-actions-2026-04-06.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-06 |
| 066 | [Install Script and Version Tagging](066-install-script-and-version-tagging-2026-04-06.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-06 |
| 078 | [Agent Context Optimization](078-agent-context-optimization-2026-04-01.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-02 |
| 074 | [Baseline-Aware Pipeline](074-baseline-aware-pipeline-2026-03-31.md) | ✓ | ✓ | ✓ | Delivered | 2026-04-01 |
| 075 | [Tachi Agent Best Practices](075-tachi-agent-best-practices-2026-03-31.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-31 |
| 071 | [Deterministic Infographic Extraction](071-deterministic-infographic-extraction-2026-03-30.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-30 |
| 067 | [Deterministic Report Data Extraction](067-deterministic-report-data-extraction-2026-03-30.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-30 |
| 060 | [Professional PDF Security Report Branding](060-professional-pdf-security-report-branding-2026-03-29.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-29 |
| 054 | [Security Assessment PDF Booklet](054-security-assessment-pdf-booklet-2026-03-28.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 053 | [Risk Reduction Funnel](053-risk-reduction-funnel-2026-03-28.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 048 | [Infographic Tiered Detection & Residual Risk](048-infographic-tiered-detection-residual-risk-2026-03-28.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 045 | [Instruction Manual](045-instruction-manual-2026-03-28.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 039 | [Standalone /tachi.infographic Command](039-standalone-infographic-command-2026-03-28.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 036 | [Compensating Controls](036-compensating-controls-2026-03-27.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-28 |
| 035 | [Quantitative Risk Scoring](035-quantitative-risk-scoring-2026-03-27.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-27 |
| 029 | [Agent Refactoring: Right-Size](029-agent-refactoring-right-size-2026-03-25.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-25 |
| 024 | [Example Threat Models](024-example-threat-models-2026-03-23.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-23 |
| 021 | [Platform Adapters](021-platform-adapters-2026-03-23.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-23 |
| 018 | [Threat Infographic Agent](018-threat-infographic-agent-2026-03-23.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-23 |
| 015 | [Threat Report Agent & Attack Trees](015-threat-report-agent-attack-trees-2026-03-23.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-23 |
| 012 | [SARIF Output Generation](012-sarif-output-generation-2026-03-22.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-22 |
| 010 | [Deduplication & Risk Rating](010-deduplication-risk-rating-2026-03-22.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-22 |
| 007 | [AI Threat Agents](007-ai-threat-agents-2026-03-22.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-22 |
| 005 | [STRIDE Threat Agents](005-stride-threat-agents-2026-03-21.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-22 |
| 003 | [Orchestrator Agent](003-orchestrator-agent-2026-03-21.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-21 |
| 001 | [Project Skeleton & Interface Contract](001-project-skeleton-interface-contract-2026-03-21.md) | ✓ | ✓ | ✓ | Delivered | 2026-03-21 |
| 000 | [Example Feature](000-example-feature.md) | — | — | — | Template | — |
