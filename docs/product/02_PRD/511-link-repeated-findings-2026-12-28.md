---
prd:
  number: 511
  topic: link-repeated-findings
  created: 2026-12-28
  status: Delivered
  delivered: 2026-12-28
  pr: 513
  merge_commit: 80d55d7d
  release: 4.48.10        # patch, shared with #502; release PR #514, published
  type: feature
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "Scope and user value hold. Concerns: the calendar (the spike's go/no-go must land by the end of 2026-12-29) and a real chance that the spike misses its measure, which M-5 covers. M-1 to M-6 wait for the maintainer; W1 doesn't start until all six are confirmed."
  architect_signoff:
    agent: architect
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "0 critical, 0 high, 5 medium (AR-1 to AR-5), 9 low, one design decision (AR-0), all folded into v1.1. Linking runs after the join in the main session, so nothing reaches the orchestrator's context (#469). SARIF gets one may-repeat property, fingerprints unchanged. No objection to fix(511) in the joint patch. Full review: .aod/results/architect-511-prd.md"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-28
    status: APPROVED_WITH_CONCERNS
    notes: "Planning 2.1 eng-days (floor 1.25, ceiling 3.7); the ceiling passes M-5's 3-day limit, so TW-PROJ checks the projection after every wave. 2027-01-03 is reachable only if the spike's go/no-go lands by the end of 2026-12-29. TL-1 (build on #502's tip, merge #502 without --delete-branch) and TL-2 (3 CI runs, at most 4) folded in. Full check: specs/511-link-repeated-findings/feasibility-check.md"
source:
  idea_id: 511
  story_id: null
---

# PRD-511 — Link a NEW Finding That May Repeat a Carried One

