# Contract: PR 2, Detection (FR-10 to FR-20)

The item forms, the layer source, the verdict and return files, who decides and writes each baseline finding's fate (§7a), and the pass's deadline (P-13), written before PR 2's first build wave so that lanes D2 to D4 can work against D1's files. A change goes back to the architect.

**Amended 2026-12-23 (T046). Accepted.** The architect ruled on the open readings before W0′, and swept this file for gaps. The PM confirmed the rulings, with wording, on the same day. The rulings are listed first, and each is folded into the section it names. Where `plan.md`, `tasks.md` or `data-model.md` words an interface differently, this file governs.

**Amended again 2026-12-23 (T079a). Accepted.** W4′'s rulings, 51 to 63 and CK-4's fixed text, follow the W2′ rulings and are folded into their sections, after L5, L6 and the PM's rulings (T078).

**Amended 2026-12-27 (Feature 502).** `specs/502-baseline-match-by-code/contracts/idmap-check.md` governs the definition of NEW, the note `architecture:unchanged`, the delta rule's NEW row and §7a item 2, which no longer lets a finding be matched or merged. Each change is marked "Feature 502".

**Amended 2026-12-28 (Feature 511).** `specs/511-link-repeated-findings/contracts/links.md` §8 adds the warnings `links:not-proposed` and `links:mismatch` and the notes `links:dropped` and `links:unchecked` to the closed lists here. Each change is marked "Feature 511".

**Amended 2026-12-31 (Feature 503).** `specs/503-wave-deadline/contracts/wave-wait.md` governs how the pass's waves are waited for, and it replaces the watch's part of §5. Each change, in §5 and §12, is marked "Feature 503".

- `<out>` in a command stands for `--out DIR`. §12 holds each command's exact arguments, exit codes and printed object.
- §11 holds every key set, type and limit. Where an example and §11 differ, §11 governs.
- Component and zone names are compared as `tachi_scoring_rules.name_key` compares them: casefolded, with whitespace collapsed. Finding IDs in every file under `.tachi-build/` that code writes are canonical, and IDs are compared in canonical form. `sections.json` keeps the baseline's spelling.

## W0′ rulings (2026-12-23, Accepted)

**The module's ten readings (§3).** "Measured" means run on the 11 shipped threat models, or on the two recorded L0 runs.

1. **Component tokens: changed.** `persistent_state` is looked for in a component's name, its type and its own words (§3). `inter_agent_channel` stays on the name and the type. Measured: `maestro-reference` states its learning loop only in a description. On names and types alone it gets no temporal finding, and a carried one would become RESOLVED with a reason that blames tachi's rule. No other shipped model's result changes.
2. **What makes an agent: changed.** A mention of another component no longer counts. A dispatch keyword counts in the name, or in the component's own words, which leave out the other components' names. Measured: `maestro-reference` goes from 10 agents to 7. The portal, the summary generator and the policy engine drop out, and no finding's pattern changes. In the L0 runs, one component is an agent, as before.
3. **Whole words: accepted, with five stems.** `impersonat*`, `collud*`, `cascad*`, `gradual*` and `monopol*` are stems, and `collusion`, `coordinated` and `jointly` join R-01's list. Measured: four more findings of `agentic-app` get a label (three that say "impersonates" or "impersonating", one that says "gradually"), and each label is right. Plurals stay out: "resources" would label two findings of `maestro-reference` that are about one component's exhaustion.
4. **R-02's and R-04's conditions: accepted.** They are the "Keyword indicators" of the reference's sections 1.3 and 1.4, with ruling 3's stems.
5. **`AGP-` ratings: changed. Tokens: accepted.** The rating is MEDIUM likelihood, MEDIUM impact, Medium risk. The maintainer confirmed "up to three Medium findings" (PRD M-2), and `orchestrator.md` generates them so today. This file's earlier example said HIGH. The tokens ASI-07, ASI-06 and ASI-08 follow the category names in `schemas/taxonomy/owasp.yaml`: Insecure Inter-Agent Communication, Memory and Context Poisoning, and Cascading Failures. T055 states each beside its template.
6. **The keyword condition reads component names and descriptions: accepted.** It never reads the architecture file.
7. **The types: accepted**, `GateResult.persistent_state` included. `classify_pattern` receives one component, and R-02 asks about the whole architecture. §3 lists them.
8. **Layer details: accepted.** `keyword` is `""` when `rule` is `none`.
9. **Routing: accepted**, with the 2025 re-key and the recorded owners.
10. **A carried `AGP-` finding with no rule's pattern: accepted.** It is resolved only when the multi-agent test fails.

**The two points from PR 1's build (§5).**

11. **A moved line and the cap: accepted as it is.** `architecture_change` reports a moved line with each line it passed. Measured on the large fixture (408 findings): an edited line makes 11 candidates at the median and 56 at most. A line moved by 20 lines passes the cap of 200 in 26 of 43 trials, and one moved by 50 lines in 40 of 49. On `maestro-reference` and `agentic-app` no move passes it.
    - The cost is bounded by the cap. Every finding left out is counted in the warning and listed by ID in Section 8, and it keeps its status.
    - A narrower test could miss a real change, such as a control that moved under another component's heading. S-1 also wants one set of facts for both releases.
    - The cap is filled in one walk, highest risk first (§5). The release notes list this as a known limit.
12. **A zone heading that changes alone: the comparison of levels suffices**, done as §5's "What has changed" states. The candidate's `lines` are empty, so its input carries both levels. The heading stays in `unnamed_lines`, and the warning names it, because the heading may have changed something else too.

**Gaps settled in the sweep.** Each names its section.

13. **Layers of older files (§6).** A `threats.md` whose Section 1 has no MAESTRO Layer column keeps today's finding-level reading. Measured: five shipped models hold their layers on their findings' rows alone, and reading only Section 1 would lose all 340.
14. **A component is `removed` only when the architecture file shows it (§5):** the baseline's copy names it, and this run's copy doesn't. A model can spell a name differently on an unchanged file. Without this rule its findings would be closed with a false reason.
15. **A Phase 2 match onto a resolved finding is a NEW finding (§7a).** Otherwise the provenance check would fail the run, or the finding would be lost.
16. **`layers` reads both architecture copies (§2),** because the cause of a resolved `AGP-` finding needs them. `agp.json` gains `baseline_sha256` and `facts`, and each `resolved` entry gains `condition`.
17. **An `AGP-` row's pattern is the planned or the carried one (§3).** Its text is never classified.
18. **A baseline whose rows can't be pinned (§4, §7a)** uses the full form, and the same checks apply.
19. **Changed lines can be negative (§5).** §5 says how each file holds them and how a reason prints them.
20. **The re-assessment input (§5)** gains the run's architecture path and what changed for each candidate, and holds each changed line's text once.
21. **Verdict edge cases (§5):** a candidate with no verdict, a reply with no block, a missing return file, and `text`'s length limit.
22. **What the orchestrator reads (§7a):** the object that `reassess-check` prints, not the whole `checked.json`, which would cost context on a large baseline.
23. **Plan input names (§7a),** and which digests the joiner's stamp covers.
24. **Fixed texts (§5, §7, §8, §9):** the pass's prompt, §4c's conditions, §8's descriptions, the calibration message, and each warning's and note's detail.
25. **Warning codes hold no count (§9).** A code must match `[a-z0-9:_.-]{1,64}`, so the count and the IDs go in the detail.
26. **`NOTE` lines go to stderr (§8),** as `WARNING` lines do, because stdout is one JSON object.
27. **An UPDATED finding's reason is shown in §8 of `threats.md` (§7),** because US-5 scenario 3 asks for it and no output held it.
28. **The table-section type (§4)** gains the `code` kind and the `filled` keys.

## W1′ rulings (2026-12-23, Accepted by the architect)

The build lanes raised these readings. Each is folded into the section it names.

29. **Whose neighbours count for a candidate's `lines` (§5): either run's.** A component is often a candidate because it lost a neighbour, and only the deleted lines name that neighbour. This run's neighbours alone would leave the agent with no line to read or to cite. On the `arch-change` fixture, D-3 gets -32 and -57. The fixture stands.
30. **A usable baseline row (§5): defined,** with the joiner's own conditions on a carried cell. A candidate whose row fails one goes to `left_out` as `invalid`, before the cap is counted. So the writer never puts a blank or an open level in `carried_data`, and the loader's looser check (text on one line, not empty) stands (§11). Measured: in the 11 shipped threat models with category tables, only seven rows fail, all in one old test output whose cells are shifted.
    - `checked.json` still names every open finding, so a component cell that can't be used is written there as an em dash (§7a).
31. **`reassess-input-candidate.component` is text, not a `NAME`: accepted** (§11). It can be a baseline's cell, as in the other sets of that list.
32. **An `unassessed` entry uses the key set `reassess-left-out`,** with its reason from `UNASSESSED_REASONS`: accepted (§11).
33. **The open `AGP-` rows (§2): accepted as built.** `baseline_rows` gives no Section 7 row when the table has no Status column, so the IDs come from `parse_reference_set`, and the patterns from the reader of ruling 42, which starts from it. `maestro-reference` is such a file, and its three `AGP-` rows are in Section 7 alone. The joiner's Section 4c fill needs the same source (§7a).
34. **An ID mark that is too low (§2): accepted as built.** A new `AGP-` ID is above the mark and above every open `AGP-` ID.
35. **Where a tie names both levels (§8a): in the finding's `threat` text.** S-10 says "the rationale", and a finding has no such field. In the re-assessment pass they go in the verdict's `reason`, because a changed `threat` would make the finding UPDATED.
36. **Stakes set `impact`, never `risk_level` (§8a): two agents change.** "High-stakes means HIGH or CRITICAL" is a scale of the agent's own, and it contradicts the matrix: LOW likelihood with HIGH impact is Medium. §8a holds the replacement text. ADR-031 (Decision 4, category 3) paired them the same way, and its note of 2026-12-23 amends it. ADR-033, behind the other agent, states no such pairing. The severity floor in the model-theft pattern file (Pattern Category 11) has the same flaw, but ADR-034 decided it and tests pin it, so it stays and needs its own follow-up.
37. **The two extractors' per-finding layers (§6): from the one source, accepted as built.** They parse the Section 3 and 4 tables as well as the Risk by MAESTRO Layer table, and FR-19 covers every reader. Without the column in Section 1, the row's cell stands.
38. **The report's unit rows (§6): fixed in W1′.** `category_row` copies the row's own layer, so for an earlier file the narrative could show another layer than every other reader. The change is small, and it is in `tachi-stage.py`'s `_category_rows`. Measured: in every shipped model and fixture that has the column, the two agree, so no output moves.
39. **A finding whose component only this run lists (§5): accepted as built.** Its `inventory` is the current entry, and its `changes` are empty, because the baseline gives nothing to compare.
40. **`left_out` holds would-be candidates only (§5): accepted as built.** A finding that nothing touched isn't work the pass missed.
41. **A carried `AGP-` row's pattern when no baseline is pinned (§3, §4): an em dash, accepted. No new key.** A run gets that far with an unpinned baseline because its Section 7 isn't a table that reads. `layers` reads the pattern through the reader of ruling 42, which gives nothing for such a file, so a key in `agp.json` would hold `none`. The cost is one possible repeat: `layers` may plan a new `AGP-` finding for a pattern that the old row had. The new row holds its pattern, so later runs add no more.
42. **A carried `AGP-` pattern when Section 7 has no Pattern column (§2, §3): from the baseline's Section 4b,** through one reader that `layers` and the joiner share. The duplicates were wrong by FR-20, and not rare: every shipped model that has an `AGP-` finding has a Section 7 without that column, and holds the pattern in Section 4b. It lands in W1′, because both callers are new in this wave. Measured with the rule below: `maestro-reference` as a baseline of a multi-agent architecture keeps AGP-1 to AGP-3 and plans none.

