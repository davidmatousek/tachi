# Data Model: Feature 503

One new file kind. Its rules are in [`contracts/wave-wait.md`](contracts/wave-wait.md), sections 2 and 3.

## Wave start

`{out}/.tachi-build/threat-model/<plan_id>/waves/<name>.json`

| Key | Type | Rule |
|---|---|---|
| `schema` | string | `tachi.wave-start/1` |
| `name` | string | the file's stem: a dispatch ID, `reassess-<route>` or `reassess-<route>.retry` |
| `started_ms` | integer, 0 or more | the system clock of contract section 3, in whole milliseconds. No date: it has meaning only on this machine, since its last start |

Written by the first watch call that runs and finds the dispatch pending, and never rewritten unless the computer was restarted. Kept with the run, like every plan directory.

## Watch answer (stdout)

| `status` | Exit | `pending` |
|---|---|---|
| `done` | 0 | `[]` |
| `waiting` (new) | 0 | the names with no file, in argument order |
| `timed-out` | 3 | the same |

## A dispatch, as the watch sees it

```mermaid
stateDiagram-v2
  [*] --> Running: Agent call, in the background
  Running --> Started: first watch call that runs writes its start
  Running --> Recorded: its return is recorded before any watch ran
  Started --> Recorded: its return is recorded between two slices
  Started --> TimedOut: the deadline passed and no return is held
  Recorded --> [*]
  TimedOut --> [*]: a late return changes nothing
```

## Unchanged

The dispatch record (`tachi.dispatch-record/1`), the return file (`tachi.reassess-return/1`), the brief, the ID map, the stage records and every report.
