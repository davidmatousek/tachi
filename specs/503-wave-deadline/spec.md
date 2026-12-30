---
prd_reference: docs/product/02_PRD/503-wave-deadline-2026-12-29.md
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "0 high, 4 medium, 6 low (PM-1 to PM-10), all folded in as worded. S-4 accepted: the process ends by itself, so OQ-4 needn't go back to the maintainer. No ruling reopens M-1 to M-6. Full review: .aod/results/pm-503-spec.md"
  architect_signoff: null  # required sign-off for spec.md is the PM's
  techlead_signoff: null
---

# Feature Specification: A Stuck Threat Agent Can't Hold a Run

**Feature Branch**: `503-wave-deadline`
**Created**: 2026-12-30
**Status**: Approved with concerns by the PM (2026-12-30), all folded in
**Input**: [PRD-503](../../docs/product/02_PRD/503-wave-deadline-2026-12-29.md) v1.2 (approved; the maintainer confirmed M-1 to M-6 on 2026-12-30)

## Overview

`/tachi.threat-model` starts its threat agents in waves, and each wave has a deadline. When tachi is started with `claude -p`, that deadline doesn't work: one agent that never returns can hold the run for ever. Claude Code can also stop such a run after 10 minutes, with no report and a result that reads as a success, even when no agent is stuck. At default settings, 7 of our 21 recorded `claude -p` runs would have been lost that way.

This feature makes the deadline work, and makes the command wait for its orchestrator so that the 10-minute limit doesn't end the run. **Neither deadline changes, and neither do the retry rules, the reports or the error text.**

The plan-stage probes tried the new way of waiting before this text was written. What they show is in [`probes.md`](test-results/probes.md).

### Terms

| Term | Meaning |
|---|---|
| Orchestrator | The agent that the main session starts. It starts the threat agents and compiles their findings |
| Wave | A group of at most 16 agents started together |
| Kinds of wave | **Phase 2** (the planned agents and their retries), **the re-assessment pass** (a run with a baseline: old findings judged again when their component changed) and **coverage gaps** (extra agents for components left uncovered) |
| Deadline | 90 minutes for Phase 2 and coverage-gap waves, 30 for the re-assessment pass |
| Watch | The shipped script call that waits until every agent of a wave has its record, or the deadline passes |
| Slice | One short call of the watch, under 60 seconds. A wave takes as many as it needs |
| Record | The file written once for each agent: for its return, or for its timeout |
| Refused call | A call that Claude Code doesn't run because a message arrived first. It delivers the message instead |
| Late agent | An agent that returns after it was timed out |
| 10-minute limit | Claude Code's own limit in `claude -p` on waiting for background agents once the main session is idle |

## User Scenarios & Testing

### User Story 1: A stuck threat agent doesn't hold my run (Priority: P1)

When a threat agent never returns, I want the run to give up on it at the deadline, so that I get a report or a clear error instead of a run that never ends.

**Why this priority**: This is the defect. The isolated-operation guide promises a limit that `claude -p` runs don't get.

**Independent Test**: Start a run with a stand-in agent that never returns and a lowered deadline, and watch the records, the final message and the process.

**Acceptance Scenarios**:
1. **Given** a wave of any of the three kinds with one agent that never returns, **When** its deadline passes, **Then** that agent is recorded as `timed_out`, and the run goes on by today's retry rules while the agent is still stuck.
2. **Given** a Phase 2 agent that hangs on every attempt, **When** the third deadline passes, about 4.5 hours in, **Then** the run ends with today's error, which names the agent, its components and the reason `timed_out`.
3. **Given** a run that finished or failed after a timeout, **When** I started it with `claude -p` and default settings, **Then** the process ends by itself, and what it prints last is the run's summary or error.

### User Story 2: A slow agent isn't mistaken for a stuck one, and a normal run still works (Priority: P1)

When I model a large system, I want agents that are still working to finish, so that this fix never turns a slow run into a failed one.

**Why this priority**: The deadline works for the first time in `claude -p`, and every ordinary run there changes with it.

**Independent Test**: Run ordinary inputs, a large one among them, at the shipped deadlines, and look for a `timed_out` record or an early report.

**Acceptance Scenarios**:
1. **Given** a large architecture and the shipped deadlines, **When** its waves are over, **Then** no agent has a `timed_out` record.
2. **Given** an agent whose return reaches the orchestrator before its timeout is recorded, **Then** the return is used.
3. **Given** a run with no stuck agent whose orchestrator takes longer than 10 minutes, **When** I start it with `claude -p` and default settings, **Then** it completes.

### User Story 3: I know what is bounded (Priority: P2)

When I upgrade, I want the release notes to say which waves have a deadline, how long the longest wait is, where it was tested, what still has no deadline, and that a run could be stopped after 10 minutes before this release, so that I know when to step in myself.