## W2′ rulings (2026-12-23, Accepted by the architect)

The build lanes raised these readings. Each is folded into the section it names.

43. **A run with no `threats-md` plan is a provenance error (§9): accepted.** The joiner makes every `threats.md` that reaches the check, V3 included, so with no plan nothing proves an `AGP-` finding or a carried outcome. Every check scenario carries a plan. Measured: two F-374 drivers run the check on the unplanned `forms` scenario, and both now fail with this error: `test_runtime_floor_374.py`'s and `test_write_confinement.py`'s. They need the plan before W2′ integrates.
44. **`reassess-check` reads `phase1/inventory.json` (§5): accepted.** §7a item 1's "this run's component name" needs it. It is pinned by the `threats-md` plan as well, so the joiner sees the same file.
45. **A missing first return file counts as `failed`, so the retry file is read (§5): accepted.** A first file that is `invalid` is never replaced, because no retry follows it.
46. **`close` prints `advisories` only when the record holds them (§8): accepted.** Its object is pinned by F-374 and is unchanged otherwise. The check's own stdout keeps the key always. `/tachi.threat-model` reads a missing key as no advisory.
47. **A retry's Agent `description` is `<route> retry` (§5): accepted.** The first wave's is `<route>`, so a late notice of the first attempt can't pass for the retry.
48. **A reference-form Section 4c item with no usable row is written again in full, and the joiner writes over its reason (§4, §7a): accepted, with one change.** A full-form Section 4c item is held to a usable baseline row, as a full-form UNCHANGED item is, in `component`, `threat` and `last_risk_level`, with no exemption, because Section 4c keeps the baseline's name. As built, `baseline_problem` accepts any full-form 4c item as written, so the orchestrator could re-word a resolved finding unseen. The change is in `tachi_parts.baseline_problem`.
49. **No baseline means every status is NEW, and an UPDATED item's other cells are read back (§7a): accepted.** Both follow from §7a item 3: with no baseline, `outcomes` is empty, and the read-back exempts only what `checked.json` writes over.
50. **`maestro_layer`'s text (§2): changed.** "Propagated passively through all downstream phases" is no longer true: the joiner writes the layer from `layers.json`, and readers take it from Section 1. `schemas/finding.yaml` and `finding-format-shared.md` say that code assigns it and that an agent doesn't set it. Text only: no enum changes, so no schema version bump.

## W4′ rulings (2026-12-23, Accepted by the architect)

W3′'s checkpoint proposed 51 to 56, the architect's W4′ triage of W3′'s findings 57 to 62, and L6 (T077) raised 63. The PM confirmed 51, 52, 56 and 58, and worded their release-note lines and CK-4's sentence (T078). Each is folded into the section it names.

51. **`checked.json`'s `component` is this run's spelling whenever this run's inventory holds the name by `name_key` (§7a item 1): accepted as built.** Not only after a rename: `_checked_component` maps the cell through `renames`, then to the inventory's spelling, so the row, Section 1 and the layer lookup agree. The PM's words: "A carried finding's Component cell now spells the component's name as this run's Section 1 does, with the same capitals and spacing."
52. **No `AGP-` finding is a candidate, carried ones included (§5): accepted.** S-13 and FR-13.1 already say so ("every carried, non-`AGP-` finding"). `agp.json` alone decides a carried `AGP-` finding. The PM's words: "A carried `AGP-` finding is never re-assessed by an agent, and is never UPDATED. It stays UNCHANGED while its pattern's conditions hold, and becomes RESOLVED when they don't."
53. **`ignored` also counts an entry that names no candidate (§5): accepted as built.** An entry of `verdicts` that isn't an object, or that has no allow-listed `finding_id`, is an ID outside the route's candidates.
54. **The joiner's V3 branch is deleted (§7a item 3).** TW-CTX didn't fire (the orchestrator's peak was 367,847 of 800,000 tokens, with no compaction), so V3 isn't used. A run whose manifest names a baseline must pin both pass files, and the joiner refuses one that doesn't (exit 2). `plan` already pins them, so the refusal guards the joiner's own reading.
55. **The check holds its baseline to the pass's (§9): accepted.** With `--baseline`, the file's SHA-256 must equal `checked.json`'s `baseline_sha256`, and with `--no-baseline`, `agp.json`'s must be null. A mismatch is a provenance `error` (CK-1). Only a wrong call reaches it.
56. **A `changed` verdict's field equals the baseline's when the two are equal once their edge whitespace is stripped (§5): accepted,** as the joiner already compares them (CK-3). The PM's words: "A finding is UPDATED only when its text visibly changes. A re-assessed field that differs from the baseline only in leading or trailing spaces counts as unchanged."
57. **A zone's members and a component in two zones (§5, test 3): changed** (RV-1, RV-2). The baseline's Components cell is read by matching Section 1's names in it before splitting at commas, so a name that holds a comma is one member. A component that this run still lists in a zone of the baseline's level hasn't changed level. The guard is by level, not by zone name, because ruling 12 needs a zone whose own label moved to count as a change.
58. **A bound on the names compared (§2, §5, §12): added, and confirmed by the PM** (SX-2, RV-3). Over 2,000 distinct names, `layers` and `reassess-plan` exit 2 before any comparison. A baseline that tachi wrote names at most 500, so only a baseline that tachi didn't write reaches it, and the refusal ends the run before any agent is dispatched. Dropping names in its place would silently change which findings are re-assessed.
59. **A type change's `from` is a closed value, and a candidate's `component` and `changes` are data (§5, §11): changed** (SX-3). The comparison still reads the cell, so no candidate's `why` moves.
60. **The `threats-md` plan makes each file that code decided again, and refuses one that differs (§7a item 3, §9): added** (SX-4). This closes the gap in "code decides, the joiner proves it" in one place, an edited `agp.json` included, with no joiner change. What it doesn't cover, a writer that replaces the plan and its digests after the join, is a known limit in §9.
61. **The input's neighbour lists and component are bounded, and its cap is 32 MiB (§5, §11): changed** (SX-6). Each neighbour list holds at most 20 names, and a component at most 200 characters. The pass's caps allow 12 bytes for each character, the most that the writer's ASCII escapes take, so the writer's own refusal can't end a run within the limits.
62. **The return file's cap is 2 MiB (§5, §11): changed** (CK-7). A real reply of about 76,000 characters in a non-Latin script, which the orchestrator writes as `\u` escapes, already passes 256 KiB. 2 MiB holds `text`'s 131,072 characters at 12 bytes each, with the keys.
63. **An end marker followed only by a closing fence counts as the end marker, in the pass alone (§5): adopted** (L6-1). In L6, one agent of 8 copied the fence that the Re-assessment Reply section put around `TACHI-END`, and its valid verdict was thrown away. An `invalid` return is never retried, so a route of 40 findings would lose all 40, and the warning would say the agent gave no usable verdict. The tolerance doesn't weaken L-7: the marker must still come after the block, and a cut reply ends before its marker. A verdict block that holds the marker inside its own fence still fails to parse. The text fix that the PM requires, `TACHI-END` shown outside any fence with the sentence below, ships beside it. Phase 2's predicate (the End Marker section, F-374) doesn't change: a fenced marker there costs a retry, not the findings.

**CK-4's fixed text (§9), worded by the PM (T078 ruling 7).** With three or more routes that gave no usable verdict, one sentence takes the place of each route's sentence. Each route's reason still shows in the ID groups after it, and every route's name fits within the detail's 500 characters.

## 1. `inventory.json`: `tachi.phase1-inventory/2` (P-5, FR-19)

| Key | Change from `/1` |
|---|---|
| `components[].maestro_layer` | **Removed.** Code assigns layers (§2) |
| `trust_zones[].trust_level` | **Added**: the zone's label exactly as Section 2's Trust Zones table will show it, 1 to 200 characters with no tab or newline, as a name is |
| everything else | Unchanged |

`INVENTORY_SCHEMA` becomes `tachi.phase1-inventory/2`, and its cap stays 512 KiB. A component in two zones belongs to the first, in table order, as the risk renderer reads it.

`validate_phase1_inventory` accepts only `/2` from this release. A `/1` file stops the run before Phase 2, with the usual exit, because the orchestrator that writes it ships in the same release.

`check-threat-model.py` warns `trust-label:differs` when a Section 2 Trust Level cell differs from the inventory's `trust_level` for that zone (L-10; a provenance warning code, §9). Both sides are compared through `name_key`. A zone that only one side has gives no warning.

## 2. `phase1/layers.json`: the one stored layer source (FR-18, FR-19)

Written by `tachi-stage.py layers <out>` after Phase 1's two files and before any brief, and read by the joiner. No brief holds a layer, so the orchestrator doesn't need to open it. After the run, readers take the layer from `threats.md` (§6). The same command writes `phase1/agp.json`, the `AGP-` plan (§3). `reassess-plan` reads `agp.json` and never writes it (M-6).

**What `layers` reads** (ruling 16):
- the inventory, with its flows;
- with a baseline, its `threats.md`:
  - the open `AGP-` findings, as §5 defines the baseline's open findings. Their IDs come from `parse_reference_set`, which also reads a Section 7 with no Status column. Their patterns come from `carried_agp_patterns` (below). Their component is the category table's cell, through `tachi_parts.baseline_rows`, else Section 7's (ruling 33);
  - the highest `AGP-` number: the ID mark's when the mark line reads (`id-mark`'s reader), else the highest open or resolved `AGP-` ID. When the mark is below an open `AGP-` ID, one on a removed component included, that ID's number is used (ruling 34);
- `{out}/architecture.md` and the baseline run's `architecture.md`, for `architecture_change`'s state (PR 1 contract §5). Each is read with `check_run_file` and `read_capped`, at `MAX_COMPARED_BYTES`. A copy that can't be read gives `unknown`.

With a baseline, `layers` counts the names that the comparison would look for after it reads the baseline's open findings and before the rename match, and exits 2 over 2,000, as §5 states (ruling 58).

**The pattern of a carried `AGP-` finding** (ruling 42) has one reader, `tachi_parsers.carried_agp_patterns(threats_md: str) -> Dict[str, str]`. `layers` and the joiner both call it, and neither reads such a pattern in another way. Its keys are the canonical IDs of the open `AGP-` findings.
1. It gives an empty result when `parse_reference_set` refuses the file, or reads Section 7 as a list. This is the case in which the planner pins no baseline.
2. A finding's pattern is its Section 7 cell, as `parse_reference_set` gives it (`agentic_pattern`).
3. When that is `none` (no column, a blank cell or an em dash), Section 4b is asked. That is the first table under the heading `^#{2,3}\s+(?:Section\s+)?4b[.:]`, outside code fences, and only when it has the columns `Pattern` and `Findings`. In each row, the pattern goes through `parse_finding_pattern`, and a row that gives `none` or `multiple` is skipped. The IDs are split at commas, stripped, checked with `id_matches` and compared in canonical form.
4. A finding that several rows list takes the first of its patterns, in row order, that no other open `AGP-` finding has, by its Section 7 cell or by a row of Section 4b. When there is none, it takes the first. In `maestro-reference`, AGP-03 is listed under `agent_collusion`, as AGP-01 is, and under `emergent_behavior`, so it takes `emergent_behavior`.
5. A finding that nothing gives a pattern is `none`.

It is for `AGP-` findings alone. `parse_reference_set` doesn't change, so no other reader's output moves.

A carried `AGP-` finding on a removed component (§5) isn't passed to `generate_agp`. `checked.json` resolves it as `resolved:component-removed`, and a new finding for its pattern can take its place in the same run.

