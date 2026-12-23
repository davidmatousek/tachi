# L2: baseline-aware scorings, and TW-SC9 (T032)

**Result: passed on the first attempt. TW-SC9 did not fire: no second run moved a carried score.** SC-1 holds on every fresh row.

## Setup

| Item | Value |
|---|---|
| tachi | PR 1's release candidate at `5c219799`, installed by `install.sh` from a clone into a new empty adopter project for each run. `--version` reads 4.48.7, because the version changes only at release |
| Session | Claude Code 2.1.356, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Models | main session `claude-opus-5-6`; every scorer agent `claude-sonnet-5-6` |
| Effort | medium on every response, main and agents |
| Date | 2026-12-22 |
| Input | F-374's large synthetic fixture, 408 open findings, `threats.md` SHA-256 `44694eb5…3af0f88`, with its v4.48.4-form baseline |
| Commands | Runs 1 to 3: `/tachi.risk-score docs/security/run --baseline docs/security/baseline`, one in each of three adopter projects. Run 4: the same threat model in a new folder, with run 1's folder as its baseline |

**Two runs were added** to cover what the four can't:
- **Run 5, all UNCHANGED.** In run 4 the 62 NEW and UPDATED findings are scored fresh again, so only old rows are carried. Run 5 marks every finding UNCHANGED and uses run 2's folder as its baseline, so rows that this release scored are carried too.
- **The upgrade pair.** The large fixture's baseline has no bounded score and no stored barrier counts. The small `rules-upgrade/renderer-form` variant (5 findings) has both, so it was scored once over its v4.48.7-form baseline, and once more over that output.

## Runs

| | Run 1 | Run 2 | Run 3 | Run 4 | Run 5 | Upgrade 1 | Upgrade 2 |
|---|---|---|---|---|---|---|---|
| Carried / fresh | 346 / 62 | 346 / 62 | 346 / 62 | 346 / 62 | 408 / 0 | 2 / 3 | 2 / 3 |
| Scorer agents | 5 | 5 | 5 | 5 | 0 | 1 | 1 |
| Fresh rows whose CVSS isn't its vector's (SC-1) | 0 | 0 | 0 | 0 | — | 0 | 0 |
| **Carried rows moved** | 0 | 0 | 0 | **0** | **0** | 2, both flagged | **0** |
| Carried rows moved without a flag (SC-9) | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Stop reasons (`tool_use` / `end_turn` / `max_tokens`) | 39 / 5 / 0 | 37 / 5 / 0 | 38 / 6 / 0 | 37 / 6 / 0 | 5 / 1 / 0 | 11 / 2 / 0 | 11 / 2 / 0 |

"Moved" compares CVSS, exploitability, scalability, reachability, composite, band and review date with the baseline file. Runs 4 and 5 and the second upgrade run had the same `architecture.md` in both folders. Plan to render took 73 to 79 s on runs 1 to 3.

## What the first run after an upgrade shows

- **Large fixture, each of runs 1 to 3:** 346 carried findings with `rule-not-applied`, because that baseline form stores no barrier counts, and 63 with `borrowed-primary`, which are named and keep their score. Runs 4 and 5 give the same two counts.
- **Upgrade pair, first run:** T-3's CVSS goes from 8.1 to 8.5 (`corrected:cvss_base:bound-removed`), and T-1's reachability from 1.0 to 4.0 (`corrected:reachability:trust-rule`). Both composites follow with `rule-change`, and no band moves. The summary reads `Corrections: 4 corrected values (4 by a tachi rule change, 0 by an architecture change, 0 for other reasons).` The second run corrects nothing.
- **Far from the category default:** 37, 36 and 38 of 62 fresh rows on runs 1 to 3. The fixture's findings are synthetic, so this isn't a rate to expect.

## SC-8's half: observed range over runs 1 to 3

The 346 carried findings had one score on every run. The table lists the 62 fresh ones.

