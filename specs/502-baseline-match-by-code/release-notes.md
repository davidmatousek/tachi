<!--
Editor notes (delete this block before publishing):
- Point 4 has two versions. Publish version A if #511 is not in this release. Publish version B if it is, and keep only the sentences that describe what #511 actually ships.
- Placeholders in braces: {#511 ...} figures come from #511's published measurement. If a figure is not available, delete its sentence. Do not estimate it.
- If the unchanged-architecture note is cut from this release, delete the paragraph that starts "When the architecture file is unchanged".
-->

# A new finding is no longer dropped in favour of another

This release changes what a run with a baseline lists. A baseline is the report of an earlier run that a new run compares itself with. A **carried finding** is a finding taken over from the baseline report, under its old ID. Read this before your next baseline run.

## 1. What was wrong

On a baseline run, earlier releases could drop a new finding: they decided that another finding already covered it, kept only that other finding, and removed the new finding's text. Usually the other finding was a carried one. A few times it was another new finding of the same run. The report didn't say so.

Most of these decisions compared a number that restarts in every run. So an agent's third finding on a component could "match" the last run's third finding on that component, whatever either one said. The rest were the judgment of the agent that writes the report, which treated two findings as the same.

We measured it on five baseline runs of the agentic-app example that ships with tachi, on v4.48.9:

- 260 of 644 returned findings were dropped this way.
- At least 25 of those 260 lost something that would change the fix: the attack path, the weakness or the affected component.
- Even so, no threat was missing from a report altogether: when we compared each dropped finding with the rest of its report afterwards, another finding still stated the threat, only without the lost detail. tachi itself never checks this, so a future run could lose a whole threat.
- It isn't stable. The same input lost 24 findings in one run and 81 in the next.

**What this release does.** Every finding that an agent returns is listed as its own row, under its own new ID. tachi never drops a finding in favour of another, in any run. Code checks this before the report is written, and the run fails rather than drop a finding.

**What it doesn't do.** It doesn't bring back text that earlier runs dropped. Your next run lists such a finding if its agents find it again.

It also doesn't keep every detail of a finding. The agent that writes the report usually shortens what the other agents found, as in earlier releases. In one run, AI readers compared all 120 new rows with what the agents had returned. No row stated a different threat, but 76 left out a detail that could change the fix, most often part of the mitigation. tachi doesn't keep the full text. So don't take a row's mitigation as the complete fix.

## 2. Why a baseline run can list many more NEW findings

On each run, the agents read your architecture without seeing the old findings. They often find the same threats again, in other words. Earlier releases hid many of these by dropping them. Now each one is listed as NEW.

On the five measured runs, this release would have listed 260 more findings: the ones that were dropped. The 25 above are among them. Many of the rest repeat what the report already said.

In one run on an unchanged architecture, all 123 findings that the agents returned would be listed as NEW, beside 127 carried findings. The earlier release listed 56 of them as NEW.

In the next sentence, "one example" is the shipped agentic-app example, and the three runs are the three of the five where the architecture was unchanged. Each figure is a floor, out of all the findings that the agents returned in that run, not only the extra ones.

A NEW finding may repeat a carried one in other words. On three runs of one example, at least 54 of 130, 42 of 124 and 83 of 123 did, by one reader's judgment.

Repeats can build up. Each baseline run can add NEW findings that repeat the last run's. We measured this on the same example. A first run over the shipped report had 216 open findings, 130 of them NEW. A second run over the first run's report had 342 open findings (126 NEW), 342 code-scanning results instead of 216, and 155 findings after correlation instead of 101.

So the report now defines NEW this way, in `threats.md` and in the threat report:

> Findings discovered in this run. Some may repeat findings carried from the baseline

When the architecture file is unchanged since the baseline and the agents returned at least one NEW finding, the run ends with this note:

> The architecture file is unchanged since the baseline, so no NEW finding comes from a change to it. The agents' NEW findings come from a fresh reading, and many may repeat carried findings.

The note is shown when the run ends and kept in the run's record. It isn't in `threats.md`, and it changes no rating, status or exit code.

## 3. What each extra NEW finding costs you

A NEW finding is a finding in its own right, even when it repeats a carried one. The alert points below apply when you upload tachi's SARIF files to GitHub code scanning:

- **It opens a new code-scanning alert.** GitHub tracks a result across runs by its fingerprint, which comes from the finding's ID. A new ID gives a new fingerprint, so a new alert. This happens even when you dismissed the carried finding's alert.
- **It has no owner.**
- **It gets a new due date.**
- **It is scored.** It gets its own risk score, and an attack tree when it is Critical or High.
- **Your raw severity counts can rise with no new risk.** A higher count of Critical or High findings after the upgrade may be repeats.

Carried findings keep their IDs, so their fingerprints and alerts don't change.

**What to do.**

- Expect a longer list, and more alerts, from your first baseline run after the upgrade. Both can grow again with each later one.
  <!-- VERSION A of the next bullet: publish it if #511 is NOT in this release. -->
- Read each NEW finding beside the carried findings of the same component before you triage it, assign it or report a rise in risk.
  <!-- END VERSION A. VERSION B of the same bullet: publish it if #511 IS in this release. -->
- Start with the links in Section 8 of `threats.md`: read each linked finding beside the carried one. If they really are the same, tachi can't merge them, and both stay in the report. Keep working on the carried one, with its owner and due date, note the repeat in your own tracker, and dismiss the new alert. Compare the findings without a link with the carried findings of their component before you assign them or report a rise in risk.
  <!-- END VERSION B -->
- You can run without a baseline instead. That run has no carried findings to repeat. It also starts new IDs, loses the owners, due dates and history of the old findings, and has no comparison with your last run.

## 4. Repeats

<!-- VERSION A: publish this if #511 is NOT in this release. -->

**tachi doesn't detect repeats yet.** A NEW finding that repeats a carried one is not marked as a repeat. You have to compare them yourself.

Comparing wording can't do it. Earlier releases also had a step that treated two findings as the same when their wording scored above 0.80, on a scale where 1 means the same words. It caused none of the drops in section 1, because on the five measured runs no new finding came close: the best of 644 scored 0.56. And two sentences that differ only in "reads" and "deletes" audit records score 0.89, though they are different threats. So this release withdraws that step, and its line in the report's summary of changes since the baseline.

A follow-up, #511, will mark a NEW finding that may repeat a carried one with a link to it. A link will never remove a finding.

<!-- END VERSION A -->

<!-- VERSION B: publish this if #511 IS in this release. Keep only the sentences that #511 ships, and fill its figures from its published measurement. -->

**tachi now links possible repeats (#511).** When a NEW finding may repeat a carried one, the report says so, as in "`S-21` may repeat `S-10`". Once the findings are listed, an agent proposes the links and code adds them to the report. The code checks only that both IDs exist, that one is NEW and the other carried, and that they share a component and category, not whether they really repeat. You don't have to turn anything on.

- **Where to read them.** In `threats.md`, Section 8, and in the threat report's summary of changes since the baseline. A line there splits the NEW count into findings with a link and without one, and, if there are any, those not checked (the run got no answer for them). The run's closing message shows that line too. In `threats.sarif`, a linked result has the property `may-repeat`. GitHub code scanning may not show it.
- **A link removes nothing.** It never changes a finding, a status or a rating. Each linked finding keeps its own code-scanning alert, due date and score, so expect as many alerts as without links.
- **A link is a suggestion, so read both findings.** The NEW one may add an attack path, a weakness or a component. Expect up to about half of the links to point at a finding that overlaps only in part: it was 12% to 42% in the three runs that we measured, and 48% (35 of 73) in a later live run.
- **How often it was wrong.** A partial overlap isn't counted as wrong here. We measured the links on 367 findings from three runs of one example architecture. These figures are for the two runs (253 findings) that we didn't use to develop the agent's instructions. The agent proposed links three times, about 180 links each time, and none was judged wrong. Of the 137 findings judged to be repeats, 1 or 2 got no link. In the live run, on the same example, 1 of 73 links was wrong, and nobody looked for missed repeats. AI readers made all these judgments, and no person checked them. Your architecture may give other figures.
- **No link doesn't mean no repeat.** tachi compares a NEW finding only with carried findings of the same component and category, and never with another NEW finding.

Comparing wording couldn't do this. Earlier releases also had a step that treated two findings as the same when their wording scored above 0.80, on a scale where 1 means the same words. It caused none of the drops in section 1, because on the five measured runs no new finding came close: the best of 644 scored 0.56. So this release withdraws that step, and its line in the summary of changes.

<!-- END VERSION B -->

## Other changes

- **A run that would drop a finding is stopped.** Before `threats.md` is written, code checks that each finding the agents returned has an ID of its own. If one doesn't, the agent that writes the report corrects it and tries again, at most twice. If the check still fails, the run fails. The error names the broken rules, for example `carried-id`: a new finding was given a carried finding's ID. Re-run in a fresh output directory, and report the error if it happens again.
- **The same check runs again on the finished `threats.md`,** and fails the run if a finding was dropped.
- **Baselines from earlier releases still load,** unchanged.
