# Contract: PR 2, Detection (FR-10 to FR-20)

The item forms, the layer source, the verdict and return files, who decides and writes each baseline finding's fate (§7a), and the pass's deadline (P-13), written before PR 2's first build wave so that lanes D2 to D4 can work against D1's files. A change goes back to the architect.

## 1. `inventory.json`: `tachi.phase1-inventory/2` (P-5, FR-19)

| Key | Change from `/1` |
|---|---|
| `components[].maestro_layer` | **Removed.** Code assigns layers (§2) |
| `trust_zones[].trust_level` | **Added**: the zone's label exactly as Section 2's Trust Zones table will show it, at most 200 characters |
| everything else | Unchanged |

`validate_phase1_inventory` accepts only `/2` from this release. A `/1` file stops the run before Phase 2, with the usual exit, because the orchestrator that writes it ships in the same release.

`check-threat-model.py` warns `trust-label:differs` when a Section 2 Trust Level cell differs from the inventory's `trust_level` for that zone (L-10; a provenance warning code, §9).

## 2. `phase1/layers.json`: the one stored layer source (FR-18, FR-19)

Written by `tachi-stage.py layers <out>` after Phase 1, and read by the orchestrator (for the briefs), the joiner, and every reader through §6. The same command writes `phase1/agp.json`, the `AGP-` plan (§3). It reads the inventory, the flows and the baseline `threats.md`'s `AGP-` rows and high-water mark. `reassess-plan` reads `agp.json` and never writes it (M-6).

```json
{"schema": "tachi.layers/1",
 "components": [{"name": "...", "layer": "L3", "keyword": "orchestrator", "rule": "name"}]}
```

- **`rule`** is `name`, `type-description` or `none`. With `none`, the layer is `Unclassified`.
- **The order** is the inventory's.
- **The joiner** writes each `layer` into the components table and into every finding row on that component, carried rows included (OQ-5).

## 3. The rules module: `scripts/tachi_maestro_rules.py` (FR-17, FR-18, FR-20, P-6)

```python
def assign_layer(name: str, dfd_type: str, description: str) -> LayerAssignment   # layer, keyword, rule
def multi_agent(components: Sequence[Component], flows: Sequence[Flow]) -> GateResult   # passed, agents, reason
def classify_pattern(finding: FindingText, gate: GateResult, component: Component,
                     flows: Sequence[Flow]) -> str    # a pattern token or "none"
def generate_agp(gate: GateResult, architecture: Architecture, baseline: BaselineAgp) -> AgpPlan
def route(finding_id: str, owasp_reference: str) -> str   # one agent name
```

- **Layers.** A word list per layer, with stems, matches the name first.
  - When several layers match, the keyword nearest the end of the name wins.
  - When the name matches nothing, the type and description are used.
  - Every keyword list is stated in `maestro-layers-shared.md` word for word, and a drift test reads it.
- **The multi-agent test.** Its components count only when they are agents. A component whose name or type matches the tool-server rule (`tool server`, `mcp server`, `mcp`, `plugin host`, `function server`) isn't one (M-3).
- **Patterns.**
  - R-01 to R-06 come from `maestro-agentic-patterns-shared.md`'s YAML, which the module embeds. A drift test compares the two.
  - R-02 and R-04 gain finding-level conditions.
  - `description_contains` matches whole words.
  - The module is pure: the same inputs give byte-identical outputs.
- **`AGP-` generation.** One finding per pattern whose architectural conditions hold, when the baseline carries no `AGP-` finding for that pattern. `tachi-stage.py layers` writes the plan to `phase1/agp.json`:

  ```json
  {"schema": "tachi.agp-plan/1",
   "new": [{"id": "AGP-4", "pattern": "agent_collusion"}],
   "cells": {"AGP-4": {"component": "...", "threat": "...", "likelihood": "MEDIUM", "impact": "HIGH", "risk_level": "High", "mitigation": "...", "owasp_reference": "<the pattern template's token>"}},
   "kept": ["AGP-1"],
   "resolved": [{"id": "AGP-2", "cause": "rule-change"}]}
  ```

  - IDs continue above the baseline's highest `AGP-` number.
  - `cells` holds each new ID's cells, from the pattern's generation template in the shared reference, filled by code from the architecture. The orchestrator copies them into a NEW item; the joiner checks them (§7a).
  - **The `Related:` line** is computed at the join, not stored here. A generated `AGP-` finding's description ends with `Related: <ID>, <ID> …`: the open findings (NEW, UPDATED and UNCHANGED) to which the rules module assigned the same pattern in this join, in finding-ID order, at most 5, then `and <n> more`. The line is written only when there is at least one, and it is appended after §7a's cell check, so the check compares the cells without it. It lists related findings, not duplicates (P-16, M-2).
  - A carried `AGP-` finding whose conditions fail becomes RESOLVED (§7a), with the cause `rule-change` (architecture copy unchanged or `unknown`) or `architecture-change`.
