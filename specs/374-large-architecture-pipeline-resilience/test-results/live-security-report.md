# T131, part 2: `/tachi.security-report` on a fixture run with chains (W5′, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d` (the T163 fix build). **Inputs:** [w5-setup-pr2.md](w5-setup-pr2.md) section 6 (the PDF toolchain) and section 11's decisions 2 and 7, [live-threat-model-default-a2.md](live-threat-model-default-a2.md) (the input run), tasks T131 (FR-K4.4, US-2 #6). **Run:** one live `/tachi.security-report`, with no arguments, on Claude Code 2.1.331 at `--effort medium`, outside the macOS sandbox.

## Result

| Question | Result |
|---|---|
| Verdict | **PASS** on FR-K4.4 and US-2 #6: the PDF was built from a fixture run with chains, and its Attack Chain Analysis page is present |
| Input | T130's attempt-2 run directory (512 open findings, `attack-chains.md` with 106 chains, 223 attack trees, `threat-report.md`). T131's own max run wrote no `attack-chains.md` ([live-threat-model-max.md](live-threat-model-max.md)), so section 11's decision 2 took T130's run |
| PDF | `security-report.pdf` in the run directory: 19,671,216 B, `%PDF-1.7`, **448 pages** (counted from the file's page objects, and by the report agent) |
| Pages included | Cover, Disclaimer, Table of Contents, Risk Methodology, Assessment Scope, Executive Summary, Attack Path Analysis (223 Critical and High trees), **Attack Chain Analysis (5 chains)**, MAESTRO findings, Findings Detail, Remediation Roadmap |
| Pages left out, by the template's rules | The infographic pages (no images) and Control Coverage (no `compensating-controls.md`). Data tier: Tier 3, severity from `threats.md` |
| Artifacts used | 5 of 5 found: `threats.md`, `threat-report.md`, `attack-trees/`, `attack-chains.md`, the brand logos |
| Warnings | None from the data extraction or from Typst. The temporary build directory was removed, and the earlier stages' `.tachi-build/` files are untouched |
| Writes | Only the PDF, under the run directory. The clone's tracked tree is unchanged |
| Wall time | **2 min 19 s** for the command (the session's timer). The report agent ran 1 min 55 s |
| Output tokens | **4,612**: main session (Opus 5.5) 3,000; `tachi-report-assembler` 1,612 |
| `/usage`, "Current week (all models)" | 28% after (T131's max run, just before, ended at 28%) |

## 1. The arrangement

- **Adopter.** The clone of T130's attempt 2, a new session in it, as section 11's decision 2 allows. Its run directory was the newest one holding `threats.md`, so the command's auto-detection took it with no argument, which is the stock invocation.
- **Launch.** A detached tmux session in the clean environment, with `SHELL=/bin/bash`, running Claude Code 2.1.331 directly with the auto-updater off, at `--effort medium`. **No `--settings`:** Chromium can't launch under the session profile's sandbox, and user scope has no sandbox key (setup record section 6).
- **Deviation: PyYAML.** The input's `threats.md` carries a coverage attestation, and the clean environment's 3.14.4 has no PyYAML. The manifest's dependency note makes PyYAML an adopter prerequisite for the attestation page. The session got PyYAML 6.0.5 on `PYTHONPATH` from a scratch directory, as section 11's decision 7 set. Homebrew's interpreter was not changed.

## 2. What it shows

- **FR-K4.4 and US-2 #6.** The chain record that the threat model writes reaches the PDF: the Attack Chain Analysis page is in the booklet. The report agent said it confirmed the page count by opening the file, and took the page order from the template's inclusion rules rather than checking it page by page. This record's own check is the page-object count (448) and the file header.
- **Scale.** 448 pages, mostly one page per attack tree (223). On this fixture's size the extraction and compile ran in under two minutes, and the main session's peak context was 57,669 tokens.
- **The agent's tools.** One `tachi-report-assembler` dispatch at spawn depth 1. It handed back once and ran only the shipped extractor and Typst: no program file was written and no unshipped script ran (SC-3, structure only).

## 3. Observations

1. **PyYAML on the adopter's interpreter.** A stock Homebrew 3.14 has no PyYAML, so an adopter's first PDF of a run with a coverage attestation fails at extraction until they install it. The manifest documents the dependency, so this isn't a shipped-code defect. It is a runbook and release-notes point for T137 and T135: name PyYAML beside Typst and `mmdc` as the PDF's prerequisites.
2. **The R-28 gap.** The max run was meant to cover the report, and it never reached Phase 5. The PDF therefore ran on the default run's output. T133 records R-28 as not covered by the max run.
