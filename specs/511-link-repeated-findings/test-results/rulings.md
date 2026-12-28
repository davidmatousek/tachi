# Feature 511: rulings during the build

## W1

**SC-4, next run's baseline digests (PM, 2026-12-28): accepted.** When the next run's baseline has links, two kinds of record of that run may differ: the input digest in the stamp of its `threats.md`, and `baseline_sha256` in its working files.

- **Why:** each is a digest over the baseline's bytes, so it must change when they do. It holds no finding, and no row, ID, status or count depends on its value.
- **Conditions:** the test masks these values only and compares the rest exactly. Any other difference is a defect and needs a new ruling.
- **Text:** SC-4's target has the dated sentence, and US-2 scenario 1 excepts "the digests that SC-4 names".

## W3

**T033 is read a second time, and the second reading decides (G, 2026-12-28, 19:10 UTC, written just before the second reading was started, with the first one's totals already known).** The first reader's session took the text of our launch script from its standard input, after the measurement's prompt. The script holds no ID, verdict or expected result, and the reader opened only the pairs file and said that it ignored the script. But the protocol says that a reader gets the pairs and the instructions, and nothing else. So a new reader gets the same pairs in the same order with a closed standard input. Its verdicts are the record for SC-7 whatever they are. The first reading's are published beside them. There is no third.

### T034, first part: L1, L3 and the reading (PM, 2026-12-28)

L2 is ruled on when its record is in. T034 stays open until then.

**1. Live runs and criteria**

| Item | Ruling |
|---|---|
| L1, L3 | **Pass**, on every condition of `quickstart.md` |
| SC-6 | **Met.** No finding text in either context for linking. The rows that the session printed after `close` aren't part of the step |
| TW-CTX | **Doesn't fire.** The step added 14,450 tokens for 116 compared findings, about 125 each. At the cap of 640 that would be about 80,000, by proportion and not measured. Put both figures in T038's comment on #468, for #469 |
| SC-7, TW-SC7 | **Met, doesn't fire.** 1 of 73 links is wrong, 1.4% (0.2 to 7.4), against 10%. `AG-19` to `AG-3` stays as it is: a close call, and the reader sees both findings |
| Feature 502's conditions | L1 passes as R1 and L3 as R4. One reading is added (item 4) |

**2. The second reading of T033: accepted, and it is the record.** The transcripts show one Read and one Write, and the measurement's prompt. The first reading was spoiled by our script, and repeating it was right. Two things belong on record:
- The rule was written at 19:10 UTC, not 19:13. The same command wrote it and then started the reader, whose session ran from 19:10:07 to 19:11:13.
- The first reading's totals were known by then. That does no harm: the rule bound us to the second whatever it said, both are published, and they differ by one PARTIAL.

**3. The partial overlaps: 48%, and version B has to change**
- **The pooled shares mislead.** 17% to 19% and 23% to 25% are averages over runs that differ a lot. By run, from `recount.py`: C 12% to 13%, B1 24% to 27%, B2 37% to 42%. L1's 48% (36.9 to 59.2) is the highest, but not far from B2.
- **No cause goes into the notes.** Shortened rows are possible, not shown. In L1, the NEW texts of the PARTIAL links are about as long as those of the SAME links (median 165 and 173 characters), and B2 reached 42% on full-length texts. `reading-L1.md` should say "a possible cause", and give these figures.
- **Version B must say (T036):** the share by run, 12% to 42% in the measurement and 48% (35 of 73) in the live run, so expect up to about half; that 1 of the 73 live links was wrong; and that nobody looked for missed repeats in the live run. The range replaces the two pooled shares. T036 also gives FR-11 a dated sentence that says so.
- **The line above the table stays.** It already says that the NEW finding may add something and to read both, which is the right advice at 12% and at 48%. No contract, code or CI change.
- **No target moves.** M-3 allows a link to a partial overlap, and SC-1 counts it as right. But the maintainer confirmed M-3 before this figure existed, so T036 names it in the question.

**4. Rows that shorten their finding: one more reading before T036**

`l1-check.txt` and `l3-check.txt` show that no row kept its agent's threat text: 0 of 120 in L1 and 0 of 128 in L3. The median row has 54% and 45% of the reply's length. In Feature 502's R1, 127 of 128 kept it. `live-L1.md` and `live-L3.md` don't say this and should.

We skipped SC-2b's reading for L1 because `orchestrator.md` doesn't change. That reason doesn't hold: the text is the same, but the rows vary by run. So R1's clean reading doesn't speak for a run like L1. **RD reads L1's 120 replies against their rows, with the method of Feature 502's `reading-R1.md`,** beside L2. It needs no live run. The PM rules on the result before the merge, as SC-2b says. Neither feature's text causes the shortening, so a loss means a follow-up and a sentence in the notes, not a fix here, unless the reading shows otherwise.

**5. The fix wave (T035): no code change so far.** L2 and item 4's reading can still add one. If they don't, T035 is recorded as skipped. The corrections to records in items 2 to 4 aren't a fix wave and need no push of their own.

| Candidate | Ruling |
|---|---|
| Shortened rows | One follow-up, the one that Feature 502's rulings (item 11, number 3) already plan. Add L1, L3 and the reading. Don't file it as the cause of partial links |
| SR-3, live markup in a component name | File one issue, for every table. It is the only one of these that can reach a user: a preview that loads images would fetch the address |
| SR-5, `close` doesn't list a linked directory | File, low priority. Reads and writes through one are already refused |
| The race in the security closure | Accept, no issue. It takes a process that can already write in the run directory |
| Stale counts in the developer guide and on the Tech Stack page | One docs issue for both. They are older than this feature |

**6. For the maintainer at T036,** by name and not only in the report: the 48%, with item 3's ranges, and what item 4's reading found.
