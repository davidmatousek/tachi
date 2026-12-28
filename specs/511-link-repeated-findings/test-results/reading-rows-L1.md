# L1's replies against its rows (SC-2b of Feature 502, read again)

**No row states another threat: 0 of 120. But 76 of 120 rows (63%) lost a detail that could change the fix. Neither feature causes it.**

| Verdict | Rows |
|---|---|
| SAME: every detail that would change the fix is there | 44 (37%) |
| LOST DETAIL: still the agent's threat, with a detail left out or changed | 76 (63%), of which the readers marked 8 as borderline |
| DIFFERENT THREAT | **0** |

## Why it was read

In Feature 502's R1, 127 of 128 rows kept their agent's threat text, and the reading found every row the same. In L1 none of 120 did: the orchestrator shortened them all. So R1's reading doesn't speak for L1 (PM, 2026-12-28, [`rulings.md`](rulings.md)).

## Method

Three fresh readers took 40 entries each, side by side. Each entry held one agent's reply and the report's row for it, paired by code from the run's records. The instructions were those of Feature 502's [`reading-R1.md`](../../502-baseline-match-by-code/test-results/reading-R1.md), word for word but for the file names and the count. No reader opened another file or knew the question behind the reading. One reader read R1, so the two readings may be strict to a different degree.

## What gets lost

Mostly part of the advised fix: a limit, an alert, a token check or a second control. Less often it is one of several sources or causes that the threat names. The full list is in the table.

## Is it new?

No. It depends on the run, and it was there before both features. This counts the rows that keep their agent's threat text word for word, by code, in the saved runs:

| Run | tachi | Kept | Reworded |
|---|---|---|---|
| Feature 502's reproduction, A (no baseline) | v4.48.9 | 0 | 124 |
| The same, B2 | v4.48.9 | 5 | 35 |
| The same, C | v4.48.9 | 1 | 55 |
| R1, R2 | Feature 502 | 127, 126 | 1, 0 |
| R3, R4 | Feature 502 | 0, 0 | 125, 121 |
| L1, L3 | Both features | 0, 0 | 120, 128 |

R1 and R2 are the exceptions. B2 and C count only the findings that v4.48.9 gave a row of their own.

## Every entry

