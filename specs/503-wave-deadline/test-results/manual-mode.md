# What Manual Mode Asks for the Watch (2026-12-31)

The eight live runs use `auto` permission mode, so none of them shows the question that the guide and the release notes describe. The security review measured it without a terminal, saw an offer for the exact command, and asked for a check in a real one (SEC-1). This is that check: Claude Code 2.1.358 in a terminal, `--permission-mode default`, a scratch project with tachi installed, and a session that was asked to make the watch call twice.

| Project | Watch call | Another call of the same script (`fail --help`) |
|---|---|---|
| No rule | asks. The second answer is "Yes, and don't ask again for: **`python3 *`**" | not tried |
| `Bash(python3 scripts/tachi-stage.py watch *)` allowed in `.claude/settings.local.json` | runs, twice, with no question | still asks, with the same second answer |

- **The advice in the drafts was wrong.** They recommend "Yes, and don't ask again" and say that it covers only that exact command. In a terminal it would allow every Python command in the project, in later sessions too.
- **The narrow rule does what the advice was meant to do.** It serves every wave and every run. Chained commands, redirects and the script's other subcommands still ask. One gap, found by the security review: it matches the command's text, so after a `cd` into a folder of the project it also runs that folder's `scripts/tachi-stage.py`. The guide says so.
- Not shown: a full `/tachi.threat-model` run in Manual mode.
