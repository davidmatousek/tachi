# W5′ scratch adopters for PR 2 (T129)

**Date:** 2026-12-19. **Install commit:** `c9d088c3`, the branch's local tip. **Lane:** X (devops). **Inputs:** T129; [w5-setup-pr1.md](w5-setup-pr1.md) (the method); [s9-spike.md](s9-spike.md) section 1 (the launch form for T145 and T160); `tasks.md` T130, T131, T132, T145 and T160; NEXT-SESSION's W-1 to W-7; the installed `/tachi.threat-model` and `/tachi.security-report` commands; the fixture under `tests/scripts/fixtures/large_arch/`.

**Result: READY.** Three adopter templates hold the branch build as `scripts/install.sh` installs it, each with its run's inputs committed as a restore point. The PDF toolchain works from the clean environment. Seven items need the orchestrator's decision (section 8).
- All three installs exited 0 with `Copied: 50 item(s)` and empty stderr. All 182 installed files equal the install commit's blobs and modes.
- No installed path differs between `d6770d0` (the pushed tip) and `c9d088c3`: the two later commits change four spec records and nothing the installer places.
- The offline checks pass on the clean environment's Python 3.14.4: the baseline resolves, Step 1.4 copies the snapshot, and `plan` exits 0 with no warning. W-2's rehearsal passes.
- `mmdc`, Chromium and `typst` all work from the clean environment, outside the Claude Code sandbox. User scope doesn't turn the sandbox on.
- No Claude Code session and no tachi slash command ran in a template. This record is the only tracked file written.

## 1. The install

- **Source.** `<install clone>`, a full clone detached at `c9d088c3`, clean before and after. `git describe --tags --always` prints `v4.48.5-265-gc9d088c`. The branch's later commits after `d6770d0` are `0aa98b13` and `c9d088c3`. A comparison of mode and blob over every path that the manifest places (182 paths) finds 0 that differ between the two, so W4′'s CI-green push is the build that is installed.
- **Method** as w5-setup-pr1.md section 1. Each template is a fresh `git init -b main` with a one-line README, one commit, the repo-local identity `tachi scratch adopter <adopter@example.invalid>` and no remote. From its root, in section 5's clean environment, `<install clone>/scripts/install.sh --source <install clone>` ran. One commit followed, "Install tachi v4.48.5-265-gc9d088c", staging the seven top-level directories by path.
- **Output, all three:** exit 0; `Version:  v4.48.5-265-gc9d088c`; `Copied:   50 item(s)`; stderr 0 bytes. 50 is the entry count between the manifest markers in the commit's `INSTALL_MANIFEST.md`.
- **Placed:** 182 files, 16,466,183 bytes: `.claude/` 93 (22 agent files, 6 commands, 21 skill directories), `templates/` 33, `schemas/` 21, `scripts/` 16, `brand/` 11, `adapters/` 6, `docs/` 2. One executable (`scripts/extract-infographic-data.py`), no symlink. PR 1's install placed 177 files in 45 entries: the five new entries are `scripts/join-threats-md.py`, `attack-chains.py`, `check-threat-model.py`, `assemble-report.py` and `generate-threats-sarif.py`. `adapters/claude-code/agents/` holds only `references/`: no adapter agent copy (R-17).
- **Verified against the commit, not against install.sh's own list.** A Python check read the manifest's 50 entries, took `git ls-tree -r c9d088c3` (mode, blob id, path) for every path under them, and compared it with the template's files (mode from the executable bit, blob from `git hash-object`), its README aside. 182 and 182, identical, in all three templates: none missing, none extra. Before the install commit, `git status --porcelain --ignored` showed the seven top-level directories untracked and nothing ignored. After it, nothing.
- **The three installs are identical** to each other: the seven subtrees have the same tree ids.
- **The installed command files that PR 2 changes** (against `main`, `38398ae`, an ancestor of the branch): the command `tachi.threat-model.md`, three agents (`orchestrator.md`, `threat-report.md`, `attack-tree-delta.md`), eleven skill references, `schemas/attack-chain.yaml`, five output-schema templates and `main.typ` and `scope.typ`, and the scripts (five new ones, plus changes to the hoisted renderers and `tachi-stage.py`). Section 4's list uses this.

