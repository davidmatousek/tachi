---
prd:
  number: 488
  topic: scoring-delta-rules
  created: 2026-12-21
  status: Delivered
  approved: 2026-12-21   # v1.3; all three Triad roles APPROVED_WITH_CONCERNS
  delivered: 2026-12-26
  pr: [489, 500]          # PR 1 Scoring, PR 2 Detection
  merge_commit: [dd9b0df4, b9769ec5]
  release: [4.48.8, 4.48.9]   # patch; release PRs #499 and #501, both published
  type: feature
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Three rounds (v1.0 and v1.2 CHANGES_REQUESTED, v1.3 confirmed). All 32 findings resolved or carried to the spec. Rulings: carried scores are corrected once and flagged (FR-5), and ADR-050's SV-2b is amended for layers, patterns and Section 4b. The maintainer confirmed M-1 to M-4 on 2026-12-21, after this sign-off. Open: a missed outside flow on the first run after the upgrade is for the spec to settle."
  architect_signoff:
    agent: architect
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Three rounds (v1.0 and v1.2 CHANGES_REQUESTED, v1.3 confirmed). 4 inaccuracies in v1.0, 2 in v1.2, 0 in the parts of v1.3 read. FR-5 is sound. Open, for the plan: after a real edit to the architecture file, a different reading of a component the edit didn't touch can still move its carried score, with a flag."
  techlead_signoff:
    agent: team-lead
    date: 2026-12-21
    status: APPROVED_WITH_CONCERNS
    notes: "Reviewed at v1.1; its 10 concerns (1 HIGH, 7 MEDIUM, 2 LOW) are folded into v1.2. Feasible with modifications, no veto. Planning 6.5 / floor 4.0 / ceiling 11.5 eng-days, branch to merge. Two PRs, Scoring first; FR-12 to FR-16 are built last and can become a third. The estimate wasn't re-run for v1.3."
source:
  idea_id: 488        # equals prd.number (GitHub Issue #488)
  story_id: null
bundle:
  lead: 488
  members: [N9, N10, N11, N13-bound, N17b, N17c, 414]
  folded_from: [397, 414]
  coordinate: [424, 477, 475, 469, 364, 365]
  release: "two patch releases: PR 1 (FR-1 to FR-9), then PR 2 (FR-10 to FR-20), titles fix(488); #364 blocks the next minor release"
---

# PRD-488 — Scoring and Delta Rules

