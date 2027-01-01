# Feature 503: is it ready?

**Yes, on 2026-12-31, once CI is green on the branch's last commit** (point 9, read on PR #521). Everything else holds. The limit is 2027-01-08 (M-5). The conditions come from PRD-503 sections 5 and 8, and from the spec. The merge and the release follow "ready" and aren't part of it.

## The conditions

| # | Condition | State | Evidence |
|---|---|---|---|
| 1 | SC-1: every kind of wave is bounded in `claude -p`, and the printed result is the run's own | **Holds** | 3 of 3 kinds in R1, and today's error in R2b. Both processes ended by themselves. One record came 53 s after its deadline: ruling 1. [`live-R1.md`](live-R1.md), [`live-R2.md`](live-R2.md), [`rulings.md`](rulings.md) |
| 2 | SC-2: the same in a terminal, and an ordinary run through the trees and the report | **Holds** | R2 printed today's error with 7 of 7 agents still held. R4 went through 25 trees and the report. [`live-R2.md`](live-R2.md), [`live-R4.md`](live-R4.md). The hold ended 916 s after the error, with 7 of 7 agents still held and nothing released |
| 3 | SC-3: no false timeout on the large system at maximum effort | **Holds** | 0. The longest wave took 552 s of 5,400. [`live-R3.md`](live-R3.md) |
| 4 | SC-4: the watch ran in every wave while agents were out | **Holds** | 20 of 20 waves in eight runs. O2's stray Agent call isn't a wave: ruling 2. [`rulings.md`](rulings.md) |
| 5 | SC-7: ordinary `claude -p` runs complete, with no early report | **Holds** | 3 of 3, one on the large system. All three orchestrators worked for more than 10 minutes. [`live-O.md`](live-O.md) |
| 6 | SC-5 and SC-6 are recorded and ruled on | **Holds** | SC-5: 37 of 37 replies. SC-6: about 8,500 tokens in R3, an estimate. [`rulings.md`](rulings.md) |
| 7 | The offline gates pass, with at least 80% coverage on new code | **Holds** | All four lists passed on `331fb74e`: 98.47% in total, `tachi-stage.py` 99.77%, `tachi_parts.py` 99.56%. The two main lists and the coverage gate passed again on `18e57f86`, with the reviews' fixes. One image test timed out there under load, and passed alone. [`gates.md`](gates.md) |
| 8 | Three reviews, with nothing HIGH open | **Holds** | Architect: approved in round 2. Code review: approved in round 2. Security: approved in round 4. No HIGH or MEDIUM finding is open. CR-9 is closed by the macOS log of `1808511d`. [`checkpoint.md`](checkpoint.md), [`code-review.md`](code-review.md), [`security-review.md`](security-review.md), [`rulings.md`](rulings.md) |
| 9 | CI is green on the final commit | **Read on the PR** | Green on `1808511d`, the commit that every live run used. Since then only the guide and this feature's records have changed: no script, agent, command, test or workflow. The commit that holds this file is the last one. A result can't be written into the commit that it is about, so its CI is read on PR #521 before the merge |
| 10 | FR-8: no live document gives the old wait | **Holds** | 362 live files searched. Two places were found and fixed, and what remains is right as it stands. [`gates.md`](gates.md). The guide's later edits concern Manual mode and how to end a hung `claude -p` run |
| 11 | FR-9: the notes hold its eight points | **Holds** | The table below. The gaps left are the release's version, its date and the generated Bug Fixes. [`release-notes.md`](../release-notes.md) |
| 12 | US-3: a fresh reader can answer from the notes and the guide alone | **Holds** (2026-12-31) | Nine of ten questions were answered in full, and one in part: neither text said what to do when a `claude -p` run hangs in a step with no limit. Both say it now. Three sentences that had to be read twice were reworded. The later edits weren't read by a fresh reader |
| 13 | Ready by 2027-01-08, within 1.6 eng-days (M-5) | **Holds** | 0.41 eng-days spent up to the rulings, and about 0.63 in all by plan. [`rulings.md`](rulings.md) |
| 14 | One PR, released alone as a patch | **Holds so far** | PR #521, titled `fix(503):`, holds all of `main` and has no conflict. Since v4.48.10, `main` has only `docs` commits, which make no release. Check `main` again before the merge |

## FR-9's eight points in the notes

| Point | Section |
|---|---|
| 1. The affected releases | 1 |
| 2. The correction of v4.48.6 and v4.48.9 | 3 |
| 3. The version, the kinds of session and of wave tested, and what wasn't | 8 |
| 4. The longest wait, the lowered limits, and the longest wave under the real ones | 4 and 8 |
| 5. What the process does while an agent is stuck, and the exit code | 6 |
| 6. No limit when background tasks are turned off | 5 |
| 7. The stages that still have no limit | 5 |
| 8. The 10-minute stop, its fix and the setting for earlier releases | 1 and 2 |

The plan's three further points are in sections 6 (the repeated summary) and 7 (the longer run, and Manual mode).

## Not part of "ready", but needed for the merge

The maintainer answers three questions, each with yes or no. No agent can answer them.

1. **Do you confirm R1's record ([`live-R1.md`](live-R1.md)) and the release notes ([`release-notes.md`](../release-notes.md))?**
2. **Shall the published notes of v4.48.6 and v4.48.9 each get the correction line proposed at the end of `release-notes.md`, word for word?**
3. **Shall we merge PR #521 and publish the patch release with these notes, once CI is green on its last commit?**

Worth knowing before the first answer:

- No run waited out a real limit of 90 or 30 minutes. The timeouts were tested at 5 minutes.
- VS Code, the desktop app, the Agent SDK and a full run in Manual mode weren't tested.
- Read literally, one timeout in R1 was recorded 3 seconds later than FR-1 allows. The product manager ruled that it passes (ruling 1).
- In one ordinary run (O2), the orchestrator started an agent that isn't one of tachi's. It did no harm there. It isn't fixed here, and goes to #408 (ruling 2).

A no to question 2 doesn't hold the merge.

## The maintainer's answers (2027-01-01)

Yes to all three: R1's record and the release notes are confirmed (Definition of Done 3), the two correction lines are published word for word, and the merge and the release are approved. CI was green on the PR's last commit, `55c291f1` (point 9).

- **Merged** as `ebe8cf33` (#521). **Released** as v4.48.11 (#522, `44894db1`) with `release-notes.md` as its text.
- The release workflow failed once, with an empty error, while it opened the release PR. One re-run on the same commit succeeded. The cause isn't known.
- The released version's live run passes: [`live-release.md`](live-release.md).
