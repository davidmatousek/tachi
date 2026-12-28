# Feature 511: is it ready? (M-5)

**Yes: ready on 2026-12-28.** "Ready" is as PRD-511 M-5 and the spec's Constraints define it. The last point, CI on the final commit, closed that day. The limit was 2027-01-03. The merge and the release follow "ready" and aren't part of it.

## The points of M-5

| # | Point | State | Evidence |
|---|---|---|---|
| 1 | The measurement met SC-1 to SC-3 | **Holds** | Median of three runs on the held-out findings: 0% wrong links (limit 10%), 0.7% missed repeats (limit 30%), 0% of the non-repeats wrongly linked (limit 10%). [`spike.md`](spike.md); `python3 spike/recount.py` prints them |
| 2 | The shipped text's score meets them too | **Holds** | The shipped agent, prompt and contract sections 1 to 3 have the hashes of the measured ones ([`FROZEN.json`](spike/FROZEN.json)), so the measurement is their score. `test_repeat_links.py` pins all three. TW-RESCORE never fired |
| 3 | SC-4: a link changes nothing else | **Holds** | `test_links_change_nothing.py`, in the gated list. The exceptions are named in SC-4 and in [`rulings.md`](rulings.md), W1 |
| 4 | SC-5: no link that breaks a rule is shown | **Holds** | `test_repeat_links.py`, in the gated list. Live, every table row was a valid link: 73 of 73 in L1, and 113 of 113 and 118 of 118 in L2's two attempts. The second also had one answer that broke a rule, and code left it out |
| 5 | SC-6: no finding text in context for linking | **Holds** | None in L1 or L2, with the tokens and time recorded. [`live-L1.md`](live-L1.md), [`live-L2.md`](live-L2.md) |
| 6 | SC-7 has run, and its links are read | **Holds** | 1 of 73 links is wrong, 1.4% (limit 10%). 35 of 73, 48%, point at a partial overlap. [`reading-L1.md`](reading-L1.md) |
| 7 | CI is green on the stacked tip | **Holds** (2026-12-28) | All five workflows passed on `b9c10b4a` (CI run 2 of 3), which holds T035's change. Later commits change records only. [`gates.md`](gates.md) |
| 8 | The release notes carry the figures | **Holds** (2026-12-28) | Version B of [`release-notes.md`](../../502-baseline-match-by-code/release-notes.md). Each figure was checked against `recount.py`, `reading-L1.json` and [`reading-rows-L1.md`](reading-rows-L1.md). US-3's test passes, see below |

## What the rulings add

| Item | State | Evidence |
|---|---|---|
| US-3's test: a fresh reader with only the notes and L1's `threats.md` | **Passes** (2026-12-28) | All five answers were right: a link is a suggestion; 1 of 73 was wrong live and none in the measurement; 1 or 2 of 137 repeats were missed, and nobody knows for the live run; 12% to 42% and 48% overlap only in part; a row's mitigation isn't the complete fix. Five smaller misreadings were then reworded, with no new figure |
| L1 and L3 | **Pass** | [`live-L1.md`](live-L1.md), [`live-L3.md`](live-L3.md) |
| L2, first attempt | **Passes** its conditions. Its closing message led to T035 | [`live-L2.md`](live-L2.md), [`rulings.md`](rulings.md) |
| L2, second attempt | **Passes** (2026-12-28). Its closing message makes no verdict of a link | [`live-L2.md`](live-L2.md), last section; [`rulings.md`](rulings.md), T035 |
| SC-2b on L1's rows | **Ruled**, blocks neither feature. The notes tell users | [`reading-rows-L1.md`](reading-rows-L1.md) |

## Not part of "ready", but needed for the merge

The maintainer confirms L1's report and the release notes, for this feature's DoD 3 and for Feature 502's T035, and says when to merge. No agent can do either. The question names two things: that 48% of L1's links point at a partial overlap, and that 76 of L1's 120 rows left out a detail that could change the fix.