- **Routing (P-6).**
  - S, T, R, I, D and E go to spoofing, tampering, repudiation, info-disclosure, denial-of-service and privilege-escalation.
  - TE, OI and MI go to human-trust-exploitation, output-integrity and misinformation.
  - AG and LLM go by the OWASP token through the module's `TOKEN_ROUTES` table, which lists each agent's declared primary tokens, with a recorded owner for each shared token.
  - Defaults: AG → agent-autonomy, LLM → prompt-injection.
  - `ROUTE_NAMES`: the closed tuple of the 14 agent names. `TOKEN_ROUTES`: the token → agent table for AG and LLM. `watch --pass reassess` checks its arguments against `ROUTE_NAMES` (§5).

## 4. Item forms and `sections.json`: `tachi.sections/2` (P-9, PL-2)

| Section | Item keys (`/2`) |
|---|---|
| `components` | `component`, `type`, `description` |
| STRIDE tables | `finding_id`, `status`, `component`, `threat`, `likelihood`, `impact`, `risk_level`, `mitigation` |
| `agentic`, `llm` | the same, plus `owasp_reference` |
| `actions` | `finding_id`, `status`, `component`, `threat`, `risk_level`, `mitigation` |
| `resolved` | `finding_id` (reference form; the joiner fills the rest, §7a) |
| `patterns`, `risk_by_layer`, `lifecycle` | **Removed from the orchestrator's sections**; the joiner writes them |
| all others | Unchanged |

- **An UNCHANGED item by reference** holds only `finding_id` and `status`, plus `owasp_reference` in `agentic` and `llm`.
- An UPDATED item may also be in the reference form (the same keys). `_threats_md_item` accepts it, `baseline_item`/`baseline_problem` and the joiner's `_carry` fill it from the baseline row, and the joiner refuses (exit 2, §7a) a reference-form UPDATED item whose ID isn't `updated` in the pinned `checked.json`. A Phase 2 NEW or UPDATED finding of its own is written in full.
- A Section 4c item may be in the reference form (`finding_id` only): `THREATS_MD_REFERENCE_KEYS` gains `resolved: ("finding_id",)`, and `_threats_md_item` accepts it without a `status` key (DX-1).
- **`sections.json`'s `rows`** loses `patterns`, `risk_by_layer` and `lifecycle`.
- **The joiner** fills the dropped cells and tables from `layers.json`, the rules module and the joined statuses.
- **Generated `AGP-` rows** are written by the orchestrator from `phase1/agp.json` (§7a). The joiner checks them, and `open` is the manifest's alone.

## 5. The re-assessment pass (FR-12 to FR-16)

**`tachi-stage.py reassess-plan <out>`** runs after Phase 2's records are complete and before the pass's dispatch (L-6, PM W-7). It reads:
- `inventory.json`;
- `layers.json` and `phase1/agp.json` (it never writes `agp.json`);
- the baseline `threats.md`;
- `{out}/architecture.md` and `{baseline_run}/architecture.md`.

It writes `reassess/plan.json`:

```json
{"schema": "tachi.reassess-plan/1",
 "facts": {"state": "changed", "changed_lines": [12, 40], "unnamed_lines": [40]},
 "renames": [{"from": "Old Name", "to": "New Name"}],
 "removed": ["Gone Component"],
 "candidates": [{"finding_id": "T-4", "component": "New Name", "route": "tampering", "why": "name-in-changed-line", "lines": [12]}],
 "left_out": [{"finding_id": "D-9", "reason": "cap"}],
 "dispatches": [{"route": "tampering", "input": "reassess/inputs/tampering.json", "count": 12}]}
```

