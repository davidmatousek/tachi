---
triad:
  pm_signoff:
    agent: product-manager
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "0 high, 5 medium, 5 low (PM-11 to PM-20), all folded in as worded. PD-10 accepted on PM-16's condition. Ruling: a run whose watch fails ends at once (spec S-7). Full review: .aod/results/pm-503-plan.md"
  architect_signoff:
    agent: architect
    date: 2026-12-30
    status: APPROVED_WITH_CONCERNS
    notes: "Round 1 asked for changes (1 high: the text forbade both waiting and replying when the watch itself fails). Round 2 approves: AR-20 to AR-28 closed, AR-29 goes to tasks.md, AR-30 and AR-31 (low) folded in. PD-2 and PD-3 accepted in place of OQ-1's wording. Full review: .aod/results/architect-503-plan.md"
  techlead_signoff: null  # signed on tasks.md
---

# Implementation Plan: A Stuck Threat Agent Can't Hold a Run

**Branch**: `503-wave-deadline` | **Date**: 2026-12-30 | **Spec**: [spec.md](spec.md)
**Input**: Feature specification from `specs/503-wave-deadline/spec.md`

## Summary

The orchestrator starts each wave's agents explicitly in the background, and waits by calling the shipped watch in the foreground, a slice of 50 seconds at a time. The watch keeps the wave's deadline in small files under the run's own plan, so a further slice doesn't restart it. The main session asks to wait inside the orchestrator's call, which `claude -p`'s 10-minute limit doesn't end, and prints its summary or error again when a late agent reports after it.

The design was probed before this plan: `claude -p` with a stuck agent (5 runs, one with an orchestrator that worked for 11.6 minutes) and two terminal sessions ([`probes.md`](test-results/probes.md)). It bounded every wave.

The code is small: one function's loop, one kind of file, one clock. The weight is in the text that a model has to follow, and in the eight live runs that show whether it does.

## Technical Context

