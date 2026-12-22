# Contract: PR 1, Scoring (FR-1 to FR-9)

The interfaces and rules that PR 1's lanes build against. Signatures are of record: a change goes back to the architect. Names in `_private` form are not of record.

## 1. Flag vocabulary amendment (P-1, S-3, FR-21)

This amends F-374's closed list (`specs/374-large-architecture-pipeline-resilience/contracts/module-signatures.md`, "The scorer's flag vocabulary, closed") in place, with a dated note. Its copies change in the same commit: the renderer's `FLAG_KINDS`; the count-key set in `tachi_parts.py`; the vocabularies held by the fixture test and the renderer test; and the template's legend.

| Flag | Fires on | On later runs | Counted on | Stage-record count key |
|---|---|---|---|---|
| `divergent:cvss_base:category-default` | Freshly assessed rows whose CVSS base score before the asset modifier (`chain.base`) is more than 1.0 from the category default (strictly greater) | Not carried | Its own summary line; never `run.warn` | `category_default` |
| `corrected:cvss_base:bound-removed` | A carried row whose stored CVSS equals the bounded value of its vector and not the base (the decision table below) | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-rule` | A pre-marker carried row whose reachability moves under S-5 or FR-7 | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-or-flows-differ` | A marker-era carried row recomputed under S-1's narrowing | On the run whose change caused it | Corrections | `recomputed_after_change` |
| `corrected:composite_score:rule-change`, `corrected:severity_band:rule-change` | Derived values that moved only because of a rule-change cause above | With the cause | Corrections | (counted with their cause) |
| `unchecked:reachability:rule-not-applied` | A carried row with no stored counts (pre-v4.48.5) | Every run | One line | `rule_not_applied` |
| `unchecked:cvss_base:borrowed-primary=<ID>` | A carried cross-category peer identified as borrowed (S-8) | Every run (read back) | Its own line | `borrowed` |
| `override:cvss_base:rescored` | A row listed in `--rescore` whose values the scorer re-assessed (§10). Stored and Rendered hold the old and new CVSS | Once, on the run that re-scored it | Its own summary line, `Re-scored on request: <n> (<IDs>)` | `rescored` |
| *Retired:* `unchecked:reachability:compound-trust-label`, `unchecked:cvss_base:bound-n17c` | Never written again. A baseline that carries one is read without error, and the flag is dropped | — | — | — |