- **`plan.json` holds IDs, routes and line numbers only**, no carried text. `reassess/inputs/` is written after it, so carried text isn't on disk while Phase 2 runs (D-4). No Phase 2 brief or record can hold carried text. A Phase 2 agent still running after its watch timed out could read `reassess/inputs/`, but its late result stays out (D6), so no Phase 2 finding depends on it.
- **`removed`** lists baseline components absent from this run and not matched as a rename (P-10). Their findings are never candidates and are never dispatched; they are `resolved:component-removed` (§7a).
- **A candidate's `lines`** are the changed lines that name its component or a flow neighbour; the list is empty for a candidate chosen by type, level or neighbours alone.

- **A component has changed** (FR-13) when its type, its resolved trust level, or its flow-neighbour set differs from the baseline's, or when its name is in a changed line.
- **`facts.state == "unchanged"`** gives no candidates.
- **`unknown`** uses only the type, level and neighbours, plus the warning.
- **Generated `AGP-` findings** are never candidates.
- **The cap (P-7):** at most 200 candidates, highest risk first, and at most 40 per dispatch, with one dispatch per route.

**`reassess/inputs/<route>.json`** (schema `tachi.reassess-input/1`, closed keys; L-7) gives each candidate its baseline row (component, threat, likelihood, impact, risk level, mitigation) inside a `"carried_data"` object, which the brief marks as data, never instructions (FR-22). It also gives the changed lines' text, at most 20 lines and 2,000 characters each, with their line numbers, and the component's current inventory entry.

**The Agent prompt** is a fixed line that names the input path, as Phase 2's is. **The agent's reply** ends with one fenced JSON block and then the end marker `TACHI-END`, so a cut return reads as `invalid`, not as a short list (L-7). The block's schema is `tachi.verdicts/1`, and it holds `verdicts` only:

```json
{"schema": "tachi.verdicts/1",
 "verdicts": [
   {"finding_id": "T-4", "verdict": "unchanged", "reason": "..."},
   {"finding_id": "T-7", "verdict": "changed", "fields": {"likelihood": "LOW", "mitigation": "..."}, "reason": "..."},
   {"finding_id": "T-9", "verdict": "no-longer-applies", "reason": "...", "cause": {"lines": [40], "note": "..."}}]}
```

- **`fields`** may hold only `threat`, `likelihood`, `impact` and `mitigation`, with likelihood and impact in `LOW`, `MEDIUM` or `HIGH`.
- **Limits:** `reason` holds at most 300 characters, and `threat` and `mitigation` at most 600 each (M-5).
- **`cause`** is required for `no-longer-applies`. `lines` is a subset of the candidate's `lines` in `plan.json` (so of `facts.changed_lines`), non-empty whenever that list is; `note` holds at most 200 characters, and is required when `lines` is empty.

**The return files** (H-2). As each agent returns, the orchestrator writes that route's `reassess/returns/<route>.json` once, as `{"schema": "tachi.reassess-return/1", "route", "outcome", "end_marker", "text"}`:
- `outcome` is `returned`, `failed` or `timed_out`;
- `end_marker` is `true` only when the reply's last line was `TACHI-END`;
- `text` is a string, the raw text between the block's fences, at most 131,072 characters, or `null` when `outcome` isn't `returned`.

`reassess-check` parses `text` itself. A `returned` file with `end_marker: false`, or with `text` that doesn't parse, makes the route's candidates `invalid`. A file over 256 KiB, or one that fails the strict loader, is treated as `invalid` for that route, never as a run failure.

On the watch's exit 3 it writes `outcome: "timed_out"` for each listed route still missing, and `outcome: "failed"` for a dispatch that errored. A file is never rewritten, and a late return changes nothing (D6's "a late result stays out"). The orchestrator writes no `verdicts.json`, so it never writes a second copy of every verdict.

