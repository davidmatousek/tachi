# Data Model: Scoring and Delta Rules (Feature 488)

Entities from the spec's "Key Entities", with their fields, rules and state. The contracts hold the exact formats: [pr1-scoring.md](contracts/pr1-scoring.md) and [pr2-detection.md](contracts/pr2-detection.md).

## PR 1

### TrustResolution
| Field | Type | Rule |
|---|---|---|
| `level` | `Trusted` \| `Semi-Trusted` \| `Untrusted` | Always set; no match gives `Semi-Trusted` |
| `matched` | ordered words | The keywords and qualifiers that counted |
| `rule` | `canonical` \| `keywords` \| `qualifier` \| `least-trusted` \| `no-match` | Says why |

### EntryPoint
| Field | Type | Rule |
|---|---|---|
| `component` | name | Its zone resolves to Trusted |
| `source` | name | An Untrusted zone's component, or an External Entity in no zone |
| `data` | text | Section 1's Data cell, for the reason line |

The effective level is Semi-Trusted, and reachability starts at 5.5.

### ArchitectureChange
| Field | Type | Rule |
|---|---|---|
| `state` | `unchanged` \| `changed` \| `unknown` | `unknown` counts as unchanged for scoring; a copy that is absent, refused, over 1 MiB or over 20,000 lines is `unknown` |
| `changed_lines` | line numbers | Compared after normalizing line endings and trailing whitespace and dropping lines with no letter or digit; anchored on the lines that stand once in each copy, so a moved line counts with the lines it passed (contract §5) |
| `named` | line → component names | Whole-word, casefolded; names of ≤2 characters ignored |

### Carried score row (`risk-scores.md` §6 Scoring Inputs, schema 1.1)

| Field | Change |
|---|---|
| `score_bounds` | No longer written. Read from older baselines only to tell `bound-removed` from a vector error |
| `reachability.trust_level` | Now the **effective** level: after the resolver and the raise |
| `reachability.raised_by` | **New**, optional: the raising flow's source, 1 to 200 characters, screened for forbidden characters |

`BaselineRow` (in memory) gains `persisted_flags`, which holds only the baseline's `borrowed-primary=<ID>` and `rule-not-applied` flags, and `raised_by`.

**Run-level marker:** `<!-- tachi-scoring-rules: 2 -->`, immediately before the stamp. A value of `SCORING_RULES` (2) or higher means the baseline was written under these rules; absent, malformed or lower means before.

**State of a carried row across runs:**

```
pre-marker baseline ──(first run on PR 1's build)──> corrected once, flagged with the cause, level stored, marker written
marker baseline ──(architecture unchanged or unknown)──> carried as stored, no flag except persistent ones
marker baseline ──(changed, names component or neighbour, level/flows differ)──> recomputed, trust-or-flows-differ
carried row in --rescore ──(scored fresh)──> status stays UNCHANGED; governed with band_change "corrected" if the band moved; override:cvss_base:rescored once
```

The persistent flags are `rule-not-applied` and `borrowed-primary=<ID>`. They appear on every run: the first is read back from the baseline, and the second follows from the missing counts.

**A re-scored row (`--rescore`)** keeps its ID, alert, owner and overrides. Its review date counts from the original scoring date with the new band's SLA when the band moved, and is kept when it holds (contracts/pr1-scoring.md §10).

### Flag
`kind:field:cause`, as the closed vocabulary lists (contracts/pr1-scoring.md §1). At most one per kind and field, by the precedence error > rule change > architecture difference.

## PR 2

### Inventory (`tachi.phase1-inventory/2`)
- Components: `name`, `dfd_type`, `description`. **No layer.**
- Data flows: unchanged.
- Trust zones: `name`, `components`, **`trust_level`** (the label as written).

### LayerAssignment (`phase1/layers.json`, `tachi.layers/1`)
| Field | Rule |
|---|---|
| `name` | An inventory component |
| `layer` | `L1` to `L7` or `Unclassified` |
| `keyword` | The keyword that decided it, or `""` when `rule` is `none` |
| `rule` | `name` \| `type-description` \| `none` |

