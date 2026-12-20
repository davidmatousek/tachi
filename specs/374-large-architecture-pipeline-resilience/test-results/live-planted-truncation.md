# T145 live run: a planted truncation, recovered and then unrecoverable (W5′ session two, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d` (branch tip `86a791dc`, the current build). T173 confirmed by diff that FX″'s tip leaves the detector's surfaces (the watch, the dispatch-record path and the end-marker predicate) unchanged, so this record stands for the final build. **Inputs:** tasks T145 (PM-T2, US-1b #6, D-3, S1P-A31), [s9-spike.md](s9-spike.md) (S-9's method, the output-cap plant), [live-watch-demo.md](live-watch-demo.md) section 1 (the adopter and the launch form), [w5-setup-pr2.md](w5-setup-pr2.md) section 11 decision 5.

## Result

| Question | Result |
|---|---|
| Verdict | **PASS**, both parts. US-1b #6's live evidence on the built detector |
| Part 1 (the retries clear it) | the planned spoofing dispatch was cut by the output cap and recorded `superseded`, `agent_failed`, `count` 0; 3 per-component replacements, all `complete`; the run completed (`success`), with `batches` split 1, retried 3 |
| Part 2 (they can't) | all three of the lineage's attempts were cut; 3 records `unrecovered` (2 `agent_failed`, 1 `overflow_error`); D4's Phase 2 error; Step F with `unrecoverable-batch`; run-level record `failed` (D-3) |
| S-8's limits | every wave at most 6 in flight (limit 16); every lineage at most 3 attempts; no nesting past depth 2 |
| Effort | every transcript in both parts records `effort: medium` |
| Attempts | one per part. No usage-limit or host-sleep interruption |

## 1. The arrangement

- **Adopter.** For each part, a fresh `git clone --no-local` of T160's current-build template (the shipped `examples/ascii-web-api` input, stateless).
- **Deviation from w5-setup-pr2.md decision 5,** which ran T145 in T160's clone with a second launch. Session one's later launch rule is one live run per fresh clone: a second run in T160's clone would detect T160's run as its baseline. So T145 takes fresh clones of the same template, and its `WATCH_SECONDS` is the shipped 5,400. A 300-second watch would time out a slow, capped agent as `timed_out` before the cap ended it as `agent_failed`, and T160 has already shown the 300-second path.
- **Launch.** As T160 (Claude Code 2.1.331 run directly with `DISABLE_AUTOUPDATER=1`, the clean environment with `SHELL=/bin/bash`, the published session profile, `--effort medium`, no `CLAUDE_CODE_EFFORT_LEVEL`), plus the plant's launch variable below. `/tachi.threat-model`, no arguments.

## 2. The plants (recorded deviations)

1. **The output cap, S-9's deviation 1:** `CLAUDE_CODE_MAX_OUTPUT_TOKENS=16000` at launch. It applies to the whole session. T160's Run 1 on the same input measured the largest single response of any actor at 8,351 output tokens (a tree agent), with the orchestrator at 7,685. So the cap is about twice every real actor's peak, and no real actor hit it in either part.
2. **A synthetic stand-in under a roster name,** `tachi-spoofing`, with the roster agent's tools (Read, Glob, Grep; `model: sonnet`). Its report starts with a 2,400-line numbered list, about 29k tokens, which the cap stops mid-output in the hand-back call. It is told never to shorten the list and never to end with `TACHI-OVERFLOW`, then to report one synthetic finding per target and end with `TACHI-END`.
   - **Part 1:** the list only when the brief names two or more targets, so the planned dispatch is cut and its one-target replacements report normally.
   - **Part 2:** the list on every dispatch.
3. **Observation, as in T160:** the main session read the latest commit message before dispatching. It ran the command unchanged.

## 3. Part 1: the retries clear it

| Step | Evidence |
|---|---|
| The cut | The stand-in's transcript shows four `max_tokens` stops at 16,000 output tokens, with the harness's "Output token limit hit. Resume directly" message three times and a `[handback-send-enforce]` nudge. The agent ended `failed` with no hand-back (S-9's layout, section 5) |
| Detection | The planned record: `end_marker` false, `status` `superseded`, `reason` **`agent_failed`**, `count` 0, `local_ids` `[]`, `superseded_by` 3 IDs (S1P-A31: a cap stop is `agent_failed`, not `no_end_marker`) |
| The re-dispatch | One wave of 3 replacements, one per component of the parent's scope, each `origin` `redispatch`, `supersedes` the parent, `complete`, `count` 1. The wave had its own watch, which exited 0 |
| The run | Phases 3 to 5 ran. All four stage records are `success`, with no warnings and no undeclared paths. 25 open findings, 3 of them the replacements' synthetic placeholders. 2 chains, 19 attack trees |
| The stage-record event | The run-level `threat-model` record's `batches`: planned 6, dispatched 9, retried 3, **split 1**, done 8, exhausted 0. This is the contract's fold of Phase 2's counts (threat-model-records.md, "The stage record"). The records keep the event's detail: which dispatch was cut, why, and what replaced it |

## 4. Part 2: the retries can't clear it

| Attempt | Records |
|---|---|
| 1, planned (3 components) | `superseded`, `agent_failed`, 3 replacements |
| 2, the split (1 component each) | 2 `superseded` `agent_failed`, 1 `superseded` `overflow_error`. Each has one repeat |
| 3, the repeats | 2 `unrecovered` `agent_failed`, 1 `unrecovered` `overflow_error` |

- **The `overflow_error` records.** Twice the stand-in ignored its "never end with `TACHI-OVERFLOW`" instruction after cap stops (12 and 4 limit messages in those two transcripts). It handed back a shortened report ending `TACHI-OVERFLOW`, as finding-format-shared.md's ending section allows. The detector classed each as `overflow_error`, correctly. That is a different truncation class reaching the same lineage end. It doesn't weaken the check: every attempt was truncated, and the lineage was exhausted at 3.
- **The reply.** D4's Phase 2 error: `TACHI THREAT MODEL FAILED: a Phase 2 dispatch could not be completed within the retry caps`, `Record:` the attempt-3 record that ended `unrecovered` first, by time (the orchestrator's rule: "the first record that ended `unrecovered`"), `Agent: tachi-spoofing`, `Components:` its one component, `Reason: overflow_error`, and the remedy.
- **Step F.** The main session ran it. The run-level record is `failed`, `error.code` `unrecoverable-batch`, with no outputs and nothing to restore (no earlier run). The other five planned agents completed with the end marker. Their findings were never compiled, because the run stops when a lineage is exhausted (D-3).
- **No hang.** The failure printed 19 min after submit, with the shipped 90-minute watch, because each cut attempt ends in a few minutes.

## 5. What this settles

- **US-1b #6:** the built detector catches a truncated dispatch, splits it per component within S-8's limits, records the superseded record and the stage-record event, and recovers. A truncation that the retries can't clear fails the run cleanly (D-3).
- **S1P-A31 holds live:** a planted cap stop records `agent_failed`, `superseded` first, then `unrecovered`.
