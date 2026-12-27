# T021: blind readings of the release notes

Each reader was a fresh `tester` that read only `release-notes.md` and answered FR-13's four points. Round 1 read the first draft, round 2 the revision. Both answered all four points; the notes were then revised once more for round 2's remaining confusions (no third reading).

## Round 1

## Reading notes on the draft release notes

Source: `release-notes.md` only.

### 1. What could earlier releases do wrong, and what happens to such findings after the upgrade?

**ANSWERED**

On a baseline run, an earlier release could wrongly decide that a new finding was an old one, keep the old finding, and silently drop the new one's text. The cause was that the match relied on a number that restarts every run. After the upgrade, each finding an agent returns gets its own row and a new ID. Text already dropped is not recovered, and such a finding reappears only if the agents find it again.

Relied on:

> "When you ran tachi against a baseline, earlier releases could decide that a new finding was an old one. They kept the old finding and dropped the new finding's text. The report didn't say so."

> "The match compared a number that restarts in every run."

> "Every finding that an agent returns is listed as its own row, under its own new ID. None is filed under a carried finding, and none is merged into another finding, with or without a baseline."

> "It doesn't bring back text that earlier runs dropped. Your next run lists such a finding if its agents find it again."

### 2. Why might a baseline run list many more NEW findings, and how many?

**ANSWERED** (one figure is still an unfilled placeholder)

Agents don't see the old findings, so they often report the same threats in different words, and these are no longer hidden under old ones. Across five measured runs of the agentic-app example, 260 of 644 returned findings would have been listed in addition, at least 25 of them restoring a detail that changes the fix. In one unchanged-architecture run, all 123 returned findings would be NEW beside 127 carried ones (the earlier release listed 56 as NEW), and at least 83 of the 123 are repeats. On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 were repeats by one reader's judgment; the growth on a second run is `{R2 growth}`, not yet filled in.

Relied on:

> "On each run, the agents read your architecture without seeing the old findings. They often find the same threats again, in other words. Earlier releases hid many of these by filing them under old findings. Now each one is listed as NEW."

> "On the five measured runs, this release would have listed 260 more findings. At least 25 of them restore a detail that changes the fix. Most of the rest repeat what the report already said."

> "In one such run, all 123 findings that the agents returned would be listed as NEW, beside 127 carried findings. The earlier release listed 56 of them as NEW. At least 83 of the 123 repeat a carried finding."

> "On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 did, by one reader's judgment."

> "On a second run over the first run's report, {R2 growth}."

### 3. Alerts, ownership, due dates, scoring and severity counts

**ANSWERED**

Each extra NEW finding is treated as a full finding, even if it is a repeat. It opens a new code-scanning alert (even if you dismissed the old one), has no owner, gets a new due date, and gets its own risk score, plus an attack tree if Critical or High. Raw severity counts can rise without any new risk. Under version B this is unchanged for linked repeats, and under version A the text above applies as written.

Relied on:

> "It opens a new code-scanning alert. GitHub recognises a result across runs by its fingerprint, and a new ID gives a new fingerprint. This happens even when you dismissed the old finding's alert."

> "It has no owner." / "It gets a new due date."

> "It is scored. It gets its own risk score, and an attack tree when it is Critical or High."

> "Your raw severity counts can rise with no new risk."

> (Version B) "A link is shown to you. It never removes a finding, and never changes a status or a rating. So each linked finding still has its own code-scanning alert, owner, due date and score."

### 4. Does the release detect that a NEW finding repeats a carried one?

**ANSWERED** (differs by version)