This is the one stored layer source during the run. After the run, it is Section 1's components table. A file whose table has no layer column keeps the finding-level reading (contracts/pr2-detection.md §6).

### PatternAssignment
A finding ID → one pattern token or `none`, from the rules module at the join. The tokens are `agent_collusion`, `emergent_behavior`, `temporal_attack`, `trust_exploitation`, `communication_vulnerability`, `resource_competition` and `multiple`.

### AgpPlan (`phase1/agp.json`, `tachi.agp-plan/1`)
Written by `tachi-stage.py layers` after Phase 1 (M-6); read by the orchestrator, `reassess-plan` and the joiner (pinned).

| Field | Rule |
|---|---|
| `new` | `{id, pattern}`, with IDs above the baseline's highest `AGP-`. `related` is computed by the joiner at the join, not stored here |
| `cells` | New ID → its cells (component, threat, likelihood, impact, risk level, mitigation, `"owasp_reference": "<the pattern template's token>"`) from the pattern's generation template, rated MEDIUM, MEDIUM and Medium. The orchestrator copies them; the joiner checks them before appending the `Related:` line |
| `kept` | Carried `AGP-` IDs whose conditions still hold |
| `resolved` | `{id, cause, condition}`, with cause `rule-change` or `architecture-change`, and the first condition that fails |
| `baseline_sha256`, `facts` | The baseline's digest, and the architecture comparison's state with its first changed lines (contracts/pr2-detection.md §3, §11) |

### Candidate
| Field | Rule |
|---|---|
| `finding_id` | A carried, non-`AGP-` finding whose component isn't `removed` (contracts/pr2-detection.md §5) |
| `component` | Its component's name in this run (after a rename), or the baseline's where this run has no such component |
| `route` | One agent (P-6) |
| `why` | `name-in-changed-line` \| `type` \| `trust-level` \| `flow-neighbours` |
| `lines` | The changed lines that name its component or a flow neighbour; may be empty |

### Verdict (the parsed `text` of `reassess/returns/<route>.json`, `tachi.verdicts/1`)
| Field | Rule |
|---|---|
| `verdict` | `unchanged` \| `changed` \| `no-longer-applies` |
| `fields` | Only `threat`, `likelihood`, `impact` and `mitigation` (for `changed`); threat and mitigation at most 600 characters each |
| `reason` | At most 300 characters |
| `cause` | Required for `no-longer-applies`: `{lines, note}`, `lines` a subset of the candidate's `lines` (non-empty when that is), `note` at most 200 characters |

Each verdict is validated on its own; a bad one makes only its candidate unassessed (`invalid`).

### Outcome (`reassess/checked.json`, one per baseline open finding)
`unchanged` \| `updated` \| `resolved:verdict` \| `resolved:component-removed` \| `resolved:agp-conditions`, each with `component` (this run's name). Code decides; the orchestrator writes by reference; the joiner proves it (contracts/pr2-detection.md §7a).

**A carried finding's delta status in PR 2:**

```
not a candidate ─────────────────────────────> UNCHANGED
component removed (contracts §5), no rename match ──────────> RESOLVED (resolved:component-removed, listed)
candidate ── verdict unchanged ──────────────> UNCHANGED (new component name if renamed)
candidate ── verdict changed ────────────────> UPDATED (risk level recomputed; new component name if renamed; scorer re-scores)
candidate ── verdict no-longer-applies ──────> RESOLVED (§4c, listed)
candidate ── cap / failed / timed out / invalid ─> UNCHANGED (new component name if renamed) + warning + §8 line
carried AGP- ── conditions fail ─────────────> RESOLVED (cause rule-change or architecture-change, listed)
```

A Phase 2 `=` or `~` disposition onto a carried target never changes its status; only `checked.json` does.

### Advisory
An entry `{code, detail}` in the optional `advisories` key of the provenance hand-off and the stage record. Codes are closed: `ADVISORY_CODES = ("likelihood-calibration", "reassess:lowered", "reassess:resolved")`. They are printed under "Notes" in the command's closing summary and never affect the status or exit code.