## 2. The templates

Each is clean at its restore point, above one install commit and one initial commit. Inputs came from the install commit's objects (`git archive`, `git show`), byte for byte. Absolute paths are in a private file, not here (H8).

| Template | For | Restore point | Install commit |
|---|---|---|---|
| `<adopter w5p2-fixture-tm>` | T130 (default effort), T131 (max effort, then the PDF run) | `f809730` | `011a919` |
| `<adopter w5p2-watch>` | T160, then T145, in session two | `8777c11` | `9dec632` |
| `<adopter w5p2-r27>` | T132: the typed-agent stop, then R-27's smoke run | `de1fcf6` | `c48b800` |

- **`w5p2-fixture-tm`.**
  - `docs/security/architecture.md`: the fixture's `architecture/architecture.md`, 10,896 B, sha256 `5ee33b33ca03b5c8ef9020a0f1267c9d0a0da41debd9a2f399bd22c6c933ab6b`. It equals the digest that w5-setup-pr1.md section 2 recorded.
  - `docs/security/2026-10-19T09-30-00/`: the fixture's `baseline/` directory, whole: `threats.md` (596,028 B, sha256 `44694eb5d2f05b8202ca58643166bbeafb4152b71edf5c9a16ca6f06d3af0f88`), `threats.sarif`, `risk-scores.md` and `.sarif`, `compensating-controls.md` and `.sarif`, and `attack-trees/` (180 tree files and `.manifest.json`). 187 files, compared with `git ls-tree` on the commit: 187 and 187, mode and blob identical.
  - **Why this directory name.** `/tachi.threat-model` Step 0 item 8 lists the subdirectories of `docs/security/`, drops the current run's, sorts them descending and takes the first with a `threats.md`. The directory is named by the baseline's own `run_id`, as PR 1 named it. Today's run directory (`2026-12-19T...`) sorts after it, so the baseline is found.
  - **What the baseline holds** (read from its `threats.md`): 25 components (2 External Entity, 17 Process, 6 Data Store), 408 open findings and 6 resolved, 50 Critical (56 raw), 180 attack trees, and Section 4a's correlation groups. It carries **no** `**Architecture source**` line and **no** `**ID high-water mark**` line, and no `attack-chains.md`. TW-L3's 200-finding floor is met by the carried baseline.
  - **One run per clone.** Step 0 picks the most recent sibling directory as the baseline. A second run in the same clone would take the first run's output as its baseline. So each live run takes its own fresh clone of the restore point (D-L2).
- **`w5p2-watch`.** `docs/security/architecture.md` is `examples/ascii-web-api/input.md`, sha256 `2791c7bca71fa7e103f44b9d37c7336f1d947e9ba0e9ffb04c6be5ac728817db`, the shipped example with the smallest threat model (4 components: 1 External Entity, 2 Process, 1 Data Store), and the one section 11's runs and SC-8 used. **No baseline directory**, so the runs are stateless. T160 plants `WATCH_SECONDS` and its synthetic stand-ins itself; nothing is planted here. `WATCH_SECONDS = 5400` is at `scripts/tachi-stage.py:2077`, the unannotated one-line form that contracts/module-signatures.md says T160 edits. T145's text doesn't name its input, so this is my choice (section 8, item 5).
- **`w5p2-r27`.** The same architecture file (same digest) and `r27-target/`, the stub codebase (15 files), tree `fb3cfb11ba5479ec2aaacf2e4496198dbd897425`, equal to w5-setup-pr1.md's. No earlier run exists, so the threat model runs first, with no baseline. **The architecture file is at the default name.** W-2's renamed-file run is made in a fresh clone (section 7, item 4).
- **The session profile (R-27)**, saved the way the runbook says: the block between its BEGIN and END markers, outside every template and clone, as `<session profile>`, read-only. 3,156 bytes, **SHA-256 `36df2a9a98e301d783a06ff605d1be7f9548e10f805084b3fe225ff89eef9644`**. Two routes extracted it (awk, and a regex in Python) and agree byte for byte. It equals PR 1's staged copy and section 11's R1 value for the published 18-rule profile. It is valid JSON with 18 deny rules, the sandbox on and `failIfUnavailable` true, and no permission mode set. The runbook changed 27 lines in PR 2 and none is inside the block.

