# Environment Variables Contract

**Last Updated**: 2027-01-01
**Owner**: DevOps Agent
**Scope**: Adopter-facing, test-only, and CI-only environment variables for the upstream template repository.

---

## Overview

This document is the single source of truth for environment variables read by template scripts, CI workflows, and test harnesses. Variables fall into two categories:

1. **Adopter-facing** — variables that adopter projects set in their own environments (e.g., `AOD_BOOTSTRAP_*`, `CI`, `FORCE_RETAG`, `AOD_FETCH_TIMEOUT`). The bulk of these are documented in `CI_CD_GUIDE.md` → "Update-Script Environment Variables" and in `docs/guides/DOWNSTREAM_UPDATE.md`. Adopter-facing variables introduced by individual hardening features (e.g., F-256 `AOD_FETCH_TIMEOUT`) are mirrored below for cross-reference.
2. **Test-only / CI-only** — variables used solely by the test harness or CI workflows for determinism, fixture regeneration, or matrix isolation. These are NOT public contract and NOT for production use. Documented below.

---

## F-256 Source-Pattern-Hardening Adopter Variable

**Added in Feature 256** (Source-Pattern Hardening, PR #257, merged 2026-05-05).

This variable is **adopter-facing** — adopters MAY set it in their own environments (typically CI runners) to bound the wall-clock cost of `git clone` operations performed by `aod_template_fetch_upstream` (invoked transitively by `/aod.update` and `make update`). It is read by `.aod/scripts/bash/template-git.sh` and validated against a strict regex BEFORE any clone is attempted (Q-3 footgun-rejection ruling).

| Variable | Default | Read at | Purpose |
|----------|---------|---------|---------|
| `AOD_FETCH_TIMEOUT` | `60` (seconds; positive integer) | `.aod/scripts/bash/template-git.sh:98` (within `aod_template_fetch_upstream`) | Caps the wall-clock duration of the `git clone` subprocess that fetches the upstream template. On expiry, the watchdog SIGTERMs the clone PID, the partial checkout at `destdir` is `rm -rf`'d, and the function returns exit `9` with stderr `[aod] ERROR: upstream fetch timed out after ${seconds}s for url=<url> ref=<ref>`. Default of 60s matches the pre-F-256 implicit ceiling typical adopters expect; CI runners that want a tighter ceiling (e.g., for fail-fast on hung upstreams) can pass `AOD_FETCH_TIMEOUT=10` or similar. |

**Validation contract** (per ADR-040 + spec FR-7 + Q-3 ruling):

- Regex: `^[1-9][0-9]*$` (positive integer; rejects `0`, leading-zero forms like `01`, signed forms like `+5`, decimals, non-numeric strings, and the empty string).
- Validation runs BEFORE the clone is attempted — invalid values cause exit `1` with stderr `[aod] ERROR: AOD_FETCH_TIMEOUT must be a positive integer (default 60); rejected: '<value>'`. The clone subprocess never starts, so the failure is fast and free of partial-checkout cleanup concerns.
- Footgun rejection: `AOD_FETCH_TIMEOUT=0` is treated as malformed (not as "no timeout") because a zero-second timeout would unconditionally kill every clone before it could resolve DNS. The Q-3 PRD adjudication explicitly chose loud-rejection over silently treating it as the default.

**Exit-code contract**:

| Exit | Meaning |
|------|---------|
| `0` | Clone succeeded within the configured budget. |
| `1` | `AOD_FETCH_TIMEOUT` rejected by validation (not numeric, zero, leading-zero, etc.). The clone never started. |
| `9` | Clone exceeded the configured timeout. The watchdog SIGTERM'd the clone PID and removed the partial checkout. |

**Adopter usage examples**:

```bash
# CI runner — tight ceiling for fail-fast on hung upstream:
AOD_FETCH_TIMEOUT=15 make update

# Slow corporate proxy — relaxed ceiling:
AOD_FETCH_TIMEOUT=120 /aod.update

# Default — most adopter workstations:
make update    # 60s ceiling applied automatically
```

**Watchdog process-leak invariant** (per L-1 mitigation in spec): if the outer script (`init.sh` or `update.sh`) is interrupted (Ctrl+C) BEFORE the watchdog fires, `aod_template_fetch_upstream` traps `INT TERM EXIT` and kills the watchdog subshell on the way out — preventing orphaned `sleep ${AOD_FETCH_TIMEOUT}` processes from continuing in the background. Adopters should NOT rely on `wait` against the watchdog PID directly; the in-function trap is the canonical cleanup path.

**Reference**: `docs/architecture/02_ADRs/ADR-040-config-file-parsing-hardening.md` §Stream 4 Watchdog. Spec FR-7 + AC-7.1..AC-7.5 + SC-8 + SC-9 in `specs/256-source-pattern-hardening/spec.md`. Test coverage: `tests/scripts/test_template_git_clone_timeout.py` (6 cases — hanging-upstream timeout at varied seconds, exit-1 footgun rejection for `0` / non-numeric / leading-zero, fast-clone happy path with no zombie watchdog).

---

## F-248 Substitution-Surface Test Variables

**Added in Feature 248** (Substitution Surface Hardening, PR #249, merged 2026-05-04).

These variables are read by `scripts/init.sh` and used by the F-248 test suite (`tests/scripts/test_init_sh_*.py`) and the baseline-regeneration script (`tests/fixtures/regenerate-baseline.sh`) to make placeholder substitution byte-deterministic. They are **test-only** — production invocations of `scripts/init.sh` MUST NOT set them.

| Variable | Default | Read at | Purpose |
|----------|---------|---------|---------|
| `AOD_RATIFICATION_DATE_OVERRIDE` | unset (falls back to `date +%Y-%m-%d`) | `scripts/init.sh:123` | Pins the constitution `RATIFICATION_DATE` substitution to a fixed value (typically `2026-05-04` for the F-248 baseline). Used by `tests/fixtures/regenerate-baseline.sh` and by the F-248 pytest fixtures to produce byte-deterministic init output. NOT for production use — production invocations rely on the `date(1)` fallback. |
| `AOD_CURRENT_DATE_OVERRIDE` | unset (falls back to `date +%Y-%m-%d`) | `scripts/init.sh:124` | Pins the `CURRENT_DATE` substitution to a fixed value. Same pattern and constraints as `AOD_RATIFICATION_DATE_OVERRIDE`. NOT for production use. |

**Why two variables, not one**: `RATIFICATION_DATE` and `CURRENT_DATE` are semantically distinct — the constitution's ratification date is a one-time historical record, while `CURRENT_DATE` is a refresh-on-init timestamp. Bundling them into a single override would conflate the two and risk masking a regression where one is updated and the other is not. The two-variable contract is intentional and stable.

**Production invariant**: `scripts/init.sh` MUST NOT change the fallback expression (`$(date +%Y-%m-%d)`) without a coordinated update to `regenerate-baseline.sh`. Any change to the date-formatting string would invalidate the entire `tests/fixtures/init-baseline-tree/` snapshot.

**Local test invocation** (matches `tests/fixtures/regenerate-baseline.sh:95-96`):

```bash
AOD_RATIFICATION_DATE_OVERRIDE=2026-05-04 \
  AOD_CURRENT_DATE_OVERRIDE=2026-05-04 \
  bash scripts/init.sh
```

**CI invocation**: the F-248 pytest workflow (`tachi-pytest.yml`) does NOT set these variables directly — instead, the test fixtures invoke them via `tests/scripts/init_sh_helpers.run_init_in_clone()` after the helper sets a deterministic value. This isolates per-test determinism from cross-test fixture coupling.

**Reference**: `docs/architecture/02_ADRs/ADR-038-placeholder-substitution-strategy.md` §Test Coverage. Spec FR-001..FR-011 in `specs/248-substitution-surface-hardening/spec.md`.

---

## F-129 Update-Script Test-Harness Overrides

**Added in Feature 129** (Downstream Template Update Mechanism).

These variables are read by `scripts/check-manifest-coverage.sh`, `scripts/check-extract-coverage.sh`, and the BATS test harness for fixture isolation. They are **NOT public contract** — adopter projects MUST NOT rely on them, and they may change without notice between template releases.

| Variable | Default | Purpose |
|----------|---------|---------|
| `AOD_COVERAGE_FILES` | derived from `git ls-files` | BATS-only override for the file list passed to coverage validators. Newline-separated. |
| `AOD_COVERAGE_MANIFEST` | `<repo_root>/.aod/template-manifest.txt` | BATS-only override for the manifest path under test. |
| `AOD_COVERAGE_REPO_ROOT` | `git rev-parse --show-toplevel` | BATS-only override for the repo-root path. |
| `AOD_COVERAGE_EXTRACT_SH` | `<repo_root>/scripts/extract.sh` | BATS-only override for the `extract.sh` path under test (F128). |
| `AOD_COVERAGE_EXTRACTIGNORE` | `<repo_root>/.extractignore` | BATS-only override for the `.extractignore` path under test (F128). |

**Why these exist**: the BATS suite (`tests/integration/*.bats`) needs to construct synthetic fixtures under `$BATS_TEST_TMPDIR` and run the validators against them, not against the live repo. The override variables let each test build a self-contained fixture graph without touching production paths.

---

## F-282 / F-5 Pre-commit Secret-Scanning — No New Environment Variables

**Added in Feature 282 / F-5** (Pre-commit Secret-Scanning Defaults, PR #283, merged 2026-05-10). For cross-reference: F-5 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The adjacent contracts F-5 interacts with are:

- `SKIP=gitleaks` — pre-existing pre-commit framework env var (NOT tachi-specific). Single-commit bypass for the gitleaks hook only — other hooks still run. Documented in `docs/standards/PRECOMMIT_HOOKS.md` §4.1 as the recommended bypass for one-off commits with intentional credential-shaped content.
- `pre-commit` framework version floor: enforced via the `pre-commit --version` shell call inside `scripts/init.sh`, NOT via an environment variable. Below v3.5.0 the init script logs a WARN with upgrade guidance and continues — does NOT abort.
- `--precommit` / `--no-precommit` flags on `scripts/init.sh`: CLI-level, NOT env-var-level. The flags affect first-run init only; post-init opt-out is `pre-commit uninstall`.

The CI parity workflow at `.github/workflows/gitleaks.yml` reads no environment variables either — gitleaks version (`v8.30.1`) and SHA256 checksum (`551f6fc83ea457d62a0d98237cbad105af8d557003051f41f3e7ca7b3f2470eb`) are hardcoded constants in the workflow YAML, intentionally NOT externalized to env vars or repository secrets. Bumping gitleaks requires editing both constants together (see `docs/devops/CI_CD_GUIDE.md` → "Gitleaks CI Parity Workflow (F-282 / F-5)" → Bumping gitleaks).

**Reference**: `docs/architecture/02_ADRs/ADR-042-pre-commit-secret-scanning-default.md` §Decision. Spec FR-001..FR-013 in `specs/282-pre-commit-secret-scanning-defaults/spec.md`. Policy log: `docs/standards/PRECOMMIT_HOOKS.md`.

---

## F-302 / F-260b Asset-Tag Output Wiring — No New Environment Variables

**Added in Feature 302 / F-260b** (Asset-Tag Output Wiring, PR #303, merged 2026-06-01). For cross-reference: F-302 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The feature wires @north-echo's asset-sensitivity tags end-to-end through the output stack (schema field + populator + `threats.md` serialization + SARIF emission) and adds CI protection for the asset-tag test suite via the `tachi-pytest.yml` matrix. The CI delta is a path-filter + pytest-invocation lock-step addition only — it reads no environment variables (the matrix uses the existing `pytest>=8` / `pytest-timeout>=2` / `pyyaml>=6` dependency contract documented for the F-248/F-256 suites above; `--timeout=1080` is a hardcoded flag, not an env var).

**Reference**: `docs/architecture/02_ADRs/ADR-046-asset-tag-output-wiring.md`. Spec FR-008 (CI wiring) + FR-009 (regression protection) in `specs/302-asset-tag-output-wiring/spec.md`. Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow".

---

## F-183 Citation Link-Rot Monitor — No New Environment Variables

**Added in Feature 183** (Citation-URL Link-Rot Monitoring, PR #330, merged 2026-06-15, release v4.44.0). For cross-reference: F-183 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The feature ships one scheduled GitHub Actions workflow (`.github/workflows/tachi-citation-linkrot.yml`) that runs `scripts/check-citation-urls.py` on a weekly cron + manual `workflow_dispatch` to probe citation URLs and reconcile a single self-healing GitHub tracking issue.

The only environment value the workflow references is the **ambient `GITHUB_TOKEN`**, surfaced to the `gh` CLI via the `GH_TOKEN` env var:

| Reference | Value | Notes |
|-----------|-------|-------|
| `GH_TOKEN` | `${{ secrets.GITHUB_TOKEN }}` | The **ambient token automatically provisioned by GitHub Actions** for every workflow run. NOT a Personal Access Token (PAT), NOT a new repository secret — `secrets.GITHUB_TOKEN` is built in and requires zero configuration by adopters or maintainers. Scoped by the workflow's `permissions:` block to `contents: read` + `issues: write` (least privilege, NFR-005). Used by `gh issue` commands to create/edit/comment/close the tracking issue. |

There is **no new secret to provision**. The `workflow_dispatch` input `inject_sentinel_rot` is a workflow input (boolean, default `false`), not an environment variable. The pip dependency contract is `pyyaml>=6` only (no new runtime dependency).

**Reference**: `specs/183-citation-url-link-rot-monitoring/spec.md` (NFR-005 least privilege). Workflow contract: `specs/183-citation-url-link-rot-monitoring/contracts/workflow.md`. Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Citation Link-Rot Monitor (F-183 / #183)".

---

## F-281 CI & Governance Hardening Tail — No New Environment Variables

**Added in Feature 281** (CI & Governance Hardening Tail, F-4/F-5 follow-ups; PR #347, merged 2026-07-01). For cross-reference: F-281 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The feature ships one new CI workflow (`.github/workflows/tachi-permissions-verify.yml`) that checks `.claude/settings.json` ↔ `docs/standards/CLAUDE_PERMISSIONS.md` sync via `jq empty`, the reused #280 AC-2 cross-check script, and two doc-presence greps — all file-content assertions, none of which read or require an environment variable. The workflow's `permissions: contents: read` scope needs no secrets or tokens beyond the ambient checkout.

**Reference**: `specs/281-ci-governance-hardening-tail/spec.md`. Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Permissions-Verify Workflow".

---

## F-295 Post-Merge Verification Runs — No New Environment Variables

**Added in Feature 295** (F-292 Post-Merge Verification Runs — T017 + T026, PR #353, merged 2026-07-04). For cross-reference: F-295 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The feature executed two previously-deferred F-292 verification runs and landed one enabling code change — FR-014 input-path-derived `artifactLocation.uri` in `scripts/generate-threats-sarif.py`, covered by 4 assertions added to the existing test suite. The only CI-surface delta is a path-filter addition: `scripts/generate-threats-sarif.py` was added to `tachi-pytest.yml`'s trigger paths (lock-step convention per F-250; no new job, step, or workflow). The planned User Story 3 byte-identity CI check (new test module + full workflow wiring for the new `multi-tenant-rag-app` baseline) did **not** ship — it was structurally deferred to defect Issue #356 after the T026 Cat 6 gate failed; do not treat it as landed.

`SOURCE_DATE_EPOCH=1700000000` was set as a shell-level convention during the T026 verification run (the same convention referenced by ADR-021 and used across many prior features for byte-deterministic PDF/SARIF regen comparisons) — it is **not** read by any script via `os.environ`/`getenv` in this codebase and is **not** new env-var infrastructure. `scripts/generate-threats-sarif.py` remains timestamp-free; its regen determinism is by construction, not by this variable.

**Reference**: `specs/295-f292-verification-runs/spec.md` (User Story 2 AC-1/AC-3, User Story 3). Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow" → "Feature History".

---

## F-362 OWASP LLM Top 10 2026 Remap — No New Environment Variables

**Added in Feature 362** (Remap OWASP LLM Top 10 Coverage to the 2026 Edition, PR #363, merged 2026-08-12). For cross-reference: F-362 introduces **no new environment variables** of any kind (adopter-facing, test-only, or CI-only). The feature re-keys the OWASP LLM Top 10 catalog to the 2026 edition (schema + catalog data + SARIF taxa derivation) and is a docs/schemas/tests-only change with no deployment-surface impact. The CI-surface delta is two lock-step path-filter additions, both in existing workflows:

- `tachi-pytest.yml`: `tests/scripts/test_owasp_2026_contract.py` added to both the `&hardening_paths` filter and the `python -m pytest` invocation (T017 — `normalize_owasp_id` D2 covering matrix + FR-012a derived-taxa contract), alongside `scripts/generate-risk-scores-sarif.py` and `schemas/taxonomy/owasp.yaml` added to the path filter only (architect MEDIUM-1 — the FR-012a emitter and its catalog derive-source must trigger their own gate). Gated module count grows from 15 to 16.
- `tachi-catalog-drift.yml`: `docs/standards/OWASP_COVERAGE.md` added to the `&drift_paths` filter (T020 — a doc-only edition edit must also fire the drift guard's new D5 consistency check).

Neither change reads or introduces an environment variable — both are pure `paths:` trigger-list (+ one pytest-invocation line for T017) lock-step edits per the F-250 convention.

**Since Feature 374, PR 2 (2026-11-25):** `normalize_owasp_id` retired with the old `scripts/generate-threats-sarif.py`, and so did its matrix in `test_owasp_2026_contract.py` (ADR-048's 2026-11-25 note). The module stays in `tachi-pytest.yml` with the FR-012a taxa contract and two cases on the rewritten generator. No environment variable is involved.

**Reference**: `specs/362-remap-owasp-llm-top10-2026/spec.md` (FR-012a). Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow" → "Feature History" and → "Tachi Catalog Drift Guard Workflow" → "Feature History".

---

## F-373 Report-Posture Typst Gate — Test-Only CI Variable

**Added in Feature 373** (Adopter Install + Output Fidelity Fixes, PR #375, merged 2026-10-10, patch release v4.48.1 pending). F-373 is overwhelmingly a no-new-env-var feature — the manifest-completeness and extraction-fidelity guards, the K3 installer suite, and the Gemini image-model rename (`gemini-3-pro-image` / `gemini-3.1-flash-image`, both GA, replacing the shut-down `-preview` chain) are lock-step CI path-filter/invocation deltas or literal string changes, none of which read or introduce an environment variable. One **test-only / CI-only** variable is a genuine exception:

| Variable | Default | Read at | Purpose |
|----------|---------|---------|---------|
| `TACHI_REQUIRE_TYPST` | unset (missing Typst is an ordinary test skip) | `tests/scripts/test_report_posture_contract.py` and `tests/scripts/test_write_confinement.py` (each module's `_require_typst()`) | **Test-only / CI-only — NOT public contract.** Every environment without this variable set treats a missing `typst` CLI as an ordinary `pytest.skip`, matching the suite's existing presence-guard idiom. When set to `1`, a missing `typst` instead fails the test outright. It is set unconditionally to `"1"` by the `report-posture` job in the new `.github/workflows/tachi-install-fidelity.yml` workflow, which provisions Typst itself via `typst-community/setup-typst@v5` — the variable exists purely so a future break in that provisioning step reddens CI instead of silently downgrading the posture gate to a no-op. Adopters and local developers without Typst installed are unaffected; do not set this variable outside the `report-posture` job. |

**Reference**: `specs/373-adopter-install-output-fidelity/spec.md` NFR-7 (FR-K13.4 stale-data gate). Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Install Fidelity Workflow" → "report-posture job".

---

## F-391 Isolated and Auditable Operation (Part A) — Adopter Variable

**Added in Feature 391, Part A** (Isolated and Auditable Operation, PR #392, merged 2026-11-21, patch release v4.48.3 pending). One new variable, and it is **adopter-facing and opt-in**: a person who launches Claude Code on Linux or WSL2 with the isolated-operation session profile sets it so the report step's diagram renderer can start. The canonical adopter documentation is the installed runbook, `docs/guides/ISOLATED_OPERATION_TACHI.md` (§6, "Linux and WSL2"); this section mirrors the contract for cross-reference.

| Variable | Default | Read at | Purpose |
|----------|---------|---------|---------|
| `TACHI_MMDC_PUPPETEER_CONFIG` | unset (`mmdc` is started with no `-p` flag) | `scripts/extract-report-data.py` (`_mmdc_puppeteer_args()`, applied at both `mmdc` call sites: the attack-tree render and the attack-chain render) | **Adopter-facing, opt-in — for sandboxed Linux and WSL2 sessions only.** When set to the absolute path of an existing regular file (a puppeteer launch config), the extractor passes `-p <path>` to every `mmdc` run. The runbook's recipe points it at a file that holds `{"args": ["--no-sandbox"]}`, because Chromium, which `mmdc` starts, cannot create user namespaces inside Claude Code's sandbox on Linux and WSL2. Any other value — empty, a relative path, a path that does not exist, a directory — ends the run with an error that names the variable; it is never ignored. The check runs only when a diagram is about to render, and today it surfaces as an uncaught exception, a traceback and exit 1 (#410). Leave it **unset** on macOS, where the flag does not let Chromium start inside the sandbox, and in every run outside Claude Code's sandbox, where Chromium keeps its own sandbox. The recipe is not yet run live on Linux or WSL2. |

**Test coverage**: `tests/scripts/test_write_confinement.py` (X-1) drives the real extractor at each call site through a stub `mmdc` that records its arguments: unset gives no `-p`; an absolute regular file reaches the stub as `-p <path>`; an empty, relative, missing or directory value stops the run with an error that names the variable and starts no render. These cases need no Typst. The module's command runner removes `PYTHONDONTWRITEBYTECODE` and `TACHI_MMDC_PUPPETEER_CONFIG` from the child's environment (the X-1 cases then set the second on purpose), so a developer's shell setting can neither leak in nor mask a regression.

**No other new variables.** `TACHI_REQUIRE_TYPST` (F-373 section above) is now also read by `test_write_confinement.py`, in the same `report-posture` job; its contract is unchanged. `scripts/check-agent-privileges.py` reads no tachi-defined variable: it removes `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_PREFIX` from the environment of its `git ls-files` child, so an exported value cannot redirect it. A run's writes are confined to its output directory and `$TMPDIR`, the standard per-user temporary-directory variable that Python's `tempfile` and Chromium use; it is not tachi-defined. None of the other F-391 CI additions (the privilege-guard step, the SC-A4 assertion, the two new `tachi-pytest.yml` modules) reads a tachi-defined variable.

**Reference**: `docs/guides/ISOLATED_OPERATION_TACHI.md` §6; `docs/standards/CLAUDE_PERMISSIONS.md` §8.6 (child processes); `specs/391-isolated-auditable-operation/plan.md` AD-9. Workflow walkthrough: `docs/devops/CI_CD_GUIDE.md` → "Tachi Permissions-Verify Workflow", → "Tachi Install Fidelity Workflow" and → "Tachi Pytest Workflow" → "Feature History".

---

## Cross-References

- **Adopter-facing update env vars**: `docs/devops/CI_CD_GUIDE.md` → "Update-Script Environment Variables" (`CI`, `FORCE_RETAG`, `AOD_UPDATE_TMP_DIR`, `AOD_BOOTSTRAP_*`, `AOD_UPSTREAM_URL`, `YES`, `SKIP_MARKER`).
- **Adopter-facing fetch-timeout var (F-256)**: `AOD_FETCH_TIMEOUT` documented above. Read by `.aod/scripts/bash/template-git.sh` to bound `git clone` wall-clock cost. Default 60s; positive-integer validation; exit 9 on timeout, exit 1 on invalid value.
- **Adopter scaffold env vars (Playwright E2E)**: `docs/devops/CI_CD_GUIDE.md` → "Playwright E2E in Adopter CI (FastAPI Stack Packs)" (`TEST_DATABASE_URL`, `TEST_SECRET_KEY`, `BACKEND_TEST_PORT`, `FRONTEND_TEST_PORT`).
- **`/aod.deliver` exit codes** (consumed by CI scripts, not env vars): `docs/devops/CI_CD_GUIDE.md` → "/aod.deliver Exit-Code Contract".
- **F-5 / F-282 pre-commit secret-scanning** (no new env vars; framework-level `SKIP=gitleaks` bypass only): `docs/standards/PRECOMMIT_HOOKS.md` §4. CI parity workflow: `docs/devops/CI_CD_GUIDE.md` → "Gitleaks CI Parity Workflow (F-282 / F-5)".
- **F-302 / F-260b asset-tag output wiring** (no new env vars; CI lock-step path-filter + pytest-invocation delta only): `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow". Section above documents the no-env-var scope.
- **F-183 citation link-rot monitor** (no new env vars; ambient `GITHUB_TOKEN` via `GH_TOKEN` only, no PAT/secret): `docs/devops/CI_CD_GUIDE.md` → "Tachi Citation Link-Rot Monitor (F-183 / #183)". Section above documents the no-env-var scope and the ambient-token reference.
- **F-338 restore substitution hardening** (no new env vars; CI trigger change only — `push: branches: [main]` added to `tachi-pytest.yml` to defend against direct-to-`main` hardening clobber, PR #340, v4.45.1): `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow" → "Trigger Design (F-338)". `AOD_FETCH_TIMEOUT` (the restored watchdog var) was introduced by F-256 and is documented in the F-256 section above.
- **F-281 CI & governance hardening tail** (no new env vars; new dual-trigger `tachi-permissions-verify.yml` CI gate — `jq empty` + reused #280 AC-2 cross-check + doc-presence greps, PR #347, 2026-07-01): `docs/devops/CI_CD_GUIDE.md` → "Tachi Permissions-Verify Workflow". Section above documents the no-env-var scope.
- **F-295 post-merge verification runs** (no new env vars; CI lock-step path-filter addition only — `scripts/generate-threats-sarif.py` added to `tachi-pytest.yml` trigger paths, PR #353; `SOURCE_DATE_EPOCH` used as a run convention only, not read by any script; US-3 CI wiring deferred to #356): `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow" → "Feature History". Section above documents the no-env-var scope.
- **F-362 OWASP LLM Top 10 2026 remap** (no new env vars; CI lock-step path-filter additions only — `test_owasp_2026_contract.py` + 2 guarded source paths added to `tachi-pytest.yml`, `docs/standards/OWASP_COVERAGE.md` added to `tachi-catalog-drift.yml`, PR #363): `docs/devops/CI_CD_GUIDE.md` → "Tachi Pytest Workflow" → "Feature History" and → "Tachi Catalog Drift Guard Workflow" → "Feature History". Section above documents the no-env-var scope.
- **F-374 large-architecture pipeline resilience** (no new tachi-defined env vars; no new workflow or job, only the `f374-*` module lists and `paths:` of `tachi-install-fidelity.yml` grew; PR 1 #423, v4.48.5; PR 2 #425, v4.48.6): `docs/devops/CI_CD_GUIDE.md` → "The three F-374 jobs". Run-time effort guidance, not a tachi variable: Claude Code's `CLAUDE_CODE_EFFORT_LEVEL` (Claude Code 2.1.331: `claude --effort max` raised only the main session, so set `CLAUDE_CODE_EFFORT_LEVEL=max` too to run the agents at max). The default effort is recommended for large systems; see `specs/374-large-architecture-pipeline-resilience/release-notes.md` → "Maximum effort on large systems".
- **F-488 scoring and delta rules** (no new env vars; no new workflow or job, only the `f374-*` module lists and `paths:` of `tachi-install-fidelity.yml` and one path of `tachi-maestro-coverage.yml` grew; PR 1 #489, v4.48.8; PR 2 #500, v4.48.9 via #501): `docs/devops/CI_CD_GUIDE.md` → "The three F-374 jobs", which also records the 32,768-character test-ID limit in `tests/conftest.py`.
- **F-502 and F-511 new findings under their own IDs, and links to repeats** (no new env vars or secrets; no new workflow or job, only the `f374-*` module lists and `paths:` of `tachi-install-fidelity.yml` changed; PR #512 and PR #513, both v4.48.10): `docs/devops/CI_CD_GUIDE.md` → "The three F-374 jobs".
- **F-503 a stuck threat agent can't hold a run** (no new tachi-defined env vars or secrets; no new workflow or job, only the `f374-*` module lists and `paths:` of `tachi-install-fidelity.yml` changed; PR #521, v4.48.11): `docs/devops/CI_CD_GUIDE.md` → "The three F-374 jobs". Two of Claude Code's own settings matter to a run, and neither is a tachi variable. `CLAUDE_CODE_PRINT_BG_WAIT_CEILING_MS`: by default, `claude -p` stops background work 10 minutes after Claude's last turn, and this setting changes the time. Users of v4.48.10 and earlier can set it to `0` (Claude Code 2.1.182 or later), which puts no time limit on a stuck agent. Remove the `0` after upgrading: with it, the process of a run with an agent that never returns doesn't end. `CLAUDE_CODE_DISABLE_BACKGROUND_TASKS`: with it set (`=1`), no wave has a deadline; tachi didn't test this setting. See `specs/503-wave-deadline/release-notes.md`, sections 2, 5 and 6.
- **F-373 adopter install + output fidelity fixes** (one new test-only CI var — `TACHI_REQUIRE_TYPST`, documented above; new dual-trigger `tachi-install-fidelity.yml` CI gate (`manifest-completeness` + `extraction-fidelity` + `report-posture` jobs); K3 installer suite — `test_install_sh_symlink_preflight.py` + `test_install_sh_ref_restore.py` — added to `tachi-pytest.yml`'s existing 2-OS bash matrix, gated module count 16 → 18; PR #375, v4.48.1 pending): `docs/devops/CI_CD_GUIDE.md` → "Tachi Install Fidelity Workflow" and → "Tachi Pytest Workflow" → "Feature History".
- **F-391 isolated and auditable operation, Part A** (one new adopter-facing, opt-in variable — `TACHI_MMDC_PUPPETEER_CONFIG`, for sandboxed Linux/WSL2 diagram rendering, documented above; `TACHI_REQUIRE_TYPST` now also read by `test_write_confinement.py`; CI delta — the agent privilege guard step in `tachi-permissions-verify.yml`, SC-A4 and write confinement in `tachi-install-fidelity.yml`, `test_isolated_profile_contract.py` + `test_agent_privilege_guard.py` added to `tachi-pytest.yml`, gated module count 19 → 21; PR #392, v4.48.3 pending): `docs/devops/CI_CD_GUIDE.md` → "Tachi Permissions-Verify Workflow", → "Tachi Install Fidelity Workflow" and → "Tachi Pytest Workflow" → "Feature History".

---

**Maintained By**: DevOps Agent
