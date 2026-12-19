# Security Scan Report

**Feature**: 374, large-architecture-pipeline-resilience (PR 2, Track O)
**Branch**: 374-pipeline-resilience-track-o
**Commit**: d7a4ee2aa322
**Scan ID**: 5db54a03-f1ea-4a46-b147-1fdf583cddd2
**Timestamp**: 2026-12-19T15:45:03Z UTC
**Status**: PASSED

No CRITICAL or HIGH finding, so the build gate does not block. The scan found 2 LOW and 4 INFO findings, all new at this tip. All four findings that PR 1's scan reported (S7-1 to S7-4) are fixed here.

PR 1's scan, the one for the W3 tip, is in git history at `f43440b`. PR 1's advisory is `test-results/security-advisory-pr1.md` (SA-1 to SA-18); this report refers to its IDs and does not restate them.

**Scope.** `git diff origin/main...HEAD` at `d7a4ee2a` (already merged with `38398ae`): 384 paths, 64,973 added lines. The shipped scripts were scanned as production code. That overrides the knowledge-system supplement's "no application code" framing (TL-T5), as F-373 and F-391 did.

---

## Summary

| Category | Count |
|---|---|
| Files scanned (SAST) | 33 code files (13 shipped scripts, 20 test modules and tools), plus the agent, command and skill texts and the CI workflow, read as a supplement |
| Manifests audited (SCA) | 0 |
| CRITICAL findings | 0 |
| HIGH findings | 0 |
| MEDIUM findings | 0 |
| LOW findings | 2 |
| INFO findings | 4 |

---

## The scripts in this scan

| Script | Status | Lines | What this scan did |
|---|---|---|---|
| `scripts/assemble-report.py` | new | 1,238 | Whole entry path read: `trees` (batch input path check, per-tree guard, `_check_listing`, ordered atomic writes) and `report` (plan pins, `_verify_trees`, staged check). Tree IDs to paths probed. No finding in the script. S8-3 is about what it copies |
| `scripts/attack-chains.py` | new | 966 | `plan`, `render`, `check`: input reads, the chain-file writers, `_quarantine`, `_upsert_record`. Fuzzed with 5,270 mutated `threats.md` files. S8-4 |
| `scripts/check-threat-model.py` | new | 821 | Hand-off place, record and brief loading, envelope, lineage and provenance rules. Fuzzed with 760 mutated record, brief, ID map and Phase 1 files. S8-5 |
| `scripts/join-threats-md.py` | new | 425 | Manifest read (`_same_file` identity, digest pin), batch collection, staged write. No finding |
| `scripts/tachi-stage.py` | modified (+1,097, -247) | 2,261 | `plan` for the three PR 2 stages, `reconcile`, `close`, `fail` (`_move_and_restore`, `_put_back`), `id-mark`, `architecture-source`, `watch`. S8-2 |
| `scripts/tachi_parts.py` | modified (+1,930, -80) | 3,710 | The hoisted reader `read_capped`, the walker `first_forbidden`, the declared-paths walk `walk_out` and `undeclared_paths` (SA-12), `atomic_write`, `path_guard_problem`, the new record validators. S8-1 |
| `scripts/tachi_parsers.py` | modified (+214, -14) | 3,482 | `attack_tree_source`, `parse_chain_outcome`, `read_chain_outcome`, `_fence_roles`. S8-3, S8-6 |
| `scripts/generate-threats-sarif.py` | modified | 336 | Read in full; fuzzed (see Method). No finding |
| `scripts/sarif_common.py`, `render-risk-scores.py`, `render-compensating-controls.py`, `tachi_scoring_rules.py`, `extract-report-data.py` | modified | | Added lines read (the renderers lost about 330 lines each to the shared emitter). No finding |

The 20 test modules and tools were checked for secrets, `shell=True`, network calls and out-of-tree writes: none. The 9 `pr2-runs` fixture trees hold synthetic records, briefs and chain files only.

## Method and limits

