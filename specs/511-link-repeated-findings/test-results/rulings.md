# Feature 511: rulings during the build

## W1

**SC-4, next run's baseline digests (PM, 2026-12-28): accepted.** When the next run's baseline has links, two kinds of record of that run may differ: the input digest in the stamp of its `threats.md`, and `baseline_sha256` in its working files.

- **Why:** each is a digest over the baseline's bytes, so it must change when they do. It holds no finding, and no row, ID, status or count depends on its value.
- **Conditions:** the test masks these values only and compares the rest exactly. Any other difference is a defect and needs a new ruling.
- **Text:** SC-4's target has the dated sentence, and US-2 scenario 1 excepts "the digests that SC-4 names".