**Count keys.** Besides the keys above, `kept_after_change` (§6), `flows_unmatched` (§4) and `level_differences` (components on §4a's level-difference line, FR-8.1) are counted. All of them join the `risk-score` stage's set in `STAGE_COUNT_KEYS` only, not `compensating-controls`'s (they are split out of the shared `_PR1_COUNT_KEYS`). The per-kind counts stay as they are, except that `divergent` stops counting `divergent:cvss_base:category-default`.

**Derived values.** Today's `corrected:<dim>:arithmetic` and `corrected:severity_band:band-mapping` stay for error causes. When the only upstream cause is a rule change, the derived fields take `rule-change`. `remediation_sla`, `risk_disposition` and `review_date` keep `follows-band`.

**The carried CVSS check under the new rule** (M-2). `old(v, tags)` is the chain with the bounds the row was scored under: its stored `score_bounds` in renderer form, or any category's ±1.0 bounds in legacy form. `new(v, tags)` has no bounds.
1. No vector: `unverifiable:cvss_base:no-vector`, as today.
2. `s == new(v, tags)`: passes.
3. `s == new(v, tags_used)`: `retagged:cvss_base:asset-tags`, as today.
4. `s == old(v, tags_used or tags)`: render `new(v, tags)`, `corrected:cvss_base:bound-removed`. If the tags also changed, add `retagged:cvss_base:asset-tags`: different kind, so no collision.
5. Legacy steps 2 and 5's `assessed-unrecorded` cases, as today.
6. Otherwise `corrected:cvss_base:vector`.

A derived value (composite, band) takes `rule-change` when the value that the old rule gives from the stored inputs equals the stored value. That means `old` CVSS and, for a trust-rule row, the stored R. Otherwise it takes today's `arithmetic` or `band-mapping`.

The bound table stays as legacy-read-only data: `tachi_scoring_rules._LEGACY_BOUNDS` (moved from `tachi_scoring.bounds`), never applied to a fresh row.

**Precedence, one flag per kind and field.** An error beats a rule change, which beats an architecture difference. `rule-not-applied` suppresses `input:reachability:out-of-range` on the same row.

**Grammar.** `kind:field:cause`, split at the last `:`. No cause holds a `:`.

## 2. The rules marker (PL-1, S-2)

- **The marker:** the renderer writes `<!-- tachi-scoring-rules: 2 -->` on its own line, immediately before the provenance stamp.
- **The reader:** `tachi_scoring_rules.read_rules_marker(text: str) -> Optional[int]` returns the last marker's integer, or `None` (absent or malformed). A baseline was written before this rule when the value is `None` or lower than `SCORING_RULES = 2` (a new constant in `tachi_scoring_rules.py`, which the renderer writes into the marker). A value higher than `SCORING_RULES` (a newer tachi's baseline) counts as current and is not corrected (L-9).
- The marker sits before the stamp, so `read_stamp` (the last `<!-- tachi-provenance:` line) and the "last line is the stamp" checks are undisturbed.
- The marker's number changes only when a later rule change needs its own one-time correction.

## 3. The trust resolver (S-5, FR-6)

```python
@dataclass(frozen=True)
class TrustResolution:
    level: str            # "Trusted" | "Semi-Trusted" | "Untrusted"
    matched: Tuple[str, ...]   # keywords and qualifiers that counted, in label order
    rule: str             # "canonical" | "keywords" | "qualifier" | "least-trusted" | "no-match"

def resolve_trust_label(label: str) -> TrustResolution
```

1. Normalize: casefold, treat `-` and `_` as spaces, and collapse whitespace. A label over 200 characters is truncated for matching only.
2. **Canonical:** the whole label equals one of `trusted`, `semi trusted`, `semitrusted` or `untrusted` → that level, rule `canonical`.
3. **Tokenize** into words. Clause separators are `( ) , ; / :` and ` - `.
4. **Keyword stems**, from `trust-zones.md` 2c's table, which the reference states word for word. A stem matches a word that equals it or starts with it, where the stem is listed as a stem.
5. **Negation:** a keyword is ignored when one of `no`, `not`, `non`, `without` or `never` is among the two words before it in the same clause. `non` also negates as a prefix (`non-public` → `non public`).
6. **Qualifiers** (`sandboxed`, `isolated`, `restricted`, and their stems) turn a Trusted reading into Semi-Trusted. Rule `qualifier`.
7. **Several levels remain** → the least trusted wins. Rule `least-trusted`.
8. **No match** → Semi-Trusted. Rule `no-match`.

**Used by** the renderer, the planner's FR-13 comparison (PR 2) and the fixture oracle. The scorer's stated level for a zone is compared with the resolution:
- Rules `canonical` to `least-trusted`: the resolver's level wins, and the existing `corrected:trust_level:trust-label` applies.
- Rule `no-match`: a scorer's Untrusted stands; anything else becomes Semi-Trusted (W-6).

**The table test** has at least 20 labels, including every US-3 example.

**Shown to the user.** For a label outside the three canonical values, the Scoring Inputs' trust row and the reason line read `<level> (label "<label>": <rule>[, <matched words>])`, for example `Semi-Trusted (label "Trusted (sandboxed)": qualifier, sandboxed)`. The label is escaped by the shared code (FR-22).

## 4. The entry-point raise (FR-7, FR-8, S-6)