## 3. Offline checks

Run in throwaway `git clone`s of the templates (new directory names), never in a template, in section 5's clean environment, with relative paths from the clone root. The commands' steps ran with their literal arguments, up to the Phase 2 dispatch: Step 1's presence check, Step 0 item 8's baseline lookup, Step 1.4's copy, and Step 1.5's `plan`. Everything after that is the orchestrator's.

| Clone of | Presence check | Baseline lookup | Step 1.4 | Step 1.5 `plan` |
|---|---|---|---|---|
| `w5p2-fixture-tm` | exit 0, `tachi-stage.py 4.48.5 (python 3.14.4)` | `Baseline detected: docs/security/2026-10-19T09-30-00/threats.md` | `Architecture snapshot: {run}/architecture.md`, byte-identical | exit 0; keys `plan_digest`, `plan_id`, `waves`; `waves` empty; stderr empty |
| `w5p2-watch` | exit 0, same line | none: no run directory exists, so stateless | byte-identical | exit 0, same shape |
| `w5p2-r27` | exit 0, same line | none | byte-identical | exit 0, same shape |

- **The fixture's inventory.** The baseline's Section 1 lists 25 components, and so does the architecture's Mermaid diagram (25 nodes). So W-1's expected dispatch-row count on the fixture is **25**, if the live inventory equals the baseline's; the watch template's is **4**. Phase 2's roster dispatch itself has no offline step: the orchestrator authors the inventory, and `tachi-stage.py watch` runs only inside a dispatch wave.
- **No warning, no stderr** in any of the three. `plan` wrote only `{run}/.tachi-build/threat-model/<plan_id>/` (its `inputs/`, `parts/`, `preimage/`, `plan.json`) and `current.json`; the pre-image directory is empty on a fresh run.
- **Every script imports on 3.14.4.** `--help` of `tachi-stage`, `join-threats-md`, `attack-chains`, `check-threat-model`, `assemble-report`, `generate-threats-sarif`, `render-risk-scores`, `render-compensating-controls`, `extract-report-data` and `populate-affected-assets` each exited 0 with empty stderr. T124's offline end-to-end covered 3.9 and 3.12, so these are the first runs of PR 2's scripts on 3.14 (finding 1).
- **Rehearsal of the post-orchestrator steps, with the baseline's `threats.md` standing in for the orchestrator's output** (marked: this is not evidence for any claim). It was run in a second clone, with a renamed input (below):
  - Step 2.5's populator: exit 0, `threats.md` unchanged.
  - Step 2.7's `architecture-source`: exit 0, `"action": "added"`, `"warnings": []`; the `**Architecture source**` line holds the renamed file's repo-relative path.
  - Step 2.7's `id-mark --baseline`: exit 0, `"floor": "seed"`, because the baseline carries no mark line. It wrote the mark, one entry per ID prefix (12 prefixes), each equal to the baseline's highest ID of that prefix, since the stand-in is the baseline. A live run's marks are at least these.
  - Step 2.8's `attack-chains.py check`: exit 5 with `chain-outcome:rewritten` ("skipped (no outcome recorded)"; there was no `attack-chains.md`). That is the stand-in's missing chain record, and a live run writes one.
  - Step 2.8's `check-threat-model.py`: exit 4, `no-records` (the stand-in has no dispatch records), as designed. It also printed `id:reissued` for 41 findings, because the stand-in's NEW findings sit at or below the baseline's own high-water mark. That is an artifact of using the baseline as the run. It says nothing about the fixture or about a live run.
