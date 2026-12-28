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

---

*Sections 1 to 3 end above this rule. Everything before the blank line that precedes it is byte for byte the frozen contract (`79919ccb…943e`), and a test compares it. What follows was added after the measurement, and nothing below changes what the agent reads or writes.*

## 4. The files

Under `{out}/.tachi-build/threat-model/<plan_id>/links/`. No other file is allowed there.

| File | Written by | Schema | At most |
|---|---|---|---|
| `plan.json` | `link-plan` | `tachi.links-plan/1` | 4 MiB |
| `inputs/links-NNN.json` | `link-plan` | `tachi.links-input/1` | 1 MiB |
| `returns/links-NNN.json`, and `.retry.json` for the retry | the command, one Write each | `tachi.links-return/1` | 256 KiB |
| `checked.json` | `link-check` | `tachi.links-checked/1` | 4 MiB |

**`plan.json`:** `schema`, `threats_sha256` (of `threats.md` without its links, section 7), `new` (the number of NEW findings), `batches` (each with `batch` and `new`, its IDs) and `over_cap` (the IDs of groups past the 16th batch).

**`checked.json`:** `schema`, `threats_sha256`, `new`, `links` (each with `new` and `may_repeat`), `dropped` (each with `batch`, `rule` and `new`, which is `null` when the ID isn't well formed) and `unchecked` (IDs).

**A return** is the text between the fences of the reply's last fenced block, copied as it stands. A batch whose agent failed, or whose reply has no fenced block, has no file.

## 5. The commands

All three are subcommands of `scripts/tachi-stage.py` and take `--out '{output_dir}' --plan {plan_id}`. They print one JSON object with counts, rule names, batch names and prompts, and never a finding's text.

| Command | What it does | Prints | Exit |
|---|---|---|---|
| `link-plan` | Reads `threats.md`, forms the groups and writes `plan.json` and the inputs. Without a baseline, without a NEW finding or without a group that has both kinds, it writes no input | `state` (`planned`, `nothing-to-compare`, `no-new`, `no-baseline`), `dispatches` (each with `batch`, `agent_type`, `prompt`), `new`, `over_cap` | 0 |
| `link-check` | Validates each return. When a batch has no valid return and no retry file, it writes nothing and lists the batch. With `--final`, such a batch counts as not checked. Then it writes `checked.json` | `retry` (as `dispatches`), `links`, `dropped` (a count for each rule), `not_checked` | 0, or 3 when `retry` isn't empty |
| `link-apply` | Writes the links into `threats.md` (section 7). With `--none`, it writes the line for a total failure instead | `state` (`written`, `unchanged`, `none`), `links`, `new` | 0 |

Each exits 1 or 2 on a missing or refused input, as the other subcommands do. When there was at least one batch and, at the end, no NEW finding has an answer, `link-check` reports a total failure (spec S-3): exit 1, and no `checked.json`. With no batch at all it writes a `checked.json` with no links, and exits 0.

**The command's step** (Step 2.7a of `/tachi.threat-model`, in the main session):

1. `link-plan`. On `no-baseline` or `no-new`, go on to Step 2.8. On `nothing-to-compare`, go to item 4.
2. Dispatch each entry of `dispatches` in one message: `subagent_type` is its `agent_type`, `description` its `batch`, and the prompt its `prompt`, character for character. As each returns, write its return file, once.
3. `link-check`. On exit 3, dispatch the batches in `retry` once more, write each to `returns/<batch>.retry.json`, and run `link-check --final`.
4. `link-check --final` if it hasn't run, then `link-apply`.
5. **On any other exit of any of these, or when the agent can't be started:** start no other agent in its place and don't do its work. Print the error, run `link-apply --none`, and go on to Step 2.8, whatever that exits. This step never goes to Step F.

## 6. The rules

One function, `link_problems(entries, findings)` in `scripts/tachi_parts.py`, reads no file. `findings` gives each open finding's category table, component and status. It returns the valid links and the dropped entries. `link-check`, `check-threat-model.py` and `generate-threats-sarif.py` call it.

| Rule | Dropped when |
|---|---|
| `bad-id` | Either ID isn't a well-formed finding ID in its canonical form |
| `source` | `new` isn't a NEW finding of this run, or is an `AGP-` finding. In `link-check`, also when it isn't in the batch |
| `target` | `may_repeat` isn't an open carried finding |
| `other-group` | The two aren't in one category table and on one component (letter case and runs of spaces ignored) |
| `second-link` | `new` was already answered. The first entry stands |

An entry with `may_repeat` `null` is an answer without a link, and only `bad-id`, `source` and `second-link` apply to it. A finding of the batch with no entry is not checked. A finding whose link was dropped is checked, and has no link.

A return is invalid as a whole when it doesn't load, has another schema, batch or key, or breaks a guard of ADR-050 D3. That batch is retried.

## 7. In `threats.md`

**The split line** is a paragraph directly under the Finding Lifecycle table, before the joiner's notes.

| State | Text |
|---|---|
| Compared, or nothing to compare | `Of the {n} NEW findings, {x} may repeat a carried finding and {y} have no link.` |
| Some not checked | `Of the {n} NEW findings, {x} may repeat a carried finding, {y} have no link, and {z} weren't checked.` |
| Total failure | `Links were not proposed in this run, so any of the {n} NEW findings may repeat a carried one.` |

With one NEW finding: `The one NEW finding may repeat a carried finding.`, `… has no link.`, `… wasn't checked.`, or `Links were not proposed in this run, so the one NEW finding may repeat a carried one.`

**The table** is a block between the joiner's notes and `### Baseline Reference`, only when there is a link:

```markdown
### Possible Repeats

A link is a suggestion. The NEW finding stays a finding of its own, with its own alert. It may add an attack path, a weakness or a component, so read both.

| NEW finding | May repeat | Component | Category |
|-------------|------------|-----------|----------|
| S-21 | S-10 | API Gateway | Spoofing |
```

- Rows are in numeric ID order of the NEW finding. IDs are in Section 7's spelling. Component and category come from the report, through the joiner's cell escape.
- The first header is never `ID`: a table that opens with `ID` and has a Component column is read as a finding table.
- `links_block(text)` in `tachi_parts.py` is the one reader, and `without_links(text)` the one remover. Section 8 up to `### Baseline Reference` holds only text that code writes, so both match the exact forms above and nothing else.
- **Before it writes,** `link-apply` checks in memory that `without_links(new) == without_links(old)`, that this equals the bytes that `checked.json` was made from (`threats_sha256`), and that `links_block(new)` equals the checked links. It then replaces the file in one step, and reads it back. On any difference the file stays as it was, or is put back, and it exits 1.
- A second run on the same `checked.json` changes no byte.

## 8. The events

`check-threat-model.py` writes them to `provenance.json`, as it does the other events. It works from `threats.md` and `checked.json`, so a step that was skipped is reported too.

| Code | Kind | When |
|---|---|---|
| `links:not-proposed` | warning | A baseline run with a NEW finding has no split line, or the line for a total failure |
| `links:mismatch` | warning | The block isn't the rendering of `checked.json`, or a row breaks a rule of section 6 |
| `links:dropped` | note | At least one entry was dropped. Its detail gives the count for each rule |
| `links:unchecked` | note | At least one finding wasn't checked. Its detail gives the count |

The two warnings go before F-488's four in their closed list, because a test pins those as the last. No event changes an exit code other than 0 to 5.

## 9. The threat report and the SARIF

- **`threat-report.md`:** the split line stands under the Lifecycle Breakdown table, and the `### Possible Repeats` block before `### Baseline Reference`, both from `links_block`. When there is a split line, the report's input digest gains a `links` source. Without one, the digest is what it was.
- **`threats.sarif`:** a linked NEW result gains `"may-repeat": "S-10"`, in Section 7's spelling, after `baseline-run-id` and before the `correlation-*` keys. A row that breaks a rule is ignored. The key joins the closed lists in `sarif-specification.md`, `sarif-identity-shared.md` (its table of properties; the identity rules don't change) and the SARIF template.

## 10. Texts that change with this contract

- **ADR-050**, amended in place: D1 (the seventh surface, in the PM's wording, with surface 5's exception and every other "six surfaces" in the same commit), D3 (the layout), D4 (the step table, row 2's exceptions and the declared paths), D6 (the pass and its bounds), D7/D8 (the property), D12 (the events), D15 (the schemas), and the Known limitations (repeats are linked, not removed; the step has no time limit, in the entry on unbounded stages). **ADR-018** gets a note.
- **Earlier contracts** that tests read: `specs/374-*/contracts/part-files.md` (the run grammar, the hand-off's codes) and `specs/488-*/contracts/pr2-detection.md` (the closed values), each with a dated note.
- **The roster** (`agent-roster-shared.md`): 22 agents, the new helper's row, and rule 3's one exception, with no stand-in for the agent (spec S-9).

**The PM's wording for D1's list** (2026-12-28):

> 7. Section 8's links block: the split line under the Finding Lifecycle table and the `### Possible Repeats` table, from the run's checked links and its own rows (Feature 511). The link step writes it after the join, not the joiner. It is on baseline runs only. Of an agent's reply it holds nothing but finding IDs that passed the link rules.

Surface 5 gains "except the links block's split line (7)".
