# Checkpoint P1′: PR 2 against its contract (T073)

**Date:** 2026-12-23. **Reviewer:** architect. **Subject:** `37fa103d` (code `5a39ca8a`), the diff `main...5a39ca8a`, read against `contracts/pr2-detection.md` (rulings 1 to 50, §1 to §12), the amended ADRs (018, 020, 026, 031, 047, 050) and F-374's `module-signatures.md`.

**Result: APPROVED_WITH_CONCERNS.** All 50 rulings are in the code, or in the text that they name, as ruled. §5, §7, §7a, §9, §11 and §12 match the code in their commands, key sets, types, limits, fixed texts, exit codes and refusals. The pinned-digest chain from `layers` and `reassess-plan` through `reassess-check` and the joiner is closed. It has one gap at its last link: `check-threat-model.py` never holds its own `--baseline` to the baseline that the pass and the plan were made over (CK-1, MEDIUM). There is no HIGH, so nothing has to be fixed before L5 and L6 (L-10). The seven findings wait for T079. Six readings are proposed as rulings 51 to 56. Three of them touch what users see, and the PM confirms those.

**L6 (T077).** Nothing in `orchestrator.md`'s pass text or in `/tachi.threat-model` would stop L6 from giving a valid result. The pass has had no live run, so five things are for L6 to log (see the end).

**How this was checked.** By reading the code beside the contract, line by line. Then the readings were confirmed by probes that imported the shipped modules on a scratch copy: the Section 4c row reader over 103 shipped and fixture `threats.md` files, the calibration rounding over about 80,000 `(high, total)` pairs, and the unassessed warning's detail with five failed routes. No suite was run: T072 owns them. `git status --short` is clean except for this record.

## Findings

