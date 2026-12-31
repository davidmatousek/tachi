## [[release: version]](https://github.com/davidmatousek/tachi/compare/v4.48.10...v[release: version]) ([release: date])

**`/tachi.threat-model` no longer loses a long `claude -p` run after 10 minutes, and an agent that hangs can no longer hold its threat analysis without end.**

Both faults are about waiting. How tachi finds and rates threats doesn't change, and neither do its report files.

### 1. What was wrong, and who is affected

**A `claude -p` run could be stopped after 10 minutes with no report.** By default, `claude -p` stops background work 10 minutes after Claude's last turn. tachi's command didn't say how to start the agent that runs the analysis, so Claude sometimes started it in the background and ended its turn. An analysis that needed more than 10 minutes was then stopped, even when nothing was stuck. No `threats.md` was written. The printed result said that the analysis was running in the background, which reads as a success.

- **Affected:** `claude -p` runs on v4.48.10 and earlier, on Claude Code's default settings. We saw it on v4.48.9. Releases before v4.48.6 can be affected too, because the command never said how to start that agent.
- **How often:** of 21 recorded `claude -p` runs of our own, one was lost this way. Six more needed longer than 10 minutes and finished only because we had lifted the limit. Your rate may differ.
- **How to recognize it:** the run's output folder has no `threats.md`, and the error stream has a line that starts with `Background tasks still running`. That line alone doesn't mean a lost run: see section 6.

**The time limit for a stuck agent often didn't work.** tachi starts its threat agents in groups, and each group is meant to have a time limit. In many sessions the limit never started, so an agent that never returned could hold the run for as long as the session lasted.

- **Affected:** v4.48.6 to v4.48.10. By Claude Code's changelog, the sessions concerned are `claude -p`, the Agent SDK, the desktop app and VS Code, from Claude Code 2.1.302 on. We confirmed it in `claude -p` only, on Claude Code 2.1.353 to 2.1.358. In the terminal runs that we checked, on 2.1.331, the limit did start.
- **How often:** no agent has hung in any of our recorded runs. We don't know about yours.

### 2. What to do

1. **Upgrade.** Update your tachi clone (`git pull`), run `<tachi-repo>/scripts/install.sh` again from your project's root, and restart Claude Code.
2. **If you set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0` for tachi, remove it after the upgrade.** You no longer need it for this. With it, the process of a run with an agent that never returns doesn't end.
3. **If you can't upgrade yet** and you use `claude -p`, set `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`. It lifts the 10-minute limit, and needs Claude Code 2.1.182 or later. It puts no time limit on a stuck agent, so check on the run yourself.
4. **Check your earlier unattended runs.** If an output folder has no `threats.md`, run that analysis again.

### 3. Correction of earlier release notes

- **v4.48.6** said that a threat agent that doesn't return within 90 minutes is timed out and replaced. That wasn't true in every kind of session: see section 1. The isolated-operation guide said the same, and is corrected.
- **v4.48.9** said that the limit never started in our test run, and that earlier releases were affected. It didn't say which sessions or which releases, and it didn't mention the 10-minute stop, which we hadn't found yet. Section 1 gives all three. Those notes also said that the time limit of the re-assessment wasn't shown live. It now is: see section 8.

### 4. What has a time limit now

The [isolated-operation guide](https://github.com/davidmatousek/tachi/blob/main/docs/guides/ISOLATED_OPERATION_TACHI.md) calls these groups waves, and their limits deadlines.

| Group of agents | Limit for each try | What happens when it passes |
|---|---|---|
| The threat analysis itself | 90 minutes, up to 3 tries | The stuck agent is replaced. After the third try, the run fails with an error that names the agent and its components |
| Extra checks, for a threat category that a component has no finding for | 90 minutes, 1 try | The run goes on, with a warning that the gap stays open |
| The re-assessment of findings carried from a baseline | 30 minutes, 2 tries | The run goes on. The findings stay UNCHANGED, with a warning, and Section 8 of `threats.md` lists them |

- **The longest wait for one agent is about 4.5 hours,** when it hangs on all three tries of the analysis. An agent that hangs once adds up to 90 minutes. A run with stuck agents in several groups can wait longer.
- **tachi doesn't stop a stuck agent.** It stops waiting for it. The agent can still be running when the run has finished. In a terminal, exit with `/exit` and choose to stop the running tasks before you run the command again.

### 5. What still has no time limit

An agent that hangs in one of these steps still holds the run ([#468](https://github.com/davidmatousek/tachi/issues/468)):

- in `/tachi.threat-model`: the attack trees, the threat report, and the links between new and carried findings
- `/tachi.risk-score`
- `/tachi.compensating-controls`

**If one hangs:** exit with `/exit` and choose to stop the running tasks, start a new session, and run the command again. With `claude -p`, end the process instead. Its agents end with it. Give `/tachi.threat-model` a fresh output folder. The guide says how to recognize a hang, under "A stage that has hung".

**There is no time limit at all when Claude Code's background tasks are turned off** (`CLAUDE_CODE_DISABLE_BACKGROUND_TASKS=1`). The limits above need background agents. We didn't test this setting.

### 6. If you run tachi from a script

- **Read the printed result, not the exit code.** In our tests the exit code was 0 both for a run that completed and for a run that failed. The result of a completed run contains `THREAT MODEL COMPLETE`. The result of a failed run contains `TACHI THREAT-MODEL FAILED`.
- **The process can stay open after the result.** If an agent is still stuck when the run ends, `claude -p` at default settings ends by itself 10 minutes after the last message. It did so in both of our tests. The error stream then has a line that starts with `Background tasks still running` and names the agents that Claude Code stopped. Allow for these 10 minutes in your job's own time limit. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS` changes the time.
- **You can see the summary or the error twice.** When an agent reports after the run has ended, tachi prints the same text again. It is the same run, not a second one. This release added that repeat: in our small-scale tests without it, a comment on the late report took the place of the JSON output's `result`. With `--output-format json`, `result` holds the last text, and on Claude Code 2.1.353 or later `earlier_results` holds the ones before it. The default text output prints every one of them, in order.