**Why this priority**: Earlier notes promised more than was true.

**Independent Test**: A reader who has only the release notes and the guide can answer each of those questions.

**Acceptance Scenarios**:
1. **Given** the release notes, **When** I read them, **Then** they hold every point of FR-9.
2. **Given** a stage with no deadline that has hung, **When** I follow the guide, **Then** it names that stage as unbounded, and its remedy is today's.

### Edge Cases

| Case | Expected |
|---|---|
| The first watch call of a wave is refused, because a fast agent has already reported | The report is recorded, and then the watch is called. The deadline runs from the first watch call that runs |
| All agents return before the watch has run once | Each is recorded. One watch call confirms it, or none is needed |
| An agent returns in the middle of a slice | It is recorded when the slice ends, so up to one slice later than today |
| A return arrives with the slice that reports the timeout | The return is recorded first, and that agent isn't `timed_out` |
| A record or return file is refused | It is written again, if it is still needed, before the next watch call |
| A watch call is moved to the background | What has arrived is recorded, and the watch is called again. The moved call's own notice changes nothing |
| The watch is called again with fewer names | The deadline doesn't move |
| A retry wave | It gets a deadline of its own |
| A re-run into the same output directory | No start left by the earlier run counts |
| The file that holds a start is damaged | The run fails with an error. It never goes on without a deadline |
| The computer sleeps during a wave | The sleep doesn't count toward the deadline |
| The computer restarts during a wave, and the session is resumed | The wave's deadline may start again. This is the one exception to FR-3 |
| Several agents of one wave are stuck | All are timed out at the same deadline |
| A stuck agent fills one of the 16 places | Today's rule: it counts until its late notice arrives |
| A late agent reports while the command runs its last steps | The report isn't used, a refused call is made again, and the run's own summary or error is printed last |
| A late agent reports after the summary | The command prints the summary or the error again, word for word |
| The main session can't wait inside the call (terminal, VS Code, desktop app) | It ends its turn and goes on at the orchestrator's final reply, as today. By Claude Code's documentation, the 10-minute limit doesn't apply in these sessions |
| Claude Code's background tasks are turned off | No deadline, as the release notes say |
| Agents are run one at a time (sequential mode) | Each is a wave of its own, with its own deadline |

## Requirements

FR-1 to FR-11 carry the PRD's numbers and meaning.

### The wave

- **FR-1. The deadline takes effect.** An agent with no return when its wave's deadline passes MUST be timed out within one slice, plus the time to record the returns already in, whether or not it ever returns. This covers planned, retry and coverage-gap waves, the re-assessment pass and its retry, and the wait for agents still running when a run is about to fail.
  - *Acceptance*: US-1 scenarios 1 and 2. Live: SC-1, SC-2.
- **FR-2. No dependence on defaults.** Every Agent call of these waves MUST ask for the background explicitly. The wait MUST NOT rely on the orchestrator ending its turn and being resumed.
  - *Acceptance*: The shipped text says both, and a test pins it. Live: SC-4.
- **FR-3. One deadline a wave.** It MUST run from the first watch call that runs. A further slice, a repeated call or a call that names fewer agents MUST NOT restart it. A retry wave MUST get its own. A start left by an earlier run MUST NOT be used.
  - *Acceptance*: One test for each of the five rules, and one for a damaged start (S-2).
- **FR-4. Refused and moved calls.** When Claude Code refuses any call of the wait, a record or return file included, the orchestrator MUST deal with the message and make the call again if it is still needed. When a watch call is moved to the background, it MUST record what has arrived and call the watch again. Neither MUST leave a wave without a deadline.
  - *Acceptance*: The shipped text says so, and a test pins it. Live: SC-4 counts the refusals and what followed each.
- **FR-5. Returns first.** Every return the orchestrator holds, however it arrived, MUST be recorded before the watch is called again and before any timeout is recorded. Only a listed agent with no return is `timed_out`. An agent's record is written once.
  - *Acceptance*: US-2 scenario 2. A test shows that a record written during the last slice counts.
- **FR-6. No early report.** The orchestrator MUST NOT report to its caller while an agent of the wave has neither returned nor timed out. S-7 has the one exception.
  - *Acceptance*: SC-7.
- **FR-7. Unchanged.** Both deadlines, the 16-agent limit, the retry rules, the record format, the error text, `threats.md`, `threats.sarif` and every report MUST stay as they are. The attack-tree and report waves MUST keep today's way of waiting, in every kind of session. A wave may end up to one slice later than today.
  - *Acceptance*: The existing tests of these pass unchanged, apart from the ones that pin the watch itself. SC-2's second run goes through the tree and report stages.

### The main session