```json
{"schema": "tachi.layers/1",
 "components": [{"name": "...", "layer": "L3", "keyword": "orchestrator", "rule": "name"}]}
```

- **`rule`** is `name`, `type-description` or `none`. With `none`, the layer is `Unclassified` and `keyword` is `""`.
- **`keyword`** is the list's keyword in lower case, without the `*` of a stem.
- **The order** is the inventory's, with one entry for each component and none besides.
- **The joiner** writes each `layer` into the components table and into every finding row on that component, carried rows included (OQ-5). The cell is `L3 — Agent Framework`: the ID, an em dash and the name in `tachi_parts.LAYER_NAMES` (§11), or `Unclassified`. A finding whose component isn't in the inventory gets `Unclassified`.
- **The field's text** in `schemas/finding.yaml` and `finding-format-shared.md` says this: code assigns the layer in Phase 1, the joiner writes it, and an agent doesn't set it (ruling 50).

## 3. The rules module: `scripts/tachi_maestro_rules.py` (FR-17, FR-18, FR-20, P-6)

```python
class Component(NamedTuple):       name: str; dfd_type: str; description: str = ""
class Flow(NamedTuple):            source: str; destination: str; data: str = ""; protocol: str = ""
class FindingText(NamedTuple):     finding_id: str; description: str      # the category table's Threat cell
class Architecture(NamedTuple):    components: Sequence[Component]; flows: Sequence[Flow]
class BaselineAgp(NamedTuple):     carried: Sequence[Tuple[str, str]] = (); high_water: int = 0; architecture_state: str = "unknown"
class LayerAssignment(NamedTuple): layer: str; keyword: str; rule: str
class GateResult(NamedTuple):      passed: bool; agents: Tuple[str, ...]; reason: str; persistent_state: bool = False
class AgpPlan(NamedTuple):         new: List[Dict[str, str]]; cells: Dict[str, Dict[str, str]]; kept: List[str]; resolved: List[Dict[str, str]]

def assign_layer(name: str, dfd_type: str, description: str) -> LayerAssignment
def multi_agent(components: Sequence[Component], flows: Sequence[Flow]) -> GateResult
def classify_pattern(finding: FindingText, gate: GateResult, component: Component,
                     flows: Sequence[Flow]) -> str    # a pattern token or "none"
def generate_agp(gate: GateResult, architecture: Architecture, baseline: BaselineAgp) -> AgpPlan
def route(finding_id: str, owasp_reference: str) -> str   # one agent name
```

- **Layers.** A word list per layer, with stems, matches the name first.
  - When several layers match, the keyword nearest the end of the name wins.
  - Two keywords that end at the same place: the longer phrase wins, then the lower layer.
  - When the name matches nothing, the type and description are used. There, the first layer from L1 that matches wins.
  - A name such as `VectorDB` is split at its capitals.
  - Every keyword list is stated in `maestro-layers-shared.md` word for word, and a drift test reads it.
- **A component's own words** (rulings 1 and 2) are its description, casefolded with whitespace collapsed, after every whole-word occurrence of another component's name is taken out.
  - Longer names go first. A name of 2 characters or fewer is ignored.
  - Names are found by scanning, as PR 1's `_holds_word` finds them, never as a pattern (FR-22).
  - A shortened mention ("Orchestrator" for "LLM Agent Orchestrator") isn't a name, so it still counts. This is a known limit.
- **The multi-agent test** passes when any of these holds: at least two agents; a data flow between two agents; or a multi-agent keyword in a component's name or description.
  - An agent is a `Process` with a dispatch keyword, as a substring, in its name or its own words. Data stores and external entities never count.
  - A component whose name or type matches the tool-server rule (`tool server`, `mcp server`, `mcp`, `plugin host`, `function server`) isn't one (M-3).
- **Patterns.**
  - R-01 to R-06 come from `maestro-agentic-patterns-shared.md`'s YAML, which the module embeds. A drift test compares the two.
  - R-02 and R-04 gain finding-level conditions.
  - `description_contains` matches whole words. A token that ends in `*` is a stem: it matches a word that starts with it.
  - After ruling 3, R-01's list is `coordinate`, `coordinated`, `joint`, `jointly`, `collud*`, `collusion`, `cross-agent`, `inter-agent`, `shared channel` and `shared memory`. R-02's `gradual` becomes `gradual*`, R-03's `cascade` becomes `cascad*`, R-04's `impersonate` becomes `impersonat*`, and R-06's `monopol` becomes `monopol*`. The other tokens stay. T055 writes these into the YAML and into sections 1.3 and 1.4. Until it lands, the module's drift test maps the changed tokens to the reference's words.
  - The `persistent_state` indicator holds when a component's name, type or own words hold one of its tokens, as a substring. `inter_agent_channel` looks at the name and the type.
  - **An `AGP-` row isn't classified.** Its pattern is `agp.json`'s for a new finding, and for a carried one the baseline's, as `tachi_parsers.carried_agp_patterns` gives it (§2, ruling 42). With no pinned baseline, a carried one's pattern is `none`, so its cell is an em dash (ruling 41). A target's name can put another rule's token in the text: "Inter-Agent Communication Channel" does.
  - Every other finding, carried ones included, is classified by the code.
  - The module is pure: the same inputs give byte-identical outputs.