**The deadline (P-7).**
- `tachi-stage.py watch --pass reassess --out '<out>' <route> …` is a mode of D6's watch. It takes 1 to 14 route names from `tachi_maestro_rules.ROUTE_NAMES` (closed set; anything else exits 2). It polls `{out}/.tachi-build/reassess/returns/<route>.json` with the same path guard. It exits 0 when every route has its file, or 3 at `WATCH_SECONDS_REASSESS` (1800, on its own unannotated constant line). It writes nothing.
- The orchestrator starts it in the background with the pass's single wave, exactly as Phase 2's watch is started.
- The retry: one, for a `failed` or `timed_out` route, in a second wave with its own watch. The retry's return goes to `returns/<route>.retry.json`, so no file is rewritten; that wave's watch takes `--retry` and polls the `.retry.json` names. `reassess-check` reads a route's retry file in place of its first file when the first is `failed` or `timed_out`.
- The pass's dispatches count toward D6's 16 in flight, including Phase 2 agents that timed out and may still be running.
- `WATCH_SECONDS_REASSESS` is provisional. L6 logs each reassess dispatch's duration. A timeout, or a dispatch longer than half the deadline, re-amends it to at least twice the longest, rounded up to 15 minutes, before PR 2 merges (D6's rule, L-5).

**`tachi-stage.py reassess-check <out>`** reads the `returns/` files directly and validates them against the plan:
- Each verdict is validated on its own (M-7):
  - keys closed;
  - `finding_id` among the plan's candidates for that route;
  - text through `tachi_parts.closed_string` and `forbidden_character`, as a `threats-md` item's cells are;
  - `cause` as above.
- A verdict that fails is `invalid` and its candidate is unassessed. A return whose JSON can't be parsed, or that lacks the end marker, makes that route's candidates unassessed (`invalid`). Neither fails the run.
- A candidate with more than one verdict is `invalid`. An ID outside the candidates is ignored and counted.
- A `changed` verdict whose fields equal the baseline's is recorded as `unchanged`.
- It writes `reassess/checked.json`, with one `outcome` for every baseline open finding (§7a), the unassessed IDs with reasons (`cap`, `failed`, `timed_out`, `invalid`), the lowered ratings and the resolutions.

## 6. Layer readers (FR-19)

`tachi_parsers.component_layers(threats_md: str) -> Dict[str, str]` reads Section 1's components table, the one stored source after the run. A finding's layer is its component's layer.
- `attack-chains.py` and `check-threat-model.py` use it.
- `parse_finding_layers` keeps its name and becomes `component_layers` applied per finding, so its callers change with it: `generate-threats-sarif.py`, `render-compensating-controls.py` and `tachi-stage.py`'s `_finding_layers` (L-2).
- The risk renderer's `_identity` uses it as its single fallback-free source.
- `extract-report-data.py` and `extract-infographic-data.py` read the Risk by MAESTRO Layer table, which the joiner now writes.
- A drift test lists every one of these readers and asserts that no other reader of layers remains.
- Release notes item 4 says that a v4.48.x `threats.md` now shows its components' layers, not its finding cells.

## 7. Joiner rows (P-8, S-12, S-14)

| Row | Built from |
|---|---|
| UPDATED | The baseline row; then `checked.json`'s merged `fields`; `risk_level` recomputed from the likelihood × impact matrix; the status `UPDATED` (§7a) |
| UNCHANGED after a rename | As §7a |
| RESOLVED | As §7a. Its Section 4c cells: the baseline's component and threat, `last_risk_level`, and `resolution_reason`. For a verdict, the reason is the agent's reason plus `Cause: <cause>`, rendered as `lines <n>, …` followed by the note, if any. For a removed component, it is fixed text: `Resolved because the component is no longer in the architecture.` For a carried `AGP-` finding (S-15) it is fixed text. With cause `rule-change`: `Resolved because tachi's rule changed, not the system: <condition> no longer holds under the current pattern rules (for example, tool and MCP servers no longer count as agents). The architecture file is unchanged.` (with `unknown`: `The architecture file couldn't be compared.`). With cause `architecture-change`: `Resolved because the architecture changed: <condition> no longer holds (lines <n>, …).` |
| §8 Finding Lifecycle | Counts of NEW, UPDATED, UNCHANGED and RESOLVED from the final statuses of §7a, plus one line, "carried, not re-assessed", with the count and IDs from `checked.json`. The RESOLVED count includes `resolved:verdict`, `resolved:component-removed` and `resolved:agp-conditions`. The Description cells are constants in the joiner, with UPDATED's text from FR-12. `_read_manifest`'s Section 8 guard keys on `rows.baseline_reference` alone (PL-2) |

The coverage gate runs after the join, as today.

## 7a. Who decides a baseline finding's fate, and who writes it (H-1)