- **AST triage** of the new scripts for `eval`, `exec`, `pickle`, `subprocess`, `os.system`, network, `random`, weak hashes and environment reads: none in any of them. `json.loads` appears at `assemble-report.py:645` behind `_strict_json` (no duplicate key, no `NaN`) and in `tachi_parts.load_json` (depth 8, bounded integers). `compile` and `replace` are `re.compile` and `os.replace`. The one `assert` is S8-5.
- **Secret scan** over all 64,973 added lines of the diff, every file type: 0 hits (cloud keys, private keys, tokens, credential assignments, URL credentials, JWTs). No private path in the added lines.
- **Allow-list probes** for tree and dispatch IDs becoming paths (KB 24): `T-1\n`, the long s (`U+017F`), Arabic-Indic digits, `../T-1` and `T-1/..` are all refused by `id_matches`; `tree_name` and `_TREE_FILE` agree on `agp-1` against `agp-01`; the 7-digit ID is refused. `fence_for` was checked on six sources, including ones that hold a longer backtick run: no line of any source can close its fence.
- **Validator fuzz**: 55,000 mutated documents (29 hostile values: huge integers, `NaN`-like decimals, a lone surrogate, bidi and line-separator characters, 70,000-character strings, `../` and absolute paths, wrong types, deleted keys) through `validate_dispatch_record`, `validate_brief`, `validate_idmap`, `validate_phase1_inventory` and `validate_phase1_dispatch`, two seeds. No exception but `PartError`, nothing over 1 s.
- **Entry fuzz**: 5,270 mutated `threats.md` files through `generate-threats-sarif.py`, `attack-chains.py plan` and `render` (about 15,800 runs), and 760 mutated run directories through `check-threat-model.py` (two fixtures). No timeout, no unexpected-error exit.
- **Regex probe**: the 35 module-level patterns and the 36 inline literal patterns that this diff adds, against 14 adversarial shapes at 30,000 characters, under a 1 s timer. None is slow.
- **Not covered**: a line-by-line read of the report-assembler's prose builders (`_assemble` and the section writers), which `test_report_assembly.py` pins by golden; model behaviour; the prompt-injection surface of the agents beyond what the briefs and commands show (#360).
- Every probe ran in a scratch clone at `d7a4ee2a`. The lane worktree was changed only by this report and `.security/`.

---

## Findings

### CRITICAL

None.

### HIGH

None.

### MEDIUM (Review recommended before deploy)

None.

### LOW

#### tachi-VULN-8cd762b7e295: A01 Broken Access Control, `walk_out` leaves a symbolic link to a directory out of the declared-paths check (S8-1)

