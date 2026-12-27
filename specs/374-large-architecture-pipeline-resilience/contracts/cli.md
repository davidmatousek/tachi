# Contract: entry scripts and exit codes

> Normative for F-374. ADR-050 decision D4 (exit codes and order) and D6 (planner) owns this contract; where this file and the ADR disagree, the ADR governs. Pointers are to `b040fa1`.

## Entry scripts

Every entry script supports `--help` and `--version`. Each one:
- sets `sys.dont_write_bytecode` before its local imports (ADR-049 D8);
- refuses Python below 3.9 before any import, with exit 2. `--version` prints the script's version and the interpreter's, and below 3.9 names the version found, so the commands' Step 1 presence check stops before any dispatch (ADR-050 D4);
- writes only under `--out`, by resolved identity, and recomputes every path from `--out`, the stage and grammar-checked IDs, except the plan's digest-checked `inputs`;
- prints one JSON object on stdout, and errors on stderr. Only PR 1's two renderers, `render-risk-scores.py` and `render-compensating-controls.py`, print summary lines instead, and `tachi-stage.py baseline-index` prints one JSON object per line, one line per baseline finding (ADR-050 rev. 4). PR 2's writers print one JSON object, as every other entry does (S1P-A27).

Orchestrator fences pass literal arguments only (C6). `PLAN` below stands for `--plan ID --plan-digest HEX`: the plan ID, which overrides `current.json` (a disagreement exits 2), and the `plan_digest` that the last `plan` or `reconcile` printed (a mismatch exits 2).

### Exit codes (copied from ADR-050 D4, which governs)

| Code | Meaning | The caller's next step |
|---|---|---|
| 0 | done | continue |
| 1 | an input is missing or unreadable | stop and print the error |
| 2 | a validation, usage or guard failure; a plan digest or pointer mismatch; a forbidden character in an input (P0-4); or Python below 3.9 | stop, and run the fail step if a plan exists, with three exceptions (below) |
| 3 | batches are pending (`reconcile`), a Phase 2 wave's deadline passed (`watch`), or the ID map was refused (`plan --stage threats-md`; amended 2026-12-27, Feature 502) | after `reconcile`, dispatch exactly the listed batches, then reconcile. After `watch`, write a `timed_out` record for each listed dispatch that still has none, and the lineage rules go on (`threat-model-records.md`, "The watch"). After a refused map, repair it and plan again (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §4) |
| 4 | unrecoverable: a cap or the budget is exhausted, or a completeness or parity check failed | run the fail step |
| 5 | done, with warnings (undeclared paths, FR-E.10, R-24, a reissued ID) | print the warnings and continue |

**Row 2's exceptions** (ADR-050 D4):
- `attack-chains.py plan` and `render`: the orchestrator ignores their codes, 2 and a defect's 4 included, and continues (R-24; S1P-A93);
- `attack-chains.py check`: argparse exits 2 on a usage error, so its codes are 0, 2 and 5, and a defect is a 2 as well (S1P-A93). The command prints a 2 and continues, as R-24 asks of every chain-check event;
- `fail`: its own 2 means stop with the error, and `fail` never runs a second time.

| Invocation | Exit codes |
|---|---|
| `python3 scripts/tachi-stage.py plan --stage S --out DIR --date YYYY-MM-DD [--threats FILE] [--risk-scores FILE] [--baseline-dir DIR] [--architecture PATH] [--target DIR]` → `{plan_id, plan_digest, waves: [[{batch_id, input_path}]]}`. `--threats` is required for `risk-score`. `compensating-controls` requires `--risk-scores` and `--target` instead, and reaches `threats.md` through `risk-scores.md`'s validated `source_file` ("Readings ruled at W3", below). `threat-model`, the run-level plan, plans no units. `--architecture` is a candidate path that the shared resolver checks in code (D7). A candidate it refuses, whatever check fails, syntactic ones included, is left out of `refs`, printed on stderr and recorded as the plan's `architecture_warning`, and `plan` still exits 0 (ruled at W2). **Amended (Feature 502, 2026-12-27):** for `threats-md` alone, `plan` also reads the dispatch records and the ID map, and a refused map prints `{problems, status: "refused"}` with exit 3 (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §3) | 0, 1, 2; 3 for `threats-md` |
| `python3 scripts/tachi-stage.py reconcile --stage S --out DIR PLAN` → `{status: complete \| pending \| exhausted, plan_digest, done, waves, exhausted: [{batch_id, finding_ids}]}` | 0, 1, 2, 3, 4 |
| `python3 scripts/tachi-stage.py fail --stage S --out DIR PLAN --reason agent-not-spawned \| unrecoverable-batch \| check-failed \| render-failed [--detail TEXT]` → `{moved, restored, record}`. `--detail` is at most 500 characters and is validated as a string field. `fail --stage threat-model` also closes each open batch stage of the run ("Readings ruled at ADR-050 rev. 4", below) | 0; 2 if a guard refuses a move or the digest differs (the record is still written) |
| `python3 scripts/render-risk-scores.py --out DIR PLAN`, and `render-compensating-controls.py` with the same arguments | 0, 1, 2, 4, 5 |

### Further entry points (names settled in ADR-050)

