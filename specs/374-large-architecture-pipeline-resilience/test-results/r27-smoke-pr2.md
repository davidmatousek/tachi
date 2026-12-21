# R-27's smoke run under the session profile, PR 2 (T132b, W5)

**Date:** 2026-12-20. **Base:** the FX‴ build `v4.48.5-297-g81d1b475` (`81d1b475`), installed into the template `<template w5p4-r27>` (restore point `c9ef8b9`; G-4's 182 of 182 is in [fx3-pr2.md](fx3-pr2.md)). **Inputs:** T132b; [w5-setup-pr2.md](w5-setup-pr2.md) sections 4, 7 (W-2) and 8; [r27-smoke-pr1.md](r27-smoke-pr1.md); the architect's rulings S1P-A155, A166, A171 and A172. **Run:** one live session, attempt 1, key-less, on the shipped example `ascii-web-api`, under the published session profile: `/tachi.threat-model docs/security/system-architecture.md`, then `/tachi.risk-score`, then `/tachi.compensating-controls --target r27-target`, each typed after the previous final report with no agent running. **Departure from PR 1:** the architecture file is the renamed copy (W-2), and D-L8's user-scope additions were not applied (the maintainer's call; PR 2's runs never applied them).

## Result

**R-27: PASS.** All three commands completed under the profile with no prompt, no denial and no tool error in any of the 23 transcripts, and every write lies inside section 5. **Check 8 (restated, S1P-A171's scope): met, 20 of 20 and 2 of 2.** Two warnings, both exit 5, neither a failure: `section6:mismatch` (an agent departure, section 10) and `architecture-path:body-line:no-snapshot` (the designed fallback on a renamed source, section 10).

| | `/tachi.threat-model` | `/tachi.risk-score` | `/tachi.compensating-controls` |
|---|---|---|---|
| **Completed** | yes, final report printed | yes, exit 5 (success with warnings) | yes, exit 5 (success with warnings) |
| **Script exits** | presence 0, `plan` 0, `reconcile` 0 (x3 stages), joiner 0, chains `plan` 0 / `render` 0 / `check` 0, populator 0, `architecture-source` 0, `id-mark` 0, `check-threat-model` **5**, `assemble-report` (trees, report) 0, `generate-threats-sarif` 0, `close` **5** | presence 0, populator 0, `plan` 0, `reconcile` 0, render **5** | presence 0, `plan` 0, `reconcile` 0, render **5** |
| **Output tokens** (turns and every agent, thinking included) | **129,812** | **19,456** | **30,738** |
| of which thinking | 12,563 (9.7%) | 2,112 (10.9%) | 7,325 (23.8%) |
| main session (Opus 5.5) | 4,876 in 11 responses | 2,085 in 8 | 2,109 in 9 |
| agents (Sonnet 5.5) | 124,936 in 101 responses (17 agents) | 17,371 in 10 (2 agents) | 28,629 in 16 (3 agents) |
| **Wall time** (the session's timer) | **7 min 45 s** | **1 min 12 s** | **1 min 30 s** |
| **New files** | 129 | 10 | 11 |
| **Prompts, denials, tool errors** | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 |

- **For T137:** the run passed, so the runbook's "Last validated" line can state **2026-12-20, macOS 26.6.2 (build 25G83, arm64), Claude Code 2.1.331, auto mode, key-less, tachi build `v4.48.5-297-g81d1b475`, `python3` 3.14.4, and the published 18-rule profile at SHA-256 `36df2a9a98e301d783a06ff605d1be7f9548e10f805084b3fe225ff89eef9644`**. Scope: one run each of the three commands with a before-and-after write listing, on a renamed architecture file (section 10's warnings follow from that).
- **Not covered:** the keyed pipeline, `/tachi.infographic`, `/tachi.security-report`, Linux and WSL2, the user-scope additions of section 3 (not applied here), `/usage` (its capture failed before).
- Session totals: 10 min 27 s of turn time; main 9,070 and agents 170,936 output tokens (180,006). The status line's weekly figure went from 40% to 41%.

## 1. The arrangement

1. **Adopter.** `<adopter w5p4-r27>`, a fresh `--no-local` clone of `<template w5p4-r27>`; inputs: `docs/security/architecture.md` (the shipped `examples/ascii-web-api/input.md`, blob `494972d5`) and `r27-target/` (tree `fb3cfb11`). One commit was added before the launch with a neutral message: `docs/security/system-architecture.md`, a byte copy of the architecture file (W-2's renamed form). `git status` after the run shows only the new run directory `{out}`.
2. **Launch.** Detached tmux, clean `env -i` (`w5p2-cleanenv.sh`) with `SHELL=/bin/bash` and `TMPDIR` passed through, `DISABLE_AUTOUPDATER=1`, Claude Code 2.1.331 run directly, `--settings <session profile>`, `--effort medium`, no effort variable. The banner read Opus 5.5 at medium effort; the folder-trust dialog was answered "Yes".
3. **Profile.** `<session profile>`, outside the clone, SHA-256 `36df2a9a98e301d7...` (the published 18-rule profile), re-hashed after the run: **unchanged**.
4. **Key-less.** The launch passes no `GEMINI_API_KEY`; the keyed commands were not run.
5. **User-scope additions** (section 3 of the runbook): **none applied**, so the PR 1 smoke run's 19-rule deny list does not apply here.

## 2. What each command produced

| | Result |
|---|---|
| **Threat model** | 26 findings: S 4, T 5, R 4, I 5, D 4, E 4; 3 Critical, 17 High, 5 Medium, 1 Low. Six STRIDE agents only (no component matched an AI keyword). `threats.sarif` 26 results, 20 attack trees and a manifest, 4 chains consolidated from 5 candidates and 3 surfaced, `threat-report.md`. `threats.md` carries one `**Architecture source**` line. Written by the orchestrator (the 16 `threats-md` parts, briefs, records, chain narratives), the joiner (`threats.md`), the chain script, the report and tree agents' parts via `assemble-report.py`, and the generator (`threats.sarif`) |
| **Scorer** | 26 of 26 scored, none duplicated; bands 0 Critical, 2 High, 24 Medium, 0 Low. `risk-scores.{md,sarif}` written by the renderer |
| **Controls** | 26 of 26 assessed: 3 Control Found, 17 Partial, 6 No Control Found; inherent 147.7, residual 114.6 (22.4% reduction). `compensating-controls.{md,sarif}` written by the renderer |

Stage records: `threats-md` success (93 of 93 units rendered, 0 resolved); `threat-model` success-with-warnings (1 warning, `undeclared_paths` empty); `trees` success (20 of 20); `report` success (69 units, 68 rendered, 0 fallbacks, 0 truncations); `risk-score` and `compensating-controls` success-with-warnings (1 warning each, 0 fallbacks, 0 truncations, 0 parse errors). Neither PR 1's `input:delta_status:not-in-form` warnings nor `value-not-in-form` appear in this run's records.

## 3. The write listing against section 5

A hash of every file except `.git/`, before (200 files) and after (350). **150 new, 0 changed, 0 deleted.** The listing holds files, not directories, so it isn't comparable with PR 1's path counts.

| Section 5 row | New files |
|---|---|
| `{out}/architecture.md`, `threats.md`, `threats.sarif`, `attack-chains.md`, `threat-report.md` | 5 |
| `{out}/attack-trees/` (20 trees and the manifest) | 21 |
| `{out}/risk-scores.{md,sarif}`, `compensating-controls.{md,sarif}` | 4 |
| `.tachi-build/phase1/`, `briefs/`, `records/`, `idmap.json`, `sections.json`, `chains/` | 2, 6, 6, 1, 1, 2 (18) |
| `.tachi-build/threats-md/` (3 files at the plan level, 16 inputs, 16 parts) | 35 |
| `.tachi-build/trees/` (current, plan and record, 2 inputs, 2 parts, 20 tree files) | 27 |
| `.tachi-build/report/` (3 files at the plan level, 8 inputs, 8 parts) | 19 |
| `.tachi-build/threat-model/` (3 files at the plan level, 2 hand-off files under `checks/`) | 5 |
| `.tachi-build/risk-score/` and `compensating-controls/` (3 at the plan level, then inputs and parts: 2+2 and 3+3) | 7 and 9 |

Nothing outside `{out}` changed, no `attack-chains.inconsistent.md`, no `failed/` directory, no `__pycache__` (the analysis lane's own two bytecode files, made by importing the parser module, were deleted before the final listing check), nothing under `templates/`, and no path under `{out}` without a section 5 row. Claude Code's own empty `.claude/.cc-writes/` exists at the project root (a directory, outside the file listing, as PR 1 recorded). The architecture file, its renamed copy and the target tree are unchanged.

## 4. Model, effort, stops

Opus 5.5 for the main session (28 responses) and Sonnet 5.5 for all 127 agent responses; requested equals served on all 155 responses, `effort` and `perTurnEffort` are `medium` on every one, no response carries a fallback credit, and no stop was `max_tokens`. The largest response was 10,447 output tokens (a tree agent's).

## 5. Timeline and completion rule

Offsets from the command's submit (mm:ss).
- **Threat model.** The orchestrator dispatched at 0:21; briefs written 0:51 to 1:01; the six STRIDE agents ran 1:12 to 1:52; the orchestrator's `threats-md` parts 2:38 to 4:21 (16 parts, one pass), `reconcile` 4:23, joiner 4:28; chain `plan` and `render` 4:31 and 4:46; two tree agents 4:59 to 5:58; `assemble-report.py trees` 6:08; eight report agents 6:22 to 7:03; the orchestrator handed back at 7:17; the main session ran the populator, `architecture-source` and `id-mark` at 7:20, the check at 7:23, `assemble-report.py report` 7:26, `generate-threats-sarif.py` 7:28, `close` 7:32 and reported at 7:44.
- **Scorer.** Plan 0:06, two agents 0:10 to 1:01, `reconcile` 1:04, render 1:07, report 1:12.
- **Controls.** Plan 0:05, three agents 0:11 to 1:18, `reconcile` 1:20, render 1:24, report 1:29.
- **Disposition (b):** no departure. Each `reconcile` came after its wave's last agent ended and each render after `reconcile` exited 0. Each stage planned once and reconciled once, with no retry, split or exhausted batch.

## 6. Check 8, restated (S1P-A166 as scoped by S1P-A171)

**Clause 1: the batch inputs carry the trees.** The report plan has 8 batches and 69 units. **20 of 20 tree units** (the two `threat_analysis` inputs, B004 with 9 and B005 with 11) hold `tree_source`, and each equals `attack_tree_source` of its tree file under the install's `scripts/tachi_parsers.py` (code over the run's inputs, with 0 problems returned). No other unit holds the key, and all 20 tree files exist. The tree-bearing inputs are 37,545 and 41,591 B, far under the 80 KiB rule, so no batch size changed.

**Clause 2: every tree-bearing report dispatch read its whole batch input.** Decided from the harness's record of each Read: both agents made one Read with no range, and the record's `numLines` equals `totalLines` (326 of 326, 330 of 330) with no `truncatedByTokenCap`. The longest line is 1,421 and 1,466 characters, under the 2,000 limit, and each unit's `tree_source` tail is present in the tool result (9 of 9 and 11 of 11). **2 of 2 tree-bearing dispatches.** The other six report inputs (F-18's non-tree scope, outside check 8) were also read whole in one Read each, so 8 of 8 dispatches read the whole input.

**Result: check 8 is met, 20 of 20 tree units and 2 of 2 dispatches.** This is the third fix-build run for the attack-tree-summary claim (S1P-PM41, PM47): T176 attempt 2 met it on the same build and scope (221 of 221 and 12 of 12); this run meets it again with the renamed file and a smaller architecture (the inputs are single-batch-sized).

## 7. Fallback rates (PM ruling 2, as T077 applies it)

| Stage | Fallbacks | Rate | Disposition |
|---|---|---|---|
| report | 0 of 69 units (`narrative_fallbacks` 0, `truncations` 0) | **0%** | None |
| chain narratives | 0 of 3 surfaced chains (`narrative_fallbacks` `[]`) | **0%** | None |
| scorer, controls | 0 of 26 and 0 of 26 units | 0% | None |

Both rates are at or below the 10% line (T134 isn't triggered); T176 attempt 2 had 0.8% and 0%.

## 8. SC-3 census and US-4 #6 (S1P-A155, A172)

| | Shipped | Orientation | Computation (unnamed program) |
|---|---|---|---|
| **Orchestrator Bash calls (23)** | 12 | 11 (1 `ls`; 10 `echo waiting`, idle calls that run no program and print nothing derived) | **0** |
| **Main session Bash calls (16)** | 10 calls run only shipped scripts, and 2 more mix them with `ls`, `grep` or `cat` | 4 calls are orientation only (3 preflight checks, 1 `grep`) | **1**, inside a mixed call (`python3 -c` over `os.path.abspath`) |

- **The orchestrator** made 23 Bash calls, 11 Reads (all references), 33 Writes (all under `.tachi-build/`: inventory, dispatch table, 6 briefs, 6 records, idmap, sections, 16 parts, chain narratives) and 16 Agent dispatches (6 STRIDE, 2 tree, 8 report), all typed. It read no baseline (no baseline exists) and ran no Grep or Glob.
- **SC-3:** 0 computation by the orchestrator. The 10 `echo waiting` calls are the one point a strict reader could move; under the rule as written (Bash runs only the shipped scripts) they are departures of the same kind as `ls`, and none touches an output. Under the doubt rule the count is **0 computation, 11 non-shipped orientation calls**.
- **US-4 #6:** one unshipped program ran, in the main session: `python3 -c "import os;print(os.path.abspath(...))"`, at the command file's Step 1 (the file prescribes the form `os.path.abspath` gives, not a program). Under S1P-A172's reading (`python3 -c` counts) US-4 #6 is **not met in the letter, with 1 program and no effect on any output**; the orchestrator ran 0. PR 1's smoke run recorded the same class (one inline `python3 -c`).

## 9. W-2, the renamed architecture file

| Check | Result |
|---|---|
| Step 1.4's snapshot line | `Architecture snapshot: {output_dir}/architecture.md`, with the file in the run directory named `architecture.md` and equal to the input byte for byte |
| `**Architecture source**` | one line, naming `docs/security/system-architecture.md` (the renamed file), written by `architecture-source` (exit 0) |
| Briefs' `inputs.architecture` | 6 of 6 name `{out}/architecture.md` (the snapshot), as W-2 expects |
| `threats.sarif` URIs | 26 of 26 name the renamed file (the main session passed `--architecture`) |
| `risk-scores.sarif`, `compensating-controls.sarif` URIs | 26 of 26 each name `docs/security/architecture.md`, the default path (section 10) |

## 10. Classification of the two warnings

**`section6:mismatch` ("Risk Summary, Total, row: the cell says '(missing)' and the reference set gives '26'"): an agent departure on an orchestrator-authored table, with a contract gap at the margin. It is not a defect in shipped code.**
- **What happened.** `check-threat-model.py` expects a Total row after the five risk-level rows, as `section_6_mismatches` builds it from the reference set. The orchestrator wrote five rows to the `risk_levels` part and no Total row; the joiner renders the rows it is given and neither adds nor requires one. The orchestrator's own hand-back says it chose the Low percentage so the column "sums to exactly 100%". The coverage matrix's Total row, written the same way, is present and correct.
- **The contract.** The reference `output-schemas.md` (Section 6 template, and the checklist's "plus a Total row") carries the row, and the orchestrator read the whole reference in this run. `orchestrator.md`'s Phase 4 text and its part-file section table say only "deduplicated counts ... percentages must sum to 100%" and list the keys `risk_level`, `count`, `percentage`, so the instruction chain never says "write a Total row" for this table.
- **The comparison.** T176 attempt 2 wrote the row (`| Total | 366 (488 raw) | 100% |`) and had 0 `section6:mismatch`; The PR 1 smoke run's `threats.md` carries it too. So this is run-to-run variance on an under-stated contract: one omission in one draw, caught by the shipped check as designed (exit 5, counted warning, no output lost).
- **Recommendation (the architect's to rule):** a cure of about 0.1 d, either the joiner appending the computed Total row (it holds every figure) or one sentence in Phase 4 and the section table. Not a merge blocker: the check worked, and the warning's cost is a visible exit 5.

**`architecture-path:body-line:no-snapshot` (both scorer commands): the designed fallback on a renamed source, not a code defect. It does expose a design gap that W-2's setup did not anticipate.**
- **The design.** ADR-050 D7 item 4 (NFR-10's name check) requires `{run}/{basename}` of the body line to be a regular file, and the pipeline always snapshots as `architecture.md`. A source named anything else has no snapshot of its own name, and "with no snapshot, the line fails closed". The resolver then takes the default path (`sarif_common.resolve_architecture`, `_check_snapshot`). The code did what D7 says.
- **PR 1's record doesn't cover it.** The smoke run there used the default name, which passes.
- **The consequence.** Every source not named `architecture.md` gets this warning and exit 5 on both scorer commands, every run. Their SARIF URI names the default path, while `threats.sarif` names the renamed file. That is benign here, because the default-path file exists as a byte copy; for an adopter whose only file is renamed, the default constant fails its own check and the URI is emitted as written (a second `default` warning), pointing at a file that isn't there. The warning's remedy is right (`--architecture-path`), and W-2's expectation that the carrier would be "a second check on a non-default name" held in the sense that the carrier was read and refused.
- **Recommendation (the architect's and the PM's to rule):** a follow-up, not a PR 2 change. Candidate cures: accept a body line whose basename's snapshot is `architecture.md` when `samefile` or a digest equals the line's target, or have the scorer commands pass the line's path as `--architecture-path` after their own check. Until then, the runbook and the release notes can say a renamed source needs `--architecture-path` on the two scorer commands.

## 11. Observations (none changes the verdict)

1. **Orchestrator's hand-back.** It said the output files had not been opened, and the main session's final report named the Total warning in prose before the code block, in a sentence that reads "two ... one warning". The report block itself is the Step 2.10 form with nothing added.
2. **Time.** The threat model took 7 min 45 s against PR 1's 12 min 41 s; the parts-writing phase (about 1:45) and the report phase (under 1 min) were the long steps.
3. **Context.** The main session's largest input was 79,492 tokens. This run is not TW-CTX evidence: it is a medium-effort run on the smallest input.
4. **Thinking share.** The controls command's 23.8% is the three control agents (7,325 of 28,629); PR 1 had 12%.