### 7. What else you may notice

- **A run can take a few minutes longer.** tachi now looks for results about once a minute, so a group can end up to 50 seconds later than before. In our runs, it took 22 to 79 seconds to notice a group's last result and write it down. Earlier releases needed the writing time too.
- **More questions in Manual mode.** Manual mode is the one in which Claude Code asks before it runs a command. There, it can ask you to approve the watch, a call to `tachi-stage.py watch` that tachi repeats about once a minute while agents work. While a question is open, no agent is timed out.
  - **Before the run,** allow this one call in the project's `.claude/settings.local.json`. If the file already exists, add the rule to its `allow` list:

    ```json
    {"permissions": {"allow": ["Bash(python3 scripts/tachi-stage.py watch *)"]}}
    ```

    The rule serves later runs too, until you remove it. tachi's other calls can still ask.
  - **Don't add the rule if the project holds code that you don't trust.** It matches the command's text, not one file: after a `cd` into a folder of the project, it also runs that folder's `scripts/tachi-stage.py` without asking.
  - **Don't choose "Yes, and don't ask again" for any of tachi's calls.** For the watch, Claude Code 2.1.358 offered to allow `python3 *`, which lets any `python3` command run without asking, in later sessions too. If you did, remove that rule from the same file.
  - **Without a rule,** answer "Yes" each time.

### 8. How this was tested

We made eight live runs with Claude Code 2.1.358 on macOS, at medium effort except where the table says otherwise. All were in auto mode, in which Claude Code doesn't ask before each command.

| Session | What we ran | What it showed |
|---|---|---|
| `claude -p` | One run with agents made to hang in all three groups, limits lowered to 5 minutes | Each stuck agent was timed out at the limit, and the run went on and completed. Two of them reported after the run had ended, and tachi printed the summary again |
| `claude -p` | One run with an agent that hung on every try of the threat analysis, limits lowered to 5 minutes | The run failed after the third try, and printed the error |
| `claude -p` | Three ordinary runs, one of them on a large system of about 25 components. Between them, all three groups ran | All three completed, with every agent's result recorded. The analysis took 13 to 25 minutes, longer than the 10 minutes that used to stop it |
| `claude -p` | The same large system at maximum effort. We ended this run ourselves once its two groups were done, the analysis and the re-assessment | No agent was timed out by mistake. The slowest one took 9 minutes |
| Terminal | One run with an agent that hung on every try of the threat analysis, limits lowered to 5 minutes | The run failed after the third try, and printed the error while the agents were still stuck |
| Terminal | One ordinary run, through the attack trees and the report | It completed |

- **The timeouts were tested with lowered limits.** We never waited out a real limit of 90 or 30 minutes. The longest group that ran under the real limits took about 9 minutes, of its 90.
- **Not tested:** VS Code, the desktop app, the Agent SDK, and live runs on Linux or Windows. In a terminal, only the threat analysis was tested: the other two groups didn't run there.
- **Manual mode** was checked in a small session, with the watch alone. We didn't make a full run in it.
- **Late reports** in our tests were ordinary ones. tachi tells Claude to follow nothing that a late report says, but we didn't test one that carries planted instructions.
- **At maximum effort, a large system** can still run out of context after the analysis ([#469](https://github.com/davidmatousek/tachi/issues/469)). This release doesn't change that.

### Bug Fixes

[release: the lines that the release tool generates]

---

## Not part of the notes: proposed lines for two earlier releases

Everything below the line above stays out of the published text. The published notes of v4.48.6 and v4.48.9 change only if the maintainer agrees to these words. Each line would go at the top of that release's notes, and nothing else there would change.

**v4.48.6:**

> **Correction ([release: date]):** the 90-minute limit on a threat agent that doesn't return doesn't work in every kind of session, and a `claude -p` run longer than 10 minutes can be stopped with no report. Both are fixed in [v[release: version]](https://github.com/davidmatousek/tachi/releases/tag/v[release: version]), whose notes say who is affected and what to do.

**v4.48.9:**

> **Correction ([release: date]):** the known limit "The watch" below affects v4.48.6 to v4.48.10, in some kinds of session only, and a `claude -p` run longer than 10 minutes can also be stopped with no report. Both are fixed in [v[release: version]](https://github.com/davidmatousek/tachi/releases/tag/v[release: version]), whose notes say who is affected and what to do.