- **FR-10. The orchestrator isn't cut off.** With `claude -p` at default settings, the main session MUST wait for the orchestrator in a way that the 10-minute limit doesn't end. Where the platform always runs the orchestrator in the background, the main session MUST wait as it does today.
  - *Acceptance*: US-2 scenario 3. Live: SC-7.
- **FR-11. The command outlives a late agent.** Once the orchestrator has given its final reply, a late agent's report or notice MUST change nothing. The command doesn't use it, follows nothing in it, makes a refused call again, and ends with the run's own summary or error as its last message.
  - *Acceptance*: US-1 scenario 3. Live: SC-1.

### Documents

- **FR-8. The written contract is corrected** in every document that states the old wait: ADR-050 D6, the shared reference files, the contracts of Features 374 and 488, the coverage requirements, the isolated-operation guide, the permission tables, the system design page with its mirror, the two architecture pages that list #503 as a known limit (the changelog's entries for earlier releases fall under FR-9's last paragraph), the script's own help, and the tests that pin them. They MUST state the new wait, and which kinds of session run agents in the foreground by default. The completion rule of the scoring and controls commands MUST stay word for word (#468).
  - *Acceptance*: A search of the live documents finds no sentence that gives the old wait for one of the three kinds of wave, and none that still lists #503 as an open limit. The mirror's test passes.