| ID | Severity | Where | What goes wrong | Confirmed by | Smallest fix | Files the fix touches | When |
|---|---|---|---|---|---|---|---|
| CK-1 | MEDIUM | `scripts/check-threat-model.py:956-998` (`_check`); contract §9 | **The check's baseline isn't held to the pinned one.** `_check` reads the `--baseline` file that it is given, and uses it for the provenance classes, the reissued-ID warning and the `reassess:lowered` notes. It reads `agp.json`, `plan.json` and `checked.json` at the plan's digests, but it never compares the baseline's own digest with their `baseline_sha256`. Called with another baseline than the one `layers` was given, the check works over the wrong file, and its notes can name the wrong old values. It can also pass when it should fail. Each call uses the same `baseline_path`, so only a wrong call gets there. With `--no-baseline` on a baseline run, the carried findings fail the provenance check anyway | Reading: `_check` never hashes `baseline_text`, and `pinned_documents` compares only the three pinned files | When the check is given a baseline, compare `sha256` of its bytes with `checked.json`'s `baseline_sha256`. A mismatch is a provenance error of the `unpinned` kind: "the baseline is not the one that the re-assessment pass was made over". With `--no-baseline`, `agp.json`'s `baseline_sha256` must be null, or the same error. The strict UTF-8 decode and re-encode give back the bytes, so `text.encode("utf-8")` is hashed. Needs ruling 55 | `scripts/check-threat-model.py`, `tests/scripts/test_threat_model_checks.py`; contract §9 (one sentence) | T079 |
| CK-2 | LOW | `scripts/join-threats-md.py:298-310` (`_outcomes`), `:312-341`; `scripts/tachi-stage.py:2567`; contract §7a item 3, last bullet | **The joiner's V3 branch is dead today, and it isn't fully right if V3 fires.** Reach: `_run_pins` (`tachi-stage.py:1299`) pins both pass files whenever the manifest names a baseline source. `validate_sections` makes `resolved` null exactly when there is no source, and the plan is digest-checked. So no plan that this release writes reaches the branch. Defect under V3: `layers` leaves out of `agp.json` a carried `AGP-` finding on a removed component (§2), because `reassess-check` resolves it. Under V3 nothing does, and §7a's V3 text has the orchestrator write it UNCHANGED. Then `_check_sets` finds an open `AGP-` ID that is neither `kept` nor `new`, and the join exits 2 | Reading (both halves) | See the ruling on point 2 below: keep the branch until L6 has evaluated TW-CTX. If V3 doesn't fire, delete it in T079 (ruling 54). If it fires, `layers` keeps a removed component's `AGP-` findings in `carried` under V3, beside the planner change that V3 needs anyway | Removal: `scripts/join-threats-md.py`, `tests/scripts/test_threats_md_join.py`, contract §7a. Under V3: `scripts/tachi-stage.py`, `tests/scripts/test_tachi_stage.py` | T079, after L6 |
| CK-3 | LOW | `scripts/tachi-stage.py:2913`; contract §5, "A `changed` verdict whose fields equal the baseline's" | **The equality test is exact, and the joiner's isn't.** Input: a `changed` verdict whose `mitigation` equals the baseline's but for a trailing space. Result: the outcome is `updated`. The joiner strips the value (`_overlay`), and `_plain` finds no change. So the finding is UPDATED and Section 8's line lists no change, only the reason | Reading | Compare `value.strip()` with `row[key].strip()` before an outcome is `updated` (ruling 56) | `scripts/tachi-stage.py`, `tests/scripts/test_reassessment_pass.py` | T079 |
| CK-4 | LOW | `scripts/check-threat-model.py:648-662` (`_unassessed_detail`); contract §9 | **With five or more failed routes, the route sentences alone pass 500 characters.** Probe: five routes of 40 findings each, all unassessed. The detail is cut inside the fifth route's sentence ("…The denial-of-service agent gave no usable verdict (the agen... and 200 more"). The count is right, and Section 8 still lists every ID. A route's name can be lost | Probe | Above two routes, the routes go in one sentence: `The agents of <k> routes gave no usable verdict: <route> (<reason words>, <n>), …. ` This is a fixed text, so the PM words it | `scripts/check-threat-model.py`, `tests/scripts/test_threat_model_checks.py`; contract §9's table | T079, or a follow-up |
| CK-5 | LOW | `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md:278` | **The brief's step 2 differs from `orchestrator.md`.** It sends the pass "all in one wave" and names no `description`. `orchestrator.md:453` gives `description` as the route (ruling 47) and, when timed-out agents leave no room, starts the rest as a further wave. The orchestrator must Read this brief in Phase 1 (`orchestrator.md:211`), so it holds both | Reading | Step 2: add "`description` is its `route`, and ` retry` follows it in the retry wave", and "only the ones that fit, and the rest as a further wave" | `.claude/skills/tachi-shared/references/dispatch-record-brief-shared.md` (and any test that pins its text) | T079 |
| CK-6 | LOW | `.claude/agents/tachi/orchestrator.md:783`; `scripts/tachi_parts.py:1982` (`baseline_item`) | **NEXT-SESSION point 1.** A Section 4c reference item whose baseline row has no usable `last_risk_level` (or a blank component or threat) is refused, and the full-form rewrite copies the projection's level. When that level isn't one of the five, the item loader refuses the rewrite too, and the batch exhausts (exit 4). See the ruling on point 1 below: no supported baseline reaches it, and it isn't new in PR 2 | Probe: 0 of 103 shipped and fixture `threats.md` files has such a row among its open findings | None in PR 2. Record it as a known limit of a damaged baseline, for carried and resolved rows alike, in a follow-up issue | none | Follow-up |
| CK-7 | LOW | `scripts/tachi_parts.py:770` and `:519`; contract §11 | **The return file's cap doesn't cover the largest `text` that §5 allows.** `text` may hold 131,072 characters, and the file's cap is 256 KiB. Text that is mostly non-ASCII, or that the orchestrator writes as `\u` escapes, passes the cap well below 131,072 characters. A route's realistic reply (40 verdicts, about 76,000 characters at most) fits even in three-byte UTF-8. Over the cap, the route is `invalid`, and the run goes on | Reading | Raise `REASSESS_RETURN_SCHEMA`'s cap to 1 MiB (six bytes for each of 131,072 characters, plus the keys), or lower the `text` limit to fit. A contract value | `scripts/tachi_parts.py`, `tests/scripts/test_tachi_parts.py`; contract §11 | Follow-up |

## The rulings, one by one

