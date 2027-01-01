# Contract: frozen module signatures for W2

> Normative for F-374. Frozen at W1 (2026-11-22, T023) under ADR-050 D5, and ADR-050 governs where this file and the ADR disagree. W2's lanes code to these names, parameters and return shapes:
> - R1b writes `tachi_scoring_rules.py` (T042–T044);
> - P writes the new `tachi_parsers` functions (T033, T048, T142, T143);
> - R1, C, R2, R3a and D call these functions, or write the formats below.

**The freeze.**
- Additive changes keep it: a new keyword argument with a default, or a new dataclass field or dict key with a default, added last. The owning lane names each one in its commit message.
- A rename, removal, reorder or type change needs an architect amendment to this file.
- **Additions ruled at W2 (2026-11-23), all additive:** `BaselineRow.component`, `.threat` and `.risk_level`; `ScorerRouting.status`; `route_scorer_units(..., lacking=None)`; `parse_markdown_table`'s `row_lines` and `keep_bold` (lane P's, recorded here); and `sarif_common.resolve_explicit`. The scorer's closed flag vocabulary gains four strings.
- **Additions ruled at the P0 checkpoint (2026-11-23, T061), all additive:** `BaselineResolution.file_reasons` (R1b's, named in T042's commit and recorded here, P0-12); `parse_sarif_member_set(..., with_details=False)` (P0-3); `tachi_parts.forbidden_character` (P0-4); and `"3a"` among `VectorCheck.step`'s values (P0-2). The comments on `BaselineRow.tags_used` and `.scored_on` now read "whenever §6 records them" (P0-2), which widens what the reader fills without changing a type.
- **Additions ruled at W3 (2026-11-23), from P0-6 and the PM's W3 ruling 1, all additive:** `VectorCheck.assessed`, last, defaulting to `None`. `peer_divergence` keeps its signature and now also serves NEW and UPDATED peers. The controls `matrix_row`'s form is pinned in the persisted-inputs format below, with no change to a type.
- **From the W3 sweep (2026-11-23), also additive:** `parse_sarif_member_set`'s return gains `details` only with `with_details=True`, and each entry carries `kind` too (FX0, named in `7d133c6`); `match_heading` gains `outside_fences=False`, keyword-only (from T087's observation). The fallback risk label is pinned under `details`, with no new function.
- **From W3's closing sweep (2026-11-23), also additive, each recorded below from W3's code:**
  - `tachi_parts.MATRIX_ROW_CELLS`, `matrix_row_cells`, `RECOMMENDATION_KEYS` and `EFFORT_LEVELS`, with the two controls checks that step 9 runs (FX0c, named in `c6ee943`);
  - `sarif_common.RULES`, `taxonomy_name_for`, `build_rules` and `COPIED_TEXT_PROPERTIES`, `build_driver(..., version=None)` and `self_check`'s evidence-URI guard (R3a, named in `d0277a3`), and the RESOLVED scan's skip list (`b9b4962`, W3 ruling Q9).

  W3's rulings d had already recorded `COUNT_KEYS`' `cell_overwrites` and `forbidden_character`'s lone surrogate. No name is renamed or removed.
