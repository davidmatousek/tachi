# Release notes for v4.48.8: scoring rules (Feature 488, PR 1)

v4.48.8 changes how `/tachi.risk-score` scores. On your first run after the upgrade, **some findings that didn't change can get a different score, band or due date**. tachi makes each correction once and flags it with the reason. A difference that is only rounding is counted, not flagged.

It is the first of two releases. The second changes how findings are detected and labelled, so alerts, statuses and labels can move again. If you want one round of changes, stay on v4.48.7 until the second release.

## 1. What changes on your first run

### Which numbers move, and which way

| Rule | What changed | Direction |
|---|---|---|
| **The ±1.0 limit is gone** | A finding's CVSS score was held within 1.0 of its category's default. It is now its own vector's score, before any asset-tag modifier | Spoofing, tampering, repudiation, information disclosure and denial of service: up or down. Privilege escalation, agentic and LLM: only down |
| **Outside input counts** | A component in a Trusted zone that receives data straight from an Untrusted source is now scored as Semi-Trusted. The reason is written beside the score. The zone keeps its name | Only up |
| **Trust labels are read strictly** | When a label can be read two ways, the less trusted reading wins. `Trusted (sandboxed)` is now Semi-Trusted | Usually up. Down where the scorer had read a label as less trusted than the rule does |
| **Each category gets its own score** | Each group of related findings has a main finding, its primary. A new or updated finding took the primary's score, even from another category. It now does so only when both are in the same category and the primary is scored in the same run. Otherwise it is scored on its own | Up or down, in any category |

In this table, agentic includes tool-abuse and trust-exploitation findings, and LLM includes output-integrity and misinformation findings.

**The word "trust" on its own no longer makes a zone Trusted.** "High trust zone" was read as Trusted and is now Semi-Trusted, which can raise its findings' reachability. If you mean Trusted, label the zone `Trusted`.

### What happens to findings carried from your baseline

They stay UNCHANGED. What tachi can do depends on what your baseline stores:

| Your baseline holds | What v4.48.8 does |
|---|---|
| A CVSS vector | Recomputes the CVSS score from the vector, once |
| No vector | Keeps the score, with the `unverifiable` flag, as before |
| Stored barrier counts: how many authentication barriers and network boundaries were counted (scored by v4.48.5 or later) | Recomputes reachability from this run's trust level, once |
| No barrier counts (scored before v4.48.5) | Keeps the reachability, and flags it on every run |
| A score taken from a finding in another category, where tachi can tell | Keeps it, and flags it with the ID of the finding that it came from. The CVSS and trust corrections still apply |

A second run on v4.48.8, with the first one as its baseline and the same architecture file, moves no carried score.

### What it does to alerts, gates and due dates

- **SARIF severities can move**, and so can any gate that reads them.
- **SLAs and review dates can move.** A corrected finding's review date counts from its original scoring date. If its band rises, **it can be overdue at once**.
- **Alert identity doesn't change.** An alert is matched by its finding ID, and the IDs stay the same.

### What doesn't change yet

Patterns, layers, attack chains and the layer table stay as they are. So do the generated `AGP-` findings, the meaning of UPDATED, and what a run says about findings that it couldn't re-assess. The second release covers these.

## 2. What to do

1. **Keep your last run folder whole.** Its `threats.md` and `architecture.md` belong beside `risk-scores.md`.
   - Without that `threats.md`, tachi can't identify scores that were taken from another category. It can do that only on the first run after the upgrade.
   - Without that `architecture.md`, later architecture changes don't update carried trust levels.
2. **Update your tachi clone, then re-run `install.sh`** from your project's root. With the clone in its default place: `git -C ~/Projects/tachi pull`, then `~/Projects/tachi/scripts/install.sh`.
3. **Use the three standard trust labels** in your architecture file: `Trusted`, `Semi-Trusted` and `Untrusted`.
4. **Make a new run, with your last one as the baseline.** Run `/tachi.threat-model` on your architecture file, then `/tachi.risk-score <new run folder> --baseline <last run folder>`. Don't score the last run's folder in place: that replaces its `risk-scores.md`. Then read the summary that the command prints. The `Corrections` line says how many values a tachi rule changed, how many an architecture change moved, and how many moved for other reasons.
5. **Check your gates and due dates** before you act on a finding that moved.
6. **Re-run the later steps** that you use, such as `/tachi.compensating-controls` and `/tachi.security-report`, so that they use the new scores.

