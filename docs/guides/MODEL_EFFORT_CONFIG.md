# Model and Effort Settings

**Purpose**: Choose which model and how much effort each AOD agent uses, keep those choices through template updates, and hear when the template recommends something better.

**Settings file**: `aod.models.yaml` (repo root; you own it)
**Command**: `/aod.models`
**Tool**: `.aod/scripts/bash/models-sync.sh` (works without Claude)

---

## The short version

- Every agent's model and effort live in `aod.models.yaml`, one line per agent.
- `/aod.models` shows them. `/aod.models <what you want>` changes one.
- Or edit a line yourself and run `/aod.models sync`.
- `/aod.update` keeps your settings, and tells you when the template ships a new default.
- Don't edit `model:` or `effort:` in `.claude/agents/*.md` directly. Those lines are written from `aod.models.yaml`.

---

## The settings file

```yaml
# Planning and review
product-manager: { model: opus, effort: high }
architect: { model: opus, effort: high }
tester: { model: sonnet, effort: medium }   # comments are fine here too
```

Each line is `<agent>: { model: <model>, effort: <effort> }`. Blank lines and `#` comments are allowed, and AOD never touches them.

| Key | Allowed values |
|-----|----------------|
| `model` | `opus`, `sonnet`, `haiku`, `fable`, `inherit` (`inherit` uses your session's model) |
| `effort` | `low`, `medium`, `high`, `xhigh`, `max` |

Both keys are required on every line. Use an alias, never a pinned ID such as `claude-opus-4-8`: an alias follows the current model generation, so the setting doesn't go stale.

The read-only copy at `.aod/templates/aod.models.template.yaml` holds the template's values for your installed AOD version. AOD uses it for the "Template" column and to spot new defaults. Don't edit it.

### Template values

| Agents | Model | Effort |
|--------|-------|--------|
| product-manager, architect, team-lead, code-reviewer | opus | high |
| senior-backend-engineer, frontend-developer, devops, debugger, security-analyst | sonnet | high |
| tester, ux-ui-designer, orchestrator, web-researcher | sonnet | medium |

---

## Everyday tasks

### See your settings

```
> /aod.models
Agent                    Model   Effort  Template
architect                opus    high    opus/high
code-reviewer            opus    max *   opus/high
tester                   sonnet  medium  sonnet/medium
...
* = differs from the template.  Change one: /aod.models <what you want>
```

The Model and Effort columns show what each agent file uses now. A `*` marks a value that differs from the template. Notices follow the table, for example a setting not applied yet. Without Claude: `bash .aod/scripts/bash/models-sync.sh --show`.

### Change a setting by asking

```
> /aod.models make the code reviewer use max effort
✓ aod.models.yaml: code-reviewer effort high → max
✓ code-reviewer: effort high → max
Commit both when ready.
```

1. Claude turns the request into one call: `models-sync.sh --set code-reviewer effort max`. It never edits the files itself.
2. The tool checks the value, rewrites only that agent's line in `aod.models.yaml`, and updates that one agent file.
3. Commit both files.

`/aod.models set <agent> <model|effort> <value>` does the same without the plain-language step. If Claude can't tell which agent or value you mean ("make it smarter"), it shows the allowed values and changes nothing. An agent with no line yet gets one added.

### Change a setting by hand

1. Edit the line in `aod.models.yaml`, for example `tester: { model: sonnet, effort: high }`.
2. Run `/aod.models sync`. Without Claude: `bash .aod/scripts/bash/models-sync.sh`, or `make models-sync`.
3. Each change prints as `✓ tester: effort medium → high`. A second run prints `Nothing to change.`

Sync checks the whole file first. If any line is wrong, it changes nothing and names the line:

```
Nothing changed: fix line 14 first (aod.models.yaml line 14: effort 'hgih' not allowed (allowed: low medium high xhigh max)).
```

**Forgot step 2?** `/aod.models` reports it: `tester: aod.models.yaml says effort high, but the agent file still has medium (not applied yet). Run: /aod.models sync`. The next `/aod.update` applies it too.

### Someone edited an agent file directly

If an agent file's `model:` or `effort:` no longer matches `aod.models.yaml`, `/aod.models` names both values and asks which one wins:

```
devops: the agent file says effort low, aod.models.yaml says high. Which should win?
  Use aod.models.yaml (high)      the agent file is changed to match
  Keep the agent's value (low)    aod.models.yaml is changed to record it
```

Either answer is one call. Nothing changes until you choose.

### Agents added, removed or renamed

- **An agent with no line** (newly shipped by the template, or one you wrote) keeps the values in its own file. `/aod.models` lists it and offers to add a line. Adding a line writes an `effort:` value into that agent file, so your session's `/effort` setting no longer reaches it. To have an agent follow your session's model and effort, leave it unlisted, with `model: inherit` (or no `model:` line) and no `effort:` line.
- **A line naming an agent that doesn't exist** is skipped with `no agent named 'old-agent'; line 12 can be deleted. If it was renamed, add a line for the new name`. Every other line still applies.
- **Your own agents** can have lines and are synced like any other agent. Updates never warn about them.

### Try a cheaper or stronger setting (effort sweep)

1. `/aod.models set <agent> effort <value>`.
2. Run one feature end to end.
3. Compare its cost with the previous feature. Use session usage (`/cost`) for now; a delivery cost row is planned in #215.
4. Keep the setting, or put it back with one more `/aod.models set` call.

---

## Choosing values

### What each effort level means

Effort sets how much the model thinks and works before it answers: how deeply it reasons, how many tool calls it makes, how thorough it is. Higher effort costs more tokens and takes longer.

| Effort | Use it for |
|--------|------------|
| `low` | Simple, routine tasks where speed and cost matter most. Fewer, more consolidated tool calls and terse answers |
| `medium` | Lighter work that still needs some care: test authoring, design, coordination, research |
| `high` | The usual sweet spot for code and reasoning work. The template's choice for planners and builders |
| `xhigh` | Between `high` and `max`. Worth trying for hard coding or long multi-step work |
| `max` | When getting it right matters more than cost or time. The slowest and most expensive |

Raise effort where you can see a quality gain, and lower it where quality holds. An effort sweep (above) is the way to find out.

**A level the model doesn't support never fails.** Which levels are available depends on the model. If you pick one the model doesn't offer, Claude Code uses the highest level the model supports at or below it. AOD never blocks a combination.

### Which model

- `opus` for the agents that make decisions: the planners (product-manager, architect, team-lead) and the code reviewer. Their verdicts gate every feature, so the template keeps them on `opus`. This is guidance, not a rule: AOD never blocks or warns about a choice.
- `sonnet` for building, testing and research. Keep `tester` on `sonnet` or above, since it writes the tests that decide delivery.
- `haiku` for quick, low-stakes agents.
- `fable` is allowed. It's the most capable and the most expensive.
- `inherit` uses whatever model the session runs on.

---

## How Claude Code picks an agent's model and effort

Higher in the list wins.

**Model**

1. A model named in the specific agent call (per invocation).
2. The agent file's `model:` line (what `aod.models.yaml` sets).
3. The `CLAUDE_CODE_SUBAGENT_MODEL` environment variable.
4. The session's model.

`CLAUDE_CODE_SUBAGENT_MODEL_FORCE` makes `CLAUDE_CODE_SUBAGENT_MODEL` win over 1 and 2. A stronger session model does **not** raise an agent set to `sonnet`.

**Effort**

1. The `CLAUDE_CODE_EFFORT_LEVEL` environment variable.
2. An effort named in the specific agent call (per invocation).
3. The agent file's `effort:` line (what `aod.models.yaml` sets).

`CLAUDE_CODE_SUBAGENT_EFFORT` and the session's `/effort` setting apply only to an agent with no `effort:` line. Every AOD agent now has one, so **`/effort` no longer changes how hard AOD's agents work**. Change effort in `aod.models.yaml` instead.

When an environment variable overrides your settings, `/aod.models`, `--show` and sync print one line naming it, for example `note: CLAUDE_CODE_EFFORT_LEVEL=high overrides every agent's effort setting.` Unset the variable to use `aod.models.yaml` again. `CLAUDE_CODE_SUBAGENT_MODEL` is reported only when `CLAUDE_CODE_SUBAGENT_MODEL_FORCE` is set too, because only then does it win.

---

## Template updates

### Your first update with this feature (existing projects)

- `aod.models.yaml` is copied in, because it's missing. It's copied only when missing and never overwritten after that.
- The incoming agent files already carry the template values, so nothing you set is lost.
- That first run uses your previous `update.sh`, which doesn't know about settings yet. That's harmless. Settings handling starts from the next update.
- If you changed `model:` or `effort:` directly in an agent file before this feature, write those values down first. After the update, put them back with `/aod.models set <agent> <key> <value>`.
- There are no new-default notices on that first update.

New projects get `aod.models.yaml` in the clone, already matching the agents.

### Every later update

`/aod.update` applies your `aod.models.yaml` to the incoming agent files **before** it compares them with yours. So:

- An agent you customized that the template didn't change doesn't appear in the preview, and keeps your values.
- An agent the template did change gets the new file **with your values in it**.
- With no template changes and nothing pending, it prints `Already up to date (2 custom settings)` and doesn't ask anything. ("custom settings" counts the values where you differ from the template.)

When there's something to report, the preview adds a section:

```
Model settings (aod.models.yaml):
  invalid    aod.models.yaml line 14: effort 'hgih' not allowed (allowed: low medium high xhigh max); tester keeps its current value until fixed
  pending    web-researcher effort high  (in aod.models.yaml, not applied yet; this update applies it)
  differs    devops         agent file says effort medium, aod.models.yaml says high (this update applies high)
  new default: architect effort high → max (you're on the old default)
  yours      debugger       effort xhigh (template now ships max)
  yours      code-reviewer  effort max   (template: high)
```

- **invalid**: a broken line is skipped and that agent keeps its current value. Every other setting still applies, even with `--yes`.
- **pending**: you edited `aod.models.yaml` but didn't sync. The update applies it.
- **differs**: an agent file was edited directly. **The update applies `aod.models.yaml`'s value.** In `/aod.update`, answer no and run `/aod.models` first if you want to keep the agent file's value. A direct `scripts/update.sh --yes` doesn't ask: it reverts that edit and then prints how to go back (`/aod.models set <agent> <key> <value>`).
- **new default**: the template changed a value you never changed. See below.
- **yours**: you chose a different value, and it's kept.

### New defaults

When the template changes a default and you're still on the old one, the preview shows `new default: …`. After the update applies, `/aod.update` asks once: adopt all, none, or pick. Each one you adopt is one `/aod.models set` call. Values you chose yourself are never offered; they're reported as `yours`.

Offers are shown **once**. After the update, the template reference matches the new version, so the same offer doesn't come back. That means:

- `scripts/update.sh` run directly, `/aod.update --yes`, and non-interactive or `--json` runs print the offers but never change your file. Read them in that output; the next update won't repeat them.
- To adopt one later: `/aod.models set <agent> <key> <value>`.

`update.sh` never writes `aod.models.yaml`, in any mode.

### Placeholder files

Updates now fill your project values into incoming `{{PLACEHOLDER}}` files before comparing (this is what makes "Already up to date" work). One rare side effect: if a personalized file in your project still holds raw `{{…}}` placeholders, for example one that was never filled in at init, the next update shows it as modified once and writes it with your values filled in.

---

## Messages you may see

| Message | What to do |
|---------|------------|
| `Nothing changed: fix line N first (…)` | Fix that line (the message names the allowed values), or ask `/aod.models` to set the value you want |
| `no agent named 'X'; line N can be deleted …` | Delete the line, or add a line for the agent's new name |
| `aod.models.yaml is a symbolic link; AOD won't follow links …` | Replace the link with a regular file. AOD refuses linked settings and agent files so it never writes outside the project |
| `<agent>.md has no frontmatter with a name: line …` | That agent has a line in `aod.models.yaml`, but its file has no `---` header with `name:`. Add one, or delete the line |
| `note: <VAR>=… overrides every agent's …` | Unset the variable to use your settings |
| `<agent>.md couldn't be written; it was left as it was. Agents marked ✓ above were changed.` | The `✓` lines above it did happen, including a `✓ aod.models.yaml` line. Fix the cause (disk space, file permissions), then run `/aod.models sync` to bring that agent in line |

---

## Without Claude

```bash
bash .aod/scripts/bash/models-sync.sh                 # apply aod.models.yaml to the agents (make models-sync)
bash .aod/scripts/bash/models-sync.sh --check         # report mismatches; exit 1 if any (make models-check)
bash .aod/scripts/bash/models-sync.sh --show          # the settings table
bash .aod/scripts/bash/models-sync.sh --set tester effort high
```

The tool only ever changes the `model:` and `effort:` lines inside an agent file's `---` header, and `aod.models.yaml` itself (only with `--set`). It never runs anything from the files it reads.

---

## Maintainers (template repo)

In the template repo, `aod.models.yaml` **is** the template's defaults.

1. Edit it (or use `/aod.models`) and sync.
2. Copy it over the reference: `cp aod.models.yaml .aod/templates/aod.models.template.yaml`. The two must be byte-identical.
3. `bats tests/unit/model_tiers.bats` fails if the settings file, the reference and the agents disagree, and names the agent. `scripts/extract.sh` (including `--dry-run`) runs the same check before it publishes anything.

A maintainer sweep therefore changes the shipped defaults, and adopters see `new default:` offers on their next update.
