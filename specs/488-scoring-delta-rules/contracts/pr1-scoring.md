# Contract: PR 1, Scoring (FR-1 to FR-9)

The interfaces and rules that PR 1's lanes build against. Signatures are of record: a change goes back to the architect. Names in `_private` form are not of record.

## W0 rulings (2026-12-22)

The architect settled these items before W1. Each is folded into the section it names. They fill gaps inside the approved decisions (D-1 to D-7, M-1 to M-4, PL-1 to PL-4). Where `plan.md` or `tasks.md` words an interface differently, this file governs.

1. **Two flags on one CVSS check (§1).** `VectorCheck` gains `also`, last, and `step` takes the new table's values.
2. **Step 4's tags (§1).** A row that records no tags is tested under this run's tags, then under no tags. A recorded empty set counts as recorded.
3. **`cvss_chain` loses `score_bounds`** (§1), as the plan and T013 say. `old()` is built from `asset_outcome` and a private clamp, so no fresh score can be bounded.
4. **`_LEGACY_BOUNDS` is a literal table** (§1), and `tachi_scoring.bounds()` is removed.
5. **`category_default_gap` lives in `tachi_scoring.py`** (§1). A peer that copies its primary's assessment doesn't carry the category-default flag.
6. **Derived causes (§1).** `derived_cause` settles the composite's and the band's cause. A rule or architecture change wins over a tag change in the same run. An architecture change gets its own derived cause, `trust-or-flows-differ`, because `rule-change` would be false (US-4 #8).
7. **`borrowed-primary=<ID>` beats `assessed-unrecorded`** on one row (§1).
8. **The pass test comes before `assessed-unrecorded`** (§1). Accepted: an already elevated vector with s = base(v) above 9.2 passes unflagged and keeps its score.
9. **`input:reachability:out-of-range` can't fire any more** (§1). Accepted: every row it checked now carries `rule-not-applied`.
10. **The resolver's word lists, clause split and `matched` are exact** (§3). Clauses are split before hyphens become spaces, or ` - ` would be lost.
11. **One effective level (§3).** `effective_trust_level` applies W-6 and the raise, for fresh and carried rows alike.
12. **The label is never written into `reachability.trust_level`** (§3). That value is a closed enum, and the next run would drop the row.
13. **`raised_by` holds 1 to 200 characters** (§4), the component-name limit.
14. **`unmatched` counts flows** (§4; US-3 #6). The warning code is `flows-unmatched`, with the count in the detail: a stage-record code can't hold a space or a parenthesis.
15. **`architecture_change` and `flow_neighbours`** have exact return rules (§5).
16. **A refused `baseline_threats`** has a stated effect (§5).
17. **`Corrections` has fields**, `rule_change_corrections` takes `raised_by` in place of `raised`, effective levels are compared, and a reachability flag is raised only when the value moved (§6).
18. **A row with no stored counts** is `rule-not-applied` with or without a marker (§6).
19. **`borrowed_from` loses `form`** (§8): the two rows say it.
20. **The summary lines have exact text** (§4a).
21. **Denied or lowered trust never reads as Trusted** (§3): `un` joins the next word, `dis` and `mis` join a next word that starts with `trust`, `trust` alone is no keyword, and a negated or lowered Trusted word acts as a qualifier. An edited line counts twice in `changed_lines` (§5).
22. **`baseline_threats` is capped at 16 MiB, not 1 MiB** (§5). The two architecture copies stay at 1 MiB.
23. **`ArchitectureChange.unusable`** says whose copy couldn't be compared, so the note names the right folder (§4a, §5).
24. **The printed `--rescore` command** stops at 500 IDs or 4,096 characters, and says how many it left out (§4a, §10).
25. **A peer known only from a legacy SARIF reference** is scored on its reference's own text, or refused when there is none (§7).

**P1 rulings (2026-12-22),** from the checkpoint, security and code reviews of PR 1. Each is folded into the section it names.
- **The comparison** is `_changed_lines`, not `difflib`, and a name over 200 characters is ignored (§5).
- **A moved component** takes its new zone: `rule_change_corrections` gains `moved_to`, and `Corrections` gains `zone` (§6).
- **The printed `--rescore` command** names the input folder, adds `--output-dir` when the output folder is another one, quotes folders and stands in backticks (§4a).
- **One line each.** The trust label, the source name and the data cell are printed with their whitespace collapsed, the label cut to the part that is matched (§3, §4). A persisted `raised_by` is collapsed, and one with a newline or tab is refused on read (§4).
- **Borrowed scores.** The reader keeps one flag for a row and drops one that names the row's own ID. The flag may name a RESOLVED finding (§8).
- **The category-default line** says that the score is compared before any asset-tag elevation (§4a).

**Test pins, by lane:**

| Pin | Moves because of | Lane (task) |
|---|---|---|
| `test_tachi_scoring_rules.py`: the fields of `BaselineRow` and `VectorCheck`, `route_scorer_units`' signature, `BASELINE_FILE_NAMES`, every `cvss_chain(..., score_bounds=...)` call, `VectorCheck.step`'s `renderer` and `3a`, and `ts.bounds` | 1 to 4, §5, §7, §8 | T (T014) |
| `test_contract_text_374.py`: the PR 1 count-key set and its union with the reference's row | §1's count keys | S3 (T085) |
| `test_tachi_parts.py`: the count-key sets | §1's count keys | S4 (T012) |
| `test_render_risk_scores.py`: `CLOSED_FLAGS`, its `cvss_chain(..., score_bounds=None)` and `ts.bounds` calls, and the persisted `score_bounds` rows | §1's vocabulary; 3 and 4 | T (T025) |
| `test_fixture_374.py`: `CLOSED_VOCABULARY` and its `ts.bounds` calls | §1's vocabulary; 4 | F (T008) |
| `test_cvss_category_defaults.py`: the `ts.bounds` unit cases | 4 | S3 (T028) |

F-374's `part-files.md` was corrected with these rulings, so no W1 lane edits it.

## 0. Interfaces of record

All are in `scripts/tachi_scoring_rules.py` unless the table says otherwise. T011 commits each one with its exact signature. A row marked "real" is implemented in T010 or T011. The others raise `NotImplementedError` until the task named.

| Name | § | Lands |
|---|---|---|
| `tachi_scoring.CATEGORY_DEFAULT_LIMIT`, `tachi_scoring.category_default_gap` | 1 | real (T010) |
| `_LEGACY_BOUNDS` | 1 | real (T010) |
| `cvss_chain`, `CvssChain`, `VectorCheck`, `check_carried_vector` | 1 | T013. T011 changes no signature here |
| `derived_cause` | 1 | T013 |
| `SCORING_RULES`, `RULES_MARKER`, `read_rules_marker` | 2 | real (T011) |
| `TRUST_KEYWORDS`, `TRUST_QUALIFIERS`, `TRUST_NEGATIONS`, `TRUST_LOWERING`, `TrustResolution`, `resolve_trust_label`, `effective_trust_level` | 3 | real (T011) |
| `name_key`, `EntryPoints`, `entry_points`, `reachability_score` | 4 | real (T011) |
| `MAX_COMPARED_BYTES`, `MAX_COMPARED_LINES`, `ArchitectureChange`, `architecture_change`, `flow_neighbours` | 5 | real (T011) |
| `BASELINE_FILE_NAMES` with `"architecture.md"`, last | 5 | real (T011, not T021): S4's T022 resolves the baseline copy through it |
| `Corrections`, `rule_change_corrections` | 6 | T021; `zone` and `moved_to` added at P1 |
| `route_scorer_units`' `rescore` | 7 | T016 |
| `tachi_parsers.parse_sarif_member_set`'s `reference_details` key | 7 | S4, with T022 |
| `borrowed_from` | 8 | T021 |
| `BaselineRow.persisted_flags`, `BaselineRow.raised_by` | 8 | the fields in T011, `raised_by` filled there and `persisted_flags` in T021 |

A stubbed keyword is accepted at its default, so existing callers keep working: `route_scorer_units` raises only for a non-empty `rescore`.

## 1. Flag vocabulary amendment (P-1, S-3, FR-21)

This amends F-374's closed list (`specs/374-large-architecture-pipeline-resilience/contracts/module-signatures.md`, "The scorer's flag vocabulary, closed") in place, with a dated note. Its copies change in the same commit: the count-key set in `tachi_parts.py` (T012); `CLOSED_FLAGS` in the renderer's test (T025); `CLOSED_VOCABULARY` in the fixture's test (T008); and the template's legend (T026). The renderer's `FLAG_KINDS` holds kinds, and no kind is new, so it doesn't change.

| Flag | Fires on | On later runs | Counted on | Stage-record count key |
|---|---|---|---|---|
| `divergent:cvss_base:category-default` | Freshly assessed rows whose CVSS base score before the asset modifier (`chain.base`) is more than 1.0 from the category default (strictly greater) | Not carried | Its own summary line; never `run.warn` | `category_default` |
| `corrected:cvss_base:bound-removed` | A carried row whose stored CVSS equals the bounded value of its vector and not the base (the decision table below) | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-rule` | A pre-marker carried row whose reachability moves under S-5 or FR-7, or because its component is in another zone in this run | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-or-flows-differ` | A marker-era carried row whose reachability moves when it is recomputed under S-1's narrowing | On the run whose change caused it | Corrections | `recomputed_after_change` |
| `corrected:composite_score:rule-change`, `corrected:severity_band:rule-change` | Derived values that moved only because of a rule-change cause above | With the cause | Corrections | `rule_changes` |
| `corrected:composite_score:trust-or-flows-differ`, `corrected:severity_band:trust-or-flows-differ` | Derived values that moved because of the architecture-difference cause above | With the cause | Corrections | `recomputed_after_change` |
| `unchecked:reachability:rule-not-applied` | A carried row with no stored counts (pre-v4.48.5) | Every run | One line | `rule_not_applied` |
| `unchecked:cvss_base:borrowed-primary=<ID>` | A carried cross-category peer identified as borrowed (S-8) | Every run (read back) | Its own line | `borrowed` |
| `override:cvss_base:rescored` | A row listed in `--rescore` whose values the scorer re-assessed (§10). Stored and Rendered hold the old and new CVSS | Once, on the run that re-scored it | Its own summary line, `Re-scored on request: <n> (<IDs>)` | `rescored` |
| *Retired:* `unchecked:reachability:compound-trust-label`, `unchecked:cvss_base:bound-n17c` | Never written again. A baseline that carries one is read without error, and the flag is dropped | — | — | — |

**Count keys.** Besides the keys above, `kept_after_change` (§6), `flows_unmatched` (flows, §4) and `level_differences` (components on §4a's level-difference line, FR-8.1) are counted. All of them join the `risk-score` stage's set in `STAGE_COUNT_KEYS` only, not `compensating-controls`'s (they are split out of the shared `_PR1_COUNT_KEYS`). The per-kind counts stay as they are, except that `divergent` stops counting `divergent:cvss_base:category-default`.

**Derived values.** Today's `corrected:<dim>:arithmetic` and `corrected:severity_band:band-mapping` stay for error causes. When the only upstream cause is a rule change, the derived fields take `rule-change`; when it is an architecture difference, `trust-or-flows-differ`. `remediation_sla`, `risk_disposition` and `review_date` keep `follows-band`.

```python
def derived_cause(*, stored: Any, rendered: Any, under_baseline_tags: Any, under_stored_inputs: Any,
                  upstream: Optional[str]) -> Optional[str]
    # None | "asset-tags" | "rule-change" | "trust-or-flows-differ" | "error"
```

It serves the composite (`Decimal`) and the band (`str`) alike, by equality. The first match decides:
1. `stored` is `None`, or equals `rendered` → `None`.
2. `stored == under_baseline_tags` → `asset-tags` (ruling A: the tags alone moved it).
3. `upstream` is set and `stored == under_stored_inputs` → `upstream`.
4. Otherwise → `"error"`. The renderer then applies today's rounding test, and else `arithmetic` or `band-mapping`.

- `under_baseline_tags` is the value that the new rules give with the row's recorded tags (none recorded counts as none).
- `under_stored_inputs` is the value that the row's own stored CVSS and reachability give, with the rendered exploitability and scalability. With no error upstream, those stored values are what the old rule gave.
- `upstream` is `"rule-change"` when the row carries `bound-removed` or `trust-rule`, and `"trust-or-flows-differ"` when it carries that cause. It is `None` when an input of the composite carries an error cause (`vector` or `arithmetic`). The first two never meet: one needs a baseline with no current marker, the other needs a current one.
- So when a rule change and the tags both moved a derived value, it takes one flag, the rule's. This is S-4's treatment, and `classify_band_change` agrees with it.
- A stored composite that is only rounding away from `under_stored_inputs` is passed as equal to it, and is counted as normalized.

**The category-default gap** (`scripts/tachi_scoring.py`):

```python
CATEGORY_DEFAULT_LIMIT = Decimal("1.0")

def category_default_gap(category: str, base: Decimal) -> Decimal   # abs(base - default_score(category))
```

The renderer flags a row when the gap of `chain.base` is greater than the limit. It does so only for a row that the agent assessed in this run: NEW, UPDATED, without a usable baseline row, or in `--rescore`. A peer that copies its primary's assessment (§7) isn't flagged, because its primary is.

**The CVSS chain** has no bounds:

```python
@dataclass(frozen=True)
class CvssChain:
    base: Decimal
    assessed: Decimal                  # equals base
    forced: bool
    elevated_vector: Optional[str]
    elevated_base: Optional[Decimal]
    cvss_base: Decimal
    clamp_cause: Optional[str]         # "ceiling" or None

def asset_outcome(assessed: Decimal, vector: str, tags: Sequence[str]) -> Decimal   # unchanged
def cvss_chain(vector: str, *, tags: Sequence[str]) -> CvssChain
```

**The carried CVSS check under the new rule** (M-2).

```python
@dataclass(frozen=True)
class VectorCheck:
    cvss_base: Optional[Decimal]          # the value to render
    flag: Optional[str]                   # the deciding flag, or None when the value passes
    step: str                             # "1" | "missing" | "2" | "3" | "4" | "5" | "6", in both forms
    assessed: Optional[Decimal] = None    # base(v); None at steps 1 and 5
    also: Tuple[str, ...] = ()            # step 4's second flag, or empty

def check_carried_vector(row: BaselineRow, *, tags: Sequence[str]) -> VectorCheck   # signature unchanged
```

`s` is the stored score, `v` the stored vector and `tags` this run's tags.
- `new(v, t)` is `asset_outcome(base(v), v, t)`.
- `old(v, t)` is `asset_outcome(clamp(base(v), b), v, t)`, where `b` is the row's stored `score_bounds` in renderer form, or any category's `_LEGACY_BOUNDS` entry in legacy form. A renderer-form row with no `score_bounds` has no `old()`, so step 4 can't match it.
- `recorded` is `row.tags_used` when it is not `None`. An empty tuple is recorded. When it is `None`, step 3 uses `()`, and step 4 tries `tags` first and then `()`.

The first match decides:
1. No vector: keep `s`, `unverifiable:cvss_base:no-vector`.
   - `"missing"`: a vector and no `s`: render `new(v, tags)`, `input:cvss_base:missing`, as today.
2. `s == new(v, tags)`: passes.
3. `s == new(v, recorded)`: render `new(v, tags)`, `retagged:cvss_base:asset-tags`.
4. `s == old(v, recorded)`: render `new(v, tags)`, `corrected:cvss_base:bound-removed`. When `new(v, t)` for the tag set `t` that matched differs from `new(v, tags)`, the tags moved the score too, and `also` is `("retagged:cvss_base:asset-tags",)`. The kinds differ, so the two don't collide.
5. Legacy form, a tag in `tags`, and 9.2 < `s` < `base(elevate(v, tags))`: keep `s`, `unchecked:cvss_base:assessed-unrecorded`. This one test covers today's steps 2 and 5.
6. Otherwise: render `new(v, tags)`, `corrected:cvss_base:vector`.

Against today's legacy list, two readings move:
- An already elevated vector with `s == base(v)` above 9.2 now passes at step 2 unflagged, with the same score.
- Step 3's old ceiling clause (`s` = 9.2) needs no step: step 2 passes it when `base(v)` is 9.2 or less, and step 4 matches it otherwise.

**The bound table** stays as legacy, read-only data in `tachi_scoring_rules`, as literals, so a later change of a default can't change what an old release did. `tachi_scoring.bounds()` and `_BOUNDS_BY_CATEGORY` are removed.

```python
_LEGACY_BOUNDS: Mapping[str, Tuple[Decimal, Decimal]] = {
    "spoofing": (Decimal("7.2"), Decimal("9.2")),
    "tampering": (Decimal("6.1"), Decimal("8.1")),
    "repudiation": (Decimal("3.3"), Decimal("5.3")),
    "info-disclosure": (Decimal("5.5"), Decimal("7.5")),
    "denial-of-service": (Decimal("6.5"), Decimal("8.5")),
    "privilege-escalation": (Decimal("8.9"), Decimal("10.0")),
    "agentic": (Decimal("8.9"), Decimal("10.0")),
    "llm": (Decimal("8.3"), Decimal("10.0")),
}
```

**Precedence, one flag per kind and field.** An error beats a rule change, which beats an architecture difference.
- `unchecked:cvss_base:borrowed-primary=<ID>` beats `unchecked:cvss_base:assessed-unrecorded`: it names where the score came from. The value is the same.
- `rule-not-applied` suppresses `input:reachability:out-of-range` on the same row. That check read only legacy rows, and every legacy row lacks counts, so the renderer never raises the string now, and S2 deletes the check. The string stays in the vocabulary, and the legend says it is found only in files from v4.48.5 to v4.48.7.

**Grammar.** `kind:field:cause`, split at the last `:`. No cause holds a `:`.

## 2. The rules marker (PL-1, S-2)

- **The marker:** the renderer writes `<!-- tachi-scoring-rules: 2 -->` on its own line, immediately before the provenance stamp.
- **The names:** `SCORING_RULES: int = 2` and `RULES_MARKER: str = "<!-- tachi-scoring-rules: %d -->"`.
- **The reader:** `tachi_scoring_rules.read_rules_marker(text: str) -> Optional[int]` returns the last marker's integer, or `None` (absent or malformed). It reads the last line that starts with `<!-- tachi-scoring-rules:`. That line must be the whole marker, with 1 to 4 ASCII digits, or the result is `None`. The caller passes the decoded bytes of the pinned `baseline_risk_scores`. A baseline was written before this rule when the value is `None` or lower than `SCORING_RULES = 2` (a new constant in `tachi_scoring_rules.py`, which the renderer writes into the marker). A value higher than `SCORING_RULES` (a newer tachi's baseline) counts as current and is not corrected (L-9).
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

```python
TRUST_KEYWORDS: Tuple[Tuple[str, Tuple[str, ...], Tuple[str, ...]], ...]   # (level, whole words, stems), least trusted first
TRUST_QUALIFIERS: Tuple[str, ...] = ("sandbox", "isolat", "restrict", "nontrust")   # stems
TRUST_NEGATIONS: Tuple[str, ...] = ("no", "not", "non", "without", "never")
TRUST_LOWERING: Tuple[str, ...] = ("zero", "low", "lower", "lowest", "less", "least", "limited", "minimal", "none")   # whole words

def effective_trust_level(resolution: TrustResolution, stated: Optional[str], *, raised: bool) -> str
```

`trust-zones.md` 2c states this table word for word:

| Level | Whole words | Stems |
|---|---|---|
| Untrusted | `internet` | `untrust`, `distrust`, `mistrust`, `external`, `public`, `unauth` |
| Semi-Trusted | `semi`, `dmz`, `perimeter` | `semitrust`, `partial`, `gateway` |
| Trusted | `trusted`, `core` | `internal`, `private`, `backend` |

1. **Truncate and casefold.** A label over 200 characters is cut to 200, for matching only.
2. **Canonical.** With `-` and `_` read as spaces and whitespace collapsed, the whole label equals `trusted`, `semi trusted`, `semitrusted`, `untrusted` or `un trusted` → that level, rule `canonical`, `matched` empty.
3. **Clauses, then words.** Split the casefolded label into clauses at `( ) , ; / :` and at a hyphen, en dash or em dash with whitespace on both sides. Only then split each clause into words, the runs of letters and digits. A word `un` is joined to the word after it in its clause, and a word `dis` or `mis` is joined to it when that word starts with `trust`, so `un-trusted zone` reads as `untrusted zone` and `mis trusted` as `mistrusted`, while `MIS internal network` keeps its words.
4. **Keywords.** A word matches a whole word it equals, or a stem it starts with. The bare word `trust` is no keyword, because `zero trust`, `low trust` and `trust level: low` don't state trust.
5. **Negation.** An Untrusted or Semi-Trusted keyword is ignored when a word of `TRUST_NEGATIONS` is among the two words before it in the same clause. A Trusted keyword, or the word `trust`, is negated when one is anywhere before it in the same clause. Every Trusted keyword in the label is negated when some clause ends with a word of `TRUST_NEGATIONS` or with `false`, as in `Trusted: no`. A negated Trusted keyword or `trust` counts as a qualifier, not as a keyword.
6. **Qualifiers.** These are a word that starts with a stem of `TRUST_QUALIFIERS`, a word negated under step 5's Trusted rule, and a word of `TRUST_LOWERING` when the label holds the word `trust` or when `trusted` is one of the next two words in its clause. That `trusted` is then no keyword. When every keyword left is Trusted and there is a qualifier → Semi-Trusted, rule `qualifier`, and `matched` holds the qualifiers only. Negation doesn't remove a qualifier. A qualifier with no keyword left, such as `Isolated`, is step 9's `no-match`.
7. **Several levels** → the least trusted wins, rule `least-trusted`. `matched` holds every keyword left.
8. **One level** → that level, rule `keywords`. `matched` holds every keyword left.
9. **No keyword left** → Semi-Trusted, rule `no-match`, `matched` empty. An empty label is one.

`matched` holds the label's words, casefolded, in label order.

**No label that denies or lowers trust reads as Trusted.** Outcomes that the table test pins:

| Label | Level | Rule |
|---|---|---|
| `Un-trusted zone`, `un trusted network`, `Distrusted internal zone` | Untrusted | `keywords` or `least-trusted` |
| `Dis-trusted zone`, `mis trusted network` | Untrusted | `keywords` |
| `un_trusted` | Untrusted | `canonical` |
| `Not-trusted`, `Nontrusted`, `Not a trusted internal zone`, `Trusted: no` | Semi-Trusted | `no-match` |
| `Zero trust`, `Least trusted`, `Low trust`, `Trust level: low`, `Trustless` | Semi-Trusted | `no-match` |
| `Nontrusted internal`, `Zero-trust internal network`, `Least trusted internal zone`, `Trust level: low (internal)` | Semi-Trusted | `qualifier` |
| `High trust zone` | Semi-Trusted | `no-match` (the safe reading; the label is shown) |
| `Trusted (least privilege)`, `Internal, low latency`, `Internal trust zone` | Trusted | `keywords` |

Under `no-match`, a scorer's Untrusted stands (W-6). Other wordings, such as `formerly trusted`, aren't recognized; the label and its reading are shown so a person can see them.

**`effective_trust_level`** gives the one level that is scored and stored, for fresh and carried rows alike:
- it starts from `resolution.level`, or from Untrusted when the rule is `no-match` and `stated` is Untrusted (W-6);
- when `raised` is true and that level is Trusted, it is Semi-Trusted (§4).

`stated` is the scorer's level for a fresh row and the stored level for a carried one.

**Used by** the renderer, the planner's FR-13 comparison (PR 2) and the fixture oracle. The scorer's stated level for a zone is compared with the resolution:
- Rules `canonical` to `least-trusted`: the resolver's level wins, and the existing `corrected:trust_level:trust-label` applies.
- Rule `no-match`: a scorer's Untrusted stands; anything else becomes Semi-Trusted (W-6).
- The flag is raised when the stated level differs both from the level before the raise and from the effective level. So a scorer that already stated the raised level isn't corrected, and the raise itself is never shown as a label correction. Rendered holds the effective level.

**The table test** has at least 20 labels, including every US-3 example.

**Shown to the user.** For a label outside the three canonical values, a reason line in Section 3's Reachability block reads `**Trust**: <level> (label "<label>": <rule>[, <matched words>])`, for example `**Trust**: Semi-Trusted (label "Trusted (sandboxed)": qualifier, sandboxed)`.
- "Outside the three" means that the rule isn't `canonical`. `<level>` is the level before the raise.
- The line follows the `**Score**: … | **Trust Zone**: …` line, whose form doesn't change, with a blank line between them.
- It is written for a row whose label this run resolved: a fresh row, a copied peer, or a carried row that §6 recomputed.
- It is never written into Scoring Inputs. `reachability.trust_level` there is a closed enum, and the next run would drop a row that held more.
- The label is escaped by the shared code (FR-22).
- The line prints the part of the label that is matched, its first 200 characters, with its whitespace collapsed, so an input adds no line to Section 3 (amended at P1).

## 4. The entry-point raise (FR-7, FR-8, S-6)

```python
def entry_points(components: Mapping[str, str],         # name -> DFD type
                 zones: Mapping[str, TrustResolution],   # zone name -> resolution
                 membership: Mapping[str, str],          # component -> zone
                 flows: Sequence[Mapping[str, str]]      # parse_scope_data's data_flows: "source", "destination", "data"
                 ) -> EntryPoints

@dataclass(frozen=True)
class EntryPoints:
    raised: Mapping[str, Tuple[str, str]]   # component, as `components` spells it -> (source, as `components` spells it; the data cell)
    unmatched: int                          # flows with at least one endpoint that matches no component

def name_key(name: str) -> str   # casefolded, whitespace collapsed: how names are compared everywhere in PR 1

def reachability_score(trust_level: Optional[str], zone: Optional[str], *, auth_barriers: int, network_boundaries: int) -> Decimal
```

`reachability_score` is the renderer's `_reachability`, moved unchanged. The renderer and §6 both call it.

- **Untrusted source:** a component whose zone resolves to Untrusted, or an External Entity in no zone. A type is an External Entity when its `name_key` is `external entity`. A component is in no zone when `membership` doesn't list it, or lists a zone that `zones` doesn't hold.
- **Raised:** a destination whose zone resolves to Trusted, with an Untrusted source. The first flow in table order names the reason.
- **Endpoints** match component names by `name_key`, as zones and membership do. A flow with an unmatched or empty endpoint raises nothing and is counted once, even when both ends are unmatched.
- **The renderer:**
  - a raised fresh row starts at 5.5;
  - the zone keyword, barriers and boundaries follow, as `_reachability` does today;
  - the row is raised when its component is in `raised` and its level before the raise is Trusted (`effective_trust_level`). A row with no zone keeps the 5.0 default;
  - a second reason line, in the place §3 gives, reads `**Trust**: Raised to Semi-Trusted: receives "<data>" from <source> (Untrusted)`. A row can have both lines, the label's first.
- **Missing flow data:**
  - with no Data Flows row, D8's SARIF fallback included, one run warning, code `flows-missing`;
  - with unmatched flows, one warning, code `flows-unmatched`, whose detail starts with the count: `<n> data flows name no known component, so they raise nothing`.
- **Persisted:** `reachability.trust_level` holds the effective level, and `reachability.raised_by` the source (P-2).
- **`reachability.raised_by`** joins `_INPUT_FIELDS` as text of 1 to 200 characters, the component-name limit, checked for forbidden characters like `reachability.zone` (`_refuse_forbidden_baseline`). It is read into `BaselineRow.raised_by` (§8). A source name over 200 characters, which only a hand-written `threats.md` can hold, is cut to 200 when it is persisted. It is persisted with its whitespace collapsed, and a value with a newline or tab is refused on read, so tachi never writes one that its next run refuses (amended at P1). It is written first among Section 6's extra fields. A copied peer takes it from its primary with the other reachability inputs. A carried raised row's reason line reads `**Trust**: Raised to Semi-Trusted: receives data from <source> (Untrusted)`, because the data cell isn't stored (L-8). Both forms of the line print `<data>` and `<source>` with their whitespace collapsed (amended at P1).

## 4a. Summary lines (notes, never `run.warn`)

The renderer's summary (stdout) prints these on their own lines, after the integrity-flags line and before the warnings, in this order. Each prints only when its count isn't 0, or its state holds. None of them changes the run's status or exit code:
- `Far from category default: <n> findings assessed in this run have a CVSS score, before any asset-tag elevation, more than 1.0 from their category's default (Section 6 lists them).`
- `Corrections: <n> corrected values (<r> by a tachi rule change, <a> by an architecture change, <o> for other reasons).`
- `Reachability rule not applied: <n> carried findings have no stored barrier counts, so they kept their reachability.`
- `Borrowed scores: <n> carried findings keep a score taken from a primary in another category (<IDs>).`
- `Re-scored on request: <n> (<IDs>)`
- `Kept after architecture change: <n> carried findings kept their stored trust level (their component's level and flows didn't change, or the changed lines don't name it).`
- `Architecture not compared: <where> has no usable architecture.md (missing, unreadable, or over 1 MiB or 20,000 lines), so carried trust levels weren't updated for architecture changes.`
- ``Trust levels differ on <component>: NEW findings use <level>, carried findings keep <level> (<IDs>). To score the carried ones again: `/tachi.risk-score <in> [--output-dir <out>] --baseline <dir> --rescore <IDs>`.``

Details:
- **The Corrections line adds up:** `<n>` = `<r>` + `<a>` + `<o>`, and all three print, 0 included. Each `corrected` flag is counted once:
  - `<n>` is every `corrected` flag, the stage record's `corrected`.
  - `<r>` is the flags whose cause is `bound-removed`, `trust-rule` or `rule-change`, the derived composite and band included. It is the record's `rule_changes`.
  - `<a>` is the flags whose cause is `trust-or-flows-differ`, the derived composite and band included. It is the record's `recomputed_after_change`.
  - A `corrected` flag on `remediation_sla`, `risk_disposition` or `review_date` follows the band, whatever its cause. It is counted in `<r>` or `<a>` when the same finding's `severity_band` flag is, and otherwise in `<o>`.
  - `<o>` is the rest: `vector`, `arithmetic`, `band-mapping`, `rounding` and `trust-label`, and governance flags on any other finding, a re-scored one included. It has no record key.
- The integrity-flags line counts no finding whose only flag is `divergent:cvss_base:category-default`.
- `<IDs>` follows the ten-ID rule of ADR-050 D2, except inside the `--rescore` command, which names the IDs in finding-ID order up to the first of two limits: 500 IDs (`MAX_IDS`, what `params.rescore` holds) and 4,096 characters of ID list (§10). When it is cut, the line ends with ` <k> more don't fit in one command.`, where `<k>` counts the IDs left out.
- `<in>` is the folder of the input `threats.md`, and `--output-dir <out>` is printed only when the output folder is another one. The three folders are quoted with `shlex.quote`. The backticks are part of the line: the planner refuses a path that holds a backtick or a control character, so none can end it early. `<component>` is printed with its whitespace collapsed.
- "Architecture not compared" prints when a baseline is in use and `facts.state` is `unknown`. `<where>` follows `facts.unusable` (§5): `run` gives `this run's folder`, `baseline` gives `the baseline run folder`, and `both` gives `neither this run's folder nor the baseline run folder`, with `has a usable` in place of `has no usable`. "Kept after architecture change" prints only when the state is `changed`.
- **Level differences.** Components are compared by `name_key`. A line is written for a component when a carried row with a stored level uses a level that none of its fresh or copied rows uses. `<level>` is the levels in use, least trusted first, joined by ` and `. `<IDs>` are those carried rows. `level_differences` counts the lines.

The `flows-missing` and `flows-unmatched` lines stay run warnings (FR-8).

## 5. Architecture-change facts (S-1)

```python
@dataclass(frozen=True)
class ArchitectureChange:
    state: str                          # "unchanged" | "changed" | "unknown"
    changed_lines: Tuple[int, ...]      # 1-based, in the current copy (deleted lines: the baseline copy's numbers, negated)
    named: Mapping[int, Tuple[str, ...]]  # changed line -> known component names it contains
    unusable: str = ""                  # which text made the state unknown: "run" | "baseline" | "both"; "" otherwise

def architecture_change(current: Optional[str], baseline: Optional[str],
                        components: Sequence[str]) -> ArchitectureChange

MAX_COMPARED_BYTES: int = 1024 * 1024   # each text, encoded as UTF-8; the planner's cap on the two architecture copies too
MAX_COMPARED_LINES: int = 20_000        # each text, before any line is dropped

def flow_neighbours(flows: Sequence[Mapping[str, str]]) -> Mapping[str, frozenset]
    # name_key -> the name_keys at the other end of its flows, either direction, itself excluded
```

- `unknown` when either text is `None`, is over 1 MiB, holds more than 20,000 lines, or isn't valid UTF-8. The caller decodes strictly, and passes `None` for a copy that isn't UTF-8. `changed_lines` and `named` are then empty, as they are for `unchanged`.
- `changed_lines` lists the current copy's changed lines in ascending order, then the deleted lines in the baseline's order, negated. `named` has a key only for a line that names at least one component, and its names are spelled as `components` gives them.
- An edited line is a deletion and an addition, so it appears twice, as `n` and as `-m`. Its old text is searched for names too, so a name that the edit removed still counts.
- `flow_neighbours` ignores an empty endpoint and keeps one that matches no component.
- Lines are compared after removing `\r` and trailing whitespace, and after dropping lines that hold no letter or digit (blank lines, rules, fences, table separators). A copy that is identical after this is `unchanged`. Line numbers are those of the original copies.
- The comparison is `_changed_lines` (it replaces `difflib`, L-3; amended at P1). A line that stands once in each copy is an anchor when no other such line changed sides with it. Between two anchors, lines that are equal from the top, then from the bottom, are unchanged. Every other line is changed. So a moved line is reported with each line it passed, and never fewer lines are reported than changed. The cost is near-linear.
- A name is found as a whole word, casefolded, by scanning. A name of 2 characters or fewer, or of more than 200, is ignored. No regex is built from input.
- **Pinned inputs.** `tachi-stage.py plan --stage risk-score` pins, when present and when they pass `check_run_file`:
  - `architecture_copy`: `<run dir of the input threats.md>/architecture.md`;
  - `baseline_architecture_copy`: `<baseline run dir>/architecture.md`;
  - `baseline_threats`: `<baseline run dir>/threats.md`.

  The two architecture copies are capped at 1 MiB (`MAX_COMPARED_BYTES`), because they are compared line by line. `baseline_threats` has the input `threats.md`'s own cap, `tachi_parts.MAX_AGENT_INPUT_BYTES` (16 MiB): it is only parsed, by the readers that already parse the input at that size, and borrowed scores can be identified on one run only, so a skip on a large baseline would be permanent. `"architecture.md"` joins `BASELINE_FILE_NAMES`. The renderer reads only the pinned bytes. A copy that is absent or refused gives `unknown`. The planner reads all three through `tachi_parts.read_capped`, so it follows no link (amended at P1).
  - The names are the plan's `inputs` keys. The `threats-md` stage pins its own `baseline_threats`, at the same cap.
  - **When `baseline_threats` isn't pinned or isn't UTF-8,** nothing stops. No borrowed score is identified (§8). `flows_differ` is false, and neighbours and component names come from this run alone. When a baseline is in use, one Input Issues line says so: `The baseline threats.md was not read, so borrowed scores and the baseline's data flows were not checked`.
- **Components** are this run's Section 1 names together with the baseline `threats.md`'s.

## 6. Carried rows under the new rules (FR-5)

```python
def rule_change_corrections(row: BaselineRow, *, marker: Optional[int], facts: ArchitectureChange,
                            run_level: Optional[TrustResolution], raised_by: Optional[str],
                            named: bool, flows_differ: bool, moved_to: Optional[str] = None) -> Corrections

@dataclass(frozen=True)
class Corrections:
    reachability: Optional[Decimal]   # the value to render; the stored one, as stored, when the row has no counts
    trust_level: Optional[str]        # the effective level to use and store
    raised_by: Optional[str]          # the source to store, and to name in the reason line
    flags: Tuple[str, ...]            # at most one, on reachability
    recomputed: bool                  # the level was resolved in this run, so §3's label line applies
    kept: bool                        # counted as kept_after_change
    zone: Optional[str] = None        # the zone to use and store
```

It covers reachability only: the CVSS score is `check_carried_vector`'s, and the derived values are `derived_cause`'s.

- `marker` is `read_rules_marker`'s value; "no marker" below means written before this rule (§2).
- `run_level` is the resolution of this run's §2 label for `row.zone` (the stored zone). When that zone is no longer in §2, it is the label of the component's own §2 zone. When there is neither, or the row stores no zone, it is `None`, and `None` carries the stored level, with no flag.
- `moved_to` is the first §2 zone that lists the component in this run, when the baseline's §2 listed it in `row.zone` and this run's §2 lists it, but not there. Otherwise it is `None`. Names and zones are compared by `name_key`. So a component that §2 lists in several zones hasn't moved while the stored zone still lists it, whatever the order of the rows. When `moved_to` is set, `run_level` is the resolution of its label. A row that is recomputed then uses and stores that zone, keywords included.
  - **A renamed zone is a move.** The row takes the new name's keywords, as a fresh finding does, so its reachability can change although the zone's label didn't.
  - **Limits.** `--rescore` is the way out of each:
    - A move is seen only against the baseline's §2. When a run keeps the row (its architecture wasn't compared, or no changed line names the component), the next baseline already lists the new zone. Later runs then keep the old zone and its level, and the "Kept after architecture change" line can count the row.
    - A stored Untrusted stays when the new zone's label matches nothing (§3's `no-match`), because nothing then says that exposure fell.
    - A component that is now listed in a second zone as well keeps the stored zone's level.
