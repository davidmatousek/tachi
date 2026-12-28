# The spike's protocol, fixed before tuning

Recorded 2026-12-28, before the agent's text was drafted. PRD-511 §5 governs. The maintainer confirmed M-1 to M-6 the same day.

## The rules

| Point | Rule |
|---|---|
| Judged files | Hashed at 2026-12-28 17:04 UTC, before tuning (`judged-files.sha256`). Read, never edited |
| Input | [`contracts/links.md`](../../contracts/links.md) sections 1 to 3: the shipped stage's input, prompt and return. IDs are fresh, given in dispatch order, so neither an ID nor its position shows whether v4.48.9 filed the finding |
| Groups | Rebuilt by `spike.py`, kept and filed findings together, B2's 10 merged findings out |
| Carried rows | Every open carried finding with a row in a category table, the rows that `baseline-index` leaves out included |
| Dispatch | The typed agent file, dispatched as subagents by a `claude -p` session, project settings only, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Who tunes | A separate session, given B2 only. It is told not to read B1's or C's files or #502's records, and a search of its transcript checks that |
| Tries | Scored on B2 against the named targets only (OQ-6). About three |
| Freeze | `spike.py freeze` records the hashes of the agent file, the prompt and the contract, once. `spike.py run` refuses B1 and C without the freeze, or when a hash differs from it |
| Scoring | The frozen text runs 3 times on all 367. For each of SC-1, SC-2 and SC-3, the median of the three rates on B1 and C together decides. Every run is published, with Wilson 95% intervals |
| Blind reading | Once, after the 3 runs: every link whose target no reader judged for that finding, each pair once, in a shuffled order, as two texts with no IDs. The reader gets #502's pair instructions word for word, but for the file names and the number of pairs. PARTIAL counts as right |
| Second reader (OQ-5) | Up to 20 disagreements on B1 and C, drawn by code with seed 511 from the first scoring run's: a SAME finding with no right link (shown with its named target) or a link that the label makes wrong (shown with the link's target). A second reader judges them the same way. The result is published beside the headline and changes neither it nor the targets |
| A miss | Final. There is no second freeze. M-5 applies |

## The rebuilt groups

| Run | Judged | Groups with a carried finding | NEW findings in them | Batches (NEW findings in each) | Carried rows |
|---|---|---|---|---|---|
| B1 | 130 | 61 | 125 | 40, 39, 33, 13 | 85 |
| B2 | 114 | 61 | 109 | 40, 38, 31 | 85 |
| C | 123 | 62 | 123 | 39, 38, 37, 9 | 127 |

- The verdict counts equal PRD-511 §2's table. Every SAME and PARTIAL finding's named target is in its group.
- **Carried rows are 85 of the shipped sample's 86.** The other, `AGP-1`, has no row in a category table there, and #502's readers weren't given it either. On a live run it has a row, so it can be a target.
- Five findings of B1 and five of B2 have no carried finding in their group. They get no link, and stay in the denominators.
