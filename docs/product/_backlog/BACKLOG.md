# Backlog

> Auto-generated from GitHub Issues on 2026-12-27T18:02:12Z.
> Source of truth: GitHub Issues with `stage:*` labels.
> Regenerate: `/aod.status` or `.aod/scripts/bash/backlog-regenerate.sh`

## Discover

| # | Title | ICE | Evidence | Updated |
|---|-------|-----|----------|---------|
| #511 | enhancement(threat-model): mark a NEW finding that may repeat a carried one with a link, and never remove it | — | — | 2026-12-27 |
| #509 | enhancement(threat-model): decide whether model-theft's runaway-cost severity floor should follow the likelihood and impact matrix | — | — | 2026-12-26 |
| #508 | defect(risk-scorer): trust-zone name keywords match inside other words, which can move a reachability score | — | — | 2026-12-26 |
| #507 | defect(threat-model): text written as JSON \u escapes can push a run file over its size cap | — | — | 2026-12-26 |
| #506 | defect(threat-model): a damaged rating or cell in the baseline threats.md can fail the whole run when its finding is carried or resolved | — | — | 2026-12-26 |
| #505 | enhancement(threat-model): measure the likelihood rubric's shift on more inputs | — | — | 2026-12-26 |
| #504 | test(threat-model): give the arch-change fixture a line that is only reworded, and measure SC-4(b) live | — | — | 2026-12-26 |
| #503 | defect(threat-model): the orchestrator's wave watch can be held behind its Agent calls and never run, so no wave deadline is armed | — | — | 2026-12-26 |
| #498 | idea: move the rules the orchestrator computes in its prompt into scripts (risk matrix, coverage gate, matrix arithmetic, dedup), and record the architecture-graph idea | — | — | 2026-12-23 |
| #497 | enhancement: bound the architecture comparison's name matching, which grows with component names times changed lines | — | — | 2026-12-23 |
| #496 | defect(risk-scorer): a trust zone name with an encoded newline can add lines to a finding's Section 3 block | — | — | 2026-12-23 |
| #495 | defect(risk-scorer): a component's move to a zone whose name is over 120 characters breaks the next run's reachability | — | — | 2026-12-23 |
| #494 | defect(risk-scorer): a component's move to another trust zone is never picked up later if the first run misses it | — | — | 2026-12-23 |
| #493 | enhancement: keep one component-name folding function: name_key repeats tachi_parts._folded | — | — | 2026-12-23 |
| #492 | defect(threat-model, risk-scorer): a baseline threats.md with no Section 1 tables prints a warning that names neither the baseline nor the stage | — | — | 2026-12-26 |
| #491 | defect(risk-scorer): a borrowed score can name the wrong primary when the true primary's baseline row is unreadable | — | — | 2026-12-23 |
| #490 | defect(risk-scorer): a comma in a component's name splits it in the trust-zone table, so an outside-input raise can be added or missed | — | — | 2026-12-23 |
| #482 | [POST-MERGE] F-374 PR 2 (Track O): merge-time items | — | — | 2026-12-21 |
| #480 | enhancement: decide whether tachi-stage.py fail should refuse a plan.json that doesn't name itself | — | — | 2026-12-20 |
| #479 | defect(threat-model): threats.md's Section 6 can omit its Total row, because the orchestrator's Phase 4 text never asks for it | — | — | 2026-12-20 |
| #478 | enhancement: the threat-agent specs say to load the finding format at detection start, but load it only when constructing a finding | — | — | 2026-12-20 |
| #477 | enhancement: decide whether the threat model re-derives MAESTRO layers on carried findings, which drift from the baseline's at max effort | — | — | 2026-12-26 |
| #476 | enhancement: make Phase 2's re-dispatch cheaper than one dispatch per component when a threat agent's hand-back fails | — | — | 2026-12-20 |
| #475 | enhancement: script Phase 3a's near-duplicate check, which the orchestrator now skips on large baselines, and record the skip in the Delta Summary line | — | — | 2026-12-20 |
| #474 | enhancement: some report batch inputs are larger than one Read, so report agents write summary sections from part of their input | — | — | 2026-12-20 |
| #473 | defect(threat-model): a run whose orchestrator returns nothing fails as check-failed, the session misreports what fail closed, and Step F tells a max overflow to re-run unchanged | — | — | 2026-12-20 |
| #472 | defect(threat-model): the orchestrator's contract names Grep and Glob, which Claude Code 2.1.331 doesn't grant an agent that holds Bash | — | — | 2026-12-20 |
| #471 | enhancement: the threat-model orchestrator still runs computation and an inline program outside the shipped scripts: classify the census and enforce rule 3 | — | — | 2026-12-20 |
| #470 | defect(threat-model): Section 4c's RESOLVED rows are restated by the model, so one can be paraphrased: carry them from the baseline by reference | — | — | 2026-12-20 |
| #469 | enhancement: at effort=max, /tachi.threat-model on a large baseline-aware system exceeds the orchestrator's context: write Section 7 by intra-run reference, then move Phase 2's reports to disk | — | — | 2026-12-20 |
| #468 | enhancement: bound the scorer, controls, attack-tree and report batch stages, so an agent call that never returns can't hold a run | — | — | 2026-12-20 |
| #464 | defect(aod-scripts): board setup from a checkout without a board cache rewrites the Status field and clears every board item's Status | — | — | 2026-11-25 |
| #463 | [POST-MERGE] F-374 PR 1: post-merge tail (large-architecture pipeline resilience, Track R) | Impact: 6 (the audit leads feed #364, which blocks the next minor release, and the SHA and the Code Scanning check close traceability and evidence gaps), Confidence: 9 (every input exists and each step is mechanical), Effort: 9 (hours: one comment, one docs commit, and an optional scratch-repository upload) = **24 / P1** | — | 2026-11-25 |
| #461 | defect(stage): an output file that its owner can't read makes plan end in a traceback instead of the stage's failure message | — | — | 2026-11-24 |
| #460 | defect(controls): give a pipe from the unit row's threat or component text a spelling that the controls matrix row can hold | — | — | 2026-11-24 |
| #459 | defect(docs): the isolated-operation runbook's live-validation record has no entry for the 2026-11-24 run that its header cites | — | — | 2026-11-24 |
| #458 | enhancement: check each controls evidence snippet against its cited file, and weigh what refusal messages echo to the orchestrating model | — | — | 2026-11-24 |
| #457 | enhancement: align the scorer and controls SARIF taxa names with tachi's catalogs, and make the rules' OWASP relationship targets resolve | — | — | 2026-11-24 |
| #456 | enhancement: correlation groups: report a finding that two threats.sarif groups list, and decide whether groups that share a member should merge | — | — | 2026-11-24 |
| #455 | defect(extractors): the risk-scores and controls readers behind the report and infographics find a section by substring, so earlier text that repeats a heading makes them read the wrong table | — | — | 2026-11-24 |
| #454 | enhancement: check and linearize the regular expressions in the extractors and parsers that long hostile text can make quadratic | — | — | 2026-11-24 |
| #453 | enhancement: align command, agent and script text with Feature 374's PR 1: helper presence checks, the populator's input path, the CF instruction, the controls renderer's help and the roster table | — | — | 2026-11-24 |
| #452 | enhancement: close tachi-pytest.yml's path-filter gaps, and gate the deferred-yaml-import test that one script now fails | — | — | 2026-11-24 |
| #451 | enhancement: tighten Feature 374's tests: exact exit codes, named negative cases, escaped Trojan Source characters and a dead allowance | — | — | 2026-11-24 |
| #450 | enhancement: tighten the renderers' self-checks and the stage record's counts | — | — | 2026-11-24 |
| #449 | enhancement: rendered markdown text: decide whether to escape link syntax, stop showing escaped text in code spans, and refuse a line break in a controls matrix row | — | — | 2026-11-24 |
| #448 | defect(stage): the declared-paths check turns itself off once an output directory holds about 20,000 entries from earlier plans | — | — | 2026-11-24 |
| #447 | enhancement: after Feature 374's PR 1 merges, read each input once through one reader: SARIF details, the layer and zone chain, baseline vectors, section lookups and fence rules | — | — | 2026-11-24 |
| #446 | defect(scoring): a legacy-carried rationale that starts with ** or --- is lost on the next read, and the staged read-back can't see it: fix the reader and widen the check together | — | — | 2026-11-24 |
| #445 | defect(controls): a baseline controls result edited into a form the part validator rejects fails its batch on every attempt | — | — | 2026-11-24 |
| #444 | defect(stage): a forbidden character in an input value that reaches no batch unit is refused only at render, after every agent has run | — | — | 2026-11-24 |
| #443 | enhancement: consolidate the stage entry plumbing and the duplicated helpers into tachi_parts at the start of Feature 374's PR 2 | — | — | 2026-11-24 |
| #442 | defect(parsers): the strict JSON loaders' nesting limit depends on the Python version, and CI runs no Python above 3.11 | — | — | 2026-11-24 |
| #441 | enhancement: the large-architecture test fixture can't exercise the architecture-aware paths, or the controls stage's threat-model join in one scenario | — | — | 2026-11-24 |
| #440 | enhancement: command rules for the main session's own output: bound the status notes before the final report, and state one rule for a filter in a Step 1 listing | — | — | 2026-11-24 |
| #439 | defect(controls): the control analyzer's scan limits (file budget, truncation, unmapped components) reach no output now that the command doesn't relay its reply | — | — | 2026-11-24 |
| #438 | enhancement: decide what a run shows for a list-form Section 7 with no baseline, where every finding gets placeholder component and threat text | — | — | 2026-11-24 |
| #437 | enhancement: read a legacy baseline's colon-form title as the carried threat text when its Section 2 cell is the documented truncation | — | — | 2026-11-24 |
| #436 | defect(pipeline): first-run threat models can omit Section 7's Status column, so the scorer and controls stages flag every finding and exit 5: write the column on every run (NEW on a first run), and don't flag an absent status when there is no baseline | — | — | 2026-11-24 |
| #435 | enhancement: controls report: decide whether detected controls that map to no finding are listed: a closed part field and a rendered inventory, or a template line that excludes them | — | — | 2026-11-24 |
| #434 | Agents can read files outside their declared read list: close the list, and check read scope structurally | — | — | 2026-11-24 |
| #433 | Agents can skip the reference files their instructions require: deliver the rules in the batch input, or check the reads structurally | — | — | 2026-12-20 |
| #432 | enhancement: render compensating-controls.md Sections 2 and 4 from the part fields, so the checked Section 2 cells become filled ones | — | — | 2026-11-24 |
| #431 | enhancement: at max effort, agents' thinking-only output-cap stops are invisible to the stage record: record them, or size max-effort batches narrower | — | — | 2026-11-24 |
| #430 | enhancement: dispatch the threat model's Phase 2 agents from the command layer, an escalation that needs a scope ruling first | — | — | 2026-12-20 |
| #429 | enhancement: deny the general-purpose agent type in the isolated-operation session profile | — | — | 2026-11-24 |
| #428 | defect(threat-model): the architecture snapshot keeps the source file's name, while the populator and the later stages look for architecture.md | — | — | 2026-12-20 |
| #427 | enhancement: retire or regenerate the Claude Code adapter's superseded agent copies and its stale install sections | — | — | 2026-11-24 |
| #424 | defect bundle: v4.48.4 pipeline fidelity on a graded real-world agentic run (dispatch enforcement, agentic risk scoring, finding-set consistency, chains, controls) | Impact: 9, Confidence: 8, Effort: 3 = **20** | — | 2026-12-26 |
| #417 | enhancement: trim F-391's test modules: reuse the guard's checks, one install harness, pin the §8 anchor, one script loader | — | — | 2026-11-21 |
| #416 | enhancement: extract-report-data.py build mode refuses a symlinked report-config.typ and symlinks under the output directory | — | — | 2026-11-21 |
| #415 | enhancement: run the zsh manual-install-loop cases in CI (the manifest-completeness runner has no zsh) | — | — | 2026-11-21 |
| #413 | defect(examples): two tracked threats.sarif twins carry a semanticVersion that disagrees with their input's schema_version | — | — | 2026-11-21 |
| #411 | enhancement: run the privilege guard and the installed-script test modules under Python 3.9 in CI | — | — | 2026-11-21 |
| #410 | defect(extractors): a bad TACHI_MMDC_PUPPETEER_CONFIG ends extract-report-data.py with a traceback and exit 1, and is checked only when a diagram renders | — | — | 2026-11-21 |
| #409 | enhancement: extend the privilege guard to dispatch targets in command and dispatcher bodies and to skill frontmatter | — | — | 2026-11-25 |
| #408 | enhancement: bound the subagent types tachi-orchestrator and tachi-threat-report can start | — | - In F-391's attribution spike, `tachi-threat-report` sta... | 2026-11-25 |
| #407 | enhancement: evaluate claude --restricted as an isolated launch form for tachi | — | — | 2026-11-21 |
| #406 | enhancement: validate the isolated-operation runbook live on Linux and WSL2 | — | — | 2026-11-21 |
| #405 | enhancement: a /tachi.security-report path for runs with diagrams under the isolated session profile on macOS | — | — | 2026-11-21 |
| #404 | defect(infographics): the infographic agent departs from its pinned recipe (own helper scripts, simplified specs, every MAESTRO layer rated High, a per-command allowed-domain field) | — | — | 2026-11-21 |
| #403 | defect(infographics): several infographic placeholders have no defined source, and the risk funnel sends component names it does not draw | — | — | 2026-11-21 |
| #402 | defect(infographics): executive-architecture callouts send mitigation text when a finding's threat text is empty | — | — | 2026-11-21 |
| #401 | enhancement: check the Gemini infographic request against its documented field list before sending | — | — | 2026-11-21 |
| #400 | F-391 Part B landing: ship #396 (B2) after #364 merges | — | — | 2026-11-23 |
| #399 | Run archive and provenance manifest: denial detection on Claude Code 2.1.330 transcripts (F-391 B1 follow-up) | — | — | 2026-11-21 |
| #397 | Tracking: defects found in a large real-world adopter run on v4.48.1 | — | — | 2026-12-26 |
| #388 | enhancement: parse scores and section facts once at the parser boundary (incl. an uncaught ValueError on a malformed Section 1 total) | — | — | 2026-10-12 |
| #387 | defect(extractors): threats.md Section 7 read through several paths gives a spurious tier-3 ID warning, an inconsistent empty delta_status key and repeated row warnings | — | — | 2026-10-12 |
| #385 | defect(security-log): scan-log.jsonl chain hash breaks at entry 34 after a behind-main branch merge | — | — | 2026-10-10 |