| Entry | Report ID | Verdict | Lost or changed detail |
|---|---|---|---|
| 1 | S-10 | LOST DETAIL | JWT checks (pinned JWKS, algorithm allowlist, iss, aud, exp) |
| 2 | S-11 | LOST DETAIL | Theft paths; session ID rotation, idle and absolute timeouts, backend-for-frontend |
| 3 | S-12 | LOST DETAIL | Ingress caller allowlist; network policy |
| 4 | S-13 | LOST DETAIL | Token carries originating user, task ID, jti; short lifetime |
| 5 | S-14 | SAME |  |
| 6 | S-15 | SAME |  |
| 7 | S-16 | LOST DETAIL | Token audience restricted to the Tool Server |
| 8 | S-17 | SAME |  |
| 9 | S-18 | LOST DETAIL | Version check before loading |
| 10 | S-19 | SAME |  |
| 11 | S-20 | SAME |  |
| 12 | S-21 | LOST DETAIL | Restrict key by egress IP |
| 13 | T-10 | LOST DETAIL | Canonicalization steps (NFKC, strip zero-width and bidi, bounded decoding) |
| 14 | T-11 | LOST DETAIL | Verify on reload; alert on unexpected policy change |
| 15 | T-12 | SAME |  |
| 16 | T-13 | LOST DETAIL | Allowlist of parameter ranges |
| 17 | T-14 | SAME |  |
| 18 | T-15 | LOST DETAIL | Per-tool JSON Schemas; route-level egress allowlist |
| 19 | T-16 | LOST DETAIL | Disable or re-check redirects |
| 20 | T-17 | LOST DETAIL | Source allowlisting |
| 21 | T-18 | SAME |  |
| 22 | T-19 | SAME |  |
| 23 | T-20 | LOST DETAIL | Anomaly detection on signals; staged rollout |
| 24 | T-21 | LOST DETAIL | Isolated training pipeline for signing |
| 25 | T-22 | SAME |  |
| 26 | R-10 | SAME |  |
| 27 | R-11 | LOST DETAIL | Field length cap |
| 28 | R-12 | LOST DETAIL | Parent span ID on each record |
| 29 | R-13 | SAME |  |
| 30 | R-14 | SAME |  |
| 31 | R-15 | LOST DETAIL | Intent record contents (caller, user, tool, argument hash, idempotency key) |
| 32 | R-16 | LOST DETAIL | Snapshots must be immutable; target agents in manifest |
| 33 | R-17 | SAME |  |
| 34 | R-18 | LOST DETAIL | Store provider signature |
| 35 | I-10 | LOST DETAIL | Alert on probing sequences |
| 36 | I-11 | SAME |  |
| 37 | I-12 | SAME |  |
| 38 | I-13 | SAME |  |
| 39 | I-14 | SAME |  |
| 40 | I-15 | LOST DETAIL | Cap on free-text length |
| 41 | I-16 | LOST DETAIL | Pinning the checked IP |
| 42 | I-17 | LOST DETAIL | Short-lived, least-scope tokens |
| 43 | I-18 | SAME |  |
| 44 | I-19 | LOST DETAIL | Protect embeddings like source text (borderline) |
| 45 | I-20 | SAME |  |
| 46 | I-21 | LOST DETAIL | Audit Logger stream as source; differential privacy (borderline) |
| 47 | I-22 | LOST DETAIL | Consent as an alternative basis for access |
| 48 | I-23 | LOST DETAIL | Payload capture in proxies |
| 49 | D-12 | LOST DETAIL | Per-client connection limits |
| 50 | D-13 | SAME |  |
| 51 | D-14 | SAME |  |
| 52 | D-15 | LOST DETAIL | Tool results as a context source (borderline) |
| 53 | D-16 | LOST DETAIL | Bounded jittered retries; degraded response |
| 54 | D-17 | SAME |  |
| 55 | D-18 | LOST DETAIL | Per-user quotas; depth and age alerts |
| 56 | D-19 | LOST DETAIL | Argument size limits |
| 57 | D-20 | LOST DETAIL | Compromised API; decompressed size cap; streaming |
| 58 | D-21 | LOST DETAIL | Capacity reserved for clinical retrieval (borderline) |
| 59 | D-22 | LOST DETAIL | Rotation and tiering; aggregating rejection events |
| 60 | D-23 | SAME |  |
| 61 | D-24 | LOST DETAIL | Manipulated training signals as cause |
| 62 | D-25 | LOST DETAIL | Concurrency limit; context and output caps |
| 63 | E-8 | LOST DETAIL | Normalize and decode input before classification |
| 64 | E-9 | SAME |  |
| 65 | E-10 | LOST DETAIL | Precondition that some content is restricted (borderline) |
| 66 | E-11 | LOST DETAIL | Own workload identity; token names resources and user |
| 67 | E-12 | SAME |  |
| 68 | E-13 | LOST DETAIL | Caller authentication; strict argument schemas |
| 69 | E-14 | LOST DETAIL | Staged rollout and rollback; signal provenance |
| 70 | E-15 | LOST DETAIL | Registry write scoped to a release pipeline (borderline) |
| 71 | E-16 | LOST DETAIL | Assumption that the store holds patient records (borderline) |
| 72 | E-17 | LOST DETAIL | Restrict and review ingestion (borderline) |
| 73 | AG-9 | SAME |  |
| 74 | AG-10 | LOST DETAIL | Tool server verifies the approval token |
| 75 | AG-11 | LOST DETAIL | Argument constraints in the token |
| 76 | AG-12 | SAME |  |
| 77 | AG-13 | SAME |  |
| 78 | AG-14 | SAME |  |
| 79 | AG-15 | LOST DETAIL | Train only on curated, provenance-tagged signals |
| 80 | AG-16 | LOST DETAIL | Abstain triggers (missing data, weak retrieval, high risk) |
| 81 | AG-17 | LOST DETAIL | "out-of-band" confirmation; per-call logging |
| 82 | AG-18 | LOST DETAIL | enforcement at MCP Tool Server |
| 83 | AG-19 | LOST DETAIL | enforcement at MCP Tool Server; short-lived tokens |
| 84 | AG-20 | SAME |  |
| 85 | AG-21 | LOST DETAIL | reject on drift; re-check on tools/list_changed |
| 86 | AG-22 | LOST DETAIL | raw-response logging and anomaly alerts; size limits |
| 87 | AG-23 | SAME |  |
| 88 | AG-24 | LOST DETAIL | label propagation into aggregated results |
| 89 | AG-25 | LOST DETAIL | signed messages |
| 90 | AG-26 | LOST DETAIL | exclusion criteria for traces; signed versions and rollback |
| 91 | AG-27 | SAME |  |
| 92 | AG-28 | SAME |  |
| 93 | AG-29 | LOST DETAIL | confidence-score tie; social-proof framing; user-pressure path |
| 94 | LLM-17 | LOST DETAIL | decoding encoded input; per-user rate limit; delegation authorization |
| 95 | LLM-18 | SAME |  |
| 96 | LLM-19 | LOST DETAIL | enforcement at MCP Tool Server; egress allowlist |
| 97 | LLM-20 | SAME |  |
| 98 | LLM-21 | LOST DETAIL | per-task allowlist; enforcement at MCP Tool Server |
| 99 | LLM-22 | LOST DETAIL | taint label kept on Specialist Result |
| 100 | LLM-23 | SAME |  |
| 101 | LLM-24 | LOST DETAIL | clinician review |
| 102 | LLM-25 | LOST DETAIL | human approval; signed versions and rollback |
| 103 | LLM-28 | LOST DETAIL | de-duplication, drift checks, base-model comparison |
| 104 | LLM-29 | LOST DETAIL | dataset-to-model lineage |
| 105 | LLM-26 | LOST DETAIL | hash verification at retrieval |
| 106 | LLM-27 | LOST DETAIL | source tag carried through channel and logs |
| 107 | LLM-30 | SAME |  |
| 108 | LLM-31 | SAME |  |
| 109 | LLM-32 | LOST DETAIL | cost alerting; per-session budget |
| 110 | LLM-33 | LOST DETAIL | filtering of sub-agent relayed content; credential store; block logging |
| 111 | LLM-34 | SAME |  |
| 112 | LLM-35 | SAME |  |
| 113 | LLM-36 | LOST DETAIL | model inventory; bulk-download alerts |
| 114 | LLM-37 | LOST DETAIL | exclude free-text patient data; membership-inference tests |
| 115 | LLM-40 | SAME |  |
| 116 | LLM-41 | LOST DETAIL | urgency escalation trigger; reviewer ID tag |
| 117 | LLM-42 | LOST DETAIL | exclude expired guidance; refresh cadence |
| 118 | LLM-43 | LOST DETAIL | clinician referral; out-of-scope queries |
| 119 | LLM-38 | SAME |  |
| 120 | LLM-39 | SAME |  |