The example reports in this repository were made by earlier releases. They will lag behind these rules until [#364](https://github.com/davidmatousek/tachi/issues/364) regenerates them.

### To have a kept finding scored again

This is a new, optional flag. Nothing changes if you don't use it.

```
/tachi.risk-score <run folder> --baseline <baseline folder> --rescore S-1,AG-2
```

- Name open, UNCHANGED findings that have a row in the baseline. The limit is 500 IDs or 4,096 characters.
- **What it costs:** the scorer runs again for the findings you name, and for the run's NEW and UPDATED findings, as on any run. Each new score is a fresh judgment, so it can differ from the old one for that reason alone.
- **The due date:** if the band changes, the review date counts from the **original scoring date**, with the new band's SLA. A rise can make the finding overdue at once. If the band holds, the date stays. If you set an SLA override, the date stays too.
- The finding keeps its ID, owner, overrides and UNCHANGED status. It carries `override:cvss_base:rescored` on that run, with the old and new CVSS.
- **To keep the new score,** use this run's folder as the baseline of your next run.

When new and carried findings on one component use different trust levels, the summary names the component and prints this command for you. You can paste it as printed. It names the folder that holds your `threats.md`, adds `--output-dir` when your results are in another folder, and quotes folder names that need it. If the list is too long for one command, the line says how many findings it left out.

## 3. Flags

A flag reads `kind:field:cause`. Section 6 of `risk-scores.md` lists them. **A flag that disappears on a later run doesn't mean that the finding changed.**

### New flags

| Flag | Meaning | On later runs |
|---|---|---|
| `divergent:cvss_base:category-default` | A freshly scored CVSS, before any asset-tag modifier, is more than 1.0 from its category's default. Look at it: it isn't an error | Not carried |
| `corrected:cvss_base:bound-removed` | The old limit held this score. It is now the vector's own | Once |
| `corrected:reachability:trust-rule` | Reachability moved under the new trust rules, on the first run after the upgrade | Once |
| `corrected:reachability:trust-or-flows-differ` | Reachability moved because the architecture file changed, and the component's trust zone, trust level or flows differ from the baseline's | Only on the run whose change caused it |
| `corrected:composite_score:rule-change`, `corrected:severity_band:rule-change` | The composite or band followed from a tachi rule change | With its cause |
| `corrected:composite_score:trust-or-flows-differ`, `corrected:severity_band:trust-or-flows-differ` | The composite or band followed from the architecture difference | With its cause |
| `unchecked:reachability:rule-not-applied` | The baseline has no barrier counts, so the reachability was kept | **Every run** |
| `unchecked:cvss_base:borrowed-primary=<ID>` | The score was taken from the named finding, in another category, by an earlier release | **Every run** |
| `override:cvss_base:rescored` | You asked for a new score with `--rescore` | Once |

**`rule-change` or `trust-or-flows-differ`?** `rule-change` means that tachi changed. `trust-or-flows-differ` means that the component's trust level or flows differ from the baseline's. After an unrelated edit, that difference may be only the model's reading.

**`divergent` now has two meanings.** On `cvss_base`, the score is far from its category's default. On `composite_score`, a finding differs from its group's primary, in the same category.

### Retired flags

| Retired | What you see now |
|---|---|
| `unchecked:reachability:compound-trust-label` | `unchecked:reachability:rule-not-applied` |
| `unchecked:cvss_base:bound-n17c` | `corrected:cvss_base:bound-removed`, plus `unchecked:cvss_base:borrowed-primary=<ID>` where the copy is identified |

- `unchecked:reachability:compound-trust-label` is retired. It appeared only on findings carried from before v4.48.5. Those findings now carry `unchecked:reachability:rule-not-applied` and keep their reachability. To have one scored under the new trust rule, with its label shown, use `--rescore`.
- `input:reachability:out-of-range` is no longer raised either. You find it only in files from v4.48.5 to v4.48.7. The findings that it checked now carry `rule-not-applied`.
- A baseline that holds a retired flag is still read without an error.

## 4. Other changes you may notice

**When your architecture changes.** On later runs, tachi compares your architecture file with the baseline's copy. It recomputes a carried finding's reachability only when a changed line names its component, or one that it exchanges data with, and the component's trust zone, trust level or flows differ. Otherwise the stored level stays, and the summary counts those findings.

**When a component moves to another trust zone.** Its carried findings that have barrier counts now follow it: they use the new zone's trust level, and the new zone is stored. Section 5 lists the exceptions. If the score moves:
- on a later run, the flag is `corrected:reachability:trust-or-flows-differ`;
- on the first run after the upgrade, the flag is `corrected:reachability:trust-rule`, even if the component really moved. That run needs no changed line, because it recomputes every carried finding that has barrier counts.

A zone that you rename counts as a move, because the name can change the score as it does for a new finding. A component that is listed in two zones hasn't moved while its old zone still lists it, so its carried findings keep the old zone's trust level.

**Trust reasons in the report.** In `risk-scores.md`, Section 3's Reachability block shows a label outside the three standard values, with the level that tachi chose. It does so only on a run that read the label: for a fresh finding, one that took its group's score, or a recomputed carried one. A finding that is only carried shows its level without the label.

**Two new warnings.** `flows-missing` means that no data flows were read. `flows-unmatched` counts the flows that name no known component. In both cases nothing is raised for those flows, and the run finishes with a warning.

**"Temperature 0" is gone from the report.** Reports said that the scorer runs at temperature 0. tachi doesn't set a temperature, so the claim was wrong. How scores are made didn't change with this edit.

**How much scores vary between runs.** The report used to claim a ±0.5 tolerance. That is replaced by measured figures in [Risk Score Variance](https://github.com/davidmatousek/tachi/blob/main/docs/guides/RISK_SCORE_VARIANCE.md):
- on a small example (11 findings, 3 runs), no finding changed band, and the composite differed by at most 0.2;
- on a large test model (62 findings scored fresh, 3 runs), 6 findings changed band, and the composite differed by at most 1.5. The 346 carried findings had one score on every run.

This is the observed range on those inputs, not a guarantee. It covers scoring only.

**Cost.** Findings that used to take another category's score now go to the scorer, so scoring can cost more. How much depends on how many of your findings are grouped across categories. On a shipped example with 81 findings, 81 went to the scorer instead of 74 (9% more). On a 19-finding example with groups added for the test, 18 went instead of 5. Carried findings cost nothing extra.

**If a run folder has only `threats.sarif`,** a grouped finding in a different category from its primary is now scored on its own threat text, not given its primary's score. If the file holds no threat text for it, `/tachi.risk-score` stops before any scoring and names it: restore `threats.md`, or regenerate it with `/tachi.threat-model`.

**For tools that read `risk-scores.md`:**
- The schema version stays 1.1.
- A raised finding has a new optional input, `reachability.raised_by`. It names the source of the outside data.
- `reachability.trust_level` holds the level that was used, after any raise.
- `score_bounds` is no longer written. Older files that hold it are still read.
- An older tachi that uses a baseline from v4.48.8 reports one `unknown-field` input issue for each raised finding. It still loads the finding.

## 5. Known limits

- **Same category, same score.** Grouped findings in one category still share a score, though their threats may differ.
- **The roadmap** in the threat report still lists grouped findings under the group's primary.
- **Old reachability stays.** Findings scored before v4.48.5 keep their reachability until you use `--rescore`.
- **A missed raise can stay.** If the first run after the upgrade misses an outside data flow, the lower level is stored until the architecture changes. When new and carried findings on that component differ, the summary says so and prints the `--rescore` command.
- **A change to a zone heading alone can be missed.** If no changed line names the component, its carried findings keep their old trust level, and may keep it on later runs. The summary counts them on its `Kept after architecture change` line. Use `--rescore`.
- **A missed move stays missed.** If a component moves to another zone on a run that couldn't compare the architecture files, or whose changed lines don't name it, its carried findings keep the old zone on later runs too. Use `--rescore`.
- **A second zone doesn't count.** If a component is now listed in a second zone as well, its carried findings keep the first zone's trust level, even if the second zone is less trusted. Use `--rescore`.
- **Untrusted can stay after a move.** If a component leaves an Untrusted zone for one whose label tachi can't match to a trust level, its carried findings stay Untrusted, so their scores can be too high. Give the new zone a standard label before that run, or use `--rescore` afterwards.
- **Close neighbours can differ.** A recomputed carried finding often lands on reachability 4.0, beside a new finding on the same component at 5.0 or 5.5. The stored barrier counts were judged when the component was read as Trusted.
- **The category-default flag shows only on the run that assessed the finding, and only on the finding that the scorer assessed.** A same-category peer that takes its primary's assessment isn't flagged: look at the primary that its Correlation Group line names.
- **A comma in a component's name** splits the name in the trust-zone table, so tachi may treat the component as being in no zone. That can add or miss a raise. Avoid commas in component names.

## 6. Band changes in our offline test

We rendered the project's test fixtures twice, with v4.48.7's rules and with v4.48.8's. Both sides used the same threat models, baselines and judgments. The table counts the findings whose final band differs.

**The judgments are made up, and no model ran.** The table shows what the code does on these fixtures. **It isn't a rate to expect on your project.** A finding that appears in two test runs counts twice.

| Category | With a baseline: rows | up | down | Without a baseline: rows | up | down | All: rows | up | down |
|---|---|---|---|---|---|---|---|---|---|
| Spoofing | 77 | 0 | 1 | 46 | 0 | 0 | 123 | 0 | 1 |
| Tampering | 99 | 1 | 0 | 50 | 0 | 0 | 149 | 1 | 0 |
| Repudiation | 52 | 0 | 1 | 35 | 0 | 0 | 87 | 0 | 1 |
| Information disclosure | 71 | 0 | 0 | 50 | 4 | 0 | 121 | 4 | 0 |
| Denial of service | 64 | 1 | 1 | 41 | 1 | 0 | 105 | 2 | 1 |
| Privilege escalation | 59 | 1 | 0 | 37 | 6 | 0 | 96 | 7 | 0 |
| Agentic | 108 | 1 | 1 | 73 | 10 | 0 | 181 | 11 | 1 |
| LLM | 159 | 1 | 0 | 118 | 9 | 1 | 277 | 10 | 1 |
| **Total** | **689** | **5** | **4** | **450** | **30** | **1** | **1,139** | **35** | **5** |

Most of these changes come from grouped findings that are now scored on their own judgment. That is why privilege escalation, agentic and LLM findings also go up here, though removing the limit can only lower them. The rest come from removing the limit. The outside-input rule changed 17 reachability values and moved no band.

Refs #488. v4.48.8 also covers [#414](https://github.com/davidmatousek/tachi/issues/414).