- **Findings that changed band: 6 of 62**, between Low and Medium (S-42, T-43, T-44, TE-10) or Medium and High (LLM-54, LLM-57).
- **CVSS** differed on 34 findings. The largest range is 3.0 (MI-20), and 19 findings differ by more than 1.0.
- **Composite:** the largest range is 1.5 (S-42), and the median is 0.3.

| Finding | Runs | CVSS min | CVSS max | Composite min | Composite max | Bands |
|---------|------|----------|----------|---------------|---------------|-------|
| S-16 | 3 | 4.2 | 6.5 | 4.2 | 5.3 | Medium |
| S-24 | 3 | 7.1 | 8.1 | 5.3 | 5.9 | Medium |
| S-40 | 3 | 8.2 | 8.2 | 7.5 | 7.7 | High |
| S-41 | 3 | 7.4 | 8.1 | 5.6 | 5.9 | Medium |
| S-42 | 3 | 4.2 | 7.1 | 3.7 | 5.2 | Low, Medium |
| S-43 | 3 | 5.4 | 7.1 | 4.6 | 5.7 | Medium |
| T-5 | 3 | 5.9 | 5.9 | 4.3 | 4.4 | Medium |
| T-11 | 3 | 7.1 | 7.6 | 5.5 | 5.7 | Medium |
| T-43 | 3 | 4.2 | 7.1 | 3.8 | 5.2 | Low, Medium |
| T-44 | 3 | 3.1 | 5.9 | 3.3 | 4.3 | Low, Medium |
| T-45 | 3 | 7.7 | 7.7 | 5.1 | 5.6 | Medium |
| T-46 | 3 | 7.1 | 7.1 | 5.4 | 5.4 | Medium |
| T-47 | 3 | 5.9 | 7.1 | 4.5 | 5.2 | Medium |
| R-19 | 3 | 4.3 | 4.3 | 4.8 | 4.9 | Medium |
| R-27 | 3 | 3.1 | 3.1 | 3.0 | 3.1 | Low |
| R-31 | 3 | 4.3 | 4.9 | 4.9 | 5.2 | Medium |
| R-32 | 3 | 2.7 | 3.1 | 3.3 | 3.4 | Low |
| R-33 | 3 | 4.3 | 4.3 | 4.3 | 4.5 | Medium |
| I-1 | 3 | 5.5 | 5.5 | 5.5 | 5.8 | Medium |
| I-8 | 3 | 4.3 | 4.3 | 4.4 | 4.6 | Medium |
| I-43 | 3 | 6.5 | 6.5 | 6.3 | 6.8 | Medium |
| I-44 | 3 | 6.5 | 6.5 | 5.3 | 5.6 | Medium |
| I-45 | 3 | 3.1 | 3.1 | 3.4 | 3.5 | Low |
| I-46 | 3 | 4.3 | 4.3 | 4.8 | 5.0 | Medium |
| I-47 | 3 | 5.3 | 5.3 | 4.5 | 4.8 | Medium |
| D-6 | 3 | 5.3 | 5.9 | 4.2 | 4.7 | Medium |
| D-12 | 3 | 4.3 | 6.5 | 4.9 | 5.6 | Medium |
| D-36 | 3 | 7.5 | 7.5 | 6.7 | 6.8 | Medium |
| D-37 | 3 | 4.3 | 6.5 | 4.7 | 5.6 | Medium |
| D-38 | 3 | 6.5 | 7.5 | 5.0 | 5.6 | Medium |
| D-39 | 3 | 5.3 | 6.5 | 4.8 | 5.4 | Medium |
| E-20 | 3 | 8.3 | 8.8 | 5.8 | 5.9 | Medium |
| E-27 | 3 | 8.1 | 8.1 | 6.5 | 6.5 | Medium |
| E-32 | 3 | 6.8 | 8.1 | 5.2 | 6.1 | Medium |
| E-33 | 3 | 8.1 | 8.1 | 6.2 | 6.2 | Medium |
| E-34 | 3 | 7.1 | 8.5 | 5.1 | 5.6 | Medium |
| AG-26 | 3 | 8.5 | 8.5 | 5.7 | 5.9 | Medium |
| AG-33 | 3 | 8.2 | 8.2 | 5.3 | 5.3 | Medium |
| AG-41 | 3 | 9.1 | 9.1 | 6.3 | 6.5 | Medium |
| AG-42 | 3 | 7.7 | 9.1 | 5.3 | 5.9 | Medium |
| AG-43 | 3 | 8.2 | 9.6 | 5.4 | 6.1 | Medium |
| AG-44 | 3 | 9.1 | 9.1 | 5.9 | 6.0 | Medium |
| LLM-6 | 3 | 4.9 | 5.4 | 4.3 | 4.6 | Medium |
| LLM-35 | 3 | 6.3 | 7.7 | 4.7 | 5.3 | Medium |
| LLM-39 | 3 | 7.1 | 7.7 | 4.6 | 4.9 | Medium |
| LLM-54 | 3 | 8.5 | 9.3 | 6.8 | 7.0 | Medium, High |
| LLM-55 | 3 | 7.1 | 7.1 | 5.4 | 5.5 | Medium |
| LLM-56 | 3 | 5.5 | 5.5 | 4.8 | 4.8 | Medium |
| LLM-57 | 3 | 10.0 | 10.0 | 6.9 | 7.0 | High, Medium |
| LLM-58 | 3 | 6.4 | 8.5 | 5.8 | 6.6 | Medium |
| LLM-59 | 3 | 7.7 | 8.5 | 5.8 | 6.1 | Medium |
| OI-20 | 3 | 6.5 | 7.7 | 5.1 | 5.4 | Medium |
| OI-24 | 3 | 7.4 | 7.4 | 6.0 | 6.1 | Medium |
| OI-26 | 3 | 8.4 | 9.9 | 5.4 | 6.3 | Medium |
| OI-27 | 3 | 9.9 | 9.9 | 6.2 | 6.7 | Medium |
| OI-28 | 3 | 7.6 | 9.3 | 5.7 | 6.2 | Medium |
| MI-9 | 3 | 6.8 | 7.4 | 5.6 | 5.8 | Medium |
| MI-19 | 3 | 5.8 | 6.1 | 4.7 | 4.8 | Medium |
| MI-20 | 3 | 3.5 | 6.5 | 4.0 | 4.9 | Medium |
| TE-10 | 3 | 3.5 | 3.5 | 3.8 | 4.0 | Low, Medium |
| TE-16 | 3 | 6.8 | 7.6 | 5.2 | 5.6 | Medium |
| TE-17 | 3 | 4.1 | 4.1 | 4.1 | 4.3 | Medium |

This is the observed range on this input. It covers scoring only.

## After T039 (`36489ea5`)

T039 changed how a carried row takes its zone and how architecture copies are compared, so the affected runs were repeated once on that build, in new adopter projects, with the same models and effort. They aren't part of the range above.

| | Large fixture, over run 1's output from `5c219799` | Upgrade pair, first run | Upgrade pair, `--rescore` |
|---|---|---|---|
| Carried / fresh | 346 / 62 | 2 / 3 | 1 / 4 |
| Fresh rows whose CVSS isn't its vector's | 0 | 0 | 0 |
| Carried rows moved | **0** | 2, both flagged, with the same values as before | **0** |

- **TW-SC9 still doesn't fire.**
- **No component changed zone** between any L2 baseline and its run, so the new zone rule had nothing to move here. `offline-pr1.md` covers it.
- **`--rescore`, not a planned row:** `/tachi.risk-score docs/security/run --output-dir 'docs/security/re score' --baseline docs/security/run --rescore T-1` read the quoted folder name correctly, scored T-1 again, and wrote `override:cvss_base:rescored` with the old and new CVSS (7.1 and 6.5). The summary reads `Re-scored on request: 1 (T-1)`.