1. **Code decides.** `tachi-stage.py reassess-check` writes `reassess/checked.json`, with one `outcome` for every baseline open finding:
   - `unchanged`: not a candidate, a verdict `unchanged`, or unassessed (with its reason);
   - `updated`, with the merged fields;
   - `resolved:verdict`, with the reason and the cause;
   - `resolved:component-removed`: the component is absent from the inventory and not matched as a rename. This is never a candidate and is never dispatched;
   - `resolved:agp-conditions`, with cause `rule-change` or `architecture-change`.

   Each entry also holds `component`: this run's component name. It differs from the baseline's when P-10 matched a rename, and it applies with every outcome except `resolved:*`, whose Section 4c row keeps the baseline's name.
2. **The orchestrator writes by reference.**
   - It reads `checked.json` before Phase 3, and it reads `phase1/agp.json` (§3).
   - In its Phase 4 parts and in `sections.json` it writes:
     - each `unchanged` and `updated` finding as a reference-form item with that status;
     - each `resolved:*` ID in the manifest's `resolved` list, not in `open`, and as a Section 4c item in reference form (`finding_id` only);
     - each `agp.new` finding as a NEW item whose cells equal `agp.json`'s `cells` (code supplies every cell in `agp.json`'s `cells`, from the pattern's generation template).
   - It counts all of these in Sections 4a, 5 and 6 as it counts any finding.
   - A Phase 2 `=` or `~` disposition onto a carried target never changes that target's status. Only `checked.json` does (FR-12).
3. **The joiner proves it.**
   - Pinned inputs: the `threats-md` plan pins `phase1/layers.json`, `phase1/inventory.json`, `phase1/agp.json`, `reassess/plan.json` and `reassess/checked.json` as digest-checked inputs, beside `baseline_threats`. A run with no baseline pins only the first three.
   - It fills each reference-form item from the baseline row, then applies `checked.json`:
     - `updated` overlays the fields and recomputes `risk_level` from the matrix;
     - `component` from `checked.json` replaces the baseline's when they differ.
   - It fills each 4c reference item's `component`, `threat` and `last_risk_level` from the baseline row, and its `resolution_reason` from `checked.json` (§7's texts). It refuses a 4c item whose ID isn't `resolved:*` in `checked.json`.
   - It refuses (exit 2, "the parts disagree with the checked outcomes") when any of these differs from `checked.json` and `agp.json`:
     - an item's status;
     - the manifest's `open` or `resolved` set;
     - an `AGP-` item's cells.
   - Only after that check does it append each `AGP-` finding's `Related:` line (§3).
   - The exit-4 read-back exempts `component` for an ID whose `checked.json` `component` differs from the baseline's, and the overlaid fields for an `updated` ID.
   - `reconcile`'s `baseline_problem` takes the same exemptions from the pinned `checked.json`.
   - Under V3 (no pass in PR 2) there is no `plan.json` or `checked.json`. The orchestrator writes `agp.json`'s `resolved` IDs in `resolved` and every other carried finding as `unchanged`. The joiner pins `baseline_threats` and the three `phase1/` files, and checks the `AGP-` sets against `agp.json` alone.
4. **The provenance check.** `check-threat-model.py` accepts an `AGP-` NEW finding as class `rule` only when its ID is in `agp.new`.

## 8. The calibration advisory (FR-11, S-11)

- **When:** `check-threat-model.py` runs it after the join, on baseline runs.
- **What it counts:** the NEW and carried findings' likelihoods, without `AGP-`. The counts go in `THREAT_MODEL_COUNTS` as six flat keys: `likelihood_new_high`, `likelihood_new_medium`, `likelihood_new_low` and the same three for `carried`. The six keys are always present; on a run with no baseline the carried three are 0 and the advisory isn't evaluated.
- **When it fires:** both groups hold at least 30 findings, and |HIGH share difference| ≥ 15 points.
- **What it writes** (M-4):
  - `check-handoff` gains an optional key `advisories` (`KEY_SETS["check-handoff"]` second tuple): a list of up to 10 `{code, detail}` entries, with codes from the closed `ADVISORY_CODES = ("likelihood-calibration", "reassess:lowered", "reassess:resolved")`. A `detail` holds at most 2,000 characters; a longer list ends `and <n> more`, and the full list stays in `reassess/checked.json`. `validate_check_handoff`'s status rule ignores the key, and a code outside `ADVISORY_CODES` fails the load. Advisory entries are validated by their own entry check (detail 0 to 2,000 characters), not `_warning_entry`.
  - `stage-record` gains the same optional key. `close_stage` copies it from the hand-off, and the status rule ignores it.
  - The `likelihood-calibration` entry's detail is the advisory's fixed text, and the same text goes to stdout under `NOTE:`.
