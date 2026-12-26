# P-12: the calibration advisory's thresholds (T047)

**Ruling (PM, 2026-12-23): both thresholds are confirmed, unchanged.** `CALIBRATION_MIN_FINDINGS` = 30 and `CALIBRATION_GAP_POINTS` = 15. Set (a) fires and set (b) doesn't, which is P-12's rule for keeping them.

**The test** (contracts/pr2-detection.md §8): both groups hold at least 30 findings, and `100 × |a × B − b × A| ≥ 15 × A × B`, for a of A and b of B findings rated HIGH for likelihood. `AGP-` findings aren't counted.

## Results

"To flip" is the smallest number of findings in one group whose HIGH rating would have to change, with the group sizes fixed, to turn the result around.

| Set | HIGH counts | Shares | Gap (points) | Result | Margin to 15 | To flip |
|---|---|---|---|---|---|---|
| **(a)** #397: NEW against carried | 1/185, 44/202 | 0.5%, 21.8% | 21.24 | **Fires** (required) | 6.24 | 12 |
| **(b)** Typed-agent runs 1 and 2 | 1/105, 2/67 | 1.0%, 3.0% | 2.03 | **Quiet** (required) | 12.97 | 9 |
| **(b)** Runs 1 and 3 | 1/105, 2/80 | 1.0%, 2.5% | 1.55 | **Quiet** (required) | 13.45 | 11 |
| **(b)** Runs 2 and 3 | 2/67, 2/80 | 3.0%, 2.5% | 0.49 | **Quiet** (required) | 14.51 | 10 |
| **(c)** 12 of 41 against run 1 | 12/41, 1/105 | 29.3%, 1.0% | 28.32 | Fires | 13.32 | 6 |
| **(c)** against run 2 | 12/41, 2/67 | 29.3%, 3.0% | 26.28 | Fires | 11.28 | 5 |
| **(c)** against run 3 | 12/41, 2/80 | 29.3%, 2.5% | 26.77 | Fires | 11.77 | 5 |
| **(d)** The two L0 runs | 12/70, 10/67 | 17.1%, 14.9% | 2.22 | Quiet | 12.78 | 9 |
| **(d)** Run 1 against the fixture's carried findings | 1/105, 116/405 | 1.0%, 28.6% | 27.69 | Fires | 12.69 | 14 |
| **(d)** Run 2 against the same | 2/67, 116/405 | 3.0%, 28.6% | 25.66 | Fires | 10.66 | 8 |
| **(d)** Run 3 against the same | 2/80, 116/405 | 2.5%, 28.6% | 26.14 | Fires | 11.14 | 9 |

**The margin.** The smallest gap that fires is 21.24 points, in (a). The largest that doesn't is 2.22, in (d)'s L0 pair. Any whole number from 3 to 21 would separate them, and 15 keeps more room on the quiet side.

**Where the counts come from**
- **(a), (b), (c):** the PRD's N9 row. The group sizes of (b) match the F-374 live records (105, 67 and 80 NEW findings).
- **(d), L0:** recounted from the two runs' `threats.md` files. They match `live-L0-control.md`, except that run 2 is 10 of 67 here and 10 of 68 there. The record's total includes one `AGP-` finding, which the advisory leaves out.
- **(d), fixture:** recounted from `tests/scripts/fixtures/large_arch/baseline/threats.md`. It has 408 rows, 3 of them `AGP-`, which leaves 116 HIGH of 405. All of them count as carried in a run against it. Runs 1 and 2 each resolved one finding, so they carried 116 of 404, which moves the gap by less than 0.1 point.

## What the numbers don't show

1. **The advisory will fire on the large fixture.** All three typed-agent runs would have printed it, because the fixture's generator set the carried ratings and no agent did. A note there, L6 included, isn't a defect when at least 30 findings are NEW. Silencing it for all three would take a threshold of 28 points, and (a) would then be missed.
2. **(c) isn't evidence of an older build.** The fixture baseline's own 41 NEW rows hold exactly 12 HIGH, and no record in the repository names another source for "12 of 41". So (c) is treated here as a synthetic set. It stays useful as a test, and the ruling doesn't rest on it.
3. **No set tests the 30 from below.** The smallest group here has 41 findings. At 30 against 30, one finding is 3.3 points, and 5 extra HIGH ratings can fire the advisory. If both groups truly had 15% HIGH, as in L0, chance alone would fire it in about 10% of runs at 30 against 30, and 3% at 30 against 202. That is acceptable for a note that changes no rating, status or exit code, and whose text says that the difference may be legitimate. A smaller minimum isn't.
4. **(b) and L0 compare NEW findings with NEW findings.** They measure noise between runs, not a real NEW-against-carried pair.

**For T052:** use the counts in the table, with 10 of 67 for L0's second run. Expected: (a) and (c) fire, (b) and the L0 pair stay quiet, and the three fixture pairs fire.