- **Type**: SAST
- **File**: `scripts/tachi_parts.py:3526` (`walk_out`), reached by `undeclared_paths` at `:3537` and by `close` at `tachi-stage.py:1564`
- **CVSS**: 2.5 LOW, estimated (AV:L/AC:H/PR:L/UI:N/S:U/C:N/I:L/A:N). CWE-59
- **EPSS**: Not scored; a local detection gap.
- **KEV**: N/A
- **Introduced by**: the walk is PR 1's (`tachi-stage.py:440` at `main`); PR 2 hoists it and makes `close` apply it to the whole run, so this is the first scan to rate it.
- **Description**: `walk_out` yields only the names that `os.walk` puts in `files`. A symbolic link to a directory is in `dirnames`, is not descended into (links are not followed) and is never `lstat`-ed, so it is in no list. In a scratch run, `out/dropped.sh` and `out/linkfile` were reported and `out/linkdir -> /private/tmp` was not: `undeclared_paths` returned `['dropped.sh']`. Anything that can create a link in the output directory (an agent that has Bash, or a hostile repository's own link, if the output directory sits in it) leaves no mark in the D4 record, which is the evidence for "this run wrote only what it declared".
- **Recommendation**: Walk `subdirs` as well: for each name that is a link (`os.path.islink`), yield it with its `lstat` size and mtime, and keep not descending. `snapshot_key` and the planner's snapshot use the same walk, so both sides change together. Add a case to `test_tachi_parts.py`. About 0.03 d.

#### tachi-VULN-434adce7f4c1: A01 Broken Access Control, `_put_back` reads the pre-image twice and the second read follows links (S8-2)

- **Type**: SAST
- **File**: `scripts/tachi-stage.py:1582` (the check at `:1577`)
- **CVSS**: 2.5 LOW, estimated (AV:L/AC:H/PR:L/UI:N/S:U/C:N/I:L/A:N). CWE-367
- **EPSS**: Time-of-check to time-of-use races on a local path are rarely exploited without write access to the directory.
- **KEV**: N/A
- **Introduced by**: this branch (`_put_back` is new, D13's restore on `fail`).
- **Description**: `_put_back` first compares `digest_or_none(copy, out)` with the digest that the plan recorded, which applies the path guard, and then reopens `copy` with a plain `open(..., "rb")` and writes what it reads onto `out/<name>`. The restore is the one place where a file's bytes are written into a canonical output on the strength of a digest, and the bytes written are not the bytes that were hashed. A link swapped in at `copy` between the two calls would put any file that the user can read into `threats.md` or `attack-chains.md`. It needs write access to the plan directory, and the read has no size cap.
- **Recommendation**: Read the copy once with `tp.read_capped(copy, tp.MAX_AGENT_INPUT_BYTES)`, refuse unless `tp.sha256_hex(raw) == recorded`, and write `raw`. The check and the use then see the same bytes, as `plan_input_bytes` does. About 0.03 d, with a test that swaps the copy for a link.

### INFO

#### tachi-VULN-622d93f84377: A03 Injection, tree source is copied with no filter on Mermaid directives (S8-3)

- **Type**: SAST (hardening)
- **File**: `scripts/tachi_parsers.py:3288` (`attack_tree_source`), embedded by `scripts/assemble-report.py:914` and checked at `:1106`
- **CVSS**: not scored. CWE-79, CWE-116
- **KEV**: N/A
- **Introduced by**: not a regression. An agent wrote the report's Mermaid before PR 2 too. PR 2 makes code the author of Section 5, so code is now where a filter belongs.
- **Description**: A tree file passes if it is strict UTF-8, free of the forbidden characters and holds one `mermaid` block (seven checks). What the block says is not read. A tree written under influence from the scanned repository can carry `click N href "javascript:..."`, an `%%{init}%%` directive that loosens Mermaid's security level, or a `javascript:` or `data:` URI in a label. `assemble-report.py` copies it byte for byte into `attack-trees/` and re-fences it in `threat-report.md`. The fence cannot be closed from inside (probed). Whether the text runs depends on the renderer: GitHub and the common editor previews use Mermaid's strict level, which ignores `click` and encodes labels.
- **Recommendation**: Add a problem word to `attack_tree_source` for a block that holds a `click` or `href` line, an `%%{` directive, or `javascript:` or `data:` in a label, so `reconcile` and `assemble-report.py` refuse it with the same words. The tree agent's reference already forbids `click` as a node ID. About 0.05 d.

#### tachi-VULN-d8365daeb408: A04 Insecure Design, `_candidates` is quadratic in memory and time on two large linked groups (S8-4)

- **Type**: SAST (hardening)
- **File**: `scripts/attack-chains.py:325`, with the author's marker at `:324`
- **CVSS**: not scored. CWE-770
- **KEV**: N/A
- **Introduced by**: this branch. The marker records the ceiling, so this is a measurement of it.
- **Description**: For each finding, `_candidates` lists every finding of each linked group that its component can reach. Two groups of n findings on one connected component cost n squared list entries. Measured through the function: 1,500 per group took 0.3 s and 78 MB, and 6,000 per group took 6.9 s and 544 MB. A `threats.md` has a 16 MiB cap, but no real run holds 12,000 findings in two layers, so this is a bound that no input reaches today.
- **Recommendation**: Take the marker's own upgrade (find each group's first connected finding lazily), or end `plan` with a `skipped` outcome when the finding set passes a stated bound. Pin the ceiling in `test_chain_script.py`.

#### tachi-VULN-5fb900a4e61a: A04 Insecure Design, a guard written as `assert` (S8-5)

- **Type**: SAST (hardening)
- **File**: `scripts/check-threat-model.py:713`
- **CVSS**: not scored. CWE-617
- **KEV**: N/A
- **Introduced by**: this branch
- **Description**: `_first_error` asserts `planned is not None and provenance is not None`. The `data.problems` test just above makes that true (a missing table or ID map is an envelope problem), so the assert never fails in a working run. Under `python -O` it is removed, and a violation would be a `TypeError` that `run_entry` turns into exit 4, which still fails closed.
- **Recommendation**: Replace it with `if planned is None or provenance is None: return _error("envelope", ...)`, so the guard does not depend on an interpreter flag.

#### tachi-VULN-14d1f0eb2e88: A01 Broken Access Control, `read_chain_outcome` reads with `read_text` (S8-6)

- **Type**: SAST (hardening)
- **File**: `scripts/tachi_parsers.py:3259`
- **CVSS**: not scored. CWE-59, CWE-770
- **KEV**: N/A
- **Introduced by**: this branch, in the style of the open finding `tachi-VULN-d229b69fb5e4` (F-391)
- **Description**: The helper opens `<target_dir>/threats.md` with `Path.read_text`, with no size cap and following a link. `extract-report-data.py` reads the same file the same way a few lines earlier (`:2803`), so this adds a second read and no new path. The text goes only to `parse_chain_outcome`, whose output alphabet is closed (probed: a quote, a Typst call, a line separator and a 100,000-character reason all read as `malformed`).
- **Recommendation**: Fix it with `d229b69fb5e4`: read through `tp.read_capped`, or let the caller pass the text it already holds (`extract-report-data.py:2958` already does).

---
## PR 1's findings and advisory: status at this tip

| Finding | At this tip |
|---|---|
| S7-1 quadratic Section 7 separator | Fixed: `_TITLE_SEPARATOR` is `(?<=\s)[\u2014\u2013-](?=\s)` and the plus split is `str.split`. A 200,000-character whitespace run splits in 3 ms |
| S7-2 unquoted placeholders in command texts | Fixed: every path placeholder in the `python3 scripts/...` calls of the three commands and the orchestrator is in single quotes, and each command says that a path with a single quote stops the run. No unquoted path placeholder is left (grep) |
| S7-3 `atomic_write` mode by path | Fixed: `os.fchmod` on the descriptor and the umask read once at import (`tachi_parts.py:2750`, `:2779`) |
| S7-4 `_input_entry` uncapped read | Fixed: it reads through the capped, no-follow reader (`tachi-stage.py:478`) |
| SA-12 duplicated helpers | Resolved by PR 2's hoist: one `read_capped` (O_NOFOLLOW, O_NONBLOCK, regular file, cap), one `first_forbidden` and one `walk_out`/`undeclared_paths` in `tachi_parts.py`, used by all four PR 2 scripts and both renderers. The hoist is where S8-1 sits (the walk it inherited) |
| SA-1 to SA-11, SA-13 | PR 1 closed them (T146); the code that PR 2 adds takes the same path rules (`path_problem`, `path_guard_problem`, `snapshot_key`) and none of it reopens one |
| SA-14 to SA-18 | INFO, unchanged |

## Advisory pass

**Model-written content into scripts** (records, briefs, ID map, Phase 1 tables, chain files, tree files). Each crosses through the strict loader (size cap, no BOM, strict UTF-8 and JSON, no duplicate key, depth 8, no surrogate), a closed key set and an allow-list for every ID and path, before any rule reads it. `check-threat-model.py` rebuilds every stored path from `--run-dir` and refuses one that differs, so a brief cannot point a later reader elsewhere. Lineage walks are cycle-safe (`_attempts` stops at depth 3, `_pair_problems` keeps a member list). The fuzz above found nothing. A chain file's counts are read through `_COUNT` (1 to 6 digits), so `int()` never meets a long digit run.

**Tree IDs and other IDs becoming paths** (KB 24). A tree's name is built only from a canonical, allow-listed finding ID (`tree_name`, `_tree_path`); `trees` refuses a batch input that names another path; `_check_listing` stops a run on any `.md` that it does not write, a directory or a link included; the target directory, the `attack-trees/` directory and each file go through `islink` and `path_guard_problem` (lstat walk, no link below `--run-dir`) before a read or a write; and `atomic_write` replaces a link and never follows it. `_baseline_trees` lists with `scandir` but admits a name only when it is the one `_tree_path` builds and `path_guard_problem` passes it from the working directory. Dispatch IDs take the same route in `_listing` and `watch`. No finding, apart from the walk's gap (S8-1).

**Agent and command text.** The orchestrator now carries the rule "Run shipped scripts only" (no `$(...)`, no backticks, no `xargs`, no `bash -c`; a missing script stops the run and names `install.sh`), and every command call in the diff names a shipped script. `watch` takes only dispatch IDs (allow-listed, at most one wave) and a fixed 90-minute bound that the command line cannot change. The 14 threat agents keep `Read, Glob, Grep` only. Component names reach briefs and agents as free text up to 200 characters (`_name`): the validators bound their shape, not their meaning, and the control that matters is the agents' tool list. That is #360's scope, so it is not counted here. The orchestrator still holds `Bash` and `Write`, so the rule is a text rule and not a permission: a settings-level allow-list for `python3 scripts/*` would make it a control.

## Observations (not counted)

- **O-1. `entry_defect` quotes the exception.** `tachi_parts.entry_defect` puts up to 200 printable characters of an unexpected exception into the exit-4 message. A hostile input that reaches a defect can therefore choose part of a terminal line (control characters are blanked). Fuzzing found no defect to reach it with.
- **O-2. CI supply chain.** The workflow diff is comments and module lists only. O-2 of PR 1's scan (lower-bound test dependencies, actions pinned by tag) stands. `pull_request`, `contents: read`, no secrets, and no `github.event` text in a `run:` step.
- **O-3. `.tmp-*` files.** `atomic_write` leaves a `.tmp-*` file only if the process is killed between `mkstemp` and `os.replace`. `close` would list it as an undeclared path, which is the right outcome.
- **O-4. `watch` counts a record by name.** A file at `records/<id>.json` ends the wait, whatever it holds. Step 2.8 is what reads it, and the fuzz shows it refuses a bad one.

## Carried open from earlier scans

- `tachi-VULN-d229b69fb5e4` (LOW, F-391): build mode follows links in `scripts/extract-report-data.py`. Still open; S8-6 is a sibling.
- `tachi-VULN-e9b741b0e343` (INFO, F-185): a helper under `specs/185-cwe-catalog-expansion/`. Not in this diff, not re-evaluated.

## SCA

SCA: No dependency manifests changed, skipping dependency audit.

No `requirements.txt`, `pyproject.toml`, `package.json`, lock file or other manifest from the skill's list is in the diff, so no CycloneDX SBOM was written. The shipped scripts import the standard library and each other only.

> SCA findings are based on Claude training knowledge (cutoff: August 2025). Supplement with real-time CVE scanning (npm audit, pip-audit, Snyk) for production workloads.

## Acknowledgment Decisions

No acknowledgment decisions made in this scan.

---

## Artifacts

- Scan log: `.security/scan-log.jsonl` (one entry appended; its chain hash is computed from the stored hash of the entry before it)
- Vulnerability events: `.security/vulnerabilities.jsonl` (six DETECTED events, and four REMEDIATED for S7-1 to S7-4)
- Risk acceptances: `.security/exceptions.jsonl` (none: no blocking finding)
- SARIF report: `.security/reports/d7a4ee2aa322.sarif`
- CycloneDX SBOM: not written (no manifest changed)

**Init-baseline target (AR-T11).** `tests/fixtures/regenerate-baseline.sh` takes its targets from every tracked or untracked file that holds one of the 12 canonical placeholders (it excludes `CHANGELOG.md`, images and the baseline tree). One of them is under `.security/`: `reports/8ab6c9c718cb980629717b1216c12587f861411e.sarif`, whose copy is in `tests/fixtures/init-baseline-tree/.security/reports/`. This scan does not edit it, and the three files it adds (`d7a4ee2aa322.sarif`, `scan-log.jsonl`, `vulnerabilities.jsonl`) hold no placeholder, so they are not targets. The script's selection was re-run read-only before and after the writes: 55 files both times, equal to the 55 files of the baseline tree. No regeneration is needed for this scan, and this lane did not run the script. Lane CO's T137 regenerates for its own edits.

---

*Security Scan: AI-powered analysis; supplement with dedicated SAST tools for production-critical systems.*
*SCA findings are based on Claude training knowledge (cutoff: August 2025). Supplement with real-time CVE scanning (npm audit, pip-audit, Snyk) for production workloads.*