**Version A (#511 not included):** No. Repeats are not marked and you compare them yourself; text similarity was ineffective, so that step and its delta-summary line are withdrawn, and linking is left to #511.

**Version B (#511 included):** Partly. A possible repeat gets a link such as "may repeat S-2" and the Delta Summary splits NEW into linked and unlinked, but a link is only a suggestion, and the missed and wrong-link figures are still placeholders.

Relied on:

> (A) "tachi doesn't detect repeats yet. A NEW finding that repeats a carried one is not marked as a repeat. You have to compare them yourself."

> (A) "Linking repeats is tracked in #511. It will add links and never remove a finding."

> (B) "A NEW finding that may repeat a carried one gets a link to it, such as \"may repeat S-2\"."

> (B) "A link is a suggestion, not a verdict. We measured the links against {#511 judged pairs} pairs that a reader had already judged: they missed {#511 missed repeats} repeats and made {#511 wrong links} wrong links."

### Confusing points

- "Carried finding" is central but never defined.
- "Filed under" and "merged into" are not distinguished.
- Section 1 frames the fault as a baseline problem, but "with or without a baseline" suggests earlier releases also merged findings without one. The notes don't say what happened then.
- "No threat was missing from a report altogether... Nothing checked that, so it was luck": it is unclear how this is known if nothing checked it. It probably means the tool didn't check and someone did afterwards.
- "At least 25" appears in section 1 (lost something) and section 2 (restores a detail). It seems to be the same set, but this isn't said.
- "Most of the rest repeat" (the 260) sits beside counts of repeats among all NEW findings (83 of 123). These have different denominators and are easy to mix up.
- "Three runs of one example": it doesn't say which example, or whether these are among the five measured runs.
- "A new ID gives a new fingerprint" and, later, "The fingerprints in threats.sarif don't change" can read as contradictory. The second probably refers only to this listing change.
- "Delta summary" is capitalised differently in versions A and B.

### Terms used without explanation

- carried finding
- "scored above 0.80 / 0.56" (no scale or method)
- similarity step
- delta summary
- location key
- baseline listing
- ID map, "not-plain", "carried-id" (in the sample error)
- "a refused record" and how the run "repairs" it
- #511 (only described as where linking repeats is tracked)

"Baseline" is also never defined, though existing users would likely know it.

### Questions the file cannot answer

- How many extra NEW findings a given reader's run should expect. Only figures from tachi's own examples are given.
- How fast repeats build up over successive runs (`{R2 growth}` is unfilled).
- How accurate the version B links are (all three #511 figures are unfilled).
- Which version of point 4 applies to this release.
- What to do about a repeat once found: dismiss it, delete it, or whether that persists into the next run.
- Whether carried findings keep their alerts, owners and due dates. It is implied by the "without a baseline" bullet but not stated directly.

## Round 2

## Reading notes: release-notes.md (answers from the file only)

### 1. What could earlier releases do wrong, and what happens to such findings after the upgrade?

**Answered.** Same for versions A and B.

Earlier releases could decide that a new finding was already covered by another one (usually a carried finding, sometimes another new one from the same run), then discard the new finding's text without saying so. After the upgrade, every finding an agent returns gets its own row and new ID, and the run fails before it will drop one. Text already dropped by earlier runs is not restored, and reappears only if the agents find it again.

Quotes:
- "On a baseline run, earlier releases could drop a new finding: they decided that another finding already covered it, kept only that other finding, and removed the new finding's text."
- "Every finding that an agent returns is listed as its own row, under its own new ID. tachi never drops a finding in favour of another, in any run."
- "It doesn't bring back text that earlier runs dropped. Your next run lists such a finding if its agents find it again."

### 2. Why might there be many more NEW findings, and how many?

**Answered** (one figure is a placeholder). Same for A and B, except that B also splits the NEW count into linked and unlinked.

Agents read the architecture without seeing old findings, so they often restate the same threats. Earlier releases hid many of these by dropping them, and now each is listed as NEW. Across five runs this would have added 260 findings (of 644 returned). In one unchanged-architecture run all 123 returned findings would be NEW, beside 127 carried ones, against 56 before. One reader judged that at least 54 of 130, 42 of 124 and 83 of 123 repeated a carried finding, and repeats can also accumulate over successive runs ({R2 growth}).

Quotes:
- "On each run, the agents read your architecture without seeing the old findings. They often find the same threats again, in other words. Earlier releases hid many of these by dropping them. Now each one is listed as NEW."
- "On the five measured runs, this release would have listed 260 more findings: the ones that were dropped."
- "In one such run, all 123 findings that the agents returned would be listed as NEW, beside 127 carried findings. The earlier release listed 56 of them as NEW."
- "On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 did, by one reader's judgment."

### 3. Alerts, ownership, due dates, scoring, severity counts

**Answered.** Same for A and B (B restates that linked findings still carry all of these).

Each extra NEW finding opens its own code-scanning alert, even if you had dismissed the carried finding's alert. It has no owner, gets a new due date and its own risk score, and gets an attack tree if Critical or High. Raw Critical/High counts can rise with no new risk. Carried findings keep their IDs and alerts.

Quotes:
- "It opens a new code-scanning alert." and "This happens even when you dismissed the carried finding's alert."
- "It has no owner." / "It gets a new due date."
- "It is scored. It gets its own risk score, and an attack tree when it is Critical or High."
- "Your raw severity counts can rise with no new risk."
- "Carried findings keep their IDs, so their fingerprints and alerts don't change."

### 4. Does the release detect that a NEW finding repeats a carried one?

**Answered**, differently per version.

Version A: no. Repeats are not marked, you compare them yourself, and #511 is promised as a follow-up.
Quote: "**tachi doesn't detect repeats yet.** A NEW finding that repeats a carried one is not marked as a repeat. You have to compare them yourself."

Version B: partly. A possible repeat gets a link to the carried finding, which is only a suggestion, can miss repeats or be wrong (figures are placeholders), and removes or changes nothing.
Quotes: "A NEW finding that may repeat a carried one gets a link to it" and "A link is a suggestion, not a verdict."

### Confusions

1. **Two matching mechanisms.** Section 1 says the drop decision "compared a number that restarts in every run". Section 4 describes a step that "treated two findings as the same when their wording scored above 0.80", which apparently never fired on the five runs (best 0.56). The notes never say how the two relate, or whether the wording step caused any drops.
2. **New-versus-new drops are unexplained.** The number explanation covers matching against the last run only, not "another new finding of the same run". The title also mentions only old findings.
3. **Apparent tension in section 1.** At least 25 dropped findings "lost something that would change the fix: the attack path, the weakness or the affected component", yet "No threat was missing from a report altogether." It takes a second read to see that a "threat" is treated as coarser than a finding.
4. **Muddled lead-in in section 2.** "The figures below come from the three of the five runs... Each counts all the findings that the agents returned" is followed by a general sentence ("A NEW finding may repeat a carried one in other words") before any figure. "Three runs of one example" is not clearly the same three runs, or the agentic-app example.
5. **"Mostly repeats" versus the fractions.** "the extra findings are mostly repeats" sits beside 54/130 and 42/124, which are under half. These are floors over all returned findings, not only the extra ones, so it is not a strict contradiction, but it reads like one.
6. **Code-scanning precondition.** The notes do not say that alerts arise only if results are uploaded to GitHub code scanning, or in what file.
7. **Terms used without explanation:** agent, attack tree, finding schema, threat report (versus "report" and `threats.md`), "run's record", "not-plain ... a copy of another", "internal listing of baseline findings", "match key", #511 (version A only calls it a follow-up), and the ID form "S-2" (version B).
8. **"The run fixes the record, at most twice."** It is unclear what is fixed or by whom (code or an agent).

### Questions not answerable from the file

None of the four, placeholders aside.
