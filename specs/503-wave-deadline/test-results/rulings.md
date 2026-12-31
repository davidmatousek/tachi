# T027: Rulings on the Live Runs (2026-12-31)

**By**: product-manager. **Judged against**: the PRD's section 5 and `spec.md`. **Read**: [live-R1](live-R1.md), [live-R2](live-R2.md) (R2 and R2b), [live-R3](live-R3.md), [live-R4](live-R4.md), [live-O](live-O.md), [manual-mode](manual-mode.md), [checkpoint](checkpoint.md), [code-review](code-review.md), [security-review](security-review.md), [gates](gates.md). I read the records, not the transcripts.

**In short.** SC-1, SC-2, SC-3, SC-4 and SC-7, which the merge needs, pass with no repair of a shipped file. **The merge waits for one review step:** security's Round 3 asks for changes (SEC-1 at HIGH, SEC-5 at MEDIUM). The corrected wording is in, and only the reviewer can close it.

## The metrics

| ID | Verdict | Shown by | What it rests on |
|---|---|---|---|
| SC-1 | **Pass** | R1, R2b | 3 of 3 kinds of wave. The watch reported each timeout at the deadline (0 s), with the agent still stuck, and the run went on. Three planted agents never returned. Two returned after the orchestrator's reply. The printed result was the run's own both times: the summary in R1, today's error in R2b. Both processes ended by themselves, 600 s after the last message, with exit code 0. One record came late: ruling 1 |
| SC-2 | **Pass** | R2, R4 | R2: today's error was printed at 1,004 s with 7 of 7 agents still held. R4: through 25 attack trees and the report, with no warning. R2's hold runs to 17:10 and is confirmed when it ends. The metric doesn't depend on it, unless an agent turns out to have been let go before the error |
| SC-3 | **Pass** | R3 | 0 false timeouts. Phase 2 took 552 s of 5,400 (10%), and the re-assessment 214 s of 1,800 (12%) |
| SC-4 | **Pass** | all eight | 20 of 20 waves: R1 5, R2b 3, R2 3, R3 2, R4 1, O1 1, O2 2, O3 3. A watch call ran in every one while an agent was still out. O2's stray call isn't a wave: ruling 2 |
| SC-5 | **Met** (reported, not blocking) | R1, R3, O2, O3 | 37 of 37 replies: 9, 10, 10 and 8. O1 had none |
| SC-6 | **Recorded** | R3, O2 | R3: 10 and 3 slices, about 8,500 tokens, 25 s and 79 s from the last return to its record. O2: 3 and 2 slices, 58 s and 68 s, no token figure. The token figure is an estimate from three clean turns |
| SC-7 | **Pass** | O1, O2, O3 | 3 of 3 completed at default settings and medium effort, which is these models' default. Every return was recorded (14, 24 and 19), none was reported early, and the main session waited inside the call each time. All three orchestrators worked for more than 10 minutes (935, 1,473 and 762 s). O2 is the large system |

**Trip-wires.** TW-DESIGN, TW-FALSE, TW-LARGE (617,218 of 800,000 tokens), TW-CTX and TW-L don't fire. TW-ORD doesn't fire either: the reader's "early report" in O2 is the stray call. TW-CI: the push of `1808511d` is green. **CR-9 is closed** by that push: the `f374-macos` log shows `[macos-python] PASSED`, with 906 passed and none skipped.

**One figure to correct in `live-R3.md`:** the summary gives the orchestrator's context as 506,913 when the run was stopped, and the reading below it gives 535,394 as the highest. Say which is which before SC-6 goes to #515. No verdict depends on it.

## What no run showed

- **The real deadlines.** No run waited 90 or 30 minutes. The timeouts were seen at 300 s, in 10 waves.
- **A coverage-gap wave on the large system,** or any wave of more than 14 agents.
- **In a terminal:** a timeout outside Phase 2, any re-assessment or coverage-gap wave, and a late report in a real run. The late report was seen there only with a stand-in (PB-3).
- **Any system but macOS,** live. CI runs the scripts' tests on Linux too.
- **VS Code, the desktop app and the Agent SDK** (M-2), and a session with background tasks turned off.
- **A full run in Manual mode** (ruling 3), and **a hostile late report** (ruling 4).

## Rulings

### 1. R1's coverage-gap records, 53 s after the deadline: SC-1 passes, and FR-1's words are read as follows

Read literally, FR-1 was missed by 3 s in this wave: a slice is 50 s, and no other return was waiting to be recorded. I don't want to argue that away, so here is why it still passes.

- **FR-1 bounds the wait on the agent.** That wait ended at the deadline, when the watch answered `timed-out`. From then on, nothing depended on the stuck agent. The 53 s were the orchestrator's own turn, in which it wrote two records and the ID map. That turn waits for no agent.
- **The slice bounds how late the watch can notice.** That was 0 s in all 10 waves with a timeout.
- **The other nine waves** had their record 3 to 29 s after the deadline.

**Ruling:** an agent counts as timed out when the watch says so. The time of the record is reported and has no limit of its own. The notes must not promise that a record comes within 50 s. No repair, and no repeat.

