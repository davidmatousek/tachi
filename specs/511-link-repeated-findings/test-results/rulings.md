# Feature 511: rulings during the build

## W1

**SC-4, next run's baseline digests (PM, 2026-12-28): accepted.** When the next run's baseline has links, two kinds of record of that run may differ: the input digest in the stamp of its `threats.md`, and `baseline_sha256` in its working files.

- **Why:** each is a digest over the baseline's bytes, so it must change when they do. It holds no finding, and no row, ID, status or count depends on its value.
- **Conditions:** the test masks these values only and compares the rest exactly. Any other difference is a defect and needs a new ruling.
- **Text:** SC-4's target has the dated sentence, and US-2 scenario 1 excepts "the digests that SC-4 names".

## W3

**T033 is read a second time, and the second reading decides (G, 2026-12-28, 19:13 UTC, written before the second reading was started).** The first reader's session took the text of our launch script from its standard input, after the measurement's prompt. The script holds no ID, verdict or expected result, and the reader opened only the pairs file and said that it ignored the script. But the protocol says that a reader gets the pairs and the instructions, and nothing else. So a new reader gets the same pairs in the same order with a closed standard input. Its verdicts are the record for SC-7 whatever they are. The first reading's are published beside them. There is no third.