## Define

| # | Title | PRD | Updated |
|---|-------|-----|---------|
| #426 | Ship tachi as a Claude Code plugin: self-hosted marketplace, then Anthropic's plugin directory | — | 2026-11-24 |

## Plan

| # | Title | Spec | Plan | Tasks | Updated |
|---|-------|------|------|-------|---------|
| — | *No items in this stage* | | |

## Build

| # | Title | Progress | Updated |
|---|-------|----------|---------|
| — | *No items in this stage* | | |

## Deliver

| # | Title | Delivered | Retro | Updated |
|---|-------|-----------|-------|---------|
| — | *No items in this stage* | | |

## Document

| # | Title | Status | Updated |
|---|-------|--------|---------|
| — | *No items in this stage* | | |

## Untracked

> These issues have no `stage:*` label. Add a label to track them in the lifecycle.

| # | Title | State | Updated |
|---|-------|-------|---------|
| #502 | defect(threat-model): Phase 3a's ID map can fold a NEW finding into a carried one, so the new threat is not reported | OPEN | 2026-12-27 |
| #484 | Raise stack-pack scaffold dependency floors past open Dependabot advisories | CLOSED | 2026-12-21 |
| #466 | chore: update AOD-kit template to 7c06382 (retired-file removals, model settings, single-PR mode) | CLOSED | 2026-12-05 |
