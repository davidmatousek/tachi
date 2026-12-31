## [[release: version]](https://github.com/davidmatousek/tachi/compare/v4.48.10...v[release: version]) ([release: date])

**`/tachi.threat-model` no longer loses a long `claude -p` run after 10 minutes, and an agent that hangs can no longer hold its threat analysis.**

Both faults are about waiting. The rules for findings and ratings, and the format of the reports, don't change.

### 1. What was wrong, and who is affected

**A `claude -p` run could be stopped after 10 minutes with no report.** By default, `claude -p` stops background work 10 minutes after Claude's last turn. tachi's command didn't say how to start the agent that runs the analysis, so Claude sometimes started it in the background and ended its turn. An analysis that needed more than 10 minutes was then stopped, even when nothing was stuck. No `threats.md` was written. The printed result said that the analysis was running in the background, which reads as a success.

- **Affected:** `claude -p` runs on v4.48.10 and earlier, on Claude Code's default settings. We saw it on v4.48.9. Releases before v4.48.6 can be affected too, because the command never said how to start that agent.
- **How often:** of 21 recorded `claude -p` runs of our own, one was lost this way. Six more needed longer than 10 minutes and finished only because we had lifted the limit. Your rate may differ.
- **How to recognize it:** the run's output folder has no `threats.md`, and the error stream has a line that starts with `Background tasks still running`.

**The time limit for a stuck agent often didn't work.** tachi starts its threat agents in groups, and each group is meant to have a time limit. In many sessions the limit never started, so an agent that never returned could hold the run for as long as the session lasted.

- **Affected:** v4.48.6 to v4.48.10. By Claude Code's changelog, the sessions concerned are `claude -p`, the Agent SDK, the desktop app and VS Code, from Claude Code 2.1.302 on. We confirmed it in `claude -p` only, on Claude Code 2.1.353 to 2.1.358. In the terminal runs that we checked, on 2.1.331, the limit did start.
- **How often:** no agent has hung in any of our recorded runs. We don't know about yours.

### 2. What to do

1. **Upgrade.** Update your tachi clone, run `<tachi-repo>/scripts/install.sh` again from your project's root, and restart Claude Code.
2. **If you set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` for tachi, remove it after the upgrade.** You no longer need it for this. With it, the process of a run with an agent that never returns doesn't end.
3. **If you can't upgrade yet** and you use `claude -p`, set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`. It lifts the 10-minute limit, and needs Claude Code 2.1.182 or later. It puts no time limit on a stuck agent, so check on the run yourself.
4. **Check your earlier unattended runs.** If an output folder has no `threats.md`, run that analysis again.

### 3. Correction of earlier release notes

- **v4.48.6** said that a threat agent that doesn't return within 90 minutes is timed out and replaced. That wasn't true in every kind of session: see section 1. The isolated-operation guide said the same, and is corrected.
- **v4.48.9** said that the limit never started in our test run, and that earlier releases were affected. It didn't say which sessions or which releases, and it didn't mention the 10-minute stop, which we hadn't found yet. Section 1 gives all three. The time limit of the re-assessment, which those notes didn't claim as tested live, now works as the table below says.

### 4. What has a time limit now

| Group of agents | Limit for each try | What happens when it passes |
|---|---|---|
| The threat analysis itself | 90 minutes, up to 3 tries | The stuck agent is replaced. After the third try, the run fails with an error that names the agent and its components |
| The extra check of a component that the analysis didn't fully cover | 90 minutes, 1 try | The run goes on, with a warning that the gap stays open |
| The re-assessment of findings carried from a baseline | 30 minutes, 2 tries | The run goes on. The findings stay UNCHANGED, with a warning, and Section 8 of `threats.md` lists them |

- **The longest wait for one agent is about 4.5 hours,** when it hangs on all three tries of the analysis. An agent that hangs once adds up to 90 minutes. A run with stuck agents in several groups can wait longer.
- **tachi doesn't stop a stuck agent.** It stops waiting for it. The agent can still be running when the run has finished. In a terminal, exit with `/exit` and choose to stop the running tasks before you run the command again.

### 5. What still has no time limit