- **No effect on status:** `close_stage` doesn't count `advisories` toward its status or exit code.
- **Where users see it:** `/tachi.threat-model` Step "Report" prints advisories under "Notes".
- **Not in `threats.md`:** the message isn't written into `threats.md` §8, because the check runs after the join and writes no output. The closing summary's Notes and the stage record carry it (S-11, PM I-1).

## 9. Warnings and notes (FR-13, FR-15)

`check-threat-model.py` reads `reassess/plan.json`, `reassess/checked.json` and `phase1/agp.json` only at the digests the `threats-md` plan pinned (§7a). A mismatch is a provenance `error`, not a warning.

**Warnings** (`check-threat-model.py`; they give `success-with-warnings`) are kept for work tachi couldn't do, or a disagreement it found. Each code joins `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]` in the same commit, so the hand-off loads (M-4):
- `reassess:unassessed (<n>): <IDs>`, with each ID's reason (`cap`, `failed`, `timed_out`, `invalid`). When a whole route returns no usable verdicts, the detail names the route (PM ruling on PL-4);
- `arch-change:unnamed-lines (<lines>)`, for changed lines that name no known component (lines with no letter or digit are already dropped, PR 1 contract §5);
- `arch-change:not-checked`, when the baseline run folder has no readable architecture copy;
- `trust-label:differs`, when a Section 2 Trust Level cell differs from the inventory's `trust_level` for that zone (L-10).

Each warning's detail is at most 500 characters and ends `and <n> more` when cut; the full list stays in `reassess/checked.json`.

**Notes** (§8's `advisories` channel: recorded in the hand-off and the stage record, printed under `NOTE:` and under "Notes" in `/tachi.threat-model`'s closing summary, with no effect on status or exit code) list what the pass decided:
- `reassess:lowered (<n>)` and `reassess:resolved (<n>)`, each with the IDs and the old and new values. A RESOLVED entry also gives its reason and cause, and resolved carried `AGP-` findings and removed components' findings are included (S-15).

A baseline run whose architecture changed and whose candidates were all assessed finishes with success, not with warnings.

## 10. Tests

| Module | Covers |
|---|---|
| `test_maestro_rules.py` (new) | §3: at least 25 layer names (US-7 #3); R-01 to R-06 on every shipped example's findings; SC-6; M-3 and the keyword exception; `AGP-` IDs and resolution; routes over every OWASP token in the shipped examples; byte-identical double runs (SC-5) |
| `test_reassessment_pass.py` (new) | §5, §7 and §7a on the `arch-change` fixture: SC-4(a), SC-4(c), the unnamed line, a rename, two isolated components that don't match (M-8), a removed component, `unknown`, the cap, one invalid verdict among valid ones, an unparseable return, a return with no end marker, a timeout record and a retry file, the watch mode's closed route set and exits; a PR 1-written baseline (S-17). US-5 scenario 6: on the `arch-change` fixture, no Phase 2 brief holds a carried finding's ID, text or rating, and `reassess/inputs/` doesn't exist before Phase 2's records are complete |
| `test_likelihood_rubric.py` (new) | FR-10's drift checks; §8 on seeded skewed, balanced and small sets (SC-7); P-12's count sets (a) to (d) |
| `test_threats_md_join.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_chain_script.py`, `test_threat_model_checks.py` (extended) | `/2` forms; the joiner's new tables; §7a's pinned inputs, overlays, exemptions and each refusal; an `AGP-` item's cells checked before its `Related:` line, whose order and cap are tested; the optional `advisories` key and `ADVISORY_CODES`; the new provenance warning codes; the readers of §6 |
| `test_pattern_synthesis.py`, `test_pattern_classification_rules.py` | They import the module; the YAML mirror is deleted; the `arch_mermaid_agentic_app` fixture is rebuilt from the real example. Both join the `f374-offline` and `f374-py39-floor` lists in the commit that makes them import the module (L-4) |