- **`AGP-` generation.** One finding per pattern whose architectural conditions hold, when the baseline carries no `AGP-` finding for that pattern. `tachi-stage.py layers` writes the plan to `phase1/agp.json`:

  ```json
  {"schema": "tachi.agp-plan/1",
   "baseline_sha256": "<64 hex digits, or null>",
   "facts": {"state": "unchanged", "changed_lines": []},
   "new": [{"id": "AGP-4", "pattern": "agent_collusion"}],
   "cells": {"AGP-4": {"component": "...", "threat": "...", "likelihood": "MEDIUM", "impact": "MEDIUM", "risk_level": "Medium", "mitigation": "...", "owasp_reference": "ASI-07"}},
   "kept": ["AGP-1"],
   "resolved": [{"id": "AGP-2", "cause": "rule-change", "condition": "multi-agent-test"}]}
  ```

  - `facts.state` is `none` with no baseline, else the comparison's state. `facts.changed_lines` holds its first 20 changed lines, and is empty unless the state is `changed`.
  - **The target** in `cells`: for `agent_collusion`, the first agent, in inventory order, at an end of a data flow between two agents. For `temporal_attack`, the first component whose name or type holds a `persistent_state` token, else the first whose own words do. For `emergent_behavior`, the first agent.
  - **`threat`** is the template up to its "Recommended controls:" label, on one line, with the target's name filled in. **`mitigation`** is the rest, label included.
  - **`condition`** is the first that fails, in this order: `multi-agent-test`, then the pattern's own: `inter-agent-flow` (`agent_collusion`), `persistent-state` (`temporal_attack`), `two-agents` (`emergent_behavior`, `trust_exploitation`, `resource_competition`) or `inter-agent-channel` (`communication_vulnerability`).

  - IDs continue above the baseline's highest `AGP-` number.
  - `cells` holds each new ID's cells, from the pattern's generation template in the shared reference, filled by code from the architecture. The orchestrator copies them into a NEW item; the joiner checks them (§7a).
  - **The `Related:` line** is computed at the join, not stored here. A generated `AGP-` finding's description ends with `Related: <ID>, <ID> …`: the open findings (NEW, UPDATED and UNCHANGED), itself excluded, that have the same pattern in this join, in finding-ID order, at most 5, then `and <n> more`. The line is written only when there is at least one, and it is appended after §7a's cell check, so the check compares the cells without it. It lists related findings, not duplicates (P-16, M-2).
    - The joiner adds one space and the line to the `threat` cell of both the category table and Section 7, for example `Related: S-1, S-2, S-3, S-8, AG-2 and 2 more`.
    - Only a finding in `agp.new` gets one. A carried `AGP-` row keeps the baseline's text, an old line included.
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
- The joiner's layout keeps every column. `ThreatsMdSection` gains a last field, `filled: Tuple[str, ...] = ()`: the keys that the joiner fills (`maestro_layer` in `components`, the category tables and `actions`; `pattern` in `actions`). `keys` still lists every column's key in header order, and a part's item holds `keys` without `filled` (ruling 28).
- `patterns`, `risk_by_layer` and `lifecycle` take the new `keyed` value `code`: the planner makes no unit for them, and the manifest counts no row.
- An UPDATED item may also be in the reference form (the same keys). `_threats_md_item` accepts it, `baseline_item`/`baseline_problem` and the joiner's `_carry` fill it from the baseline row, and the joiner refuses (exit 2, §7a) a reference-form UPDATED item whose ID isn't `updated` in the pinned `checked.json`. A NEW finding is written in full. No UPDATED finding comes from Phase 2: only `checked.json` makes one (§7a).
- **With `params.full_form`** (a baseline that the planner can't pin; ruling 18), every carried item is written in full, Section 4c's included. The joiner then takes the item's own cells where it would take the baseline row's (an item has no `pattern`; §3 says what a carried `AGP-` row gets), and every overlay, fixed text and check of §7a applies as it stands.
- A Section 4c item may be in the reference form (`finding_id` only): `THREATS_MD_REFERENCE_KEYS` gains `resolved: ("finding_id",)`, and `_threats_md_item` accepts it without a `status` key (DX-1).
  - One with no usable baseline row is refused by `reconcile` and written again in full, with `resolution_reason` `—`. The joiner writes over the reason of every 4c item whose outcome it holds (ruling 48).
  - A full-form 4c item is held to a usable baseline row as a full-form UNCHANGED item is, in `component`, `threat` and `last_risk_level`, with no exemption. With no usable row, it is accepted as written.
- **`sections.json`'s `rows`** loses `patterns`, `risk_by_layer` and `lifecycle`, so it has 11 keys.
- **The joiner** fills the dropped cells and tables from `layers.json`, the rules module and the joined statuses.
- **Generated `AGP-` rows** are written by the orchestrator from `phase1/agp.json` (§7a). The joiner checks them, and `open` is the manifest's alone.

## 5. The re-assessment pass (FR-12 to FR-16)

**The delta rule** (FR-12), which `baseline-correlation.md` states in these words and every other file points to: a carried finding is UPDATED only when a change affects its threat, likelihood, impact or mitigation. A change of its layer, pattern, OWASP token or component name alone doesn't count. Code decides it, in `reassess/checked.json`.

**The NEW row** (Feature 502): a finding that an agent returned in this run is NEW. It takes its own ID above the baseline's high-water mark for its prefix, and may repeat a carried finding. No finding is matched against a carried one (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §1 and §2).

**`tachi-stage.py reassess-plan <out>`** runs after Phase 2's records are complete and before the pass's dispatch (L-6, PM W-7). It reads:
- `inventory.json` and `phase1/dispatch.json`;
- `phase1/agp.json`, whose `baseline_sha256` must be the baseline's (it never writes `agp.json`);
- the baseline `threats.md`;
- `{out}/architecture.md` and `{baseline_run}/architecture.md`.

It runs on every run with a baseline, and on no other. Phase 2's records are complete when every file in `briefs/` has its record in `records/`, and every roster agent that `phase1/dispatch.json` plans has at least one record. Otherwise it exits 2 and writes nothing. It also exits 2 when `reassess/returns/` already holds a file.

It writes `reassess/plan.json`:

```json
{"schema": "tachi.reassess-plan/1",
 "baseline_sha256": "<64 hex digits>",
 "facts": {"state": "changed", "changed_lines": [12, 40], "unnamed_lines": [40]},
 "renames": [{"from": "Old Name", "to": "New Name"}],
 "removed": ["Gone Component"],
 "candidates": [{"finding_id": "T-4", "component": "New Name", "route": "tampering", "why": "name-in-changed-line", "lines": [12]}],
 "left_out": [{"finding_id": "D-9", "reason": "cap"}],
 "dispatches": [{"route": "tampering", "input": "reassess/inputs/tampering.json", "count": 12}]}
```

- **`plan.json` holds IDs, routes and line numbers only**, no carried text. `reassess/inputs/` is written after it, so carried text isn't on disk while Phase 2 runs (D-4). No Phase 2 brief or record can hold carried text. A Phase 2 agent still running after its watch timed out could read `reassess/inputs/`, but its late result stays out (D6), so no Phase 2 finding depends on it.
- **`renames`** (P-10). A rename is matched when a baseline component is absent from this run, exactly one new component has its type and the same non-empty set of flow neighbours (itself excluded), and that new component matches no other absent one. Two components with no flows never match. Names are compared by `name_key`. The rename match and `removed` are one function in `tachi-stage.py`, which `layers` uses too (§2).
- **`removed`** lists baseline components absent from this run and not matched as a rename (P-10). A component is removed only when the state is `changed`, a line of the baseline's copy holds the name as a whole word, and no line of this run's copy does (ruling 14). With `unknown`, nothing is removed. The word test is `architecture_change`'s own: `architecture_change(copy, "", names).named` holds every name that a copy contains. A baseline whose Section 1 table can't be read removes nothing. Their findings are never candidates and are never dispatched; they are `resolved:component-removed` (§7a).
- **Changed lines** are PR 1's `architecture_change` facts, called with this run's component names, the baseline's, and the carried findings' component cells. A positive number is a line of this run's copy. A negative number is a line that only the baseline's copy has, by its number there (ruling 19). `facts.unnamed_lines` holds the changed lines that `named` has no key for.
- **The names compared** (ruling 58). Before any comparison, `layers` and `reassess-plan` count the distinct names, by `name_key`, that the comparison would look for: this run's components, the baseline's Section 1 components and the open findings' component cells. Over 2,000 (`MAX_COMPARED_NAMES`), the command exits 2 and compares nothing, with the message `the baseline names <n> components, more than the 2000 that tachi compares` and the remedy `name a baseline threats.md that tachi wrote, or run without a baseline`. A run within §11's limits holds at most 500 components, so only a baseline that tachi didn't write reaches the bound, and it keeps the comparison's cost within the shell's time: the matcher looks for each name in each changed line.
- **A candidate's `lines`** are the changed lines that name its component (under either name of a rename) or a flow neighbour of either run (ruling 29): the first 20, its own lines before its neighbours', each group in `facts.changed_lines`' order. The list can be empty for a candidate chosen by type, level or neighbours alone.
  - The neighbours are the union of `flow_neighbours` in this run and in the baseline, after the baseline's names are mapped through `renames`. A renamed neighbour counts under both its names.
- **A component has changed** (FR-13) when its type, its resolved trust level, or its flow-neighbour set differs from the baseline's, or when its name is in a changed line.

**What has changed, exactly.** For a component that both runs hold (a rename counts as one component), code compares:
1. **Name:** any changed line that holds this run's name or the baseline's. `why` is `name-in-changed-line`.
2. **Type:** the inventory's `dfd_type` with the baseline's Section 1 `Type` cell, through `name_key`. `why` is `type`. In the input, `changes.type.from` is the `DFD_TYPES` entry that the baseline's Type cell equals by `name_key`, else `other`. The comparison still reads the cell (ruling 59).
3. **Trust level:** `resolve_trust_label(label).level` of the component's zone on each side: the inventory's `trust_level`, and the baseline's Section 2 Trust Level cell. A component in no zone has the level `null`, which differs from every level. The entry-point raise isn't applied. `why` is `trust-level`. The baseline's members of a zone are read from Section 2's Components cell by matching the baseline's Section 1 names in it, as whole comma-delimited runs, before what is left is split at commas. When the two levels differ, the level hasn't changed if this run lists the component in any zone whose resolved level is the baseline's: a component in two zones whose rows only changed order hasn't moved (ruling 57).
4. **Neighbours:** `flow_neighbours` of both runs, after the baseline's names are mapped through `renames`, so a renamed neighbour isn't a change. `why` is `flow-neighbours`.

`why` holds the first that applies, in this order. The input lists all of them (`changes`).

- **A zone heading that changes alone** (ruling 12) names no component. Test 3 finds every component whose resolved level moved with it. A new label that resolves to the same level changes nothing. The heading's line stays in `unnamed_lines` either way.
- **A finding whose component the baseline's Section 1 doesn't list** is a candidate only by test 1. It is never `removed`. When this run has the component, `inventory` holds its current entry, and `changes` is empty as below (ruling 39). A baseline name that isn't a `NAME` (§11) counts as not listed.
- **A component that only the baseline holds,** and that is neither renamed nor removed, is a candidate by test 1 alone. Its `inventory` is `null`, and its findings keep the baseline's name. In its `changes`, `type` and `trust_level` are `null` and both neighbour lists are empty.
- **The baseline's open findings** are those of its Section 7 where that is in the table form, else those of its eight category tables. A candidate takes its row from its category table. One with no usable row there goes to `left_out` with the reason `invalid`, before the cap's walk, so it takes no place in it.
- **A row is usable** (ruling 30) when all of these hold:
  - it has the six cells of `carried_data`;
  - `likelihood` and `impact` are `LOW`, `MEDIUM` or `HIGH`, and `risk_level` is one of `RISK_LEVELS`, each exactly as the parser gives it: `High` isn't a likelihood;
  - `component`, `threat` and `mitigation` aren't blank, and `closed_string` accepts them.

  A row is tested only for a finding that would otherwise be a candidate. So an unusable row whose component didn't change isn't in `left_out`, and `left_out` is empty when the state is `unchanged` (ruling 40).

  These are the conditions that `tachi_parts.baseline_item` puts on the same cells, so the pass never sends a finding whose row the joiner couldn't carry. No value is repaired, and the risk level isn't compared with the matrix. An OWASP or layer cell that is missing doesn't matter here.
- **`facts.state == "unchanged"`** gives no candidates.
- **`unknown`** uses only the type, level and neighbours, plus the warning.
- **`AGP-` findings**, generated or carried, are never candidates (ruling 52). A carried one is never re-assessed by an agent and is never UPDATED: `agp.json` alone decides it, UNCHANGED while its pattern's conditions hold and RESOLVED when they don't.
- **The cap (P-7):** at most 200 candidates, highest risk first, and at most 40 per dispatch, with one dispatch per route. Code walks the candidates once, by the baseline's risk level (Critical to Note) and then finding-ID order. It takes a candidate when fewer than 200 are taken and its route has fewer than 40. Every other one goes to `left_out` with the reason `cap`.
- **`dispatches`** follow `ROUTE_NAMES`' order. `input` is relative to `.tachi-build/`.

**`reassess/inputs/<route>.json`** (schema `tachi.reassess-input/1`, closed keys; L-7) gives each candidate its baseline row (component, threat, likelihood, impact, risk level, mitigation) inside a `"carried_data"` object, which the brief marks as data, never instructions (FR-22). It also gives the changed lines' text, at most 20 lines for each candidate and 2,000 characters each, with their line numbers, and the component's current inventory entry.

```json
{"schema": "tachi.reassess-input/1", "route": "tampering", "architecture": "<absolute path of {out}/architecture.md>",
 "changed_lines": [{"line": 12, "text": "..."}, {"line": -9, "text": "..."}],
 "candidates": [{"finding_id": "T-4", "component": "New Name", "lines": [12, -9],
   "changes": {"type": null, "trust_level": {"from": "Trusted", "to": "Semi-Trusted"}, "neighbours_added": ["Queue"], "neighbours_removed": []},
   "inventory": {"dfd_type": "Process", "description": "...", "zone": "Core", "trust_level": "Internal, semi-trusted"},
   "carried_data": {"component": "Old Name", "threat": "...", "likelihood": "HIGH", "impact": "HIGH", "risk_level": "Critical", "mitigation": "..."}}]}
```

- `changed_lines` holds each line that a candidate of this route names, once, in `facts.changed_lines`' order. The text comes from the copy that the number belongs to.
- `threat` and `mitigation` are cut at 2,000 characters, and a line at 2,000, with `tachi_parts.shorten`. In every text value, a character that `forbidden_character` refuses, a tab or a newline becomes a space.
- `inventory` is `null` when this run has no such component. Its `zone` and `trust_level` are `null` for a component in no zone.
- `changes.neighbours_added` and `changes.neighbours_removed` hold at most 20 names each, the first 20 in `name_key` order. A candidate's `component`, in `plan.json` and in its input, and `carried_data.component` are cut at 200 characters with `tachi_parts.shorten` (ruling 61).
- The changed lines, the inventory's text, and each candidate's `component` and `changes` are data too, and the Re-assessment Reply section says so (ruling 59).

**The Agent prompt** is a fixed line that names the input path, as Phase 2's is. `REASSESS_FIXED_PROMPT` is `Read and follow the re-assessment input at %s. Before you reply, read the section Re-assessment Reply in .claude/skills/tachi-shared/references/finding-format-shared.md and reply only as it says.` The section's path is made absolute as `fixed_prompt` does it, by `reassess_prompt(input_path, project_root)`. `reassess-plan` prints the finished prompt for each dispatch, and the orchestrator copies it. The agent is `tachi-<route>`. **The agent's reply** ends with one fenced JSON block and then the end marker `TACHI-END`, so a cut return reads as `invalid`, not as a short list (L-7). The Re-assessment Reply section shows `TACHI-END` outside any fence, and says: "`TACHI-END` is the last line of your reply, on a line of its own, and is not inside a fence." (L6-1). The block's schema is `tachi.verdicts/1`, and it holds `verdicts` only:

```json
{"schema": "tachi.verdicts/1",
 "verdicts": [
   {"finding_id": "T-4", "verdict": "unchanged", "reason": "..."},
   {"finding_id": "T-7", "verdict": "changed", "fields": {"likelihood": "LOW", "mitigation": "..."}, "reason": "..."},
   {"finding_id": "T-9", "verdict": "no-longer-applies", "reason": "...", "cause": {"lines": [40], "note": "..."}}]}
```

- **`fields`** may hold only `threat`, `likelihood`, `impact` and `mitigation`, with likelihood and impact in `LOW`, `MEDIUM` or `HIGH`.
- **Limits:** `reason` holds at most 300 characters, and `threat` and `mitigation` at most 600 each (M-5).
- **`fields`** is required, and holds at least one key, for `changed`. `fields` goes with `changed` alone, and `cause` with `no-longer-applies` alone. `reason` is always required, 1 to 300 characters.
- **`cause`** is required for `no-longer-applies`. `lines` is a subset of the candidate's `lines` in `plan.json` (so of `facts.changed_lines`), non-empty whenever that list is; `note` holds at most 200 characters, and is required when `lines` is empty.

**The return files** (H-2). As each agent returns, the orchestrator writes that route's `reassess/returns/<route>.json` once, as `{"schema": "tachi.reassess-return/1", "route", "outcome", "end_marker", "text"}`:
- `outcome` is `returned`, `failed` or `timed_out`;
- `end_marker` is `true` only when the reply's last line was `TACHI-END`, or when its last line is a closing fence and the line before that is `TACHI-END` (ruling 63). Lines are read as the End Marker section of `dispatch-record-brief-shared.md` reads a report's last line: a blank line is skipped, and each line is taken with its leading and trailing whitespace removed. A closing fence is a line of three or more backticks and nothing else. This tolerance is the pass's alone: Phase 2's predicate doesn't change;
- `text` is a string, the raw text between the block's fences, at most 131,072 characters, or `null` when `outcome` isn't `returned`. A reply with no fenced block gives `""`. With several blocks, the last one counts. A fence that holds only `TACHI-END` is no verdict block, so it never counts as the last one (ruling 63). This string isn't held to `closed_string`'s 16,384 characters.
- `end_marker` is `false` when `outcome` isn't `returned`.

`reassess-check` parses `text` itself, with `tachi_parts.load_json_text` (§11), the strict loader's own rules. A `returned` file with `end_marker: false`, or with `text` that doesn't parse, makes the route's candidates `invalid`. A file over 2 MiB (ruling 62), or one that fails the strict loader, or whose `route` isn't its name's, is treated as `invalid` for that route, never as a run failure. A planned route with no return file at all counts as `failed`.

On the watch's exit 3 it writes `outcome: "timed_out"` for each listed route still missing, and `outcome: "failed"` for a dispatch that errored. A file is never rewritten, and a late return changes nothing (D6's "a late result stays out"). The orchestrator writes no `verdicts.json`, so it never writes a second copy of every verdict.

