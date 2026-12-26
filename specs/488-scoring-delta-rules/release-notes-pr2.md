# Release notes for v4.48.9: detection rules (Feature 488, PR 2)

v4.48.9 changes how `/tachi.threat-model` rates, labels and carries findings. On your first run with a baseline after the upgrade:

- **Statuses can move.** Carried findings that a change in your architecture file touches are re-assessed by an agent. They can come back UPDATED or RESOLVED.
- **Likelihood ratings shift.** All 14 threat agents now rate likelihood by one rubric. Expect more findings rated HIGH.
- **Layers and patterns can change.** Code now assigns them, by fixed rules. The model no longer writes them.
- **Generated `AGP-` findings follow the architecture.** Up to three can appear, and a carried one can be resolved.

It is the second of two releases. The first, v4.48.8, changed how `/tachi.risk-score` scores: the ±1.0 limit on CVSS scores is gone, a Trusted component that receives outside input is scored as Semi-Trusted, trust labels are read strictly, and a grouped finding no longer takes a score from another category. It corrected carried scores once and flagged each correction. If you are upgrading from v4.48.7, you get both rounds at once: read [v4.48.8's notes](https://github.com/davidmatousek/tachi/releases/tag/v4.48.8) too.

## 1. What changes on your first run

### Ratings

The agents rate likelihood by the Likelihood Rubric in `severity-bands-shared.md`. The risk level comes from likelihood and impact through the 3×3 matrix alone.

> The trust-exploitation and misinformation agents no longer rate a high-stakes use (such as medical, legal or financial advice) High or Critical whatever the likelihood. High stakes now set the impact to HIGH, and the risk level comes from likelihood and impact together, so an unlikely attack is Medium and a likely one is Critical. Carried ratings change only when a finding is re-assessed. One exception remains: model-theft findings about runaway usage costs keep their minimum rating of High, or Critical in some multi-tenant services.

> When the evidence fits two likelihood levels equally well, tachi rates the finding MEDIUM and names both levels in the threat text, or in the reason when it re-assesses a carried finding.

**Expect more findings rated HIGH likelihood.** On tachi's agentic example, the share of HIGH-likelihood findings rose from about 15 to 17% to 47 to 55% over two runs each, and MEDIUM fell from about 69 to 74% to 27 to 30%. Risk levels combine likelihood and impact, so more findings can rate High or Critical. Carried findings keep their ratings until they are re-assessed, so on a baseline run new findings can rate higher than carried ones, and the calibration note says so once both groups are large enough. These figures describe one example. They are not a promise about other architectures, and tachi doesn't claim that the new ratings are more accurate.

**The calibration note.** On a run with a baseline, tachi compares the HIGH-likelihood share of new and carried findings. It writes a note only when both groups hold at least 30 findings and the shares differ by at least 15 points. The note says that the difference may be legitimate, that older ratings may predate the rubric, and how to check. It changes no rating and has no effect on the run's status. Generated `AGP-` findings aren't counted.

**Re-rated findings are scored again.** A finding that the pass makes UPDATED goes to the scorer on your next `/tachi.risk-score`, as UPDATED findings always have.

### Statuses: the re-assessment pass

The pass runs on every run with a baseline. If your architecture file matches the baseline run's copy, nothing is re-assessed. Otherwise code picks the candidates: findings on a component whose type, trust level or data-flow neighbours changed, or whose name is in a changed line. A model's description alone never makes a candidate. Each candidate goes to the agent of its category, which answers unchanged, changed or no longer applies.

| What happened to a carried finding | Its status |
|---|---|
| Not a candidate, or the agent found nothing to change | UNCHANGED |
| The agent changed its threat, likelihood, impact or mitigation | UPDATED, with the reason |
| The agent found that it no longer applies | RESOLVED, with the reason and the changed lines that caused it |
| Its component left the architecture | RESOLVED |
| It is a generated `AGP-` finding whose pattern's conditions no longer hold | RESOLVED, with the condition |
| It couldn't be re-assessed (over the limit, or the agent failed, timed out or gave no usable reply) | UNCHANGED, with a warning, and listed in Section 8 |

**What UPDATED means now.** A carried finding is UPDATED only when a change affects its threat, likelihood, impact or mitigation. A new layer, pattern, OWASP token or component name alone doesn't count, so a renamed component's findings are no longer always UPDATED.

- A finding is UPDATED only when its text visibly changes. A re-assessed field that differs from the baseline only in leading or trailing spaces counts as unchanged.
- A carried finding's Component cell now spells the component's name as this run's Section 1 does, with the same capitals and spacing.
- Section 8 now lists each UPDATED finding under **Updated in this run**, with what changed (for example `likelihood HIGH to LOW, risk High to Medium`) and the agent's reason. It lists every carried finding that wasn't re-assessed under **Carried, not re-assessed**.
- Section 4c's rows for resolved findings are filled by tachi from the baseline row and the validated reason.

**When a component counts as removed.** Only when the baseline's architecture file names it and the new one doesn't. A component that a run merely spells differently isn't removed, and neither is any component when either file can't be read.

**A finding can be RESOLVED and come back as NEW in the same run,** when a threat agent finds the same threat on its own. Treat the NEW one as open. The same can happen for an `AGP-` finding whose component was removed.

**Carried `AGP-` findings.** A carried `AGP-` finding is never re-assessed by an agent, and is never UPDATED. It stays UNCHANGED while its pattern's conditions hold, and becomes RESOLVED when they don't. This can happen on an unchanged architecture file, because tachi's rule changed (for example, tool and MCP servers no longer count as agents) or because the run described a component differently. Its Section 4c reason names the condition and says whether the architecture file changed.

**The end marker.** A re-assessment reply that doesn't end with its end marker is not used. Its findings keep UNCHANGED, and the warning names the agent. A marker followed only by a closing fence still counts. An agent that fails or times out is retried once.

### Alerts, gates and due dates

- **A RESOLVED finding closes its alert,** whether an agent resolved it, its component left, or its `AGP-` pattern's conditions no longer hold.
- **When a finding is RESOLVED and comes back as NEW,** the old alert closes and a new one opens under a new ID. Its review date starts again.
- **A renamed component's findings keep their alerts.** An alert is matched by its finding ID.
- **An UPDATED finding is scored again,** so its SARIF severity, its SLA and its review date can move.
- **Generated `AGP-` findings can add up to three Medium alerts a run.**

### Layers and patterns

**A component's name decides its layer.** Its type and description are used only when the name matches nothing. Keywords match whole words and a few word stems, not parts of words. "LLM Agent Orchestrator" is now L3, Agent Framework, not L1. Code writes the MAESTRO Layer column of the components table, every finding's layer, and the Risk by MAESTRO Layer table. Carried findings take the code's layer too.

**Older files.** For a `threats.md` from an earlier version, tachi now shows each finding the layer of its component in Section 1, not the layer in the finding's own row. If Section 1 has no MAESTRO Layer column, its layers are read as before. This includes the PDF report and the infographics. A finding whose component isn't in Section 1 is shown as Unclassified, or left out of the infographic's layer heatmap. The older file's own Risk by MAESTRO Layer table isn't recounted, so its counts can differ.

**Patterns.**
- A tool or MCP server no longer counts as an agent in the multi-agent test.
- A component that only mentions another one no longer counts as an agent. Some systems lose pattern labels.
- Labels match whole words and a few word stems, so some findings gain a label and others lose one.

**Generated `AGP-` findings.** They are rated Medium, and at most three new ones appear in a run. Whether one is added depends only on the architecture, and on whether the baseline already carries one for that pattern. New IDs continue above the baseline's highest. Each one's threat text ends with a `Related:` line, which names up to five open findings with the same pattern, then `and <n> more`. They are related findings, not duplicates.

A generated `AGP-` finding carried from an older file keeps its pattern, and tachi doesn't add a second one for that pattern. If the older file's Section 7 table can't be read, or the file gives the finding no pattern, the first run can add one repeat for each pattern. Later runs add no more.

### Warnings and notes

| Code | What it means | Run status |
|---|---|---|
| `reassess:unassessed` | Carried findings that weren't re-assessed. They keep UNCHANGED, and Section 8 lists every one | Success with warnings |
| `arch-change:unnamed-lines` | Changed lines of the architecture file that name no known component. Nothing is re-assessed for them | Success with warnings |
| `arch-change:not-checked` | An architecture copy couldn't be read, so text changes weren't checked | Success with warnings |
| `trust-label:differs` | A zone's Trust Level cell differs from the label tachi read for that zone | Success with warnings |
| `reassess:lowered` (note) | Findings the pass rated lower, with old and new values | No effect |
| `reassess:resolved` (note) | Findings the pass resolved, with their reasons | No effect |
| `likelihood-calibration` (note) | The calibration note above | No effect |

Notes print under **Notes** in the closing summary. A baseline run whose architecture changed and whose candidates were all re-assessed finishes with success, not with warnings.

When one or two agents gave no usable verdict, the warning names each: `The <agent> agent gave no usable verdict (…)`. With three or more, one sentence names them all, for example `3 agents gave no usable verdict: the spoofing, tampering and repudiation agents.`

**A baseline whose comparison would name more than 2,000 components is refused before any agent runs.** A baseline that tachi wrote names at most 500. The run stops with exit 2. Name a baseline `threats.md` that tachi wrote, or run without a baseline.

## 2. What to do

1. **Keep your last run folder whole.** The pass compares your architecture file with the copy in the baseline run's folder. Without that copy, text changes aren't checked.
2. **Update your tachi clone, then re-run `install.sh`** from your project's root.
3. **Use the three standard trust labels** in your architecture file: `Trusted`, `Semi-Trusted` and `Untrusted`.
4. **Run `/tachi.threat-model`** on your architecture file. It uses your latest earlier run in the same output folder as the baseline. Read the warnings and the Notes it prints.
5. **Score the run with your last one as the baseline:** `/tachi.risk-score <new run folder> --baseline <last run folder>`. Then check your gates and due dates.
6. **Re-run the later steps** that you use, such as `/tachi.compensating-controls` and `/tachi.security-report`.

The example reports in this repository were made by earlier releases. They will lag behind these rules until [#364](https://github.com/davidmatousek/tachi/issues/364) regenerates them.

## 3. Cost and variance

**The pass's cost.** On a 16-component test architecture with 18 carried findings to re-assess, the pass made 8 agent calls in one wave. The longest took 25.5 seconds, and the pass took 56 seconds of an 817-second run. It added about 25,000 tokens to the orchestrator, whose peak was 367,847 tokens, under the 800,000 limit. The pass re-assesses at most 200 findings a run and 40 an agent, highest risk first. A run with no baseline, or with an unchanged architecture file, dispatches no agent for it.

**Layer and pattern variance.** In two runs on tachi's agentic example, no component's layer and no finding's pattern differed between the runs. That is a narrow test: it is two runs on one input with one agent, so the pattern rules never ran past the multi-agent test, and only one component's layer was left to its type and description. It is the observed result on that input, not a guarantee.

**For tools that read tachi's output:**
- A generated `AGP-` finding's threat cell, in its category table and in Section 7, ends with the `Related:` line.
- Section 8 can hold the **Carried, not re-assessed** and **Updated in this run** lines.
- The run's stage record can hold a new optional `advisories` list of notes. A missing key means there are none.

## 4. Known limits

- **Labels can differ between runs where the name doesn't decide.** A layer, a pattern label or an `AGP-` finding that rests on a description can differ between runs, also on an unchanged file.
- **A shortened mention** of another component can still make a component count as an agent.
- **A respelled name.** If a run spells a component's name differently, its findings keep the old name, show as Unclassified, and stay open.
- **No comparable architecture file.** No finding is closed because its component is gone.
- **The limit of 200 findings a run.** Moving a large section of the architecture file can pass it. The rest keep UNCHANGED and are listed in Section 8.
- **A candidate that wasn't re-assessed** keeps UNCHANGED in its status cell, and is listed in Section 8.
- **A changed line that names no component** gives a warning, not a re-assessment.
- **Rewording.** A line that is only reworded can still make its component's findings UPDATED. tachi's test run could not show otherwise. Its reworded line also changed the design, and one of its two verdicts was lost.
- **The watch.** In tachi's test run on the current Claude Code, the watch that bounds each wave of agents never started, so no deadline applied: an agent that never returns could hold the run. This also affects earlier releases. The re-assessment pass is bounded the same way, so its time limit is in the shipped script but isn't claimed live.
- **A new threat can be hidden on a baseline run.** The model can match a new finding to a carried one and file it under the carried ID, so it isn't reported as NEW. This also affects earlier releases.
- **Carried ratings lag.** A carried finding keeps its likelihood until it is re-assessed, so it can sit beside new findings rated by the rubric.

Closes [#488](https://github.com/davidmatousek/tachi/issues/488). v4.48.9 also covers three items of [#397](https://github.com/davidmatousek/tachi/issues/397): likelihood, the delta rule, and patterns and layers.