```python
def entry_points(components: Mapping[str, str],         # name -> DFD type
                 zones: Mapping[str, TrustResolution],   # zone name -> resolution
                 membership: Mapping[str, str],          # component -> zone
                 flows: Sequence[Mapping[str, str]]      # Section 1 rows, by column name
                 ) -> EntryPoints   # raised: {component: (source, data)}, unmatched: int
```

- **Untrusted source:** a component whose zone resolves to Untrusted, or an External Entity in no zone.
- **Raised:** a destination whose zone resolves to Trusted, with an Untrusted source. The first flow in table order names the reason.
- **Endpoints** match component names after casefold and whitespace collapse. An unmatched endpoint is counted.
- **The renderer:**
  - a raised fresh row starts at 5.5;
  - the zone keyword, barriers and boundaries follow, as `_reachability` does today;
  - the reason line beside the score reads `Raised to Semi-Trusted: receives "<data>" from <source> (Untrusted)`.
- **Missing flow data:**
  - with no Data Flows table, one run warning, `flows-missing`;
  - with unmatched endpoints, one warning, `flows-unmatched (<n>)`.
- **Persisted:** `reachability.trust_level` holds the effective level, and `reachability.raised_by` the source (P-2).
- **`reachability.raised_by`** joins `_INPUT_FIELDS` as text of 1 to 120 characters, checked for forbidden characters like `reachability.zone` (`_refuse_forbidden_baseline`). A carried raised row's reason line reads `Raised to Semi-Trusted: receives data from <source> (Untrusted)`, because the data cell isn't stored (L-8).

## 4a. Summary lines (notes, never `run.warn`)

The renderer's summary prints these on their own lines. None of them changes the run's status or exit code:
- `Kept after architecture change: <n> carried findings kept their stored trust level (their component's level and flows didn't change, or the changed lines don't name it).`
- `Architecture not compared: the baseline run folder has no readable architecture.md, so carried trust levels were kept as stored.`
- `Trust levels differ on <component>: NEW findings use <level>, carried findings keep <level> (<IDs>). To score the carried ones again: /tachi.risk-score <out> --baseline <dir> --rescore <IDs>.`

The `flows-missing` and `flows-unmatched (<n>)` lines stay run warnings (FR-8).

## 5. Architecture-change facts (S-1)

```python
@dataclass(frozen=True)
class ArchitectureChange:
    state: str                          # "unchanged" | "changed" | "unknown"
    changed_lines: Tuple[int, ...]      # 1-based, in the current copy (deleted lines: the baseline copy's numbers, negated)
    named: Mapping[int, Tuple[str, ...]]  # changed line -> known component names it contains

def architecture_change(current: Optional[str], baseline: Optional[str],
                        components: Sequence[str]) -> ArchitectureChange
```

- `unknown` when either text is `None`, is over 1 MiB, holds more than 20,000 lines, or isn't valid UTF-8.
- Lines are compared after removing `\r` and trailing whitespace, and after dropping lines that hold no letter or digit (blank lines, rules, fences, table separators). A copy that is identical after this is `unchanged`. Line numbers are those of the original copies.
- The comparison is `difflib.SequenceMatcher(None, baseline_lines, current_lines, autojunk=False)` (L-3).
- A name is found as a whole word, casefolded, by scanning. A name of 2 characters or fewer is ignored. No regex is built from input.
- **Pinned inputs.** `tachi-stage.py plan --stage risk-score` pins, when present and when they pass `check_run_file`:
  - `architecture_copy`: `<run dir of the input threats.md>/architecture.md`;
  - `baseline_architecture_copy`: `<baseline run dir>/architecture.md`;
  - `baseline_threats`: `<baseline run dir>/threats.md`.

  Each is capped at 1 MiB. `"architecture.md"` joins `BASELINE_FILE_NAMES`. The renderer reads only the pinned bytes. A copy that is absent or refused gives `unknown`.
- **Components** are this run's Section 1 names together with the baseline `threats.md`'s.