| Ruling | In the code or the named text, as ruled? | Where |
|---|---|---|
| 1 | Yes | `tachi_maestro_rules._stateful` (name or type, then own words); `_has_token` alone for `inter_agent_channel` |
| 2 | Yes | `_is_agent`: a keyword in the name, or in `_own_words_hold` |
| 3 | Yes | `RULES`' token lists and `_says`'s whole-word and stem match; no plurals |
| 4 | Yes | `maestro-agentic-patterns-shared.md` sections 1.3 and 1.4 hold the same tokens as the YAML and the module |
| 5 | Yes | `_agp_cells`: MEDIUM, MEDIUM, Medium; ASI-07, ASI-06 and ASI-08 |
| 6 | Yes | `multi_agent` reads names and descriptions only |
| 7 | Yes | the eight types and five signatures of §3 |
| 8 | Yes | `assign_layer`: `""` with `none`; `validate_layers` holds the three together |
| 9 | Yes | `TOKEN_ROUTES`, `LLM_2025_TO_2026`, `_PREFIX_ROUTES` and `_DEFAULT_ROUTES` |
| 10 | Yes | `generate_agp`: `holds.get("none", gate.passed)` |
| 11 | Yes | `architecture_change` and the cap walk. The release note is T081's |
| 12 | Yes | `_reassessment` test 3. The heading's line stays in `unnamed_lines` |
| 13 | Yes | `parse_finding_layers` keeps the two finding-level steps when `component_layers` is `None` |
| 14 | Yes | `_renames_and_removed`: `changed` state, held by the baseline's copy and not by this run's |
| 15 | Yes | `orchestrator.md:522` and `:580` |
| 16 | Yes | `layers` reads both copies. `agp.json` holds `baseline_sha256`, `facts` and each `resolved` entry's `condition` |
| 17 | Yes | the joiner's `_patterns`: planned, else carried, never classified |
| 18 | Yes | `_threats_md_baseline` gives `full_form`, and the checks stand |
| 19 | Yes | `tachi_parts.line_list`, and the input's text from the copy whose sign the number has |
| 20 | Yes | `reassess-input`'s `architecture` and `changes`; each line once |
| 21 | Yes | `_route_return` and the verdict loop of `reassess_check` |
| 22 | Yes | `reassess-check`'s printed object. `orchestrator.md:443` reads nothing under `reassess/` |
| 23 | Yes | `_PHASE1_PINS` and `_PASS_PINS`. The stamp's `sources` holds every input's digest by name |
| 24 | Yes | `REASSESS_FIXED_PROMPT`, the joiner's constants, `LIFECYCLE`, the calibration text and each warning's and note's detail, compared word for word |
| 25 | Yes | the four codes hold no count |
| 26 | Yes | `NOTE <code>: <detail>` on stderr |
| 27 | Yes | `_delta_notes`, "Updated in this run" |
| 28 | Yes | `ThreatsMdSection.filled`, and the `code` kind with no unit |
| 29 | Yes | `near` takes both runs' neighbours and a renamed neighbour's old name |
| 30 | Yes | `_carried_cells`. `left_out` gets `invalid` before the cap's walk |
| 31 | Yes | `validate_reassess_input` and `validate_reassess_plan` take `component` as text |
| 32 | Yes | `validate_reassess_checked` |
| 33 | Yes | `_baseline_open` takes the IDs from `parse_reference_set`. `baseline_rows`' `resolved` takes Section 7 |
| 34 | Yes | `layers`: the mark, or the highest open or resolved `AGP-`, and never below an open one |
| 35 | Yes | the Re-assessment Reply section and the rubric |
| 36 | Yes | both agents' step 4 equal §8a's blocks character for character. The examples are as §8a says |
| 37 | Yes | the two extractors, through `parse_finding_layers` when the column is there |
| 38 | Yes | `_category_rows`, and F-374's `part-files.md` `category_row` bullet |
| 39 | Yes | a component missing from the baseline's Section 1 has empty `changes` and its current `inventory` |
| 40 | Yes | a row is tested only for a would-be candidate |
| 41 | Yes | no pinned baseline gives `carried_agp_patterns` `{}`, so an em dash |
| 42 | Yes | `tachi_parsers.carried_agp_patterns`, steps 1 to 5, shared by `layers` and the joiner |
| 43 | Yes | `pinned_documents`: a missing or unloadable `current.json` or plan is an `unpinned` provenance error |
| 44 | Yes | `reassess_check` reads `phase1/inventory.json`, which the plan pins |
| 45 | Yes | `_route_return`: missing counts as `failed`. An `invalid` first file stops there |
| 46 | Yes | `close_stage` adds `advisories` only when the record holds it. The check's stdout always has it |
| 47 | Yes in `orchestrator.md`; the brief lags (CK-5) | `orchestrator.md:453` and `:471` |
| 48 | Yes | `baseline_problem`: no exemption for a full-form 4c item. The joiner writes over each reason it holds |
| 49 | Yes | `_outcomes` is `{}` with no baseline. `_carried` and `overlaid_keys` exempt only what `checked.json` writes |
| 50 | Yes | `schemas/finding.yaml` and `finding-format-shared.md`: code assigns the layer, the joiner writes it, and no agent sets it. No enum changed |

## Section by section

