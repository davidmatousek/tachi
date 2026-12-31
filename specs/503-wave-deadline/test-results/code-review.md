# Code Review: Feature 503 (T018)

**Reviewed**: `git diff adf5f5c4..331fb74e` · **Contract**: `contracts/wave-wait.md` · **Date**: 2026-12-31
**Verdict**: APPROVED_WITH_CONCERNS. 0 CRITICAL, 0 HIGH, 2 MEDIUM, 7 LOW.

The shipped scripts follow the contract, and I found no fault in them that breaks a deadline. Both MEDIUM findings are gaps in the tests.

## Findings

### MEDIUM

**CR-1. The text pins pass on a wait that has lost its meaning.** `tests/scripts/test_contract_text_374.py:1562-1573` and `:4215`
The bold words and their order are pinned well. The words between them are mostly matched as short substrings, or not at all. Each of these edits left both contract-text modules green (653 passed):

| Edit that passed | Why |
|---|---|
| "**`waiting`:** end your turn, and never call the watch again." | line 1562 looks only for "call the watch again" |
| "**`done`:** ignore it until the wave is over." | line 1563 looks only for "the wave is over" |
| "take these steps in this order" becomes "Take any of these steps when you like" | not pinned |
| "Until then, ... **you may end your turn**, but don't call `SubagentHandback`" | line 1572 stops before "don't end your turn" |
| Failed watch: "**When every agent has returned**, reply with ..." in place of "Reply at once with" | not pinned in the bullet of the one exit that doesn't wait |
| "Never leave the option out, **except in `claude -p`**" | the pin ends at "out" |
| "`<dispatch_ids>` is **one** dispatch of the wave" | not pinned |
| Step 2 "but **never an Agent call**" | not pinned |
| Command: "**All** of it is part of this run", "If it comes **at any time**, answer", and the sentence "If you are working on something else by then, go on with that." deleted | not pinned |

*Failure*: a later tightening of the text turns `waiting` into the end of a turn, which is #503 again, and CI stays green.
*Smallest fix*: compare the whole string for the two short bullets (`answers["`waiting`:"] == " call the watch again."`, and the same for `done`). Add whole-sentence pins for "take these steps in this order:", "don't end your turn and don't call `SubagentHandback`", "Reply at once with `TACHI THREAT MODEL FAILED:`", "Never leave the option out: some kinds of session", "`<dispatch_ids>` is every dispatch of the wave", step 2's sentence, and the command's "None of it is part of this run" and "If it comes after the run's summary or error, and you have started nothing else since".

**CR-2. No test holds the rule that the deadline is the *earliest* start.** `scripts/tachi-stage.py:3494`, `tests/scripts/test_wave_wait.py` rule 2
With `max(starts...)` in place of `min(starts...)`, all 158 cases of `test_wave_wait.py` pass, and so do the 59 watch cases of `test_tachi_stage.py` and `test_reassessment_pass.py`. In every case that reaches a deadline, the names still pending share one start.
*Failure*: with `max`, a call that adds a name moves the deadline of the names before it, which contract section 2 rules out.
*Smallest fix* (tried in the clone: passes on the code, and fails for all three kinds of wave with `max`):

```python
def test_a_name_added_later_does_not_move_the_deadline(wave, clock):
    earlier, later = wave.names[:2]
    wave.call([earlier])
    clock.now = clock.start + 1000
    assert wave.until_over([earlier, later]) == timed_out([earlier, later])
    assert clock.elapsed == wave.seconds
```

### LOW

**CR-3. Rule 8's test can go red on a stalled runner.** `tests/scripts/test_wave_wait.py:477`, `:505`
The first process must answer `waiting` with a 2-second deadline. If it is held for 2 s between its clock reading and the end of its 0.1 s slice (a slow `fsync`, or a paused macOS runner), it answers `timed-out`, exit 3. I reproduced that by stopping the process for 2.2 s. Six ordinary runs at a load average of 30 to 40 passed, so it is unlikely, but one red run costs the full matrix.
*Smallest fix* (tried in the clone): leave `WATCH_SECONDS` at 5400 in the first copy, and lower it to 2 after the `time.sleep(2.1)`, before the second process. It still catches a clock that starts at zero in each process.