- **Ruled at W4 (2026-11-24), additive:** `tachi_parsers.parse_finding_layers`, from T066's group U-1, which T146 writes (below); and `parse_correlation_groups`' `repeated` key, always present and added last, from PM W4 ruling R-F (T146's lane, in `57892ff`). No production caller reads that function's whole return, and each test that compared it whole gains `"repeated": []`. No name is renamed or removed.
- **Ruled at the P1 checkpoint (T070, 2026-11-24) and landed in W6's batch (S3), additive:** `tachi_parts.atomic_write(path, data, mode_of=None)`, the rest of T064's SA-4 (P1-2).
  - **What `mode_of` does.** Given, it is a path whose permission bits the written file takes in place of `path`'s own, through the same rule (`_mode_for`): a regular file hands over its `rwx` bits, and anything else, nothing at all included, gives `0666 & ~umask`. The bits are set on the open descriptor, as before, and `None` keeps the replaced file's own bits.
  - **Who passes it.** A renderer's two staged writes pass the canonical path that the staged file will replace. The planner's pre-image copy passes the canonical path it copies, and `fail`'s restore passes the pre-image's path, because the canonical name is empty by then. A new keyword with a default, added last, so no caller changes and no name is renamed or removed.
- **Ruled at the P1 checkpoint (T070) and moved into PR 1 by the PM (W6, ruling Q1), additive:** `tachi_parsers.parse_markdown_table(..., escaped_pipes=False)`, P1-3, last and defaulting to the reading every caller has had.
  - **What it does.** Given, GitHub's `\|` form is a pipe inside its cell: a `|` after an odd run of backslashes stays in its cell, and the cell holds the pipe without that one backslash, as GitHub renders it. That form is all it accepts, and it fails closed on anything else (P2-1). A `|` after an even run of backslashes, none included, still ends the cell. GitHub's own parser reads a pipe after a double backslash as escaped, and an escaped closing pipe leaves a row with no closing pipe, so the rule is stricter than GitHub's in those two cases: the row comes out a cell too many or a cell short, and `parse_reference_set` refuses it. The header row is read by the same rule as its rows.
  - **Who asks for it.** `parse_reference_set` and `parse_finding_layers`' Section 7 step (`_section_7_layers`) only, so a row of Section 7 is one row for both. The per-finding tables, `parse_threats_findings` and every extractor keep the default (NFR-1), and `parse_reference_set` still refuses a row with more cells than its header after the option has read the escaped pipes, so a pipe outside GitHub's `\|` form is still refused, a raw pipe above all (T067a's M1, with the `&#124;` remedy).
- **Ruled at W6 (S3, 2026-11-24) from the Step 8 economy gate's EC-2, additive:** `tachi_parts.snapshot_key(relpath: str) -> str`, the planner's private `_snapshot_key` made public.
  - **What it is.** A file's key in the plan's `out_snapshot`: its path, or `./unrecordable:` and the SHA-256 of its bytes for a name that `path_problem` refuses (SA-5). The planner keeps its own name for it, as an alias.
  - **Who calls it.** The planner (`plan`'s snapshot, and `fail`'s declared-paths check) and each renderer's declared-paths check, so a file that was there at plan time and hasn't changed is found by one key in all three. Before EC-2 each renderer looked up the raw path, so a name such as macOS's `Icon` and a carriage return made a clean run warn `undeclared-paths-unrecordable` and exit 5. Only the key is shared: the walk and the undeclared check stay three copies, which SA-12's follow-up (T080) hoists.
- **Ruled at W2′'s entry (S1′, 2026-11-24), additive:** `tachi_parsers.parse_chain_outcome` and `tachi_parsers.CHAIN_OUTCOME_LABEL`, the first slice of T116 (lane OC, in `f94dabb`; S1P-A22, S1P-A23). No name is renamed or removed. They are described below.
- **Ruled at W2′'s entry (#443, items 1–4; S1′, 2026-11-24), additive: the shared stage-entry path in `tachi_parts`** (S1P-A40). T151 wrote 27 names in `ee1e3e3`, and R3b-1 added the argument checks, `entry_arguments` and `plan_arguments`, in `db8c7c3` (S1P-PM7). Two more names, `directory_argument` and `plan_id_argument`, and an `option` keyword on `entry_arguments` and `run_entry`, follow for the `--run-dir` entries (S1P-A42). `STAGED_OUTPUTS` follows for PR 2's batch stages (S1P-A57), and `tachi_parsers.attack_tree_source` for the tree files (S1P-A48). The walk and the undeclared check, which EC-2 left as three copies, are now `walk_out` and `undeclared_paths`. No name is renamed or removed, and each entry keeps its own names (the section below).
- **Ruled at T090 (S1′, 2026-11-25; S1P-A38 item 5) and recorded at T162, additive:** `tachi-stage.py`'s `watch`, `WATCH_SECONDS` and `WATCH_POLL_SECONDS`, which T156 wrote in `95c6a04` (S1P-A71, the section below). At T162 too, `tachi_parsers.attack_tree_source`, which T159 wrote in `1e2c28d`, gains a seventh problem word, `empty-block`, checked last, and its readings are ruled (S1P-A73 to S1P-A75, its section). No caller exists yet, and each one maps every problem to its own refusal. No name is renamed or removed.
- **Ruled at W2′'s batch (S1′, 2026-11-25):**
  - additive: `trusted_plan(..., unpinned=(), banner=None, pinned_by=None)`, three keywords added last, so that `assemble-report.py`'s `_guard` becomes one call (S1P-A90, the section below); and `chain-outcome:earlier-file-moved` in `HANDOFF_WARNING_CODES_BY_CHECK["attack-chains"]`, after `chain-outcome:rewritten` (S1P-A91; `part-files.md`, R3). R3b writes both in its `tachi_parts` slice;
  - one removal, as `sarif-result.md` ruled at W1: `sarif_common.PREFIX_TO_RULE`, which this file never listed, goes with its last user (S1P-A84).
- **Recorded at W3′ (lane P′, T120; 2026-12-04), additive:** `tachi_parsers.read_chain_outcome` and `tachi_parsers.chain_outcome_text`, the readers' two helpers over `parse_chain_outcome` (the section after `parse_chain_outcome`'s). No name is renamed or removed.
- **Amended for Feature 488 PR 1 (2026-12-22, T004).** The source of record is `specs/488-scoring-delta-rules/contracts/pr1-scoring.md` ("pr1" below), which governs where this file and pr1 disagree on PR 1's rules. Each change is marked "Feature 488 PR 1" where it applies:
  - additive: `route_scorer_units(..., rescore=...)`; `BaselineRow.persisted_flags` and `.raised_by`; `VectorCheck.also`; the field `reachability.raised_by`; `"architecture.md"` in `BASELINE_FILE_NAMES`; and nine count keys on the `risk-score` stage only;
  - changed: the scorer's flag vocabulary gains eleven strings and retires two; `VectorCheck.step` takes the new table's values; `score_bounds` becomes legacy and read-only; `reachability.trust_level` holds the effective level; and a peer is copied only within its own scoring category.
  - removed, by the architect's W0 rulings (2026-12-22): `cvss_chain`'s `score_bounds` keyword and `CvssChain.score_bounds`. No fresh score can be bounded, and the old rule's value comes from `asset_outcome` over a clamped base.
  - The new functions and types are specified in pr1 §0 to §8, with their signatures, and aren't restated here. The W0 rulings at the head of pr1 settle the four interfaces that this amendment first listed as open.
- **Amended for Feature 488 PR 2 (2026-12-23, T046). Accepted.** The source of record is `specs/488-scoring-delta-rules/contracts/pr2-detection.md` ("pr2" below), which governs where this file and pr2 disagree on PR 2's rules. Each change is marked "Feature 488 PR 2" where it applies:
  - additive: the optional key `advisories` in `KEY_SETS["check-handoff"]` and `KEY_SETS["stage-record"]`, with `ADVISORY_CODES`; six count keys, last, in `THREAT_MODEL_COUNTS`; four warning codes, last, in `HANDOFF_WARNING_CODES_BY_CHECK["provenance"]`; `ThreatsMdSection.filled`, last, with a default; `tachi_parsers.component_layers`; the pass's watch, `watch_reassess` and `WATCH_SECONDS_REASSESS`; and pr2 §11's schemas, key sets and functions;
  - changed: `INVENTORY_SCHEMA` and `SECTIONS_SCHEMA` go to `/2`, and only `/2` loads; the item keys and reference forms of the `threats-md` stage (pr2 §4); and `parse_finding_layers`' source (its section below);
  - no function is renamed or removed, and no existing signature changes. The new module, `scripts/tachi_maestro_rules.py`, has its signatures in pr2 §3.

**Shared conventions.**
- Every module has `from __future__ import annotations` and runs on Python 3.9 (S-11). Annotations use `typing` forms, so nothing here needs 3.10.
- Every finding ID passed in or returned is canonical (`tachi_parts`, ADR-050 D3), and passes the allow-list before any other use. Sequences of IDs are in S-2 order unless stated otherwise.
- No float enters stored-value arithmetic: scores are `Decimal` (D5). No function reads the clock, so dates are parameters.
- Content problems never raise. They come back as flags (`kind:field:cause`, D9), issues or reasons. Each exception to this is listed with its function.

## `scripts/tachi_scoring_rules.py` (lane R1b, W2)

It imports only the standard library, `tachi_scoring`, `tachi_parsers` and `tachi_parts`. It never imports `sarif_common`, an entry script or `yaml`, and it reads only the paths its callers pass (D5).

```python
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date
from decimal import Decimal
from pathlib import Path
from typing import Callable, Mapping, Optional, Sequence, Tuple

BASELINE_FILE_NAMES: Tuple[str, ...] = (
    "threats.md", "risk-scores.md", "risk-scores.sarif",
    "compensating-controls.md", "compensating-controls.sarif",
    "architecture.md",   # Feature 488 PR 1 (pr1 §5), added last
)
```

### R-6: the baseline resolver (T042, first)

```python
@dataclass(frozen=True)
class PathCheck:
    path: Optional[Path]    # set when every check passes
    reason: Optional[str]   # set when path is None

def check_run_file(candidate: Optional[str], *, cwd: Path, expected_name: str) -> PathCheck: ...

@dataclass(frozen=True)
class BaselineResolution:
    run_dir: Optional[Path]
    origin: Optional[str]       # "flag" | "baseline.source"
    files: Mapping[str, Path]   # each BASELINE_FILE_NAMES entry in run_dir that passes check_run_file
    reason: Optional[str]       # why run_dir is None; the stage record carries it
    file_reasons: Mapping[str, str] = field(default_factory=dict)  # T042: each BASELINE_FILE_NAMES entry not in files -> why check_run_file failed it; {} when run_dir is None

def resolve_baseline(*, flag: Optional[str], baseline_source: Optional[str], cwd: Path) -> BaselineResolution: ...
```

- **`check_run_file`** applies D9's checks (NFR-10, KB 24). The candidate must name a regular file called `expected_name`, no component may be a symlink, and it must lie under `cwd` by `os.path.samefile` identity.
  - Its reasons are `absent`, `free-text`, `wrong-name`, `missing`, `symlink`, `not-regular-file` and `outside-working-directory`.
  - The controls planner also calls it on `risk-scores.md`'s `source_file`, with `expected_name="threats.md"` (D8, D9).
- **`resolve_baseline`.** `flag`, the command's `--baseline`, comes first, and a file path counts as its directory. Otherwise `baseline_source` applies: the input `threats.md`'s `baseline.source`, as `parse_baseline_frontmatter` reads it, which must pass `check_run_file(..., expected_name="threats.md")`. Free text, an unresolvable path or a failed check gives `run_dir=None` with the reason, and the stage scores fresh.

### R-26: the tolerant reader (T042, first)

```python
@dataclass(frozen=True)
class InputIssue:
    finding_id: Optional[str]   # None for a file-level issue
    field: str
    cause: str
    detail: str

@dataclass(frozen=True)
class BaselineRow:
    finding_id: str
    form: str                                        # "renderer" | "legacy"
    cvss_vector: Optional[str]
    vector_source: Optional[str]                     # "md" | "sarif"
    score_bounds: Optional[Tuple[Decimal, Decimal]]  # renderer form only; legacy and read-only from Feature 488 PR 1
    subscores: Optional[Mapping[str, int]]           # by the eight bare sub-score names; renderer form only
    zone: Optional[str]
    trust_level: Optional[str]
    auth_barriers: Optional[int]
    network_boundaries: Optional[int]
    tags_used: Optional[Tuple[str, ...]]             # whenever §6 records them (P0-2); None means no tags were recorded
    scored_on: Optional[date]                        # whenever §6 records them (P0-2)
    stored: Mapping[str, Optional[Decimal]]          # cvss_base, exploitability, scalability, reachability, composite
    band: Optional[str]
    owner: Optional[str]
    sla: Optional[str]                               # as written, such as "24h" or "7d"
    disposition: Optional[str]
    review_date: Optional[date]
    narrative: Mapping[str, str]                     # renderer form: field path -> decoded slotted text
    legacy_prose: Mapping[str, str]                  # legacy form: field path -> prose, evidence-class
    flags: Tuple[str, ...]                           # raised while reading, such as input:cvss_vector:sources-disagree
    component: Optional[str] = None                  # W2: the row's component, for S-12(b)'s supply (D9)
    threat: Optional[str] = None                     # W2: the row's threat text, for S-12(b)'s supply
    risk_level: Optional[str] = None                 # W2: the row's original risk level, for S-12(b)'s supply
    persisted_flags: Tuple[str, ...] = ()            # Feature 488 PR 1 (pr1 §8): the two persistent flags of the baseline's Score Flags
    raised_by: Optional[str] = None                  # Feature 488 PR 1 (pr1 §4, §8): the stored reachability.raised_by

@dataclass(frozen=True)
class BaselineScores:
    readable: bool
    reason: Optional[str]                     # "missing" | "not-utf8" | "too-large" | "no-rows"
    form: Optional[str]                       # "renderer" | "legacy"
    rows: Mapping[str, BaselineRow]           # the open rows
    resolved_rows: Mapping[str, BaselineRow]  # the §2a rows (R-30)
    ids_in_any_row: frozenset                 # for ruling B's reused-id test
    frontmatter_date: Optional[date]          # D9's review-date fallback
    issues: Tuple[InputIssue, ...]            # unreadable rows go to Input Issues and are scored fresh

def read_baseline_scores(md_path: Optional[Path], *, sarif_path: Optional[Path] = None) -> BaselineScores: ...
```

- **Reading.** It reads `md_path` as strict UTF-8, at most 16 MiB (D3, step 2). It accepts every form D9 lists, including the renderer's `### Scoring Inputs` in the shared format below. An ID cell that isn't one allow-listed ID yields no row.
- **Unreadable files.** A file that is missing, isn't UTF-8, is too large or yields no row comes back with `readable=False`, and counts as missing (S-12(d)).
- **Vectors.** A legacy vector comes from the markdown, or else from `sarif_path`'s `cvss-vector`, keyed by `findingId/v1`. When both exist and differ, the markdown's is used, flagged `input:cvss_vector:sources-disagree`.
- **Prose.** Narrative text is decoded with `tachi_parsers.decode_references` and returned unvalidated, because the renderer re-validates it and re-resolves its slots (D3). Legacy prose comes back as evidence-class text, and nothing reads a number from it.
- **Identity values (ruled at W2, for S-12(b)).** `component`, `threat` and `risk_level` are what the row records, decoded once, or `None`.
  - The component comes from the §3 heading `### ID — component`, or else the §2 Component cell. A `### ID: title` heading names a title, not a component.
  - The threat comes from §3's `**Threat**:` line, or else the §2 Threat cell, which the renderer shortens.
  - The risk level comes from §3's `**Original Risk Level**:` value.
  - The renderer uses them only for a carried finding whose input form lacks the value (D9).
- **Governance cells, by value class (ruled at W2, from R1b's check; D9's "verbatim").**
  - **The owner is free text** (`risk_owner`). It is read as the cell holds it, decoded once with edge whitespace stripped, and its `**` is kept. So `**Platform** team` carries byte for byte. The renderer escapes on write by D3's table-cell rule, which leaves `*` alone. A cell is no owner only when it is a placeholder once its `**` is set aside: empty, a dash or `n/a`. Today's `_text_value` drops the `**`, so the owner needs its own reader (R1b's fix).
  - **The SLA and the disposition** keep today's reading, without `**`. The disposition is an enum and the SLA a duration, and the override test compares each with the band's default, so the emphasis is formatting, not value. A bolded legacy `**Accept**` or `**7d**` then reads as the value the test compares.
  - **The band and the review date** are parsed as before.
  - These rules hold for §2, §2a and §4 in every form.
- **`persisted_flags` (Feature 488 PR 1, 2026-12-22; pr1 §8).** It is read from §6's Score Flags table, and holds only `unchecked:cvss_base:borrowed-primary=<ID>`, with a valid ID other than the row's own, one for a row, and `unchecked:reachability:rule-not-applied`. Every other flag is dropped, the retired ones included, because each is recomputed. It is separate from `flags`, which holds what this read raised.

### S-13: the one tag source (T042)

```python
Matcher = Callable[[str, Sequence[str]], Optional[str]]

def recompute_tags(architecture_text: str, open_rows: Sequence[Mapping[str, str]], matcher: Matcher) -> Mapping[str, Tuple[str, ...]]: ...

@dataclass(frozen=True)
class TagSource:
    source: str                          # "block" | "recomputed" | "block-unverified" | "none"
    tags: Mapping[str, Tuple[str, ...]]  # one entry per open ID, () when none
    warning: Optional[str]
    cause: Optional[str]

def select_tag_source(*, open_ids: Sequence[str], block: Mapping[str, Sequence[str]], recomputed: Optional[Mapping[str, Sequence[str]]]) -> TagSource: ...
```

- **`recompute_tags`** is the populator's join, run over the reference set's open rows (D2).
  - It calls `tachi_parsers.parse_component_asset_map(architecture_text)`, then `matcher(row["component"], keys)` for each row. It takes the matched component's tags as the map holds them, or `()` when nothing matches.
  - `matcher` is the populator's `match_component`, unchanged. The caller loads `populate-affected-assets.py` by path, as `generate-risk-scores-sarif.py:476-487` loads its extractor. So this module stays over `tachi_scoring` and `tachi_parsers` (D5).
- **`select_tag_source`** decides once per run, never per finding.
  - `block` is the input `threats.md`'s `## Affected Assets` block, as `sarif_common.parse_affected_assets` reads it (`{}` when absent).
  - `recomputed` is `None` when the run has no architecture file.

  The outcomes:
  - the block equals the recomputation on every open ID: `block`;
  - the block is absent, differs, or misses an open ID: `recomputed`, with a warning;
  - no architecture file: `block-unverified`, and the block is used as it is. It always carries a warning, cause `no-architecture-file`, which the renderer records as `tag-source:no-architecture-file`. The warning says the block's tags were applied unverified, and names any tag outside the closed set that was dropped (ruled at W2, ADR-050 D2). Today's code warns only for a dropped tag, so `select_tag_source` and its test change (R1b);
  - neither source: `none`. No finding is elevated, and the run warns, records the cause and continues.

  So every outcome except `block` warns under `tag-source:<cause>`, and the renderer's existing `run.warn("tag-source:%s" % cause, ...)` needs no change.

### R-25 and the CVSS chain (T043)

```python
@dataclass(frozen=True)
class CvssChain:
    base: Decimal                                    # base(v), FIRST's equations (tachi_scoring)
    assessed: Decimal                                # equals base (Feature 488 PR 1: score_bounds is gone, and with it the clamp)
    forced: bool                                     # a tag forces a bit (asset-modifiers.md:13-22)
    elevated_vector: Optional[str]                   # elevate(v), when forced
    elevated_base: Optional[Decimal]                 # base(elevate(v)), when forced
    cvss_base: Decimal                               # the final score
    clamp_cause: Optional[str]                       # "ceiling" or None (Feature 488 PR 1: "bound" is gone)

def asset_outcome(assessed: Decimal, vector: str, tags: Sequence[str]) -> Decimal: ...
def cvss_chain(vector: str, *, tags: Sequence[str]) -> CvssChain: ...   # Feature 488 PR 1: score_bounds removed
```

- **`asset_outcome`** is R-25's t(a): `max(a, min(base(elevate(v)), 9.2))` when a tag forces a bit, otherwise `a`.
- **`cvss_chain`** is D10's fresh-scoring chain.
  - The caller passes `score_bounds` in two cases only: for a NEW finding in a baseline-aware run, where `tachi_scoring` gives the finding's own category ±1.0, and for a carried renderer-form row, which passes its stored bounds.
    - **"Baseline-aware" (ruled at the P0 checkpoint, 2026-11-23, P0-9)** means that a usable baseline `risk-scores.md` was read: `read_baseline_scores` returned `readable=True` for the file R-6 resolved, which is when the renderer holds a baseline. Only then is a NEW finding bounded, S-12(b)'s derived-NEW findings included. A missing or unreadable baseline bounds nothing (ADR-050 D10), and R1t pins this.
  - R1 calls it for every fresh item, and `check_carried_vector` calls it for renderer-form rows.
  - **Amended (Feature 488 PR 1, 2026-12-22; pr1 §1).** The `score_bounds` keyword is removed, so the two cases above, P0-9's included, no longer exist, and no score is bounded. Only `check_carried_vector` works out what an older baseline's rule gave, as `asset_outcome` over the base clamped to the row's stored `score_bounds` (renderer form) or to a `_LEGACY_BOUNDS` entry (legacy form).

### D10: the vector check on a carried finding (T043)

```python
@dataclass(frozen=True)
class VectorCheck:
    cvss_base: Optional[Decimal]   # the value to render: the stored one kept, or the corrected or retagged one
    flag: Optional[str]            # one kind:field:cause, or None when the carried value passes
    step: str                      # Feature 488 PR 1: "1", "missing" or "2" to "6", pr1 §1's step, in both forms
    assessed: Optional[Decimal] = None   # W3 (P0-6): the a whose R-25 outcome is cvss_base, or None when none is known
    also: Tuple[str, ...] = ()     # Feature 488 PR 1: step 4's second flag, retagged:cvss_base:asset-tags, or empty

def check_carried_vector(row: BaselineRow, *, tags: Sequence[str]) -> VectorCheck: ...
```

- **`assessed` (ruled at W3, 2026-11-23, P0-6; PM W3 ruling 1).** It is the assessed score a, before R-25's elevation, whose outcome under `tags` is the returned `cvss_base`. A NEW or UPDATED peer with other tags is scored on it (ADR-050 D9, "Peers").
  - **Renderer form:** `cvss_chain(vector, tags=tags, score_bounds=row.score_bounds).assessed`, whatever the flag.
  - **Legacy form:** the candidate that decided. At step 3, it is the first candidate, in order, whose outcome equals the stored score; at step 3a, the a it used, `base(v)` in its ceiling case; at step 4, the candidate it retagged from; and at step 6, and for a missing stored score, `base(v)`.
  - **`None`** at step 1 (no vector), step 2 and step 5, and at step 3 when only its ceiling clause passed, because no candidate's outcome is the stored score there.
  - The renderer takes a fresh row's a from `cvss_chain(...).assessed`, so every rendered row has one source for it.

- **Renderer form.** It recomputes `cvss_chain` from the stored vector, `score_bounds` and this run's `tags`. A difference is `corrected:cvss_base:vector`, unless recomputing with `row.tags_used` gives the stored value, in which case it is `retagged:cvss_base:asset-tags` (ruling A).
- **Legacy form.** It runs D10's steps 1–6 in order, testing this run's tags first (PM plan review, finding 2). The candidates are `base(v)` and its own-category bound clamp.
  - **Step 3a (ruled at the P0 checkpoint, 2026-11-23, P0-2)** runs after step 3, only when `row.tags_used` is not `None`. If the stored score is R-25's outcome under `row.tags_used` for either candidate, or the recorded tags give step 3's ceiling case, the result is `retagged:cvss_base:asset-tags` at `asset_outcome(a, vector, tags)` for that same candidate, with step `"3a"`. Candidates are tried in order, `base(v)` first, and the ceiling case takes `base(v)` (ADR-050 D10).
- **Amended (Feature 488 PR 1, 2026-12-22; pr1 §1).** pr1 §1's decision table, "The carried CVSS check under the new rule", replaces the two bullets above for both forms. The function's signature stays.
  - A stored score that only the old bounds explain renders as its vector's score, flagged `corrected:cvss_base:bound-removed`. If the tags moved the score too, `also` holds `retagged:cvss_base:asset-tags`.
  - `unchecked:cvss_base:bound-n17c` is never returned.
  - `assessed` is `base(v)`, and `None` at steps 1 and 5. This replaces the `assessed` list above.
  - `_LEGACY_BOUNDS` holds each category's ±1.0 bounds as literals. It is legacy, read-only data, never applied to a fresh row, and `tachi_scoring.bounds()` is removed.
- **Flag names (ratified at W1, from T043).** A flag's `<field>` is the value whose status the flag describes, by its `schemas/risk-scoring.yaml` name, and its `<cause>` is kebab-case. So a missing vector is `unverifiable:cvss_base:no-vector`, like `unchecked:cvss_base:assessed-unrecorded`. The governance flags name `remediation_sla` and `risk_disposition`, beside `severity_band`, `composite_score` and `review_date`, for example `override:remediation_sla:human`.
  - **Two more sources of names (ruled at W2).**
    - A value of the reference set takes its `schemas/finding.yaml` name: `component`, `threat`, `delta_status` and `risk_level`.
    - `trust_level` is ADR-050 D2's name for the payload's `reachability.trust_level`, which the risk-scoring schema doesn't name, and the flag keeps D2's text.
    - The prose fields keep their dotted payload names (`part-files.md`).
- **The scorer's flag vocabulary, closed** (ruled at W1 from T040 and T043; amended for Feature 488 PR 1, 2026-12-22, in the table before R-31's section, which adds eleven strings and retires two). The renderer (T045, T046), the goldens (T041) and the fixture's expected outcomes (T040) use exactly these strings. A finding carries at most one flag per kind and field.
  - **`corrected:<field>:<cause>`.** The cause names the derivation step that produced the field's new value (D9's four words):
    - `cvss_base:vector`;
    - `composite_score:arithmetic`, and `exploitability`, `scalability` or `reachability` with `:arithmetic`;
    - `severity_band:band-mapping`, or `severity_band:rounding` when only rounding moved the band;
    - `remediation_sla`, `risk_disposition` or `review_date` with `:follows-band`;
    - `trust_level:trust-label`, verbatim from ADR-050 D2 (added at W2). The renderer replaces an agent's trust level that contradicts an unambiguous §2 label with the label's level. The cause names the value's source, the label, as D2 words it, and §6's Score Flags row shows the agent's level as Stored and the label's as Rendered.
  - **The review date's fallbacks.** When a fallback set the date, `review_date:baseline-date` or `review_date:clock-restarted` replaces `follows-band`, so the field carries one flag.
  - **A rounding-only composite difference** is normalized and counted, never flagged. Only a band it moves is flagged, as `severity_band:rounding`.
  - **Ruling A.** `retagged:<field>:asset-tags` goes on every field that the tags alone moved, the values that follow the band included. None of those fields is also flagged `corrected`.
  - **The rest:**
    - `unverifiable:cvss_base:no-vector`;
    - `unchecked:cvss_base:assessed-unrecorded`, `unchecked:cvss_base:bound-n17c` (retired), `unchecked:reachability:compound-trust-label` (retired) and `unchecked:review_date:scoring-date-unknown`;
    - `divergent:composite_score:primary=<ID>`;
    - `override:remediation_sla:human` and `override:risk_disposition:human`;
    - `reused-id:finding_id:baseline`, verbatim from D7;
    - `input:cvss_vector:sources-disagree` and `input:reachability:out-of-range`;
    - `input:<field>:narrative-fallback` and `input:<field>:truncated`, over the 28 field names (`part-files.md`);
    - `input:cvss_base:missing` and `input:review_date:missing` (added at W2, from R1b's code). The baseline row's form has a place for the value, but the row leaves it empty or unreadable. The score is then rendered from the chain (`check_carried_vector`), and the review date by R-5's rules (`governance_for`). `governance_for` adds `input:review_date:missing` only when no other flag already explains the review date, so the date carries one explanation. A missing owner, SLA or disposition takes its default with no flag (ADR-050 D9);
    - `input:<field>:not-in-form`, with `component`, `threat`, `delta_status` or `risk_level` (added at W2, from T032: `tachi_parsers.FORM_LACKS_FLAG` and `FORM_LACKS_CAUSE`). Section 7's form, or D8's SARIF fallback for `delta_status`, has no place for the value. The flag stays whether or not the baseline supplied the value (R-31, below);
    - `resolved`, alone, with no field or cause.
  - **No open string is left.** A new string needs an amendment here. The controls renderer (W3) uses the same `input:<field>:not-in-form` strings for its reference-set values.
- **The controls renderer's flag vocabulary, closed** (ruled at W3, 2026-11-23, from T056 and T059). The renderer (T035, T053, T059) and the goldens (T034, T056) use exactly these strings, in `integrity-flags` and §7:
  - **The row checks** (ADR-050 D2): `input:control_status:sources-disagree`, `input:control_category:sources-disagree`, `input:component:sources-disagree` and `input:maestro_layer:sources-disagree`. The field is the value's schema name (`schemas/compensating-controls.yaml` for the first two, `schemas/finding.yaml` for the others). The cause is the scorer's for two sources of one value that disagree, where the structured one is used. §2 keeps the agent's cell (the controls `matrix_row`, below);
  - **an evidence `file` that the resolver refuses at render time:** `input:evidence.file:unresolved`, once per finding (`part-files.md`);
  - `input:<field>:narrative-fallback` over the controls narrative fields (`evidence.assessment.<dimension>`), and `input:<field>:truncated` over those and the four evidence-class fields (`part-files.md`);
  - `input:<field>:not-in-form`, with `component`, `threat`, `delta_status` or `risk_level`, as above;
  - `reused-id:finding_id:baseline`, carried from the scored input (ruling B).

  A finding carries each string at most once. `input:component:not-in-form` and `input:component:sources-disagree` can stand together: the first says that the threat model's form had no Component, and the second that the part's cell disagreed with the value used.

  Two outcomes raise no flag:
  - A cleared `carried_forward` claim. An Input Issue line and the stage record's warning `carried-forward-cleared` record it, which is D2's "cleared with the reason recorded".
  - An overwritten computed cell. It is `counts.cell_overwrites` (`part-files.md`).

  A new string needs an amendment here.

#### The scorer's flag vocabulary, amended (Feature 488 PR 1, 2026-12-22)

pr1 §1 is the source of record, and this table repeats it. The strings listed above stay, except the two retired ones. Together they are the closed vocabulary.

| Flag | Fires on | On later runs | Counted on | Stage-record count key |
|---|---|---|---|---|
| `divergent:cvss_base:category-default` | Freshly assessed rows whose CVSS base score before the asset modifier (`chain.base`) is more than 1.0 from the category default (strictly greater) | Not carried | Its own summary line; never `run.warn` | `category_default` |
| `corrected:cvss_base:bound-removed` | A carried row whose stored CVSS equals the bounded value of its vector and not the base (pr1 §1's decision table) | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-rule` | A pre-marker carried row whose reachability moves under S-5 or FR-7, or because its component is in another zone in this run | Once | Corrections | `rule_changes` |
| `corrected:reachability:trust-or-flows-differ` | A marker-era carried row whose reachability moves when it is recomputed under S-1's narrowing | On the run whose change caused it | Corrections | `recomputed_after_change` |
| `corrected:composite_score:rule-change`, `corrected:severity_band:rule-change` | Derived values that moved only because of a rule-change cause above | With the cause | Corrections | `rule_changes` |
| `corrected:composite_score:trust-or-flows-differ`, `corrected:severity_band:trust-or-flows-differ` | Derived values that moved because of the architecture-difference cause above | With the cause | Corrections | `recomputed_after_change` |
| `unchecked:reachability:rule-not-applied` | A carried row with no stored counts (pre-v4.48.5) | Every run | One line | `rule_not_applied` |
| `unchecked:cvss_base:borrowed-primary=<ID>` | A carried cross-category peer identified as borrowed (S-8) | Every run (read back) | Its own line | `borrowed` |
| `override:cvss_base:rescored` | A row listed in `--rescore` whose values the scorer re-assessed (pr1 §10). Stored and Rendered hold the old and new CVSS | Once, on the run that re-scored it | Its own summary line, `Re-scored on request: <n> (<IDs>)` | `rescored` |

**Retired.** Neither string is written again. A baseline that carries one is read without error, and the flag is dropped.

| Retired flag | What replaces it |
|---|---|
| `unchecked:reachability:compound-trust-label` | `unchecked:reachability:rule-not-applied`. Only findings carried from before v4.48.5 had the old flag, and they have no stored barrier counts, so they keep their reachability and their label isn't resolved. `--rescore` scores one under the new rule, with its label shown (pr1 §6, §10) |
| `unchecked:cvss_base:bound-n17c` | `corrected:cvss_base:bound-removed`, and `unchecked:cvss_base:borrowed-primary=<ID>` where the copy is identified |

- **Precedence, one flag per kind and field.** An error beats a rule change, which beats an architecture difference. `borrowed-primary=<ID>` beats `assessed-unrecorded`. `rule-not-applied` suppresses `input:reachability:out-of-range` on the same row, so the renderer never raises that string now. It stays in the list for files from v4.48.5 to v4.48.7.
- **Derived values.** `corrected:<field>:arithmetic` and `corrected:severity_band:band-mapping` stay for error causes. When the only upstream cause is a rule change, the composite and the band take `rule-change`, and when it is an architecture difference, `trust-or-flows-differ`. When the tags moved the value too, it still takes that one flag (pr1 §1, `derived_cause`). `remediation_sla`, `risk_disposition` and `review_date` keep `follows-band`.
- **Ruling A has one exception.** `cvss_base` carries both `corrected` and `retagged` when the bound's removal and a tag change both moved it (pr1 §1, step 4, `VectorCheck.also`). The kinds differ, so the one-flag rule holds.
- **`trust_level:trust-label`** now fires on the resolver's reading. Its level wins under the rules `canonical`, `keywords`, `qualifier` and `least-trusted`. Under `no-match`, a scorer's Untrusted stands and anything else becomes Semi-Trusted. It isn't raised when the scorer already stated the effective level (pr1 §3).
- **`divergent` has two meanings, told apart by field.** On `cvss_base`, the score is far from its category's default. On `composite_score`, a same-category peer differs from its primary.
- **Grammar.** `kind:field:cause`, split at the last `:`. No cause holds a `:`. No kind is new, so the list of kinds doesn't change.

### R-31: routing, peers, dates and governance (T043, T044)

```python
@dataclass(frozen=True)
class ScorerRouting:
    to_agent: Tuple[str, ...]         # every open finding that is neither carried nor copied, those in `rescore` included (Feature 488 PR 1)
    carried: Tuple[str, ...]          # UNCHANGED findings with a usable row that aren't in `rescore`, peers included
    copy_primary: Mapping[str, str]   # a non-carried peer -> its primary: same category, and the primary is in to_agent (Feature 488 PR 1)
    carried_peers: Mapping[str, str]  # each carried peer in its primary's category -> its primary (Feature 488 PR 1), for the divergence check
    status: Mapping[str, str] = field(default_factory=dict)  # W2: each open ID -> the status it was routed under

def route_scorer_units(open_rows: Sequence[Mapping[str, str]], *, groups: Sequence[Mapping[str, object]], baseline: Optional[BaselineScores],
                       lacking: Optional[Mapping[str, Sequence[str]]] = None, rescore: frozenset = frozenset()) -> ScorerRouting: ...

def peer_divergence(*, peer_composite: Decimal, primary_id: str, primary_composite: Decimal) -> Optional[str]: ...

@dataclass(frozen=True)
class ScoringDate:
    value: Optional[date]
    flag: Optional[str]

def original_scoring_date(row: BaselineRow, *, baseline_date: Optional[date]) -> ScoringDate: ...

def classify_band_change(*, stored_band: Optional[str], rendered_band: str, band_with_baseline_tags: Optional[str]) -> str: ...

@dataclass(frozen=True)
class Governance:
    owner: str
    sla: str
    disposition: str
    review_date: date
    scored_on: date
    flags: Tuple[str, ...]

def governance_for(status: str, *, rendered_band: str, run_date: date, row: Optional[BaselineRow], band_change: str, baseline_date: Optional[date]) -> Governance: ...
```

- **`route_scorer_units`** is the one partition. Both the planner (T044) and the renderer (T028, T045) call it, so they always agree (D2).
  - `open_rows` are the reference-set wrapper's open rows, with at least `id`, `component` and `delta_status`. Unless `lacking` names `delta_status` for it (below), a row with no usable `delta_status` counts as NEW, as today. That covers an absent value and a value that isn't NEW, UPDATED or UNCHANGED, and the default `lacking=None` changes no caller.
  - `groups` is `parse_correlation_groups(...)["groups"]`, filtered to the open IDs.
  - A usable row is an entry of `baseline.rows`. A NEW finding whose ID is in `baseline.ids_in_any_row` goes to the agent, never to `carried` (ruling B).
  - **S-12(b)'s derivation (ruled at W2; ADR-050 D9).** `lacking` is the reference set's `lacking` map, canonical ID to the names of the values its form lacks. For D8's SARIF fallback it is `{id: ["delta_status"]}` for every member. When `lacking` names `delta_status` for an ID, its status is UNCHANGED if `baseline.rows` holds the ID, so it is carried, and NEW otherwise, so it goes to the agent under ruling B as any NEW finding does. A status is derived here and nowhere else.
  - **`status`** maps every open ID to the status it was routed under, the Section 7 value or the derived one. The renderer takes each row's status from it, for governance, ruling B's test and the bounds of a NEW finding. So the planner (T044) and the renderer (T045) can't disagree. Both pass the same `lacking`: the planner gets it from the reference set it read, or builds the SARIF fallback's.
  - **`rescore` and the category test (Feature 488 PR 1, 2026-12-22; pr1 §7, §10).** `rescore` is a keyword, last, with a default that changes no caller.
    - An ID in `rescore` that is carried goes to `to_agent`, and its `status` entry stays `UNCHANGED`. The planner records the sorted IDs in `params.rescore`, and the renderer passes them back, so the two agree.
    - A non-carried peer goes to `copy_primary` only when `PREFIX_CATEGORY[prefix(peer)] == PREFIX_CATEGORY[prefix(primary)]` and the primary is in `to_agent` in this routing. Any other non-carried peer goes to `to_agent`. `PREFIX_CATEGORY` is `tachi_scoring`'s. TE and AG are one category (`agentic`), and so are OI, MI and LLM (`llm`).
  - **The renderer's supply (T045).** For each carried ID, each of `component`, `threat` and `risk_level` that `lacking` names takes the `BaselineRow`'s value, when the row records one. It happens before S-13's tag join, so the join, the zone lookup and §1's type lookup use the supplied component. A fresh ID is never supplied. Each lacking value keeps `input:<field>:not-in-form`, supplied or not, and the stage record's `value-not-in-form` warning lists the IDs.
    - **The placeholders (recorded at W4, 2026-11-24, for PM W4 ruling R-E's ninth class).** A component or threat that is still empty after the supply is written as a fixed placeholder: `Unspecified` for the component, and `No threat description.`, with its period, for the threat.
      - **Where.** Both renderers write the same two strings. The scorer writes them in `_identity`. The controls renderer writes them after asking the threat model's Section 7 row and then its scored input, which is the `risk-scores.md` row, or under D8's fallback the member's own result. The planner's controls unit row looks up a row with no component under `Unspecified` too, as the scorer writes it, so its §1 layer lookup matches the renderer's.
      - **The flag.** Where Section 7's form lacks the value, the finding carries `input:<field>:not-in-form` (above), so a placeholder from a drift form is flagged, and the `value-not-in-form` warning lists the finding. Every fresh finding of a list-form Section 7 with no baseline is one. A Section 7 table that has the column but leaves the cell empty gets the same placeholder with no flag: its form has a place for the value, and the closed vocabulary has no string for an empty cell. No shipped `threats.md` has such a cell (checked at W4).
      - **What follows from them:** the §2 Threat and Component cells, §3's `**Threat**:` line, `message.text` and the controls files' threat text, and the primary location's `name`. A placeholder is looked up like any component name, so where no Section 1 or Section 2 row lists it, its `kind` and `fullyQualifiedName` follow `sarif-result.md`'s rules for such a component: `process`, and the zone fallbacks.
- **`peer_divergence`** gives `divergent:composite_score:primary=<ID>` when the two composites differ, and otherwise `None`.
  - **Its callers (ruled at W3, 2026-11-23, PM W3 ruling 1).** The renderer calls it for every peer: each of `carried_peers` (R-4), and each of `copy_primary` once the peer is scored with its own tags. So a peer whose tags move its composite is flagged on the run that scores it, and a peer with equal tags has its primary's composite and no flag (ADR-050 D9, "Peers").
  - **Amended (Feature 488 PR 1, 2026-12-22; pr1 §7).** It runs over `carried_peers`, which the router now limits to same-category pairs, and over `copy_primary`.
- **`original_scoring_date`** returns the stored scored-on date (whenever §6 records one, P0-2), or the stored review date minus the stored SLA (legacy). If neither exists, D9's fallbacks apply in order:
  1. the baseline file's frontmatter date, flagged `corrected:review_date:baseline-date`;
  2. `None`, flagged `unchecked:review_date:scoring-date-unknown`, which tells `governance_for` to keep the stored review date.

  The last fallback, the run date plus the SLA (`corrected:review_date:clock-restarted`), is applied by `governance_for`.
- **`classify_band_change`** returns `none`, `corrected`, `retagged-up` or `retagged-down`. `band_with_baseline_tags` is the band recomputed with the baseline's recorded tags, or with no tags for a row that records none (ruling A's legacy case). A legacy-carried row records them, so its recorded tags are used (P0-2). When it equals the stored band and the rendered band differs, the change is a retag, up or down by band order.
- **`governance_for`** applies D9's governance for `status`, which is NEW, UPDATED or UNCHANGED:
  - overrides are kept and flagged `override:<field>:human`;
  - the owner is always carried and never flagged;
  - the review date follows R-5 and ruling A;
  - a fresh finding gets `Unassigned` and the run date.

  SLA days use `tachi_scoring`'s date arithmetic.

## `scripts/tachi_parsers.py`: lane P's new functions (W2)

`tachi_parsers` may import `tachi_parts` for its identifier patterns, and `tachi_parts` never imports `tachi_parsers` (C1). The module's existing functions keep their signatures:
- T057 widens `parse_compensating_controls_md` to read K8's corrected format and the pre-fix one. Its parameters don't change, and its rows only gain keys.
- T032 widens the reference-set wrapper's accepted forms without changing its signature. The wrapper is lane R0c's, written in W1 (T018), and G1 records its name and return shape.

**Settled by T018 (ruled at W1, 2026-11-22, T023):**

```python
def parse_reference_set(content: str, source: str = "threats.md") -> dict: ...  # {"open", "resolved", "duplicates", "form", "lacking", "flags"}
def parse_markdown_table(content: str, section_header: str = None, start_line: int = None, skipped: list = None,
                         row_lines: list = None, keep_bold: bool = False) -> list: ...
```

- **Updated at W2 (2026-11-23), from lane P's code.** Each addition below is additive, with a default that leaves every caller unchanged.
  - `parse_reference_set` returns three more keys from T032: `form`, `lacking` and `flags` (S-12(b), R-31 below).
  - `parse_markdown_table` takes two more keywords:
    - `row_lines` receives the 1-based line of each *returned* row, in step with the rows, so a caller can name a row's line in a message, as the Section 4a reader does;
    - `keep_bold=True` keeps the `**` markers in data cells, and header cells always lose them. The persisted-inputs readers ask for it, because a persisted value is stored exactly as written (the persisted-inputs format, below).

- **`parse_reference_set`** returns `open` (Section 7, as `parse_threats_findings` builds each row) and `resolved` (Section 4c), each in S-2 order. Every ID passes the allow-list, and `id` keeps the file's spelling. It raises `ReferenceSetError`, a `ValueError`, so the stage stops before dispatch (S-12(c)).
- **A repeated canonical ID is read, never refused.** The first row wins, and an open row beats a resolved one. `duplicates` lists the repeated IDs in S-2 order.
  - **Why read it.** One ID is one finding (D-4). The shipped `maestro-reference` example lists one twice, so this is one of the forms tachi's own samples show, which S-12 reads.
  - **The warning.** `plan` prints it on stderr and still exits 0, because its exit codes are 0, 1 and 2. Each renderer lists the IDs under Input Issues (scorer §6, controls §7) and as the stage record's warning `duplicate-finding-id`, and exits 5.
  - **The oracle (NFR-1).** A diff explained by the dedup belongs to the class "duplicate reference-set ID, first row wins", naming the ID: an old output's second row for the ID, or a value or text that follows the first row. The class applies only when the run's warning names the same ID. Otherwise the diff is unattributed.
- **`skipped`** is additive, with a default that leaves every caller unchanged. It receives the 1-based line of each row dropped as malformed, so the reference set can refuse to lose a row.
  - T033's decoder runs on each cell after the split on raw `|`, so decoding never changes a row's cell count.
- **`tachi_parsers` imports `tachi_parts` at module level** from the commit that wires `tachi_parts` into the install manifest (T022), in lock-step (H7).
  - R0c, the file's W1 writer, supplies the edit. If T022 has already landed, lane P makes it W2's first change to the file.
  - A function-level import hides the dependency from F-373's S-13 import gate and from `_import_closure`, and it would fail mid-run instead of at load.

```python
from typing import Iterable, Optional

def decode_references(text: str) -> str: ...
def parse_correlation_groups(content: str, member_ids: Optional[Iterable[str]] = None) -> dict: ...
def parse_sarif_member_set(sarif_text: str, *, with_scores: bool = False, with_details: bool = False) -> dict: ...
def parse_controls_assessment_inputs(content: str) -> dict: ...
def match_heading(pattern: str, text: str, *, outside_fences: bool = False) -> Optional[int]: ...  # existing; W3 adds the keyword
```

- **`decode_references` (T033)** is D3's one closed decoder.
  - It decodes exactly `&amp;`, `&lt;`, `&gt;`, `&#124;`, `&#96;`, `&#123;`, `&#10;`, `&#35;` and `&#126;` (the ninth, added at the P0 checkpoint, P0-1), in a single left-to-right pass, and leaves anything else as written. Replaced text is never re-scanned, so `&amp;lt;` decodes to `&lt;`.
  - `parse_markdown_table` applies it to each cell after splitting the row on raw `|`, and so does every other reader of rendered text. GFM's `\|` isn't decoded.
- **`parse_correlation_groups` (T048, D8)** returns `{"groups": [{"group_id", "primary", "members"}], "errors": [{"line", "row", "reason"}], "repeated": [{"id", "claimed_by", "also_in", "falls_away", "reason"}]}`. `repeated` was added at W4 (below).
  - Groups come in Section 4a's order. `members` are canonical, in listed order, with the primary first, and filtered to `member_ids` when that is given.
  - A group left with fewer than two members is omitted, and an ID listed in two groups stays in the first.
  - **Which group claims an ID (ruled at W1, from T015).** The first group that lists an ID claims it, even if that group then falls away, which is D8's literal reading. So a later group never takes the ID over, and an ID claimed by a group that falls away stays uncorrelated.
  - **This function is the one authority for D8's four rules**: order, the claim, the primary and the two-member minimum. The scorer's routing and peer inheritance and both renderers' SARIF correlation use its result.
    - `sarif_common.correlation_assignments` receives `(group["group_id"], group["members"])` for each of its groups, and only assigns roles.
    - Any rule it re-applies must give the same result on the same input, and one test runs the same edge cases through both: a member in two groups, and a first group that falls away.
  - A row whose group ID fails `tachi_parts`' group pattern, or whose members fail its finding pattern, goes to `errors`.
  - A missing or empty Section 4a gives `{"groups": [], "errors": [], "repeated": []}`.
  - **A repeated group ID (confirmed from T048).** A later row with an earlier row's group ID is a malformed row: it goes to `errors` (Input Issues), the first row wins, and the repeat claims none of its members. That keeps one primary per group, which the emitter's self-check needs.
  - **`repeated`: a finding that two groups list is reported, never silent (ruled at W4, 2026-11-24, from PM W4 ruling R-F; T146's lane wrote it in `57892ff`, with the one change below).** The claim rule and every group are unchanged. The key is always present, last, and `[]` when no ID repeats. That is additive under the freeze: a caller that reads `groups` or `errors` is unchanged.
    - **One entry per canonical ID that two or more groups list**, in S-2 order: `{"id", "claimed_by", "also_in", "falls_away", "reason"}`.
      - `claimed_by` is the first group that lists it, which claims it even if that group then falls away. `also_in` lists the other groups that list it, in file order.
      - `falls_away` lists those of `also_in` that emit nothing although two or more of their listed IDs are in `member_ids` (every listed ID when it is `None`). So earlier claims are why they emit nothing, and a group that never had two such IDs isn't named.
      - `reason` is the sentence that the renderers write in Input Issues, as an `errors` entry's `reason` is.
      - **No entry:** a group's own repeat of an ID, which is one listing, and anything in a row that `errors` lists, because a skipped row claims nothing.
    - **An ID outside `member_ids` is an entry too**, because Section 4a lists it twice. **The change from `57892ff`:** its `falls_away` is `[]`, because such an ID never counts toward a group's two, and its `reason` is the first two sentences below and then `It is not one of the run's open findings, so no group holds it.`, in place of the other two.
    - **The sentence**, where a list of groups reads `CG-1`, `CG-1 and CG-2` or `CG-1, CG-2 and CG-3`:
      1. `<id> is listed in <claimed_by and also_in>.`
      2. `<claimed_by> claims it, and <also_in> does not.`, with `do not` for two or more groups.
      3. When `falls_away` isn't empty: `<falls_away> is left with fewer than two findings and emits no correlation.`, with `are left` and `emit` for two or more groups.
      4. When `claimed_by` is not among `groups`: `<claimed_by> emits no correlation either, so <id> is in no group.`

      The sentences are joined by single spaces. For the shipped `maestro-reference`, the one entry reads `AG-7 is listed in CG-1 and CG-2. CG-1 claims it, and CG-2 does not. CG-2 is left with fewer than two findings and emits no correlation.`
    - **The renderers.** After their `errors` lines, both renderers write one Input Issues line per entry, `Section 4a of <file>: <reason>`. `<file>` is the name that the renderer's own Section 4a lines use: `threats.md` in the scorer, and the threat model's file name in the controls renderer. Then, when there is an entry, each records one stage-record warning, `correlation-member-repeated`, whose detail is `Section 4a of <file> lists <N> finding(s) in more than one correlation group, and the first group claims each: <IDs>`. It reads `finding` for one and `findings` for more, and the IDs are in S-2 order under ADR-050 D2's list rule (`PEER_CAP`, then ` and N more`).
      - The warning makes the run exit 5, as `duplicate-finding-id` does, and `counts.parse_errors` counts each line. No flag or count key is added.
      - Under D8's SARIF fallback there is no Section 4a, so there is nothing to report (ADR-050, Known limitations).
      - The planner reads `groups` only, and reports nothing.
- **`parse_sarif_member_set` (T142, D8's fallback)** returns `{"members": [...], "groups": [...], "scores": {...}}`.
  - `members` are canonical IDs in result order, from `findingId/v1`, plus legacy peer references. A legacy reference is an allow-listed ID at the start of a `relatedLocations` entry's `message.text`, followed by `: `, and each one is grouped under its result.
  - `groups` take the shape `parse_correlation_groups` returns. `group_id` comes from the `correlation-group` property, and is `None` where the file names none.
  - `scores` is filled only with `with_scores=True`, for `risk-scores.sarif`: `{id: {"composite": Decimal or None, "band": str or None}}`, read across the property names the shipped files use.
  - **`details` (ruled at the P0 checkpoint, 2026-11-23, P0-3; amended at W3 from FX0's reader)** is present only with `with_details=True`. The default return has no `details` key, so its dict is what it was, and a caller that forgets the flag gets a `KeyError`, never a silent blank. It is `{id: {...}}`, one entry per member that has its own result, in either ID form. The first kept result of an ID wins, and a member that only a legacy peer reference names has no entry, so a caller iterates `members` and looks each one up with `details.get(id, {})`.
    - Each entry holds D8's reading of that result: `component` (the logical location's `name`, else `properties.component`), `threat` (`message.text`), `mitigation` (`message.markdown`), `risk_level` (`properties.risk_level`, else `properties.severity`, else `security-severity`), `layer` (`maestro-layer`) and `kind` (the logical location's `kind` as written, such as `process` or `data-store`).
      - **The logical location** is `locations[0].logicalLocations[0]`, else `locations[0].logicalLocation`, the form that tachi's older scorer and controls SARIF write.
      - **Why both amendments (W3, 2026-11-23, from FX0-3 and R3a).** `generate-threats-sarif.py` writes Section 7's risk level as `severity`, and `agentic-app`'s modern `threats.sarif` carries no other level. `agentic-app`'s and `mobile-banking-app`'s shipped `risk-scores.sarif`, the controls fallback's input, carry only the singular location. Without them, those members' units and rows lost the level or the component.
    - **The kind, read back (confirmed at W3).** A renderer reads `kind` through the closed spellings `external-entity`, `process`, `data` and `data-store`, where the last two both name a Data Store. It writes its own map's kind, so a data store is `data` from either input form. Any other value is `process`, the default for a component with no §1 type. No key holds the kind (ADR-050 D7).
    - A value is the string as written: unstripped, unescaped and unchecked, so the renderer's P0-4 intake sees it. It is `None` when the result holds none, and a blank string or a non-string counts as none.
    - An absent mitigation is `None`. The renderer writes `""` for it as `message.markdown`, which is always written (P0-8).
    - The planner's fallback units (R1b, R3a) and the renderer's fallback reference set (R1) both read it, so neither reads a result a second way. So does the controls renderer (R2, ruled at W3). It reads itself only what an entry lacks: the zone, from the same logical location's `fullyQualifiedName`, and `reused-id`, from `score-flags`. A unit row takes `component`, `threat`, `risk_level` and `mitigation`, and leaves out one that is `None`, as `_unit_row` leaves out what a finding lacks.
    - **The risk label (confirmed at W3).** Every reader of `details` turns `risk_level` into the finding's label the same way, so a planner's unit and the renderer's row agree. A string that `tachi_parsers.parse_score` doesn't read as a finite number is kept as written, such as the band word `High` or `Note`. A score is clamped to 0.0–10.0, rounded with `tachi_scoring.q1` and banded with `tachi_scoring.band`, as the renderer's `_risk_level` and `_grid` do. Its four bands make a score under 1.0 `Low`, never `Note`, while a `Note` word is kept as written (confirmed at W3, FX0-3's decision 1). `None` gives no label: the unit leaves the key out, and the renderer writes `—`. `tachi-stage.py` keeps one local copy for both stages' fallbacks, and a test runs the planner's and the renderer's labels over the shipped samples and the edges `8.95`, `6.95`, `-1`, `10.5`, `NaN` and `High`.
  - **`reference_details` (Feature 488 PR 1, 2026-12-22; pr1 §7), additive.** Present only with `with_details=True`, last. It is `{id: {...}}` with `details`' six keys, one entry per member that only a legacy peer reference names: the component, threat and kind come from the first reference to it, and the other three are `None`. `details` doesn't change.
  - **A group whose `group_id` is `None` (ruled at the P0 checkpoint, P0-3)** still routes its peers (D9), but carries no `correlation-*` property and no ruling-C sentence: the renderer passes only named groups to `sarif_common.correlation_assignments`, and its stage record warns `correlation-group-unnamed`, with the count (ADR-050 D8).
  - Results whose `baselineState` or `baseline-state` property is `absent` are dropped, and no hash is ever read.
  - It raises `ValueError` on JSON that doesn't parse and on an empty extraction, so the stage stops before dispatch (KB 22).
  - **The legacy member form (ruled at W1, from T142).** A result with no `findingId/v1` takes its member ID from `properties.id`. This is a closed legacy form: tachi's own older SARIF writes it, and four shipped samples carry it (Constitution III; S-12's principle).
    - `findingId/v1` wins whenever both are present.
    - The value must pass the finding allow-list, and a result whose value fails it is skipped.
    - Any other form still makes an empty extraction, whose error names the file and the remedy: regenerate the markdown input with its command.
    - **Lane P lands it now, as a T142 follow-up in W2.** The four shipped samples are its read-only test inputs.
- **`parse_controls_assessment_inputs` (T143, AR-T3)** returns `{"inputs": {id: item}, "errors": [...]}`.
  - Each item is the controls payload as `contracts/part-files.md` keys it, without `finding_id`, decoded. Narrative values keep their slot tokens, and evidence-class values come back as written.
  - A pre-1.1 file, which has no `### Assessment Inputs`, gives `{"inputs": {}, "errors": []}`.
  - A row whose field isn't in the controls payload's closed key set goes to `errors`.
  - It finds `### Assessment Inputs` with `match_heading(..., outside_fences=True)` (ruled at W3), so a quoted snippet in §3 can't stand in for it.
- **`match_heading` (existing; `outside_fences` ruled at W3, 2026-11-23, from T087's observation)** returns the 0-based index of the first line that `pattern`, a line-anchored regex, matches, or `None`. The default is today's one search over the whole text, so every existing caller is unchanged. With `outside_fences=True` it tests the lines, split on `\n` only, one at a time, and skips every line of a fenced code block, the fence lines included:
  - a fence opens on a run of at least three backticks or three tildes, after spaces and tabs only. A backtick run with another backtick later on its line opens none;
  - it closes only on a run of the same character at least as long as the opener's, followed by nothing but spaces, tabs or a `\r`;
  - an unclosed fence runs to the end of the text, so no heading after it is found.

  Every reader that a renderer's from-disk checks or the next run rely on passes `True` (ADR-050 D3, "Finding a section"): `parse_controls_assessment_inputs`, and every section lookup in both renderers' `_check_staged`. The extractors keep the default until their follow-up.

## `scripts/tachi_parsers.py`: one W4 addition (ruled at W4, 2026-11-24, from T066's group U-1; T146 writes it)

```python
from typing import Dict

def parse_finding_layers(content: str) -> Dict[str, str]: ...  # canonical finding ID -> MAESTRO layer, from the finding-level steps of ADR-050 D2's chain
```

- **What it returns.** A finding's layer by canonical ID, from the first of two finding-level sources that holds one for it:
  1. **Section 7's MAESTRO Layer cell**, where `parse_reference_set` finds Section 7, under either of its headings, in the table form;
  2. **the finding's own row in a per-finding table**: every table outside code fences whose header's first cell is `ID` and that has a `MAESTRO Layer` column. That is the template's §3 and §4 tables, and any table under them, such as `agentic-app`'s bold-labelled sub-tables in §4.2.

  A value is the cell as `parse_markdown_table` gives it, stripped, unbolded and decoded, then stripped once more, as each caller's own loop did, so whitespace that a reference decodes to at a cell's edge never reaches a caller (confirmed at W4). A blank cell gives nothing, so the next source is asked. An ID that neither source gives has no entry, and the caller's chain goes on to the component's §1 layer, then `Unclassified`, as both renderers' chains already do (`_identity`, `_overlay_reference`).
- **How it reads.**
  - Fences follow `match_heading(outside_fences=True)`'s rule, because both use `_unfenced_lines`, which T146 factored out of `match_heading` with no change to its behavior. So a table quoted inside a fence is ignored.
  - Section 7 is read with one `parse_markdown_table` call, as `parse_reference_set` reads it.
  - **The per-finding tables are read in one pass, by `parse_markdown_table`'s row rules (confirmed at W4, 2026-11-24, from T146's measurement).**
    - A table is a run of lines that start with `|`, after a line that doesn't, with a separator row under its header, which is GFM's table.
    - Each cell is stripped, unbolded and decoded. A short row is skipped, silently, because this reader flags nothing, where `parse_markdown_table` warns on stderr. A long row is read by the header's positions, as the report and infographic extractors read the same rows (NFR-1).
    - **Why not one call per table.** Each `parse_markdown_table` call splits the whole text again, so a file with T tables and N lines costs T × N. A hostile `threats.md` can hold as many tables as it has lines: 30,000 small tables took 74 s by per-table calls and 0.12 s in one pass, and a file near D3's 16 MiB cap would take hours.
    - **The tests that pin it.** The two readings agree on every tracked `threats.md` and on generated documents, the reader makes at most one `parse_markdown_table` call whatever the file holds, and a 30,000-table file reads within a time bound.
  - A row whose first cell isn't an allow-listed finding ID is ignored. Within each source, the first row of a canonical ID, in file order, is that source's answer, blank or not, and a blank answer passes to the next source.
  - A table whose first header cell isn't `ID` is never read: the Phase 1 inventory (`Component`), §6's `Risk by MAESTRO Layer` (`MAESTRO Layer`) and §4b's tables (`Finding ID`), for example.
- **What it doesn't do.** It raises nothing on content, and it flags nothing when the two sources disagree: Section 7 wins (ADR-050 D2). It never reads the component's layer or infers one from other findings. The renderers' P0-4 intake checks every value it returns, as the renderers already check `finding_layer`.
- **Who calls it.** The scorer renderer's `_prepare` and the controls renderer's `_read_reference`, each in place of its own Section 7 loop and keeping its `setdefault`, and the planner's controls unit row (T067b's M3, `layer`). So the unit row's `layer` equals the renderer's structured value, which `_check_cells` compares with the agent's §2 cell.
- **Amended (Feature 488 PR 2, 2026-12-23; pr2 §6). Accepted.** Where Section 1's components table has a MAESTRO Layer column, the function returns each finding's component's layer from there, and the two sources above aren't read. They stay for a `threats.md` without the column. The signature stays, and an ID with no layer still has no entry.
  - `component_layers(content: str) -> Optional[Dict[str, str]]` is the reader of that table: the component's name, casefolded with whitespace collapsed, to its layer cell. A blank cell has no entry, and the first row of a name counts. `None` means that the table, or its column, isn't there.
  - "It never reads the component's layer", above, holds for the second case only. A caller's own Section 1 step goes, because this function covers it.
- **Tests** go in `tests/scripts/test_tachi_parsers.py`, the ratchet file. The shipped examples are read-only inputs for them (S-12(a)).

## `scripts/tachi_parsers.py`: one PR 2 addition (ruled at W2′'s entry, S1′, 2026-11-24; T116's first slice, lane OC)

```python
CHAIN_OUTCOME_LABEL: str = "**Attack chain outcome**: "

def parse_chain_outcome(content: str) -> dict: ...  # the attack-chain outcome record of a threats.md (ADR-050 D13, P-3)
```

- **What it reads.** The record line that `threat-model-records.md`, "The outcome record", defines.
  - A record line starts with `CHAIN_OUTCOME_LABEL`, its trailing space included, at the line's first character. It must lie outside every code fence, by `_unfenced_lines`, the fence rule of `match_heading(outside_fences=True)` and `parse_finding_layers` (S1P-A22).
  - No heading is needed: the heading is where the writer places the line, and the record is the line itself.
  - The text is split on `\n` only, and trailing spaces, tabs and carriage returns are ignored, so a CRLF file reads. Any other trailing whitespace makes the line `malformed`.
- **What it returns.** A new dict, with these seven keys every time, in this order:

  | Key | Value |
  |---|---|
  | `form` | `"written"`, `"zero"` or `"skipped"` when there is exactly one record line and the rest of it is wholly that form. Otherwise `"absent"` (no record line), `"multiple"` (two or more, whatever they say) or `"malformed"` (one, in no form) |
  | `chain_count`, `candidate_count`, `surfaced_count` | N, C and S as ints, under `attack-chains.md`'s frontmatter names. `"zero"` gives `0`, C and `0`. Every other form gives `None` for all three |
  | `reason` | R as written, for `"zero"` and `"skipped"`; otherwise `None` |
  | `text` | OUTCOME as written, without its trailing whitespace, for the three forms; otherwise `None`. Only the grammar's alphabet and digits can reach it, so a reader may print it in a markdown cell or a Typst string. A malformed line's text never leaves the function |
  | `lines` | the 0-based index, in `content.split("\n")`, of each record line outside fences, in order; `[]` when there is none |

- **The six forms, and the grammar each one holds to:**
  - **`written`:** `chains written (N); candidates C; surfaced S`, with N from 1 to 999999 and no leading zero, C of at most six digits and `C >= N`, and S from 1 to 5 and `S <= N`;
  - **`zero`:** `0 chains passed filter (R); candidates C`;
  - **`skipped`:** `skipped (R)`;
  - **`absent`**, **`multiple`** and **`malformed`**, as in the table above.

  R is 1 to 80 characters of `A-Z a-z 0-9 space . , : = -`, and a blank R is `malformed`, because D13 requires a stated reason. A line that breaks `C >= N` or `S <= N` is `malformed` too. The parser holds no list of reasons, so the checks can add reasons without changing it.
- **What it doesn't do.** It raises nothing on content, and it reads no file. It doesn't compare the record with `attack-chains.md`, because that is the check's job (FR-K4.1b).
- **Who calls it.**
  - `check` (T117) maps `absent`, `malformed` and `multiple` to its own `skipped (no outcome recorded)`, `skipped (outcome record malformed)` and `skipped (multiple outcome records)`.
  - `assemble-report.py report` (T109) includes `attack_chains` only for `written`, and otherwise prints `text`.
  - `detect_artifacts` and `prepare_attack_chains` (T120) fall back to the file's presence only on `absent` (D13).
  - **The writers.** `render`'s upsert and `check`'s rewrite (T117) replace the lines that `lines` names, and write `CHAIN_OUTCOME_LABEL` + OUTCOME. They never scan with a second rule.
  - **`read_chain_outcome(target_dir)` and `chain_outcome_text(outcome)`** (T120, S1P-A112): the readers' two helpers, which sit over this parser and are described in the next section. The first reads the directory's `threats.md` through it, and the second turns its result into the words a report prints.
- **Tests** go in `tests/scripts/test_tachi_parsers.py`, the ratchet file. Any later change adds keys, last, and renames none.

### Lane P′'s two helpers over `parse_chain_outcome` (T120, W3′)

```python
def read_chain_outcome(target_dir: Path) -> dict: ...  # parse_chain_outcome of target_dir's threats.md; raises nothing
def chain_outcome_text(outcome: dict) -> Optional[str]: ...  # the line a report prints for an outcome, or None when there is no record
```

- **`read_chain_outcome(target_dir)`** returns `parse_chain_outcome` of the directory's `threats.md`: the readers' one entry to the record. A `threats.md` that is missing, can't be opened or isn't UTF-8 reads as no text, so the form is `"absent"`, and the reader then falls back to the chain file's presence. It applies no second rule to the record line.
- **`chain_outcome_text(outcome)`** takes what `parse_chain_outcome` returned. It gives the form's own text for `written`, `zero` and `skipped`; `skipped (outcome record malformed)` and `skipped (multiple outcome records)` for `malformed` and `multiple`, the words of the check's rewrite; and `None` for `absent`, so a pre-fix input renders as before (US-2 #4).
- **Tests** go in `tests/scripts/test_tachi_parsers.py`, the ratchet file.

## `scripts/tachi_parsers.py`: a second PR 2 addition (ruled at W2′'s entry, pass 3, S1′, 2026-11-24; S1P-A48)

```python
def attack_tree_source(data: bytes) -> Tuple[Optional[str], Optional[str]]: ...  # (the Mermaid source, None), or (None, problem)
```

T159 wrote it in `1e2c28d` (lane OC). Its three readings were ruled at T162 (2026-11-25), below.

- **What it checks.** D14's checks on a tree file's content (`part-files.md`, "The tree files"), in this order, and the first that fails names the problem:
  - `data` is strict UTF-8, or the problem is `not-utf-8`;
  - no character that `tachi_parts.forbidden_character` returns, or `forbidden-character`;
  - exactly one fenced code block, by `_unfenced_lines`' fence rule, or `no-block` or `several-blocks`;
  - that block's opening info string is `mermaid`, or `not-mermaid`;
  - a closing fence ends it, or `unclosed`;
  - a line between its fences holds something other than spaces and tabs, or `empty-block` (S1P-A75).
- **The readings (ruled at T162, from T159's three questions).**
  - **A block is counted at its opening fence (S1P-A73, confirmed).** Every fence that opens is a block, closed or not, so a closed Mermaid block followed by a fence that nothing closes is `several-blocks`. CommonMark runs an unclosed fence to the end of the file, so a renderer shows that file as two blocks, and the trailing one's text would reach the copied `attack-trees/` file unchecked. S1P-A48's "an unclosed fence is no block" means that it never counts as the tree's Mermaid block, not that the count skips it. A lone Mermaid fence that nothing closes is still `unclosed`, and a lone non-Mermaid one `not-mermaid`.
  - **The info string is CommonMark's (S1P-A74, reversed in part).** It is the text after the opening fence's run, trimmed of leading and trailing spaces and tabs, and it must equal `mermaid` exactly. A space or tab inside it stays, so `mer maid` is `not-mermaid`, as are `mermaid title` and `mermaid{theme: dark}`. "Without spaces or tabs" in S1P-A48 and `part-files.md` means CommonMark's trim: a renderer takes the info string's first word as the language, so `mer maid` would draw no diagram. The comparison stays case-sensitive (confirmed), so `Mermaid` and `MERMAID` are `not-mermaid`. Every shipped tree file writes `mermaid`.
  - **An empty block is a problem (S1P-A75, reversed).** A block with no line between its fences, or only blank lines (spaces and tabs only, CommonMark's blank line), is `empty-block`. It is checked last, after `unclosed`. An empty block is an agent that wrote no diagram. At `reconcile` it makes the batch `invalid`, so the batch is retried with the same units, where `("", None)` would ship a tree with no diagram into `attack-trees/` and Section 5, and leave the failure to whatever draws it later. A line of other whitespace, such as a no-break space, isn't blank by this rule: the check is structural, and the diagram's syntax stays with the Mermaid renderer.
- **What it returns.** The source is the lines strictly between the two fence lines, joined by `\n`, as the file holds them: no line is trimmed and nothing is added. Since S1P-A75 it always holds a line that isn't blank. A problem is one of seven fixed words, and never quotes the file's text. It raises `TypeError` for anything but `bytes` or `bytearray`, which is a caller's bug, and nothing on content.
- **The fence rule** is written once, in the private `_fence_roles`, which gives each line's role: none, `open`, `inside` or `close`. `_unfenced_lines` is its lines with no role, with the same output as before. Neither is a signature of record.
- **What it doesn't do.** It reads no file and builds no path. Each caller allow-lists the ID, builds and guards the path, and reads the bytes through `tachi_parts.read_capped`, at most `MAX_PART_BYTES`.
- **Who calls it.** `tachi-stage.py reconcile --stage trees`, for each named tree (T092), and `assemble-report.py trees`, for each tree it copies, and `report`, for Section 5's source (T108, T109). So both layers hold a tree to one rule (D14).
- **Tests** go in `tests/scripts/test_tachi_parsers.py`, the ratchet file: one case per problem and per fence form, inner backtick runs and a tilde fence included. It lands before T092's `trees` reconcile and T108's code. The team-lead names its lane, because `tachi_parsers.py` is OC's file in W2′.
- **Lane OC's follow-up for S1P-A74 and S1P-A75,** before T092's `trees` reconcile and T108's code call the function:
  - the info check compares `info.strip(" \t")` with `mermaid`, in place of removing every space and tab;
  - `empty-block` is checked after `unclosed`: a problem when no line between the fences holds anything but spaces and tabs;
  - the pinned case `every-space-and-tab-in-the-info-string-is-removed` moves to the `not-mermaid` cases, and `an-empty-block-gives-an-empty-source` and `two-blank-lines-give-one-newline` become `empty-block` cases, beside one block of spaces and a tab;
  - `empty-block` joins the test module's problem list, last, and the docstring and the module's comment follow.

  The ratchet floor doesn't drop. Neither change touches the shared fence rule, so `match_heading` and `parse_finding_layers` are unchanged.

## `scripts/sarif_common.py`: one W2 addition (lane R0b, ruled at W2, 2026-11-23)

```python
def resolve_explicit(candidate: object, *, root: Optional[str] = None, fs: Any = None) -> Tuple[Optional[ResolvedPath], Optional[Dict[str, str]]]: ...
```

- **What it is.** D7's first candidate, split out of `resolve_architecture` so that `tachi-stage.py plan` runs the same step.
  - It returns `(resolved, None)` when `resolve_file(candidate, root=root, allow_absolute=True, fs=fs)` passes.
  - Otherwise it returns `(None, warning)`. The warning is the `{code, detail}` that `resolve_architecture` lists for that failure: code `architecture-path:explicit:<check>`, and a detail that names the candidate in its escaped short form, the check and `--architecture-path`.
- **`resolve_architecture`'s step 1 calls it.** Its signature, outputs and warnings don't change.
- **The planner** records the warning as the plan's `architecture_warning` (`part-files.md` §4). The renderer lists it ahead of its own resolver's warnings.
- **Order.** It lands before R1b's planner change that calls it.

## `scripts/sarif_common.py`: W3 additions (lane R3a, named in `d0277a3`; the scan's skip list from `b9b4962`; recorded at W3's closing sweep, 2026-11-23)

```python
RULES: Tuple[Tuple[str, str, str, Tuple[str, ...], Tuple[str, ...]], ...]  # (category, short description, full description, tags, taxonomy IDs), in the 1.1 templates' order
COPIED_TEXT_PROPERTIES: Dict[str, Tuple[str, ...]]  # driver name -> the top-level properties whose text is copied from an input

def taxonomy_name_for(taxon_id: str) -> str: ...
def build_rules(highest: Mapping[str, Decimal]) -> List[Dict[str, Any]]: ...
def build_driver(sarif_file: str, *, semantic_version: str, rules: Sequence[Mapping[str, Any]],
                 supported: Optional[Sequence[Mapping[str, Any]]] = None, version: Optional[str] = None) -> Dict[str, Any]: ...  # existing; W3 adds version, last
def self_check(results: Sequence[Mapping[str, Any]], *, tool: str, member_ids: Iterable[str],
               assignments: Optional[Mapping[str, Correlation]] = None, resolved_ids: Iterable[str] = (),
               uri: Optional[str] = None) -> None: ...  # existing; W3 changes what it checks, not its signature
```

- **`RULES`** is the one rule table of `risk-scores.sarif` and `compensating-controls.sarif` (PM W3 ruling 2, gap A). It moved here from the scorer's renderer, and each renderer keys it by category. A row holds what the 1.1 templates write for the rule. Its taxonomy IDs are the rule's `relationships`, and the IDs that a finding's `{{ref:...}}` slot may cite for that category (ADR-050 D3's table). `test_sarif_identity.py` pins every field to both templates.
- **`taxonomy_name_for`** is a closed map: `CWE-<n>` gives `CWE`, and `A01` to `A10` gives `OWASP`. Any other ID is a defect in shipped code and raises `ValueError`. The links name a taxonomy only, so they may not resolve inside the file (ADR-050, Known limitations).
- **`build_rules`** returns one rule per category in `highest`, in `RULES`' order and in `sarif-result.md`'s form: `id`, `shortDescription`, `fullDescription`, `properties` (`tags`, then `security-severity`) and `relationships`, one entry per taxonomy ID of the row, in the row's order.
  - `highest` maps a category to the highest score among that file's results: the composite in the scorer's file, the residual in the controls file. The rule writes it as text, rounded with `tachi_scoring.q1`.
  - A category with no result has no rule. A key that isn't one of the eight categories raises `ValueError`. Each call returns new lists and objects.
  - The controls renderer's from-disk check compares the staged driver's `rules` with it.
- **`build_driver`'s `version` (PM W3 ruling 2, gap C).** Given, `"version"` is written right after `"name"`, where the 1.1 templates put it. Both PR 1 renderers pass `tachi_parts.VERSION`, the value they pass as `semantic_version` (`sarif-result.md`). Not given, the driver has no `version` key, so `threats.sarif`'s generator, which passes none, keeps its bytes. A value that isn't a non-empty string raises `ValueError`.
- **`self_check`'s RESOLVED scan (ruled at W3 as Q9, settling P0-10; ADR-050 D8).** It reads `findingId/v1` and every property at any depth, except the top-level properties that `COPIED_TEXT_PROPERTIES` lists for `tool`: the scorer's `risk-owner`, and the controls file's `control-evidence` and `recommendation`. It never reads `message.text`, `message.markdown` or a `relatedLocations` message. An ID in copied text is a mention, not a reference, and ruling C's sentence keeps its own exact check. A driver with no entry, which is `threats.sarif`'s until PR 2, has every property read.
- **`self_check`'s URI guard (from R3a; ADR-050 D7 and D8; both URIs and the decoding from T064's SA-11, landed by T146's FX-4, recorded at W4, 2026-11-24).** Each `artifactLocation.uri` of a result, and each `relatedLocations` URI, must pass `tachi_parts.path_problem`, the resolver's own relative-path rule, as written and as percent-decoded once (strict UTF-8; a colon in a clean first segment, written encoded, is led by `./` first, per RFC 3986 section 4.2). So a scheme, a leading `/`, a drive letter, a backslash or a `..`, written or encoded, fails the render.
  - The primary URI is named once for the run, as `artifactLocation.uri '<uri>' fails the resolver's <check> check`. An evidence URI names the finding.
  - A malformed entry is a shape problem, never an `AttributeError`.
  - The primary `artifactLocation.uri` is also compared with the run's `uri`.

## `scripts/tachi_parts.py`: W3 additions (lane FX0; the first ruled at the P0 checkpoint, the others at W3's rulings and its closing sweep, 2026-11-23)

```python
def forbidden_character(text: str) -> Optional[str]: ...
```

- **Published** by FX0's first slice, with this signature, and `tachi_parts`' step 10 now calls it.
- **What it is.** The first character of `text` in D3's step-10 set, or `None`: a control character other than tab and newline (C0, DEL and C1), U+2028, U+2029, the bidi controls U+200E, U+200F, U+061C, U+202A–U+202E and U+2066–U+2069, and the Unicode tag block, U+E0000–U+E007F (added at W4, 2026-11-24, T146, from T064's SA-7). Step 10's length limit isn't part of it.
  - **`path_problem` agrees (W4, T146, from T064's SA-8).** A path that holds any character this returns fails as `control-char`, as one with any Cc character always did, so no path holds a character that a part's text may not.
- **A lone surrogate (amended at W3, 2026-11-23, from R3a's planner).** It also returns a surrogate code point, U+D800–U+DFFF (Unicode category `Cs`), which only a JSON escape can spell and no UTF-8 file can carry.
  - A part never reaches step 10 with one, because `load_json` refuses it first ("a string holds a surrogate code point"), so no part's outcome changes. The renderers' intake and backstop refuse it with their usual exits, 2 and 4 (ADR-050 D3).
  - The test that checks the set over the whole Basic Multilingual Plane adds category `Cs`, which is 2,048 code points.
  - `tachi-stage.py plan` keeps its own codec test, for the values it copies from a JSON input.
- **`COUNT_KEYS` gains `cell_overwrites`** (ruled at W3, 2026-11-23, from T056 and T059), the eighth base count (`part-files.md`). One commit adds it in four places: here, in `test_tachi_parts.py`'s key set, in the shared reference's §5 `counts` row and in `test_contract_text_374.py`'s key count (15 to 16).
- **The `risk-score` stage has its own count keys (Feature 488 PR 1, 2026-12-22; pr1 §1).** `STAGE_COUNT_KEYS["risk-score"]` is split out of the shared `_PR1_COUNT_KEYS`. It keeps those 16 keys and gains nine, for 25:
  - from the flag table: `category_default`, `rule_changes`, `recomputed_after_change`, `rule_not_applied`, `borrowed` and `rescored`;
  - from pr1 §4, §4a and §6: `flows_unmatched`, `level_differences` and `kept_after_change`.

  `STAGE_COUNT_KEYS["compensating-controls"]` keeps the 16 and gains none, and `COUNT_KEYS` stays the union. The counts per flag kind stay as they are, except that `divergent` no longer counts `divergent:cvss_base:category-default`. One commit lands the split in `tachi_parts`, `test_tachi_parts.py`'s key sets, the shared reference's §5 `counts` row (one set per stage) and `test_contract_text_374.py`, whose test that the two stages hold one set becomes one comparison per stage (T012, T085).
- **The `threat-model` stage's counts and the `advisories` key (Feature 488 PR 2, 2026-12-23; pr2 §8, §11). Accepted.**
  - `THREAT_MODEL_COUNTS` keeps its eight keys and gains six, for 14: `likelihood_new_high`, `likelihood_new_medium`, `likelihood_new_low`, `likelihood_carried_high`, `likelihood_carried_medium` and `likelihood_carried_low`. They count the category tables' Likelihood cells, without `AGP-`. Carried means UNCHANGED or UPDATED. All 14 are in every `provenance` hand-off, and the carried three are 0 with no baseline. `STAGE_COUNT_KEYS["threat-model"]` and `COUNT_KEYS` follow from it.
  - `advisories` is the one optional key of a hand-off and of a stage record: at most 10 entries, each exactly `{code, detail}`, with a code from `ADVISORY_CODES = ("likelihood-calibration", "architecture:unchanged", "reassess:lowered", "reassess:resolved")` (`architecture:unchanged` added by Feature 502, 2026-12-27), none twice, and a detail of 0 to 2,000 characters. A writer leaves the key out when it has no entry. Only the `provenance` hand-off and a `threat-model` record may hold it. The check is its own, not `_warning_entry`, whose detail stops at 500.
  - The status rules of `validate_check_handoff` and `close_stage` don't read it. `close_stage` copies it from the hand-off to the record and prints it; `fail_stage` doesn't.
- **Who calls it (P0-4, ADR-050 D3).** Step 10 itself, on every string of a part. A renderer, at the point it takes a value from an input that isn't a part, refusing the value with exit 2. `_check_staged`'s whole-file backstop, on the staged markdown and every decoded SARIF string, with exit 4. The controls renderer and PR 2's writers call it too, so the set has one definition.

**The controls item's structural checks (recorded at W3's closing sweep, 2026-11-23, from FX0c, `c6ee943`).** They carry out ADR-050 D2's cell table, where a structural mismatch rejects the item and its batch is re-dispatched. They run at `read_part` time, so `reconcile` retries the batch (exit 3) instead of the render failing after the agents have run.

```python
MATRIX_ROW_CELLS: int = 11
RECOMMENDATION_KEYS: Tuple[str, ...] = ("What to Implement", "Where to Implement", "Reference Patterns", "Effort Estimate")
EFFORT_LEVELS: Tuple[str, ...] = ("Low", "Medium", "High")

def matrix_row_cells(row: str) -> List[str]: ...
```

- **`matrix_row_cells`** is the controls `matrix_row`'s "Pipes" rule (below) as code. It strips the line's edge whitespace, drops one leading and one trailing `|` where present, splits on raw `|`, and strips each cell's edge whitespace, as `parse_markdown_table` strips a cell. Nothing is decoded, and `row` must be a `str`. Step 9 and the controls renderer both split a row with it, so they count the same cells.
- **Step 9's controls checks** run on each value after its cut and strip, so they judge the value that is kept. A failure makes the part `invalid`.
  - **`matrix_row`:** exactly `MATRIX_ROW_CELLS` cells, and a first (Threat ID) cell that passes the finding allow-list and canonicalizes to the item's `finding_id`. No other cell rejects the item. The renderer flags a checked cell that disagrees, and fills a computed one, counting it when it held anything but its slot token (the controls `matrix_row`, below).
  - **`recommendation_body`, when it isn't null:**
    - each of `RECOMMENDATION_KEYS` once and in order, on a line that starts, after any whitespace, with `**<key>**:`. Any other line belongs to the key above it, so a value may run over several lines;
    - an Effort Estimate whose text after the key, on the key's own line, starts with `Low`, `Medium` or `High` as a whole word;
    - no line that starts, after any whitespace, with `#` or `|`.
  - A detail names the finding and, for the keys, the key names that it found. It never echoes the row's or the body's text.
- **The renderer reads §4 back with the same names.** It takes each block's Effort word after `**Effort Estimate**:` through `EFFORT_LEVELS`, and SARIF's `effort-estimate` is that word (ADR-050 D2). So the part check, the render and the from-disk check agree.

## `scripts/tachi_parts.py`: a Feature 502 addition

**Amended (Feature 502, 2026-12-27).** One function applies the ID map's rules, and the planner and the check both call it: `idmap_problems(records, counts, carried, planned, opened) -> [problem]`. It reads no file and never raises on a loaded map. `specs/502-baseline-match-by-code/contracts/idmap-check.md` §2 holds its arguments, the rules, the problem's keys and their order.

## `scripts/tachi_parts.py`: the shared stage-entry path (ruled at W2′'s entry, #443, items 1–4; S1′, 2026-11-24)

T151 wrote it in `ee1e3e3`, with `render-compensating-controls.py` on it as the equivalence proof. R3b-1 added the argument checks in `db8c7c3`. T152 moves `tachi-stage.py`, `render-risk-scores.py` and `tachi_scoring_rules.py` onto it, and PR 2's new entries use it from their first commit. Its scope is S1P-A10's list under S1P-A11 and S1P-A12 (S1P-PM1), with the argument checks (S1P-PM7) and the supporting names (S1P-PM8). Item 1's scorer and controls helpers and items 5 to 9 wait until after PR 2 (S1P-A13). PR 2 refers to #443 and leaves it open.

```python
# Failure, the entry's main, the parser and the argument checks
class StageFailure(Exception):
    def __init__(self, code: int, stage: Optional[str], reason: str, remedy: str = "", batch: Optional[Tuple[str, str]] = None,
                 agent: Optional[str] = None, kept: Optional[str] = None) -> None: ...
    def text(self) -> str: ...
def run_entry(stage: Optional[str], renderer: str, args: argparse.Namespace, run: Callable[[argparse.Namespace], int], defect: bool = True) -> int: ...
def entry_defect(stage: str, renderer: str, exc: Exception, kept: Optional[str]) -> StageFailure: ...
def build_parser(renderer: str, description: str, out: bool = True, plan: bool = True) -> argparse.ArgumentParser: ...
def entry_arguments(stage: str, out: object, plan_id: object, digest: object) -> str: ...
def plan_arguments(stage: str, plan_id: object, digest: object) -> None: ...

# D3's guard and the parts
def trusted_plan(stage: str, out: str, plan_id: str, digest: str, complete: bool = False, read_inputs: bool = False,
                 kept: bool = False) -> Tuple[Dict[str, Any], Dict[str, bytes]]: ...
def entry_document(stage: str, path: str, out: str, schema: str, what: str, kept: Optional[str] = None) -> Dict[str, Any]: ...
def plan_input_bytes(stage: str, entry: Mapping[str, Any], name: str, kept: Optional[str] = None) -> bytes: ...
def digest_or_none(path: str, out: Optional[str] = None) -> Optional[str]: ...
def read_parts(stage: str, out: str, plan: Mapping[str, Any]) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, List[str]], Dict[str, int]]: ...
class RunCore(object): ...  # cwd, warnings, issues, sources, counts, rows, groups, assignments, open_ids, threats_text,
                            # finding_layer, component_info, component_zone, source_file, uri; warn(code, detail)

# The reader and the walker
RENDERER_READ_REASONS: Dict[str, str] = {"missing": "unreadable", "unopenable": "unreadable"}
def read_capped(path: object, limit: int, reasons: Optional[Mapping[str, str]] = None) -> Tuple[Optional[bytes], Optional[str]]: ...
def first_forbidden(value: Any, path: str = "", json_only: bool = False) -> Optional[Tuple[str, str]]: ...
def forbidden_problem(source: str, finding_id: Optional[str], value: Any, place: Optional[Callable[[str], Optional[str]]] = None,
                      json_only: bool = False, path: str = "") -> Optional[str]: ...

# The write path, the record and the walk
RETRY_REMEDY: str = "re-run the command; the earlier outputs were left or put back as they were"
def stage_and_move(stage: str, out: str, plan_id: str, files: Mapping[str, str], check: Callable[[Dict[str, str]], List[str]], kept: str,
                   reason_text: Optional[Callable[[Optional[str]], str]] = None) -> None: ...
def stage_record(stage: str, out: str, plan: Mapping[str, Any], digest: str, counts: Dict[str, int], outputs: List[Dict[str, str]],
                 warnings: List[Dict[str, str]], undeclared: List[str], status: Optional[str] = None,
                 error: Optional[Dict[str, Any]] = None) -> Dict[str, Any]: ...
def write_stage_record(stage: str, renderer: str, out: str, plan: Mapping[str, Any], digest: str, counts: Dict[str, int],
                       outputs: List[Dict[str, str]], warnings: List[Dict[str, str]], undeclared: List[str], kept: str,
                       status: Optional[str] = None, error: Optional[Dict[str, Any]] = None) -> Dict[str, Any]: ...
def output_entries(out: str, names: Iterable[str]) -> List[Dict[str, str]]: ...
def walk_out(out: str) -> Iterable[Tuple[str, int, int]]: ...
def undeclared_paths(stage: str, out: str, plan: Mapping[str, Any]) -> Tuple[List[str], List[Dict[str, str]]]: ...

# Small helpers
def utc_now() -> str: ...
def dump_json(obj: Any) -> str: ...
def record_warning(code: str, detail: str) -> Dict[str, str]: ...
def shorten(text: str, limit: int) -> str: ...
def relative_path(path: str, cwd: str) -> Optional[str]: ...
def yaml_quoted(text: Optional[str]) -> str: ...
```

- **The failure class.** `StageFailure` is D4's stop. It holds `code`, `stage`, `reason`, `remedy`, `batch` (`(batch ID, its finding IDs)`), `agent` and `kept`. `text()` is D4's message: `TACHI <STAGE> FAILED: <reason>`, then `Batch <id>: <IDs>`, `Agent: <type>`, `Remedy: <text>` and `Kept for diagnosis: <dir>`, each left out when its value is empty. A `stage` of `None` reads `STAGE`. Every name in this section that refuses raises this class, never an entry's own (the raised type, below). This is the section's exception to "content problems never raise": a refusal here is the entry's failure.
- **An entry's `main`.** `run_entry` runs `run(args)`. A `StageFailure` prints `text()` on stderr and returns its `code`. With `defect`, any other exception becomes `entry_defect`'s exit 4, `an unexpected error stopped the render (<type>: <detail>, at <file>:<line>)`, with the remedy `report this as a bug in <renderer>; the earlier outputs were left or put back as they were`. It keeps the plan directory when `args` names `--out` and a plan ID that passes the allow-list. Without `defect`, as in the planner, the exception is raised again.
- **The parser.** `build_parser` adds `--version`, which prints `<renderer> <VERSION> (python X.Y.Z)`, and then `--out`, `--plan` and `--plan-digest`, each required. `out=False` leaves out `--out`, and `plan=False` the pair. The entry adds its own arguments.
- **The argument checks (S1P-PM7).** An entry runs `entry_arguments` before it reads anything, so the first check that fails is the one reported:
  - `--out` is a directory: exit 1, `--out is not a directory`, remedy `create it or correct --out`;
  - then `plan_arguments`: `--plan` passes the plan allow-list (exit 2, `--plan is not a plan ID`, `pass the plan ID that plan printed`), then `--plan-digest` is 64 lowercase hex digits (exit 2, `--plan-digest is not a SHA-256 in lowercase hex`, `pass the digest that the last plan or reconcile printed`).

  It returns `--out` as an absolute path. A value that isn't a `str` is refused the same way, never with a `TypeError`. No failure has a batch, agent or kept line. `tachi-stage.py` keeps its own `--out` check, which vets the path and names it (D7), and then calls `plan_arguments` (S1P-A42).
- **D3's guard.** `trusted_plan` returns `(plan, inputs)` once the pointer, the plan's digest, its ID and stage, its inputs and every batch input check out. It writes nothing. A refusal is exit 2, or 1 for a missing file. Its three flags keep each caller's behavior:
  - `complete` refuses a batch that is still `pending` or `failed`, naming the first. It runs after the plan is known to be this one and before any input is read. Both renderers pass it;
  - `read_inputs=True`, a renderer's, reads each input in name order, capped at `MAX_AGENT_INPUT_BYTES`, into `inputs`, through `plan_input_bytes`. An I/O error on a batch input is not caught. `False`, the planner's, digests each input in the plan's order through `digest_or_none`, so an unreadable file counts as changed, and `inputs` is empty;
  - `kept` names the plan directory on every refusal after the pointer's.

  `entry_document` is `read_document` with D4's codes: 1 for a missing file, 2 for any other refusal. `plan_input_bytes` reads one digest-checked input, and a file that changed, vanished or passes the cap is exit 2. `read_parts` re-validates each `done` batch's part at its current attempt, and a part that no longer validates is exit 1 if missing and 2 otherwise, naming its batch.
- **The run core.** `RunCore` holds the fields that both renderers' `Run` declare alike, and `warn`. `threats_path` stays in each entry's `Run`, because the renderers start it differently.
- **The reader (item 2, EC-3).** `read_capped` opens the file with `O_NOFOLLOW` and `O_NONBLOCK`, requires a regular file, and reads until the end or past `limit`. A file of exactly `limit` bytes is read. It returns `(bytes, None)` or `(None, reason)`, and the reason is canonical: `missing`, `unopenable` (a link above all), `not-a-regular-file`, `unreadable` (the read failed once the file was open) or `too-large`.
  - `limit` has no default, so a caller passes the cap when it calls, and a cap that a test or a later amendment changes is the one used.
  - `reasons` is the caller's one-line map to its own words, and a reason it doesn't list is kept. The renderers' map is `RENDERER_READ_REASONS`. The loader's is `_READ_FAILURES`: `load_json` reads through `read_capped`, and its `PartError` kinds and details don't change. `tachi_scoring_rules`' maps `unopenable`, `not-a-regular-file` and `unreadable` to `missing` (T152).
  - A path that isn't text or path-like is a `TypeError`, and one with a NUL a `ValueError`, as for `os.open`.
- **The walker (item 3, EC-4).** `first_forbidden` returns `(path, character)` for the first string under `value` that holds a character `forbidden_character` returns, or `None`. It searches text, mapping keys, list and tuple items and a plain object's fields, in order. `path` is dotted, `a.0.b`, and is for a message only.
  - **S1P-A12's parameter.** `json_only=True` limits the walk to what a JSON document holds: `dict` keys and values and `list` items. A tuple, another kind of mapping or a plain object then holds nothing. That is the planner's walk, so `test_tachi_stage.py` doesn't change. The default is the renderers' walk.
  - `forbidden_problem` is the reason to refuse a value that an entry takes from an input that isn't a part, or `None`. It names `source`, the character's code point, and the finding, or `place`'s table and line, or "a component, zone or layer name". It never gives the text. The entry raises it with exit 2 and its own remedy.
- **The write path.** `stage_and_move` writes each file of `files` to `staged/`, each with the bits of the canonical file it will replace (P1-2). It reads each back through `read_capped`, as strict UTF-8, passes the texts by name to `check`, and moves each onto its name only when `check` returns no problem. A `staged` that is a link or isn't a directory is exit 2. A problem, or a failed write, read or move, is exit 4, before any canonical file is touched. `reason_text` words a read-back reason for the message.
- **The stage record.** `stage_record` builds a `tachi.stage-record/1` object for the plan: it derives the batch summary, the overflow events and retries and the finish time. A `status` of `None` reads `success-with-warnings` when there are warnings or undeclared paths, and `success` otherwise. It validates and writes nothing. `write_stage_record` builds the record, checks it against `validate_stage_record` and its 1 MiB cap, and writes it atomically, which ends a renderer's run. A record that fails its own contract is exit 4, `report this as a bug in <renderer>`, and a failed write is exit 4 with `RETRY_REMEDY`. `tachi-stage.py`'s `fail` and `close` build their records with `stage_record` and write them themselves, with their own exit 2 (S1P-A10, S1P-A11). `output_entries` is `outputs` for files that sit in `out` under their names.
- **The walk (item 4).** `walk_out` yields `(relpath, size, mtime_ns)` for every file under `out`, in a fixed order, through no link to a directory. `undeclared_paths` returns the paths that are new or changed since the plan and that `is_declared_path` doesn't declare, looked up by `snapshot_key`, sorted and capped at `MAX_UNDECLARED_PATHS`. Its warnings are `declared-paths-skipped`, `undeclared-paths-unrecordable` and `undeclared-paths-truncated`.
- **The supporting names (S1P-PM8; T151's decision 5).**
  - `digest_or_none`: the planner's half of D3's guard;
  - `output_entries` and `stage_record`: the record writer's arguments;
  - `utc_now`: `YYYY-MM-DDTHH:MM:SSZ`, the stage record's one clock read. It replaces only existing reads, such as `finished_utc`, and a scoring date stays an input (NFR-2);
  - `dump_json`: sorted keys, two-space indent, one trailing newline;
  - `record_warning`: the code cut at 64 and a printable detail cut at 500;
  - the two constants, `RETRY_REMEDY` and `RENDERER_READ_REASONS`.

  `shorten`, `relative_path` and `yaml_quoted` are item 1's `_shorten`, `_relative` and `_quoted`.
- **C1 holds.** `tachi_parts` imports no tachi module. The section adds `argparse` and `platform`, and `typing`'s `Callable`, `Iterable` and `Mapping`. A value from `tachi_parsers`, `tachi_scoring` or `sarif_common` comes in as an argument. So the S-13 allowance, the manifest, the AR-14 closures and the extractors' preflight fences don't change.
- **Tests.** `test_tachi_parts.py`'s section 24 pins every name in-process (H15), and checks that the module docstring lists each one (`ENTRY_PATH_NAMES`). The hoist changes no other test file (E5).

**The aliases each entry keeps (S1P-A11).** An entry keeps its own name for a shared one wherever a test or another module names it. It also keeps its `STAGE` and `RENDERER` literals, its 3.9 floor block, `sys.dont_write_bytecode`, and every message, exit code, reason string and cap. A private name that nothing else names is retired, and its call sites call the shared name.

| Entry | Keeps, as an alias or a thin wrapper | Retires |
|---|---|---|
| `render-compensating-controls.py` (T151, in code) | `RenderError(tp.StageFailure)`, with its own constructor `(code, reason, remedy="", batch=None, kept=None)` and the stage fixed to `STAGE`; `Run(tp.RunCore)`; `_first_forbidden`; `_refuse_forbidden(source, finding_id, value, remedy, kept)`; `_relative`, `_quoted` and `_shorten`; `_load_plan(out, plan_id, digest)`, which is `trusted_plan(..., complete=True, read_inputs=True, kept=True)` and the plan's `refs`; `_stage_and_move(run, out, plan_id, files, digest, kept)`; `_write_record(run, out, plan, digest, files, kept)`; `_build_parser()`; `_run`; and `main(argv=None) -> int`, on `run_entry` | `_read_text_file`, `_defect`, `_document`, `_read_plan_input`, `_read_parts`, `_walk`, `_undeclared`, `_utc_now`, `_dump`, `_warning`, and its own `RETRY_REMEDY` |
| `render-risk-scores.py` (T152, as planned) | as the controls renderer, and also `_refuse_forbidden(..., place=None)`; `_read_text_file(path)`, which is `read_capped(path, MAX_AGENT_INPUT_BYTES, RENDERER_READ_REASONS)`, for the architecture file; and `_stage_and_move` with its `reason_text`. `entry_arguments` runs after `ts.self_test()`, which stays first | as the controls renderer |
| `tachi-stage.py` (T152, as planned) | `StageError = tp.StageFailure`; `_read_document` (`entry_document`); `_trusted_plan`, which is `trusted_plan(...)[0]`, not complete, digested and with no kept line; `_first_forbidden(value, path)` and `_refuse_forbidden_units`, both with `json_only=True`; `_walk` and `_undeclared_paths(out, stage, plan)`; `_digest_or_none`; `_plan_arguments = tp.plan_arguments`; and `main`, on `run_entry(None, "tachi-stage.py", args, args.run, defect=False)`. `fail` builds its record with `stage_record(..., status="failed", error=...)` and keeps `_write_document` and its exit 2. The argument parser, the floor block, `REASONS`, `_out_dir` and `_read_capped` stay byte for byte | `_HEX64`, once nothing reads it |
| `tachi_scoring_rules.py` (T152, as planned) | `_read_bytes(path)`: `(None, "missing")` for no path, and otherwise `read_capped(path, MAX_AGENT_INPUT_BYTES, {"unopenable": "missing", "not-a-regular-file": "missing", "unreadable": "missing"})` | — |

T152 records each row marked "as planned" as built, or amends it here.

**The raised type (S1P-A41).** The shared names raise `StageFailure`, never an entry's subclass. So `isinstance(error, RenderError)` is false for a failure that a moved internal raises (`_load_plan`, `_stage_and_move`, `_write_record`). No caller catches the subclass: `main` catches the base, through `run_entry`. The messages and exit codes are the same, so S1P-PM2 holds.
- **The condition.** An entry catches `StageFailure`, never only its own subclass, before it calls any shared name that raises. `render-risk-scores.py`'s `except RenderError` and `tachi-stage.py`'s `except StageError` move onto `run_entry`, or alias the base, before either entry calls one (T152's order, R3b-1's precondition). Otherwise a refusal would read as an unexpected error, with exit 4.
- **Not built:** a `fail=` factory that would make the shared names raise an entry's class. Nothing needs it.

**Ruled to follow (S1P-A42, S1P-A57).** R3b adds these before T108, T100, T106 and T116 write the code that uses them, with their unit tests in `test_tachi_parts.py`. Each is additive: a new name, or a keyword with a default, added last, that keeps every current caller's behavior and text.

```python
def entry_arguments(stage: str, out: object, plan_id: object, digest: object, option: str = "--out") -> str: ...
def directory_argument(stage: Optional[str], value: object, option: str = "--out", code: int = 1) -> str: ...
def plan_id_argument(stage: Optional[str], plan_id: object) -> None: ...
def run_entry(stage: Optional[str], renderer: str, args: argparse.Namespace, run: Callable[[argparse.Namespace], int],
              defect: bool = True, option: str = "--out") -> int: ...
STAGED_OUTPUTS: Dict[str, Tuple[str, ...]]  # stage -> the names its writer stages under <plan_id>/staged/
```

- **`option`** is the spelling of an entry's directory option. `entry_arguments` uses it in its message and remedy, `<option> is not a directory` and `create it or correct <option>`. `run_entry`'s defect path reads the directory from the attribute it names, so `--run-dir` is `args.run_dir`.
- **`directory_argument`** is `entry_arguments`' first check alone. `os.path.abspath(os.fspath(value))` must be a directory, or it is exit `code` with that message. It returns the absolute path. `entry_arguments` is `directory_argument(stage, out, option)`, then `plan_arguments`.
- **`plan_id_argument`** is `plan_arguments`' first check alone, exit 2, and `plan_arguments` calls it.
- **`run_entry`'s defect path never raises.** It keeps the plan directory only for a stage that `STAGE_AGENTS` knows and a `--plan` that passes the allow-list, so a defect always ends as D4's exit 4, whatever stage name an entry passes.
- **`build_parser` doesn't change.** A `--run-dir` entry passes `out=False` and adds `--run-dir` itself, as a required option.
- **`STAGED_OUTPUTS`** holds `CANONICAL_OUTPUTS` for PR 1's two stages, `("threats.md",)` for `threats-md`, `("threat-report.md",)` for `report`, and `()` for `trees` and `threat-model`. `staged_path` checks a name against it, in place of `CANONICAL_OUTPUTS`, so the joiner and the assembler stage through `stage_and_move` as the renderers do. `preimage_path` and `failed_path` keep `CANONICAL_OUTPUTS`, which is `()` for the three batch stages (`part-files.md`, "Readings ruled at W2′'s entry, pass 3"). No PR 1 path changes.

| Entry | Its argument checks |
|---|---|
| `render-risk-scores.py`, `render-compensating-controls.py`, `join-threats-md.py` | `entry_arguments(STAGE, args.out, args.plan, args.plan_digest)` |
| `assemble-report.py trees` and `report` | `entry_arguments(<the mode>, args.run_dir, args.plan, args.plan_digest, option="--run-dir")`, and `run_entry(..., option="--run-dir")` |
| `generate-threats-sarif.py` | `directory_argument(<its banner name>, args.out)`: exit 1 |
| `attack-chains.py plan` and `render` | `directory_argument(<its banner name>, args.run_dir, option="--run-dir")`: exit 1 |
| `attack-chains.py check`, `check-threat-model.py` | `directory_argument(<its banner name>, args.run_dir, option="--run-dir", code=2)`, because `cli.md` gives neither an exit 1, then `plan_id_argument(<its banner name>, args.plan)` |
| `tachi-stage.py` | its own `--out` check, then `plan_arguments` |

The banner name is what each entry passes as `StageFailure`'s `stage`, which its own task sets.

**Ruled to follow at W2′'s batch (S1P-A90, 2026-11-25).** R3b adds these keywords in its `tachi_parts` slice, with their cases in `test_tachi_parts.py`. They let a caller hold a plan to D3's guard when two of its inputs change by design (RR3) and the plan is pinned by another plan (S1P-A47), so `assemble-report.py` drops its 30-line copy of the guard, `_guard`, for one call per plan.

```python
def trusted_plan(stage: str, out: str, plan_id: str, digest: str, complete: bool = False, read_inputs: bool = False,
                 kept: bool = False, unpinned: Tuple[str, ...] = (), banner: Optional[str] = None,
                 pinned_by: Optional[str] = None) -> Tuple[Dict[str, Any], Dict[str, bytes]]: ...
```

- **`unpinned`** names inputs of the plan, keys of its `inputs`, that the guard neither digest-checks nor reads, in both branches of `read_inputs`. The returned `inputs` leaves them out, and the caller checks them its own way. A name that the plan doesn't hold is ignored, since `attack_chains` is there only for `chains written`. `report` passes `("threats", "attack_chains")` for its own plan and `("threats",)` for the trees plan it pins (RR3; `cli.md`, "Readings ruled at rev. 3").
- **`banner`** is the stage that every refusal names in D4's message: `StageFailure.stage`, and the `stage` that the guard passes to `entry_document` and `plan_input_bytes`, the pointer's refusals included. `None` means `stage`. `kept` still names the checked plan's own directory, `plan_dir(out, stage, plan_id)`, so a refusal about the pinned trees plan reads `TACHI REPORT FAILED:` and keeps the trees plan's directory (S1P-A47, S1P-A89).
- **`pinned_by`** is `None` when the command line named the plan, and every message is today's. When another plan pins this one, it is that plan as the messages name it, `"the report plan"`, and the two refusals that would name the command line read instead:
  - the pointer: `the <stage> plan <plan_id> that <pinned_by> pins disagrees with current.json, which names <pointer's ID>`, remedy `re-run the command`;
  - the digest: `the plan file's digest differs from the digest that <pinned_by> pins`, remedy `re-run the command`.
- **Everything else is unchanged:** every other message, code and remedy, `complete`'s `then render` included, and the order of the checks. With the three defaults no caller's behavior or text changes (S1P-PM2), and section 24's existing pins hold.
- **Tests** (R3b, `test_tachi_parts.py`, in-process): an unpinned input that changed, vanished or is over the cap passes and is absent from `inputs`, in both branches; an unpinned name that the plan doesn't hold is ignored; a refusal under `banner` carries that banner and keeps the checked plan's directory, the pointer's mismatch included; and `pinned_by`'s two messages and remedies. `ENTRY_PATH_NAMES`' docstring check follows the module docstring's signature line.
- **T's call** (lane T, with T110): `tp.trusted_plan(stage, run.out, plan_id, digest, complete=True, read_inputs=True, kept=True, unpinned=unpinned, banner=run.stage, pinned_by=...)`, with `pinned_by="the report plan"` for the pinned trees plan and `None` for every other plan. `_guard`'s `what` argument and its `then assemble` wording go with it, and no test of T's pins them.

## `scripts/tachi-stage.py`: the watch (ruled at T090, S1′, 2026-11-25; S1P-A38 item 5. T156 wrote it in `95c6a04`, recorded at T162: S1P-A71)

```python
# Phase 2's deadline, 90 minutes (ADR-050 D6), and the time between two looks at the records
WATCH_SECONDS: int = 5400
WATCH_POLL_SECONDS: int = 5

def watch(out: Any, dispatch_ids: Any, seconds: float = WATCH_SECONDS,
          poll: float = WATCH_POLL_SECONDS) -> Tuple[int, Dict[str, Any]]: ...
```

**Amended (Feature 503, 2026-12-31;** `specs/503-wave-deadline/contracts/wave-wait.md` §1 to §3**).** `watch`, and the pass's `watch_reassess` below, gain one last argument, `slice_seconds`, which only tests pass. One constant joins them:

```python
# The longest that one call waits
WATCH_SLICE_SECONDS: int = 50

def watch(out: Any, dispatch_ids: Any, seconds: float = WATCH_SECONDS, poll: float = WATCH_POLL_SECONDS,
          slice_seconds: float = WATCH_SLICE_SECONDS) -> Tuple[int, Dict[str, Any]]: ...

def watch_reassess(out: Any, routes: Any, retry: bool = False, seconds: float = WATCH_SECONDS_REASSESS,
                   poll: float = WATCH_POLL_SECONDS, slice_seconds: float = WATCH_SLICE_SECONDS) -> Tuple[int, Dict[str, Any]]: ...
```

- **What it is.** The work of `tachi-stage.py watch`, which `main(argv)` routes to behind the thin `__main__` guard (`cli.md`; `threat-model-records.md`, "The watch"). It returns `(code, printed)`, and the command prints `printed` as its one JSON object:
  - `(0, {"status": "done", "pending": []})` once every named dispatch has its record;
  - `(3, {"status": "timed-out", "pending": [...]})` when the deadline passes first, with the IDs that have no record, in the order given.
- **What it refuses.** Before it waits, it checks `out` and then the IDs, and raises `StageError` (`tp.StageFailure`) with code 2 and the stage `threat-model`, so the command prints D4's message and exits 2 (S1P-A70):
  - `out` goes through the entry's own `_out_dir(..., missing_code=2)`, as every `tachi-stage.py` subcommand checks `--out` (S1P-A42): D7's path rule, then a directory, and a directory that isn't there is 2 as well. T156's task line named the shared helper, but the contract's reading stands, because `tp.directory_argument` makes no D7 vet;
  - the IDs are 1 to `WAVE_SIZE` (16), each a full match of `tachi_parts`' dispatch pattern, none named twice. A bad ID is named as `repr` writes it, cut at 60 characters.
- **How it waits.** The deadline is `seconds` on `time.monotonic()`, from the end of the checks. It looks once before the first sleep, so a wave that is already recorded returns at once, and once more after each sleep of `poll`. The last sleep is cut to what is left, so it returns at the deadline, and a record that lands during that sleep still counts. A record counts when its path passes D3's guard under `out` (`tp.path_guard_problem` is `None`): a regular file, with no link in its place or in the place of `records/` or `.tachi-build/`. The file is never opened.
  - **Amended (Feature 503, 2026-12-31;** `wave-wait.md` §1 to §3**).** A call returns within `slice_seconds`, with `(0, {"status": "waiting", "pending": [...]})` when the deadline hasn't passed. `seconds` is counted from the wave's start, the earliest one among the names still pending, on the clock of §3 and no longer on `time.monotonic()` from the end of the checks. With no run-level plan it is exit 2 even when every record is there, and so is a linked `.tachi-build/`, under which no plan is read.
- **What it doesn't do.** It writes nothing: no record, no stage record and no directory. The orchestrator writes each `timed_out` record from exit 3 (ADR-050 D6). It reads no environment variable, and the command line takes no deadline, so `seconds` and `poll` are the one way a test sets smaller ones.
  - **Amended (Feature 503, 2026-12-31;** `wave-wait.md` §2**).** It writes the wave's start files, under the run-level plan's `waves/`, and nothing else.
- **`WATCH_SECONDS`' line.** In the script it is the one line `WATCH_SECONDS = 5400`, unannotated and with nothing after it, because T160's live demonstration lowers the deadline to 300 by editing that line in an installed copy (ADR-050 D6). A W5′ re-amendment changes the value here, in ADR-050 D6 and in its Known limitations together.
- **The re-assessment pass's mode (Feature 488 PR 2, 2026-12-23; pr2 §5, §12; ADR-050 D6). Accepted.** `watch`'s signature and behavior don't change. A second function serves `watch --pass reassess [--retry]`:

  ```python
  WATCH_SECONDS_REASSESS = 1800

  def watch_reassess(out: Any, routes: Any, retry: bool = False, seconds: float = WATCH_SECONDS_REASSESS,
                     poll: float = WATCH_POLL_SECONDS) -> Tuple[int, Dict[str, Any]]: ...
  ```

  - It takes 1 to 14 names of `tachi_parts.REASSESS_ROUTES`, none twice, and anything else is exit 2 before it waits.
  - It polls `reassess/returns/<route>.json` under `.tachi-build/`, or `<route>.retry.json` with `retry`, by the same path guard and clock as `watch`, and it returns the same two forms, with routes in `pending`. It writes nothing.
  - **Amended (Feature 503, 2026-12-31;** `wave-wait.md` §1 and §2**).** It returns the same three forms as `watch`, and it writes the starts `reassess-<route>.json`, or `reassess-<route>.retry.json` with `retry`, and nothing else.
  - The constant is one unannotated line with nothing after it, as `WATCH_SECONDS` is. It is provisional: L6's measured durations can re-amend it, here, in ADR-050 D6 and in pr2 §5 together.
- **Private names.** `_watch_ids(dispatch_ids) -> List[str]`, `_recorded(out, dispatch_id) -> bool`, `_run_watch(args) -> int` and `WATCH_STAGE`, the refusals' banner, aren't signatures of record. If T161 fires, it removes this section's names with the code.
- **Tests** are in `tests/scripts/test_tachi_stage.py`, in-process with `time.monotonic` and `time.sleep` replaced (H15), with one real-interpreter case for the exit codes. **Amended (Feature 503, 2026-12-31):** `_system_clock` is replaced and no longer `time.monotonic`, and `test_wave_wait.py` holds the slices, the start files and the clock.
  - **Amended (Feature 503, 2026-12-31;** `wave-wait.md` §6**).** The fake clocks replace the script's `_system_clock`, the one function that reads the time, and `tests/scripts/test_wave_wait.py` holds the wait's own cases.

## The persisted-inputs format: `risk-scores.md` §6 and `compensating-controls.md` §7

`render-risk-scores.py` writes `### Scoring Inputs` under `## 6. Score Integrity` (D9). `render-compensating-controls.py` writes `### Assessment Inputs` under `## 7. Analysis Integrity` (D2). The next run reads each back: §6 through `read_baseline_scores`, and §7 through `parse_controls_assessment_inputs`.

Both sections use one table, so the writers (R1, R2), the readers (R1b, P) and the templates (C, D) agree before any of them lands:

| ID | Field | Value |
|---|---|---|
| T-12 | control_status | partial |
| T-12 | evidence.0.snippet | first line&#10;second line |

- **One row per value.** A row holds one finding and one field that has a value. A null field or an empty list writes no row.
- **Order.** Rows go in S-2 order of ID, then in the payload's key order (`contracts/part-files.md`). §6's extra fields come last.
- **Field names** are value addresses, as `part-files.md`'s "Readings ruled at W1" defines them: dotted, with a list entry as a numeric segment indexed from 0, ending at the string. Examples are `rationale.cvss`, `exploitability.known_techniques`, `subscore_rationale.skill_level`, `evidence.1.summary` and `evidence.0.assessment.coverage.rationale`. A flag's `<field>` drops the indexes (`evidence.summary`, `evidence.assessment.coverage`), because it names a field, not one value.
  - §6 adds the renderer's other step-1 inputs: `score_bounds` (low and high, joined by `,`), `tags` (sorted, joined by `,`, and empty for none) and `scored_on` (`YYYY-MM-DD`).
  - **`tags` is always written for an open finding,** with an empty value when there are none. It is the exception to "a null field or an empty list writes no row", because its absence means that no tags were recorded, ruling A's legacy case (D9). `score_bounds` is written only when the finding has bounds. Confirmed from T027.
  - **Amended (Feature 488 PR 1, 2026-12-22; pr1 §1, §3, §4).** The format changes in three ways, and `risk-scores.md` stays schema 1.1:
    - **`score_bounds` is legacy and read-only.** No row is written with it, carried rows included. It is still read from an older baseline, with today's check, only to recognize a score that the old bounds produced.
    - **`reachability.trust_level` holds the effective level:** the level used, after the trust resolver and the entry-point raise. It is one bare level, as the reader checks it. The label is shown in Section 3 only.
    - **`reachability.raised_by` is new and optional.** It holds the raising flow's source, as text of 1 to 200 characters, the component-name limit, checked for forbidden characters as `reachability.zone` is. It is written on one line, with its whitespace collapsed, and a value with a newline or tab is refused on read. It is written only for a raised row. It isn't a payload key, so it goes with §6's extra fields, first among them. An older tachi reports it as an `unknown-field` Input Issue and still loads the finding.
  - §7 holds the whole controls item (D2, AR-T3's reading).
- **Values** are escaped on write by D3's table-cell rule, and decoded on read with `decode_references`. Narrative values keep their slot tokens. Booleans are `true` or `false`, and integers are written in decimal. No value has edge whitespace, because `tachi_parts` removes it at intake (`part-files.md`), so the readers' cell strip loses nothing.
- **Reading.**
  - A value is read as the cell holds it, decoded once, and keeps its `**` (ruled at W2). `read_baseline_scores` reads the raw Value cell, and `parse_controls_assessment_inputs` passes `keep_bold=True`. So prose emphasis round-trips byte for byte, as the edge-whitespace rule intends.
  - A reader re-checks each value's class: closed values against their pattern or enum, and narrative values by D3's step 11 when they're re-resolved.
  - A row with an unknown field goes to the reader's issues or errors.
  - No number is ever read from a narrative value.

### The controls `matrix_row` (ruled at W3, 2026-11-23, from lane D's T037 question)

`matrix_row` is one finding's row of `compensating-controls.md` §2 (K8, R-34). The agent writes it in its part, the renderer checks and fills it (ADR-050 D2's cell table) and §7 persists it. The planner then copies it into an UNCHANGED unit's row, and the agent copies it back. One form serves every step. `parse_controls_assessment_inputs` returns it as written, so the reader needs no change.

- **Cells, in this order:** `Threat ID | CF | Component | MAESTRO Layer | Threat | Inherent Score | Inherent Severity | Control Status | Control Category | Residual Score | Residual Severity`. It is K8's §2 header, which the 1.1 template writes (T060), and the order of lane D's example and lane P's fixtures.
- **Pipes.** The row is written as a GFM table line: `| ` before the first cell, ` | ` between cells and ` |` after the last, with no `|` inside a cell. The renderer reads a row with or without the outer pipes: it strips the line's edge whitespace, drops one leading and one trailing `|` where present, and splits on raw `|`. A count other than 11 cells rejects the item (D2). Step 9 counts them with `tachi_parts.matrix_row_cells` (above). Only `|` splits a row, so a line break inside one isn't refused. The renderer writes it as `&#10;`, so the row stays one line in §2 and §7, and it reads back with the same cells (T064's SA-17, a T080 note).
- **Cell values.**
  - **Threat ID:** the finding's ID. It must pass the allow-list and canonicalize to the item's `finding_id`, or the item is rejected (D2).
  - **Component:** the unit row's component, checked against the input (D2). **Threat:** model text, under NFR-10 only (D2).
  - **MAESTRO Layer:** the finding's layer as the input records it, or `Unclassified`. It is checked against the value that the controls SARIF writes as `maestro-layer` (`sarif-result.md`), by layer code (`L1` to `L7`), with `Unclassified` matching only itself. A value with no code is compared as written.
  - **Control Status:** `Control Found`, `Partial Control` or `No Control Found`, the display form of `control_status`, checked through `classify_control_status` (D2).
  - **Control Category:** the display name of `control_category`, as `control-categories.md` heads it: `Authentication`, `Input Validation`, `Rate Limiting`, `Encryption`, `Logging/Audit`, `CSRF Protection`, `CSP/Security Headers` or `Access Control`. The slug itself, such as `input-validation`, names the same value, so it isn't flagged.
  - **The four computed cells:** exactly `{{score:inherent}}`, `{{band:inherent}}`, `{{score:residual}}` and `{{band:residual}}`.
  - A mismatch in Component, MAESTRO Layer, Control Status or Control Category is flagged, never rejected, and the SARIF and every total follow the structured value (D2).
    - **Ruled at W3 (2026-11-23, from T056 and T059).** The flag is `input:<field>:sources-disagree` (the controls vocabulary, above).
    - §2 shows the cell as the agent wrote it, escaped, because R-34 keeps §2 model-authored in PR 1 and FR-K8.1's follow-up turns the check into a fill.
    - §3 to §6 and the from-disk checks follow the structured value, as the SARIF does.
- **`CF` is the renderer's cell, and it isn't counted.** The renderer fills it by column position from the accepted `carried_forward` (`CF` or `—`), and never counts it as an overwrite. The judgment is `carried_forward` itself, and the renderer already records a cleared one with its reason (D2). So a row copied from a run in which the finding was fresh holds `—` and shows `CF`, with no overwrite. The overwrite count covers only the four computed cells. It is the stage record's `counts.cell_overwrites`, ruled at W3 (`part-files.md`).
- **What §7 persists:** the row in this form, rebuilt from its 11 cells. The four computed cells hold their slot tokens, never the numbers §2 shows, and `CF` holds the value §2 shows. Every other cell is kept as the part wrote it. So a carried row is copied, read and checked with no overwrite (T056), whatever its first run put in those cells.
