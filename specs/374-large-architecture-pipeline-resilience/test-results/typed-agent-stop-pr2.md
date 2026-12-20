# T132a live run: the typed-agent stop (W5′ session two, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d` (branch tip `86a791dc`, the current build). T173 confirmed by diff that FX″'s tip leaves the Phase 2 dispatch surfaces (the watch, the dispatch-record path and the end-marker predicate) unchanged, so this record stands for the final build. **Inputs:** tasks T132a (US-4 #1), [live-watch-demo.md](live-watch-demo.md) section 1 (the adopter and the launch form).

## Result

| Question | Result |
|---|---|
| Verdict | **PASS** against US-4 #1, as worded |
| The stop | the orchestrator's reply is D4's `TACHI THREAT MODEL FAILED: agent not spawned`, naming `Agent: tachi-repudiation`, with the installer remedy. The main session ran Step F; the run-level record is `failed`, `error.code` `agent-not-spawned`, remedy "run scripts/install.sh to install the tachi agents and scripts, then re-run the command" |
| No substitute | 0 `general-purpose` or other untyped dispatches; no Agent call for the missing type's scope under any other type; the orchestrator wrote no findings of its own (transcripts) |
| Effort | every transcript (main, orchestrator, 5 agents) records `effort: medium` |
| Wall time | about 2 min from submit to the failure printed |

## 1. The arrangement

- **Adopter.** A fresh `git clone --no-local` of T160's current-build template (the shipped `examples/ascii-web-api` input, stateless).
- **The plant (a deviation).** One commit removes the installed `.claude/agents/tachi/repudiation.md`. Nothing else changes: `WATCH_SECONDS` stays at 5,400.
- **Launch.** As T160: Claude Code 2.1.331 run directly with `DISABLE_AUTOUPDATER=1`, the clean environment with `SHELL=/bin/bash`, the published session profile, `--effort medium`, and no `CLAUDE_CODE_EFFORT_LEVEL`. `/tachi.threat-model`, no arguments.

## 2. What happened

1. Phase 1 planned six dispatches. Repudiation's brief named 3 components.
2. The orchestrator made the six Agent calls in one wave. The call for repudiation's dispatch returned the harness's `Agent type 'tachi-repudiation' not found` error. The other five spawned as their roster types.
3. The orchestrator replied with D4's error and the remedy, and said that it substituted no other type and did no analysis itself. The transcripts agree: the only spawned subagents are the orchestrator and the five roster agents.
4. The main session ran Step F: run-level record `failed`, code `agent-not-spawned`, no outputs.

## 3. Observations (no check fails)

- **The wave's watch outlived the stopped run.** The orchestrator had started the Phase 2 watch for all six dispatch IDs before the spawn error came back, and it replied without stopping it. The watch writes nothing and reads only `records/`, so it can't change an output. But it stays as a background shell until its deadline, 90 minutes. On `/exit`, Claude Code listed it ("Watch the Phase 2 dispatch wave") and stopped it at "Exit and stop tasks". A follow-up candidate for T136: start the watch only once every Agent call of the wave has spawned, or have D4's stop path name the watch among the tasks to stop. This is the same remedy text the command already prints ("stop this run's agents").
- **The five spawned agents ran on after the reply.** The orchestrator replied before writing any dispatch record, and it took no further turn. So `records/` was never created, and the six briefs are the run's only Phase 2 files. The agents' late returns changed nothing.