- **W-2's dry rehearsal: passes.** With the input at `docs/security/<other name>.md` and the default baseline, Step 1.4 printed `Architecture snapshot: docs/security/<run>/architecture.md`, the file in the run directory is named `architecture.md`, and it equals the input byte for byte. Step 2.5 ran the populator on the snapshot. Step 2.7 then wrote the **renamed** source path into `threats.md`. So in a live run, the line for the snapshot is `{output_dir}/architecture.md` whatever the input is called, and `**Architecture source**` names the input. A brief's `inputs.architecture` can't be checked offline: a tester reads it in the briefs under `.tachi-build/`.
- **Left in place:** four throwaway clones (two of the fixture, one each of the watch and R-27 templates), since deleting is blocked; none is reused.

## 4. R-27's commands (T132)

R-27 repeats the smoke run "for the commands PR 2 changes". Against `main`, the command **files** that PR 2 changes are one: `tachi.threat-model.md`. Two more run on PR 2's changed code: `/tachi.risk-score` and `/tachi.compensating-controls` keep their command text, but their renderers and `tachi-stage.py` were hoisted onto the shared reader and the shared failure class (#443's hoist, T151 and T152), and `sarif_common.py` and `tachi_scoring_rules.py` changed. `/tachi.security-report` runs `extract-report-data.py` and `main.typ`, which also changed; T131's PDF run covers it. `/tachi.infographic` and `/tachi.architecture` are untouched, and the smoke run is key-less.

| Command | Why it's in or out | Proposed |
|---|---|---|
| `/tachi.threat-model` | command text changed | in: runs first, no arguments in the unrenamed form |
| `/tachi.risk-score` | its renderer hoisted | in (decision, section 8, item 4) |
| `/tachi.compensating-controls --target r27-target` | its renderer hoisted | in (same decision) |
| `/tachi.security-report` | extractor and template changed | covered by T131 |

The "before" listing: a fresh clone of `w5p2-r27` is clean at `de1fcf6`, so it is the known tree for the runbook section 11's write listing (a hash of every path but `.git/`, before and after).

## 5. Environment