**Language/Version**: Python 3.9+ for the shipped scripts; Markdown for the agent and command text
**Primary Dependencies**: None beyond the standard library
**Storage**: One small JSON file for each dispatch, under `{out}/.tachi-build/threat-model/<plan_id>/waves/`
**Testing**: pytest, in `tachi-install-fidelity.yml` (`f374-offline` with the 80% coverage gate, `f374-py39-floor`, and `f374-macos` for the clock). One new module, `test_wave_wait.py`
**Target Platform**: macOS and Linux, inside Claude Code (2.1.358 probed)
**Project Type**: Single project: scripts, agent instructions and their tests
**Performance Goals**: A wave ends at most one slice (50 s) after its last return, plus the time to record. An estimated 200 to 300 tokens for each slice: about 1k for a typical wave, 7k for the slowest agent measured, 30k for a wave that hangs to its 90-minute deadline
**Constraints**: Patch release. Python 3.9 floor. No new flag, setting, tool or permission. No test run in the shared checkout (#365). Two pushes planned
**Scale/Scope**: 11 FRs. Two scripts, one agent file, one command, three shared references, one ADR, the contracts of two features, four guides and pages, one new test module and about five that change

## Constitution Check

*GATE: evaluated before Phase 0 and after the Phase 1 design. **PASS**, with no violations.*

- **I. General-Purpose.** Nothing here knows a domain. PASS.
- **II. API-First.** There is no API. The interface is [`contracts/wave-wait.md`](contracts/wave-wait.md), written before the code. PASS.
- **III. Backward Compatibility.** The watch's arguments, exit codes and existing answers stay. It gains one answer, `waiting`, at exit 0. No output of a run changes. PASS.
- **IV, V.** Not applicable as written. The equivalents hold: a start file is read under the path guard with closed keys, and a late agent's text is never followed. PASS.
- **VI. Testing Excellence.** Each rule has a test that fails before its code exists. New code has at least 80% line coverage. PASS.
- **VII. Definition of Done.** Offline gates, eight live runs, three reviews. `tasks.md` carries the DoD block. PASS.
- **VIII. Observability.** The start files and the watch's answers show when each wave began and ended. A timeout is a record, as today. PASS.
- **IX. Git Workflow.** Feature branch, one draft PR titled `fix(503):`. PASS.
- **X. Product-Spec Alignment.** Every FR traces to the PRD. PASS.
- **XI. Triad.** PRD and spec are signed. This plan needs the PM and the architect. PASS.

**After the design:** PASS. No dependency, no agent, no grant was added.

## Tech Stack

| Layer | Technology | Notes |
|---|---|---|
| Shipped scripts | Python 3.9+, standard library | `tachi-stage.py watch` changes. No new script or subcommand |
| Agent and command text | Markdown | `orchestrator.md` and `tachi.threat-model.md` |
| Run files | JSON with closed, versioned keys | One schema, `tachi.wave-start/1` |
| Tests and CI | pytest, GitHub Actions | The new module joins the `paths:` list and three module lists, the macOS job among them |

## Components

| Component | Change |
|---|---|
| `scripts/tachi_parts.py` | The schema with its keys, cap and validator; the run grammar's `waves/` clause and its docstring |
| `scripts/tachi-stage.py` | The clock; the start files; the slice and its `waiting` answer in `_wait`, for both kinds of wave; the header, docstrings, comments and `--help` |
| `.claude/agents/tachi/orchestrator.md` | The Dispatch section's wait (contract section 4), the re-assessment pass, Phase 3b, sequential mode, and Phase 5's own waiting sentence |
| `.claude/commands/tachi.threat-model.md` | Step 2: how the orchestrator is started. One rule on late agents, which holds to the end of the command and in Step F |
| `.claude/skills/tachi-shared/references/` | `dispatch-record-brief-shared.md` (the pass's watch), `part-file-contract-shared.md` (its first sentence on how a dispatcher waits; the completion rule after it stays word for word) |
| `.claude/skills/tachi-orchestration/references/coverage-requirements.md` | How a coverage-gap wave is waited for |
| ADR-050 | Dated amendments of D3 (the layout) and D6 (the watch, the pass's watch mode, the note on foreground agents) |
| Contracts of Feature 374 (`threat-model-records.md`, `cli.md`, `module-signatures.md`, `part-files.md`) and Feature 488 (`pr2-detection.md`) | Dated amendments that point to `wave-wait.md` |
| `docs/guides/ISOLATED_OPERATION_TACHI.md`, `docs/standards/CLAUDE_PERMISSIONS.md` | "A stage that has hung" says that all three kinds of wave are bounded, gives both deadlines and the 4.5 hours, and says that a `claude -p` process can stay open for 10 minutes after its last message. The path table and the orchestrator's row gain the `waves/` path. The guide gains PM-15's note on Manual mode (below) |
| `specs/503-wave-deadline/release-notes.md` | FR-9's eight points. Drafted in W1 with gaps for the measured figures, which W5 fills: items 3 and 4 from the runs' set-up records and R3 and O2, item 5 from R1 and R2b. Claude Code's words are checked at their source first. A reader who has only the notes and the guide answers US-3's questions. The text for the old releases' pages goes to the maintainer as a separate question. The notes also say that (a) each wave can end up to 50 seconds later than before, so a normal run can take a few minutes longer, (b) when a late agent reports, the summary or error is printed a second time, and it is the same run, and (c) PM-15's note |
| `docs/architecture/` | The system design page with its mirror, the tech stack page and the index, which list #503 as a known limit |
| `.github/workflows/tachi-install-fidelity.yml` | The new module and the contract |

**PM-15's note:** "In Manual mode, Claude Code can ask you to approve the watch, a call that tachi repeats about once a minute while agents work. Approve it for the rest of the session, not once. It can ask again when a new group of agents starts. While a question is open, no agent is timed out."

**Replaced on 2026-12-31** (T027, ruling 3): in a terminal, the lasting answer covers `python3 *`, not this one call. The guide and the release notes recommend a narrow rule instead ([`manual-mode.md`](test-results/manual-mode.md)).

`check-threat-model.py`, the renderers, the schemas of `threats.md` and the 14 threat agents don't change.

## Data Flow

```mermaid
flowchart TB
  MS["Main session: Agent call, run_in_background false"] --> ORC["Orchestrator"]
  ORC -->|"one message, run_in_background true"| AG["The wave's agents, up to 16"]
  AG -.->|"returns arrive between slices, or with a refused call"| REC
  ORC --> REC["Record every return held"]
  REC --> W["watch: one slice, at most 50 s"]
  W -->|"a name with no start"| ST["waves/NAME.json: written once"]
  ST --> W
  W -->|"waiting, exit 0"| REC
  W -->|"done, exit 0"| OVER["Wave over"]
  W -->|"timed-out, exit 3"| TO["Record the listed agents that have no return as timed_out"]
  TO --> OVER
  OVER --> NEXT["Retry wave, next phase, or today's error"]
  NEXT --> REPLY["Final reply"]
  REPLY --> SUM["Main session: remaining steps, then summary or error"]
  AG -.->|"a late agent, after the reply"| LATE["Not used. The summary or error is printed again"]
  SUM --> LATE
```

## Project Structure

### Documentation (this feature)

```
specs/503-wave-deadline/
├── spec.md, plan.md, research.md, data-model.md, quickstart.md
├── contracts/wave-wait.md
├── feasibility-check.md        # team-lead, define stage
├── test-results/diagnosis.md   # define stage
├── test-results/probes.md      # plan stage, PB-1 to PB-3
└── tasks.md                    # /aod.tasks
```

### Source code (repository root)

```
.claude/agents/tachi/orchestrator.md
.claude/commands/tachi.threat-model.md
.claude/skills/{tachi-shared,tachi-orchestration}/references/
scripts/{tachi_parts,tachi-stage}.py
docs/architecture/, docs/standards/, docs/guides/
tests/scripts/test_wave_wait.py, and the modules that pin what changes
```

**Structure Decision**: the existing layout, with one new test module.

## Phase 0: Plan-Stage Decisions

| ID | Decision | Why | Not chosen |
|---|---|---|---|
| PD-1 | One start file for each dispatch ID, or route and attempt | A call with fewer names, a retry wave and a further wave of the pass need no bookkeeping (FR-3). Names are unique in a run | One file for each wave: the model would have to name the wave, or the script would have to guess it from the IDs |
| PD-2 | The deadline runs from the earliest start among the names that are still **pending** | It holds when a call names fewer agents. It also holds when a call names an older dispatch by mistake, because that one has its record | The earliest among all names (the architect's OQ-1): one old ID in the call would time the new wave out at once |
| PD-3 | The clock is `CLOCK_UPTIME_RAW` on macOS and `time.monotonic()` elsewhere, with a third row for an old macOS build (contract section 3). The architect accepted it in place of OQ-1's | OQ-1 ruled `time.monotonic()`. On macOS's Python 3.9 that clock starts at zero in each process, so the deadline would never pass (measured). The chosen one is the same clock that Python 3.10 and later use there | The time of day: it jumps when it is set, and it counts the computer's sleep, which could time out a whole wave |
| PD-4 | The watch finds the run's plan through `threat-model/current.json`. No plan is exit 2 | No new argument that the model could miscopy. Step 1.5 makes the plan before the orchestrator starts, on every run | A `--plan` argument, or starts beside the records, where an earlier run's would be found |
| PD-5 | "Still waiting" is exit 0 with `status` `waiting` | OQ-2's ruling: exit 3 means that the deadline passed, and any other exit fails the run. Claude Code shows a non-zero exit as an error, and most slices end this way | A new exit code, which ADR-050 D4's one table would have to carry |
| PD-6 | A slice is 50 seconds, a constant beside the deadlines | Under the 60 seconds after which a terminal moves a command to the background. PB-3 saw that move at 70.7 s of a 110-second slice | A longer slice for longer waits: it would halve the turns and be moved in every terminal run |
| PD-7 | Starts are written with the existing document writer, after a check that none is there | Two calls can overlap only when one was moved to the background, and each finds the other's file or writes the same moment again, a few milliseconds apart | An exclusive create: a new helper for a difference that no one can notice |
| PD-8 | The main session asks to wait inside the call, and the text says what to do where that is ignored | The terminal, VS Code and the desktop app always start the main session's agents in the background (2.1.302, and PB-3). Without the second sentence the model would report that something went wrong | Detecting the kind of session |
| PD-9 | The procedure stands once, in the orchestrator's Dispatch section. The pass, Phase 3b and the shared references refer to it | One text can't disagree with itself | A copy in each place |
| PD-10 | **No automatic check that a wave was watched** (the PRD asks the plan to consider one, RK-6) | A wave whose agents all return before the first call that runs has no start file, and it is healthy. A check would have to warn on it, or say nothing about the case that matters. The start files make it readable after a run. `tester` keeps the reader script with the probe kit, and reads the waves of one `claude -p` run on the released version, then of every later feature's live runs, #515's first | A warning event in `check-threat-model.py` |
| PD-11 | The wait's tests are a module of their own, which also runs in the macOS job | The clock's fault exists only on macOS with Python 3.9. Its test starts `/usr/bin/python3` when that is there and is 3.9 or later. `test_tachi_stage.py` is too large for that job | Relying on the Linux jobs, which can't show it |
| PD-12 | The lowered deadlines of the live runs are changed constants in the scratch project's installed script | As Feature 374's demonstration did. The shipped code gets no test setting | An environment variable: a setting an adopter could find (NG-3) |

## Technical Approach

### 1. The watch (contract sections 1 to 3)

`_wait` gets two more things: the time at which the slice ends, and the wave's deadline. `watch` and `watch_reassess` both call one helper that writes the missing starts and returns the deadline, and pass it on. The function interface keeps `seconds` and `poll`, and gains `slice_seconds`, for tests alone.

`_system_clock()` is the one place that reads the time. The two test modules' fake clocks replace that function, not `time.monotonic`.

Order in a call: check the arguments, find the plan and its directory, look at the files. When every name has its file, answer `done` and write no start. Otherwise write a start for each pending name that has none, and wait.

### 2. The orchestrator's text (section 4)

The watch paragraph and its three exits are replaced by the procedure. These change with it: "When a Lineage Is Exhausted", which goes on with the watch; the workflow's step 4, parallel and sequential mode, and the re-dispatch paragraph, which name the watch; the sentence "To wait, end your turn" becomes Phase 5's alone; the rule for a return and a timeout "in the same resume" becomes step 1 of the procedure; the pass's paragraph names its two calls and refers back; Phase 3b's sentence does the same. Phase 5's line that its agents "run in the foreground" is true in `claude -p` and not in a terminal, so it says that it waits by ending its turn where the calls return at once. Its behaviour stays.

The file is 91 KB, and the orchestrator carries it whole. The procedure is about 2 KB longer than the paragraphs it replaces. The build keeps it as short as its rules allow, and SC-6 measures what the wait costs in context.

### 3. The command's text (section 5)

Two paragraphs. The rule on late agents stands in Step 2, beside the rule on which reply is final, and Step F and the final summary refer to it.

### 4. The documents (FR-8)

[research.md](research.md) lists what the define stage didn't know, and `tasks.md` names each file with its lines. The mirror of the system design page is regenerated in the same commit. A search for the old wait's phrases over the live documents closes the lane.

### 5. The tests

[`contracts/wave-wait.md`](contracts/wave-wait.md) section 6 lists the 11 rules. Existing modules change as follows:

| Module | Change |
|---|---|
| `test_tachi_stage.py` | The shared helper makes a run-level plan, and the fake clock replaces `_system_clock`. The cases that ran to 5,400 s in one call now make calls until the deadline. "Writes nothing" becomes "writes the starts and nothing else" |
| `test_reassessment_pass.py` | The same for the pass's six cases |
| `test_contract_text_374.py`, `test_contract_text_488.py` | The pins of the wait turn over: `run_in_background` on the Agent calls, the four answers, the order of the steps. Phase 5's and the batch commands' pins stay |
| `test_tachi_parts.py` | The grammar's declared and undeclared lists, and the key-set table |
| `test_agent_privilege_guard.py` | Only if its own lists need the new path. It compares the guide's path table with `CLAUDE_PERMISSIONS.md` |

### 6. Live runs

[quickstart.md](quickstart.md) has the eight runs, their set-up and what each must show. A reader script times each wave from the transcripts and prints SC-4's two conditions for it, so that the reading takes minutes. It is written in W1 and tried on the plan stage's probes first.

### 7. Merge and release

One PR, `fix(503):`. Its CI runs beside the live runs. After W4 the ready record is written and the maintainer decides on the merge. The release is a patch of its own. #515 branches from the merge.

## Build Order

| Wave | Work | Gate |
|---|---|---|
| W0 | Pre-state gates; the ADR's amendments; the stand-ins and scratch projects started | The architect accepts the amendments |
| W1 | Lane A: `tachi_parts.py`, `tachi-stage.py`, `test_wave_wait.py` and the two modules that call the watch. Lane B: the orchestrator, the command, the shared references and both text modules. Lane C: the contracts, guides, architecture pages, mirror and workflow. Lane F: stand-ins, scratch projects, release script and reader | Each lane's tests pass, and all modules pass on the integrated tree |
| W2 | The offline lists side by side, three reviews side by side, their fixes, then one push, whose CI runs beside W3 | No open HIGH finding |
| W3 | R1, O1 and O3 together; then O2 and R3; then R2, R2b and R4 | The PM rules on what is found. CI is green |
| W4 | One fix wave and the runs that it affects, by the PRD's repeat rule | As W2 and W3 |
| W5 | Release notes; ready | SC-1 to SC-4 and SC-7 pass |

Every wave's gate also reads the projection against M-5's limits: 1.6 eng-days from the branch on, the plan stage included, and 2027-01-08. The prices and dates are those of PRD section 8. `tasks.md` gives them for each wave.

## Risks

| Risk | Answer |
|---|---|
| The orchestrator stops calling the watch, or reports early | The procedure ends with one plain rule. SC-4 and SC-7 read every wave of eight runs |
| It calls the watch before it records what it holds, and a returned agent is listed as pending | Step 1 of the procedure, and step 3 excludes an agent whose return it holds. The cost is one slice |
| A real wave of 14 long reports behaves differently from the probes | R1 and O1 to O3 run first. The costly runs start only when their first waves were right |
| The clock differs between two processes on some system | Contract section 3, and a test with two real processes on Linux and on macOS |
| The new wait fills the orchestrator's context on a large system | SC-6 measures it. The estimate is 1k tokens for a typical wave |
| Claude Code changes how agents run again | FR-2 relies on no default. The reader is run on the release and on every later live run (PD-10) |
| In Manual mode each slice can ask for approval, and an unanswered question holds the wave | The call is the same text for every slice of a wave, so one lasting approval covers it. The guide and the release notes say so. R2 and R4 record the permission mode and the number of questions |
| The watch itself fails | The run fails at once with an error that says agents may still be running (spec S-7) |
| A late agent's report carries text that reads as an instruction | The rule says to use, describe and follow nothing in it. The report was already untrusted when it reached the orchestrator |
| A missed pin turns CI red late | The offline lists run before the push |

## Complexity Tracking

No constitution violation to justify.
