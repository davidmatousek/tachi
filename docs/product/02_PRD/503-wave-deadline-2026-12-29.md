---
prd:
  number: 503
  topic: wave-deadline
  created: 2026-12-29
  status: Delivered
  delivered: 2027-01-01
  pr: 521
  merge_commit: ebe8cf33
  release: 4.48.11        # patch, released alone; release PR #522, published
  type: feature
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-29
    status: APPROVED_WITH_CONCERNS
    notes: "Round 1 asked for changes; round 2 approves v1.1. Replacing the issue's first criterion is justified, and leaving #468 out is right. Severity raised to HIGH for the 10-minute stop: 7 of 21 recorded claude -p runs would have been lost at default settings. All 21 findings folded in. Full review: .aod/results/product-manager-503-prd.md"
  architect_signoff:
    agent: architect
    date: 2026-12-29
    status: APPROVED_WITH_CONCERNS
    notes: "Round 1 asked for changes (2 high: the 10-minute limit and the late reply); round 2 approves v1.1. The evidence supports dropping the issue's own fix. OQ-1 and OQ-2 ruled. OQ-4 stays open: the plan's first probe answers it before plan sign-off. All 19 findings folded in. Full review: .aod/results/architect-503-prd.md"
  techlead_signoff:
    agent: team-lead
    date: 2026-12-29
    status: APPROVED_WITH_CONCERNS
    notes: "Planning 0.96 eng-days (floor 0.52, ceiling 2.00), merge-ready 2027-01-05. Three probes, then eight live runs. The ceiling passes M-5's 1.6-day limit on purpose, so the maintainer is asked before the time is gone. All 18 findings folded in. Full check: specs/503-wave-deadline/feasibility-check.md"
source:
  idea_id: 503
  story_id: null
---

# PRD-503 — A Stuck Threat Agent Can't Hold a Run