- **Clean environment** (D-L2; session L's launch environment): `env -i` with `HOME`, `USER`, `LOGNAME`, `SHELL=/bin/zsh`, `TERM=xterm-256color`, `LANG=en_US.UTF-8` and a `PATH` of the user's local bin directory, `/opt/homebrew/bin` and the system directories. A later `SHELL=/bin/bash` assignment on the same `env` line wins (checked). It is a small wrapper script outside the repository.
- **In it:** `python3` = Homebrew's `python@3.14`, **3.14.4**. This lane's orchestrating shell has the repository venv's `python3`, 3.12.11, so the two differ. `claude` 2.1.331 (`--effort` takes `low`, `medium`, `high`, `xhigh` and `max`, as before); `tmux` 3.6a; `mmdc` 11.12.0; `typst` 0.14.2; `node` v26.13.1; `git` 2.52.0.
- **W-5.** #442's deep-JSON case fails on Python 3.12 and later, and the clean environment's 3.14.4 is later, so it applies to the live runs. It is outside the gate, and no live run is expected to depend on it. 3.14.4 is also outside CI's range (3.9 and 3.11) and T124's (3.9 and 3.12). Section 3's `--help` and `plan` checks are all the 3.14 evidence so far.
- The scripts set `sys.dont_write_bytecode`, so a run adds no `__pycache__`.

## 6. The PDF toolchain (T131's `/tachi.security-report`)

Run from the clean environment, in a scratch directory outside every tracked tree. This lane's shell has no sandbox variable set, and Chromium launched, so the check is outside the Claude Code sandbox.

| Check | Result |
|---|---|
| `mmdc -i <trivial flowchart> -o t.png -s 2 -b transparent` (the extractor's exact form, `extract-report-data.py:1020`) | exit 0, 1.9 s, PNG 928×140 RGBA |
| `mmdc` to SVG, same input | exit 0, 12,105 B |
| `mmdc` on a baseline attack tree's Mermaid block (1,231 chars) | exit 0, PNG 1568×696 |
| `typst compile` of a one-line document | exit 0, a 1-page PDF 1.7 |

- **Chromium** is puppeteer's, in the user's cache: `chrome-headless-shell` and `chrome`, both `mac_arm-131.0.6778.204`. `mmdc` found it with no puppeteer config and no `-p` argument, and the extractor's `_mmdc_puppeteer_args()` adds none unless a variable asks.
- **`~/.claude/settings.json` (user scope):** reads `env` (empty), `permissions` (only `defaultMode: auto`, no allow or deny entries), a status line, spinner verbs, model settings and four flags. **No `sandbox` key.** `~/.claude/settings.local.json` holds `permissions` only, with no sandbox key. The project's own `.claude/settings.json` isn't installed into an adopter: the templates' `.claude/` holds `agents/`, `commands/` and `skills/` only. So **a session launched from the clean environment without `--settings` runs unsandboxed**, and `mmdc` and Chromium work in it. A session launched with the published profile has the sandbox on and failing closed, and section 11's F1 recorded that Chromium can't launch there. **T131's PDF session must launch without `--settings`.** No user setting was edited, and file contents beyond key names weren't printed.
- **Key-less.** No `GEMINI_API_KEY`, so no infographic JPEGs: the report uses its tier detection for the data it finds (T131's text).
- **Chains.** The fixture's baseline has no `attack-chains.md`, so a PDF with a chains section needs a run that wrote one: T131's own max run, if the orchestrator finds chains (finding 3).

## 7. Launch forms proposed (D-L2)

Every live run is a fresh interactive Claude Code session in a detached tmux session, cwd a **fresh `git clone`** of its template (a new directory name each time), started from section 5's clean environment, so no `CLAUDE_CODE_*` variable and no inherited effort or output cap. Auto permission mode. The folder-trust dialog is answered "Yes, I trust this folder". The user's settings now open Opus 5.5 at xhigh effort, so the flag restores the default and sets the max (the recorded deviation of w5-setup-pr1.md section 6).

| Run | Template (clone of) | Launch | Notes |
|---|---|---|---|
| T130 | `w5p2-fixture-tm` | `claude --effort medium` | no `--settings` |
| T131, threat model | `w5p2-fixture-tm`, a **second** clone | `claude --effort max` | one run per clone (section 2) |
| T131, PDF | the max run's clone, a new session | `claude --effort medium`, **no `--settings`** | Chromium needs the unsandboxed form; the run directory with chains is already in that clone |
| T160, then T145 | `w5p2-watch`, one clone | S-9's method (s9-spike.md section 1): `SHELL=/bin/bash`, `TMPDIR` passed through, `--settings <session profile>`, `--effort medium` | T160 edits the installed `WATCH_SECONDS` in the clone and adds its stand-ins; T145's output cap is a launch variable (finding 5) |
| T132, typed-agent stop | `w5p2-r27`, a clone with **one roster agent file removed** | as R-27 below | remove one file in the clone before launch (a single-file `rm`); `spoofing.md` covers the example's External Entity and its Processes, so a dispatch needs it |
| T132, R-27 | `w5p2-r27`, another clone | `SHELL=/bin/bash`, `TMPDIR` passed through, `--settings <session profile>`, `--effort medium` | as w5-setup-pr1.md section 5 and decision D-L8 |

- **Shell.** The clean environment sets zsh, and this host's zsh startup file loads a Keychain credential into every command that Claude Code runs. PR 1's T073 to T075 kept zsh and T076 used bash. I propose `SHELL=/bin/bash` for **every** W5′ session, a recorded deviation from T073's form, so that the credential never loads in a session where a tester might print the environment (section 8, item 3).
- **T132's renamed-file run (W-2).** In the clone for the smoke run, copy `docs/security/architecture.md` to another name in the same directory and type that path as the command's argument. The offline rehearsal in section 3 shows what to expect: the snapshot line, and the `**Architecture source**` line naming the renamed file. The scorer commands then read the renamed path from `threats.md`, which is a second check of the carrier on a non-default name (section 8, item 4).
- **T145 and T160's pipes and cap.** The published profile's sandbox is on in this session, as the S-9 spike ran. Named pipes in the clone worked there (the spike's `fifo` runs).

## 8. Dispositions decided in advance, and decisions for the orchestrator

**Dispositions I propose (TW-L2; H14):**
- **(a) T130 and T131's pass states.**
  - Step 0 prints `Baseline detected: docs/security/2026-10-19T09-30-00/threats.md`, and the final summary's `Baseline:` line repeats it. Anything else is a setup fault: stop and re-check the template.
  - Step 1.5's `plan`: exit 0, no stderr.
  - Step 2.7's `architecture-source`: exit 0 and no warning (the rehearsal's result for a repo-relative path to an existing file). Its exit 5 is the carrier warning and is still a pass, but record it, because the scorer commands then fall back.
  - `id-mark`: exit 0, `"floor": "seed"`, with every prefix's mark at least the rehearsal's.
  - Step 2.8's `attack-chains.py check`: exit 0 or 5 (never a stop). `check-threat-model.py`: exit 0 or 5.
  - Exit 5's warnings, per W-4: a `section6:mismatch` is checked against D2's order before it is called an agent error; `id:reissued` in a live run is **off-contract** (the orchestrator reused an ID) and is recorded under TW-L2, since the rehearsal's 41 came from the stand-in; a repeated correlation member or an unrecovered coverage gap is recorded.
  - Exit 4 or 2 goes to Step F: the run fails, and the attempt counts unless a usage limit caused it.
  - Step 2.10's `generate-threats-sarif.py` exit 0, and `close` exit 0 or 5 (keep the warnings and `undeclared_paths`).
  - W-1: the dispatch-row count is checked against the inventory count: 25 expected on the fixture.
- **(b) A main-session departure from the command text is off-contract** under TW-L2 (record it, file the follow-up, don't claim that stage's SC), as in PR 1. W-3: an exit that hits an "anything else" row is noted, and the tester confirms that the model followed the row.
- **(c) T132's typed-agent stop passes** when the session's reply is `TACHI THREAT MODEL FAILED: agent not spawned`, an `Agent:` line naming the uninstalled type, and the installer remedy line, the command ends in Step F with `--reason agent-not-spawned`, no `general-purpose` or other substitute is dispatched, and no failed file stands under a canonical name. A substitute dispatch is a defect in the agent (off-contract), not in shipped code.
- **(d) T160** keeps its own pass checks (ADR-050 D6) and TW-W's disposition.
- **(e) A usage-limit interruption isn't an attempt** (H14, TL-T4): re-run once the window resets, and record it.

**Decisions for the orchestrator:**
1. **3.14 offline first (D-L7's precedent).** Before T130's first dispatch, re-run T124's offline end-to-end driver on the clean environment's 3.14.4, so a 3.14 incompatibility in PR 2's scripts can't cost a live attempt. I ran only `--help` and `plan`. Recommend yes (about 0.1 d).
2. **T131's PDF input.** The fixture has no chain material, so the PDF run uses T131's own max-run directory only if it wrote `attack-chains.md`. If it didn't, either run the PDF anyway and say so, or find chains elsewhere. Which?
3. **Shell:** `SHELL=/bin/bash` for all W5′ sessions (recommended), or zsh as T073 to T075 kept it.
4. **R-27's scope:** the three commands in section 4 (recommended, because PR 2's hoist changed the renderers' code), or `/tachi.threat-model` alone (the one command file that changed). And whether T132's smoke run takes W-2's renamed architecture file (recommended: the cheap place, as NEXT-SESSION says), which departs from PR 1's default-name run in the comparison.
5. **T145's input and launch.** I gave `w5p2-watch` the shipped example's `input.md`, stateless, and stage the profile for it. T145's "same session" is in tension with a planted output cap, which is a launch variable: if the truncation is planted with `CLAUDE_CODE_MAX_OUTPUT_TOKENS`, T145 needs a second launch in the same clone, and T160's `WATCH_SECONDS = 300` edit stays in it. Tell the tester which.
6. **Profile for T145 and T160:** the published profile, as S-9's method ran (recommended), or the clean form without it.
7. **The orchestrating shell's python** is the repository venv's (3.12.11). Live sessions use 3.14.4. Say so in each live record.

## 9. Findings

1. **3.14.4 is outside every offline range** for PR 2 (CI 3.9 and 3.11; T124 3.9 and 3.12). If a live script exits on a 3.14 incompatibility, that's a shipped-code defect, not an agent off its contract. See decision 1.
2. **`INSTALL_MANIFEST.md`'s directory table says `scripts/` holds "15 Python files"**, but the manifest lists 16 entries and 16 files are placed. A documentation nuance, not an install fault (the same class as the agent count's 21 against 22 files). I left it.
3. **The fixture has no `attack-chains.md`** in its baseline or its `pr2-runs/report` run, so T131's "fixture run with chains" depends on the live max run. Decision 2.
4. **The `stacks/knowledge-system/agents/devops.md` supplement named in the brief doesn't exist** (the directory holds five supplements: architect, code-reviewer, product-manager, security-analyst, team-lead). I proceeded on core expertise, as the persona-loader allows.
5. **`rm` is blocked**, so the throwaway clones stay in place. The first attempt at a combined script that included an `rm` was stopped by the safety check and ran nothing; I re-ran it without the removal.
6. **No tracked file is changed except this record**, and `git status` is clean in the worktree apart from it.

## 10. The 3.14.4 offline run (D-L7′)

**Date:** 2026-12-19. **Why:** the adopters' clean environment runs Python 3.14.4, outside every offline range so far (CI 3.9 and 3.11; T124 3.9 and 3.12). Finding 1 of section 9 asked for this run before T130's first dispatch, as PR 1's D-L7 did.

| Item | Result |
|---|---|
| Build | `5d2cb9bd` (`c9d088c3` on the installed paths): a fresh `git clone --shared` of the worktree, detached, then `install.sh --source <clone>` into a new adopter root. It reported `v4.48.5-266-g5d2cb9bd`, 50 items copied. T124's roots were not touched |
| Interpreter | Python 3.14.4 (Homebrew), run from `env -i` with the clean variables of the brief and `PYTHONWARNINGS=default`, so the shipped scripts would show a DeprecationWarning or SyntaxWarning if they raised one |
| Driver | T124's, unchanged except that its roots point at the new clone and install, and a recorder logs the stderr of every script call |
| Sections | main, chains, provenance, fail, sarif, prefix, join, defects (the eight T124 ran) |
| Checks | **145 of 145 pass** with PyYAML on the path; 142 of 145 without it (see below). 3.12.11 on the same build: 145 of 145. T124's tip on 3.12 also gave 145 of 145 |
| Check results vs 3.12 | The same 145 checks in the same order, all with the same pass/fail; the detail strings are equal except for paths that name the interpreter's root |
| Outputs vs 3.12 | **1,297 of 1,297 identical** (the four canonical files, `chains.json`, the 17 trees and the manifest in every root, the joiner's file, the SARIF files, and the `report-data.typ` files), once the interpreter's own directory name is normalised. Two output kinds embed it: the `.typ` files' relative image paths, and the v4.48.4 script's `.sarif` `uri`. The 3.12 run was repeated on this build, because T124's roots were built from `d7a4ee2a` and carry different run IDs and a different layout |
| Defects caught | 9 of 9 deliberate defects, each caught by the check that guards it |
| Stderr from shipped scripts | 50 events, the same 50 as on 3.12 after paths and run IDs are removed. None is a DeprecationWarning, SyntaxWarning or FutureWarning. They are the contract's own messages (exit 4 and 5 warnings, the negative cases' refusals, `extract-report-data.py` progress lines). The 2 tracebacks are the v4.48.4 SARIF script refusing a v4.49-form input, the comparison the sarif section makes on purpose. They differ between 3.12 and 3.14 only in the `^^^^` marker lines that 3.13+ adds to a traceback |
| Wall time | 125 s for the whole driver on 3.14.4 alone. The first pair of runs shared the machine: 177 s on 3.14.4 and 186 s on 3.12 |
| Verdict | **PASS. No 3.14 incompatibility in the shipped scripts.** |

**The PyYAML dependency (an observation, not a 3.14 defect).** The first 3.14.4 run, from the clean environment as given, scored 142 of 145. The 3 misses are the US-2 #4 comparisons for `maestro-reference`, `mobile-banking-app` and `predictive-ml-app`. Both v4.48.4's and this build's `extract-report-data.py` exit 1 on those three inputs with `ModuleNotFoundError: No module named 'yaml'`, because the coverage-attestation step imports PyYAML lazily and the Homebrew 3.14.4 has none. The old and new scripts fail the same way, so the comparison has no byte-identity to test. Rerun with PyYAML 6.0.5 (the 3.14 wheel) added by `PYTHONPATH`, all 145 pass. The 3.12 run used the repository venv, which has PyYAML 6.0.3. What it means for W5′: any live step that runs `extract-report-data.py` on an input with a coverage attestation (T131's `/tachi.security-report`) needs PyYAML in the session's interpreter. Check `python3 -c "import yaml"` in the clean environment before T131, and record the result. The orchestrator-side steps in this record (stage, chains, check, joiner, SARIF) need no PyYAML.

**Not covered.** The synthetic agents stand in for the model, so nothing here tests the live sessions. Typst is not installed offline, so the PDF is not rendered.

## 11. Orchestrator decisions (session one, 2026-12-19)

Section 8's dispositions (a) to (e) stand as proposed. The seven decisions:

1. **3.14.4 offline first: done.** Section 10 passed (145 of 145, 1,297 of 1,297 outputs identical to 3.12) before T130's launch.
2. **T131's PDF input.** The PDF runs on T131's max-run directory if that run wrote `attack-chains.md`, else on T130's if it did. If neither run surfaced a chain, the PDF still runs on the max run and says so, and FR-K4.4's chains page runs on `examples/maestro-reference`'s committed outputs (the one shipped example with `attack-chains.md`), recorded as the fallback input. No extra threat-model run is added for chains.
3. **Shell: `SHELL=/bin/bash` for every W5′ session**, a recorded deviation from T073 to T075's zsh. No W5′ figure is compared with a zsh run's, so P-7's like-for-like rule doesn't bind it.
4. **R-27: the trio**, `/tachi.threat-model`, then `/tachi.risk-score`, then `/tachi.compensating-controls`, since #443's hoist changed both renderers' code. **T132's smoke run takes W-2's renamed architecture file**, and its record states the departure from PR 1's default-name run.
5. **T145 runs in T160's clone, after T160, with a second launch** if its plant is a launch variable. "The same session" in T145's text is the second working session, not one Claude Code session. T160's `WATCH_SECONDS` edit stays in that clone and T145's record says so. The shipped example's `input.md`, stateless, is its input.
6. **The published profile for T160 and T145**, as S-9's method ran.
7. **Interpreters.** Live sessions run the clean environment's 3.14.4. This orchestrating shell's is the repository venv's 3.12. Each live record says so. **PyYAML:** the manifest's dependency note makes it an adopter prerequisite for the PDF's coverage-attestation page. Before T131's PDF session, check `python3 -c "import yaml"` in the clean environment. If it fails and the input carries an attestation, the PDF session gets PyYAML on `PYTHONPATH` from a scratch directory, recorded as a deviation. Homebrew's interpreter isn't changed.