### 2. O2's stray Agent call: SC-4 and SC-7 hold, and it goes to #408

- **SC-4 holds.** It counts the waves that have a deadline: Phase 2, coverage gaps and the re-assessment. This call had no brief, no dispatch ID and no record, and came after both of O2's waves were over (454 s, the call at 465 s). The reader takes any Agent call before Phase 5 for a wave.
- **SC-7 holds.** The final reply came at 1,514 s, long after the last wave. All 24 returns of its two waves are recorded, and the call added none.
- **It is still a defect.** The orchestrator broke "Dispatch roster agents only". `Explore` is a built-in type with tools that tachi's threat agents don't have. The call also ran in the foreground, so if it had hung, no deadline would have bounded it. It happened in 1 of 8 runs here and in none of Feature 511's. That is too few to say whether this feature's text plays a part.
- **No fix here.** The rule is already in the text, and more text wouldn't enforce it. #408 is open for exactly this gap: add the call to it as evidence. By Claude Code's documentation, a list of types in a subagent's own `tools` is ignored, so #408's first option can't work. Its second should: a deny rule such as `Agent(Explore)`. Neither was tried here.
- **Before the reader serves #515** (PD-10), it must list such a call apart from the waves.

### 3. The Manual-mode advice: the new wording is right, and the fix wave isn't complete until security closes it

- **Right for the reader.** It names one rule, says where it goes, gives its one gap, and warns against the answer that Claude Code offers. The old advice would have had people allow every `python3` command in the project for good. This was my own note (PM-15), and it was wrong. `plan.md` still quotes it: this ruling replaces it.
- **Two things a reader still needs,** both measured in `manual-mode.md`: the rule serves later runs too, until it is removed, and tachi's other calls still ask. The release notes now say both. The guide should get the same sentence: "The rule stays in force for later runs until you remove it. Other calls that tachi makes still ask."
- **No live run is repeated.** The PRD's table names the orchestrator's wait, the watch script, the slice length and the main session's text. None of them changes.
- **Not complete yet.** Security's Round 3 is CHANGES REQUESTED, and the reviewer who raised a finding closes it. The release notes' layout changed after that review, so the reviewer should read both texts as they stand now.

### 4. Late reports: accepted as shown, with the limit stated

FR-11 asks that a late report changes nothing. Two ordinary ones changed nothing (R1), and the summary was printed again word for word each time. Whether a report that carries planted instructions would be ignored was not tested. The rule is text, with no code behind it. This doesn't block: reports that arrive in time carry the same risk today, and the security review rated it accordingly. The notes say that it wasn't tested. It goes to #360.

### 5. Follow-ups

Not filed. New issues:

| # | Title | Why |
|---|---|---|
| a | `claude -p --bare` doesn't load tachi's commands, and bare mode is to become the default for `-p` | Claude Code's documentation says both. When it happens, unattended runs of tachi stop working without a change on our side. Bare mode also turns background tasks off, so no deadline would apply. The most important one here |
| b | Check the wave deadlines live in VS Code, the desktop app and the Agent SDK | The changelog says that the fault existed there too. The fix is untested there |
| c | Measure a full `/tachi.threat-model` run in Manual mode: what asks, how often, and which narrow rules help | Only the watch's question was measured, in a small session |

Comments on open issues:

| Issue | What to add |
|---|---|
| #408 | O2's stray `Explore` call, and which of its options can work (ruling 2) |
| #360 | A hostile late report isn't tested, for the main session and for the orchestrator (ruling 4) |
| #468 | The 10-minute limit, which may also stop a long scoring or controls batch, and S-5 (T031 has both) |
| #515 | SC-6's figures, and the refused calls: 50 in the five runs that had any (O1 12, O3 9, O2 8, R1 8, R3 13), most of them record writes sent in one message. Every record was written in the end, and no return was lost |

No issue for the image test that timed out once under load (it passes alone), nor for the 21 tests outside CI that already failed before this feature.

## What the fix wave (T028) holds

1. The Manual-mode wording in the guide and the notes. It is written. Add ruling 3's sentence to the guide.
2. Security's closing read of SEC-1 and SEC-5, on both texts.
3. R2's end, and the context figure in `live-R3.md`.

No change to a shipped script, agent, command, test or workflow. No live run is repeated. The guide is read by a test (`test_agent_privilege_guard.py`), so that module runs again before the last push, and that push's CI covers the rest.

## Projection (TW-515)

W0 to W3 took about 125 minutes of elapsed time, against 230 planned. With the plan stage's 50, that is 175 of 426 minutes: **0.41 eng-days spent**. By plan, 95 minutes remain (W4 70, W5 25). **In all about 0.63, limit 1.6. TW-515 doesn't fire.** G checks the arithmetic.

## Closed after this ruling (G, 2026-12-31)

- **R2's hold** ended at 17:10, 916 s after the error, with 7 of 7 agents still held. SC-2's verdict stands.
- **Security's round 4** closed SEC-1 and SEC-5 on both texts.
- **`live-R3.md`** now gives 535,394 tokens, the context when the run was stopped.
- **The guide** has ruling 3's sentence. **The reader** lists a call like O2's apart from the waves.