An agent that hangs in one of these steps still holds the run ([#468](https://github.com/davidmatousek/tachi/issues/468)):

- in `/tachi.threat-model`: the attack trees, the threat report, and the links between new and carried findings
- `/tachi.risk-score`
- `/tachi.compensating-controls`

**If one hangs:** exit with `/exit` and choose to stop the running tasks, start a new session, and run the command again. Give `/tachi.threat-model` a fresh output folder. The [isolated-operation guide](https://github.com/davidmatousek/tachi/blob/main/docs/guides/ISOLATED_OPERATION_TACHI.md) says how to recognize a hang, under "A stage that has hung".

**There is no time limit at all when Claude Code's background tasks are turned off** (`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`). The limits above need background agents. We didn't test this setting.

### 6. If you run tachi from a script

- **Read the printed result, not the exit code.** A run that succeeded prints `THREAT MODEL COMPLETE`. A run that failed prints `TACHI THREAT-MODEL FAILED`. In our tests, the exit code was [R1: exit code] for a run that completed and [R2b: exit code] for a run that failed. [R2b, if it is cut, in place of the last sentence: "In our test, the exit code was [R1: exit code] for a run that completed. We didn't test a failed `claude -p` run live."]
- **The process can stay open after the result.** If an agent is still stuck when the run ends, `claude -p` at default settings ends by itself 10 minutes after the last message. In our tests that took [R1: time from the last message to the exit] and [R2b: time from the last message to the exit]. The error stream then has a line that starts with `Background tasks still running` and names the agent that Claude Code stopped. Allow for these 10 minutes in your job's own time limit. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` changes the time.
- **You can see the summary or the error twice.** When an agent reports after the run has ended, tachi prints the same text again. It is the same run, not a second one. Without this change, a late report replaced the JSON output's `result` with a comment on that report in our small-scale tests. With `--output-format json`, `result` holds the last text, and on Claude Code 2.1.353 or later `earlier_results` holds the ones before it. The default text output prints every one of them, in order.

### 7. What else you may notice

- **A run can take a few minutes longer.** tachi now checks each group about once a minute, so a group can end up to 50 seconds later than before.
- **More questions in Manual mode.** Claude Code can ask you to approve the watch, a call to `tachi-stage.py watch` that tachi repeats about once a minute while agents work. Choose the answer that also covers later calls ("Yes, and don't ask again"), not a single "Yes". The saved rule covers that exact command (this output folder and these agents), so it serves the rest of that group only. Expect a question for each new group and each run. Don't widen the rule by hand. While a question is open, no agent is timed out. [R2, R4: number of questions, and the answers that the prompt offered]

### 8. How this was tested

All live runs used Claude Code [all runs: version] on [all runs: operating system].

| Session | What we ran | Groups of agents tested | Result |
|---|---|---|---|
| `claude -p` | A run with agents made to hang, limits lowered to 5 minutes | [R1: groups in which an agent was timed out] | [R1: result] |
| `claude -p` | A run with one agent that hung on every try, limits lowered to 5 minutes | The threat analysis | [R2b: result] |
| `claude -p` | Three ordinary runs, one of them on a large system of about 25 components, normal limits and default effort | [O1, O2, O3: groups that ran] | [O1, O2, O3: result, and the longest time that the analysis took] |
| `claude -p` | The same large system, normal limits, maximum effort, ended by us once these groups were done | [R3: groups that ran] | [R3: number of agents timed out by mistake] |
| Terminal | A run with one agent that hung on every try, limits lowered to 5 minutes | The threat analysis | [R2: result] |
| Terminal | An ordinary run, through the attack trees and the report | [R4: groups that ran] | [R4: result] |

- **Not tested:** VS Code, the desktop app and the Agent SDK. In a terminal, we made an agent hang only in the threat analysis.
- **The timeouts were tested with lowered limits.** We never waited out a real limit of 90 or 30 minutes. The longest group that ran under the normal limits took [R3 or O2, the longer: duration of the longest group, and its limit].
- [R1, only if the hang on both tries of the re-assessment is cut: "The second try of the re-assessment was tested by automated tests only."]
- **Maximum effort on a large system** can still run out of context after the analysis ([#469](https://github.com/davidmatousek/tachi/issues/469)). This release doesn't change that.

### Bug Fixes

[release: the lines that the release tool generates]

---

## Not part of the notes: proposed lines for two earlier releases

Everything below the line above stays out of the published text. The published notes of v4.48.6 and v4.48.9 change only if the maintainer agrees to these words. Each line would go at the top of that release's notes, and nothing else there would change.

**v4.48.6:**

> **Correction ([release: date]):** the 90-minute limit on a threat agent that doesn't return doesn't work in every kind of session, and a `claude -p` run longer than 10 minutes can be stopped with no report. Both are fixed in [v[release: version]](https://github.com/davidmatousek/tachi/releases/tag/v[release: version]), whose notes say who is affected and what to do.

**v4.48.9:**

> **Correction ([release: date]):** the known limit "The watch" below affects v4.48.6 to v4.48.10, in some kinds of session only, and a `claude -p` run longer than 10 minutes can also be stopped with no report. Both are fixed in [v[release: version]](https://github.com/davidmatousek/tachi/releases/tag/v[release: version]), whose notes say who is affected and what to do.
