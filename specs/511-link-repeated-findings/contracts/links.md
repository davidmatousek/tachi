# Contract: the link stage's files (`tachi.links-*/1`)

Sections 1 to 3 are fixed before the spike starts, because the spike measures them (PRD-511 §5, FR-13). A change to them after the freeze is a change to the measured text, and scores it again (TW-RESCORE).

## 1. The input: `tachi.links-input/1`

One file a batch, written by code. The agent reads it and nothing else.

```json
{
  "schema": "tachi.links-input/1",
  "batch": "links-001",
  "groups": [
    {
      "component": "API Gateway",
      "category": "spoofing",
      "new": [{"id": "S-21", "threat": "..."}],
      "carried": [{"id": "S-10", "threat": "..."}]
    }
  ]
}
```

| Key | Value |
|---|---|
| `batch` | `links-` and three digits, equal to the file's name without `.json` |
| `groups` | Whole groups, never split. A group is one component and one of the eight category tables. It has at least one NEW and one carried finding |
| `component` | The component's name, as this run's table spells it |
| `category` | The table's key: `spoofing`, `tampering`, `repudiation`, `information_disclosure`, `denial_of_service`, `elevation_of_privilege`, `agentic` or `llm` |
| `new` | The group's NEW findings, `AGP-` left out, in numeric ID order |
| `carried` | The group's open carried findings (`UNCHANGED` or `UPDATED`), `AGP-` included, in numeric ID order |
| `id`, `threat` | The finding's ID and its threat cell, decoded. Nothing else of the row: no rating, status or mitigation (AR-2) |

**Batches.** Groups are ordered by the template's table order, then by the group's lowest NEW ID. A batch takes whole groups in that order until the next one would pass 40 NEW findings or 60,000 characters of threat text. A group that passes a limit alone is a batch of its own. At most 16 batches. Groups past the 16th batch are not checked.

## 2. The dispatch

The agent is `tachi-repeat-linker` (`.claude/agents/tachi/repeat-linker.md`), with `Read` only and `model: sonnet`. The prompt is one line, with the input's absolute path:

```
Read and follow the links input at {input_path}. Reply only as your instructions say.
```

## 3. The return: `tachi.links-return/1`

The reply is one fenced JSON block, then the line `DONE {batch}`.

```json
{
  "schema": "tachi.links-return/1",
  "batch": "links-001",
  "findings": [
    {"new": "S-21", "may_repeat": "S-10"},
    {"new": "S-22", "may_repeat": null}
  ]
}
```

`findings` names every NEW finding of the batch once. `may_repeat` is one carried ID of the same group, or `null`. The keys are closed. A NEW finding that the return leaves out counts as not checked.