## 6. Carried rows under the new rules (FR-5)

`rule_change_corrections(row: BaselineRow, *, marker: Optional[int], facts: ArchitectureChange, run_level: Optional[TrustResolution], raised: bool, named: bool, flows_differ: bool) -> Corrections`

- `marker` is `read_rules_marker`'s value; "no marker" below means written before this rule (§2).
- `run_level` is the resolution of this run's §2 label for `row.zone` (the stored zone). When that zone is no longer in §2, it is the label of the component's own §2 zone. When there is neither, it is `None`, and `None` carries the stored level, with no flag, counted as `kept_after_change`.
- `named` is true when a changed line names the component or one of its flow neighbours, in this run's §1 flows or the baseline's.
- `flows_differ` is true when the component's neighbour set differs between the two §1 flow tables.

| Condition | Result |
|---|---|
| No marker, renderer form, counts stored | Recompute R from `run_level` (raised if `raised`) and the stored counts. Store the level. `trust-rule` if R moved |
| No marker, no counts | Keep R; `rule-not-applied` |
| Marker present, `facts.state != "changed"` | Carry the stored level; no recompute |
| Marker present, changed, `named`, and `run_level` differs from the stored level or `flows_differ` | Recompute; `trust-or-flows-differ` |
| Marker present, changed, otherwise | Carry; counted as `kept_after_change` in the stage record and on §4a's line |

The bound row is idempotent: with no `score_bounds` stored, nothing is corrected again.

## 7. The peer router (FR-3, S-7)

`route_scorer_units(..., rescore: frozenset = frozenset())` gains one keyword, last, with a default, as `lacking` did at W2. An ID in `rescore` that is carried goes to `to_agent`, and its `status` entry stays `UNCHANGED` (§10). A non-carried peer goes to `copy_primary` iff `PREFIX_CATEGORY[prefix(peer)] == PREFIX_CATEGORY[prefix(primary)]` and the primary is in `to_agent` in this routing. TE and AG are the same category (`agentic`), and so are OI, MI and LLM (`llm`). `peer_divergence` runs only over same-category `carried_peers` and `copy_primary`.

## 8. Borrowed scores (S-8)

`borrowed_from(peer: BaselineRow, primary: BaselineRow, *, form: str) -> bool`, used only when the baseline has no marker:
- **Renderer form:** the vector, the eight sub-scores, `reachability.zone`, `reachability.trust_level` and both counts are all equal.
- **Legacy form:** the vector and the four stored scores (CVSS, E, S, R) are equal.

The groups are the baseline `threats.md`'s own Section 4a groups (from the pinned `baseline_threats`). With a marker, the flag is read back and re-emitted.

`BaselineRow` gains `persisted_flags: Tuple[str, ...] = ()`, read from §6's Score Flags table. Only `unchecked:cvss_base:borrowed-primary=<ID>` and `unchecked:reachability:rule-not-applied` are re-emitted from it. Every other flag is recomputed.

## 9. Review dates (S-4)

S-4 is `classify_band_change` as it is; `governance_for` gains no parameter (L-1). `classify_band_change(..., band_with_baseline_tags)` already gives the split, and `_carry` must compute `band_with_baseline_tags` with the new rules:
- If the rule alone moved the band, it is `corrected`: the original scoring date is used (R-5), and the finding can be overdue.
- If only tags moved it, it is `retagged-up` or `retagged-down`: ruling A applies.
- If both moved it, recomputing with the baseline's tags doesn't give the stored band, so it is `corrected`: the rule's treatment applies.
- If neither moved it, nothing changes.

The four cases are tested through `_carry`.

## 10. `--rescore` (P-11, S-16)