**Status**: Delivered 2027-01-01 in one `fix(503):` patch PR, [#521](https://github.com/davidmatousek/tachi/pull/521), squash-merged as `ebe8cf33` and released alone as v4.48.11 (release PR [#522](https://github.com/davidmatousek/tachi/pull/522)). #503 is closed; 31/31 tasks. Claims are those of the [v4.48.11 release notes](https://github.com/davidmatousek/tachi/releases/tag/v4.48.11). Shipped as known limits, and disclosed: the attack trees, the report, the links, `/tachi.risk-score` and `/tachi.compensating-controls` still have no deadline (#468); a large system at maximum effort can still run out of context after the analysis (#469); the timeouts were tested with limits lowered to 5 minutes, and VS Code, the desktop app, the Agent SDK and a full run in Manual mode weren't tested. Follow-ups #523–#525. Retrospective: `specs/503-wave-deadline/delivery.md`.

**Version** 1.2 · **Priority** P1 (severity HIGH: the 10-minute stop. The missing deadline alone is MEDIUM) · **Issue** [#503](https://github.com/davidmatousek/tachi/issues/503) · **Evidence** [diagnosis](../../../specs/503-wave-deadline/test-results/diagnosis.md)

## 1. Problem

`/tachi.threat-model` sends its threat agents out in waves. Each wave has a deadline, so that an agent that never returns can't hold the run for ever. **When tachi is started with `claude -p`, that deadline doesn't work**, and by Claude Code's changelog the same holds for VS Code, the desktop app and the Agent SDK.

What an adopter sees with `claude -p` depends on how the main session happened to start the orchestrator:

- **It waited for the orchestrator** (12 of 21 recorded runs). A stuck agent makes a run that never ends, with no error.
- **It started the orchestrator in the background** (9 of 21). Claude Code stops a run that needs more than 10 minutes, with no report, **even when no agent is stuck**, and the printed result still reads as a success. One recorded run was lost this way (Feature 502, B1). Six more took longer than 10 minutes and finished only because we had lifted the limit. So at default settings, 7 of our 21 runs would have been lost.

No agent has hung in any of our recorded runs, and the one hang we could cause with a threat agent's own tools ended with Claude Code 2.1.332. We don't know about adopters' runs. The isolated-operation guide and the v4.48.6 release notes promise a 90-minute limit that these sessions don't get. Affected releases: v4.48.6 to v4.48.10 for the deadline. The 10-minute stop can affect earlier releases too, because the command has never said how to start the orchestrator.

Three later stages of the same command (attack trees, report, links) and the scoring and controls commands have no deadline at all. They stay that way here (M-3).

### Terms

| Term | Meaning |
|---|---|
| Orchestrator | The agent that the main session starts. It starts the threat agents and compiles their findings |
| Wave | A group of at most 16 agents started together. **Phase 2** is the main round: the planned threat agents and their retries |
| Re-assessment pass | On a run with a baseline, a wave that judges old findings again when their component changed |
| Coverage-gap wave | Extra agents for components that the first agents left uncovered |
| Deadline | 90 minutes for Phase 2 and coverage-gap waves, 30 for the re-assessment pass |
| Watch | `tachi-stage.py watch`: waits until every agent of a wave has its record, or the deadline passes |
| Record | The file the orchestrator writes for each agent's return, or for its timeout |
| Foreground, background | A foreground call makes its caller wait until it ends. A background call returns at once, and its result comes later as a message |
| Slice | One short foreground call of the watch. The orchestrator makes several, one after another, for one wave |

### Cause

The issue took the cause to be the order of the calls. The transcripts of 28 live runs show something else:

- **The Agent calls block.** In `claude -p`, an agent's own Agent calls run in the foreground unless the call asks for the background. Our text doesn't ask. So the orchestrator waits inside those calls, and the watch call that follows them is refused: 24 of 24 such waves.
- **The deadline did work in a terminal,** where Agent calls run in the background by default. Feature 374 showed it there on Claude Code 2.1.331. It hasn't been tried in a terminal since.

### Why the issue's fix isn't enough

The issue asks to start each wave's watch before its Agent calls. Probes on Claude Code 2.1.358 tried that and the alternatives:

| Design | Result |
|---|---|
| Watch first, Agent calls as today | The watch fires, but the orchestrator is still blocked and acts only when the slow agent returns. Not bounded, 2 of 2 |
| Agents and watch in the background, then end the turn to wait (today's written rule, plus the flag) | Claude Code presses the orchestrator to report at once. Lost in both probes: once without tachi's rule against an early report, once with it. One real run did resist and went on, so this works only sometimes |
| **Agents in the background, and the watch in the foreground in short slices** | The slow agent is timed out on the deadline and the wave ends. Bounded, 3 of 3 |

The probes are small: two agents, a 20-second deadline, and a slow agent that did return after 75 seconds. No agent that never returns has been planted yet. SC-1 does that.

They also showed a fault in the main session, 3 of 3: the late agent's report arrived after the run's answer, and `claude -p` printed a comment on that report as its result.

## 2. Solution

1. **The wave.** The orchestrator starts a wave's agents explicitly in the background. It then waits by calling the watch in the foreground, a slice at a time, and records returned agents between slices. The watch keeps one deadline for the wave across its slices.
2. **The main session.** `/tachi.threat-model` waits for the orchestrator inside its call, so the 10-minute limit doesn't end the run. A late agent's report doesn't change what the command does or prints.

What happens after a timeout (split, retry, fail) doesn't change.

### Points for the maintainer

**The maintainer confirmed M-1 to M-6 as recommended on 2026-12-30.**

| ID | Recommended | Alternative |
|---|---|---|
| M-1 | **Replace the issue's first criterion** ("each wave's watch is started before its Agent calls") **with its purpose: the deadline takes effect while the agents run.** Starting the watch first was tested, and it doesn't bound a wave | Keep the criterion as written. It would pass while a stuck agent still holds the run |
| M-2 | **Test live in `claude -p` and in a terminal.** The release notes name both, and say that VS Code, the desktop app and the SDK weren't tested | Also test VS Code. You would have to start a run by hand |
| M-3 | **Fix the three kinds of wave that already have a deadline, and nothing else.** Five stages still have none: scoring, controls, attack trees, report and links. They stay in #468, which needs other files and its own live runs. I propose #468 after the OpenClaw run. Until then a person stops a stuck stage by the guide's steps | Do #468 between #515 and the OpenClaw run, or add it here (sized at about 0.35 eng-days before this finding) |
| M-4 | **Keep both deadlines.** 90 minutes is about 5 times the longest Phase 2 agent measured (1,120 s, large system, maximum effort) and leaves room for Claude Code's own retries, about 55 minutes. The cost: an agent that hangs once adds 90 minutes, and one that hangs on all three attempts ends the run after about **4.5 hours** | Shorten Phase 2's to 60 minutes: about 3 hours at worst, with almost no room beyond those retries |
| M-5 | **Release alone, as `fix(503):`, before #515.** Both edit `orchestrator.md`. #515 isn't sized yet and is probably larger. If this isn't ready by 2027-01-08, or passes 1.6 eng-days, you decide whether #515 goes first | Release with #515 |
| M-6 | **Fix two faults in the main session here too:** the 10-minute stop (FR-10), and a late agent's report replacing the run's result (FR-11). Both are small text changes to the command. Without the first, a `claude -p` run at default settings can still be lost, stuck agent or not | File them as their own issues, and have the release notes tell `claude -p` users to set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` |

**The issue's four criteria.** 1, the watch before the calls: replaced (M-1). 2, a live check of all three kinds of wave with the version recorded: SC-1 and SC-4. 3, a large architecture with timed waves: SC-3. 4, the end markers: checked in the same live runs (SC-5), but a miss doesn't hold the release, because it loses no finding.

## 3. User Stories

**US-1 (P1). A stuck threat agent doesn't hold my run.** When a threat agent never returns, I want the run to give up on it at the deadline, so that I get a report or a clear error instead of a run that never ends.

- Given a wave of any of the three kinds with one agent that never returns, when the wave's deadline passes, then that agent is recorded as `timed_out` and the run goes on by today's retry rules, while the agent is still stuck.
- Given a Phase 2 agent that hangs on every attempt, when the third deadline passes, about 4.5 hours in, then the run ends with today's error, which names the agent, its components and the reason `timed_out`.
- Given a run that finished or failed after a timeout, when I started it with `claude -p` and default settings, then the process ends by itself, and what it prints last is the run's summary or error.

**US-2 (P1). A slow agent isn't mistaken for a stuck one, and a normal run still works.** When I model a large system, I want agents that are still working to finish, so that this fix never turns a slow run into a failed one.

- Given a large architecture and the shipped deadlines, when its waves are over, then no agent has a `timed_out` record.
- Given an agent whose return reaches the orchestrator before its timeout is recorded, then the return is used.
- Given a run with no stuck agent whose orchestrator takes longer than 10 minutes, when I start it with `claude -p` and default settings, then it completes.

**US-3 (P2). I know what is bounded.** When I upgrade, I want the release notes to say which waves have a deadline, how long the longest wait is, where it was tested, what still has no deadline, and that a run could be stopped after 10 minutes before this release.

## 4. Functional Requirements

### The wave

- **FR-1. The deadline takes effect.** An agent with no return when its wave's deadline passes is timed out within one slice, plus the time to record the returns already in, whether or not it ever returns. This covers planned, retry and coverage-gap waves, the re-assessment pass and its retry, and the wait for agents still running when a run is about to fail.
- **FR-2. No dependence on defaults.** Every Agent call of these waves asks for the background explicitly. The wait doesn't rely on the orchestrator ending its turn and being resumed.
- **FR-3. One deadline a wave.** It runs from the first watch call that runs. A further slice, a repeated call or a call that names fewer agents doesn't restart it. A retry wave gets its own. A start left by an earlier run is never used.
- **FR-4. Refused and moved calls.** When Claude Code refuses any call of the wait, a record or return file included, because a message came first, the orchestrator deals with the message and makes the call again if it is still needed. When a watch call is moved to the background, it records what has arrived and calls the watch again. Neither leaves a wave without a deadline.
- **FR-5. Returns first.** Every return the orchestrator holds, however it arrived, is recorded before the watch is called again and before any timeout is recorded. Only a listed agent with no return is `timed_out`. An agent's record is written once, as today.
- **FR-6. No early report.** The orchestrator doesn't report to its caller while an agent of the wave has neither returned nor timed out.
- **FR-7. Unchanged.** Both deadlines, the 16-agent limit, the retry rules, the record format, the error text, `threats.md`, `threats.sarif` and every report. The tree and report waves keep today's way of waiting, in every kind of session. A wave may end up to one slice later than today.

### The main session

- **FR-10. The orchestrator isn't cut off.** With `claude -p` at default settings, the main session waits for the orchestrator in a way that Claude Code's 10-minute limit on background agents doesn't end.
- **FR-11. The command outlives a late agent.** Once the orchestrator has given its final reply, a late agent's report or notice changes nothing. The command doesn't use it, follows nothing in it, makes a refused call again, and ends with the run's own summary or error as its last message.

### Documents

- **FR-8. The written contract is corrected** in ADR-050 D6, the shared reference files, the contracts of Features 374 and 488, the coverage requirements, the isolated-operation guide ("A stage that has hung"), the system design page with its mirror, the script's own help text, and the tests that pin them. They state the new wait, and which sessions run agents in the foreground by default. D6's rule that the watch writes nothing is amended if the plan keeps the deadline in a file. The completion rule of the scoring and controls commands stays word for word (#468).
- **FR-9. Release notes.** They name the affected releases (v4.48.6 to v4.48.10) and correct what the v4.48.6 and v4.48.9 notes said. The published notes of those releases change only if the maintainer agrees. They give the Claude Code version, the kinds of session and the kinds of wave tested in each, and the longest wait. They say that the timeouts were tested with lowered deadlines, and give the longest wave that ran under the shipped ones. They say what happens to the process while an agent is still stuck, that there is no deadline when Claude Code's background tasks are turned off (`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`), and which stages still have none. They also say that a `claude -p` run could be stopped after 10 minutes with no report and a result that reads as a success, that this is fixed, and that users of earlier releases can set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`.

## 5. Success Metrics

| ID | Metric | Baseline → Target |
|---|---|---|
| SC-1 | Planted stuck agents, `claude -p`, deadlines lowered for the test: kinds of wave in which the agent is timed out by FR-1 and the run goes on while it is still stuck. Each deadline spans at least three slices. One plant never returns, and one returns after the orchestrator's reply. Recorded: time from the last message to the process's exit, the exit code and the printed result. A second `claude -p` run, with an agent stuck on every attempt of Phase 2, ends with today's error as its printed result | Not tried in a real run. In the probes, today's order wasn't bounded, 2 of 2 → **3 of 3 kinds**, the printed result is the run's own, and the process ends without help |
| SC-2 | In a terminal, an agent stuck on every attempt of Phase 2, with the deadline lowered for the test as in SC-1: the run ends with today's error. A terminal run with no stuck agent goes on through the tree and report stages | Shown on 2.1.331 only → **both shown on the current version** |
| SC-3 | Large architecture with a baseline and a changed component, so that the re-assessment pass runs. Shipped deadlines, maximum effort, `claude -p`, judged when the waves are over. False timeouts | Not measured with a working deadline → **0**, with every wave's duration recorded against its deadline. A context overflow later in the run is #469 and doesn't count |
| SC-4 | Waves in the live runs that meet both: (a) every Agent call returned at once, and (b) a watch call ran while an agent was still out, or, when all agents had returned before one could run, every refused call was followed by another call or by the wave's last record | 1 of 26 in `claude -p` (its orchestrator set the flag itself) → **all**. Refusals for each wave are recorded |
| SC-5 | Re-assessment replies in the live runs that end with the end marker outside any code fence | 7 of 8 → **all**. Reported, not blocking |
| SC-6 | Cost of the wait on the large run: tokens added, slices for each wave, and time from the last return to its record (#469) | n/a → **recorded**, and passed to #515's plan |
| SC-7 | Ordinary runs: no planted agent, shipped deadlines, default effort, `claude -p`. Runs that complete with every return recorded, and no report before the last wave is over | Not measured at default settings since B1 failed there → **all, in at least 3 runs**, with the main session waiting inside the orchestrator's call in every one. In one of them the orchestrator itself runs for more than 10 minutes, and one is on the large architecture. One run can be both |

SC-1, SC-2, SC-3, SC-4 and SC-7 must pass before the merge. If one misses and one repair doesn't mend it, the fix isn't released, the maintainer decides, and the known limit and the manual remedy stay in the documents until then.

After a repair, a run counts only if what it tested didn't change:

| The repair changes | Repeat |
|---|---|
| The orchestrator's wait | SC-1's and SC-7's runs, and SC-2's if it touches the slice or a moved call |
| The watch script or the slice length | the same, and SC-3's |
| The main session's text | SC-1's runs and one SC-7 run: the large one if the change is to how the orchestrator is started, otherwise a small one |

If the large ordinary run overflows its context, SC-6's figures show how much of it the wait added. If the run would have overflowed without the wait, the product manager rules, and it goes to #469.

## 6. Scope

**In:** FR-1 to FR-11, in `orchestrator.md`, `tachi-stage.py`, `/tachi.threat-model` and FR-8's documents. The live runs. Automated tests for FR-3's rules, for a return that arrives together with the deadline (FR-5), and for the pinned text.

**Out:**
- **NG-1.** Deadlines for the scoring, controls, attack-tree, report and link stages (#468). This PRD's findings are added to #468, because its planned fix relies on the same watch. That includes the 10-minute limit, which may also stop a long scoring or controls batch in `claude -p`. Not tested here.
- **NG-2.** Stopping a stuck agent. tachi can't, so it may outlive the run. With `claude -p` the process then stays open until the agent returns or Claude Code stops it.
- **NG-3.** New deadline values, or a setting for them.
- **NG-4.** #469, #515 and any other change to `orchestrator.md`.

## 7. Constraints

- **Order.** Before #515 and the OpenClaw run. `/aod.define 515` may run while this is built, but its branch starts from this fix's merge.
- **Pinned text.** `test_contract_text_374.py`, `test_contract_text_488.py`, `test_tachi_stage.py` and `test_reassessment_pass.py` pin the watch's wording and behaviour. They change in the same commit as what they pin.
- **Permissions.** The orchestrator may run only the shipped scripts that its file names. The watch stays one of them, and no tool or permission is added.
- **Slice length.** Under 60 seconds (OQ-2).
- **Live runs** use the shipped install in a scratch project, not the main checkout. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` stays unset in the `claude -p` runs, because adopters have the default. Each run records that value, the Claude Code version, the model, the effort and how it was started.
- **The stuck agent** is a stand-in that stays blocked until the tester releases it. The method is shown to hold for 60 minutes on the current version before the live runs, because Feature 374's no longer works (Claude Code 2.1.332).
- **CI.** The offline gates in scratch clones come first. Two pushes are planned: after the review fixes, and after the fix wave if a shipped file changed.

## 8. Timeline and Milestones

**Planning 0.96 eng-days (floor 0.52, ceiling 2.00),** from branch to merge-ready, idle gaps excluded. One PR, `fix(503):`. The merge and the release follow.

| Wave | Work | Days |
|---|---|---|
| Plan | Spec, plan, tasks and sign-offs, the ADR amendment, three probes: the process's exit (OQ-4), the stand-in, and the new wait in a terminal | 0.20 |
| W0 | Branch, draft PR, pre-state gates | 0.02 |
| W1 | The watch, the orchestrator's wait, the main session's two rules, documents, tests | 0.14 |
| W2 | Offline gates, three reviews and their fixes, one push | 0.09 |
| W3 | Eight live runs and their reading | 0.28 |
| W4 | One fix wave and the runs it affects | 0.16 |
| W5 | Release notes, ready record | 0.06 |

| Date | Milestone |
|---|---|
| Wed 2026-12-30 | M-1 to M-6 confirmed (done). Probes done. Spec, plan and tasks signed off |
| Thu 2026-12-31 | W1 and W2, first push |
| 2027-01-01 to 01-03 | Holiday and weekend, nothing planned |
| Mon 2027-01-04 | W3. W4 starts |
| **Tue 2027-01-05** | **Merge-ready** |
| Wed 2027-01-06 | Merge and patch release. #515 starts its branch |
| Fri 2027-01-08 | Merge-ready at the ceiling, and M-5's date |

The projection is read after every wave against M-5's limits. First cuts, in order: SC-5 as a metric, SC-1's second run, then the planted re-assessment retry. The live-run set and the trip-wires are in the [feasibility check](../../../specs/503-wave-deadline/feasibility-check.md).

## 9. Risks

| ID | Risk | Mitigation |
|---|---|---|
| RK-1 | A deadline that works for the first time in `claude -p` cuts off a slow agent | FR-5, M-4 and SC-3. A cut-off agent is retried up to twice before a run fails |
| RK-2 | Every ordinary `claude -p` run changes from agents that block to agents in the background. A rare hang could be traded for early reports in normal runs | FR-6, and SC-7 with its merge rule |
| RK-3 | The orchestrator is a model, and may stop calling the watch or report early | SC-4 and SC-7 read every wave, and the text says when a wave is over |
| RK-4 | The probes had two agents and 20 seconds. Real waves have up to 16 long reports. One real run did take 14 reports together after a foreground wait of 90 seconds | SC-1 and SC-3 run the real orchestrator on real waves, before the merge |
| RK-5 | The new wait behaves differently in a terminal, where today's text works. Claude Code can move a foreground command of more than a minute to the background there when an agent reports | The slice stays under 60 seconds. The plan probes the design in a terminal before it fixes the text, and SC-2 |
| RK-6 | Claude Code changes how agents run again, and the deadline stops working silently | FR-2 relies on no default. The plan considers a cheap check that a finished wave was watched |

## 10. Questions

| ID | Question | Ruling |
|---|---|---|
| OQ-1 | How is one deadline kept across slices? | **The script keeps the start in a file** in the run's own plan directory, one start for each dispatch ID, or for each route in the re-assessment pass, with a route's retry under a name of its own, written once. A start time passed in by the model could be miscopied without an error (Architect) |
| OQ-2 | How long is a slice? | **Under 60 seconds, starting at 50.** That avoids the move to the background and the 2-minute limit on a foreground call. A full 90-minute wait is about 108 slices, about 30,000 tokens by the architect's estimate (Architect) |
| OQ-3 | Can one run plant a stuck agent in all three kinds of wave? | **Yes,** on the `arch-change` fixture, with a different agent for each kind (Team-lead) |
| OQ-4 | With an agent that never returns, when does the `claude -p` process exit at default settings? | Open. The plan's first probe answers it. If the process doesn't end by itself, US-1's third criterion and FR-9 come back to the maintainer before the plan is signed off (Architect) |
