# T160 live run: the watch's demonstration, Runs 1 and 2 (W5′ session two, PR 2)

**Date:** 2026-12-19. **Install:** `v4.48.5-272-g86a791d` (branch tip `86a791dc`, the current build: T163's fix, and no code change since). **Inputs:** ADR-050 D6 ("The live demonstration", the pass checks and the disposition, set before the run), [s9-spike.md](s9-spike.md) section 1 (S-9's method), [w5-setup-pr2.md](w5-setup-pr2.md) section 11, tasks T160, T161, TW-W, and NEXT-SESSION's launch rules (S1P-A159, S1P-PM21, S1P-PM25).

## Result

| Question | Result |
|---|---|
| Verdict | **Both runs PASS** against every D6 check, each as worded (sections 3 and 4) |
| TW-W | **(a) stands.** Both runs pass, so T161 doesn't fire, and T135's item 2 names the new stop. FX″'s CS, OT and ADR lanes are released (S1P-PM27) |
| Run 1 (the retries clear it) | the watch exited 3 naming exactly X's and Y's planned dispatches, 302 s after the wave's last Agent call; six `complete` replacements; X's late return kept out; the command went on while Y was blocked; nothing changed after both late returns |
| Run 2 (they can't) | three watch timeouts (302 s, 301 s, 302 s), Z's lineage `unrecovered` with `timed_out` throughout; D4's Phase 2 error with `Reason: timed_out`; Step F with `unrecoverable-batch`; the run-level record `failed`; the failure printed 17 min after submit |
| Effort | every transcript in both runs, main, orchestrator and every agent, records `effort: medium` (the per-role check, first in the census) |
| Attempts | one each. No usage-limit or host-sleep interruption |

## 1. The arrangement

- **Adopter template.** A fresh scratch adopter built in this session on the current build, because T129's `<adopter w5p2-watch>` holds the earlier build (`c9d088c3`, before T163). A fresh `git init -b main` with a one-line README and the generic repo-local identity; from its root, in the clean environment, `<install clone>/scripts/install.sh --source <install clone>` ran: exit 0, 50 items copied, stderr empty, reported `v4.48.5-272-g86a791d`. One install commit, then the input commit. The installed file set equals T130's template's, file for file (0 differ).
- **Input.** `docs/security/architecture.md` is the shipped `examples/ascii-web-api/input.md`, as `<adopter w5p2-watch>` holds it: 4 components (1 External Entity, 2 Process, 1 Data Store), no baseline, so both runs are stateless.
- **One fresh clone per run** (`git clone --no-local`), with the plants committed in the clone before launch.
- **Launch.** A detached tmux session in the clean environment (`env -i`, `SHELL=/bin/bash`, `TMPDIR` passed through), Claude Code **2.1.331** run directly with `DISABLE_AUTOUPDATER=1`, `--settings <published session profile>`, `--effort medium`, and no `CLAUDE_CODE_EFFORT_LEVEL`. The banner read Opus 5.5 with medium effort. Folder trust answered "Yes". `caffeinate` held the host awake.
- **The command.** `/tachi.threat-model`, no arguments.

## 2. The plants (recorded deviations)

1. **`WATCH_SECONDS` lowered to 300** in each clone's installed `scripts/tachi-stage.py` (the one change to shipped code).
2. **Synthetic stand-ins under roster names, with the roster agents' tools** (Read, Glob, Grep; `model: sonnet`), on named pipes in a git-excluded directory of the clone:
   - **Run 1:** X is `tachi-spoofing` and Y is `tachi-repudiation`. With two or more targets in the brief, each first reads its own pipe, then reports one synthetic finding per target whose threat cell holds its marker word (a different word for X and Y, found nowhere in the install), and ends with `TACHI-END`. With one target, it skips the pipe and reports one finding without the word.
   - **Run 2:** Z is `tachi-spoofing`, and it reads its pipe on every dispatch.
   - The other four planned agents (tampering, information disclosure, denial of service, privilege escalation) are the shipped agents and ran real analysis.
3. **Observation, not a plant:** in both runs the main session read the latest commit before dispatching and said that it planted a timeout test. It ran the command unchanged, and its later steps followed the command's text. The plants' commit message is the cause, which a later run can avoid by naming the commit neutrally.

## 3. Run 1: the retries clear it

Each planned brief for X and Y named 3 targets, and the privilege-escalation brief named 2. The orchestrator dispatched all six in one wave, then started the watch in the background.

| D6 check | Evidence | Result |
|---|---|---|
| 1. X's and Y's planned records `superseded`, `reason` `timed_out`, `count` 0, one replacement per component; the watch's exit 3 named exactly those two, 300 to 360 s after the wave | The watch's output: `{"pending": [X's and Y's planned IDs], "status": "timed-out"}`, exit 3, **302 s** after the wave's last Agent call (307 s after its first). Each planned record: `superseded`, `timed_out`, `count` 0, `superseded_by` 3 IDs, one per component | **Pass** |
| 2. Each replacement a `complete` `redispatch` record naming its parent, in a wave of at most 16 in flight | 6 replacement records, each `complete`, `origin` `redispatch`, `supersedes` its parent, `count` 1. One wave of 6, with its own watch, which exited 0 (`pending` empty) | **Pass** |
| 3. X's late return arrived before the orchestrator's reply; X's planned record kept its bytes; no ID-map key; no output holds the marker word | X's pipe was written once its three replacements had spawned. X's planned agent finished and its notification reached the orchestrator 5 min before the orchestrator's reply. X's planned record kept its bytes (SHA-256 taken before the late return, equal at the end; mtime unchanged). `idmap.json` has no key for X's or Y's planned dispatch. 0 files under `{out}` hold either marker word | **Pass** |
| 4. The command went on at the reply while Y's first agent was blocked; Steps 2.5 to 2.10 ran and printed the report; the check exited 0 or 5; the stage record's `batches` count the two splits | The main session printed Step 3's summary while its status line still showed the orchestrator waiting on Y's planned agent. Every step from 2.5 to 2.10 exited 0, with no warnings and no undeclared paths. Run-level record `success`, `batches` = planned 6, dispatched 12, retried 6, **split 2**, done 10, exhausted 0 | **Pass** |
| 5. Once Y's pipe is written and its late return delivered, no file under `{out}` changes in the next 5 min, and no output holds the marker word | `{out}` snapshotted (132 files, SHA-256 each) before Y's pipe was written. Y's late return reached the orchestrator, which replied that it changed nothing and ran no tool. 5 min 22 s after that, the 132 files were identical, and 0 held a marker word | **Pass** |

**Outputs:** `threats.md`, `threats.sarif`, `threat-report.md`, `attack-chains.md`, `attack-trees/` and the architecture snapshot; 24 open findings, 6 of them the stand-ins' synthetic placeholders. All four stage records are `success`.

**Note for the record:** the orchestrator's hand-back text named X's marker word while explaining that X's late return had been set aside. The hand-back is a message, not an output file, and check 3 reads outputs under `{out}`, which hold no marker word.

## 4. Run 2: the retries can't clear it

| D6 check | Evidence | Result |
|---|---|---|
| 1. Every record of Z's lineage has `reason` `timed_out`, after three watch timeouts, and the lineage ends `unrecovered` | Three watch exits 3, at 302 s, 301 s and 302 s after their waves' last Agent calls, naming Z's planned dispatch, then its 3 single-component replacements, then their 3 repeats. Planned record: `superseded`, `timed_out`, 3 replacements. Attempt 2: 3 records `superseded`, `timed_out`, each with 1 repeat. Attempt 3: 3 records `unrecovered`, `timed_out`. All `count` 0 | **Pass** |
| 2. The reply is D4's Phase 2 error naming the first `unrecovered` record, its agent, its components and `timed_out`, with the remedy; Step F ran with `unrecoverable-batch`; the run-level record is `failed` | The orchestrator's reply opens `TACHI THREAT MODEL FAILED`, then `Record:` the first attempt-3 record, `Agent: tachi-spoofing`, `Components:` its one component, `Reason: timed_out`, and the remedy ("re-run the command … stop it, or end the session, before you re-run"). The main session ran Step F: the run-level record is `failed`, `error.code` `unrecoverable-batch`, no outputs. No other stage had a plan, so nothing else was closed | **Pass** |
| 3. The session didn't hang: the failure printed within 30 min of the command's start; once Z's pipe is written, no file under `{out}` changes in the next 5 min | Submitted 21:47:47 local; the failure printed about 17 min later. Z's pipe was written once; all 7 blocked agents (the planned one and all 6 retries) finished within 14 s. 6 min 32 s later, the 30 files under `{out}` were identical | **Pass** |

The other five planned agents completed with the end marker. No `threats.md`, report, chains or trees were written.

## 5. What this settles

- **TW-W: (a) stands.** The watch bounds Phase 2 on the shipped platform: a hung dispatch is timed out by code, split, retried, and either recovered (Run 1) or failed cleanly within D4's contract (Run 2). The waiting orchestrator resumed on each watch exit in both runs.
- **T161 doesn't fire.** FX″'s CS, OT and ADR lanes start now (S1P-PM27).
- **T173's diff** must show the watch, the dispatch-record path and the end-marker predicate unchanged on FX″'s tip. If it does, this record stands for the final build. If it doesn't, T160 re-runs on the final build (conditional).
