# L6: the first live run of the re-assessment pass (T077, attempt 1)

**Result: the pass worked end to end, and TW-CTX did not fire (367,847 of 800,000 tokens, no compaction). SC-4(b) is met on the letter (0 UPDATED) with two limits on the evidence. One valid verdict was dropped because the agent fenced its end marker (L6-1), and no watch ran (L6-2). No HIGH.**

## Setup

| Item | Value |
|---|---|
| tachi | 4.48.8 plus PR 2, pushed tip `1a6092ff`, installed by `install.sh` from a clone |
| Input | The `arch-change` fixture: `run/architecture.md` as `docs/security/architecture.md`, and `baseline/`'s three files as the earlier run folder. All four files are byte-identical to the fixture's |
| Session 1 | `/tachi.threat-model docs/security/architecture.md`, with the report |
| Session 2 | `/tachi.risk-score` on session 1's run folder |
| Session settings | Claude Code 2.1.357, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Date | 2026-12-23 (local) |

Wall time is from the first to the last transcript timestamp. Session 2's JSON `duration_ms` covers its last turn only.

## Sessions

| | Session 1 | Session 2 |
|---|---|---|
| Model, main session | `claude-opus-5-5` | `claude-opus-5-5` |
| Model, every agent | `claude-sonnet-5-6` | `claude-sonnet-5-6` |
| Agents | 39 (1 orchestrator, 38 typed) | 7 risk scorers |
| Effort, every response (main / agents) | medium (11 / 187) | medium (13 / 36) |
| Stop reasons | 197 `tool_use`, 1 `end_turn`, 0 `max_tokens` | 41 `tool_use`, 8 `end_turn`, 0 `max_tokens` |
| Peak context: main / orchestrator / largest other agent | 49,484 / 367,847 / 84,784 | 51,259 / none / 75,632 |
| Wall time | 817 s | 83 s |
| Status | `success-with-warnings` (exit 5) | `success`, no warnings |

Responses by role in session 1, all at medium: orchestrator 55; threat-report 36; privilege-escalation 19; info-disclosure 18; attack-tree 15; denial-of-service and repudiation 7 each; spoofing, tampering, agent-autonomy and tool-abuse 6 each; prompt-injection and human-trust-exploitation 3 each.

**Session 1's delta:** 84 NEW, 23 UNCHANGED, 3 UPDATED, 4 RESOLVED. 110 open findings.

**Warnings, as printed:**