- `raised_by` is the source in `EntryPoints.raised` for the row's component, or `None`.
- **This run's effective level** is `effective_trust_level(run_level, row.trust_level, raised=raised_by is not None)`. Levels are compared as effective levels, because the stored level is one.
- `named` is true when a changed line names the component or one of its flow neighbours, in this run's §1 flows or the baseline's.
- `flows_differ` is true when the component's `flow_neighbours` differ between the two §1 flow tables.
- **No counts** means that `auth_barriers` or `network_boundaries` is `None`.

The first matching row decides:

| Condition | Result |
|---|---|
| No counts, with or without a marker | Keep R and the stored level; `rule-not-applied` |
| No marker, `run_level` set | Recompute R from this run's effective level and the stored counts. Store the level. `trust-rule` if R moved |
| Marker present, `facts.state != "changed"` | Carry the stored level |
| Marker present, changed, `named`, `run_level` set, and this run's effective level differs from the stored level, `flows_differ`, or `moved_to` is set | Recompute, as above; `trust-or-flows-differ` if R moved |
| Otherwise | Carry the stored level |

- **R** is always `reachability_score(level, row.zone, …)` over the stored counts, with the recomputed or the carried level. The stored zone gives the keywords (P-3), or `moved_to` when the row was recomputed with it.
- **An error wins.** When the stored R isn't `None` and differs from `reachability_score(row.trust_level, row.zone, …)`, the old rule didn't give it, and a moved R is `corrected:reachability:arithmetic`.
- **`raised_by` out** is the input `raised_by` when the row was recomputed and the raise changed its level, `row.raised_by` when it was carried, and otherwise `None`.
- **`kept`** is true only for a row with counts that is carried while `facts.state` is `changed`, so the summary line is true of every finding it counts.

