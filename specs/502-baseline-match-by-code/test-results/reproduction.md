# Reproduction: does Phase 3a file new findings under carried IDs on real text?

**Result: yes, it reproduces on real text. Severity MEDIUM.** In five baseline runs, v4.48.9 filed or merged 260 of 644 new findings into carried ones and dropped their text, with no trace in the report.

**The harm to the report is small on this example.** No threat was missing altogether: other findings covered nearly all of what was dropped. 25 findings lost something that would change what gets fixed. #502 ties HIGH to new threats disappearing, and none did.

The written rule causes the matches by itself. In one run the model also matched beyond it.

## Setup

| Item | Value |
|---|---|
| tachi | v4.48.9, installed by `scripts/install.sh` from a clone at the tag into scratch projects |
| Input | `examples/agentic-app/architecture.md`, unchanged between the baseline and the run, except in D1 and D2 |
| Claude Code | 2.1.358, `claude -p`, project settings only, clean environment, `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` |
| Date | 2026-12-27 |

| Run | Baseline | Outcome |
|---|---|---|
| B1 | The repository's shipped `examples/agentic-app/sample-report/threats.md` (April 2026) | The ID map and records are complete. The session then hit `claude -p`'s 10-minute limit on background tasks, before the join, so it wrote no `threats.md` |
| A | None (a stateless run, to make a baseline) | `threats.md` joined, 127 findings |
| B2 | As B1, with the limit lifted (`CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS=0`) and `--skip-report` | Complete: `threats.md` joined |
| C | A's own `threats.md`, written by v4.48.9, with its ID high-water mark | Complete: `threats.md` joined |
| D1, D2 | As C, with new capabilities on four components in the architecture file | Complete: `threats.md` joined |

## The three runs on an unchanged architecture

| | B1 | B2 | C |
|---|---|---|---|
| Findings returned | 130 | 124 | 123 |
| Filed under a carried ID (`=`) | 24 | 74 | 67 |
| Merged into a carried finding (`>`) | 0 | 7 | 0 |
| Of those filed (`=`): same threat / partly the same / different | 9 / 7 / 8 | 41 / 28 / 5 | 36 / 12 / 19 |
| Kept as NEW | 106 | 40 | 56 |
| Of those, a repeat of a carried finding / partly / new | 45 / 33 / 28 | 1 / 18 / 21 | 47 / 7 / 2 |
| Merged into another NEW finding (`>`) | 0 | 3 | 0 |
| Returned, with no row of their own | 24 | 84 | 67 |
| Filed findings with an equal location key | 24 of 24 | 28 of 74 | 67 of 67 |
| Findings that the rule as written would match, before the limit of one for each carried finding | 34 | 43 | 74 |
| Best similarity to any carried finding in the category | 0.49 | 0.48 | 0.54 |

B1 and B2 have the same input and the same baseline.

If every finding were reported as NEW, the repeats among them would be at least 54 of 130, 42 of 124 and 83 of 123.

Each run's verdicts come from one AI reader that saw only the texts, so the counts carry that reader's judgment. The B1 details below show the pairs.

## What the finished reports lost

B2 and C finished, with 128 and 183 open findings. B2 closed with no warning. C's one warning was about a percentage. Neither mentioned a dropped finding.

Two more AI readers compared the dropped findings with every finding in the report, in all categories and on all components.

| Folds judged | Findings | Covered elsewhere | Partly covered | Absent |
|---|---|---|---|---|
| A different threat (both readers, who agreed on all 24) | 24 | 22 | 2 | 0 |
| Partly the same (one reader) | 40 | 23 | 17 | 0 |
| **All** | **64** | **45** | **19** | **0** |

"Partly covered" means that something that would change the fix is missing: the attack path, the weakness or the affected component. 17 of the 19 are in B2 and 2 in C. For example, C's report covers forged log entries through prompts, and leaves out forging them through an external API's response.

B2's 10 merged findings: 8 state the same threat as their target, and 2 lost a detail. Both of those went into carried findings.

**B1, checked against the report it would have written.** B1 stopped before the join, but its text is on disk: the 106 findings kept as NEW and the baseline's open findings. A reader compared its 15 other-than-same folds with those: 11 are covered, 4 partly and 0 absent.

| B1, B2 and C | Findings | Covered | Partly | Absent |
|---|---|---|---|---|
| Folds judged partly the same or different | 79 | 56 | 23 | 0 |

**Limits.** One example with overlapping agents, so other findings often cover a loss. The architecture was unchanged, so the old report already described the system. The next section removes that second limit.