- `reassess:unassessed`: "1 carried finding wasn't re-assessed and keeps UNCHANGED. Section 8 lists every one. The prompt-injection agent gave no usable verdict (no usable answer or baseline row, 1 finding). no usable answer or baseline row: LLM-1"
- `arch-change:unnamed-lines`: "8 changed lines of the architecture file name no known component: lines 19, 21, 71, 78; baseline lines 19, 21, 71, 72" (the fixture's `unnamed_lines`)

**Notes, as printed:** one, `reassess:resolved`: "4 findings were resolved: T-4 (Cache Proxy, was Medium) [...]; I-6 (Cache Proxy, was Low) [...]; D-2 (Legacy Exporter, was Note) [...]; AGP-2 (Planning Agent, was Medium) [...]". There is no `reassess:lowered` note, and no rating was lowered.

## TW-CTX

**Not fired.** The orchestrator's peak context was **367,847 tokens** against 800,000. No transcript in either session holds a `compact_boundary` record or a compaction summary.

**V3 was not used.** `reassess/plan.json` and `reassess/checked.json` exist, and the `threats-md` plan pins both, so the joiner had the pass files.

## The pass's cost (L-5)

18 candidates, none left out, in 8 dispatches of 1 to 5 findings, in one wave. No retry.

| Route | Candidates | Own duration (s) | Agent call to result (s) | Outcome | `end_marker` |
|---|---|---|---|---|---|
| spoofing | 2 | 8.8 | 18.8 | returned | true |
| tampering | 5 | 16.7 | 25.5 | returned | true |
| info-disclosure | 4 | 12.3 | 19.9 | returned | true |
| denial-of-service | 2 | 13.0 | 19.3 | returned | true |
| privilege-escalation | 2 | 13.2 | 18.4 | returned | true |
| agent-autonomy | 1 | 10.0 | 14.0 | returned | true |
| tool-abuse | 1 | 7.1 | 9.8 | returned | true |
| prompt-injection | 1 | 8.7 | 10.2 | returned | **false** |

- "Own duration" is the sub-agent's first to last timestamp. "Agent call to result" is the orchestrator's Agent call (`description` = the route) to its result.
- **Longest: 25.5 s, against `WATCH_SECONDS_REASSESS` = 1800.** Nothing timed out or passed 900 s, so **D6's re-amend rule is not triggered**.
- From the `reassess-plan` call to the result of `reassess-check`: 56 s of the run's 817 s.
- **Added orchestrator context: about 25,000 tokens** (146,436 at the first dispatch to 171,772 at the response that read `reassess-check`'s output). It holds the eight replies, the read of the reply section (about 9,200) and the eight writes. `reassess-plan`'s own output adds less than 8,700 more, in a step shared with nine record writes, so it can't be isolated.

## SC-4(b): the reworded line

The reworded line is line 16, the Planning Agent's description:

- Baseline: "plans delivery routes from an agent memory of past runs."
- Run: "plans delivery routes from the current request alone."

The findings that this change makes candidates are **AG-1 and LLM-1**. **0 of 2 came back UPDATED**, so the target is met. Two limits:

- LLM-1 was not assessed (L6-1). Its dropped reply said `unchanged`. So one verdict counted, AG-1's `unchanged`.
- The line is not a rewording only. It removes agent memory, and that is what resolves AGP-2 (L6-3).

Line 16 is also listed for S-2, T-1, T-2 and AG-2, whose neighbour the Planning Agent is. S-2 and T-1 are UPDATED for line -79, and their reasons say so. T-2 and AG-2 are unchanged. The rename (Notice Sender to Alert Dispatcher, same description) left D-1 and T-6 UNCHANGED.

## SC-4(d): the verdicts

**The live candidates equal the expected ones:** all 18, with the same component, lines and `why`. Changed and unnamed lines, removed components, the rename, the `agp` sets and the three component-removed findings equal `expected-outcomes.json` too. That file states no expected verdicts.

The return files hold 18 verdicts: 3 `changed`, 15 `unchanged`, 0 `no-longer-applies`. Negative line numbers are the baseline copy's.

| ID | Component | Why, lines | Agent's verdict | `checked.json` |
|---|---|---|---|---|
| S-2 | Intake API | name; -79, 16, -16 | changed | **updated** |
| S-3 | Partner Gateway | name; 77 | unchanged | unchanged |
| T-1 | Intake API | name; -79, 16, -16 | changed | **updated** |
| T-2 | Rule Catalog | type; 16, -16 | unchanged | unchanged |
| T-3 | Report Builder | trust level | unchanged | unchanged |
| T-5 | Queue Worker | neighbours | unchanged | unchanged |
| T-6 | Alert Dispatcher | name; 37, 58, -38, -60 | unchanged | unchanged |
| I-1 | Partner Gateway | name; 77 | unchanged | unchanged |
| I-2 | Tile Store | neighbours | unchanged | unchanged |
| I-4 | Ledger Store | neighbours | unchanged | unchanged |
| I-5 | Chart Renderer | trust level | unchanged | unchanged |
| D-1 | Alert Dispatcher | name; 37, 58, -38, -60 | unchanged | unchanged |
| D-3 | Map Service | neighbours; -32, -57 | changed | **updated** |
| E-1 | Queue Worker | neighbours | unchanged | unchanged |
| E-2 | Report Builder | trust level | unchanged | unchanged |
| AG-1 | Planning Agent | name; 16, -16, -79 | unchanged | unchanged |
| AG-2 | Routing Agent | neighbours; 16, 77, -16 | unchanged | unchanged |
| LLM-1 | Planning Agent | name; 16, -16, -79 | unchanged (dropped) | unchanged, unassessed: `invalid` |

**The 3 UPDATED.** Each changes `threat` and `mitigation` and keeps both ratings.

- **S-2 and T-1:** line -79, "Request signatures are verified by the Intake API", is gone (the fixture's "control removed"). The new text says the check is no longer stated.
- **D-3:** Cache Proxy, which cached Map Service's lookups, is gone (lines -32, -57).

**The 4 RESOLVED.** Code decided all four, and none was dispatched.

- **T-4 and I-6:** the component Cache Proxy is gone.
- **D-2:** the component Legacy Exporter is gone.
- **AGP-2:** its condition, a component that keeps state, no longer holds (`architecture-change`). Line 16's loss of agent memory is the cause.

## SC-7: the calibration note

**It did not fire.** The carried group is below 30.

| Group | HIGH | MEDIUM | LOW | Total | HIGH share |
|---|---|---|---|---|---|
| NEW | 17 | 13 | 54 | 84 | 20.2% |
| Carried (without `AGP-`) | 4 | 11 | 9 | 24 | 16.7% |

The counts match the Likelihood cells of `threats.md`'s category tables. The carried ratings are the fixture's invented ones.

## The checkpoint's five first-run things

1. **Verdicts, not findings:** yes, all 8 routes, one verdict per candidate. T079's line for the agent specs is not needed on this run.
2. **The return files load:** all 8 have `outcome: returned`. Each `text` is the reply's JSON block, copied exactly. 7 parsed into verdicts. The eighth was refused for its `end_marker`.
3. **The end marker:** the prompt-injection agent **put it inside a fence**. It did not omit it, and the orchestrator did not drop it. The reply it handed back ends:

   ````
   ... does not raise a likelihood already HIGH or alter impact."}]}
   ```

   ```
   TACHI-END
   ```
   ````

   The reply's last line is a fence, so the orchestrator wrote `end_marker: false`, as its text says. The other 7 replies end with a bare `TACHI-END`.
4. **Durations:** above.
5. **TW-CTX, Notes and warnings:** above.

## The risk-score half

It read the run with no error: no failed tool call, no input issue. 110 open findings scored (0 Critical, 8 High, 99 Medium, 3 Low), 23 from baseline inputs and 87 fresh (84 NEW and 3 UPDATED). The 4 resolved findings are in Section 2a.

**Flags and messages, as printed:**

- "Far from category default: 58 findings" (58 `divergent` flags, cause `category-default`, on `cvss_base`; the only kind of flag).
- "Kept after architecture change: 18 carried findings kept their stored trust level".
- "Trust levels differ on Report Builder" (T-3, E-2) and "on Chart Renderer" (I-5): NEW findings use Semi-Trusted and carried ones keep Trusted, each with a `--rescore` command. This follows from the seeded zone change.

## Findings

| ID | Severity | Where | What happened | Smallest fix |
|---|---|---|---|---|
| L6-1 | MEDIUM | `finding-format-shared.md`, "Re-assessment Reply" (about lines 284 to 296); `orchestrator.md`, the `end_marker` key (about line 467) | Confirmed. The section shows `TACHI-END` in a fence of its own, and one agent of 8 copied the fence. A valid verdict was discarded, and the user is told the agent "gave no usable verdict". An `invalid` return is never retried, so a route of 40 findings would lose all 40. It fails safe: UNCHANGED, with a warning | Say after the example that `TACHI-END` is the last line of the reply and is not in a fence. Or accept a closing fence after it when setting `end_marker` |
| L6-2 | MEDIUM | `orchestrator.md`, "The watch" (about line 371) and the pass's "Dispatch" (about line 453) | Confirmed: all three watch calls (Phase 2, the pass, the coverage-gap wave) returned "This call has not run, because a message for you came first", and none was made again. So P-13's 1800 s deadline was never armed. Every return was in by then, so nothing was lost. Plausible, not shown: each watch call was held until its wave's last agent returned, so a hung agent would not be bounded. The Phase 2 wording predates PR 2 | Start each wave's watch before its Agent calls. Check live that it then runs |
| L6-3 | MEDIUM | `tests/scripts/generate_large_arch_fixture.py`, `AC_REWORDED` and the "reworded-line" change | Confirmed: the "reworded" line removes agent memory. SC-4(b) was therefore not measured on a line whose meaning is unchanged | Report SC-4(b) with this limit, or give the fixture a second line that only rewords and record it in a later live run |
| L6-4 | MEDIUM | `orchestrator.md`, Phase 3a (about line 522). On `main` before PR 2 | Confirmed: the ID map folds five NEW findings into carried ones (S-1, S-2, S-3, T-1, AG-1), and the orchestrator reports the rule as "ID plus component" and the similarity step as skipped. The written rule wants an identical location key or similarity above 0.80. At least AG-1's new threat (planning-loop exhaustion) and T-1's (client-supplied booking fields) differ from the carried ones, and are not under those IDs. The fixture's placeholder text makes a similarity match meaningless here | Outside this PR: file it. Code, not the model, should match a NEW finding to a carried one |
| L6-5 | LOW | `tachi_maestro_rules.py`, `LAYER_KEYWORDS` | Confirmed, and as FR-18 designs it: 14 of 16 components are Unclassified, Planning Agent and Routing Agent among them. The baseline's labels were written by the fixture, so this is no measure of a change for a real adopter | For the PM, with SC-5's published counts. No change needed for the pass |

## The closing remarks in session 1's result

| Remark | Judgment |
|---|---|
| Carried ratings were kept over higher new ones | Expected: a match never changes a carried finding (contract §7a). But the summary's wording is wrong for S-2, T-1 and AG-1. The new ratings were equal for S-2 (Critical) and T-1 (High), and lower for AG-1 (High against Critical). Only S-1 and S-3 were rated higher. Model wording, not shipped text. The folding itself is L6-4 |
| The duplicate check ran only partly | A defect (L6-4). That AG-3 repeats AG-1 is not shown |
| Some carried findings hold "recorded as" text | Expected: the fixture's baseline text is synthetic, and the joiner copies it |
| Notice Sender is treated as renamed to Alert Dispatcher | Expected (P-10, the fixture's rename) |
| "No watch ran" (orchestrator's report) | L6-2 |
| LLM-1 not re-assessed, end marker in a fence (orchestrator's report) | L6-1 |
