# Risk Score Variance

**Purpose**: Answer one question: "If I score the same threat model twice, will I get the same scores?"

**Applies to**: `/tachi.risk-score`, from the release after v4.48.7

---

## The short version

- **Not always.** A model judges each new finding, and its judgment can differ between runs.
- **A small example** (11 findings, 3 runs): no finding changed severity band. The largest composite difference was 0.2.
- **A large test model** (62 findings scored fresh, 3 runs): 6 findings changed band. The largest composite difference was 1.5, and the median was 0.3.
- **A baseline keeps unchanged findings' scores fixed.** In the large test, the 346 carried findings had one score on every run.

These figures are the **observed range on these inputs**. They aren't a guarantee. Your threat model, model or effort setting can give a wider range.

They cover **scoring only**. Each set scored one fixed `threats.md`. Running `/tachi.threat-model` again can also change the findings, zones and data flows, and that isn't measured here.

---

## What can differ, and what can't

| Part | Same on every run? |
|---|---|
| The scorer's judgments: the CVSS vector, the exploitability and scalability sub-scores, and the reachability inputs | No. A model makes them |
| Everything computed from those judgments: CVSS score, averages, composite, band, SLA and review date | Yes. The same judgments and the same date give the same result |
| A finding that is unchanged since the baseline | Yes. Its judgments are carried, not made again |

A carried score can still move for a stated reason, with a flag:

- once, on the first run after an upgrade that changes a scoring rule;
- when your architecture changed;
- when the finding's asset tags changed;
- when you ask for a new score with `--rescore`.

A difference that is only rounding is counted in the report, not flagged.

## How to use this

- **Use a baseline** (`--baseline <earlier run folder>`) when you compare runs. Without one, every finding is scored fresh.
- **Look twice at a score near a band edge** (4.0, 7.0 or 9.0). In the large test, three of the six band changes came from a difference of 0.1 or 0.2.
- **Don't read a small move in a freshly scored finding as a change in your system.** It may be only the judgment.

---

## How the runs were made

| Item | Small example | Large test model |
|---|---|---|
| Runs (N) | 3 | 3 |
| Findings scored fresh | 11 | 62 of 408 |
| Findings that changed band | **0 of 11** | **6 of 62** |
| Scorer model | `claude-sonnet-5-6` | `claude-sonnet-5-6` |
| Main session model | `claude-opus-5-6` | `claude-opus-5-6` |
| Effort | medium | medium |
| Date | 2026-12-22 | 2026-12-22 |
| Baseline | None | Yes, the same one on each run |
| Input SHA-256 | `086781fd7fb8adfb06e27fe35d6be01a08697a4ae739d06b3af2249abca97343` | `44694eb5d2f05b8202ca58643166bbeafb4152b71edf5c9a16ca6f06d3af0f88` |

**tachi version:** a release candidate for the release after v4.48.7. It reports itself as 4.48.7, because the version number changes only at release. The published v4.48.7 uses older scoring rules, so these figures don't describe it.

**Effort** was set both ways, with `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium`. The runs used Claude Code 2.1.356.

**The inputs:**

- **Small example:** `examples/ascii-web-api/threats.md` in this repository. The command adds an empty Affected Assets block before it scores, and the digest is of that scored file.
- **Large test model:** `tests/scripts/fixtures/large_arch/baseline/threats.md` in this repository. It describes a made-up freight platform. It has 408 open findings: 346 unchanged since its baseline, and 62 new or updated.

## Reading the tables

Each row is one finding over the three runs. "Min" and "max" are the lowest and highest score seen. "Bands" lists each severity band seen. More than one means that the finding changed band.

## Small example: 11 findings, 3 runs

- **Band changes:** 0 of 11.
- **CVSS:** one finding differed, by 0.9 (T-2).
- **Composite:** the largest range is 0.2 (T-1, T-2, I-1 and E-1).

| Finding | Runs | CVSS min | CVSS max | Composite min | Composite max | Bands |
|---------|------|----------|----------|---------------|---------------|-------|
| S-1 | 3 | 7.4 | 7.4 | 6.7 | 6.8 | Medium |
| S-2 | 3 | 8.2 | 8.2 | 8.7 | 8.7 | High |
| T-1 | 3 | 9.4 | 9.4 | 7.1 | 7.3 | High |
| T-2 | 3 | 5.9 | 6.8 | 5.0 | 5.2 | Medium |
| R-1 | 3 | 4.3 | 4.3 | 4.6 | 4.7 | Medium |
| R-2 | 3 | 4.3 | 4.3 | 5.2 | 5.2 | Medium |
| I-1 | 3 | 7.5 | 7.5 | 6.2 | 6.4 | Medium |
| I-2 | 3 | 5.3 | 5.3 | 6.1 | 6.1 | Medium |
| D-1 | 3 | 7.5 | 7.5 | 7.1 | 7.2 | High |
| D-2 | 3 | 6.5 | 6.5 | 5.5 | 5.6 | Medium |
| E-1 | 3 | 8.1 | 8.1 | 6.4 | 6.6 | Medium |

## Large test model: 62 fresh findings, 3 runs

- **Band changes:** 6 of 62. Four were between Low and Medium (S-42, T-43, T-44, TE-10), and two between Medium and High (LLM-54, LLM-57).
- **CVSS:** 34 findings differed. The largest range is 3.0 (MI-20), and 19 findings differ by more than 1.0.
- **Composite:** the largest range is 1.5 (S-42), and the median is 0.3.
- **Carried findings:** the other 346 had one score on every run, so they aren't listed.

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

---

This is the observed range on these two inputs. It isn't a guarantee, and it covers scoring only.