| Invocation | Track | Exit codes |
|---|---|---|
| `python3 scripts/tachi-stage.py architecture-source --threats FILE --architecture PATH`: upserts the FR-E.18 body line, or removes a stale one (D7) | R | 0, 1, 2; 5 with a carrier warning |
| `python3 scripts/tachi-stage.py id-mark --threats FILE (--baseline FILE \| --no-baseline)`: upserts the ID high-water mark line at Step 2.7 (D7, ruling B) | O | 0, 1, 2 |
| `python3 scripts/tachi-stage.py close --stage threat-model --out DIR PLAN`: folds in the checks' hand-off files, runs the declared-paths check, then writes the stage record (D4). The fold and its exit 2 cases are `part-files.md` §6's | O | 0, 2, 5 |
| `python3 scripts/tachi-stage.py watch --out DIR DSP [DSP ...]`: Phase 2's bound (D6, "A dispatch that never returns"; S1P-A33). It waits until each named dispatch has its record, or until `WATCH_SECONDS` have passed, and writes nothing → `{status: done \| timed-out, pending: [DSP]}`: `pending` is empty on 0, and on 3 it lists the IDs that have no record, in argument order. Every refusal is exit 2, before anything waits ("Readings ruled at T162", below). Its contract is `threat-model-records.md`, "The watch" | O | 0, 2, 3 |
| `python3 scripts/tachi-stage.py baseline-index --baseline FILE`: the read-only baseline projection (ADR-050 rev. 4, C-1; S1P-A147). One compact JSON line per baseline finding, and no `threat` or `mitigation` text. It writes nothing and takes no plan ("Readings ruled at ADR-050 rev. 4", below) | O | 0, 1, 2 |
| `python3 scripts/join-threats-md.py --out DIR PLAN`: joins the `threats-md` parts (FR-O.1; the payload is item O-β, D6), and writes the `threats-md` stage record on 0 (RR3) | O | 0, 1, 2, 4 |
| `python3 scripts/attack-chains.py plan\|render\|check --run-dir DIR`. `check` also takes `--plan ID`, the run-level plan, for its hand-off file, `threat-model/<plan_id>/checks/attack-chains.json` (D13; `part-files.md` §6) | O | `plan` and `render`: 0, 1, 2, and 4 on a defect, which the orchestrator ignores (R-24); `check`: 0, 2 (argparse's usage error, and a defect), 5 |
| `python3 scripts/check-threat-model.py --run-dir DIR --plan ID (--baseline FILE \| --no-baseline)`: FR-N4.5, FR-N4.6, P-11, FR-E.10, FR-E.19's reissue check and D8's repeated-member report (R-F; erratum S1P-A19), with its hand-off file, `threat-model/<plan_id>/checks/provenance.json` (D12; `part-files.md` §6). **Amended (Feature 502, 2026-12-27):** the ID map's tests are the planner's four rules, by one function (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §5) | O | 0, 2, 4, 5 |
| `python3 scripts/assemble-report.py trees\|report --run-dir DIR PLAN`: `trees` takes the `trees` plan, runs once that stage reconciles to 0, and copies and merges the trees; `report` takes the `report` plan, which pins the trees plan, assembles the report and runs FR-K5.3, FR-K5.5 and FR-K5.7 (D14). Each writes its stage's record on 0 (RR3, ruled at rev. 3) | O | 0, 1, 2, 4 |
| `python3 scripts/generate-threats-sarif.py --threats FILE --out DIR [--architecture PATH]`: the shipped generator on the shared emitter. The path is the command's own, resolved in code (D1, D7, D8). `--architecture` is optional (S1P-A26). Step 2.10 always passes the command's `{architecture_path}`, as Step 2.7 does, and without the flag D7's chain starts at the body line. A refused candidate prints the resolver's warnings on stderr, and the exit stays 0, because Step 2.7's `architecture-source` has already reported the same refusal with exit 5 | O | 0, 1, 2, 4 |

**Helpers** (imported, never run directly; each is installed and listed under F-373's S-13 import gate):
- `tachi_parts.py`: loader, validator, identifier patterns, guards, atomic write, digest, stamp, version and the shared stage-entry path (D3, D4);
- `tachi_scoring.py`: CVSS 3.1, constants, `q1`, `band`, largest remainder and the prefix resolver (D5, D10);
- `tachi_scoring_rules.py`: R-6, R-25, R-26 and R-31 (D5, D9);
- `sarif_common.py`: the shared emitter (D7, D8);
- `tachi_parsers.py`: extended with the reference-set wrapper, `parse_correlation_groups`, the shared reference decoder (D3) and (PR 2) `parse_chain_outcome` and `attack_tree_source`.

The signatures of `tachi_scoring_rules.py` and of lane P's new `tachi_parsers` functions are frozen in [module-signatures.md](module-signatures.md) (W1, T023), together with the persisted-inputs format of `risk-scores.md` §6 and `compensating-controls.md` §7. The shared stage-entry path's names are there too (#443, items 1–4, ruled at W2′'s entry).

### Readings ruled at W1 (2026-11-22, T023)

T017's tests pin these readings for T018. The plan's halving and retry readings are in `part-files.md` ("Readings ruled at W1").

- **`reconcile`'s output** is exactly `{status, plan_digest, done, waves, exhausted}`.
  - `done` lists the finished batch IDs, in plan order.
  - `waves` has `plan`'s shape.
  - `exhausted` is `[{batch_id, finding_ids}]`.
- **`fail`'s output** is `{moved, restored, record}`. `moved` and `restored` list canonical file names, and `record` is the stage record's path.
  - The record's `error.code` is the `--reason`.
  - Under `unrecoverable-batch`, `error.batch_id` and `error.finding_ids` name the exhausted batch. When several lineages are exhausted, they name the first in plan order, and `batches.exhausted` counts them all.
- **KB 21's four moments,** the four times a `fail` can meet earlier outputs:
  - **re-run:** an earlier run's outputs survive a new run that fails before it writes, and the earlier plan directory is left whole;
  - **resume:** a later process can fail the plan using only the last `reconcile`'s digest, and an earlier digest is refused;
  - **failed run:** an earlier run's quarantined files and restored canonical files survive, and `{out}` never holds a failed file under a canonical name;
  - **`--output-dir`:** moves and restores stay inside a non-default `--out`.
- **`architecture-source`** writes from the command's own path only. When the resolver fails that path, it removes any existing line, warns on stderr and exits 5. It never falls back to the constant.
  - It keeps one line, between the frontmatter and the first `## ` heading, outside code fences.
  - A forged copy inside a fence is neither read nor changed.
- **The stamp's `renderer`** is the entry's installed file name, with `.py`, as a literal constant in each entry: `render-risk-scores.py`, `render-compensating-controls.py`, and in PR 2 `join-threats-md.py`, `assemble-report.py`, `attack-chains.py` and `generate-threats-sarif.py`. That one spelling goes in the markdown comment, in SARIF's `tachi_provenance` and in every file an entry stamps, so the name matches `INSTALL_MANIFEST.md` and `REQUIRED_SCRIPT_NAMES`.
- **`--version`** prints `tachi_parts.VERSION` and the interpreter's version on stdout, and exits 0. The refusal below 3.9 goes to stderr, with exit 2. Tests may accept either stream.

### Readings ruled at W2 (2026-11-23)

- **`plan --architecture`** goes through the resolver's own first step, `sarif_common.resolve_explicit`, which `resolve_architecture` also runs. So `plan` and the renderer agree on every check and on the warning's code and text (ADR-050 D7). `architecture-source` makes the same checks under the same code, and keeps its own detail, which says what it did to the line.
  - The pre-check that every other pointer gets (`tachi_parts.path_problem`, which exits 2) doesn't apply to `--architecture`. A control character, backslash or backtick is a refused candidate, as it is for `architecture-source`, and nothing in D7 stops a run.
  - stderr keeps its `WARNING` line, which names the candidate in escaped form and the failed check.
- **The renderers** read `refs` and `architecture_warning` from the plan, never from a batch input (`part-files.md`, "Readings ruled at W2").

### Readings ruled at W3 (2026-11-23)

- **`plan --stage compensating-controls`** (T036, as built):
  - `--risk-scores FILE` and `--target DIR` are required, and either one missing exits 2, because every evidence file resolves under the target (ADR-050 D7). A `--target` that isn't a directory exits 1, and so does a `--risk-scores` that names nothing, unless `risk-scores.sarif` lies beside it: `plan` then reads the SARIF (D8's fallback, AR-T2), and `refs.risk_scores` and `inputs.risk_scores` name the file it read.
  - `threats.md` is reached only through `risk-scores.md`'s frontmatter `source_file`, validated by `check_run_file` (D7, D8). `--threats` is optional and unnecessary, and the command passes none. One that names another file than `source_file` exits 2, because one stage reads one threat model.
  - When `source_file` can't be used, the plan has no `refs.threats` and no `inputs.threats`, each unit holds the finding ID only, nothing is carried, and a `--threats` given is ignored. stderr says so, and `plan` still exits 0.
  - `--baseline-dir` may name a run directory or a file in one, on both stages (D9).
  - A finding whose Section 7 has no Status column is scanned fresh, and nothing is carried for it (ADR-050 D2).
- **Why `threats.md` wasn't reached has no plan key.** `plan` prints the reason on stderr only. The renderer takes reachability from the plan alone, `refs.threats` and `inputs.threats`, and never resolves `source_file` a second time to find a threat model. For its stage record it re-derives the reason with the planner's reading of `source_file` and `check_run_file`. Where that check now passes, the reason says that the plan holds no `threats.md`. A test runs both readings of `source_file` over the same forms and requires the same result.
- **No `--architecture`, on either stage:** `refs` holds no `architecture`, and `plan` never fills it from D7's chain or from a snapshot. The agents read the run's snapshot, and the renderer resolves the body line and then the default (ADR-050 D7).

### Readings ruled at rev. 3 (2026-11-23, T087 and T088)

ADR-050 D6's items O-β and O-γ and its RR3 ruling set these. T092, T097, T106, T108, T109 and T112 follow them.

- **PR 2's batch-stage plans.** Each prints PR 1's `{plan_id, plan_digest, waves}`.
  - `plan --stage threats-md --out DIR --date YYYY-MM-DD` takes no `--threats`. It reads the section manifest at its fixed path (item O-β).
  - `plan --stage trees --out DIR --date YYYY-MM-DD --threats FILE [--baseline-dir DIR]` reads the joined `threats.md` and the baseline's `attack-trees/` listing (D14).
  - `plan --stage report --out DIR --date YYYY-MM-DD --threats FILE --trees-plan ID --trees-plan-digest HEX` runs after `assemble-report.py trees`. It refuses a trees plan whose digest or pointer differs, or that has a batch that isn't `done` (exit 2). It records in its `inputs` the trees plan file, `{out}/attack-trees/.manifest.json`, `threats.md` and, for `chains written`, `attack-chains.md`.
  - The `trees` and `report` plans record `params.reference_digest`, the SHA-256 of the reference set's canonical JSON, through one shared helper. The `report` plan's `refs` is `{}`, as `threats-md`'s is. A batch stage's plan records `out_snapshot` `null`, and a plan with per-section sizes records `batch_size` `null` (`part-files.md` §4 and §5).
- **What `plan` and `reconcile` print for `threats-md`.** Each wave entry is `{batch_id, input_path, part_path, section, finding_ids, rows, problem}` (item O-β; `part-files.md`, "Stage payload: `threats-md`"). The `trees` and `report` stages print PR 1's `{batch_id, input_path}`, because their agents read their batch inputs.
- **The orchestrator's return.** On success it ends with one line, `TACHI PLAN report <plan_id> <plan_digest>`: the report plan as its last `reconcile` printed it. The command passes the two values, as PLAN, to Step 2.9's `assemble-report.py report`, and to Step F's `fail --stage report` if Step 2.9 fails. On failure the orchestrator returns ADR-050 D4's error instead.
- **`fail` for a batch stage.** `fail --stage threats-md|trees|report` writes that stage's failed record and moves nothing. Only `fail --stage threat-model` moves and restores the four canonical files (`part-files.md` §5). The layer that ran the failing step runs it:
  - the orchestrator, when a batch stage's `reconcile` exits 4, an agent it dispatches can't be spawned, or the joiner or `assemble-report.py trees` exits with anything but 0. It then returns D4's error;
  - the command's Step F, with the returned report PLAN, when `assemble-report.py report` exits with anything but 0.
- **Step F's order.** On every failure path, Step F runs `fail --stage threat-model` with the run-level PLAN last, whatever an earlier `fail` returned. Only that `fail`'s 2 means stop with the error. A report plan whose digest was copied wrong still gets its record, with `fail`'s `plan-digest-mismatch` warning.
- **`assemble-report.py report` at Step 2.9** checks every input's digest except `threats.md`'s and `attack-chains.md`'s, which Steps 2.5–2.8 change by design. For `threats.md` it compares `params.reference_digest`, and for the chain file it follows the final outcome record (`part-files.md`, "Stage payload: `report`").

### Readings ruled at W2′'s entry, pass 3 (S1′, 2026-11-24)

From R3b-1's question and lanes T's and OS's tests-first readings (S1P-A42 onward). `part-files.md` holds the rest. T092, T096, T100, T106, T108, T109, T116 and T117 follow them.

- **The directory option (S1P-A42).** Every entry checks its directory option first, through `tachi_parts`' shared checks (`module-signatures.md`), so the words are one: `<option> is not a directory`, with the remedy `create it or correct <option>`. It is exit 1 for each entry whose codes include 1. It is exit 2 for `attack-chains.py check` and `check-threat-model.py`, whose codes have no 1. Then PLAN's two checks follow, exit 2, in PR 1's renderers' words. `check` and `check-threat-model.py` take `--plan ID` alone: it passes the plan allow-list (exit 2) before it becomes part of the hand-off's path. `tachi-stage.py` keeps its own `--out` check.
- **`close`'s stdout (S1P-A50).** One JSON object, `{record, warnings, undeclared_paths}`. `record` is the stage record's path, as `fail`'s is. The two lists are the record's own, so on exit 5 the command prints them without reading the record.
- **`close` has no exit 1 (S1P-A61).** A run-level plan or pointer that is missing is exit 2, with the D3 guard's message. So is a plan of another stage, a digest that differs and a pointer that disagrees.
- **PR 2's plans take only their own pointers (S1P-A63).**
  - `plan --stage threat-model` and `plan --stage threats-md` take `--out` and `--date` only;
  - `trees` also takes `--threats` and, optionally, `--baseline-dir`;
  - `report` also takes `--threats`, `--trees-plan` and `--trees-plan-digest`.

  Any other pointer flag (`--threats`, `--risk-scores`, `--baseline-dir`, `--architecture`, `--target`, `--trees-plan` or `--trees-plan-digest`) is exit 2, and nothing is written, so a stale pointer in a command line is refused, never ignored. PR 1's two stages don't change.
- **`id-mark` refuses a mark it can't compute (S1P-A54).** It exits 2 and writes nothing when this run's Section 7 can't be read, and when the baseline has no mark line and its reference set can't be read. So it never writes a mark below ruling B's rule (ADR-050 D7). A `--threats` or `--baseline` file that is missing is exit 1. A baseline whose mark line reads is enough, whatever its Section 7 holds.
- **`assemble-report.py`'s two modes (S1P-A44, S1P-A47).** `trees` exits 2 for a tree that fails a per-file check and 4 for one that is missing (FR-K5.5, early). `report` checks the trees plan it pins as it checks its own, and for both plans it compares `params.reference_digest` in place of `threats.md`'s bytes. `trees` checks `threats.md` by its bytes, because nothing writes it between the trees plan and `trees` (`part-files.md`).

### Readings ruled at T162 (S1′, 2026-11-25)

From T156's build of `watch` (`95c6a04`). `threat-model-records.md`, "The watch", holds the rest, and `module-signatures.md` the function.

- **`watch`'s codes are 0, 2 and 3 (S1P-A70).** It has no exit 1. `--out` goes through `tachi-stage.py`'s own check, D7's path rule and then a directory, but a directory that isn't there is exit 2 as well: the orchestrator starts a watch after it has written the wave's briefs into `{out}`, so a missing one is a defect in the call, not a missing input. No ID, more than 16, an ID that isn't a full match of the dispatch pattern, and an ID named twice are exit 2 too. Each refusal prints D4's message on stderr, under the banner `TACHI THREAT-MODEL FAILED`, and nothing on stdout. On 0 and 3, stderr is empty. The orchestrator treats any exit other than 0 and 3 as its own error, and the run fails.
- **Exit 3 has one meaning per subcommand** (the exit table, row 3; Feature 502 adds `plan --stage threats-md`, a refused ID map, 2026-12-27). Its caller knows which subcommand it ran, and in both cases it has work to do before it goes on, so `watch` takes no new code, and no command's routing table changes.
- **`watch`'s stdout** is one JSON object, printed as every subcommand prints one, with sorted keys and a two-space indent. So `pending` comes before `status`, and no reader depends on the order.

### Readings ruled at W2′'s batch (S1′, 2026-11-25)

From lanes OC (T116, T117), T (T108, T109) and R3b (T100). `part-files.md`, `threat-model-records.md`, `sarif-result.md` and `module-signatures.md` hold the rest.

- **`attack-chains.py plan` on an unusable input (S1P-A86).** It writes `chains.json` with the `skipped` outcome, then exits 1 for an input that is missing or can't be read and 2 for one that is there but unusable, the first such input deciding (`threat-model-records.md`). A `threats.md` over the cap is 2, as the generator and the assembler read it.
- **The chain script's other codes (S1P-A93).**
  - `render` exits 0 when it upserts a `0 chains` or `skipped` record. The input problem was `plan`'s to report. `render`'s 1 and 2 are for its own inputs.
  - A defect, an unexpected error, ends `plan` and `render` in exit 4, D4's class for a defect, which every entry's `run_entry` gives and which the orchestrator ignores like their other codes. It ends `check` in exit 2, with the shared "unexpected error" message, because `check`'s codes are 0, 2 and 5 and the command prints a 2 and goes on (R-24). A 4 from `check` would read as row 4's "run the fail step", and a chain event never stops the run.
  - `check` doesn't verify the provenance stamp or `schema_version`. FR-K4.1b asks for the counts, and like FR-K5.7 it confirms consistency, not provenance. The stamp is D4's evidence for a reader, which SC-1 and SC-3 measure live, and a writer that forges counts could forge a stamp's text too.
- **`check` and an earlier run's chain file (S1P-A91).** With a `0 chains` or `skipped` record, `check` reads the run-level plan that `--plan` names and compares the file with its pre-image. The earlier run's file is renamed and the record stands, with `chain-outcome:earlier-file-moved` and exit 5. Any other file takes D13's rewrite (`threat-model-records.md`).
- **`assemble-report.py report` (S1P-A88).** A missing `attack-chains.md` under a `chains written` record is exit 1, and a link or a file that isn't regular is exit 2 (`part-files.md`).
- **`assemble-report.py trees` (S1P-A91).** A `.md` file in `attack-trees/` that the run doesn't write is exit 4 before anything is written, FR-K5.7 applied early, beside S1P-A44's FR-K5.5 (`part-files.md`, "An earlier run's outputs").

### Readings ruled at W2′'s close (S1′, 2026-11-25)

From lane T's T110 (RD-25). `part-files.md`, "Readings ruled at W2′'s close", holds the rules in full, with S1P-A100's unit keys and S1P-A103's hand-off codes.

- **`assemble-report.py report` checks its plan's units against `threats.md` (S1P-A101, S1P-A102).** It refuses a plan whose units aren't the ones that the file implies with exit 2, before anything is written.
  - S1P-A101, `_check_plan`'s four rules: the narrated findings, the category summaries, the pattern units and the delta part.
  - S1P-A102, the rest of the list: the four section parts that are planned on every run, an analysis item for a finding that isn't open, a tree with no summary, and the roadmap rows.
  - Each from-disk check of the staged report is exit 4: the character backstop, the stamp, the tree sources (FR-K5.2) and the section numbering.
- **The codes don't change.** The entry's codes stay 0, 1, 2 and 4, and Step 2.9 sends every code but 0 to Step F. D4's table already routes both classes (row 2, a validation failure; row 4, a completeness check).

### Readings ruled at W3′'s entry (S1′, 2026-12-04)

From NEXT-SESSION.md's three items to rule early in W3′. The rulings are S1P-A104 onward. `part-files.md` holds the rest: "An earlier run's outputs" and "PR 2's plans" gain one clause each.

- **`attack-chains.py check` onto an occupied `attack-chains.inconsistent.md` (S1P-A104): accepted, and documented.** The quarantine name is one slot, as each canonical name is. The check's rename replaces a file already there, as D13's rewrite always did, so a reused `--output-dir` keeps only the last file moved aside. This is the one place where something other than this run's own output replaces an earlier run's file, and `part-files.md`'s "Nothing is deleted" now says so.
  - **Why not change it.** Refusing would leave a chain file under the canonical name beside a record that says no chain file exists, which is the reading FR-K4.1b exists to prevent, or, checked first, would skip the rewrite. A numbered or plan-ID aside name would change S1P-A62's declared-paths grammar, D13's text, `fail`'s R6 reading and every test that pins the name, inside a wave whose bound is tight. A timestamped name can't be had, because the script reads no clock. What is lost is a file that was already inconsistent or superseded, from a run whose `threats.md` a later run has already replaced.
  - **The codes and the cases that stand.** A directory at the name is still exit 2 with the record's state in the message, and a link there is replaced, never followed.
  - **Follow-up, no behavior change:** the post-wave fix pass, in `tests/scripts/test_chain_script.py`, pins three cases. (a) The `earlier-file-moved` branch over a regular file at the name: the name holds the earlier run's chain file, exit 5, and the run gains no other file. (b) The rewrite branch over a regular file at the name: the name holds this run's chain file, exit 5, `chain-outcome:rewritten`. (c) A link at the name: replaced, and its target unchanged. In `scripts/attack-chains.py`, the module docstring's "Nothing is deleted" sentence and the `AOD-SIMPLIFICATION` marker cite S1P-A104. About 0.05 d.
- **`assemble-report.py`'s names in messages (S1P-A105): RD-29 confirmed.** A name that the assembler takes from a directory listing reaches a message as `ascii` writes it, without the quotes. A name that the assembler builds from an allow-listed ID passes through unchanged by construction, and goes through the same form wherever it shares a message with listed names. No other entry echoes a listed name, so the reading stays the assembler's.
- **A directory at a name that `trees` writes (S1P-A106): checked early, exit 4.** Today `_check_listing` passes a directory at a planned tree name, because the name is in the set, and the first `atomic_write` onto it fails with `the trees could not be written (Is a directory)`, exit 4, after the trees before it are written and without naming the path. `trees` now refuses it with the listing, before anything is written. This is S1P-A91's rule for "any other file under an output name": it stops the run at the step that guards it. The code stays 4, the class that S1P-A91 gives a directory named `x.md`, so D4's routing, the command and the exit table don't change. `part-files.md`, "An earlier run's outputs", holds the rule.
  - **Owner:** the post-wave fix pass, in `scripts/assemble-report.py` (`_trees`, right after `_check_listing`) and `tests/scripts/test_report_assembly.py`. About 0.05 d.
  - **Cases:** (a) a directory at a planned tree name: exit 4 with `FR-K5.7: attack-trees/ holds <name> as a directory, where this run writes a file` and the remedy `move the file out of attack-trees/ and re-run the command`; no tree, no manifest and no record; the directory left in place; the trees plan's directory kept for diagnosis. (b) A directory at `.manifest.json`: exit 4, and no tree written, which shows the check is early. (c) A link to a directory at a planned name: replaced, never followed, exit 0, with its target unchanged.
  - **Not changed.** The write-time message stays as RD-20 pins it, because once a directory is caught early its remaining causes (space, permission) need no path to act on. `report` already refuses a directory under a listed tree name with exit 2, through the tree path guard (RD-8).
- **The plans' `inputs` names (S1P-A107): T092's planner, as built, is canonical.** It agrees with lane T's RD-4 and RD-10 and with T103's synthetic runs, so nothing changes in code. `part-files.md`, "PR 2's plans", now lists the names, so that no reader takes them from a test.
  - **Follow-up:** the fixture's trees and report notes say that "no ruling names them yet". The post-wave fix pass cites S1P-A107 there in `tests/scripts/generate_large_arch_fixture.py`, regenerates `fixtures/large_arch/pr2-runs/`, and re-runs `test_fixture_374.py`'s byte check. About 0.02 d.
- **What T096 confirms against T103 (S1P-A108).** `check-threat-model.py` reads no plan's `inputs`: the run-level plan's are `{}`. It takes `--plan` only for its hand-off path. The input names that it and T103's provenance runs must share are the record layout's: under `.tachi-build/`, `records/<d>.json`, `briefs/<d>.json`, `idmap.json`, `phase1/inventory.json` and `phase1/dispatch.json`, and a brief's `inputs` keys `architecture`, `inventory` and `dispatch_table` (`threat-model-records.md`; S1P-A62's grammar).
  - **The source.** `tachi_parts`' key sets, validators and `BUILD_DIR` are canonical. The check imports them and never restates a key or a path.
  - **The hand-off path** follows `attack-chains.py check`'s rule, in the same words. The plan passes the allow-list first (S1P-A42). The run-level plan's directory must exist with no link on the way, and `checks/` must be a directory or absent. Each refusal is exit 2, before anything changes. A second copy of a few lines is cheaper than a shared helper in `tachi_parts` now (two instances; the Rule of Three).
  - **The tests.** T103's runs hold no run-level plan, so T095's tests `materialize()` a scenario and then make one with `tachi-stage.py plan --stage threat-model` on the materialized `run/`.
  - **A disagreement.** Where the fixture and this contract disagree, the contract governs: the fixture is regenerated, and the check is never bent to fit it. If the contract itself looks wrong, the lane asks the architect before writing around it.

### Readings ruled at W3′'s close (S1′, 2026-12-04)

From lanes OC (T095, T096), P′ (T120, T121) and O3 (T097, T101, T119). Each reading was checked against the code at W3′'s integration (`6a3bf8a`, with OC's and P′'s files staged), ADR-050 and these contracts. The rulings are S1P-A109 to S1P-A117. Seven readings stand, and S1P-A115 gains one rule. Two are overruled in part, S1P-A113 and S1P-A116, both in the command's routing. `threat-model-records.md` holds S1P-A110 to S1P-A112 beside the mark and the outcome record.

- **Section 6's parity basis (S1P-A109): confirmed.** `check-threat-model.py` reads Section 6 as `output-schemas.md` writes it.
  - The counts are deduplicated. A correlation group is one unit at its Section 4a risk level, in its component's layer. A raw count follows in parentheses where it differs, and an equal one in parentheses is accepted.
  - A zero-finding layer row's state is read through ADR-047 D2's `classify_maestro_coverage_state`. Either zero-finding token passes, so the check never re-derives applicability (FR-E.10).
  - A percentage passes when it equals the share of the deduplicated total at one decimal place by plain rounding (half up) or by largest remainder. `output-schemas.md` asks for both, one decimal place and a sum of exactly 100%, and the two disagree only where the plain shares don't sum to 100, so a model that follows either line is right. The test is per cell, so a table that mixes the two passes, and no cell can be off by more than 0.1. A warning-only check (exit 5) needs no more. No change.
- **A baseline whose Section 7 the reference-set reader refuses (S1P-A110): exit 2, confirmed, with a mark line or without.** `id-mark` needs only the baseline's mark, so a readable mark line is enough there (S1P-A54). The check needs more. FR-N4.5's carry-forward rule reads the baseline's open set, and FR-E.19 reads every ID it used. Without them every carried finding would fail provenance with exit 4, under a message that blames the records. Exit 2 names the real cause and writes nothing, and Step 2.8 routes it to Step F. The codes stay 0, 2, 4 and 5.
  - **Follow-up, test only:** the post-wave fix pass adds one case to `tests/scripts/test_threat_model_checks.py`. A baseline with one readable mark line and a Section 7 that the reader refuses is exit 2, names Section 7 on stderr and writes no hand-off. Today's case has no mark line. About 0.02 d.
- **The check's mark reader is a copy of `id-mark`'s (S1P-A111): confirmed.** `tachi-stage.py` is an entry script whose name has a hyphen, so the check can't import it, and a shared helper would reopen W2's code for two instances. The parity test runs both readers over the same inputs: `_read_mark` against `_read_mark`, and `_mark_lines` against `_mark_scan`'s lines, with the frontmatter and fence cases. That is S1P-A108's rule for a second copy. A third reader moves the scan and the value reader into `tachi_parsers`, beside `parse_chain_outcome`, and both callers with them. No change.
- **What a reader shows for a record that is no form (S1P-A112): confirmed.** `chain_outcome_text` gives `skipped (outcome record malformed)` for `malformed` and `skipped (multiple outcome records)` for `multiple`, the check's own rewrite words, and neither reads as complete. `detect_artifacts` and `prepare_attack_chains` fall back to the chain file's presence only for `absent`, as `module-signatures.md` says. So a PDF built from a file that the check hasn't rewritten, or that was edited later, says what the check would have written. Only the parser's alphabet reaches the text.
  - **Follow-up, contract only:** `read_chain_outcome(target_dir)` and `chain_outcome_text(outcome)` are additive public names in `tachi_parsers`. The post-wave fix pass lists them in `module-signatures.md`, under `parse_chain_outcome`'s "Who calls it", citing this ruling. About 0.02 d.
- **Step 2's routing of the orchestrator's reply (S1P-A113): overruled in part.** Three of O3's rows stand: `agent not spawned` goes to `agent-not-spawned`, with the `Agent:` line's type as `--detail`; Phase 2's lineage error goes to `unrecoverable-batch`; and a reply that is no final reply goes to `check-failed`. The row for any other `TACHI THREAT MODEL FAILED` error is too broad.
  - **Why.** The orchestrator's batch-stage error (When a Batch Stage Fails) opens `TACHI THREAT MODEL FAILED: <reason>`, with the reason that its own `fail` used: `unrecoverable-batch` for `reconcile`'s 4, `check-failed` for its 2, and `render-failed` for the joiner or `assemble-report.py trees`. ADR-050 D6 (item O-β, "Failure and resume") has the command run the run-level `fail` with that reason. Under O3's rows, the run-level record of a joiner failure or an exhausted batch would say `check-failed`, "a completeness or parity check failed".
  - **The change.** In `.claude/commands/tachi.threat-model.md`, Step 2, item 4, add one row before the row for any other `TACHI THREAT MODEL FAILED` error. A reply whose first line is exactly `TACHI THREAT MODEL FAILED: unrecoverable-batch`, `TACHI THREAT MODEL FAILED: check-failed` or `TACHI THREAT MODEL FAILED: render-failed` goes to Step F with that `--reason`. The other rows don't change. The orchestrator has already run its stage's `fail`, so Step F's item 1 still runs only when Step 2.9 sent the run there. Owner: the post-wave fix pass, about 0.05 d.
  - **Cases,** in `tests/scripts/test_contract_text_374.py`: (a) the row exists and passes the reason it names; (b) its three reasons equal the `{reason}` values in the orchestrator's When a Batch Stage Fails, less `agent-not-spawned`, which replies in typed dispatch rule 2's form, and all four are keys of `tachi-stage.py`'s `REASONS`; (c) the specific rows, this one included, come before the two catch-all rows.
- **`--skip-report` (S1P-A114): confirmed, and the two texts agree at `6a3bf8a`.** The command parses the flag in Step 0 and sends `Skip Phase 5 (--skip-report): yes` in its prompt. It accepts a final reply that ends with `TACHI PLAN skipped` only when `skip_report` is true, and then skips Step 2.9. The orchestrator's Opt-Out Configuration names that prompt line and ends a skipped run with the same one line. `close` lists only the canonical files present, so a run with no `threat-report.md` closes. An orchestrator that skips Phase 5 by `report: false` while the flag is off ends with a line the command doesn't accept, so the run fails at Step F. That failure is loud, and the command never passes that setting.
  - **Follow-up, test only:** `test_the_orchestrators_return_line_is_the_one_the_command_accepts` still calls this an open reading. The post-wave fix pass cites S1P-A114 there and pins the orchestrator's Opt-Out fence to `SKIPPED_PLAN_LINE`, so the two texts can't drift. About 0.02 d.
- **The prompt's `Run date`, `Run ID` and output directory (S1P-A115): confirmed, with one added rule.** `Run date` is Step 1.5's `analysis_date`, the run-level plan's `--date`, so the manifest's `date`, the frontmatter's `date` and the `--date` of the `threats-md`, `trees` and `report` plans are one value. `Run ID` is Step 0's timestamp, the frontmatter's `run_id`. Step 2's item 2 sends `{output_dir}` as an absolute path, which the orchestrator requires.
  - **The added rule.** The path must be in the form that `os.path.abspath` gives: no trailing `/`, no doubled `/`, and no `.` or `..` segment, with links left as they are.
  - **Why.** The orchestrator builds every brief path and every brief input path as `{out}/.tachi-build/...`. `check-threat-model.py` compares a record's `brief` and a brief's `inventory` and `dispatch_table` as strings with the paths it builds from `--run-dir` through `os.path.abspath`. Step 0's own example ends in `/`, so without the rule one character makes every record an envelope failure, exit 4, and the run fails at Step 2.8. The comparison stays strict, because it is what catches a forged path.
  - **The change.** The command's Step 2, item 2, states the form. The orchestrator's `{out}` bullet, under "Persist the inventory", says to use the path exactly as the prompt gives it and never to add a `/` at its end. Owner: the post-wave fix pass, about 0.03 d.
  - **Cases:** (a) in `test_contract_text_374.py`, a pin on both sentences; (b) in `test_threat_model_checks.py`, a scenario whose records and briefs store paths built from a `{out}` that ends in `/` is exit 4 with `error.code` `envelope`, which shows why the rule exists.
- **Step 2.7's exit codes (S1P-A116): overruled in part.** Exit 2 from `architecture-source` or `id-mark` goes to Step F, as O3 has it: Step 1.5's plan exists, and D4's row 2 runs the fail step when a plan exists. Exit 1 must go there too.
  - **Why.** D4's row 1, "stop and print the error", is for a step that has no plan to end: Steps 0 to 1.5, and an orchestrator stage that has no plan yet. Once a plan exists, every step that stops goes through the fail step. D4's PR 1 sequence already says so ("Anything else goes to Step F"), and so do the command's overview ("a failure at any later step has a plan to end") and its checklist ("or Step F ran `fail` for it last"). A stop at Step 2.7 without `fail` leaves the run-level plan with no record. It also leaves this run's `threats.md`, with no mark line, under its canonical name, where the next run's Step 0 takes the newest `threats.md` as its baseline. `fail` moves it into `failed/`.
  - **The change.** In the command's Step 2.7, the exit-1 row of both tables (items 3 and 5) becomes "Print the error, then go to Step F with `--reason check-failed`", the reason that exit 2 already uses. No other step changes. Steps 2.8 to 2.10 already send to Step F every code they don't continue on, and no script's codes change. Owner: the post-wave fix pass, about 0.03 d.
  - **Cases,** in `test_contract_text_374.py`: (a) Step 2.7's two tables route 1 and 2 to Step F; (b) from Step 2 to Step 2.10, no routing row stops without Step F, except the chain check's 2, which continues (R-24).
- **`threats.sarif`'s `semanticVersion` (S1P-A117): confirmed.** It was ruled at W2′'s batch (S1P-A83, `sarif-result.md`): tachi's release version, `tachi_parts.VERSION`, as the generator writes it, so the three SARIF files name one tool version. T101's template and `sarif-specification.md` now say so. No change.
  - **Noted, not ruled:** the adapter copies under `adapters/` still say `schema_version`. They are outside T101's file list. Lane X decides whether PR 2 carries them or a follow-up issue does.

### Readings ruled at W4′ (2026-12-19)

From T125's review (CR2-1 to CR2-10), T126's scan (S8-1 to S8-6) and T124's observations (O1 to O8), checked against the code at `6bc13758`. The rulings are S1P-A118 to S1P-A139; `.aod/results/architect-374-w4-rulings.md` holds the table. Six go to W4′'s fix pass, eight become follow-ups that T136 files, and eight need no change. No decision of ADR-050 changes, and no script's exit codes change.

- **The architecture snapshot's name is fixed (S1P-A118, S1P-A124).** PR 2 made the snapshot load-bearing: the orchestrator stops before Phase 1 without `{out}/architecture.md`, and the briefs and the populator read it. So the command's Step 1.4 copies the architecture file to `{output_dir}/architecture.md`, whatever the source file's name, and `{architecture_filename}` is retired. The snapshot is no longer "informational only", and no text says to skip the populator when the snapshot is missing: that case now stops at Phase 1. `check-threat-model.py` accepts only `{out}/architecture.md` as the briefs' snapshot (`threat-model-records.md`, "The check over the records").
- **A finding's layer in Section 6's parity (S1P-A119).** ADR-050 D2's chain falls through a link only when the link has no value. A non-blank layer cell decides: `L1` to `L7` by number, and any other value, `Unclassified` above all, as Unclassified. Only a missing or blank cell falls back to the component's layer. That is how the SARIF generator, the scorer renderer and `attack-chains.py` read it. The check keeps the inventory's layer as the fallback, because the inventory is Section 1's source in the same run; one shared layer helper is a follow-up (S1P-A125).
- **Every inventory component has a dispatch row (S1P-A120).** `threat-model-records.md` already says "one row per component", and `tachi_parts.validate_phase1_dispatch` leaves both directions to the check. The check's envelope now tests the missing direction: an inventory component with no row is an envelope problem, exit 4. A row with empty lists is a row.
- **Every routing table after Step 1.5 has a row for an unexpected code (S1P-A121).** Erratum to S1P-A116: Steps 2.8 and 2.10 did not already route every code. An interpreter-level exit 1, or a traceback from `close`, matched no row. Step 2.8 item 1 gains `anything else` → print the error and run the provenance check (R-24). Step 2.8 item 2 and Step 2.10 item 2 gain `anything else` → Step F with `--reason check-failed`. S1P-A116's case (b) gains: each routing table in Steps 2.8 to 2.10 has an `anything else` row.
- **The failure message's length (S1P-A134).** D4's form is up to four lines: `StageFailure.text` leaves out a line whose value is empty. The run-level `fail` has no batch, so it prints three lines, or four for `agent-not-spawned` with `--detail`. Step F's "four-line" is reworded to name no count. No code changes.
- **Dropped SARIF keys (S1P-A133).** `sarif-result.md` records that S1P-A28's rule is "no other key", so 17 keys are gone, not 7. For T135: item 1 says "every key that no contract names", then lists the seven the old generator wrote and the ten the old example files carried.

### Readings ruled at ADR-050 rev. 4 (FX″, 2026-12-19)

C-1 (carried rows by reference, with a shipped baseline projection), S1P-A150 (the run-level `fail` closes open batch stages) and S1P-A153 (the report's `tree_paths` as data), as the PM's S1P-PM18 and S1P-PM20 approve them. `part-files.md`, "Stage payload: `threats-md`" and "The report's `tree_paths`", and `threat-model-records.md`, "The section manifest", hold the payload rules. No exit table changes, and every script keeps its codes except the new subcommand's.

- **`plan --stage threats-md` (C-1).** It still takes `--out` and `--date` only (S1P-A63), and the baseline still reaches it through the section manifest.
  - **The pointer.** It resolves the manifest's `frontmatter.baseline.source` with the shared resolver, as the trees stage resolves `baseline.source` (R-6). A resolved file is pinned in `inputs` as `baseline_threats`, `{path, sha256, bytes}`, and `refs` is `{"baseline_dir": <its run directory>}` in place of `{}`.
  - **A baseline it can't use** (refused by the resolver, missing, or not read by the reference-set reader in the table form) is not pinned and never read. `plan` prints why on stderr, records `params.full_form` `true`, keeps `refs` `{}` and exits 0. A refusal is not exit 2, because a run with no usable baseline still writes every row in the full form.
  - **No baseline** (`baseline.source` null): nothing is pinned, `refs` is `{}`, and `params.full_form` is `false`.
- **The wave entry** for `threats-md` is `{batch_id, input_path, part_path, section, finding_ids, rows, problem, full_form}`. `full_form` is the plan's `params.full_form`, on every entry and every attempt, so the instruction survives a retry whose `problem` is a validation detail.
- **`reconcile` holds a `threats-md` part to the pinned baseline,** as it holds a `trees` part to its tree files. A reference-form item with no usable baseline row in its table kind is `invalid` (`no baseline row`), and so is a full-form `UNCHANGED` item whose copied cells differ from a usable row's (`differs from the baseline row`). Each is retried with the same units, under §4's budget. One reader of the baseline's rows serves `reconcile`, the joiner and `baseline-index`, so the three can't disagree about a row.
- **`join-threats-md.py`** copies the carried cells, re-checks the resolution as a backstop (exit 2), proves the carried cells from disk for both forms (exit 4), and stamps the baseline's digest. Its codes don't change.
- **`baseline-index --baseline FILE` (C-1, part 2).**
  - **Input.** `FILE` is the baseline `threats.md`. It passes the shared resolver's checks for a baseline path, the ones `plan` applies to `baseline.source`, and the D3 input cap, before anything is read.
  - **Output.** One compact JSON object per line (`separators=(",", ":")`, ASCII-only, so no control or bidi character reaches the reader raw), one line per finding row of the eight category tables, in template order and then row order. When two rows name one ID, the first wins. The keys, in this order:
    - `finding_id`, as the baseline spells it;
    - `table`, the category key (`spoofing` … `llm`, item O-β's);
    - `component`, `likelihood`, `impact`, `risk_level` and `maestro_layer`, the row's cells as the reader returns them;
    - `owasp_reference`, the cell in `agentic` and `llm`, and `null` in a STRIDE table;
    - `pattern`, the cell of that ID's Section 7 row, or `null` when Section 7 has no row for it or isn't in the table form.

    **Amended (Feature 502, 2026-12-27;** `specs/502-baseline-match-by-code/contracts/idmap-check.md` §6**):** the tenth key, `location_key`, is gone with Phase 3's match, so a line holds these nine.

    A cell that the baseline's table lacks is `null`. No line holds `threat` or `mitigation`, and no other prose.
  - **Exit codes.** 0: printed, which may be no line for a baseline whose tables have no rows. 1: the file is missing or can't be read. 2: a usage error, a path the resolver's checks refuse, a file over the input cap or not UTF-8, or a file that holds none of the eight category tables' headings. On 1 and 2 nothing is printed on stdout, and stderr says why in D4's form.
  - **The orchestrator's reading (S1P-PM28's ride-alongs, T168).** Any non-zero exit means the baseline is unparseable: the orchestrator logs the warning and runs stateless, as Phase 0 already does for a baseline it can't parse. A stateless run writes no `UNCHANGED` item, so nothing depends on the projection.
- **The run-level `fail` closes open batch stages (S1P-A150).** `fail --stage threat-model` first closes each PR 2 batch stage, in the order `threats-md`, `trees`, `report`, whose `.tachi-build/<stage>/current.json` exists under `--out` and whose current plan has no stage record:
  - **Trust.** It reads the plan by its pointer and computes the digest itself, the SHA-256 of the plan file's text, as `trusted_plan` checks it, so it takes no new argument.
  - **The record.** It writes that stage's `failed` record with the run's `--reason` and `--detail`, and the plan's own `batches`, `overflow_events` and `retries`, with `counts` `{units}`, as a batch stage's failed record holds them (`part-files.md`, "The stage records"). It restores the stage's pre-images, which a batch stage doesn't have, and keeps the plan's directory.
  - **Skips.** A stage that already has a record is left untouched, so Step F's item 1, which closes the report stage when Step 2.9 sent the run there, never collides with it. A stage with no pointer has nothing to close.
  - **A plan it can't trust** (missing, stale, of another stage, or whose pointer disagrees) is not closed. The run-level record gains the warning `open-stage-not-closed:<stage>`, whose detail is the trust check's reason, and the run-level record is still written. The refusal never changes `fail`'s exit code.
  - **What doesn't change.** `fail`'s arguments and stdout, the run-level record's schema, Step F's two items and the order in which it runs `fail`. Each closed stage's progress is in its own record.