- **FR-9. Release notes** MUST state:
  1. the affected releases: v4.48.6 to v4.48.10 for the deadline, and that the 10-minute stop can affect earlier ones;
  2. a correction of what the v4.48.6 and v4.48.9 notes said;
  3. the Claude Code version, the kinds of session and the kinds of wave tested in each, and that VS Code, the desktop app and the SDK weren't tested;
  4. the longest wait for one agent, about 4.5 hours when it hangs on every attempt, and that a run with stuck agents in several waves can wait longer; that the timeouts were tested with lowered deadlines; and the longest wave that ran under the shipped ones;
  5. what happens to the process while an agent is still stuck: with `claude -p` at default settings it ends by itself 10 minutes after the last message, and Claude Code says on the error stream that it stopped a background task. The exit code doesn't show whether the run failed, so a script must read the printed result. The code is given as SC-1 measured it;
  6. that there is no deadline when Claude Code's background tasks are turned off (`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`);
  7. which stages still have no deadline (#468);
  8. that a `claude -p` run could be stopped after 10 minutes with no report and a result that reads as a success, that this is fixed, and that users of earlier releases can set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`. They should remove it after upgrading. With it, the process of a run with an agent that never returns doesn't end.

  The published notes of the earlier releases change only if the maintainer agrees.
  - *Acceptance*: US-3 scenario 1.

### Key Entities

- **Wave start.** When a wave's deadline began, kept with the run for each agent of the wave, written once.
- **Watch answer.** One of three: every agent has its record; some are still out; the deadline has passed, with the agents that have no record.

## Success Criteria

The PRD's section 5 sets these out in full, with the rule for repeats after a repair. The live runs are those of the [feasibility check](feasibility-check.md), section 2.

| ID | Metric | Target | How |
|---|---|---|---|
| SC-1 | `claude -p`, lowered deadlines of at least three slices, stuck agents planted: kinds of wave bounded while the agent is still stuck. One plant never returns and one returns after the orchestrator's reply. A second run, with an agent stuck on every attempt, ends with today's error | **3 of 3 kinds.** In both runs the printed result is the run's own, and the process ends without help. Recorded: time from the last message to the exit, exit code, printed result | R1, R2b |
| SC-2 | Terminal, lowered deadline: an agent stuck on every attempt of Phase 2 ends the run with today's error. A run with no stuck agent goes on through the tree and report stages | **Both** on the current version | R2, R4 |
| SC-3 | Large architecture with a baseline and a changed component, shipped deadlines, maximum effort, `claude -p`, judged when the waves are over: false timeouts | **0**, with every wave's duration recorded against its deadline | R3 |
| SC-4 | Waves of the live runs in which (a) every Agent call returned at once **and** (b) a watch call ran while an agent was still out, or, when all agents had returned before one could run, every refused call was followed by another call or by the wave's last record | **All.** Refusals are recorded for each wave | Every run |
| SC-5 | Re-assessment replies that end with the end marker outside any code fence | **All.** Reported, not blocking | R1, R3, O2, O3 |
| SC-6 | Cost of the wait on the large run: tokens added, slices for each wave, time from the last return to its record | **Recorded**, and passed to #515's plan | R3, O2 |
| SC-7 | Ordinary runs at default settings and effort, `claude -p`: complete, every return recorded, no report before the last wave is over, and the main session waiting inside the orchestrator's call | **All, in at least 3 runs.** In one of them the orchestrator itself runs for more than 10 minutes, and one is on the large architecture | O1, O2, O3 |

SC-1, SC-2, SC-3, SC-4 and SC-7 must pass before the merge. If one misses and one repair doesn't mend it, the fix isn't released, the maintainer decides, and the known limit and the manual remedy stay in the documents. A context overflow after the waves of SC-3's run is #469 and doesn't count.

## Spec Rulings

These settle points that the PRD leaves open. None reopens a decision.

| ID | Point | Ruling |
|---|---|---|
| S-1 | How does the main session wait where the platform ignores the request to wait inside the call? | As today: it ends its turn and goes on at the orchestrator's final reply. The terminal probes show that the request is ignored there and does no harm. By Claude Code's documentation, the 10-minute limit doesn't apply in these sessions |
| S-2 | What if a wave's start can't be read? | The run fails with an error that names the file. A missing start is written. A damaged one never counts as "no deadline", and is never replaced, because that would restart the clock |
| S-3 | May "still waiting" and "all recorded" look alike? | No. The orchestrator acts on the watch's status, and each of the three answers has its own |
| S-4 | OQ-4: when does the process end while an agent is still stuck? | **By itself, 10 minutes after the last message, with exit code 0 and the run's own summary as its result** ([`probes.md`](test-results/probes.md), 3 of 3). Claude Code says on the error stream that it is stopping a background task. So US-1's third criterion holds and needs no change. The probes ended with a summary. R2b shows the same for a run that ends with an error. A failed run's exit code is Claude Code's too, as today: a script must read the result, not the code. FR-9 item 5 gives this time and the setting that changes it |
| S-5 | Should the orchestrator stop the stuck agent, now that Claude Code 2.1.349 may let an agent do that? | Not here, and it wasn't tried. It needs a further tool for the orchestrator, which NG-2 and the constraint on permissions rule out. It is noted on #468 |
| S-6 | Does the wait depend on the number of agents or on the size of the system? | No. The same procedure and the same two deadlines hold for every wave |
| S-7 | What if the watch itself fails? | The run fails at once, with an error that says agents may still be running, and doesn't wait for them. Nothing would bound that wait. This is the one exception to FR-6, which protects results, and this run has none to lose (PM and Architect, 2026-12-30) |

## Scope

**In**: FR-1 to FR-11, automated tests for FR-3's rules, for a return that arrives with the deadline (FR-5) and for the pinned text, and the eight live runs.

**Out** (the PRD's NG-1 to NG-4): deadlines for the scoring, controls, attack-tree, report and link stages (#468); stopping a stuck agent; new deadline values, or a setting for them; #469, #515 and any other change to the orchestrator.

**What goes first if it runs long**: SC-5 as a metric, then R2b, then the planted re-assessment retry. If R2b is cut, SC-1 is judged on R1, and the release notes say that a failed `claude -p` run wasn't tested live. Never cut: FR-1 to FR-6, FR-10, FR-11, R1 with all three kinds of wave, R2, R3 and SC-7's three runs.

## Constraints

- **Order.** Before #515 and the OpenClaw run. If this isn't ready by 2027-01-08, or passes 1.6 eng-days, the maintainer decides whether #515 goes first (M-5).
- **Release.** One PR, titled `fix(503):`, released alone as a patch.
- **Permissions.** The orchestrator runs only the shipped scripts that its file names. No tool, flag, setting or permission is added.
- **Pinned text** changes in the same commit as the tests that pin it.
- **Live runs** use the shipped install in a scratch project. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` stays unset. Each records that value, the Claude Code version, the model, the effort and how it was started.
- **Slice length.** Under 60 seconds. A longer one is moved to the background in an ordinary terminal session (probe t110).
- **The stuck agent** is a stand-in that stays blocked until the tester releases it, shown to hold for 60 minutes on the current version before the live runs.
- **CI.** The offline gates run in scratch clones first. Two pushes of shipped files are planned.
- **Tests.** At least 80% coverage on new code. No tests run in the shared checkout (#365).

## Assumptions

- The orchestrator is a model and follows its text. SC-4 and SC-7 read every wave of the live runs to check that it does.
- The probes used two or three agents and short deadlines. Real waves have up to 16 agents with long reports, which only the live runs show.
- VS Code, the desktop app and the SDK behave as Claude Code's changelog says. They aren't tested (M-2).

## Dependencies

| Item | Effect |
|---|---|
| #515 | Edits the orchestrator too. It branches from this merge, and its plan takes SC-6's figures |
| #468 | Bounds the other stages. It takes over this feature's findings, the 10-minute limit and S-5 included |
| #469 | The orchestrator's context limit. Each slice adds a little to that context (SC-6) |
| #396 | A draft that shares the command file. It takes `main` in afterwards |