The bound correction is idempotent: the next run finds `s == new(v, tags)` at §1's step 2, in both forms.

## 7. The peer router (FR-3, S-7)

```python
def route_scorer_units(open_rows: Sequence[Mapping[str, str]], *, groups: Sequence[Mapping[str, object]],
                       baseline: Optional[BaselineScores], lacking: Optional[Mapping[str, Sequence[str]]] = None,
                       rescore: frozenset = frozenset()) -> ScorerRouting   # ScorerRouting and peer_divergence are unchanged
```

`rescore` holds canonical IDs and is one keyword, last, with a default, as `lacking` was at W2. An ID in `rescore` that is carried goes to `to_agent`, and its `status` entry stays `UNCHANGED` (§10). A non-carried peer goes to `copy_primary` iff `PREFIX_CATEGORY[prefix(peer)] == PREFIX_CATEGORY[prefix(primary)]` and the primary is in `to_agent` in this routing. TE and AG are the same category (`agentic`), and so are OI, MI and LLM (`llm`). The router applies the category test itself: `carried_peers` holds only same-category pairs, so `peer_divergence` runs over `carried_peers` and `copy_primary` as today, with no test of its own. An ID in `rescore` that isn't carried changes nothing. Every tuple keeps the input's order.

**A peer known only from a legacy SARIF reference** (D8's fallback, when `threats.md` is absent). It routes like any other peer, and it is judged on the text that its reference holds. The reader dropped that text; the router doesn't change.
- **The reader** (`tachi_parsers.parse_sarif_member_set`, lane S4). With `with_details=True`, the return gains a last key, `reference_details`: `{id: {component, threat, mitigation, risk_level, layer, kind}}`, one entry per member that has no result of its own, from the first `relatedLocations` entry that names it.
  - `threat` is `message.text` after `<ID>: `, `component` is `logicalLocations[0].name`, and `kind` is `logicalLocations[0].kind`. The other three are `None`, and so is a value that is missing or blank.
  - `details` keeps its meaning, a member's own result, so the controls stage still refuses such a member.
- **The planner** (`_read_member_set`, lane S4) **and the renderer** (`_sarif_reference`, lane S2) take a member's text from `details`, else from `reference_details`. So a copied or carried peer shows its own component and threat too.
- **No threat text.** When such a member is in `to_agent` and its reference holds no threat, the planner ends with exit 2 before it writes or dispatches anything: `threats.sarif names <ID> only as a peer reference with no threat text, so there is nothing to score it on`. The remedy is the fallback's own: `restore threats.md, or regenerate it with /tachi.threat-model`. A missing component alone isn't refused: it renders as `Unspecified`, as it does for any result without one.
- **Tests.** S4: `test_tachi_parsers.py`, and `test_tachi_stage.py`, whose test that the scorer never plans such a member now covers same-category peers only. T: `test_render_risk_scores.py`.

## 8. Borrowed scores (S-8)

`borrowed_from(peer: BaselineRow, primary: BaselineRow) -> bool`, used only when the baseline has no marker. A row with no vector is never borrowed. The caller checks that the two are in different scoring categories and that both have a baseline row.
- **Both rows in renderer form:** the vector, the eight sub-scores, `reachability.zone`, `reachability.trust_level` and both counts are all equal.
- **Either row in legacy form:** the vector and the four stored scores (CVSS, E, S, R) are equal.

The groups are the baseline `threats.md`'s own Section 4a groups (from the pinned `baseline_threats`). With a marker, the flag is read back and re-emitted.

`BaselineRow` gains two fields, last, in this order:

```python
    persisted_flags: Tuple[str, ...] = ()   # the two persistent flags of §6's Score Flags table, as kind:field:cause
    raised_by: Optional[str] = None         # §4's reachability.raised_by
```

The reader keeps only `unchecked:cvss_base:borrowed-primary=<ID>`, whose `<ID>` must pass the finding-ID pattern and not be the row's own, one for a row (the first), and `unchecked:reachability:rule-not-applied`. It drops every other flag silently, the retired ones included, because each is recomputed. The renderer re-emits the first from `persisted_flags`. The second follows from the missing counts on every run (§6), so the row carries it once either way.

**A RESOLVED primary (amended at P1).** The primary may be RESOLVED in this run or a later one, and the flag keeps naming it. So the SARIF self-check's RESOLVED scan (ADR-050 D8) leaves out one string: a `score-flags` entry of `risk-scores.sarif` that is exactly `unchecked:cvss_base:borrowed-primary=<valid ID>`. A RESOLVED ID anywhere else still fails the check.

## 9. Review dates (S-4)

S-4 is `classify_band_change` as it is; `governance_for` gains no parameter (L-1). `classify_band_change(..., band_with_baseline_tags)` already gives the split, and `_carry` must compute `band_with_baseline_tags` with the new rules:
- If the rule alone moved the band, it is `corrected`: the original scoring date is used (R-5), and the finding can be overdue.
- If only tags moved it, it is `retagged-up` or `retagged-down`: ruling A applies.
- If both moved it, recomputing with the baseline's tags doesn't give the stored band, so it is `corrected`: the rule's treatment applies.
- If neither moved it, nothing changes.

The four cases are tested through `_carry`.

## 10. `--rescore` (P-11, S-16)

- **Usage:** `/tachi.risk-score <out> [--baseline <dir>] --rescore ID[,ID…]` passes `--rescore` to `tachi-stage.py plan`.
- **Validation:** each ID must have the finding-ID form, and the list is at most 4,096 characters and 500 IDs (`MAX_IDS`); a longer one makes the plan exit 2, naming the limit it passed. An ID must be an open UNCHANGED finding with a baseline row; an unknown, malformed, RESOLVED or baseline-less ID makes the plan exit 2, naming it. An ID that is already NEW or UPDATED in this run is accepted with a note, `<ID> is already scored fresh in this run`, and left out of `params.rescore` (PM I-2).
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
| `test_scoring_rules_488.py` (new) | §1 precedence, `derived_cause` and the carried CVSS decision table step by step, with step 4's three tag cases (recorded, recorded empty, unrecorded), §2 (including a higher marker), §4, §4a, §5 (the line filter and the 20,000-line limit), §6's table row by row, §7, §8, §9's four cases through `_carry`, §10's five tests; SC-1 and SC-9 (a second render over its own output moves nothing). FR-7.2: the raise on each shipped `examples/*/threats.md` equals the PRD's FR-7 table, and each model's unmatched-endpoint count is 0 |
| `test_render_risk_scores.py`, `test_tachi_scoring_rules.py`, `test_tachi_stage.py`, `test_fixture_374.py` (extended) | Goldens re-attributed (FR-24); the `rules-upgrade` fixture variant (legacy, v4.48.5 to v4.48.7 forms, a borrowed peer, a missing architecture copy) |
| `test_contract_text_488.py` (new) | No bound text in the sweep list; no "same underlying issue"; `trust-zones.md` 2c equals the resolver's lists; the flag legend equals §1 |
| `test_cvss_category_defaults.py` | The bounded-range table test is replaced by an absence test |
