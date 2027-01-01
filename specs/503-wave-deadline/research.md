# Research Summary: A Stuck Threat Agent Can't Hold a Run

**Date**: 2026-12-30 · **For**: [spec.md](spec.md), [plan.md](plan.md) · **Earlier evidence**: [diagnosis.md](test-results/diagnosis.md) · **Plan-stage probes**: [probes.md](test-results/probes.md)

## Knowledge base findings

| Entry ([INSTITUTIONAL_KNOWLEDGE.md](../../docs/INSTITUTIONAL_KNOWLEDGE.md)) | Lesson | Used here |
|---|---|---|
| 30 (F-502) | Reproduce a defect before you script its rule: the written rule may be the cause | The issue's own fix was tried first, and it doesn't bound a wave |
| 25 (F-391) | Try the failure signals on purpose | Stand-ins that never return, in all three kinds of wave |
| 28 (F-374) | The last live run is a test. Plan a priced fix wave after it | W4 |
| 31 (F-511) | Read what the live run writes, not only its pass marks | SC-4 is read from the transcripts, wave by wave |
| 1 (F-248) | An edit to a mirrored page regenerates its mirror in the same commit | The system design page |

## Platform facts (Claude Code documentation and changelog)

| Fact | Source | What follows |
|---|---|---|
| The limit on background work in `claude -p` is 10 minutes "after Claude's most recent turn", and partial results are discarded. It applies to idle waiting, after the final turn | [headless](https://code.claude.com/docs/en/headless.md), [environment variables](https://code.claude.com/docs/en/env-vars.md) | A main session that waits inside the orchestrator's call isn't idle. The probes confirm it |
| Since 2.1.302 the terminal, the desktop app and VS Code **always** run the main session's agents in the background. A subagent's own Agent calls run in the foreground by default in `claude -p`, the SDK, the desktop app and VS Code | changelog 2.1.302 | FR-10's request can take effect only in `claude -p` and the SDK. Elsewhere the main session waits by ending its turn, as today, and no 10-minute limit applies |
| A foreground command moves to the background at its timeout, 120 s by default. Changelog 2.1.352 describes a move after one minute when an agent has a message, for some set-ups, and not in `claude -p` | [tools reference](https://code.claude.com/docs/en/tools-reference.md), changelog 2.1.352 | A slice stays under 60 s |
| `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1` removes `run_in_background` | [environment variables](https://code.claude.com/docs/en/env-vars.md) | No deadline then. The release notes say so (FR-9) |
| At most 64 subagents at once since 2.1.349, 20 before. Three layers below the main session | [subagents](https://code.claude.com/docs/en/sub-agents.md) | tachi's 16 stays |
| 2.1.349 "Fixed subagents being unable to stop the background agents they started" | changelog 2.1.349 | Stopping a stuck agent may now be possible. It needs one more tool for the orchestrator, so it stays out (NG-2). Noted for #468 |
| The refusal "This call has not run, because a message for you came first" | not documented | FR-4 rests on the transcripts |

These quotations were read through a summarizing fetch. Check them at the source before one goes into the release notes.

## Codebase analysis

**The pattern to copy** is Feature 511's `links/`: files under the run-level plan's directory, declared in one grammar function, with a closed schema and a size cap.

| Need | Exists |
|---|---|
| The current run's plan from `--out` alone | `_current_plan(out, "threat-model")` in `scripts/tachi-stage.py`, `tp.plan_dir` |
| A directory made through no link | `_make_directory`, as `_link_directory` uses it |
| Reading a working file under guard, with a size cap and closed keys | `tp.read_document`, `KEY_SETS`, `MAX_DOCUMENT_BYTES`, `_DOCUMENTS` |
| Writing one | `_write_document` (validates, then replaces the file at once) |
| Declaring a path, so that `close` doesn't report it | `_threat_model_declared` in `scripts/tachi_parts.py` |
| The wait loop, shared by both kinds of wave | `_wait` in `scripts/tachi-stage.py` |

**What the define stage didn't know**

1. **No watch test makes a run-level plan.** About 25 tests in `test_tachi_stage.py` and 6 in `test_reassessment_pass.py` call the watch with no `current.json`. They need one fixture line each, through their shared helpers.
2. **Two tests pin "writes nothing" over the whole tree**, and one pins that the orchestrator names `run_in_background` exactly once.
3. **The completion rule is one text in four files.** The sentence "To wait, end your turn, and resume on each completion notice" is the orchestrator's own and isn't part of it, so it can change.
4. **Phase 5 borrows the orchestrator's completion rule**, so Phase 2's new wait has to leave Phase 5's old one in place (FR-7).
5. **Two permission tables say who writes under `threat-model/`:** `CLAUDE_PERMISSIONS.md` section 8 and the runbook's section 5. `test_agent_privilege_guard.py` compares them.
6. **`module-signatures.md` and `part-files.md`** of Feature 374 describe the watch and the run's files too. FR-8's list doesn't name them, but "the contracts of Feature 374" covers them.
7. **Three pages record #503 as a known limit:** `docs/architecture/README.md`, `docs/architecture/00_Tech_Stack/README.md` and `CHANGELOG.md`.

## Architecture constraints

- ADR-050 D6 (the watch), D3 (the run directory's layout), D4 (exit codes: `watch` has 0, 2 and 3). ADR-049 and `CLAUDE_PERMISSIONS.md` section 8 (who runs and writes what). Constitution III, VI and X.
- The orchestrator runs only shipped scripts, one literal `python3` call at a time.
- Python 3.9, standard library only. No new flag, setting, tool or permission.

## Industry research

The shape is an ordinary one: a deadline kept as a stored start and checked by short polls, so that no single wait has to survive. The points that matter are to use one clock for all polls, to store the start once, and to decide at the deadline by looking once more at the state, not at the last answer.

## Recommendations for the spec and plan

- State the wait as one short procedure: record what has arrived, call the watch, act on its status.
- Give "still waiting" a status of its own. Today's text says that exit 0 needs nothing.
- Name both ways the main session can end up waiting, since the platform decides which one applies.
- Say what the process does after a timeout, with the measured time.