**CR-4. Two overlapping calls can rewrite a start.** `scripts/tachi-stage.py:3436`
The read and the write aren't one step. Six calls started together on one wave left two different starts, 6 ms apart, where contract section 2 says that a start is never rewritten. The deadline moves by the length of that window only, and the orchestrator makes one call at a time.
*Smallest fix*: none in code. One sentence in contract section 2 that overlapping first calls can differ by that much.

**CR-5. A `waves/` directory that vanishes restarts the deadline without a word.** `scripts/tachi-stage.py:3436`
With the plan's directory there and `waves/` removed during a wave, the next call writes new starts and answers `waiting`. A removed `{out}` or `.tachi-build/` is exit 2, as it should be. Nothing in tachi removes `waves/`.
*Smallest fix*: accept it, and say so in contract section 2.

**CR-6. A damaged or linked `current.json` is reported as absent.** `scripts/tachi-stage.py:3429`
`_current_plan` returns None for every fault, so the message is "there is no run-level plan under ..." with the remedy "correct --out". The exit code is right, and the reader is sent to the wrong place.
*Smallest fix*: "there is no usable run-level plan under %s".

**CR-7. Two edges of the start's value are unpinned.** `tests/scripts/test_wave_wait.py` rules 1 and 7
Two mutations survive: a start cut to whole seconds (`int(now) * 1000`), and a start up to a minute later than now kept as it is. The fake clock holds only whole seconds, and the later start in the test is 10^12.
*Smallest fix*: start the fake clock at 1000.25 and expect 1000250, and plant `now + 1` ms in the later-start case.

**CR-8. A third fake clock.** `tests/scripts/test_wave_wait.py:38`
`Clock` repeats `WatchClock` (`tests/scripts/test_tachi_stage.py:8046`: sleep, runaway guard, `after`, `elapsed`), and `test_reassessment_pass.py:704` holds a third, though that module already imports from `test_tachi_stage`. This is the third instance under `code-economy.md` rung 2.
*Smallest fix*: import `WatchClock`. If the module should stay free of `test_tachi_stage.py` in the macOS job, leave it.

**CR-9. The one real check of Python 3.9's clock can skip without notice.** `tests/scripts/test_wave_wait.py:490`
On `f374-macos`, any failure of `/usr/bin/python3` (no command-line tools, for example) is skipped as "older than Python 3.9". The table test still covers the choice of clock.
*Smallest fix*: check once, at T021, that the job's log shows `[macos-python] PASSED`.

## Mutations

Run in a clone at 331fb74e, against `test_wave_wait.py`.

- **Killed (33)**, all five that the task names among them: a start rewritten on every call; the earliest start among all names given; the earliest among the names pending when the call began; `time.monotonic` alone; `waiting` at exit 3; the deadline checked before the last look; the slice's end checked before the deadline; a damaged start taken for none; an invalid start replaced; the name not compared; a later start kept; a restart that rewrites every start; the retry sharing the first start; starts for recorded names; `done` before the plan check; starts outside the plan; a write error not caught; the plan's link check and its directory check dropped; three wrong clock rows; `time.time` in the last clock row; `pending` sorted; either cut of the last sleep dropped; the slice measured too long; no first look; one start for the whole call; the clock not read again; each grammar change; a larger cap.
- **Survived, and a gap (3)**: the latest start (CR-2); whole seconds, and a later start kept for up to a minute (CR-7).
- **Survived, and harmless (2)**: the link check on `waves/` dropped, because the path guard refuses the link first; a start equal to now written again with the same value.
- **Text**: 19 edits, 4 caught and 15 not (CR-1). Two of the 15 only add a sentence that contradicts the text, which a pin can't be expected to catch.

