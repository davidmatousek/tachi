# Research Summary: Link a NEW Finding That May Repeat a Carried One

**Date**: 2026-12-28 · **For**: [spec.md](spec.md), [plan.md](plan.md)

## Knowledge base findings

| Entry ([INSTITUTIONAL_KNOWLEDGE.md](../../docs/INSTITUTIONAL_KNOWLEDGE.md)) | Lesson | Used here |
|---|---|---|
| 22 (F-295) | Gate on the finished file, never on what an agent said in between | Links are read from the finished `threats.md`. SC-7 reads the live run's own report |
| 25 (F-391) | Try the failure signals on purpose | FR-4's failures are planted in tests: no reply, an invalid one, a script that fails |
| 27 (F-374) | A batch size bounds the write, not the thinking. The effort flag doesn't reach the agents | The largest response in the measurement was 3,711 tokens. Runs set both effort settings |
| 28 (F-374) | The last live run is a test. Plan a priced fix wave after it | W4 |
| 29 (F-488) | Keep test IDs short | Short `id=` for the size-limit tests |
| 1 (F-248) | An edit to a mirrored page regenerates its mirror in the same commit | The system design page |

## The measurement

[`test-results/spike.md`](test-results/spike.md): go. On held-out runs, 0% wrong links, 0.7% missed repeats, 0% wrong links on non-repeats (medians of three). A run's agents finished in 6 to 22 seconds, for about $0.40.

## Codebase analysis

**The pattern to copy** is F-488's re-assessment pass: `reassess-plan` and `reassess-check` in `scripts/tachi-stage.py`, with their document validators in `scripts/tachi_parts.py`. In-place edits of `threats.md` after the join already exist (`architecture-source` and `id-mark`, Step 2.7).

**What can be reused**

| Need | Exists |
|---|---|
| This run's rows by category table, with status, component and threat | `tp.baseline_rows` over the run's own `threats.md` |
| Open IDs in Section 7's spelling | `tachi_parsers.parse_reference_set` |
| Reading an agent's fenced JSON, closed keys, size caps, path and character guards | `load_json_text`, `KEY_SETS`, `MAX_DOCUMENT_BYTES`, `_DOCUMENTS`, `path_guard_problem`, `first_forbidden` |
| ID form and numeric order | `canonical_finding_id`, `finding_sort_key` |
| Replacing a file at once | `atomic_write` |
| One rule function with several callers | `idmap_problems` (#502) |
| Notes and warnings that reach the user | `check-threat-model.py` writes them to `provenance.json`, and `close` folds them |

**What the define stage didn't know**

1. **ADR-050 D1 has a closed list** of the parts of `threats.md` that code may write, and "a seventh needs a PM ruling" (spec S-8, approved by the PM).
2. **ADR-050 D3** lists the run directory's layout, so it needs an amendment too. FR-12 names D4, D6, D7/D8, D12 and D15.
3. **Warnings reach `close` only through the two check hand-offs.** So `check-threat-model.py` has to report the link events, and that part of it can't be cut.
4. **The roster's rule 3** ends the run when an agent can't be started (spec S-9).
5. **`sarif-identity-shared.md` has its own closed table of property keys**, so it changes, although AR-14 says that it doesn't.
6. **The threat report's delta section doesn't read Section 8.** It counts from Sections 7 and 4c. The stamp of `threat-report.md` doesn't cover the links either.
7. **A table whose first header is exactly `ID`** and that has a `Component` column is read as a finding table (`_per_finding_layers`). The links table's first header must be something else.
8. **The gated list** is in `tachi-install-fidelity.yml`, not `tachi-pytest.yml`.
9. **An agent that never returns has no time limit** in any stage that the main session dispatches (spec S-10, #468).
10. **Agent counts are pinned** in tests and texts (21 becomes 22), and one test requires reference-loading text in every agent file. The link agent has no reference file.

No reader of `threats.md` is disturbed by a new `###` block in Section 8, as long as item 7 holds. SC-4 pins that.

## Architecture constraints

- ADR-050 (output authority), ADR-018 (baseline), ADR-049 and `CLAUDE_PERMISSIONS.md` §8 (agent privileges), constitution III, VI and X.
- `threats.md` stays at schema 1.4. 1.5 is #396's.
- Python 3.9, standard library only.

## Industry research

- **Trackers show possible duplicates as hints, as a list.** GitHub Issues shows up to three "potential matches" ([changelog](https://blog.github.com/changelog/2026-06-18-duplicate-detection-and-issue-fields-mcp-support-for-github-issues/)), GitLab up to five "similar issues" ([docs](https://docs.gitlab.com/user/project/issues/managing_issues/)), and DefectDojo a "Similar Findings" panel ([docs](https://docs.defectdojo.com/triage_findings/finding_deduplication/os__similar_findings/)). No example of a single "may repeat" label was found.
- **There is no trustworthy published precision or recall** for finding repeats among scanner findings with an LLM. Studies of bug reports warn that missing labels make precision uncertain ([Zhang et al.](https://arxiv.org/pdf/2212.00548)).
- **SARIF.** `correlationGuid` is for results that are "logically identical", and a direct producer shouldn't set it. `relatedLocations` is for locations. A property bag takes custom properties ([SARIF 2.1.0](https://docs.oasis-open.org/sarif/sarif/v2.1.0/errata01/os/sarif-v2.1.0-errata01-os-complete.html)). GitHub's page doesn't list result properties as supported ([docs](https://docs.github.com/en/code-security/reference/code-scanning/sarif-files/sarif-support)), so a GitHub user probably won't see `may-repeat` there.
- **Hints steer people.** In a vendor-written preprint with 167 analysts, those who saw an AI agent's answer missed 46% of its planted wrong "benign" calls, against 17% without it ([paper](https://arxiv.org/html/2511.13860v1)). It is about phishing, not duplicates, but it is why FR-5's line matters and why a wrong link is the first target.

## Recommendations for the spec and plan

- One target, or none, and a line that says to read both. No reason text from the agent: it would be model text in the report.
- Leave severity, order, counts and `baselineState` alone.
- Tell GitHub users in the release notes that links are in `threats.md` and the threat report.
- Publish the PARTIAL figures beside the headline.
