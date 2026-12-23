# Rulings made while building PR 1 (W0 and W1, 2026-12-22)

The architect's rulings are in `contracts/pr1-scoring.md` ("W0 rulings") and the ADRs. This file holds what the PM confirmed, and the lines that T041's release notes must carry because of it.

## Confirmed by the PM

| # | Point | Ruling |
|---|---|---|
| 1 | Two flags that S-3 didn't list: `corrected:composite_score:trust-or-flows-differ` and `corrected:severity_band:trust-or-flows-differ` | Confirmed (US-4 #8) |
| 2 | A non-canonical trust label is shown in Section 3 only, never in Scoring Inputs, whose level is a closed value that the next run reads | Confirmed; replaces half of the PM's W-8 |
| 3 | A peer that copies its primary's assessment doesn't carry the category-default flag | Confirmed |
| 4 | `compound-trust-label`'s successor is `rule-not-applied`: only findings without stored counts carried it | Corrected in the spec, the contract, ADR-050 and T041 |
| 5 | A peer known only from a legacy `threats.sarif` reference is scored on that reference's own text. With no threat text, the planner stops with exit 2 and names it | Confirmed |

## Lines for T041, beside its own list

- Both `trust-or-flows-differ` strings, and how they differ from `rule-change`: `rule-change` means that tachi changed; `trust-or-flows-differ` means that the component's trust level or flows differ from the baseline's. After an unrelated edit, that difference may be only the model's reading.
- The trust label is shown in Section 3's Reachability block, on a run that resolved it: a fresh row, a copied peer or a recomputed carried row. A row that is only carried shows its level without the label.
- "The category-default flag shows only on the run that assessed the finding, and only on the finding that the scorer assessed. A same-category peer that takes its primary's assessment isn't flagged: look at the primary that its Correlation Group line names." Don't quote FR-2's 39% as the rate to expect: it counts copied peers and carried findings too.
- "If a run folder has only `threats.sarif`, a grouped finding in a different category from its primary is now scored on its own threat text, not given its primary's score. If the file holds no threat text for it, `/tachi.risk-score` stops before any scoring and names it: restore `threats.md`, or regenerate it with `/tachi.threat-model`."
- "The word 'trust' on its own no longer makes a zone Trusted: 'High trust zone' was read as Trusted and is now Semi-Trusted, which can raise its findings' reachability. If you mean Trusted, label the zone `Trusted`."

# Rulings made in W2 (2026-12-22)

The architect's P1 rulings are in the contract ("P1 rulings") and in `checkpoint-pr1.md`. The PM confirmed what users see:

| # | Point | Ruling |
|---|---|---|
| 6 | A carried finding whose component moved to another trust zone takes that zone. A later run needs a changed line that names the component or a flow neighbour. The first run after an upgrade doesn't, and its flag is `trust-rule` | Confirmed: FR-5.3 already promises it |
| 7 | The architecture comparison reports a moved line with every line that it passed | Confirmed. In PR 2 it can make more candidates, so T046 weighs it against FR-15's cap |
| 8 | The printed `--rescore` command names the input folder, adds `--output-dir` when needed, and quotes folders | Confirmed |
| 9 | "Temperature 0" is dropped from every report | Confirmed: tachi doesn't set one |

The architect then ruled that a renamed zone counts as a move, and that a component listed in two zones hasn't moved while the stored zone still lists it. The draft release notes say both.
