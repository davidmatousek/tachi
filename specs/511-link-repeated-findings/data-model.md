# Data Model: Feature 511

The field lists, size limits and rules are in [`contracts/links.md`](contracts/links.md). This page shows how the pieces relate.

| Entity | Where | Key | Relationships |
|---|---|---|---|
| Finding | `threats.md`, category tables and Section 7 | canonical ID | Belongs to one category table and one component. Is NEW or carried |
| Group | not stored | component (folded) + category table | Has at least one eligible NEW and one open carried finding |
| Batch | `links/plan.json`, `links/inputs/` | `links-NNN` | Holds whole groups. At most 16 |
| Return | `links/returns/` | batch, first or retry | Answers for each NEW finding of its batch |
| Checked links | `links/checked.json` | `threats_sha256` | Links, dropped entries, unchecked IDs |
| Links block | `threats.md`, Section 8 | none | Rendered from checked links. Read by the threat report, the SARIF and the check |

## Where a NEW finding ends up

```mermaid
stateDiagram-v2
  [*] --> Eligible: agent finding, with a carried finding in its group
  [*] --> NoLink: AGP-, or no carried finding in its group
  Eligible --> NotChecked: past the 16th batch
  Eligible --> Asked: in a batch
  Asked --> NotChecked: no valid return twice, or left out of the reply
  Asked --> NoLink: answered null, or its link was dropped
  Asked --> Linked: a valid link
```

Linked + no link + not checked = the NEW count, always.

## Invariants

1. A finding's row, ID, status and rating are the same before and after.
2. `without_links(threats.md)` is the same bytes before and after.
3. A link's two findings share a category table and a component, the source is NEW and the target is carried.
4. A NEW finding is the source of at most one link. A carried finding can be the target of several.
5. Nothing that an agent wrote is printed or stored in an output, except an ID that passed the rules.