| § | Matches? | Notes |
|---|---|---|
| 1 Inventory `/2` | Yes | `trust_level` added, the layer removed, only `/2` loads. `trust-label:differs` compares through `name_key` and skips a zone that only one side has |
| 2 `layers.json` | Yes | One entry for each component, in the inventory's order. The joiner refuses a `layers.json` whose names aren't the inventory's |
| 3 Rules module | Yes | Layer tie-break (last end, then longer, then lower layer), own words, the agent and gate tests, R-01 to R-06, `AGP-` targets, `threat` and `mitigation` split at "Recommended controls:", the first failing `condition`, and routes. Pure: no file, no input-built pattern |
| 4 Item forms | Yes | Reference forms for UNCHANGED, UPDATED and Section 4c. Rulings 48 and 49 hold |
| 5 The pass | Yes, except CK-3 | `reassess-plan`'s order of reads, its Phase 2 gate and the existing-returns refusal; renames and `removed` from one function for both commands; `why` in order; the usable row; the cap's walk; `dispatches` in `ROUTE_NAMES` order; `plan.json` written before the inputs, with no carried text; the input's limits and character sink; the prompt; the return file's rules; the watch's closed route set, deadline constant and exits; `reassess-check`'s order of outcomes (removed, then `agp.json`, then the verdict) |
| 6 Layer readers | Yes | One source when the column exists. The fallback is for older files only |
| 7 Joiner rows | Yes | UPDATED overlay and matrix risk, the three 4c reasons and the condition words, `line_list`, Section 4b's order, the deduplicated layer table and Lifecycle with its constants. The `Related:` line is appended only after the cell check, with at most 5 IDs and then `and <n> more` |
| 7a Who decides | Yes, except CK-2 | Code decides, the orchestrator writes by reference, and the joiner proves it: statuses, both sets, the `AGP-` cells in both tables, and the exemptions of the read-back and of `reconcile` |
| 8 Calibration | Yes | Integer comparison. Shares are rounded half up: about 80,000 pairs agreed with an independent `Decimal` rounding. The six count keys are always present |
| 8a Rubric and agents | Yes | See ruling 36 |
| 9 Warnings and notes | Yes, except CK-1 and CK-4 | Codes, details, reason words, the singular forms, the 500 and 2,000 limits and their `and <n> more` endings |
| 10 Tests | Present | The modules and their wiring are T072's to run |
| 11 Key sets, types, limits | Yes, except CK-7 | Every key set, closed value and cap in the tables. The declared paths cover the 14 routes' three files each, and no other name |
| 12 Commands | Yes | Arguments, exits and printed objects. `--retry` without `--pass` is exit 2. The 14-route limit follows from the closed set with no repeats |

**The provenance chain.** `layers` stamps `agp.json` with the baseline's digest, or null. `reassess-plan` refuses an `agp.json` made over another baseline and stamps `plan.json`. `reassess-check` refuses either file over another baseline and stamps `checked.json`. `plan --stage threats-md` pins all five files and the baseline, and refuses any `baseline_sha256` that isn't the pinned baseline's, or a non-null one with no baseline. It needs both pass files whenever the manifest names a baseline source. `reconcile` and the joiner read only the pinned bytes, and the stamp covers each digest. `check-threat-model.py` finds the plan through `current.json` and holds each of the three files to its pinned digest (ruling 43). The one gap is CK-1: the check's own baseline argument.

**ADRs and F-374's signatures.** ADR-018 (the delta rule, who decides, three causes of RESOLVED), ADR-020 (name first, last keyword wins, code assigns), ADR-026 (patterns in code, R-02 and R-04 conditions, tool servers out, `AGP-` from the architecture), ADR-031 (stakes set impact), ADR-047 (the joiner writes the token) and ADR-050 (D1's six surfaces, D2, D3's pins, D4's order, D6's pass and watch, D11 and D12) state the rules as the code applies them. `module-signatures.md` matches: the additive keys, `component_layers`, `watch_reassess`'s signature and the provisional constant on its own line. It names `REASSESS_ROUTES` where the code checks `ROUTE_NAMES`; a test holds the two equal.

## Rulings on NEXT-SESSION's two points