**The deadline (P-7).**
- `tachi-stage.py watch --pass reassess --out '<out>' <route> …` is a mode of D6's watch. It takes 1 to 14 route names from `tachi_maestro_rules.ROUTE_NAMES` (closed set; anything else exits 2). It polls `{out}/.tachi-build/reassess/returns/<route>.json` with the same path guard. It exits 0 when every route has its file, or 3 at `WATCH_SECONDS_REASSESS` (1800, on its own unannotated constant line). It writes nothing.
  - **Feature 503** (2026-12-31; `specs/503-wave-deadline/contracts/wave-wait.md` §1 to §3): a call is one slice of at most 50 s, and it can also answer `waiting` at exit 0. The 1800 s run from the wave's start, kept in `threat-model/<plan_id>/waves/reassess-<route>.json`, or `reassess-<route>.retry.json` for the retry. The watch writes those start files and nothing else.
- The orchestrator starts it in the background with the pass's single wave, exactly as Phase 2's watch is started.
  - **Feature 503** (2026-12-31; `wave-wait.md` §4): that no longer holds. The orchestrator starts the pass's Agent calls with `run_in_background` `true`, and calls the watch in the foreground, one call after another, until the wave is over, as for Phase 2's waves.
- The retry: one, for a `failed` or `timed_out` route, in a second wave with its own watch. The retry's return goes to `returns/<route>.retry.json`, so no file is rewritten; that wave's watch takes `--retry` and polls the `.retry.json` names. `reassess-check` reads a route's retry file in place of its first file when the first is `failed` or `timed_out`, or missing, which counts as `failed` (ruling 45). A first file that is `invalid` is never replaced.
- The first wave's Agent `description` is the route, and the retry's is `<route> retry`, so a late notice of the first attempt can't pass for the retry (ruling 47).
- The pass's dispatches count toward D6's 16 in flight, including Phase 2 agents that timed out and may still be running.
- `WATCH_SECONDS_REASSESS` is provisional. L6 logs each reassess dispatch's duration. A timeout, or a dispatch longer than half the deadline, re-amends it to at least twice the longest, rounded up to 15 minutes, before PR 2 merges (D6's rule, L-5).

**`tachi-stage.py reassess-check <out>`** runs on every run with a baseline, also when there was no candidate. It reads `plan.json`, `phase1/agp.json`, `phase1/inventory.json` (for this run's component names, §7a item 1; ruling 44), the baseline `threats.md` (whose digest must be the plan's `baseline_sha256`) and the `returns/` files directly, and validates the returns against the plan:
- Each verdict is validated on its own (M-7):
  - keys closed;
  - `finding_id` among the plan's candidates for that route;
  - text through `tachi_parts.closed_string` and `forbidden_character`, as a `threats-md` item's cells are;
  - `cause` as above.
- A verdict that fails is `invalid` and its candidate is unassessed. A return whose JSON can't be parsed, or that lacks the end marker, makes that route's candidates unassessed (`invalid`). Neither fails the run.
- A candidate with more than one verdict is `invalid`, and so is one with no verdict in a return that parses. An ID outside the route's candidates is ignored and counted in `ignored`. An entry of `verdicts` that isn't an object, or that has no allow-listed `finding_id`, names no candidate, so it is ignored and counted in `ignored` (ruling 53).
- A `changed` verdict whose fields equal the baseline's is recorded as `unchanged`. A field equals the baseline's when the two are equal once their edge whitespace is stripped, as the joiner compares them (ruling 56).
- It writes `reassess/checked.json` (`tachi.reassess-checked/1`, §11), with one `outcome` for every baseline open finding (§7a) and the unassessed IDs with reasons (`cap`, `failed`, `timed_out`, `invalid`). `check-threat-model.py` works out the lowered ratings and the resolutions from it and the baseline (§9).

```json
{"schema": "tachi.reassess-checked/1", "baseline_sha256": "<64 hex digits>", "ignored": 0,
 "outcomes": {
   "T-4": {"outcome": "unchanged", "component": "New Name"},
   "T-7": {"outcome": "updated", "component": "Gateway", "fields": {"likelihood": "LOW"}, "reason": "..."},
   "T-9": {"outcome": "resolved:verdict", "component": "Gateway", "reason": "...", "cause": {"lines": [40], "note": "..."}},
   "D-3": {"outcome": "resolved:component-removed", "component": "Gone Component"},
   "AGP-2": {"outcome": "resolved:agp-conditions", "component": "Planner", "cause": {"kind": "rule-change", "condition": "multi-agent-test", "state": "unchanged", "lines": []}}},
 "unassessed": [{"finding_id": "D-9", "reason": "cap"}]}
```

- `cause.kind`, `condition`, `state` and `lines` of an `AGP-` finding come from `agp.json`.
- A finding outside `agp.json`'s `resolved` and the removed components is decided by its verdict, or is `unchanged`. A removed component wins over `agp.json`.

## 6. Layer readers (FR-19)

`tachi_parsers.component_layers(threats_md: str) -> Optional[Dict[str, str]]` reads Section 1's components table, the one stored source after the run. Its keys are component names, casefolded with whitespace collapsed. Its values are the MAESTRO Layer cells, as `parse_markdown_table` gives them. A blank cell has no entry, and the first row of a name counts. It returns `None` when the table has no MAESTRO Layer column, or there is no table.

A finding's layer is its component's layer, by the component cell of its Section 7 row (table form), else of its own row in a per-finding table. A finding whose component has no entry has none, and its reader shows `Unclassified`.

**Files with no such column** (ruling 13). Some threat models written before this release have no such column, and hold layers on their findings' rows alone. When `component_layers` returns `None`, `parse_finding_layers` keeps today's two steps: Section 7's cell, then the finding's own row. A file with the column never uses them, so it still has one source.
- `attack-chains.py` and `check-threat-model.py` use it.
- `parse_finding_layers` keeps its name and becomes `component_layers` applied per finding, so its callers change with it: `generate-threats-sarif.py`, `render-compensating-controls.py` and `tachi-stage.py`'s `_finding_layers` (L-2).
- The risk renderer's `_identity` takes the layer from `parse_finding_layers` alone, and drops its own Section 1 step. A value from the SARIF fallback stays as it is, because that path reads no `threats.md`.
- `extract-report-data.py` and `extract-infographic-data.py` read the Risk by MAESTRO Layer table, which the joiner now writes. For the findings that they read from the Section 3 and 4 tables, they take each layer from `parse_finding_layers` when `component_layers` isn't `None`. Otherwise the row's cell stands, as before (ruling 37).
- The report plan's `category_row` (`tachi-stage.py`'s `_category_rows`) does the same: when `component_layers` isn't `None`, its `maestro_layer` is the finding's layer from `parse_finding_layers`, or `Unclassified`. Otherwise the row's cell stands. Every other cell stays the row's own. This governs over F-374's `part-files.md`, whose `category_row` bullet gains the same sentence in W2′ (ruling 38).
- `baseline-index` still prints the baseline row's own `maestro_layer`. It describes that row, and no output takes a layer from it, so it isn't a reader in this sense.
- A drift test (`LAYER_READERS` in `test_tachi_parsers.py`) lists every one of these readers, `_category_rows` included, and asserts that no other reader of layers remains. It finds a function that names the column or calls the source. It can't find one that copies a whole row, so a new use of `_table_rows` or `baseline_rows` that shows a layer is for the reviewer to catch.
- Release notes item 4 says: "For a `threats.md` from an earlier version, tachi now shows each finding the layer of its component in Section 1, not the layer in the finding's own row. If Section 1 has no MAESTRO Layer column, its layers are read as before." No shipped model's layer changes by it: in the five that have the column, the two agree on every finding.

## 7. Joiner rows (P-8, S-12, S-14)

| Row | Built from |
|---|---|
| UPDATED | The baseline row; then `checked.json`'s merged `fields`; `risk_level` recomputed from the likelihood × impact matrix; the status `UPDATED` (§7a) |
| UNCHANGED after a rename | As §7a |
| RESOLVED | As §7a. Its Section 4c cells: the baseline's component and threat, `last_risk_level`, and `resolution_reason`. For a verdict, the reason is the agent's reason plus `Cause: <cause>`, rendered as `lines <n>, …` followed by the note, if any (the exact forms are below). For a removed component, it is fixed text: `Resolved because the component is no longer in the architecture.` For a carried `AGP-` finding (S-15) it is fixed text. Its three texts, and the words for `<condition>`, are below |
| §8 Finding Lifecycle | Counts of NEW, UPDATED, UNCHANGED and RESOLVED from the final statuses of §7a, plus one line, "carried, not re-assessed", with the count and IDs from `checked.json`. The line and the table's words are below. The RESOLVED count includes `resolved:verdict`, `resolved:component-removed` and `resolved:agp-conditions`. The Description cells are constants in the joiner, with UPDATED's text from FR-12. `_read_manifest`'s Section 8 guard keys on `rows.baseline_reference` alone (PL-2) |

The coverage gate runs after the join, as today.

**Line numbers in a reason** (`tachi_parts.line_list`; ruling 19). Positive numbers, ascending: `line 12`, or `lines 12, 40`. Negative ones, by their number in the baseline's copy: `baseline line 9`, or `baseline lines 9, 31`. When both exist, they are joined with `; `.

**A verdict's reason** is `<reason> Cause: <lines>. <note>`. With no lines it is `<reason> Cause: <note>`, and with no note `<reason> Cause: <lines>.` Each reason takes the cell sink (FR-22).

**A carried `AGP-` finding's reason**, by the cause's `kind` and `state`:
- `rule-change`, state `unchanged`: `Resolved because <condition> no longer holds under tachi's current pattern rules. The architecture file is unchanged, so this isn't a change in the system: either tachi's rule changed (for example, tool and MCP servers no longer count as agents), or this run described the components differently.`
- `rule-change`, state `unknown`: `Resolved because <condition> no longer holds under tachi's current pattern rules (for example, tool and MCP servers no longer count as agents). The architecture file couldn't be compared, so tachi can't tell whether the system changed too.`
- `architecture-change`: `Resolved because <condition> no longer holds. The architecture file has changed since the baseline, including <lines>. If that change doesn't explain it, the cause is tachi's current pattern rules (for example, tool and MCP servers no longer count as agents), or a different description of the components in this run.`

An `architecture-change` reason with no lines leaves out `, including <lines>`.

**The words for `<condition>`:**

| `condition` | Words |
|---|---|
| `multi-agent-test` | `the multi-agent test (at least two agents, a data flow between two agents, or a multi-agent keyword)` |
| `inter-agent-flow` | `the pattern's condition (a data flow between two agents)` |
| `persistent-state` | `the pattern's condition (a component that keeps state, such as agent memory or a learning loop)` |
| `two-agents` | `the pattern's condition (at least two agents)` |
| `inter-agent-channel` | `the pattern's condition (a channel shared by at least two agents)` |