## What I checked and found right

- **Across processes.** `/usr/bin/python3` 3.9.6 and the 3.9 virtual environment both have `CLOCK_UPTIME_RAW`, and their `time.monotonic()` starts near zero in each process. The stored start timed out in the second process on each.
- **Edges.** `started_ms` is cut down from the same reading that it is compared with, so a start of this call is never later than now. A deadline can come up to 1 ms early. Each sleep is above zero, and `done` beats both the deadline and the slice's end.
- **Files.** Every damaged form is exit 2 and stays as it was. A plan directory that can't be written is exit 2 with "Permission denied". Directories removed during a slice don't raise.
- **Python 3.9.** `test_wave_wait.py` passes on 3.9 and 3.11 (158 cases).
- **`--help`** says what a call does and what it writes.
- **The workflow.** The module is in `f374-offline`, `f374-py39-floor`, `f374-macos` and `paths:`, with the contract. Its other inputs match entries that are already there.
- **Economy.** The scripts reuse `read_document`, `_write_document`, `_make_directory`, `_current_plan` and `id_matches`. Nothing in them needs to go.

Not repeated here: the two items already on the fix list (`docs/architecture/01_system_design/README.md:4147`, and the "Tests" line in `module-signatures.md`).

## Round 2

**Read**: `git diff 331fb74e..18e57f86`, the architect's and security's wording included. **Run** in a scratch clone at 18e57f86: `test_wave_wait.py`, `test_contract_text_374.py` and `test_contract_text_488.py`, 818 passed and 1 skipped (a retired rule map, not this feature's), on Python 3.11 and on 3.9.

| Finding | State | Evidence |
|---|---|---|
| CR-1 | **Closed** | I replayed all 15 surviving text edits, one of them on its new wording. 13 now fail. The two left are an added sentence outside the quoted paragraphs, and "waiting" missing from the brief reference's summary, which points to the Dispatch section for the rule |
| CR-2 | **Closed** | `max` fails `test_a_name_added_later_does_not_move_the_deadline` |
| CR-3 | **Closed** | The first process runs with 5,400 seconds, so a stall can't time it out |
| CR-4 | **Closed** | Contract section 2 says it |
| CR-5 | **Closed** | Contract section 2 says it |
| CR-6 | **Closed** | "no usable run-level plan" |
| CR-7 | **Closed** | Whole seconds, and a start up to a minute ahead, both fail |
| CR-8 | **Closed, accepted** | The reason given is the exception that I named |
| CR-9 | **Open until T021** | Check that the `f374-macos` log shows `[macos-python] PASSED` |

The five mutations that the task names were run again and are still killed.

### New, both LOW

**CR-10. The system design's `watch` row gives the pass the wrong deadline.** `docs/architecture/01_system_design/README.md:4079`, and its mirror under the test fixtures
The row now covers the re-assessment pass, but still says `timed-out` comes "once `WATCH_SECONDS` (5,400) have passed". The pass's deadline is `WATCH_SECONDS_REASSESS`, 1,800.
*Smallest fix*: "`WATCH_SECONDS` (5,400), or `WATCH_SECONDS_REASSESS` (1,800) for the pass,".

**CR-11. The word-for-word test lets a sentence be added to the end of a quoted line.** `tests/scripts/test_contract_text_374.py`, `test_the_shipped_wait_is_the_contracts_word_for_word`
It looks for each quoted line inside the shipped text. "**`waiting`:** call the watch again. After ten calls, end your turn." passes.
*Smallest fix*: for section 4, count whole lines (`shipped.splitlines().count(line) == 1`). All 15 lines match that way today. The command's two paragraphs sit inside longer lines and stay as they are.

**Verdict**: APPROVED. No CRITICAL, HIGH or MEDIUM finding is open. CR-10 and CR-11 don't block, and CR-9 is a look at a log.