- **Usage:** `/tachi.risk-score <out> [--baseline <dir>] --rescore ID[,ID…]` passes `--rescore` to `tachi-stage.py plan`.
- **Validation:** each ID must have the finding-ID form, and the list is at most 4,096 characters. An ID must be an open UNCHANGED finding with a baseline row; an unknown, malformed, RESOLVED or baseline-less ID makes the plan exit 2, naming it. An ID that is already NEW or UPDATED in this run is accepted with a note, `<ID> is already scored fresh in this run`, and left out of `params.rescore` (PM I-2).
- **Effect:**
  - The planner records the sorted IDs in `params.rescore`, which is covered by the plan digest. The renderer passes `params.rescore` to the router (§7), so both route the listed IDs `to_agent`.
  - Their Source is `fresh`: the renderer scores them as fresh rows. A rescored row keeps `UNCHANGED` in every output, and its SARIF `baselineState` stays `unchanged`.
  - **Governance** follows M-1's rule-change treatment, not UPDATED's (PM W-1): `governance_for` is called with status `UNCHANGED` and, when the band moved, `band_change="corrected"` (R-5), else `"none"`. In `_score_fresh` this is today's UPDATED call, `classify_band_change(..., band_with_baseline_tags=None)`, which gives `corrected` exactly when the band moved, extended to rescored rows. So the review date counts from the original scoring date with the new band's SLA, and a band rise can make the finding overdue at once; a band that holds keeps its review date; an SLA override keeps its review date in every case. Owner, overrides and ID are kept. A moved SLA, disposition or review date carries today's `corrected:<field>:follows-band`.
  - Each row carries `override:cvss_base:rescored` (§1): kind `override`, because a person asked for it. It is shown once, on the run that re-scored it, with the old and new CVSS in the Flags table's Stored and Rendered columns.
- **Documented in** `.claude/commands/tachi.risk-score.md` (usage, validation, the clock) and in PR 1's release notes (FR-25 item 11, S-16), as an additive option (PM I-3).
- A rescored row whose tags also moved is classed `corrected` (W-1's clock, never `retagged-*`). A rescored peer goes `to_agent` and isn't divergence-checked; carried peers of a rescored primary are.
- **Tests:** a band rise (overdue at once), a band fall (original date plus the longer SLA), a band that holds (review date kept), a refused ID, and an already-fresh ID accepted with the note.

## 11. Variance record (FR-9, S-9)

- **The tool:** `tests/tools/score_variance.py <risk-scores.md>…` (not shipped) prints, for each finding, the minimum and maximum CVSS and composite, and its band changes.
- **The run set:** the count of band changes, N, the model ID, the effort, the date, the tachi version and the input SHA-256.
- **The record:** `docs/guides/RISK_SCORE_VARIANCE.md` holds L1's and L2's tables. Methodology 5.6 points to it.

## 12. Tests (gated in `f374-offline` and `f374-py39-floor`)

| Module | Covers |
|---|---|
| `test_trust_resolver.py` (new) | §3's label table and the W-6 case |
| `test_scoring_rules_488.py` (new) | §1 precedence and the carried CVSS decision table step by step, §2 (including a higher marker), §4, §4a, §5 (the line filter and the 20,000-line limit), §6's table row by row, §7, §8, §9's four cases through `_carry`, §10's five tests; SC-1 and SC-9 (a second render over its own output moves nothing). FR-7.2: the raise on each shipped `examples/*/threats.md` equals the PRD's FR-7 table, and each model's unmatched-endpoint count is 0 |
| `test_render_risk_scores.py`, `test_tachi_scoring_rules.py`, `test_tachi_stage.py`, `test_fixture_374.py` (extended) | Goldens re-attributed (FR-24); the `rules-upgrade` fixture variant (legacy, v4.48.5 to v4.48.7 forms, a borrowed peer, a missing architecture copy) |
| `test_contract_text_488.py` (new) | No bound text in the sweep list; no "same underlying issue"; `trust-zones.md` 2c equals the resolver's lists; the flag legend equals §1 |
| `test_cvss_category_defaults.py` | The bounded-range table test is replaced by an absence test |