**Section 4b.** One row for each pattern that at least one open finding has, `none` excluded: the pattern, the count, and the IDs in finding-ID order, joined with `, `. Rows are sorted by count, highest first, then in `finding.yaml`'s order (`tachi_parts.REPORT_PATTERNS`). With no row, the section isn't written, as today. Section 7's Pattern cell for `none` is an em dash, as today.

**Risk by MAESTRO Layer.** The rows and the three states of `output-schemas.md`: L1 to L7 always, in order, then `Unclassified` when a finding has it. Counts are deduplicated as `check-threat-model.py`'s Section 6 check does it: a correlation group is one unit, at the group's own risk level, in the layer of the group's component. The groups are the `correlated` items. A layer with no finding is clean when a component in `layers.json` has it, else not applicable. The joiner now writes the token that ADR-047 makes the one authority.

**Finding Lifecycle.** Rows NEW, UNCHANGED, UPDATED, RESOLVED and Total, with these descriptions:

| Row | Description |
|---|---|
| NEW | `Findings discovered in this run. Some may repeat findings carried from the baseline` |
| UNCHANGED | `Findings carried from the baseline with the same threat, likelihood, impact and mitigation` |
| UPDATED | `Findings whose threat, likelihood, impact or mitigation changed since the baseline` |
| RESOLVED | `Baseline findings that no longer apply (see Section 4c for details)` |
| **Total** | `Sum of all findings (active and resolved)` |

`assemble-report.py`'s `LIFECYCLE` and the templates `threats.md` and `threat-report.md` use the same descriptions (FR-12, FR-23). NEW's is Feature 502's (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §7).

Under the table, each only when it has an entry:
- `**Carried, not re-assessed**: <n> (<ID>, <ID>, …)`, with every ID, in finding-ID order;
- `**Updated in this run**:`, then one list item for each UPDATED finding: `- <ID>: <changes>. <reason>` (ruling 27). `<changes>` lists what changed, in the order likelihood, impact, risk, threat, mitigation: `likelihood HIGH to LOW`, `impact LOW to MEDIUM`, `risk High to Medium`, `threat changed`, `mitigation changed`, joined with `, `. `risk` appears only when the level differs. The reason takes the joiner's cell sink, so it stays on one line.

## 7a. Who decides a baseline finding's fate, and who writes it (H-1)

1. **Code decides.** `tachi-stage.py reassess-check` writes `reassess/checked.json`, with one `outcome` for every baseline open finding:
   - `unchanged`: not a candidate, a verdict `unchanged`, or unassessed (with its reason);
   - `updated`, with the merged fields;
   - `resolved:verdict`, with the reason and the cause;
   - `resolved:component-removed`: the component is in `plan.json`'s `removed` (§5). This is never a candidate and is never dispatched;
   - `resolved:agp-conditions`, with cause `rule-change` or `architecture-change`.

   Each entry also holds `component`: this run's component name, or the baseline's where this run has no such component. It differs from the baseline's when P-10 matched a rename, or when this run spells the same name differently: whenever this run's inventory holds the name by `name_key`, `component` is the inventory's spelling (ruling 51). It applies with every outcome except `resolved:*`, whose Section 4c row keeps the baseline's name. A component cell of the baseline that is blank, or that `closed_string` refuses, is written as an em dash. The joiner never puts that em dash in a row (ruling 30).
2. **The orchestrator writes by reference.**
   - Before Phase 3 it takes the outcomes from the object that `reassess-check` prints, which holds what `checked.json` decided: `updated` (each ID with its new risk level), `resolved`, `renames` and the counts. Every other carried finding is `unchanged`. It need not open `checked.json` (ruling 22). It reads `phase1/agp.json` (§3).
   - In Phase 3 it numbers Phase 2's findings (Feature 502). Each is NEW, with its own ID above the high-water mark, one that repeats a `resolved:*` finding included (ruling 15). No finding is matched against a carried one, and no map entry names a carried ID.
   - In its Phase 4 parts and in `sections.json` it writes:
     - each `unchanged` and `updated` finding as a reference-form item with that status;
     - each `resolved:*` ID in the manifest's `resolved` list, not in `open`, and as a Section 4c item in reference form (`finding_id` only);
     - each `agp.new` finding as a NEW item whose cells equal `agp.json`'s `cells` (code supplies every cell in `agp.json`'s `cells`, from the pattern's generation template).
   - It counts all of these in Sections 4a, 5 and 6 as it counts any finding, an UPDATED one at its new risk level.
   - A Phase 2 finding never changes a carried finding's status. Only `checked.json` does (FR-12). The planner refuses a map that names a carried ID (Feature 502, `specs/502-baseline-match-by-code/contracts/idmap-check.md` §2, rules 1 and 3).
3. **The joiner proves it.**
   - Pinned inputs: the `threats-md` plan pins `phase1/layers.json`, `phase1/inventory.json`, `phase1/agp.json`, `reassess/plan.json` and `reassess/checked.json` as digest-checked inputs, beside `baseline_threats`. A run with no baseline pins only the first three.
     - Their names in the plan's `inputs` are `layers`, `inventory`, `agp_plan`, `reassess_plan` and `reassess_checked` (ruling 23), beside `sections` and `baseline_threats`.
     - A run has a baseline when the manifest's `baseline.source` isn't null. `plan --stage threats-md` exits 1 when a file it must pin is missing, and 2 when one fails its loader.
     - When `baseline_threats` is pinned, its digest must equal the `baseline_sha256` of `agp.json`, `plan.json` and `checked.json`. With no baseline, `agp.json`'s must be null. Otherwise `plan` exits 2.
     - The joiner's stamp covers the digest of every pinned input, by name.
     - A run whose manifest names a baseline must pin both pass files; the joiner refuses one that doesn't (exit 2; ruling 54). `plan` already pins them, so the refusal guards the joiner's own reading.
     - `plan --stage threats-md` makes each file that code decided again, in memory, from the files its command read, and exits 2 when the file on disk differs: `phase1/layers.json` and `phase1/agp.json` on every run, and on a run whose baseline is pinned `reassess/plan.json` and `reassess/checked.json`, from the inventory, the baseline, the two architecture copies and the return files. So no file that code decides can be edited between its command and the join. With a baseline that isn't pinned (the full form), the two pass files aren't made again (ruling 60). The refusal's message is `<dir>/<file> is not what tachi-stage.py <command> makes from this run's files`, and its remedy `start a new run; nothing may edit a file that a tachi-stage.py command wrote`.
   - It fills each reference-form item from the baseline row, then applies `checked.json`:
     - `updated` overlays the fields and recomputes `risk_level` from the matrix;
     - `component` from `checked.json` replaces the baseline's when they differ.
   - It fills each 4c reference item's `component`, `threat` and `last_risk_level` from the baseline's category-table row (its Section 7 row, as `parse_reference_set` gives it, where that table has none; ruling 33), and its `resolution_reason` from `checked.json` (§7's texts). It refuses a 4c item whose ID isn't `resolved:*` in `checked.json`.
   - It refuses (exit 2, "the parts disagree with the checked outcomes") when any of these differs from `checked.json` and `agp.json`:
     - an item's status;
     - the manifest's `open` or `resolved` set;
     - an `AGP-` item's cells: in its category table all seven, and in Section 7 `component`, `threat`, `risk_level` and `mitigation`.

     In full: an ID with a `resolved:*` outcome is in `resolved`, and every other ID in `outcomes` is in `open`, with the status `UPDATED` for `updated` and `UNCHANGED` for `unchanged`. `resolved` holds no other ID. Every other open ID is `NEW`, and the `AGP-` ones among them are exactly `agp.new`'s. The message names the first IDs that disagree.
   - Only after that check does it append each `AGP-` finding's `Related:` line (§3).
   - With no baseline, `outcomes` is empty, so every item's status must be `NEW` (exit 2 otherwise; ruling 49).
   - The exit-4 read-back covers UNCHANGED and UPDATED items. It exempts `component` for an ID whose `checked.json` `component` differs from the baseline's, and the overlaid fields and `risk_level` for an `updated` ID. Every other carried cell equals the baseline's (ruling 49).
   - `reconcile`'s `baseline_problem` takes the same exemptions from the pinned `checked.json`.
4. **The provenance check.** `check-threat-model.py` accepts an `AGP-` NEW finding as class `rule` only when its ID is in `agp.new`.
5. **When a command fails.** `layers`, `reassess-plan` and `reassess-check` exit 1 or 2 only on a missing or refused input or a defect, never on a verdict. The orchestrator then stops with the printed error, and the command runs `fail` (ADR-050 D4).

## 8. The calibration advisory (FR-11, S-11)

- **When:** `check-threat-model.py` runs it after the join, on baseline runs.
- **What it counts:** the NEW and carried findings' likelihoods, without `AGP-`, from the Likelihood cells of the eight category tables. Carried means UNCHANGED or UPDATED, as in the provenance classes. A RESOLVED finding isn't counted. The counts go in `THREAT_MODEL_COUNTS` as six flat keys: `likelihood_new_high`, `likelihood_new_medium`, `likelihood_new_low` and the same three for `carried`. The six keys are always present; on a run with no baseline the carried three are 0 and the advisory isn't evaluated.
- **When it fires:** both groups hold at least 30 findings (`CALIBRATION_MIN_FINDINGS`), and |HIGH share difference| ≥ 15 points (`CALIBRATION_GAP_POINTS`). The comparison is in integers, `100 × |a × B − b × A| ≥ 15 × A × B` for a of A and b of B, so no rounding decides it.
- **What it writes** (M-4):
  - `check-handoff` gains an optional key `advisories` (`KEY_SETS["check-handoff"]` second tuple): a list of up to 10 `{code, detail}` entries, with codes from the closed `ADVISORY_CODES = ("likelihood-calibration", "architecture:unchanged", "reassess:lowered", "reassess:resolved", "links:dropped", "links:unchecked")`. The last two are Feature 511's (2026-12-28; `specs/511-link-repeated-findings/contracts/links.md` §8). `architecture:unchanged` is Feature 502's: the check gives it when `reassess/plan.json` says the architecture file is unchanged and a NEW finding other than `AGP-` is open (`specs/502-baseline-match-by-code/contracts/idmap-check.md` §7). A `detail` holds at most 2,000 characters; a longer list ends as §9 says, and the full list is in `threats.md`. The writer leaves the key out when there is no entry, only the `provenance` hand-off may hold it, and no code appears twice. `validate_check_handoff`'s status rule ignores the key, and a code outside `ADVISORY_CODES` fails the load. Advisory entries are validated by their own entry check (detail 0 to 2,000 characters), not `_warning_entry`.
  - `stage-record` gains the same optional key. `close_stage` copies it from the hand-off, and the status rule ignores it. Only a `threat-model` record may hold it. `close` also prints it, as `advisories`, in its one object, when the record holds it, so its object is unchanged otherwise. `/tachi.threat-model` reads a missing key as no advisory (ruling 46). `fail` doesn't copy it.
  - The `likelihood-calibration` entry's detail is the advisory's fixed text. Stdout stays one JSON object, which gains `advisories` (always, `[]` when there is none). Each entry also goes to stderr as `NOTE <code>: <detail>`, as a warning goes as `WARNING <code>: <detail>` (ruling 26).
  - **The fixed text:** `<a> of <A> new findings are rated HIGH for likelihood (<p>%), against <b> of <B> carried findings (<q>%). The difference may be legitimate: the new findings may be of a different kind. Older ratings may also predate the rubric in .claude/skills/tachi-shared/references/severity-bands-shared.md. No rating was changed. To check, compare a few HIGH and a few MEDIUM findings of each group with the rubric.` A percentage has one decimal, rounded half up.
- **No effect on status:** `close_stage` doesn't count `advisories` toward its status or exit code.
- **Where users see it:** `/tachi.threat-model` Step "Report" prints advisories under "Notes".
- **Not in `threats.md`:** the message isn't written into `threats.md` §8, because the check runs after the join and writes no output. The closing summary's Notes and the stage record carry it (S-11, PM I-1).

## 8a. The rubric and the agents (FR-10, S-10)

- **The tie-break's last step** (ruling 35). When no dimension separates two levels, the likelihood is MEDIUM, and the finding's `threat` text names both levels that were weighed. In the re-assessment pass, the verdict's `reason` names them instead, and the Re-assessment Reply section says so.
- **`risk_level` comes from the matrix alone** (ruling 36). An agent may say what sets `impact`. It may not tie a kind of deployment to a likelihood or a risk level, or set a floor for either. The two agents that did take these texts, word for word:

  `human-trust-exploitation.md`, step 4:

  ```markdown
  4. **Severity assignment via OWASP 3×3 matrix**: load `.claude/skills/tachi-shared/references/severity-bands-shared.md`, rate `likelihood` by its Likelihood Rubric, assign `impact`, and compute `risk_level` from the matrix alone. What is at stake sets `impact` and nothing else. Consumer-facing high-stakes deployments (legal, medical, financial advisory, mental health) have HIGH impact. Internal low-stakes deployments have LOW impact. A vulnerable-population deployment in category 5 (Synthetic-Relationship Exploitation — mental-health / eldercare / minors / cognitive-impairment users) has HIGH impact, and the vulnerable-population safeguards layer applies.
  ```

  `misinformation.md`, step 4:

  ```markdown
  4. Load `.claude/skills/tachi-shared/references/severity-bands-shared.md`. For every finding, rate `likelihood` by its Likelihood Rubric, assign `impact`, and compute `risk_level` from the OWASP 3×3 matrix alone. For overreliance findings, what is at stake sets `impact` and nothing else: **consumer-facing high-stakes** output (clinical, legal, financial) has HIGH impact, and **internal low-stakes** output (internal triage without direct human consequence) has LOW impact.
  ```

- **Their examples follow.**
  - In `human-trust-exploitation.md`, the first two examples pair HIGH likelihood and HIGH impact with `risk_level: High`. Both become `risk_level: Critical`, as the matrix gives.
  - In `misinformation.md`'s third example, `Consumer-facing high-stakes (HIGH or CRITICAL risk level per OWASP 3×3)` becomes `Consumer-facing high-stakes (HIGH impact)`. In its mitigation, `(HIGH/CRITICAL, mandatory HITL)` becomes `(mandatory HITL)`, and `(MEDIUM or below, advisory review optional)` becomes `(advisory review optional)`.

## 9. Warnings and notes (FR-13, FR-15)

`check-threat-model.py` reads `reassess/plan.json`, `reassess/checked.json` and `phase1/agp.json` only at the digests the `threats-md` plan pinned (§7a). It finds that plan through `.tachi-build/threats-md/current.json`. A mismatch, or a pinned file that is missing or fails its loader, is a provenance `error`, not a warning. So is a run with no plan: a `current.json` or a plan that is missing or fails its loader (ruling 43). A run with no baseline has only `phase1/agp.json` to read.

The check holds the baseline that it is given to the pass's (ruling 55). With `--baseline`, the SHA-256 of that file's bytes must equal `checked.json`'s `baseline_sha256`. With `--no-baseline`, `agp.json`'s `baseline_sha256` must be null. A mismatch is a provenance `error`, 'the baseline is not the one that the re-assessment pass was made over', and the check then writes no warning or note of the pass.

**A known limit** (ruling 60). The check trusts the `threats-md` plan that `current.json` names, and that plan's digests. A writer that replaces both after the join changes what the check reports: no file of a run is signed.

A code is the word before the parenthesis below. The count, the IDs and the reasons are in the entry's `detail` (ruling 25).

**Warnings** (`check-threat-model.py`; they give `success-with-warnings`) are kept for work tachi couldn't do, or a disagreement it found. Each code joins `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]` in the same commit, so the hand-off loads (M-4):
- `reassess:unassessed` (`<n>: <IDs>`), with each ID's reason (`cap`, `failed`, `timed_out`, `invalid`). When a whole route returns no usable verdicts, the detail names the route (PM ruling on PL-4);
- `arch-change:unnamed-lines` (the lines), for changed lines that name no known component (lines with no letter or digit are already dropped, PR 1 contract §5);
- `arch-change:not-checked`, when the baseline run folder has no readable architecture copy;
- `trust-label:differs`, when a Section 2 Trust Level cell differs from the inventory's `trust_level` for that zone (L-10).

Each warning's detail is at most 500 characters and ends `and <n> more` when cut; the full list stays in `reassess/checked.json`, or in `reassess/plan.json` for the lines.

| Code | Detail | How many |
|---|---|---|
| `reassess:unassessed` | `<n> carried findings weren't re-assessed and keep UNCHANGED. Section 8 lists every one. <reason words>: <ID>, <ID>; <reason words>: <ID>, …`. Before the first reason, for each route with no usable verdict: `The <route> agent gave no usable verdict (<reason words>, <n> findings). ` With three or more such routes, one sentence takes their place, the routes in `dispatches`' order: `<k> agents gave no usable verdict: the <route>, <route> and <route> agents. ` (PM, T078 ruling 7). The IDs are grouped by reason, in the order of the reason words below | one |
| `arch-change:unnamed-lines` | `<n> changed lines of the architecture file name no known component: <line_list>` | one |
| `arch-change:not-checked` | `the architecture file couldn't be compared (<whose> copy can't be read), so text changes weren't checked`, with `this run's`, `the baseline's` or `neither` in `<whose>`'s place (`neither copy can be read`) | one |
| `trust-label:differs` | `zone <zone>: Section 2 says '<cell>' and the inventory says '<label>'` | one for each zone |

