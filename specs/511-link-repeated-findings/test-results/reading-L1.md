# The blind reading of L1's links (T033, SC-7)

**1 of 73 links is wrong: 1.4% (95% interval 0.2 to 7.4). SC-7's limit for asking the PM is 10%. But 35 links, 48%, point at a partial overlap, more than in any run of the measurement (12% to 42%).**

| Verdict | The record | First reading (see below) |
|---|---|---|
| SAME, the same threat | 37 (50.7%, interval 39.5 to 61.8) | 36 (49.3%) |
| PARTIAL, an overlap that adds something | 35 (47.9%, interval 36.9 to 59.2) | 36 (49.3%) |
| DIFFERENT, a wrong link | **1 (1.4%, interval 0.2 to 7.4)** | 1 (1.4%), the same link |

Every verdict, with its link and reason, is in [`reading-L1.json`](reading-L1.json).

## How it was read

- Every link of L1's table, as two texts with their component and no IDs, in an order shuffled by code. A is the carried finding, B the NEW one.
- The prompt is the measurement's, word for word but for the file names and the number of pairs. SHA-256 `ec2e3dfc…`. The reader is a fresh `claude-opus-5-6` session (Claude Code 2.1.358). It made one Read, of the pairs, and one Write, of the verdicts.
- **It was read twice.** Our launch script reached the first reader's prompt by mistake. The rule that the second reading decides was written down before it started ([`rulings.md`](rulings.md), W3). The two agree on 66 of 73 pairs, and on the wrong link. The 7 others are SAME in one and PARTIAL in the other.

## The wrong link

`AG-19` to `AG-3`, on the Specialist Agent. The carried finding chains tool calls that are each permitted into a prohibited outcome. The new one has the agent call tools that it should never have, because no allowlist is declared for it. The reader called it a close call against PARTIAL.

## More partial overlaps than in the measurement

The measurement's pooled shares, 23% to 25% on all three runs and 17% to 19% on the two held-out ones, average runs that differ a lot. By run: C 12% to 13%, B1 24% to 27%, B2 37% to 42%. L1's 48% is the highest, and not far from B2.

A possible cause is the text of the NEW findings. The measurement used the agents' own replies, with a median of about 300 characters. A live run links the rows of `threats.md`, which the orchestrator shortened here to a median of 170. But L1 doesn't show that this is the cause: the NEW texts of the PARTIAL links are about as long as those of the SAME links (median 165 and 173 characters), and B2 reached 42% on full-length replies.

## What this reading doesn't show

- **Missed repeats.** Nobody judged the 49 NEW findings without a link, so L1 has no figure for them. The measurement's is 1 or 2 of 137.
- The readers and the linker are Claude models, and no person checked the verdicts.
- It is one run on one example.
