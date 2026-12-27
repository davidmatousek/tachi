# Data Model: No New Finding Is Filed Under an Old One

No schema version changes. The full rules are in [`contracts/idmap-check.md`](contracts/idmap-check.md).

| Entity | File | Before | After |
|---|---|---|---|
| ID map | `.tachi-build/idmap.json` (`tachi.idmap/1`) | an entry is `ID`, `=ID`, `~ID` or `>ID` | an entry is `ID`. The other forms still load, and are refused by rule 1 |
| Refusal | stdout of `plan --stage threats-md` | - | `{status: "refused", problems: [{rule, value, dispatch, position}]}`, never stored |
| Baseline listing | stdout of `baseline-index` | ten keys | nine: `location_key` goes |
| Note | `advisories` in the hand-off and the stage record | three codes | four: `architecture:unchanged` is added |

## Where each open finding comes from

| Source | Status | Its ID is in |
|---|---|---|
| A finding of a `complete` record | NEW | the map, once |
| A carried finding that this run doesn't resolve | UNCHANGED or UPDATED | `checked.json`'s `outcomes` |
| An `AGP-` finding that code planned | NEW | `agp.json`'s `new` |

Each open finding has exactly one source, and each source's finding is open. That is rule 4.

## The life of a map

```mermaid
stateDiagram-v2
  [*] --> Written: the orchestrator writes it after Section 4a
  Written --> Accepted: plan finds no problem, exit 0
  Written --> Refused: plan finds a problem, exit 3
  Refused --> Written: repair, at most twice
  Refused --> RunFailed: third refusal
  Accepted --> Proven: the check after the join finds no problem
  Accepted --> RunFailed: the check finds one, exit 4
```