**Point 1: a resolved finding with no usable row (CK-6). It is reachable only from a damaged or edited baseline, and it isn't a HIGH.**
- *Reach.* The 4c reader takes `component`, `threat` and `last_risk_level` from the category row, else from Section 7's. Over 103 shipped and fixture `threats.md` files, the older shipped models included, no open finding's row fails it. A baseline that the joiner wrote can't have one, because the item loader refused any other value when that baseline was joined.
- *Not new.* The same row fails the same way if the finding stays open. An UNCHANGED reference item with that row is refused, and its full-form rewrite copies the same unusable level from the projection. Since F-374 rev. 4, such a baseline has ended in an exhausted batch with D4's message, which is loud and names the batch. PR 2 adds two more ways for such a row to be carried, and no new failure.
- *Ruling.* No change in PR 2. A follow-up issue records the known limit for carried and resolved rows alike. The way out, a usable level for a damaged row, is a product question: tachi would be writing a rating that nobody gave.

**Point 2: the joiner's V3 branch (CK-2). It is dead today, and not fully right. Keep it until L6, then delete it unless V3 fired.**
- *Dead.* Every plan that this release writes pins both pass files on a baseline run. A hand-made plan can't reach the branch, because the plan and the manifest are digest-checked.
- *Not fully right.* A carried `AGP-` finding on a removed component would fail the join under V3 (CK-2).
- *Why keep it for now.* TW-CTX at T077 can still fire V3 ("lower P-7's cap first, then V3"). The branch is half of that valve, and the planner change is the other half.
- *Ruling 54.* If L6 doesn't fire V3, T079 deletes the branch. `_outcomes` then needs the pass pins whenever the manifest names a baseline, and §7a item 3's V3 bullet goes with it. If V3 fires, CK-2's `layers` change goes in with the planner's.

## Proposed rulings (readings where the code differs from the contract's words and the code is right, and the contract changes the findings need)

| # | Ruling | Section | Users see it? |
|---|---|---|---|
| 51 | **`checked.json`'s `component` is this run's spelling whenever this run's inventory holds the name by `name_key`**, not only after a rename. `_checked_component` maps the cell through `renames`, then to the inventory's spelling. So a carried row whose baseline wrote `api gateway` shows `API Gateway` when this run's Section 1 does. Then the row, Section 1 and the layer lookup agree. §7a item 1's "It differs from the baseline's when P-10 matched a rename" gains "or when this run spells the same name differently" | §7a item 1 | **Yes**: a carried row's Component cell takes this run's capitals and spacing. PM confirms |
| 52 | **"Generated `AGP-` findings are never candidates" (§5) means every `AGP-` finding, carried ones included,** as S-13 and FR-13.1 say ("every carried, non-`AGP-` finding"). `agp.json` alone decides a carried `AGP-` finding, kept or resolved, so none is ever UPDATED | §5 | **Yes**: a carried `AGP-` finding is UNCHANGED or RESOLVED, never UPDATED. S-13 already says so. PM confirms the wording |
| 53 | **`ignored` also counts an entry that isn't an object or has no allow-listed `finding_id`.** Such an entry names no candidate, so it is "an ID outside the route's candidates" | §5 | No |
| 54 | **The V3 branch is deleted in T079 if L6 doesn't fire V3** (point 2 above) | §7a item 3 | No |
| 55 | **`check-threat-model.py` holds its `--baseline` to `checked.json`'s `baseline_sha256`, and `--no-baseline` to a null `agp.json` digest.** A mismatch is a provenance error (CK-1) | §9 | No: an error, only on a wrong call |
| 56 | **A `changed` verdict's field "equals the baseline's" when the two are equal once their edge whitespace is stripped**, as the joiner already compares them (CK-3) | §5 | **Yes**: no UPDATED status without a visible change. PM confirms |

## What L6 should log

Nothing below blocks L6. Each is a first-run unknown, and every failure listed costs a route's findings (UNCHANGED, with a warning), never the run.

1. **Verdicts, not findings.** No threat agent's spec names the pass. Only the fixed prompt and the Re-assessment Reply section in `finding-format-shared.md` turn a detection agent into a judge. If a route gives "no usable verdict" because its agent wrote findings, T079 adds one line to the 14 agent specs and the six adapters: "When your prompt names a re-assessment input, follow the Re-assessment Reply section instead of the steps below".
2. **The return files load.** The orchestrator copies the block into a JSON string. An escaping slip makes that route `invalid`. Log each file's outcome.
3. **The end marker.** `TACHI-END` is shown in its own fence, as Phase 2's is, and Phase 2's live runs end correctly with it. Log any reply whose last line is a fence.
4. **Durations.** Log each dispatch's duration against `WATCH_SECONDS_REASSESS` (D6's re-amendment rule, §5).
5. **TW-CTX** with the pass in, and the closing summary's `Notes` and warnings (S-11).