The orchestrator also rewords and shortens findings that it keeps, so these checks compare meaning, not text.

## A changed architecture

A re-run normally follows a change, so two more runs used one. Their input adds capabilities to four components that already had findings: tools that run Python and send email, document uploads into the shared knowledge base, a nightly log export to a vendor, and patient records read through one shared account. The baseline is A's report.

| | D1 | D2 |
|---|---|---|
| Findings returned | 137 | 130 |
| Filed under a carried ID, all with an equal location key | 39 | 49 |
| Merged | 0 | 0 |
| Best similarity to any carried finding in the category | 0.56 | 0.54 |
| Carried findings that the re-assessment pass updated | 31 | 35 |
| Open findings in the report | 225 | 208 |
| Dropped findings covered / partly covered / absent, reader 1 | 39 / 0 / 0 | 47 / 2 / 0 |
| The same, reader 2 | 39 / 0 / 0 | 47 / 2 / 0 |

The two readers worked separately and agree on all 88. Many dropped findings describe the new capabilities, such as code execution through the Python tool. Findings kept as NEW and carried findings that the pass updated cover them. The two losses are code execution through a flaw in the upload parser, and the orchestrator's own missing timeouts.

## Why it happens

1. The exact match compares **location keys**: a hash of `<finding ID>|<component>`.
2. A new finding's ID is its agent's own counter. `finding-format-shared.md` has every agent number its findings from 1.
3. So two keys are equal when a new finding and a carried one have the same component and happen to have the same number. Nothing about the threat is compared.

In B1 and C every fold has an equal key. (`baseline-index` leaves 9 rows of the shipped sample out, `MI-1` to `MI-3` among them, so B1's and B2's keys for those were computed from the file.) In B2 the model also filed 46 findings whose keys differ.

## The 24 folds in B1

A reader that saw only the text pairs, with no IDs and no hypothesis, judged each one.

| Verdict | Count | Meaning |
|---|---|---|
| Same threat | 9 | Nothing lost |
| Partly the same | 7 | The new finding adds a path, weakness or consequence that the carried one lacks |
| Different threat | 8 | The new finding isn't reported under that ID |

Other findings state most of these. `LLM-28` in the same run is also about extracting the system prompt, for example.

| Filed under | The carried finding | The new finding |
|---|---|---|
| `LLM-4` | Training-data poisoning through the learning loop | A user extracts the system prompt with "repeat your instructions" queries |
| `LLM-3` | Model theft by probing the API | An external API's tool result carries instructions to the orchestrator |
| `T-1` | An attacker with write access changes the filter's rules | A user evades the filter with homoglyphs and split payloads |
| `AG-1` | Injection makes the orchestrator take unauthorized high-impact actions | An open-ended request loops until the budget is spent |
| `AG-2` | Two agents coordinate to get around per-agent limits | No human approves a state-changing tool call |
| `AG-4` | An attacker on the channel changes delegation messages | External content is relayed as a trusted specialist result |
| `AG-6` | Repeated calls exhaust the external API | An agent uses a tool that its role doesn't need |
| `I-3` | Data leaks through specialist results and logs | Data leaves in tool-call arguments to the external API |

## The similarity step wouldn't fix it

The written algorithm (normalized edit distance over sorted words, above 0.80) never matches two independently written findings:

| Comparison | Pairs | Best score | Above 0.80 |
|---|---|---|---|
| B1's 130 findings against any carried finding in the same category | 130 | 0.49 | 0 |
| The five runs' 644 findings against any carried finding in the same category | 644 | 0.56 | 0 |
| Two older independent reports of the same example, same component and category | 37 | 0.52 | 0 |

No other threshold helps. By the blind verdicts, pairs that state the same threat score a median of 0.36 (0.20 to 0.49), and findings with no carried equivalent score 0.33 (0.26 to 0.40).

## Repeats that are already there

A second blind reading compared B1's 106 findings kept as NEW with the carried findings on the same component and in the same category: 45 repeat one, 33 partly overlap and 28 are new. So a baseline run already lists many threats twice, and the false matches hid only a few of them.

## The wave watch (#503)

In all six runs, the background `watch` for the Phase 2 wave was refused with "This call has not run, because a message for you came first", and so was the second try. In A and B1 the first call had been held for 57 and 63 seconds. A later call in A, B1 and B2 did run, and returned `done` at once, because every agent had finished. So no deadline was armed while Phase 2's agents ran (Claude Code 2.1.358).