**Feature 511** (2026-12-28): `links:not-proposed` and `links:mismatch` join `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]` too, before the four above, which stay the last. Their details, and the two notes', are `specs/511-link-repeated-findings/contracts/links.md` §8's.

**The reason words:**

| Reason | Words |
|---|---|
| `cap` | `over the limit of 200 findings a run or 40 an agent` |
| `failed` | `the agent failed` |
| `timed_out` | `the agent timed out` |
| `invalid` | `no usable answer or baseline row` |

A text that starts with a count reads correctly for 1: "1 finding was", "1 carried finding wasn't re-assessed and keeps".

A route has no usable verdict when every one of its candidates is unassessed for `failed`, `timed_out` or `invalid`. Within a reason, IDs are in finding-ID order. A route's reason is that of its return: `failed`, `timed_out` or `invalid`. The three pass codes and `trust-label:differs` are appended to `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]` in this table's order.

**Notes** (§8's `advisories` channel: recorded in the hand-off and the stage record, printed as `NOTE` lines and under "Notes" in `/tachi.threat-model`'s closing summary, with no effect on status or exit code) list what the pass decided:
- `reassess:lowered` and `reassess:resolved`, each with the count, the IDs and the old and new values. A RESOLVED entry also gives its reason and cause, and resolved carried `AGP-` findings and removed components' findings are included (S-15).
  - **`reassess:lowered`:** `<n> findings were rated lower: <ID> likelihood HIGH to LOW, risk High to Medium; …`. It lists an UPDATED finding whose likelihood, impact or risk level is below the baseline's, with each value that fell.
  - **`reassess:resolved`:** `<n> findings were resolved: <ID> (<component>, was <risk level>): <resolution reason>; …`, with Section 4c's reason.
  - Entries are in finding-ID order. A detail over 2,000 characters keeps whole entries and ends `and <n> more, listed in Section 8` (`reassess:lowered`) or `and <n> more, listed in Section 4c` (`reassess:resolved`).

A baseline run whose architecture changed and whose candidates were all assessed finishes with success, not with warnings.

## 10. Tests

