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

### Item 4's reading (SC-2b on L1): ruled (PM, 2026-12-28)

**It holds up neither feature.** SC-2b sends a row that states another threat to the PM before the merge: there is none, 0 of 120. It asks that lost detail be recorded, and it is: 76 of 120 rows (68 without the 8 borderline ones). v4.48.9's saved runs reworded nearly every row too, so neither patch causes it, and NG-6 keeps it out of scope. It isn't harmless: a sample of four lost details is nowhere in L1's run directory, so a user can't get them back. The maintainer hears this at T036 and can decide otherwise.

**The release notes need it, in both versions.** Nothing in them is false, but "never drops a finding" reads as "nothing is lost". T036 adds this to section 1, at the end of "What it doesn't do", because it limits #502's promise and has nothing to do with links:

> It also doesn't keep every detail of a finding. The agent that writes the report usually shortens what the other agents found, as in earlier releases. In one run, AI readers compared all 120 new rows with what the agents had returned. No row stated a different threat, but 76 left out a detail that could change the fix, most often part of the mitigation. So don't take a row's mitigation as the complete fix.

**The follow-up is now a confirmed defect, not an idea,** and high priority: `defect(threat-model): the report's rows leave out details of the agents' findings, most often part of the mitigation`.
- **Evidence:** `reading-rows-L1.md`, with its table of runs. The full replies aren't kept in the run directory.
- **Done when:** each row carries its agent's threat and mitigation in full, code checks that, and a live run with a baseline and one without confirm it. How is the architect's to decide: having code copy the text, as it does for carried rows, looks better than another instruction, since the same instruction kept the text in two runs and not in the others.
- **Order:** next after #503, which edits the same file, in a PR of its own. It affects #469 (longer rows, more context). Links would then read longer texts, so its live run also reads the links blind.

**T035:** this reading adds nothing to it. Only L2 is open.

### T034, second part: L2 and the closing message (PM, 2026-12-28)

**L2 passes,** on every condition of `quickstart.md`, and as Feature 502's R2. The step added 19,013 tokens for 129 findings, about 147 each, so the comment on #468 gives 80,000 to 95,000 for the cap of 640, as an estimate. TW-CTX doesn't fire.

**The closing message is fixed now (T035), not in a follow-up.** L2's says that the 129 new findings "are mostly not new threats" and sends the user to the 16 unlinked ones before the Critical and High items. Nothing supports that: in L1's reading, 48% of the links pointed at a partial overlap and one was wrong. It takes a link for a verdict, which US-3 and M-3 rule out, in the one text that every user reads.

**The words,** as a paragraph of their own in Step 3 of `tachi.threat-model.md`, after the one on the `Risk Summary` counts:

> When Section 8 of `threats.md` has a line about links directly under its `Finding Lifecycle` table, print that line below the `Delta Summary` counts, as it stands. Copy it; don't work it out. When Section 8 also has a `### Possible Repeats` table, print this after it: `Section 8 of threats.md lists the links. A link is a suggestion, so read both findings.` Add nothing of your own about links or repeats, here or in the next steps: never that a linked finding isn't new, is a duplicate, inflates a count or can wait, and never that the findings without a link come first. Links don't change the next steps or their order. The scripts' warnings and notes are still printed as written.

- **With it:** one pin of the whole paragraph in `test_contract_text_374.py`, a dated sentence in section 9 of `contracts/links.md` that names the closing message, and a reviewer on the diff. Sections 1 to 3, the agent, the prompt, the scripts and the inputs don't change, so TW-RESCORE doesn't fire.
- **Then:** the gates of every module that reads the command file, CI run 2 of 3, and **L2 again, attempt 2 of 2**, beside CI. L1, L3 and both readings stand, because nothing before Step 3 changes.
- **The repeat passes when** L2's conditions hold again, and its closing message has the line exactly as in Section 8, the fixed sentence, nothing else about links or repeats except the scripts' notes, and Step 3's next steps in their order. The PM reads the message. Both attempts stay on record.
- **If it fails,** there is no third attempt (TW-L), and it comes back to the PM. The likely answer is then to have code print the line, as it does the notes.

**T034 is complete.** T035 holds this one change. T036 adds to version B that the run's closing message shows the line too.

### T035: L2's second attempt (PM, 2026-12-28)

**It passes, for Feature 502's R2 too.** I read the whole closing message. It has the split line exactly as in Section 8, the fixed sentence, and nothing else about links or repeats apart from the check's two notes. The next steps are the command's, in its order; the last one is adapted to `--skip-report`. L2's other conditions hold again. It is one run, so it shows that the words work, not that they always will.

**The dropped answer for `R-22` is no defect.** Code left out a link to another group, the finding is listed and counts as having no link, and the note tells the user. That is SC-5 working live.

**The fix wave is closed on the product side.** Version B's sentence on the closing message holds. What is left of "ready" is green CI on the final commit.

## W5: the maintainer (T036, 2026-12-28)

L1's report and the release notes (version B) were given to the maintainer on 2026-12-28, after "ready" (`ready.md`). Two things were named in the question: 35 of L1's 73 links (48%) point at a partial overlap, and 76 of L1's 120 new rows left out a detail that could change the fix.

| Question | Answer, 2026-12-28 |
|---|---|
| Do you confirm L1's report and the release notes, for this feature (DoD 3) and for Feature 502 (its T035)? | **Confirmed**, for both |
| Should the release wait for a fix to the rows that lose detail? | **No.** It ships as it is, with the paragraph in the notes, and the defect is filed (T038) |
| May both be merged and released when CI is green? | **Yes**: #502's PR, then this one after its own CI run, then the release PR last |

The maintainer's words: "confirmed, don't wait, merge".
