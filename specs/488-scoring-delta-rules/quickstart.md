# Quickstart: verifying Feature 488

**Rules for every step.**
- **No pytest or extractor in the shared checkout** (the main `tachi` checkout): it re-renders tracked PNGs (#365). Work in the feature worktree or a scratch clone, and check `git status` after every agent returns.
- **No private target** is named in any public text.

## Offline, PR 1

```bash
cd <feature worktree>
python3 -m pytest tests/scripts/test_trust_resolver.py tests/scripts/test_scoring_rules_488.py \
  tests/scripts/test_tachi_scoring_rules.py tests/scripts/test_render_risk_scores.py \
  tests/scripts/test_tachi_stage.py tests/scripts/test_fixture_374.py \
  tests/scripts/test_contract_text_488.py tests/scripts/test_cvss_category_defaults.py -q
```

- **The coverage gate**, as CI runs it: the `f374-offline` invocation in `.github/workflows/tachi-install-fidelity.yml`, with `--cov-config=tests/scripts/coverage-f374.ini`.
- One `test_tachi_parsers.py` case fails locally on Python 3.12, with or without any change; CI's 3.11 and 3.9 jobs are the reference.
- **The `rules-upgrade` fixture variant** is regenerated with `python3 tests/scripts/generate_large_arch_fixture.py --out <dir> --variant rules-upgrade` (the variant is added to `PARTS` in W1). Pinned variants keep their digests.

## Live, PR 1 (W2; record each row in `test-results/`)

Set both `--effort medium` and `CLAUDE_CODE_EFFORT_LEVEL=medium` (KB 27). Install the release candidate into a scratch adopter folder with `install.sh`.

| Row | Command | Record |
|---|---|---|
| L1 | Three times: `/tachi.risk-score <copy of examples/ascii-web-api>` (fresh) | `score_variance.py` over the three; the gateway's reachability and reason (SC-3) |
| L2 | Three times: `/tachi.risk-score <fixture run> --baseline <fixture baseline>`, then once more on its own output | SC-1, SC-8, SC-9 (the last run moves nothing) |
| L3 | `/tachi.risk-score <copy of examples/mermaid-agentic-app>` | Units sent to the scorer (cost); SC-2 |
| L4 | `/tachi.compensating-controls` on L2's output | The new flags are read without error |

## Offline, PR 2

```bash
python3 -m pytest tests/scripts/test_maestro_rules.py tests/scripts/test_reassessment_pass.py \
  tests/scripts/test_likelihood_rubric.py tests/scripts/test_threats_md_join.py \
  tests/scripts/test_tachi_parts.py tests/scripts/test_tachi_stage.py tests/scripts/test_chain_script.py \
  tests/scripts/test_threat_model_checks.py tests/scripts/test_pattern_synthesis.py -q
```

## Live, PR 2 (W4′)

| Row | Command | Record |
|---|---|---|
| L0 | Two `/tachi.threat-model` runs on `examples/mermaid-agentic-app` with **v4.48.7**, in PR 1's W0 | Likelihood distribution before the rubric (RK-9) |
| L5 | The same input, two runs on the release candidate | Likelihood distribution after; layers for name-decided components (SC-5) |
| L6 | `/tachi.threat-model` on the `arch-change` fixture with its baseline, then `/tachi.risk-score` | SC-4(b), SC-4(d), the candidate count, peak context against TW-CTX (800k), SC-7 observed, each reassess dispatch's duration against `WATCH_SECONDS_REASSESS` (L-5), and the closing summary's warnings and Notes (§9) |

At most two attempts per row (TW-L).

## Release checks

- After each merge, a release-please PR opens within about 30 seconds (`gh pr list --state open --search "release-please"`). If none opens, push a `fix(488):` marker commit.
- Before PR 1's branch is deleted, retarget PR 2 to `main`.
- After PR 2's release, tick N9, N10, N11 and N17 on #397, and reopen #397 if it closed itself. Close #414, and comment on #364, #424 and #477.