| Module | Covers |
|---|---|
| `test_maestro_rules.py` (new) | §3: at least 25 layer names (US-7 #3); R-01 to R-06 on every shipped example's findings; SC-6; M-3 and the keyword exception; `AGP-` IDs and resolution; routes over every OWASP token in the shipped examples; byte-identical double runs (SC-5) |
| `test_reassessment_pass.py` (new) | §5, §7 and §7a on the `arch-change` fixture: SC-4(a), SC-4(c), the unnamed line, a rename, two isolated components that don't match (M-8), a removed component, `unknown`, the cap, one invalid verdict among valid ones, an unparseable return, a return with no end marker, a timeout record and a retry file, the watch mode's closed route set and exits; a PR 1-written baseline (S-17). US-5 scenario 6: on the `arch-change` fixture, no Phase 2 brief holds a carried finding's ID, text or rating, and `reassess/inputs/` doesn't exist before Phase 2's records are complete |
| `test_tachi_parts.py`, `test_tachi_stage.py` (extended for T046) | §11's loaders, one bad case for each rule; `REASSESS_ROUTES` against `ROUTE_NAMES`; a full baseline run's files all declared; `load_json_text` against `load_json` on the same bytes; the rename match and `removed` for a name that each copy holds or lacks, and with `unchanged` and `unknown`; a respelled component whose old name is in a changed line, which is a candidate with a null `inventory`; the cap walk; a zone heading that changes alone |
| `test_likelihood_rubric.py` (new) | FR-10's drift checks; §8 on seeded skewed, balanced and small sets (SC-7); P-12's count sets (a) to (d) |
| `test_threats_md_join.py`, `test_tachi_parts.py`, `test_tachi_stage.py`, `test_chain_script.py`, `test_threat_model_checks.py` (extended) | `/2` forms; the joiner's new tables; §7a's pinned inputs, overlays, exemptions and each refusal; an `AGP-` item's cells checked before its `Related:` line, whose order and cap are tested; the optional `advisories` key and `ADVISORY_CODES`; the new provenance warning codes; the readers of §6 |
| `test_pattern_synthesis.py`, `test_pattern_classification_rules.py` | They import the module; the YAML mirror is deleted; the `arch_mermaid_agentic_app` fixture is rebuilt from the real example. Both join the `f374-offline` and `f374-py39-floor` lists in the commit that makes them import the module (L-4) |

## 11. Key sets, types and limits (T049, T049b)

All are in `scripts/tachi_parts.py`. Key sets are closed: a missing or an extra key fails the load. A file goes through `read_document(path, out, schema)`, so each schema below joins `MAX_DOCUMENT_BYTES` and `_DOCUMENTS`, except `tachi.verdicts/1`, which is never a file. A writer uses `_write_document`, which validates what it writes.

| Schema constant | Value | Cap | Validator | Task |
|---|---|---|---|---|
| `INVENTORY_SCHEMA` | `tachi.phase1-inventory/2` | 512 KiB | `validate_phase1_inventory` | T049 |
| `LAYERS_SCHEMA` | `tachi.layers/1` | 2 MiB | `validate_layers` | T049 |
| `AGP_PLAN_SCHEMA` | `tachi.agp-plan/1` | 256 KiB | `validate_agp_plan` | T049 |
| `REASSESS_PLAN_SCHEMA` | `tachi.reassess-plan/1` | 4 MiB | `validate_reassess_plan` | T049b |
| `REASSESS_INPUT_SCHEMA` | `tachi.reassess-input/1` | 32 MiB | `validate_reassess_input` | T049b |
| `REASSESS_RETURN_SCHEMA` | `tachi.reassess-return/1` | 2 MiB | `validate_reassess_return` | T049b |
| `VERDICTS_SCHEMA` | `tachi.verdicts/1` | `text`'s 131,072 characters | `validate_verdicts` | T049b |
| `REASSESS_CHECKED_SCHEMA` | `tachi.reassess-checked/1` | 4 MiB | `validate_reassess_checked` | T049b |

The caps are sized above the largest file that a run within the limits below writes, so a writer's own refusal shouldn't end a run.

The pass's caps allow 12 bytes for each character, the most that the writer's ASCII escapes take (a character outside the BMP is two `\u` escapes). An input at its limits, 800 changed lines of 2,000 characters and 40 candidates, is about 26 MB (ruling 61). A return file holds `text`'s 131,072 characters at 12 bytes each, with the keys, within 2 MiB (ruling 62).

**Key sets** (`KEY_SETS` names; every key is required unless it is marked optional). The contract tests read this table. The names from `layers` down are Feature 488's own, nested ones included, and none of them is in F-374's contracts.

| `KEY_SETS` name | Keys |
|---|---|
| `inventory-component` | `name`, `dfd_type`, `description` |
| `inventory-zone` | `name`, `components`, `trust_level` |
| `check-handoff`, `stage-record` | as before, plus `advisories` (optional) |
| `layers` | `schema`, `components` |
| `layers-component` | `name`, `layer`, `keyword`, `rule` |
| `agp-plan` | `schema`, `baseline_sha256`, `facts`, `new`, `cells`, `kept`, `resolved` |
| `agp-facts` | `state`, `changed_lines` |
| `agp-new` | `id`, `pattern` |
| `agp-cells` | `component`, `threat`, `likelihood`, `impact`, `risk_level`, `mitigation`, `owasp_reference` |
| `agp-resolved` | `id`, `cause`, `condition` |
| `advisory` | `code`, `detail` |
| `reassess-plan` | `schema`, `baseline_sha256`, `facts`, `renames`, `removed`, `candidates`, `left_out`, `dispatches` |
| `reassess-facts` | `state`, `changed_lines`, `unnamed_lines` |
| `reassess-rename` | `from`, `to` |
| `reassess-candidate` | `finding_id`, `component`, `route`, `why`, `lines` |
| `reassess-left-out` | `finding_id`, `reason` |
| `reassess-dispatch` | `route`, `input`, `count` |
| `reassess-input` | `schema`, `route`, `architecture`, `changed_lines`, `candidates` |
| `reassess-line` | `line`, `text` |
| `reassess-input-candidate` | `finding_id`, `component`, `lines`, `changes`, `inventory`, `carried_data` |
| `reassess-changes` | `type`, `trust_level`, `neighbours_added`, `neighbours_removed` |
| `reassess-change` | `from`, `to` |
| `reassess-inventory` | `dfd_type`, `description`, `zone`, `trust_level` |
| `reassess-carried` | `component`, `threat`, `likelihood`, `impact`, `risk_level`, `mitigation` |
| `reassess-return` | `schema`, `route`, `outcome`, `end_marker`, `text` |
| `verdicts` | `schema`, `verdicts` |
| `verdict` | `finding_id`, `verdict`, `reason`, `fields` (optional), `cause` (optional) |
| `verdict-fields` | `threat`, `likelihood`, `impact`, `mitigation` (all optional) |
| `verdict-cause` | `lines`, `note` (optional) |
| `reassess-checked` | `schema`, `baseline_sha256`, `ignored`, `outcomes`, `unassessed` |
| `reassess-outcome` | `outcome`, `component`, `fields` (optional), `reason` (optional), `cause` (optional) |
| `agp-cause` | `kind`, `condition`, `state`, `lines` |

**Closed values:**

| Name | Values |
|---|---|
| `LAYER_RULES` | `name`, `type-description`, `none` |
| `AGP_PATTERNS` | `agent_collusion`, `temporal_attack`, `emergent_behavior` |
| `AGP_CAUSES` | `rule-change`, `architecture-change` |
| `AGP_CONDITIONS` | `multi-agent-test`, `inter-agent-flow`, `persistent-state`, `two-agents`, `inter-agent-channel` |
| `CHANGE_STATES` | `unchanged`, `changed`, `unknown`; `agp-facts` also takes `none` |
| `REASSESS_ROUTES` | `ROSTER`'s names without `tachi-`, in its order. A test compares them with `tachi_maestro_rules.ROUTE_NAMES` |
| `CANDIDATE_REASONS` (`why`) | `name-in-changed-line`, `type`, `trust-level`, `flow-neighbours` |
| `UNASSESSED_REASONS` | `cap`, `failed`, `timed_out`, `invalid`; `left_out` takes only `cap` and `invalid` |
| `RETURN_OUTCOMES` | `returned`, `failed`, `timed_out` |
| `VERDICTS` | `unchanged`, `changed`, `no-longer-applies` |
| `REASSESS_OUTCOMES` | `unchanged`, `updated`, `resolved:verdict`, `resolved:component-removed`, `resolved:agp-conditions` |
| `ADVISORY_CODES` | `likelihood-calibration`, `architecture:unchanged`, `reassess:lowered`, `reassess:resolved`, `links:dropped`, `links:unchecked`; the last two are Feature 511's (2026-12-28) |

**Types and rules**, beside the ones that §2 to §9 state:
- **Text.** A name is a `NAME` (1 to 200 characters, no tab or newline). Every other text goes through `closed_string`, a return's `text` excepted. The `component` of `agp-cells`, `reassess-candidate`, `reassess-input-candidate`, `reassess-outcome` and `reassess-carried` is such a text, because a baseline's cell can be longer than a `NAME`. `baseline_sha256` is 64 hex digits, or null in `agp-plan` alone, where it is null exactly when `facts.state` is `none`.
- **Lines** are integers other than 0, from -20,000 to 20,000, with none twice in a list. `reassess-facts`' two lists hold at most 40,000 each, and every other list of line numbers at most 20. `unnamed_lines` is a subset of `changed_lines`. Both are empty unless the state is `changed`. Each neighbour list of `reassess-changes` holds at most 20 names (ruling 61).
- **`layers`:** 1 to 500 components. `layer` is `Unclassified` and `keyword` is `""` exactly when `rule` is `none`. Otherwise `keyword` has 1 to 40 characters.
- **`agp-plan`:** `new` holds at most 3 entries, with patterns from `AGP_PATTERNS` and none twice. `cells` has exactly `new`'s IDs as keys. `kept`, `resolved` and `new` share no ID, and every ID is a canonical `AGP-` ID. `risk_level` is what `risk_level(likelihood, impact)` gives.
- **`reassess-plan`:** at most 200 candidates, at most 40 for each route, with no ID both in `candidates` and in `left_out`. `dispatches` has one entry for each route that has a candidate, `count` is its number of candidates, and `input` is `reassess/inputs/<route>.json`. `candidates` and `dispatches` are empty when the state is `unchanged`.
- **`reassess-input`:** 1 to 40 candidates, and at most 800 `changed_lines` entries. Every line that a candidate names is in `changed_lines`. In `changes.type`, `from` is one of `DFD_TYPES` or `other`, and `to` one of `DFD_TYPES`. In `changes.trust_level`, `from` and `to` are each one of `TRUST_LEVELS`, or null for a component in no zone (ruling 59). Every value of `reassess-carried` is text on one line, not empty. The loader doesn't check its levels against their closed sets, because the writer takes only a usable row (§5).
- **`verdicts`:** at most 200 entries. A bad top level makes the route `invalid`. An entry is checked by `verdict_problem(entry, candidate) -> Optional[str]`, which returns the reason and never raises, so one bad entry costs only its own candidate. A `cause` with an empty `lines` needs a `note`.
- **`reassess-checked`:** `outcomes` has one key for each open baseline finding, canonical. `fields` and `reason` go with `updated`. `reason` and a `verdict-cause` go with `resolved:verdict`. An `agp-cause` goes with `resolved:agp-conditions`. The other two outcomes hold only `outcome` and `component`. An entry of `unassessed` has the key set `reassess-left-out`, with a `reason` from all of `UNASSESSED_REASONS` (ruling 32). Every ID in `unassessed` has the outcome `unchanged`, and appears once, in finding-ID order.

**Names that several lanes use:**

```python
LAYER_NAMES: Tuple[str, ...]      # beside LAYERS, in its order: "Foundation Model" … "Agent Ecosystem". A test compares it with attack-chains.py's table
def risk_level(likelihood: str, impact: str) -> str: ...          # the OWASP 3x3 matrix; a test compares it with the joiner's MATRIX lines
def line_list(lines: Sequence[int]) -> str: ...                   # §7
def load_json_text(text: str) -> Dict[str, Any]: ...              # load_json's steps after decoding; load_json calls it. Raises PartError("unparseable")
def reassess_prompt(input_path: str, project_root: str) -> str: ...
```

`THREAT_MODEL_COUNTS` gains, last and in this order: `likelihood_new_high`, `likelihood_new_medium`, `likelihood_new_low`, `likelihood_carried_high`, `likelihood_carried_medium`, `likelihood_carried_low`. `STAGE_COUNT_KEYS["threat-model"]` follows from it.

**The declared paths** (`_threat_model_declared`), under `.tachi-build/`: `phase1/layers.json`, `phase1/agp.json`, `reassess/plan.json` and `reassess/checked.json` join `_RUN_FILES`. `reassess/inputs/<route>.json`, `reassess/returns/<route>.json` and `reassess/returns/<route>.retry.json` are declared for a `<route>` in `REASSESS_ROUTES`, and for no other name.

## 12. Commands (`scripts/tachi-stage.py`)

| Command | Exits | Prints |
|---|---|---|
| `layers --out DIR (--baseline FILE \| --no-baseline)` | 0; 1 the inventory or the baseline is missing; 2 one is refused, or the baseline names too many components (§5, ruling 58) | `{"components": <n>, "agp": {"new": [IDs], "kept": [IDs], "resolved": [IDs]}}` |
| `reassess-plan --out DIR --baseline FILE` | 0; 1 a file is missing; 2 a file is refused, a record is missing, a return exists, or the baseline names too many components (§5, ruling 58) | `{"state", "candidates": <n>, "left_out": <n>, "dispatches": [{"route", "agent_type", "prompt", "count"}]}` |
| `reassess-check --out DIR --baseline FILE` | 0; 1 a file is missing; 2 a file is refused | `{"counts": {<outcome>: <n>}, "updated": [{"finding_id", "risk_level"}], "resolved": [IDs], "renames": [{"from", "to"}], "unassessed": <n>}` |
| `watch --pass reassess [--retry] --out DIR ROUTE [ROUTE ...]` | 0 (Feature 503: also `waiting`); 2 a usage or guard error; 3 the deadline passed | as Phase 2's watch, with routes in `pending` |

- `--baseline` names the baseline run's `threats.md`. It goes through `check_run_file`, as `baseline-index`'s does, and its directory is the baseline run's. `reassess-plan`'s and `reassess-check`'s baseline must have the digest that `agp.json` recorded.
- Each command prints one JSON object, as `dump_json` writes it, and a refusal in ADR-050 D4's form.
- `--retry` without `--pass` is exit 2. `--pass` takes only `reassess`. With it, the positional arguments are 1 to 14 routes, none twice.
- With no dispatch, the orchestrator starts no watch and goes straight to `reassess-check`.
- The function behind the mode is `watch_reassess(out, routes, retry=False, seconds=WATCH_SECONDS_REASSESS, poll=WATCH_POLL_SECONDS)`. `watch`'s signature doesn't change.
  - **Feature 503** (2026-12-31; `specs/503-wave-deadline/contracts/wave-wait.md` §1): `watch_reassess` and `watch` now both gain one last argument, `slice_seconds`, whose default is `WATCH_SLICE_SECONDS`, 50. Only tests pass it.