**Status**: Delivered 2026-12-26 in two `fix(488):` patch PRs. PR 1 [#489](https://github.com/davidmatousek/tachi/pull/489) (Scoring) squash-merged as `dd9b0df4` and released as v4.48.8; PR 2 [#500](https://github.com/davidmatousek/tachi/pull/500) (Detection) squash-merged as `b9769ec5` and released as v4.48.9 (release PR [#501](https://github.com/davidmatousek/tachi/pull/501)). #488 is closed; 99/99 tasks; #397's N9, N10 and N11 shipped in PR 2. Claims are those of the release notes (`specs/488-scoring-delta-rules/release-notes-pr1.md`, `release-notes-pr2.md`). Shipped as known limitations, not claimed: SC-4(b), a reworded line can still make findings UPDATED (#504); a new finding can be folded into a carried ID on a baseline run (#502); the wave watch may not arm, so no wave deadline is claimed live (#503). The likelihood rubric's shift toward HIGH is disclosed, measured on one example only; #505 measures it on more inputs. Follow-ups #502–#509; #492 retitled. Retrospective: `specs/488-scoring-delta-rules/delivery.md`.

Approved (v1.3, 2026-12-21). The PM, the Architect and the Team-Lead each approved it with concerns. Lead issue: [#488](https://github.com/davidmatousek/tachi/issues/488).

> **Bundle PRD.** The N-numbers are #397's defect IDs. N12 and N17(a) shipped with #374, and N13's documentation fix shipped with #421. Pointers are to `main` at `83b1cf2d` (v4.48.7). v1.1 folds in the PM and Architect reviews of v1.0, v1.2 the Team-Lead's review and estimate, and v1.3 the second PM and Architect reviews.

## 1. Problem

A developer or security lead uses tachi's severity to decide what to fix first, and its delta labels to see what changed since the last run. #374 made the arithmetic behind both reliable. The rules that feed the arithmetic are still missing, in conflict or ambiguous:

- **Ratings.** No text says what makes a likelihood HIGH, MEDIUM or LOW (N9).
- **Change.** Two files disagree on when a carried finding counts as changed. The step that should re-rate it isn't allowed to see it (N10).
- **Labels.** Two pattern rules match almost any finding, layer keywords match inside unrelated words, and a model applies both by hand (N11).
- **Scores.** A new finding's score can contradict its own CVSS vector (N13). An internet-facing gateway can score as if it were deep inside the network (N17(b), #414). A finding can take the score of a different kind of finding (N17(c)).

The first, second and fourth can move a finding across a severity band when nothing about the system changed. The third changes how findings are grouped, filtered and chained.

### Terms

| Term | Meaning |
|---|---|
| Rating | Likelihood × impact in `threats.md`, giving a risk level (N9, N10) |
| Score, band | The CVSS-based composite in `risk-scores.md` and its severity band (N13, N17, #414) |
| Baseline, carried | An earlier run, and a finding copied forward from it |
| NEW, UPDATED, UNCHANGED | A finding's status against the baseline |
| Category default, bound | The usual CVSS score for a threat category, and the ±1.0 limit around it |
| Primary, peer | The first finding in a correlation group, and the others |
| Reachability | How exposed a component is, from its trust level (0 to 10) |
| Phase 2, typed agent | The step that looks for threats without seeing old findings, and the agent for one threat category |

### Evidence

| Item | What was seen |
|---|---|
| N9 | New findings rated HIGH **likelihood**: 1 of 185 in the run behind #397, against 44 of 202 carried. On #374's synthetic fixture, with typed agents and no rating policy in the briefs: 1 of 105, 2 of 67 and 2 of 80. An earlier build gave 12 of 41 |
| N11 | A v4.48.7 run on `examples/mermaid-agentic-app` tagged 14 of 49 findings `trust_exploitation`. The rule file says no rule should match there. Two runs of that example gave different tags |
| N13 | An unauthenticated tampering vector that scores 9.8 is cut to 8.1. A minor agentic vector that scores 3.5 is raised to 8.9 |
| N17(c) | In one run on `examples/mermaid-agentic-app`, two correlation groups held 33 of 49 findings. All 31 peers were in a different category from their primary. In the shipped examples, 31 of 33 peers are |
| #414 | `examples/ascii-web-api`'s gateway is in a Trusted zone and receives the external user's requests. A re-run of the same input moved 3 findings across a band |

**What isn't known.** The cause of the N9 skew is a hypothesis:
- A baseline run steers agents towards what isn't already covered, so new findings may really be less likely.
- In the run behind #397, an improvised brief may have contributed. The fixture runs had clean briefs.
- The fixture's baseline ratings are generated, so they are no comparison group.

This PRD doesn't treat the skew as proven, and nothing in it pushes ratings up.

## 2. Solution

State each rule once, in the file that its reader already loads. Where a rule is deterministic, move it into shipped code. Where a value stays a model's judgment, define the scale and report anything unusual, and never overwrite it silently.

### Decisions (maintainer, 2026-12-21)

| ID | Decision |
|---|---|
| D-1 | **#414 is in scope**, as the entry-point rule and a documented re-run variance. Identical bands on a re-run aren't promised |
| D-2 | **N13:** the ±1.0 clamp on NEW findings is replaced by a flag |
| D-3 | **N9:** a likelihood rubric, plus a calibration check that warns and never changes a rating |
| D-4 | **N10:** one per-finding rule. The matching typed threat agent re-rates in a separate pass, and Phase 2 stays blind |
| D-5 | **N17(b):** the least-trusted reading wins, and a qualified label isn't fully Trusted |
| D-6 | **N17(c):** a peer takes its primary's assessment only when both are in the same category |
| D-7 | **N11:** pattern rules and layer lookup move into shipped code |

### Which way scores move

- **D-2** moves NEW scores both ways for spoofing, tampering, repudiation, information disclosure and denial of service. For agentic, LLM and privilege-escalation findings it can **only lower** them, because their bounds already reach the CVSS maximum.
- **D-1** can only raise a score. **D-5** usually raises one. It can lower one where the scorer had read a label as less trusted than the rule does.
- **D-6** can move a peer's score either way.
- **D-3, D-4 and D-7** change no scoring rule. A re-rated finding is scored again.

### Points confirmed by the maintainer (2026-12-21)

These follow from the decisions or extend them, and users will notice them. The maintainer confirmed all four on 2026-12-21, so they bind like D-1 to D-7. The alternatives are kept as a record.

| ID | Confirmed | What users will see | Alternative (not chosen) |
|---|---|---|---|
| M-1 | The new rules correct carried scores once, with a flag (FR-5) | On the first run after upgrading, some unchanged findings change score, band and due date, and some can be overdue at once. The reachability fix doesn't reach carried findings scored before v4.48.5; those keep that part and are flagged | Keep every carried score until the finding is UPDATED. No surprise on upgrade, but old and new scores sit side by side, perhaps for good |
| M-2 | A generated `AGP-` finding depends only on the architecture (FR-20) | Multi-agent systems can gain up to three Medium findings and alerts. One can overlap a specific finding that already covers the pattern | Keep today's checks for an existing finding. Fewer overlaps, but the finding can come and go with wording, at about 1.0 to 1.5 more days of effort |
| M-3 | A tool or MCP server isn't an agent in the multi-agent test (FR-17) | A system with one agent and its tool servers gets no pattern labels, unless its description uses a multi-agent keyword, and existing labels disappear. The threat agents still run, and their findings stay | Count them as agents. `mermaid-agentic-app` then gets generated findings, and #488's "no pattern" criterion must change |
| M-4 | A re-assessment can end a finding (FR-14) | A finding that no longer applies becomes RESOLVED, and its Code Scanning alert closes. Each one is listed with its reason | The agent can only flag it, and a person closes it |

One internal rule also changes: ADR-050's SV-2b, which says that code composes no findings table, is amended for layer cells, pattern cells, Section 4b and the Risk by MAESTRO Layer table only (PM scope ruling; D-7 can't be met otherwise).

## 3. User Stories

**US-1 (P1) — Scores that match their reasons.** When I read a new finding's score, I want it to follow from the vector shown beside it, so I can defend it to an engineer who recomputes it.
- *Given* a freshly assessed finding, *when* it is scored, *then* its CVSS score equals its vector's score, before the asset modifier, in a first run and a baseline run alike.
- *Given* that score is more than 1.0 from its category's default, *when* the file is rendered, *then* the finding is flagged and the score isn't changed.

**US-2 (P1) — Each finding gets its own kind of score.** When findings are grouped by component, I want each category judged on its own, so a serious agentic finding doesn't take a minor logging finding's score.
- *Given* a NEW or UPDATED peer in a different category from its primary, *when* the stage is planned, *then* the peer is sent to the scorer.
- *Given* that peer on the next run, *when* it is carried, *then* it isn't flagged for differing from its primary.

**US-3 (P1) — Exposure that follows the data.** When a component takes input straight from outside, I want its reachability to say so, whatever its zone is called.
- *Given* a Trusted component that is the destination of a data flow from an Untrusted source, *when* it is scored, *then* it is scored as Semi-Trusted, and the output says why.
- *Given* the label `Trusted (sandboxed)`, *when* it is resolved, *then* it gives Semi-Trusted.
- *Given* a label that names two levels, *when* it is resolved, *then* the lower trust level wins.
- *Given* `Trusted (no public access)` or `Trusted - not internet-facing`, *when* it is resolved, *then* the negated word doesn't count and it stays Trusted.

**US-4 (P1) — A delta I can trust.** When I re-run tachi, I want UPDATED to mean that this finding changed, so I review only what moved.
- *Given* an architecture file that hasn't changed, *when* the baseline is carried, *then* no finding is re-assessed or UPDATED.
- *Given* a component whose description is only reworded, *when* the baseline is carried, *then* none of its findings becomes UPDATED for that reason.
- *Given* a change that affects a finding's threat, likelihood, impact or mitigation, *when* it is re-assessed, *then* it is UPDATED and carries the new values.
- *Given* a finding that should have been re-assessed and wasn't, *when* the run ends, *then* the run names it. It isn't reported as plain UNCHANGED.
- *Given* any baseline run, *when* Phase 2 discovery runs, *then* no brief holds a carried finding's text, ID or rating.

**US-5 (P1) — A likelihood I can explain.** When two agents rate similar threats, I want them to use the same scale.
- *Given* any of the 14 threat agents, *when* it rates a finding, *then* it uses the one rubric in the shared severity file.
- *Given* a baseline run, *when* it finishes, *then* it reports new and carried likelihood counts, warns if they differ by more than the threshold, and changes no rating.

**US-6 (P2) — Labels that mean something.** When I filter by pattern or layer, I want the label to follow from the finding and component shown beside it.
- *Given* the same component inventory, findings and baseline, *when* the code runs twice, *then* patterns and layers are identical.
- *Given* `examples/mermaid-agentic-app`, *when* patterns are assigned, *then* every finding gets `none`.
- *Given* names such as "Object Storage", "Confirmation Dialog", "Login Service" or "Catalog", *when* layers are assigned, *then* none matches by accident. "Audit Logger", "OAuth Provider" and "Authentication Service" keep their layers.

## 4. Functional Requirements

### Scoring

**N13 — the bound becomes a flag**
- **FR-1.** The renderer doesn't clamp a score. Every freshly assessed finding (first run, NEW or UPDATED) is flagged when its score, before the asset modifier, is more than 1.0 from its category's default. The flag means "look at this". It isn't an error, and it doesn't make a run finish with warnings.
- **FR-2.** The flag is common: 67 of 171 findings (39%) in the shipped score files would carry it. So the summary counts it on its own line, apart from corrections and other integrity flags.

**N17(c) — peers**
- **FR-3.** A NEW or UPDATED peer takes its primary's assessment only when both are in the same scoring category and the primary was itself assessed in this run. Every other NEW or UPDATED peer goes to the scorer.
- **FR-4.** The divergence check applies only to a peer in its primary's category. The group stays visible, and text that calls a group "the same underlying issue" is corrected. Two limits are documented: same-category peers still share a score though their threats may differ, and the report's roadmap still lists peers under their primary.

**Carried findings after the upgrade** *(v1.1)*
- **FR-5.** The new rules correct a carried (UNCHANGED) finding's score **once**. The finding stays UNCHANGED, and the flag says that tachi's rule changed. Each change is flagged with its own cause and keeps the original scoring date. The column is chosen for each input, not for the file's version.

  | Rule | Where the baseline stores the input | Where it doesn't |
  |---|---|---|
  | Bound removed (FR-1) | Recompute from the stored vector, in the legacy form too, and stop storing the bound | No vector: keep the score and today's `unverifiable` flag |
  | Trust label and entry point (FR-6, FR-7) | When the baseline was written before this rule, recompute from this run's trust level and the stored counts, and store the level used | Keep the reachability, and flag that the rule wasn't applied |
  | Cross-category peer that took its primary's score in an earlier release (FR-3) | Keep the borrowed values and flag them, because new ones need a model's judgment. The first two rows still apply | The same, where the copy can be identified |

  Later runs carry the stored trust level. It is recomputed only when the architecture file changed and so did that component's trust level or flows, and then the flag's cause says so. A different reading of an unchanged file never moves a carried score. A peer that was scored on its own is never flagged as borrowed.

  The release notes say how to have a kept finding scored again, and what that costs. The `unchecked` flags that v4.48.5 gave compound trust labels and cross-category bounds are retired or redefined, and the notes say which.

**N17(b) and #414 — trust and reachability**
- **FR-6.** One resolver turns a trust label into a level, and the scorer's reference states the same rule. Keywords match whole words or listed stems, a negated keyword doesn't count, and the least-trusted reading wins. A closed qualifier list (at least sandboxed, isolated and restricted) turns Trusted into Semi-Trusted. For a label outside the three canonical values, the output shows the label and the level chosen.
- **FR-7.** The renderer scores a Trusted component as Semi-Trusted when it is the destination of a Section 1 data flow whose source is Untrusted. Replies from an outside service count. It computes this from `threats.md`, reading columns by name. An External Entity with no zone counts as Untrusted. The zone's name never changes.
- **FR-8.** The reason for a raise is written beside the score, and the scorer's reference explains the rule, so its barrier counts and rationale agree. Missing or unmatched flow data raises nothing and gives one run-level warning.
- **FR-9.** Variance is measured on public or synthetic inputs: at least three fresh scorings of one committed `threats.md`, and at least three baseline-aware scorings of one fixture's NEW findings. The largest difference and the band changes are published with the run count, model and version, as the observed range and not a guarantee. The text says that it covers scoring, not the threat model's own variation, which also decides FR-7's raise.

FR-7 is narrow. On the 11 shipped threat models (10 architectures) it raises 0 to 2 components each:

| Example | Raised |
|---|---|
| ascii-web-api | API Gateway |
| mermaid-agentic-app | LLM Agent Orchestrator, MCP Tool Server |
| agentic-app (both copies) | Guardrails Service |
| maestro-reference | EHR Ingestion Queue |
| microservices, free-text-microservice | Payment Service |
| consumer-agent-app | WellnessCompanionChatbot |
| predictive-ml-app | Prediction API, Interaction Audit Log |
| web-app, mobile-banking-app | none |

### Detection

**N9 — likelihood**
- **FR-10.** `severity-bands-shared.md` gains a rubric that defines each level by attacker access, preconditions and known techniques, with a tie-break. All 14 threat agents already read that file. Their inline factor lists become pointers to it, `schemas/finding.yaml` agrees, and a test checks that no agent states its own scale.
- **FR-11.** After the join, `check-threat-model.py` reports likelihood counts for NEW and carried findings on every baseline run. It warns when both groups hold at least 30 findings and their HIGH shares differ by at least 15 percentage points, in either direction. The plan confirms those numbers on the recorded runs. The message says that the difference may be legitimate, that older ratings may predate the rubric, and what to do. It never edits a rating or blocks a run. Generated `AGP-` findings aren't counted. The plan decides whether this warning alone changes the run's status; the PM prefers that it doesn't.

**N10 — the delta rule**
- **FR-12.** One rule, stated in `baseline-correlation.md` and pointed to elsewhere: a finding is UPDATED only when a change affects its threat, likelihood, impact or mitigation. A change of layer, pattern or OWASP token alone doesn't count. The rule covers a renamed component, which today is always UPDATED.
- **FR-13.** Code picks the candidates for re-assessment. If the architecture file matches the baseline's, there are none. Otherwise a component has changed when its type, its trust level or its flow neighbours differ, or when its name is in a changed line of the file. When a changed line names no known component, one warning quotes the line numbers, so the reader can check. A model's description alone never makes a candidate, because a model rewrites descriptions on every run. When the baseline has no copy of the architecture file, the type, trust level and flow neighbours decide, and one warning says that text changes weren't checked.
- **FR-14.** A separate pass, after Phase 2 and before the merge, gives each candidate to a typed agent by a fixed routing table. One STRIDE category has one agent; the AG and LLM categories have several, so the table names one for each case. Generated `AGP-` findings are never candidates. The agent returns "unchanged", "no longer applies", or the changed fields with a reason. "No longer applies" makes the finding RESOLVED, with the reason and the change that caused it (M-4). It adds no findings.
- **FR-15.** The pass has its own input and verdict files and never writes among Phase 2's briefs and records. It has a fixed cap on agents and candidates, highest risk first. A candidate left out by the cap or a failure is named and counted in a warning, and never fails the run. Every rating that the pass lowers and every finding that it resolves is listed by ID, with the old and new values. The orchestrator writes the verdicts to one file, and a shipped script validates it. The joiner builds each UPDATED row from the baseline and the verdict. The pass has a time limit, and an agent that passes it counts as a failure.
- **FR-16.** On the large fixture at default effort, a live run stays under the 800k-token criterion that ADR-050 uses. The maximum-effort limit (#469) is unchanged, and the pass isn't claimed there. The risk scorer then scores UPDATED findings, as today.

**N11 — patterns and layers**
- **FR-17.** R-02 and R-04 each gain a finding-level condition, as R-01 did, and the other rules are checked for the same flaw. A tool or MCP server doesn't count as an agent in the multi-agent test. The example table in the rule file is corrected, and the test fixture that carries the example's name matches the example.
- **FR-18.** A component's **name** decides its layer. Its type and description are used only when the name matches nothing. Keywords use a word list with stems, not raw substrings. One tie-break covers a name that matches several layers, with a table of expected labels: "LLM Agent Orchestrator" is L3, Agent Framework, not L1 as today.
- **FR-19.** Shipped code assigns layers after Phase 1 and patterns when `threats.md` is joined, because finding text isn't on disk before then. The orchestrator authors no layer cell, pattern cell or Section 4b row. Carried findings take the code's layer. The rules live in one module, the tests import it, and it can't drift from the reference text unnoticed. This includes the components table and the Risk by MAESTRO Layer table, which the joiner fills and counts. There is one stored source for a component's layer, and every reader uses it.
- **FR-20.** Whether an `AGP-` finding is added depends only on the architecture, and on whether the baseline already carries one for that pattern. IDs continue above the baseline's high-water mark. A carried `AGP-` finding keeps its pattern and isn't duplicated.

### All items
- **FR-21.** New flags use the existing kinds, join the closed vocabulary, and don't collide with another flag on the same field. `risk-scores.md` stays at schema 1.1.
- **FR-22.** New readers use the shared strict loaders and size caps. No input text is used as a pattern, and output is escaped by the shared code. Carried text given to an agent is marked as data.
- **FR-23.** Every place that states a changed rule is swept, with a drift test: skills, schemas, templates, the hand-kept adapter copy, the architecture documents and the fixture generator's own scoring.
- **FR-24.** Every changed golden is attributed to a decision. Shipped examples are re-scored in #364's loop, after this bundle, so they are regenerated once. At delivery, the affected examples and expected changes are posted to #364.
- **FR-25.** The release notes are binding, and each release's notes cover the items it ships. Together they cover:
  1. which numbers move and which way, by rule and category (section 2);
  2. carried findings: what is recomputed, what is kept, and how each is flagged;
  3. that SARIF severities, merge gates, SLAs and review dates can move, that a finding whose band rises can be overdue at once, and that alert identity doesn't change;
  4. that patterns, layers, attack chains and the layer table can change, and `AGP-` findings can appear;
  5. what UPDATED now means, and what a run says about findings it couldn't re-assess;
  6. the rubric and the warning, with no claim that new findings were under-rated;
  7. the observed re-run range;
  8. the cost;
  9. known limits: same-category peers still share a score, the roadmap lists peers under their primary, and labels can differ between runs;
  10. what the other release changes, so an adopter who wants one round of changes can wait for the last one;
  11. what to do: re-run `install.sh`, use the three canonical trust labels, and expect the shipped examples to lag until #364.

## 5. Success Metrics

| ID | Metric | Baseline → Target |
|---|---|---|
| SC-1 | Freshly assessed findings whose CVSS score differs from their vector's, before the modifier | Any NEW finding outside ±1.0 → 0 |
| SC-2 | NEW and UPDATED findings that take a score from another category | 31 of 49 on the measured run → 0. Carried ones that can be identified are flagged and counted |
| SC-3 | `ascii-web-api` gateway reachability, from the renderer on fixed judgments | In the Trusted range (1.0–4.0) → at least 4.0, with a reason. Components with no outside input don't move. One live run is recorded beside it |
| SC-4 | The delta rule on seeded changes | (a) Architecture file unchanged, whatever the run's descriptions say: 0 candidates, by code. (b) A line that names a component is only reworded: its findings are candidates, and the target is 0 UPDATED, recorded from a live run with the candidate count. (c) Every seeded real change that names a component (flow, trust level, type, control added, control removed) makes candidates, by code. One seeded change that names none gives the warning. (d) The agents' verdicts on (c) are recorded from the same live run. The fixture gains a baseline copy of the architecture file as a new variant |
| SC-5 | Pattern and layer output | Same inventory, findings and baseline: byte-identical. Across fresh pipeline runs: the same layer for a component whose name decides it. The rest are counted and published with the pattern variance, not promised |
| SC-6 | Findings on `mermaid-agentic-app` with a pattern other than `none`, on the recorded finding set | 14 or more → 0 |
| SC-7 | Ratings changed by the calibration check | n/a → 0. A seeded skew warns, and a balanced set and a small one don't |
| SC-8 | Observed re-run range (FR-9) | Unknown → published, with the run count |
| SC-9 | Carried findings whose score changes without a flag | 0 → 0, except a rounding-only normalization, which is counted. A second run on the upgraded build, with an unchanged architecture file, moves no carried score |
| SC-10 | Band changes on the fixture, by category, up and down | Unknown → reported, with no target |

No metric measures whether the rubric improves ratings, because there is no ground truth here to measure it against.

## 6. Scope

**In:** FR-1 to FR-25.

**Out:**
- **NG-1.** The rest of #424: P1, P2's indirect paths and band-drop check, P3's recorded-reason criterion, and P4 to P10.
- **NG-2.** The 9.2 modifier ceiling, the composite weights and the severity band thresholds.
- **NG-3.** New correlation rules.
- **NG-4.** Re-scoring the shipped examples (#364) and regenerating PDF baselines (#365).
- **NG-5.** Scripting the near-duplicate check (#475), and the max-effort context limit (#469).
- **NG-6.** Re-rating a whole baseline against the new rubric. A carried **rating** changes only through FR-14. FR-5 changes only computed **scores**.
- **NG-7.** Any claim that the rubric fixes the N9 skew.
- **NG-8.** #397's hygiene items: N1, N2, N6, N7 and N8.

## 7. Constraints

- **Patch release.** PR titles are `fix(488):`. Each item fixes a wrong, conflicting or missing rule behind output that tachi already promises. No command, required input or file is removed, and alert identity doesn't change. v4.48.4 and v4.48.5 moved scores as fixes on the same basis. An adopter who needs stable numbers can stay on v4.48.7.
- **Existing baselines load,** in the renderer's form and in the legacy forms.
- **Install.** New scripts join `INSTALL_MANIFEST.md`, the orchestrator's list of commands it may run and the permissions documents. They run on the standard library with Python 3.9 or later.
- **Reference check lines.** Editing a file in `STAGE_REFERENCES` or `REPORT_REFERENCES` means updating its check line (`test_reference_paths.py`).
- **Decision records.** ADR-018 (bound, delta rule), ADR-020 (layers), ADR-026 (patterns) and ADR-050 (peers, flags, SV-2b) need amendments. ADR-012 and ADR-047 are checked.
- **Order.** The #488 PRs, then #364, then #396, which merges `main` in.
- **Build hygiene.** An edit to an init-baseline target regenerates its mirror in the same commit. One push per wave gate. Each release needs a re-install.
- **Tests.** No pytest in the shared checkout (#365). New modules join the gated list, with at least 80% coverage on new code (Constitution VI).

## 8. Timeline

**Estimate, branch to merge:** 6.5 eng-days (floor 4.0, ceiling 11.5), in the unit that #373, #391 and #374 used: attention-days, with idle gaps excluded. It is not a calendar date. Confidence is medium for Scoring and low to medium for Detection.

| PR | Scope | Merges at (floor / planning / ceiling) |
|---|---|---|
| 1, Scoring | FR-1 to FR-9 | 1.65 / 2.55 / 4.5 |
| 2, Detection | FR-10 to FR-20 | 4.0 / 6.5 / 11.5 |

FR-21 to FR-25 apply to each PR for its own part. Both titles are `fix(488):`, and each PR ships its own patch release. PR 1 says "Refs #488", and the last PR closes it.

**Build order.** PR 1 merges before PR 2's integration starts. In PR 2, FR-10 comes first, then FR-17 to FR-20, then FR-12 to FR-16, with FR-11 beside them. N10 and N11 change the same joiner, part contracts and orchestrator file, so they run in sequence.

**Live runs.** 14 are planned (5 threat-model, 8 risk-score, 1 controls) and 3 are contingent. One fix wave and one re-run after the last live run are included in the estimate.

**If it runs long.** FR-12 to FR-16 are one unit and can move to a third PR, which adds about 0.4 day overall. The trip-wires are in the [feasibility check](../../../specs/488-scoring-delta-rules/feasibility-check.md), section 6.

### Priority order, for deferral

| Order | Item | Priority | What an adopter loses without it |
|---|---|---|---|
| 1 | FR-1 to FR-5 (N13, N17(c)), as one unit | P1 | Scores contradict their vectors, and most grouped findings show another threat's score |
| 2 | FR-6 to FR-9 (N17(b), #414) | P1 | Internet-facing components look deeply internal |
| 3 | FR-12 to FR-16 (N10) | P1 | After an architecture edit, UPDATED is noise or stale ratings go unnoticed |
| 4 | FR-10 (rubric) | P1, before item 3 | Ratings have no shared scale |
| 5 | FR-17 to FR-20 (N11) | P2 | Pattern and layer filters stay noisy. No score is affected |
| 6 | FR-11 (calibration check) | P2 | No notice of a possible skew |

This is the order of value, not the build order (see above). FR-1, FR-3 and FR-5 ship in the same release: with FR-3 alone, a new agentic peer would be clamped up to at least 8.9. FR-12 to FR-16 ship together or not at all, and never before FR-10. FR-5, FR-22 and FR-25 are never cut. Every item is in scope by decision. Moving one to a later PR under #488 is a timing choice. Taking one out of #488 goes to the maintainer and gets its own issue.

## 9. Risks

| ID | Risk | Mitigation |
|---|---|---|
| RK-1 | Scores move for existing adopters in a patch release, on carried findings too | A flag with its cause on each affected finding, and binding release notes (FR-25) |
| RK-2 | Without the clamp, new scores vary more between runs | The flag shows the outliers, and FR-9 measures the variance |
| RK-3 | New agentic, LLM and privilege-escalation scores can only fall under D-2, and #424 P2 already reports agentic Criticals dropping | FR-7 raises direct intake. SC-10 reports band changes, and the notes say why |
| RK-4 | Scoring each category costs more: 49 scorer units instead of 18 on the measured run | #374's batching bounds each call. Record the cost on the fixture and state it |
| RK-5 | A real change is missed, and a stale rating stays UNCHANGED | FR-13's test on changed lines, seeded changes of each kind, and a count of what wasn't assessed |
| RK-6 | The re-assessment pass strains the orchestrator's context | Code picks and caps the candidates, verdicts are short, and FR-16 sets a limit |
| RK-7 | Old finding text persuades an agent to lower a rating or resolve a finding | FR-22 marks it as data, and FR-15 lists every one |
| RK-8 | The rubric makes agents rate everything the same, or higher | Compare one public example before and after. That is descriptive: it can't show cause |
| RK-9 | Later comparisons can't separate the rubric's effect from an earlier cause | Record the pre-change ratings before the rubric lands |
| RK-10 | Corrected patterns and layers change labels, chains and the layer table | Attribute every change, and list the differences for review |
| RK-11 | Overlap with #424 | This bundle covers P2's direct flows and the cross-category part of P3. #424 stays open, with a comment at delivery on what remains |
| RK-12 | The last live runs find defects that offline tests and CI miss | One fix wave and one re-run are in the estimate. At most two attempts per run, then the limit is recorded with a follow-up |

## 10. Rulings on open questions

| ID | Question | Ruling |
|---|---|---|
| OQ-1 | What happens to a carried finding scored under a bound? | FR-5 (M-1): corrected once, with a flag, as #374 already does for other computed values (PM ruling; the Architect withdrew the proposal to keep the score until the finding is UPDATED) |
| OQ-2 | Which facts make a component "changed"? | FR-13 (Architect) |
| OQ-3 | What is the calibration threshold? | FR-11: 30 findings and 15 points (Architect), confirmed in the plan |
| OQ-4 | Is a raised component lifted to the baseline or only the floor? | The Semi-Trusted baseline, 5.5, then the other steps (Architect) |
| OQ-5 | Which layer do carried findings take? | The code's (FR-19). #477's decision is recorded there, and it closes only if its own criteria are met |
| OQ-6 | One PR or two? | Two, Scoring first (Team-Lead): PR 1 is FR-1 to FR-9 and PR 2 is FR-10 to FR-20. Their core production files don't overlap, Scoring needs no orchestrator run, and N10 uses FR-6's resolver. FR-12 to FR-16 are built last and can become a third PR |

## 11. Definition of Done

- SC-1 to SC-10 are met or reported, and the new tests are in the gated list.
- The ADR amendments are accepted, and the release notes meet FR-25.
- Each PR has one live baseline-aware run on its release candidate (Constitution VII): the scorer stage for PR 1, and the threat model followed by the scorer for PR 2.
- N9, N10, N11 and N17 are ticked on #397, #414 is closed, and #364, #424 and #477 have their comments.

## 12. References

- [#488](https://github.com/davidmatousek/tachi/issues/488), [#397](https://github.com/davidmatousek/tachi/issues/397), [#414](https://github.com/davidmatousek/tachi/issues/414), [#424](https://github.com/davidmatousek/tachi/issues/424), [#477](https://github.com/davidmatousek/tachi/issues/477)
- [PRD-374](374-large-architecture-pipeline-resilience-2026-11-21.md), NG2: the boundary this bundle picks up
- [Product vision](../01_Product_Vision/product-vision.md): severity that a developer without deep security expertise can rely on
- [Feasibility check](../../../specs/488-scoring-delta-rules/feasibility-check.md)

## 13. Approval

| Role | Status | Date |
|---|---|---|
| Product Manager | Approved with concerns | 2026-12-21 |
| Architect | Approved with concerns | 2026-12-21 |
| Team-Lead | Approved with concerns | 2026-12-21 |

## 14. Version History

| Version | Date | Changes |
|---|---|---|
| 1.0 | 2026-12-21 | Initial draft from #488 |
| 1.1 | 2026-12-21 | Folds in the PM's 22 findings and the Architect's 28: carried findings (FR-5), trust-label matching (FR-6), the re-assessment pass's contract (FR-13 to FR-16), where layers and patterns are assigned (FR-19), `AGP-` findings (FR-20), binding release notes (FR-25), split order, and four points for the maintainer |
| 1.2 | 2026-12-21 | Folds in the Team-Lead's 10 concerns: the timeline, two PRs, the build order, one stored layer source, baselines without an architecture copy, the verdict path and the maintainer deadlines |
| 1.3 | 2026-12-21 | Folds in the second PM and Architect reviews: carried scores are corrected once and don't follow each run's zones (FR-5, SC-9), SC-4 agrees with FR-13, changes that name no component give a warning, resolved findings are listed, and the maintainer points say what users will see. After approval, the maintainer confirmed M-1 to M-4 as written |