**Status**: Delivered 2026-12-28 in one `fix(511):` patch PR, [#513](https://github.com/davidmatousek/tachi/pull/513), squash-merged as `80d55d7d` and released with #502 as v4.48.10 (release PR [#514](https://github.com/davidmatousek/tachi/pull/514)). #511 is closed; 38/38 tasks. Claims are those of the [v4.48.10 release notes](https://github.com/davidmatousek/tachi/releases/tag/v4.48.10). Measured on one example architecture, by AI readers: on the 253 held-out findings, no link was judged wrong and 1 or 2 of 137 repeats got no link; in the live run, 1 of 73 links was wrong. Shipped as known limitations, and disclosed: a link can point at a partial overlap (35 of 73 in the live run); the report's rows shorten the agents' text, and 76 of that run's 120 new rows left out a detail that could change the fix (#515, high priority). Follow-ups #515–#519. Retrospective: `specs/511-link-repeated-findings/delivery.md`.

Reviewed (v1.1, 2026-12-28). The Architect and the Team-Lead each approved v1.0 with concerns, which v1.1 folds in. Lead issue: [#511](https://github.com/davidmatousek/tachi/issues/511). Origin: PRD-502's NG-2, M-3 and OQ-6. **The maintainer confirmed M-1 to M-6 as recommended on 2026-12-28.** One `fix(511):` PR.

> This branch is based on #502's frozen tip, `446802a4`. The evidence is in #502's [`reproduction.md`](../../../specs/502-baseline-match-by-code/test-results/reproduction.md), `live-R1.md`, `live-R2.md`, `rulings.md` and `release-notes.md`. The reviews are the [architect's](../../../.aod/results/architect-511-prd.md) (AR-0 to AR-14) and the [feasibility check](../../../specs/511-link-repeated-findings/feasibility-check.md) (TL-1 to TL-12).

**The rule, from #511:** a link is shown to the reader. It never removes a finding, and never changes a status or a rating.

## 1. Problem

A security lead re-runs tachi against a baseline and reads the NEW findings to see what to deal with. #502 stops tachi from dropping a new finding in favour of an old one. So every finding that an agent returns is now listed, and many of them say again, in other words, what a carried finding already says. Nothing tells the reader which ones.

### Terms

| Term | Meaning |
|---|---|
| Baseline, carried finding | An earlier run's report, and an open finding copied forward from it under its old ID (`UNCHANGED` or `UPDATED`) |
| NEW | A finding of this run that isn't carried. It may repeat a carried one (PRD-502 FR-8) |
| Repeat | A NEW finding that states the same threat as a carried one, judged by a reader |
| Partial overlap | A NEW finding that shares a carried one's threat and adds an attack path, a weakness or a component |
| Link | "may repeat `<ID>`", shown for a NEW finding. A pointer for the reader, not a verdict |
| Category table | One of the eight finding tables of `threats.md`. A table can hold several ID prefixes: the Agentic table holds `AG`, `AGP` and `TE`, and the LLM table holds `LLM`, `OI` and `MI` |
| Group | The NEW and carried findings of one component in one category table |

### Evidence

Live runs of #502's release candidate on `examples/agentic-app`, architecture unchanged:

| Run | Baseline | Open findings | NEW | Carried | Code-scanning results | After correlation |
|---|---|---|---|---|---|---|
| Shipped sample | none | 86 | | | | |
| R1 | the shipped sample | 216 | 130 | 86 | 216 | 101 |
| R2 | R1's report | 342 | 126 | 216 | 342 | 155 |

- **Each baseline run adds about 125 NEW findings.** On three v4.48.9 runs, at least 54 of 130, 42 of 124 and 83 of 123 repeated a carried finding, by one reader's judgment.
- **Each NEW finding costs the reader.** It opens its own code-scanning alert, has no owner, gets a new due date and is scored. A reader has to compare it with the carried findings by hand.
- **Correlation doesn't help.** In every run it made one group for each component. The totals after correlation are raw minus members plus 6, so they are no measure of repeats (#502 rulings, item 7). A link has to be finer than a correlation group.
- **Text similarity can't find repeats.** The best score of 644 findings was 0.56, against a threshold of 0.80. Repeats scored a median of 0.36 and new threats 0.33. PRD-502 withdrew that step (M-2).
- **Repeats build up.** R2's 126 NEW sit beside 216 carried findings, and some of those were R1's repeats.

### The judged data

#502's reproduction judged 367 findings from runs B1, B2 and C, blind, against carried findings in the same group, on threat text only. Under #502 every one of them is NEW. They are the measurement set (§5, M-4).

| Set | B1 | B2 | C | All | What the reader judged |
|---|---|---|---|---|---|
| Kept as NEW | 106 | 40 | 56 | **202** | Against all carried findings of its group: SAME 93, PARTIAL 58, NEW 51, each SAME or PARTIAL with one named carried finding |
| Filed under a carried ID | 24 | 74 | 67 | **165** | Against that one carried finding only: SAME 86, PARTIAL 47, DIFFERENT 32 |
| **Judged** | **130 of 130** | **114 of 124** | **123 of 123** | **367** | |

B2's other 10 were merged, and were judged only against their targets. A group holds 0 to 12 carried findings (median 1 in B1, 2 in B2 and 6 in C). Each run has one reader, so the verdicts carry that reader's judgment. B2 is thin as a development set: its kept set holds 1 SAME, 18 PARTIAL and 21 NEW (TL-3).

## 2. Solution

After `threats.md` is joined, the main session (not the orchestrator) sends groups of findings, read from disk, to a Read-only agent. For each NEW finding the agent proposes at most one link to a carried finding that it may repeat. Code checks every link, and drops one that breaks a rule. A single step writes the links into Section 8 of `threats.md`, and the threat report and `threats.sarif` read them from there. The Delta Summary splits the NEW count into findings with a link, without one, and not checked. Nothing else changes: no row, ID, status, rating, alert or count other than that split.

### Points for the maintainer

| ID | Recommended | What users see | Alternative |
|---|---|---|---|
| M-1 | **Release type: ship #511 as `fix(511):` in the joint patch with #502** (v4.48.10). #511 isn't a capability of its own. It makes #502's fix readable, because #502 itself lengthens the list. Everything it adds is additive (FR-12). The repo has a precedent: F-488 PR 2 shipped a whole new agent pass as a fix in v4.48.9. The release notes say what's new (version B). This is no precedent for other features: the next one waits for #364. The squash subject must be `fix(511):`, because a single-commit PR squashes under its commit subject. The Architect has no objection | One patch, version B notes, links from the first release that lists repeats | (a) **Do #364 first and cut one minor** holding #502, #511 and #364: honest SemVer, but #364 is large and unestimated (47 files, a local-only PDF baseline regeneration, 4 hand-refreshed baselines) and moves PDF bytes. This can't be done within M-5's limits, so choosing it releases #502 alone first (TL-8). (b) **Release #502 alone now** (version A notes), #511 later in a minor after #364: the loss ends sooner, and users get repeats without links meanwhile. This is PRD-502 M-3(a), which the maintainer declined on 2026-12-28 |
| M-2 | **Where a link appears:** a `### Possible Repeats` table in `threats.md` Section 8, a split line under the Finding Lifecycle table, the same two in the threat report, and a `may-repeat` property on each linked NEW result in `threats.sarif`. No new column in the finding tables | The finding tables read exactly as without links. The links sit in one place, beside the NEW count | (a) A column in every finding table: seen while reading, but it changes the table shape that `baseline-index`, the joiner, the check and the PDF parse, and lingers on the next run's carried rows. (b) Text in the row: changes the finding text that #502 promises to keep. (c) No SARIF property: less to amend, nothing for tools that read the SARIF |
| M-3 | **Who proposes, and what a link claims:** after the join, in the main session, a Read-only agent reads whole groups from disk (AR-0, #469). One label, "may repeat", for a repeat or a partial overlap. At most one target, an open carried finding in the same group. No NEW-to-NEW link | "S-21 may repeat S-10", with a line that says to read both | (a) Several targets: more repeats found, more to read and harder to measure. (b) Two labels, "repeats" and "overlaps": the agent would have to separate SAME from PARTIAL, a boundary that the readers drew differently across runs. Measure first. (c) NEW-to-NEW links: no judged data, and #502 M-4 forbids merging them |
| M-4 | **Measurement: targets set here (SC-1 to SC-3), before any measurement. A spike runs first as a go/no-go** (§5). It develops the agent's text on B2 only, scoring each try against the named targets alone, then freezes it. The frozen text is scored 3 times on all 367. A target is met when the median scoring run meets it on B1 and C, which are held out. Every run is published, with Wilson 95% intervals. A linked PARTIAL counts as a right link and an unlinked PARTIAL isn't a miss, and both rates are also published with PARTIAL counted each way. A second blind reader reads a sample of the disagreements between agent and label, published beside the headline (OQ-5) | The release notes give the misses and the wrong links (version B's placeholders) | Measure only at the end of the build: saves the spike's day, risks building something that misses its measure. Score once, or with no held-out run: a pass or a miss could be luck, or tuned |
| M-5 | **The hold stays while the projection is within 3 eng-days and #511 can be ready by 2027-01-03.** The planning estimate is 2.1 eng-days. M-5 fires at once on a no-go from the spike (TW-GO), on a projection above 3.0 at the end of any wave (TW-PROJ), or if #511 isn't ready on 2027-01-03. Then the maintainer rules, and by default #502 merges and releases alone with version A notes, and #511 follows as its own release. **Ready** means: the spike met SC-1 to SC-3. The shipped text's score meets them too. SC-4 to SC-6 pass. SC-7 has run and its links have been read. CI is green on the stacked tip. Release notes version B carry the figures. The merges and the release follow "ready" and aren't part of it (TL-5). The maintainer's 2027-01-03 governs over #502's TW-HOLD date of 2027-01-04, and #502's `rulings.md` records that when this PRD is approved (TL-9) | Either both in one release, or #502 first with no links | Hold #502 until #511 is ready, whatever the date: users wait longer for the loss fix |
| M-6 | **Non-goals as §6 lists them**, chiefly: no merging, no dismissing, no change to #502's NEW or its checks, no text similarity | | Widen to cross-category links or cleaning up past repeats: no judged data for either, and both push past 3 eng-days |

## 3. User Stories

**US-1 (P1). I see which NEW findings may repeat a carried one.** When I read a baseline run, I want each likely repeat pointed at its carried finding, so that I can triage it beside that finding.

- Given a NEW finding that the agent judges may repeat carried `S-10` in its group, when the run completes, then Section 8 of `threats.md` lists "`S-21` may repeat `S-10`", and the threat report does too.
- Given a NEW finding with no likely repeat in its group, when the run completes, then it has no link and counts among the NEW findings with no link.
- Given a run with a baseline, when I open the Delta Summary, then a line says how many NEW findings have a link, how many have none and how many weren't checked, and they add up to the NEW count.

**US-2 (P1). A link changes nothing else.** When a link is wrong, I want to lose nothing by it, so that I can trust the rest of the report.

- Given the same run with its links block and without it, when every reader of `threats.md` runs on both (SC-4), then their outputs are identical, apart from the block itself, the report's copy and the `may-repeat` property. Every row, ID, status, rating, count, fingerprint and alert is the same.

**US-3 (P2). I know how far to trust a link.** When I upgrade, I want the release notes to give the measured misses and wrong links, and the report to say that a link is a suggestion and which findings weren't checked.

- Given Section 8's table, when I read it, then a line says that a linked finding stays a finding of its own, and that it may add an attack path, a weakness or a component, so read both.

**US-4 (P2). A run never fails because of links.** Given a link stage that fails or proposes an invalid link, when the run ends, then `threats.md` is complete, no invalid link is shown, the split line says that links weren't proposed when none were, and the run's warnings or notes say why.

## 4. Functional Requirements

### The links

- **FR-1.** A link goes from a NEW finding of this run that an agent returned (not `AGP-`) to one open carried finding (`UNCHANGED` or `UPDATED`, `AGP-` included) on the same component and in the same category table. A NEW finding has at most one link. The link reads "may repeat `<ID>`". Runs without a baseline have no links.
- **FR-2.** The link stage runs after the join, in the main session, as a new step between Step 2.7 and Step 2.8 of `/tachi.threat-model`, not in the orchestrator (AR-0, OQ-1). It follows the re-assessment pass's pattern:
  - it reads this run's own rows from the final `threats.md`, not `baseline-index`, which leaves some carried rows out (PRD-502 NG-3);
  - it batches whole groups, never splitting one: about 40 NEW findings and a fixed text budget a batch, at most 16 batches in one wave, and one retry wave for a batch with no valid return. Groups past the cap are counted as not checked (FR-6);
  - the agent sees each row's ID and threat cell only, grouped by component and category table, with no ratings (AR-2);
  - the agent is a new typed agent with Read only: no Write, no Bash. Its reply is a fenced block of ID pairs under closed keys, which the command writes verbatim to the run's `links/` directory, and its final message is a fixed `DONE <batch>` line (AR-9, AR-10);
  - no finding text enters the orchestrator's or the main session's context.
- **FR-3.** One function holds the link rules, and the link check, `check-threat-model.py` (which only warns) and `generate-threats-sarif.py` (which ignores a failing row) all call it. A link is valid when its source is a NEW row of this run and not `AGP-`, its target is an open carried ID, both are in the same category table and on the same component (compared case-folded), the source has no other link, every ID matches the canonical pattern, and the return file passes ADR-050 D3's character and path guards. An invalid link is dropped and counted by rule, with no repair round.
- **FR-4.** A link stage never fails a run, never runs the fail step and never changes a finding. If it fails as a whole, the split line says "links were not proposed" (or `threats.md` is left byte-identical if even that fails), and the run gets the warning `links:not-proposed`, so its status may become success-with-warnings. Dropped links are a note, `links:dropped`, which doesn't change the run's status. Both codes join the closed lists that `close` and `fail` load, as events, not as stage count keys (AR-6, AR-13).

### Where they appear

- **FR-5.** `threats.md` Section 8 gains a `### Possible Repeats` block after the lifecycle notes and before `### Baseline Reference`: NEW ID, may repeat, component, category, in numeric ID order. It appears only on a baseline run with at least one link. A line above it says: "A link is a suggestion. The NEW finding stays a finding of its own, with its own alert. It may add an attack path, a weakness or a component, so read both." The component and category cells come from the reference set by code, escaped, never from the agent. The block stays outside the joiner's section list, as the Affected Assets block does.
- **FR-6.** Under the Finding Lifecycle table, a line splits the NEW count: "Of the {n} NEW findings, {x} may repeat a carried finding, {y} have no link, and {z} weren't checked." The last clause appears only when {z} is above zero. {z} counts the findings of batches that failed after their retry and of groups past the cap. `AGP-` findings and findings with no carried finding in their group count in {y}, and so do the sources of dropped links. With no NEW finding there is no line. On a total failure the line reads "links were not proposed". The table's rows and counts don't change.
- **FR-7.** The threat report's delta section carries the same split line and table, rendered from the final `threats.md`.
- **FR-8.** In `threats.sarif`, each linked NEW result gains the property `may-repeat`, holding the carried ID as Section 7 writes it, after `baseline-run-id` and before the `correlation-*` keys. Its fingerprints, rule, level, `baselineState`, message, locations, membership and the order of results don't change, and carried results don't change. `may-repeat` joins the closed list of property keys. No SARIF-native relation is used: `correlationGuid` would claim that the two are the same, which NG-1 forbids (AR-14).
- **FR-9.** A link isn't carried forward. When this run's report is the next run's baseline, the links are ignored, and a baseline with or without them loads the same.

### What never changes

- **FR-10.** A link changes no finding row, ID, status, likelihood, impact, risk level, risk score, attack tree, correlation group, Section 6 or 7 table, count other than FR-6's split, SARIF fingerprint or result, code-scanning alert, PDF, infographic or exit status other than FR-4's warning. At run time, the step that writes the block moves the file into place only when removing the block gives back the exact pre-link bytes, and the block equals its rendering from the checked links. SC-4 pins it in a test.

### Users and records

- **FR-11.** The release notes publish version B of point 4 with the measured figures (§5): judged findings, missed repeats and wrong links, all from the published measurement. ADR-050's Known limitations entry "repeats aren't detected" becomes "repeats are linked, not removed". PRD-502's FR-8 definition of NEW stays as it is.
- **FR-12.** Everything added is additive: no field, column, section or property is removed or renamed. `threats.md` stays at schema 1.4 (1.5 is #396's), and `threat-report.md` is unchanged. Four new JSON schemas, `tachi.links-*/1`, register under ADR-050 D15. ADR-050 is amended in place (D4, D6, D7/D8, D12, D15 and Known limitations), and ADR-018 gets a note. No new ADR.
- **FR-13.** The measurement is recorded in `specs/511-link-repeated-findings/test-results/`: the hashes of the agent file, the fixed dispatch prompt and the input schema; the judged files' hashes, with B1's and C's taken before tuning starts; every scoring run with each link and its verdict; and the Claude Code version, model and effort.

## 5. Success Metrics

Targets are set here, before any measurement.

**How a link is scored.** A link is right when its target is the carried finding that the reader named for a SAME or PARTIAL verdict, or another target that a blind reading judges SAME or PARTIAL. It is wrong when it comes from a finding judged NEW, points at a target judged DIFFERENT, or points at a target that a blind reading judges different.

**The spike's method** (AR-1, AR-2, AR-12, TL-3):
- It rebuilds the groups as the shipped stage will: all NEW findings of one component and category table together, kept and filed, with the carried rows taken from each baseline's own rows, the 9 that `baseline-index` leaves out included.
- It dispatches the real typed agent file at the live runs' effort, with the input and return schemas defined before it starts.
- It tunes on B2 only, scoring each try against the named targets only. B1's and C's files are hashed before tuning starts, and the tuning session never reads them, which a search of its transcript checks.
- It freezes the text, then scores it 3 times on all 367. The median run on B1 and C decides each target. Every run is published with Wilson 95% intervals, per run and with PARTIAL counted each way.
- Blind readings of unjudged targets happen once, after the freeze. The reader sees only the two threat texts, with no IDs and no word that a link was proposed, uses #502's reader instructions (prompt hash recorded), and isn't the session that tuned the text.
- If B1 or C misses, the spike has failed. There is no second freeze.

| ID | Metric | Baseline → Target |
|---|---|---|
| SC-1 | Wrong links, as a share of all links proposed | n/a → **at most 10%** (precision at least 90%), on B1 and C held out, also published on all three |
| SC-2 | Missed repeats: findings judged SAME with no right link (137 on B1 and C: 54 and 83; 179 on all three) | Every repeat unlinked today → **at most 30%** (recall at least 70%), on B1 and C held out, also published on all three |
| SC-3 | Wrong links among findings judged not a repeat: 51 judged NEW against their group, and 32 judged DIFFERENT from their filed target only (57 on B1 and C, 83 on all three) | n/a → **at most 10%** (5 of 57 held out). A link from one of the 32 to another target is read blind |
| SC-4 | Every reader of `threats.md`, on one fixture with the links block and without it: `parse_reference_set`, `reference_digest`, `baseline_rows`, `baseline-index`, the joiner's next-run read, `extract-report-data.py`'s data, `extract-infographic-data.py`, `populate-affected-assets.py`, `attack-chains.py check`, `check-threat-model.py` apart from its link events, and the inputs of `/tachi.risk-score` and `/tachi.compensating-controls`. And `threats.sarif` | n/a → identical outputs. SARIF results, fingerprints, rules, levels, messages and order byte-identical, the only difference the `may-repeat` key. A gated test, run offline on the `pr2-runs` fixtures in a scratch clone (#365) |
| SC-5 | Links that break an FR-3 rule | n/a → never shown, each rule pinned by a test. FR-4's failure path and FR-6's three states pinned too |
| SC-6 | Finding text in the orchestrator's or the main session's context for linking | n/a → none. The main session's added tokens, the subagents' tokens and the wall-clock are recorded on the live run |
| SC-7 | A live run of the stacked #502 + #511 tip on R1's input | n/a → the split line and table are shown, every link is read blind, and the wrong-link rate is recorded. Above SC-1's target, it goes to the PM before the merge |

Missing SC-1, SC-2 or SC-3 in the spike, or in the scored measurement of the shipped text, is "missing its measure" (M-5). A change to the agent's text after the freeze scores it again (TW-RESCORE), at most twice (the W2 text and a W4 fix). A third goes to the PM as a scope question (TL-12).

## 6. Scope

**In:** FR-1 to FR-13, the spike, the measurement and the combined live session (L1 to L3, §8).

**Out:**
- **NG-1.** Merging, folding, dismissing, suppressing or re-rating a linked finding, or changing its alert. A link never removes anything.
- **NG-2.** Any change to #502: its definition of NEW, its ID map check, its repair or its note.
- **NG-3.** Text similarity, which PRD-502 withdrew (M-2).
- **NG-4.** NEW-to-NEW links, and links across components or category tables. The judged data has none, so neither could be measured.
- **NG-5.** Cleaning up repeats already carried in past reports, such as R1's repeats in R2's carried set.
- **NG-6.** Links in the PDF report, the infographics, `risk-scores` and compensating controls.
- **NG-7.** Changing correlation groups.
- **NG-8.** A flag to skip the link stage (OQ-3). #469, #503, #364 (unless the maintainer picks M-1(a)), and PRD-502's NG-3 follow-up.

## 7. Constraints

- **Order.** #502's PR is finished and held unmerged (maintainer, 2026-12-28). The spike needs none of #502's code. `/aod.tasks` and its sign-offs wait for the spike's go, so a no-go costs no task breakdown. #511's branch is already based on #502's tip `446802a4`, so every gate, review and live run of #511 tests the two together. If #502 gets one more fix, it is merged into #511 the same way.
- **Branch and merge.** #511's draft PR takes `502-baseline-match-by-code` as its base, so docs-only pushes run no CI, and its body says that its diff includes #502's commits until #502 merges. When both are ready, #511's PR is retargeted to `main` before #502 merges. #502 merges without `--delete-branch`, because that closes PRs stacked on it for good. #511 then takes `origin/main` in, is pushed once, and merges after green CI. One release holds both.
- **CI.** GitHub Actions minutes are short. The four offline gate lists in scratch clones are the primary gate. CI runs at most three times: once at W2, once at W4 only if a shipped file changed, and once after #511 takes `main` in. A fourth run goes to the team-lead first, and a red run with no clear cause goes to the debugger before the next push (TW-CI).
- **Orchestrator context (#469).** The link stage adds nothing to the orchestrator's context.
- **Security.** The agent reads finding text derived from the adopter's architecture file, which may carry a prompt injection (#360). It has Read only, and nothing it writes reaches a file, the SARIF or the console except an ID that passed the canonical pattern. `check-agent-privileges.py`, the permission tables, the declared-paths grammar, `install.sh` and the install-fidelity workflow gain the agent and its `links/` paths. No Write grant is added, so #360's review isn't triggered.
- **Tests.** No pytest in the shared checkout (#365). New tests join the gated list, with at least 80% coverage on new code (Constitution VI).
- **Live runs** set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium`, and count only when `threats.md` was joined. Each records its Claude Code version. L1 to L3 also serve as #502's re-runs of R1, R2 and R4: they are recorded in both features' `test-results/` and charged once, here (TL-7).
- **Judged data.** The reproduction's judged files are read, never edited. The PRD and records give counts and categories only, no finding text.

## 8. Timeline and Milestones

**Planning 2.1 eng-days (floor 1.25, ceiling 3.7),** in attention-days from branch to merge-ready, with idle gaps excluded. One PR, `fix(511):`, stacked on #502's branch. The merges and the release follow "ready" (M-5).

| Wave | Work | Days |
|---|---|---|
| S0 | Spike: rebuild the groups, develop on B2, freeze, score all 367 three times, blind-read unjudged links. Go/no-go | 0.40 |
| Plan | Spec and plan beside the spike. Tasks after the go | 0.25 |
| W0 | Pre-state on the stacked branch, draft PR against #502's branch | 0.05 |
| W1 | Link stage, FR-3 check, renderers, texts, tests | 0.50 |
| W2 | Gates, scoring of the shipped text, reviews, one push | 0.25 |
| W3 | Combined live session (L1: R1's input, SC-6, SC-7; L2: L1 as the baseline, FR-9; L3: no baseline, FR-1) and blind reading | 0.30 |
| W4 | One fix wave and re-run | 0.20 |
| W5 | Release notes version B, merge-ready | 0.15 |

| Date | Milestone |
|---|---|
| 2026-12-28 | Spike starts. M-1 to M-6 go to the maintainer |
| 2026-12-29, end of day | **Go/no-go.** Spec and plan approved |
| 2026-12-30 | Tasks signed off. **W0 and W1 start** |
| 2026-12-31 to 2027-01-01 | W2 and W3, if the maintainer is available |
| 2027-01-02 | W4 and W5, ready |
| 2027-01-03 (Sunday) | Buffer, or the maintainer's re-decision (M-5) |

- **The 3-eng-day test.** The planning figure is within it with 0.9 to spare. The ceiling isn't. TW-PROJ reads spent plus remaining at the end of every wave, and a reading above 3.0 fires M-5 at once, without waiting for 2027-01-03. At `/aod.tasks`, a projection above 2.6 goes to the PM for cuts (TW-0).
- **2027-01-03 is reachable at the planning figure only if the go/no-go lands by the end of 2026-12-29 and W1 starts by 2026-12-30.** It isn't reachable at the ceiling. If the spike passes 0.75 eng-days or has no result by the end of 2026-12-30 (TW-S), or W1 hasn't started by the end of 2026-12-30 (TW-CAL), the maintainer is told at once.
- **Cut order.** First FR-8's SARIF property (about 0.10), then FR-7's copy in the threat report (about 0.05), then `check-threat-model.py`'s re-validation of the links, since the writing step's own check holds FR-10 at run time (AR-11). The cuts buy calendar time. They don't bring a projection above 3 eng-days under it: the levers for that are the spike's iterations and the fix wave. FR-1 to FR-6, FR-10, FR-13, the spike, the held-out scoring, the blind reading of unjudged links, SC-4, SC-5 and L1 are never cut.

The trip-wires are in the [feasibility check](../../../specs/511-link-repeated-findings/feasibility-check.md) §7.

## 9. Risks

| ID | Risk | Mitigation |
|---|---|---|
| RK-1 | A wrong link leads a reader to dismiss a real new threat: #502's loss, done by hand. A hostile architecture file could also steer links on purpose | "may", FR-5's line, SC-1 and SC-3, and a link never removes the finding. These bound what an injected link can do: propose a wrong link within a group, never remove, re-rate or hide a finding |
| RK-2 | A reader dismisses a linked partial overlap and loses what it adds, as #502's 25 findings did | FR-5's line says it may add a path, weakness or component. PARTIAL figures are published |
| RK-3 | The text is tuned on the set that scores it | Developed on B2 only. B1 and C hashed before tuning, unread by the tuning session, and never tuned against after the score |
| RK-4 | The judged data is one reader a run, on one example, within a group. A repeat in another category table or on another component goes unmeasured. The judged filed texts are the agents' own replies, while the shipped stage reads rows that the orchestrator wrote | Blind readings of unjudged targets, a second reader's sample of disagreements (OQ-5), and SC-7's live run, which reads the orchestrator's rows. Cross-table links are out (NG-4) |
| RK-5 | The link agent is an LLM: the same text gives different links from run to run, and the held-out denominators are small (137 and 57) | Three scoring runs, the median decides, Wilson intervals published |
| RK-6 | Many dispatches add time and cost on a large system | At most 16 batches in one wave plus one retry. SC-6 records it. A large-architecture run is out of scope unless SC-6 shows context growing (TW-CTX) |
| RK-7 | `baseline-index` leaves out carried rows (9 of 86 in the shipped sample), so links can't point at them | FR-2 reads this run's own rows. The spike includes the 9 |
| RK-8 | The calendar: about 2.1 attention-days in six days with two holidays, and one slipped day uses up the buffer | The spike decides early. TW-S, TW-CAL and TW-PROJ tell the maintainer at once. M-5's fallback releases #502 alone |
| RK-9 | A `fix` that adds output stretches SemVer (M-1) | FR-12 keeps it additive, and the release notes say what's new |
| RK-10 | Readers expect a link to cut alerts or counts | FR-5's line and the release notes say that each finding keeps its alert. Repeats still grow each run (PRD-502 RK-5) |

## 10. Rulings

| ID | Question | Ruling |
|---|---|---|
| OQ-1 | Where does the link stage run? | **After the join, in the main session**, between Steps 2.7 and 2.8, not in the orchestrator and not as a part the joiner merges. The report and the SARIF read the block from `threats.md` (Architect, AR-0) |
| OQ-2 | The SARIF property | **`may-repeat`**, holding the carried ID, on linked NEW results only, in the closed key list. No SARIF-native relation (Architect, AR-14) |
| OQ-3 | A flag to skip the link stage? | **No.** The stage skips itself without a baseline and when no group has both a NEW and a carried finding, and its cost is bounded. Revisit only if SC-6 shows a large cost (Architect) |
| OQ-4 | May a link point at a carried finding that was itself linked in its own run, or at an `AGP-` finding? | **Yes to both.** Links aren't carried forward, and no chain is drawn (Architect, AR-7) |
| OQ-5 | A second blind reader for the labels? | **Yes, a sample:** before the spike, the PM fixes a sample of up to 20 disagreements between agent and label for a second blind reader. Its result is published beside the headline, tells whether a miss is the linker's or the labels', and doesn't replace the headline or move the targets (PM, TL-4) |
| OQ-6 | How are the spike's tries on B2 scored? | **Against the named targets only.** The blind reading runs once, after the freeze. The spec records this before the spike starts (PM, TL-3) |

No question remains open. The maintainer confirmed M-1 to M-6 as recommended on 2026-12-28.

## 11. Definition of Done

- The spike met SC-1 to SC-3, or the maintainer ruled on the miss (M-5).
- #511 is ready, as M-5 defines it. SC-1 to SC-7 are met or recorded, and the new tests are in the gated list.
- L1 to L3 ran on the stacked tip, and their records are in both features' `test-results/`.
- The ADR amendments are accepted, and the release notes' version B carries the measured figures.
- #502 and #511 merge back to back in §7's order and share one release, unless the maintainer decides otherwise (M-5).

## 12. References

- Issues: #511, #502, #475, #469, #364, #365, #360, #396, #503.
- PRD-502 (M-2, M-3, NG-2, NG-3, OQ-6, RK-5), [`reproduction.md`](../../../specs/502-baseline-match-by-code/test-results/reproduction.md), [`rulings.md`](../../../specs/502-baseline-match-by-code/test-results/rulings.md).
- [ADR-018](../../architecture/02_ADRs/ADR-018-baseline-aware-pipeline-correlation.md), [ADR-050](../../architecture/02_ADRs/ADR-050-large-architecture-output-authority.md) (D3, D4, D6, D7, D8, D12, D15).
- [Feasibility check](../../../specs/511-link-repeated-findings/feasibility-check.md), [architect review](../../../.aod/results/architect-511-prd.md).

## 13. Version History

| Version | Date | Change |
|---|---|---|
| v1.0 | 2026-12-28 | First draft |
| v1.1 | 2026-12-28 | Folds in the Architect's and Team-Lead's reviews. The stage runs after the join in the main session, with a Read-only agent and batches of whole groups (OQ-1 to OQ-4 closed). Groups follow the category table. The spike scores the frozen text three times, the median on held-out B1 and C decides, with Wilson intervals and a fixed blind-reading protocol. The split line counts findings that weren't checked. SC-4 covers every reader of `threats.md`. #511 is stacked on #502, with a merge order and a CI budget of three runs. The timeline is the Team-Lead's estimate, with waves, dates, TW-PROJ and a definition of "ready". The PM rules OQ-5 and OQ-6 |
