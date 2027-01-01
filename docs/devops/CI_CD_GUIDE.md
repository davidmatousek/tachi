# CI/CD Setup Guide - {{PROJECT_NAME}}

**Last Updated**: {{CURRENT_DATE}}
**Owner**: DevOps Agent

---

## Overview

This guide provides instructions for setting up CI/CD pipelines for {{PROJECT_NAME}}. Choose your platform based on your hosting provider.

---

## When to Add CI/CD

Add CI/CD after you have:
1. ✅ Working local development environment
2. ✅ At least one deployable feature
3. ✅ Basic test coverage (unit tests)
4. ✅ Defined deployment environments

---

## Reference Patterns: Template-Maintenance CI Workflows

This section documents three reference CI workflows that the upstream template uses to protect its own release-tooling integrity. **None ship to adopter projects** — adopt them only if you extend the template and want the same guarantees.

| Workflow | Feature | Protects |
|----------|---------|----------|
| `.github/workflows/manifest-coverage.yml` | F129 (downstream template update) | File-ownership invariant for `.aod/template-manifest.txt` |
| `.github/workflows/extract-coverage.yml` | F128 (directory-based extraction manifest) | Classification-snapshot invariant for `scripts/extract-classification.txt` |
| `.github/workflows/stack-contract.yml` | F130 (Stack Pack Test Contract) | Test contract invariant for every `stacks/*/STACK.md` (excluding content-pack allowlist) |

All three workflows share the same CI pattern (bash:3.2 Docker, SHA-pinned checkout action, `contents: read` permissions, cancel-in-progress concurrency). Use any as a template when adding a new maintenance workflow.

### Shared Workflow Conventions

| Property | Value |
|----------|-------|
| Runner | `ubuntu-latest` |
| Execution shell | `bash:3.2` Docker image (matches macOS workstation floor) |
| Permissions | `contents: read` (principle of least privilege) |
| Concurrency | `cancel-in-progress: true` on same ref (force-push safe) |
| Action pinning | `actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683` (v4.2.2) pinned by SHA, NOT tag |
| Trigger | `push` and `pull_request` against `main` (stack-contract adds a `paths:` filter — see F130 subsection) |

### Manifest Coverage Workflow (F129)

`.github/workflows/manifest-coverage.yml` enforces that every tracked file in the repo appears in `.aod/template-manifest.txt` (either with an explicit ownership rule or as an `ignore` entry).

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/manifest-coverage.yml` |
| Validator script | `scripts/check-manifest-coverage.sh` (bash 3.2 compatible) |
| Local invocation | `scripts/check-manifest-coverage.sh` |

**Exit contract**:

| Exit | Meaning | Stderr |
|------|---------|--------|
| 0 | Every `git ls-files` entry matches a manifest entry | (empty) |
| 1 | Manifest missing, malformed, or any file uncategorized | `<path>:1: uncategorized (no manifest entry or ignore match)` per offending file (compiler-diagnostic format — GitHub Actions annotators parse it automatically) |

### Extract Coverage Workflow (F128)

**Added in Feature 128** (directory-based extraction manifest).

`.github/workflows/extract-coverage.yml` enforces the classification-snapshot invariant required by feature 128's 5-layer defense against private-data leak: every git-tracked file must be classified in the committed `scripts/extract-classification.txt` snapshot, and the classification must match what the current `MANIFEST_DIRS` / `MANIFEST_ROOT_FILES` / `.extractignore` configuration would produce. Divergence blocks the PR.

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/extract-coverage.yml` |
| Validator script | `scripts/check-extract-coverage.sh` (bash 3.2 compatible) |
| Snapshot artifact | `scripts/extract-classification.txt` (committed, sorted) |
| Local invocation (validate) | `make extract-check` |
| Local invocation (regenerate) | `make extract-classify` |
| Workflow name | `Extract Coverage` |
| Job ID | `check-extract-coverage` |
| Concurrency group | `extract-coverage-${{ github.ref }}` |

**Exit contract**:

| Exit | Meaning | Stderr |
|------|---------|--------|
| 0 | Snapshot matches reality (or emergency override triggered) | (empty) |
| 1 | Snapshot missing, malformed, or diverged from computed classification | `extract-classification.txt:1: <message>: <path>` per divergence (compiler-diagnostic format) |

**Classification values** (per `specs/128-directory-based-extraction-manifest/data-model.md` Entity 3):

- `SHIP` — file ships downstream (covered by MANIFEST_DIRS / MANIFEST_ROOT_FILES, not excluded by `.extractignore`)
- `EXCL-by-override` — covered by MANIFEST but excluded by `.extractignore`
- `EXCL-by-construction` — not covered by MANIFEST at all (private-by-default)

**Emergency override** (FR-018): include the literal marker `[skip extract-check]` in the head commit message to bypass the check for a single commit. The workflow emits a `::warning::` annotation on skip so the override is visible in the Actions log. Use sparingly — guidance in `docs/guides/PLSK_MAINTAINER_GUIDE.md` caps routine use at "no more than once per quarter" (PM Decision).

**Full contract**: `specs/128-directory-based-extraction-manifest/contracts/classification-snapshot.md` and `contracts/extract-cli.md`.

### Stack Contract Workflow (F130)

**Added in Feature 130** (Stack Pack Test Contract), merged via PR #141 on 2026-04-21.

`.github/workflows/stack-contract.yml` enforces that every app-stack pack's `stacks/*/STACK.md` contains a valid, machine-readable test-contract block between the `<!-- BEGIN: aod-test-contract -->` / `<!-- END: aod-test-contract -->` sentinels. This guarantees the AOD test-orchestration pipeline can discover a deterministic test command for every active stack pack without falling back to heuristics. The workflow runs on push/PR to `main` and blocks the PR on any lint violation.

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/stack-contract.yml` |
| Validator script | `.aod/scripts/bash/stack-contract-lint.sh` (bash 3.2 compatible) |
| Invocation (CI) | `bash .aod/scripts/bash/stack-contract-lint.sh --all` |
| Local invocation (single pack) | `bash .aod/scripts/bash/stack-contract-lint.sh stacks/<pack>/STACK.md` |
| Local invocation (all packs) | `bash .aod/scripts/bash/stack-contract-lint.sh --all` |
| Workflow name | `Stack Contract` |
| Job ID | `check` |
| Concurrency group | `stack-contract-${{ github.ref }}` |
| Path filter | `stacks/**/STACK.md`, `.aod/scripts/bash/stack-contract-lint.sh`, `.github/workflows/stack-contract.yml`, `tests/fixtures/stack-contracts/**` |

**Exit contract** (stable forever — do not repurpose):

| Exit | Meaning |
|------|---------|
| 0 | `VALID` — all non-allowlisted packs have a well-formed contract block |
| 1 | `RUNTIME_ERROR` — missing dependencies, filesystem error, or invalid invocation |
| 2 | `MISSING_TEST_COMMAND` — `test_command` key absent, or `e2e_opt_out` rationale below minimum length |
| 3 | `XOR_VIOLATION` — both `test_command` and `e2e_opt_out` present (mutually exclusive) |
| 4 | `UNKNOWN_KEY` — contract block contains a key outside the allowed schema |
| 5 | `MISSING_BLOCK` — no `<!-- BEGIN: aod-test-contract -->` / `<!-- END: aod-test-contract -->` sentinels found |

In `--all` mode the script exits with the **numerically lowest non-zero code** across all non-allowlisted packs so the failing-fast diagnostic stays deterministic across CI and local runs (per FR-030 byte-identical stderr).

**Content-pack allowlist**: Packs listed in the script's `CONTENT_PACKS` array (currently `knowledge-system`) are skipped in `--all` mode because they carry no runnable tests. Single-file mode ignores the allowlist so maintainers can still lint a pack explicitly when intentionally transitioning it from content-only to test-bearing.

**Local-parity guarantee**: `stack-contract-lint.sh` is strictly bash-3.2 clean (no associative arrays, no `readarray`, no case-modification parameter expansion) so it runs on stock macOS `/bin/bash` 3.2.57 without any shim. Combined with the `bash:3.2` Docker image used in CI, stderr output is byte-identical between a developer's workstation and the GitHub Actions runner (modulo runner path prefixes). See KB Entry 6 for why this floor matters.

**Full contract**: `specs/130-e2e-hard-gate/contracts/stack-contract-lint.md` and `docs/stacks/TEST_COMMAND_CONTRACT.md`. The STACK.md block schema is defined in `specs/130-e2e-hard-gate/data-model.md` §1, §2, §5.

**Feature 142 Update (2026-04-23)**: The workflow itself (`.github/workflows/stack-contract.yml`) and the validator (`.aod/scripts/bash/stack-contract-lint.sh`) are **unchanged** by F142 (PR #151) — the exit-code contract (0–5) was already strict as of F130. F142 only removes the grace-period fallback that previously lived inside `/aod.deliver` Step 9a, which translated a lint exit 5 (MISSING_BLOCK) into a silent skip. Post-F142, `/aod.deliver` surfaces exit 5 as an explicit error with the lint stderr diagnostic shown verbatim in the delivery report. **Effective impact on CI consumers**: any pipeline that parses delivery.md rendered by `/aod.deliver` should read `e2e_validation.status` (`error` vs. `skipped` vs. `success`) from the payload rather than pattern-matching grace-period language in the human-readable rendering. The stack-contract CI workflow continues to fail any PR that would have tripped its exit 5 anyway — F142 closes the same gap at the `/aod.deliver` boundary for branches not guarded by the CI workflow. PRD: `docs/product/02_PRD/142-remove-grace-period-fallback-2026-04-23.md`.

### Why bash:3.2 in Docker

All three workflows run inside `bash:3.2` so CI enforces the same shell constraints that bind adopter workstations on macOS (GPLv3 licensing means Apple ships `/bin/bash` 3.2.57). GitHub's `ubuntu-latest` ships bash 5.x — without Docker isolation, bash 4+ regressions (associative arrays, `readarray`, case-modification parameter expansion, etc.) would pass CI and break macOS adopters. See `docs/INSTITUTIONAL_KNOWLEDGE.md` KB Entry 6 for background.

### bash:3.2 Docker Pattern (Reusable)

The `bash:3.2` image is Alpine-based and **does not ship with git**. Validators that shell out to `git ls-files` (both `check-manifest-coverage.sh` and `check-extract-coverage.sh`) need git installed at runtime; `stack-contract-lint.sh --all` also benefits from the same bootstrap because repo-wide mode expects the same mounted git worktree. Additionally, the mounted working tree triggers git's dubious-ownership check because the container runs as root while the host runner owns the files. All three workflows use this identical three-line pattern — **mirror it exactly when adding a new bash:3.2 CI step**:

```bash
docker run --rm \
  -v "$PWD:/w" \
  -w /w \
  bash:3.2 \
  sh -c "apk add --no-cache git >/dev/null && git config --global --add safe.directory /w && scripts/<validator>.sh"
```

Three concerns addressed:

1. **`apk add --no-cache git`** — installs git inside the Alpine container (the `bash:3.2` image only ships bash + coreutils). `--no-cache` keeps the layer small; git version is whatever Alpine ships at run time — workflows do not depend on a specific version.
2. **`git config --global --add safe.directory /w`** — suppresses git's `dubious ownership in repository` error when the container runs as root against files owned by the runner user. The UID mismatch is expected and safe in CI.
3. **`sh -c "..."`** — the `bash:3.2` image's default entrypoint is bash, but for the `&&`-chained setup we use `sh -c` to keep the command string compact.

`manifest-coverage.yml`, `extract-coverage.yml`, and `stack-contract.yml` all use this exact pattern (the two-step fix — add git + configure safe.directory — was applied to the coverage workflows during F128 delivery after the Alpine image surfaced the issue on first run, and `stack-contract.yml` was authored against the same pattern in F130). New template-maintenance workflows SHOULD copy this pattern verbatim to guarantee CI parity.

### Action Pinning Convention

All third-party GitHub Actions are pinned by full commit SHA, never by floating tag. All three workflows share the same pinned SHA so maintainers can upgrade them at once:

```yaml
uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683  # v4.2.2
```

When upgrading, bump the SHA in `manifest-coverage.yml`, `extract-coverage.yml`, AND `stack-contract.yml` together along with the maintainer-friendly comment. This mirrors the same retag-defense philosophy the update script enforces against upstream template releases.

**Fetch-depth invariant**: Each of the three workflows relies on the full working tree being mounted into the bash:3.2 container. `actions/checkout` defaults to `fetch-depth: 1` which is sufficient for the current validators (they shell out to `git ls-files` against the checked-out worktree, not against history). If a future maintenance workflow needs history (e.g., `git log`, `git merge-base`), set `fetch-depth: 0` on its checkout step — do not regress the existing three by changing the default underneath them.

### Running Validators Locally

Before pushing, run any validator directly. A `make` target is available for extract-coverage:

```bash
# Manifest coverage (F129)
scripts/check-manifest-coverage.sh

# Extract coverage (F128 — validate)
make extract-check
# or: scripts/check-extract-coverage.sh

# Extract coverage (F128 — regenerate snapshot after legitimate manifest change)
make extract-classify
# Writes: scripts/extract-classification.txt
# After running, review the diff (`git diff scripts/extract-classification.txt`)
# as the maintainer acknowledgement step, then commit.

# Stack contract (F130 — repo-wide, matches CI exactly)
bash .aod/scripts/bash/stack-contract-lint.sh --all

# Stack contract (F130 — single pack, fastest while iterating on one STACK.md)
bash .aod/scripts/bash/stack-contract-lint.sh stacks/<pack>/STACK.md
```

Exit code `0` means you're clean. A non-zero exit prints divergences in the compiler-diagnostic format listed above.

### Optional Pre-Commit Hook

Strongly recommended for maintainers. All three checks are fast enough for the pre-commit path. Install with:

```bash
cat > .git/hooks/pre-commit <<'EOF'
#!/usr/bin/env bash
set -e
scripts/check-manifest-coverage.sh
make extract-check
bash .aod/scripts/bash/stack-contract-lint.sh --all
EOF
chmod +x .git/hooks/pre-commit
```

---

## BATS Test Harness Setup (Feature 129+)

**Added in Feature 129.** The bash test suite for shell-scripted features uses [BATS](https://github.com/bats-core/bats-core) (Bash Automated Testing System). Tests live in `tests/unit/*.bats` and `tests/integration/*.bats`.

### Install

| Platform | Command |
|----------|---------|
| macOS (Homebrew) | `brew install bats-core` |
| Linux (Debian/Ubuntu) | `sudo apt-get install bats` |
| Any (no-root / CI fallback) | `git submodule add https://github.com/bats-core/bats-core.git tests/vendor/bats-core` then invoke via `tests/vendor/bats-core/bin/bats` |

Verify with `bats --version` (expected: 1.x or newer).

See `CONTRIBUTING.md` for the authoritative install guide and the full `bash 3.2` compatibility rules.

### CI Integration (current status)

BATS is **not yet wired into** `manifest-coverage.yml`, `extract-coverage.yml`, or `stack-contract.yml` — those workflows' sole jobs are their respective invariant checks. BATS tests are run locally during development and before PRs. A future CI workflow can opt in by adding a `bats tests/unit/ tests/integration/` step; the `bash:3.2` image already contains `bats` via `apk add bats` (Alpine base).

---

## Playwright E2E in Adopter CI (FastAPI Stack Packs)

**Added in Feature 138** (2026-04-21). No new CI workflows were added to this template repo — the existing `stack-contract.yml` (F130) validates the `e2e_command` declaration is present and well-formed. Adopters who scaffold `fastapi-react` or `fastapi-react-local` receive an opt-in `test:e2e` npm script they can wire into their own CI.

Reference CI snippet (GitHub Actions; adapt to your provider):

```yaml
- name: Install backend deps
  run: cd backend && uv sync

- name: Install frontend deps
  run: cd frontend && npm ci

- name: Install Playwright browsers
  run: cd frontend && npx playwright install chromium --with-deps

- name: Run E2E tests
  env:
    TEST_DATABASE_URL: ${{ secrets.TEST_DATABASE_URL }}  # fastapi-react (Postgres) only
    CI: true
  run: npm --prefix frontend run test:e2e

- name: Upload traces on failure
  if: failure()
  uses: actions/upload-artifact@v4
  with:
    name: playwright-traces
    path: frontend/test-results/
    retention-days: 14
```

`CI=true` disables `reuseExistingServer`. Trace artifacts redact `Authorization` / `Cookie` headers by default but keep retention short on public repos. Full adopter walkthrough: `specs/138-playwright-e2e-fastapi-stack-packs/quickstart.md`.

---

## `/aod.deliver` Exit-Code Contract (Feature 139)

**Added in Feature 139** (PR #149, merged 2026-04-23). CI pipelines that shell out to `/aod.deliver` — most commonly inside `/aod.run --autonomous` or a post-merge automation job — MUST branch on the full exit-code taxonomy. The three new codes (10, 11, 12) are **additive** to the existing PRD 130 taxonomy (0-5) and are stable forever.

| Exit | Symbol | Source | CI Action |
|------|--------|--------|-----------|
| 0 | `success` | Delivery clean: tests pass, AC coverage complete, docs updated, lock released | Proceed to next pipeline stage. |
| 1 | `runtime_error` | PRD 130 — unexpected runtime failure | Fail the job. Surface stderr. |
| 2 | `missing_test_command` | PRD 130 — stack pack has no declared `test_command` | Fail the job. Operator fixes `STACK.md`. |
| 3 | `xor_violation` | PRD 130 — `test_command` + `e2e_opt_out` both set | Fail the job. Operator resolves. |
| 4 | `unknown_key` | PRD 130 — contract block has an unrecognized key | Fail the job. Operator resolves. |
| 5 | `missing_block` | PRD 130 — no `<!-- BEGIN: aod-test-contract -->` sentinels | Fail the job. Operator resolves. |
| **10** | **`halt-for-review`** | **F139 — verification gate tripped; heal-PR opened/updated** | **NOT a failure. Notify reviewer. Pipeline continues.** Halt record at `.aod/state/deliver-{NNN}.halt.json`. |
| **11** | **`lock-conflict`** | **F139 — another `/aod.deliver {NNN}` holds `.aod/locks/deliver-{NNN}.lock`** | **Retry with bounded backoff.** Conflicting invocation is expected to release the lock on its own exit. |
| **12** | **`abandoned-sentinel`** | **F139 — crash-recovery detected orphaned `.aod/state/deliver-{NNN}.state.json`** | **Operator intervention required.** Do NOT auto-clear from CI — this is a safety rail against concurrent-run corruption. Page on-call if autonomous. |

### Three-Channel Halt Signal (Exit 10)

Exit code 10 is emitted alongside two other signals, **all co-equal by design**:

1. **Stdout line**: `DELIVERY_HALTED: {NNN}` — consumers that tail stdout (humans, log scrapers) see the signal immediately.
2. **Halt-record JSON**: `.aod/state/deliver-{NNN}.halt.json` — consumers that persist state across runs (orchestrators, dashboards) reconstruct halt context.
3. **Exit code 10**: CI shells branch on this.

Do NOT suppress any channel — different consumers read different channels, and muting one breaks the consumer that relies on it. Full rationale: `docs/guides/DELIVERY_HARD_GATE_MIGRATION.md` Q&A.

### Reference CI Snippet

```bash
/aod.deliver "$FEATURE" --autonomous
rc=$?
case $rc in
  0)       echo "::notice::Delivered cleanly"; continue_pipeline ;;
  10)      echo "::notice::Halted for review — heal-PR opened"; notify_reviewer; exit 0 ;;
  11)      echo "::warning::Lock contention — retrying"; retry_with_backoff ;;
  12)      echo "::error::Abandoned sentinel — operator intervention required"; page_on_call; exit 1 ;;
  1|2|3|4|5) echo "::error::Contract failure rc=$rc"; exit "$rc" ;;
  *)       echo "::error::Unknown exit code $rc"; exit "$rc" ;;
esac
```

### Flag Deprecation — `--require-tests`

`/aod.deliver --require-tests` is a **silent no-op** with a stderr deprecation notice for 2 release cycles (grace window ends at release N+2 relative to F139). The flag's original intent — "require tests before closing the feature" — is now the default hard-gate behaviour, so the flag is redundant. Remove it from any CI invocation at your convenience; after release N+2 it will fail argument parsing with exit code 2.

Adopter migration walkthrough: `docs/guides/DELIVERY_HARD_GATE_MIGRATION.md`. AC-coverage migration (legacy prose specs): `docs/guides/AC_COVERAGE_MIGRATION.md`. No new CI workflows are added for this feature — the gate is internal to the `/aod.deliver` skill.

---

## Update-Script Environment Variables

**Added in Feature 129.** `scripts/update.sh` (invoked by `make update` / `/aod.update`) respects the following environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `CI` | unset | When set (e.g., by GitHub Actions), update.sh defaults to `--dry-run` mode. Explicit `--apply` required to write. Safety guard to prevent accidental writes in automation. |
| `AOD_UPDATE_TMP_DIR` | `.aod/update-tmp` under adopter root | Staging directory override. Must be on the same filesystem as the project root (atomicity via `rename(2)` within the same mount). |
| `FORCE_RETAG` | unset | Override the retag-detection tripwire. Proceeds even if an upstream tag's SHA changed since the last pin. Logs a WARN. Paired with `--force-retag` CLI flag. |
| `AOD_COVERAGE_FILES` | (derived from `git ls-files`) | Test-harness override for `scripts/check-manifest-coverage.sh`. Newline-separated file list. **NOT public contract — for BATS tests only.** |
| `AOD_COVERAGE_MANIFEST` | `<repo_root>/.aod/template-manifest.txt` | Test-harness override. **NOT public contract.** |
| `AOD_COVERAGE_REPO_ROOT` | `git rev-parse --show-toplevel` | Test-harness override. **NOT public contract.** |

**Added in Feature 134.** `scripts/update.sh --bootstrap` (invoked by `make update-bootstrap`) and `scripts/update.sh --check-placeholders` (invoked by `make update --check-placeholders`) respect the following environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `YES` | unset | When set to `1` (via `make update-bootstrap YES=1`), the bootstrap subcommand engages `--yes` mode (non-interactive). Pass-through into the underlying `scripts/update.sh --bootstrap --yes` invocation. |
| `AOD_BOOTSTRAP_TECH_STACK_DATABASE` | unset | **Required in `--yes` mode.** Always-prompt architecture value. Examples: `Postgres`, `MySQL`, `SQLite`. |
| `AOD_BOOTSTRAP_TECH_STACK_VECTOR` | unset | **Required in `--yes` mode.** Always-prompt architecture value. Examples: `pgvector`, `Pinecone`, `Weaviate`, `none`. |
| `AOD_BOOTSTRAP_TECH_STACK_AUTH` | unset | **Required in `--yes` mode.** Always-prompt architecture value. Examples: `JWT`, `Auth0`, `Clerk`, `Supabase Auth`. |
| `AOD_BOOTSTRAP_CLOUD_PROVIDER` | unset | **Required in `--yes` mode.** Always-prompt architecture value. Examples: `Vercel`, `Railway`, `AWS`, `GCP`. |
| `AOD_BOOTSTRAP_<FIELD>` | unset | **Required in `--yes` mode for any auto-discovered field that fell back to low-confidence detection.** Pattern `AOD_BOOTSTRAP_<UPPERCASE_FIELD_NAME>=<value>` for each of the 8 auto-discovered canonical placeholders (e.g., `AOD_BOOTSTRAP_PROJECT_NAME`, `AOD_BOOTSTRAP_PROJECT_URL`). Per-field override only — no global accept-all escape hatch. |
| `AOD_UPSTREAM_URL` | unset | Fallback upstream URL when `CANONICAL_URL=...` is not findable in `scripts/sync-upstream.sh`. In `--yes` mode with no `CANONICAL_URL` discoverable, this env var is required and the command refuses to proceed without it. |

**Added in Feature 128.** `scripts/check-extract-coverage.sh` (invoked by `make extract-check` and the Extract Coverage CI workflow) respects the following environment variables:

| Variable | Default | Purpose |
|----------|---------|---------|
| `SKIP_MARKER` | unset | When set to any non-empty value in default (validate) mode, short-circuits to exit 0. The CI workflow does NOT use this directly — it gates via `if:` on the commit marker `[skip extract-check]`. Intended for local pre-commit hooks that need the same emergency-override semantics. |
| `AOD_COVERAGE_FILES` | (derived from `git ls-files`) | Test-harness override (shared convention with check-manifest-coverage). **NOT public contract.** |
| `AOD_COVERAGE_MANIFEST` | `<repo_root>/scripts/extract-classification.txt` | Test-harness override for the extract-classification snapshot path. **NOT public contract.** |
| `AOD_COVERAGE_REPO_ROOT` | `git rev-parse --show-toplevel` | Test-harness override. **NOT public contract.** |
| `AOD_COVERAGE_EXTRACT_SH` | `<repo_root>/scripts/extract.sh` | Test-harness override for the `extract.sh` path under test. **NOT public contract.** |
| `AOD_COVERAGE_EXTRACTIGNORE` | `<repo_root>/.extractignore` | Test-harness override for the `.extractignore` path under test. **NOT public contract.** |

### Lock Contention & Concurrency

The update script holds `.aod/update.lock` while applying changes. Concurrency mechanics:

- **Lock acquisition**: `flock` fast-path on Linux; atomic `set -o noclobber` create on macOS (and all POSIX systems lacking `flock`). Lock contents: `pid`, 16-char hex `nonce`, ISO-8601 `started_at`, `cmdline`.
- **Default timeout**: ~30 s total wait with bounded retries.
- **Exit code 2**: lock contention — another `/aod.update` is running.
- **Stale-lock handling**: if the recorded PID is dead (`kill -0` returns non-zero) AND the lock is older than 1 hour, the update script force-acquires with nonce re-verify. Dead + <1h returns exit code 2 with a hint to investigate.

Full contract and edge-case behaviour: see `docs/guides/DOWNSTREAM_UPDATE.md` — this is the single source of truth. Spec references: `specs/129-downstream-template-update/spec.md` FR-005 (atomicity) and FR-008 (manifest coverage); `specs/129-downstream-template-update/plan.md` concurrency + CI design.

### Feature 132 Regression Guard (2026-04-23)

**Added in Feature 132** (PR #152, merge commit `47d8956`). `tests/integration/132-coverage-violation-output.bats` guards the `scripts/update.sh` exit-5 output contract against future refactors. The bug it prevents: a command substitution under `set -euo pipefail` previously aborted the script before `local cat_rc=$?` could capture the helper's return value, silently skipping the `[aod] ERROR: manifest coverage violation —` collector. The fix is a 3-line `set +e` / `set -e` bracket around the helper call; the test exercises both the rc=5 (uncategorized file) and rc=1 (malformed manifest) paths.

- **Test file**: `tests/integration/132-coverage-violation-output.bats`
- **Test count**: 2 (rc=5 path + rc=1 path)
- **Fixture isolation**: each test builds a self-contained bare upstream git repo under `$BATS_TEST_TMPDIR` — independent of the live `.aod/template-manifest.txt`, survives future 100%-coverage states
- **Local invocation**: `bats tests/integration/132-coverage-violation-output.bats`
- **CI integration**: no new workflow; the existing BATS harness (`bash:3.2` Docker pattern from F128/F129) already covers this test when BATS is wired into CI. The `manifest-coverage.yml` workflow continues to protect the upstream template's own manifest invariant — the new test protects the update script's output contract, a different layer.

Why-this-matters: F129's initial implementation shipped with 514 BATS tests, none of which exercised the rc=5 collector path — the silent-exit regression only surfaced when adopters ran `make update` against an upstream with uncategorized files. This test closes that gap so the next refactor cannot silently remove the adopter-facing diagnostic. PRD: `docs/product/02_PRD/132-fix-update-sh-silent-exit-2026-04-23.md`.

### Feature 134 Bootstrap + Placeholder Migration BATS Suite (2026-04-25)

**Added in Feature 134** (PR #153, merge commit `f09035b`). `tests/integration/134-bootstrap-placeholder-migration.bats` adds 20 BATS test cases exercising the new `--bootstrap` and `--check-placeholders` subcommands, the `--yes` env-var contract, the sharpened-fingerprint PLSK-internal refusal, and the new exit-code 13 path for placeholder drift. The suite is included in the existing BATS test harness (no new CI workflow) — the `bash:3.2` Docker pattern from F128/F129 already covers it.

- **Test file**: `tests/integration/134-bootstrap-placeholder-migration.bats`
- **Test count**: 20 cases (subcommand mutual-exclusivity, refuse-to-overwrite per FR-002-a, sharpened-fingerprint per FR-002-b, `--yes` env-var enforcement per FR-007, drift-scan output format per SC-002, exit-13 placeholder-drift contract)
- **Fixture isolation**: each test builds its own self-contained adopter fixture under `$BATS_TEST_TMPDIR` — independent of the live `.aod/template-manifest.txt`, the live `scripts/sync-upstream.sh`, and the production `.aod/personalization.env` (if any)
- **Local invocation**: `bats tests/integration/134-bootstrap-placeholder-migration.bats`
- **CI integration**: no new workflow; runs alongside the rest of the BATS suite when wired into CI. The new exit code 13 is asserted in the suite's drift-scan tests (SC-002)

**New exit code: 13 — `placeholder-drift`**: emitted by `scripts/update.sh --check-placeholders` when legacy placeholder occurrences are detected outside the canonical 12-member `AOD_CANONICAL_PLACEHOLDERS` set defined in `.aod/scripts/bash/template-substitute.sh`. Findings format: `<file>:<line>: {{<name>}}` per occurrence on stdout, followed by a migration-guide table. The exit code is **additive** to the existing F129 taxonomy (0–5) and F139 taxonomy (10–12) — CI consumers that branch on update-script exit codes should add explicit handling for `13)` if they call `make update --check-placeholders` from automation. Stable forever.

PRD: `docs/product/02_PRD/134-update-bootstrap-placeholder-migration-2026-04-24.md`. Spec: `specs/134-update-bootstrap-placeholder-migration/spec.md`. Adopter walkthrough: `docs/guides/DOWNSTREAM_UPDATE.md`.

---

## Tachi Pytest Workflow

**Workflow file**: `.github/workflows/tachi-pytest.yml`

This workflow runs the F-248 substitution-surface suite and the F-256 source-pattern-hardening suite (`tests/scripts/test_init_sh_*.py` + `tests/scripts/test_template_*.py`) on a two-runner cross-platform matrix (macOS bash 3.2.57 + ubuntu bash 5.x). Both matrix legs must pass green.

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/tachi-pytest.yml` |
| Runner matrix | `macos-latest` (bash 3.2.57) + `ubuntu-latest` (bash 5.x) |
| Python version | 3.11 |
| Pytest dependencies | `pytest>=8`, `pytest-timeout>=2`, `pyyaml>=6` |
| Per-test timeout | `--timeout=1080` (hardcoded flag; see F-250 outer-cap rationale in spec) |
| Permissions | `contents: read` |

### Trigger Design (F-338 — push:[main] guard, PR #340, 2026-06-30)

**Added in Feature 338** (Restore F-248/F-256 Substitution Hardening, PR #340, merged 2026-06-30, release v4.45.1).

The workflow fires on **both** `pull_request` and `push: branches: [main]`. The path filter is shared between the two triggers via a single YAML anchor (`&hardening_paths` / `*hardening_paths`) so the trigger surface stays single-source — no third list to keep in lock-step.

```yaml
on:
  pull_request:
    paths: &hardening_paths
      - scripts/init.sh
      - .aod/scripts/bash/template-substitute.sh
      # ... (full list in .github/workflows/tachi-pytest.yml)
  push:
    branches: [main]
    paths: *hardening_paths
```

**Why `push: branches: [main]`**: a direct-to-`main` push (e.g., a `/aod.update` apply commit) bypasses the `pull_request` trigger. That is exactly how the F-248/F-256 hardening was silently reverted on `main` in June 2026 (issue #338) — an `/aod.update` run clobbered four hardening-surface files and the gap went undetected until manual inspection. The `push: [main]` trigger closes this regression class: any future direct-to-`main` commit that touches a hardening-surface path will immediately fail CI on `main`, surfacing the regression in minutes rather than shipping it silently to adopters.

**Regression class defended**: silent hardening clobber via direct-to-`main` push (e.g., `/aod.update`). The `pull_request` trigger alone cannot defend this because direct pushes bypass it entirely.

### Path Filter

The `paths:` filter (`&hardening_paths`) covers the hardening surfaces in lock-step with the pytest invocation. When adding a new test file or refactoring a new bash library file, update both the `paths:` trigger list and the `python -m pytest ...` command in the same commit (per F-250 lock-step lesson). Current surfaces include:

- `scripts/init.sh`, `.aod/scripts/bash/template-substitute.sh`, `.aod/scripts/bash/template-git.sh`, `.aod/scripts/bash/template-config-load.sh`, `.aod/scripts/bash/init-input.sh`, `.aod/scripts/bash/template-validate.sh`
- Constitution templates, template manifest, stack-pack `defaults.env` files (F-256 Site A)
- All `tests/scripts/test_*.py` modules in the suite
- `.github/workflows/tachi-pytest.yml` itself (self-watching)

See the workflow file for the authoritative full list.

### Feature History

| Feature | PR | Change |
|---------|----|--------|
| F-248 | #249 | Initial substitution-surface suite + macOS matrix |
| F-256 | #257 | Source-pattern-hardening suite; `template-config-load.sh`; `AOD_FETCH_TIMEOUT` watchdog |
| F-250 | — | `--timeout=1080` outer cap; session-scoped fixture rationale |
| F-5 / F-282 | #286 | `test_init_precommit_matrix.py` added to suite |
| F-302 / F-260b | #303 | Asset-tag test modules + `populate-affected-assets.py` / `sarif_common.py` / `schemas/finding.yaml` path-filter lock-step |
| **F-338** | **#340** | **`push: branches: [main]` trigger added; paths shared via YAML anchor `&hardening_paths`; defends against direct-to-`main` hardening clobber** |
| F-295 | #353 | `scripts/generate-threats-sarif.py` added to path filter (FR-014 input-path-derived `artifactLocation.uri`, covered by 4 assertions in the existing suite); no new test module or workflow added — the planned US-3 byte-identity CI wiring was structurally deferred to defect #356 after the T026 Cat 6 gate failed |
| F-362 | #363 | `tests/scripts/test_owasp_2026_contract.py` added to suite + path filter (T017 — `normalize_owasp_id` D2 covering matrix + FR-012a derived-taxa contract asserting risk-scores taxa == catalog records); `scripts/generate-risk-scores-sarif.py` and `schemas/taxonomy/owasp.yaml` added to path filter only, no new test module for either (architect MEDIUM-1 — the FR-012a emitter and its catalog derive-source must trigger their own gate); gated module count 15 → 16. **Since F-374 PR 2 (2026-11-25):** the `normalize_owasp_id` matrix retired with the old `generate-threats-sarif.py` (ADR-048's 2026-11-25 note). The module stays in this workflow: it keeps the FR-012a taxa contract, on the scorer renderer since PR 1, and drives the rewritten generator in-process for its one STRIDE-to-OWASP case and its 2026-token case (T158) |
| **F-373** | **#375** | **`test_install_sh_symlink_preflight.py` + `test_install_sh_ref_restore.py` added to suite + path filter (K3 — `scripts/install.sh`'s destination-containment pre-flight behind the new `--follow-symlinks` opt-in flag, plus the `--version` ref-restore trap fix), with `tests/scripts/install_sh_helpers.py`'s sandbox builders added to the path filter only (no invocation line — it is a helper module, not a test module); gated module count 16 → 18. This is the existing 2-OS bash matrix's own K3 coverage — distinct from the new `tachi-install-fidelity.yml` workflow's `manifest-completeness` / `extraction-fidelity` / `report-posture` jobs, which gate the manifest and the extraction/report pipeline on a single fast `ubuntu-latest` runner instead. See "Tachi Install Fidelity Workflow" below.** |
| **F-391** | **#392** | **`test_isolated_profile_contract.py` + `test_agent_privilege_guard.py` added to suite + path filter (Isolated and Auditable Operation, Part A: the session-profile contract of the isolated-operation runbook, and the privilege guard's own suite — live tree green, one red case per check, exit codes, `--json`). `scripts/check-agent-privileges.py` (run as a subprocess by every guard case), `.claude/agents/tachi/**` and `.claude/commands/tachi.*.md` (copied into each guard case), `docs/guides/ISOLATED_OPERATION_TACHI.md`, `docs/standards/CLAUDE_PERMISSIONS.md` and the F-391 PRD (`docs/product/02_PRD/391-isolated-auditable-operation-2026-11-16.md`) added to the path filter only (inputs, no invocation line); gated module count 19 → 21 (F-393's `test_gemini_key_env_only.py` took it from 18 to 19 and has no row in this table). The two agent and command globs widen the trigger: an edit to any tachi agent or command file now also runs this 2-OS matrix. `test_write_confinement.py` (F-391 write confinement) is not in this workflow — it runs in the Typst-gated `report-posture` job of `tachi-install-fidelity.yml`. The same guard also runs as a step of `tachi-permissions-verify.yml`. See "Tachi Permissions-Verify Workflow" and "Tachi Install Fidelity Workflow" below.** |
| F-374 (PR 1) | #423 | No module added: the gated module count stays at 23 (Fix 397's `test_cvss_category_defaults.py` and `test_baseline_owasp_rekey.py` took it from 21 to 23). PR 1 retired `generate-risk-scores-sarif.py` (T054), so `test_owasp_2026_contract.py` and `test_affected_assets_wiring.py` now plan with `scripts/tachi-stage.py` and render with `scripts/render-risk-scores.py` in-process, on `tests/scripts/test_render_risk_scores.py`'s project harness. Those three, `scripts/tachi_scoring_rules.py`, and the helpers that `sarif_common.py` now imports at load (`scripts/tachi_scoring.py`, `scripts/tachi_parts.py`, `scripts/tachi_parsers.py`) joined the path filter (T022, T039), with two inputs that `test_cvss_category_defaults.py` compares (`schemas/compensating-controls.yaml` and the skill reference `reachability-analysis.md`). That module grew from 22 to 248 cases when the CVSS calculator moved into the shipped `tachi_scoring.py`. F-374's own modules run in the three `f374-*` jobs of `tachi-install-fidelity.yml`, not here. See "Tachi Install Fidelity Workflow" below |

### Environment Variables

The workflow itself reads **no adopter-facing environment variables** — `--timeout=1080` is a hardcoded flag, not an env var. The test fixtures invoke `AOD_FETCH_TIMEOUT` and `AOD_RATIFICATION_DATE_OVERRIDE` indirectly via `tests/scripts/init_sh_helpers.run_init_in_clone()` for determinism; see `docs/devops/environment-variables.md` for the full contracts.

---

## Tachi Catalog Drift Guard Workflow

**Workflow file**: `.github/workflows/tachi-catalog-drift.yml`

**Added in Feature 329** (Ordered-Frameworks Catalog-Drift CI Guard, PR #344, merged 2026-06-30, release v4.46.0).

This workflow reddens CI — on PRs AND direct-to-`main` pushes — when an `ORDERED_FRAMEWORKS` catalog member drifts from its committed fingerprint sidecar without a CA-baseline regen. It renders nothing and makes no network calls (NFR-001: zero-network, zero-render).

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/tachi-catalog-drift.yml` |
| Runner | `ubuntu-latest` |
| Permissions | `contents: read` (principle of least privilege) |
| Pytest dependencies | `pytest`, `pytest-timeout`, `pyyaml` |
| Test file | `tests/scripts/test_catalog_drift_guard.py` |
| Invocation | `pytest tests/scripts/test_catalog_drift_guard.py` |

### Trigger Design (F-329 — dual-trigger with YAML anchor)

The workflow fires on **both** `pull_request` and `push: branches: [main]`. The path filter is shared between the two triggers via a single YAML anchor (`&drift_paths` / `*drift_paths`) so the trigger surface stays single-source — no second list to drift out of sync.

```yaml
on:
  pull_request:
    paths: &drift_paths
      - catalog/*.yaml
      - catalog/*.sidecar.json
      - tests/scripts/test_catalog_drift_guard.py
      # ... (full list in .github/workflows/tachi-catalog-drift.yml)
  push:
    branches: [main]
    paths: *drift_paths
```

**Why `push: branches: [main]`**: a direct-to-`main` push (e.g., a `/aod.update` apply commit or a catalog edit) bypasses the `pull_request` trigger. The `push: [main]` trigger closes this regression class: any future direct-to-`main` commit that touches a catalog or fingerprint path will immediately fail CI on `main`, surfacing a drift in minutes rather than shipping it silently.

### What it guards

`ORDERED_FRAMEWORKS` is an ordered list of catalog framework identifiers. When a catalog YAML is edited (a record added, removed, or modified), the corresponding fingerprint sidecar must be regenerated (`make catalog-regen` or equivalent CA-baseline regen). If the sidecar is stale, the drift guard test fails:

- **Drift detected → CI red** — PR is blocked; a direct-to-`main` push surfaces the regression immediately.
- **Sidecar current → CI green** — no action required.

### Local invocation

```bash
# Run the guard locally (matches CI exactly)
pytest tests/scripts/test_catalog_drift_guard.py

# After editing a catalog file, regenerate the sidecar then re-run:
make catalog-regen   # or the project's CA-baseline regen command
pytest tests/scripts/test_catalog_drift_guard.py
```

### Relationship to `tachi-pytest.yml`

`tachi-catalog-drift.yml` is a **sibling** workflow to `tachi-pytest.yml`, not a sub-job of it. The two workflows share the same shared-anchor dual-trigger pattern but guard independent test surfaces:

| Workflow | Guards | Test module |
|----------|--------|-------------|
| `tachi-pytest.yml` | Substitution-surface hardening (init.sh, template-substitute.sh, etc.) | `tests/scripts/test_init_sh_*.py`, `test_template_*.py`, etc. |
| `tachi-catalog-drift.yml` | ORDERED_FRAMEWORKS catalog fingerprint integrity | `tests/scripts/test_catalog_drift_guard.py` |

Both workflows use `ubuntu-latest`, `contents: read`, and install the same pytest stack. New catalog-level CI guards SHOULD follow this sibling-workflow pattern rather than adding jobs to `tachi-pytest.yml`.

### Feature History

| Feature | PR | Change |
|---------|----|--------|
| F-329 | #344 | Initial workflow — `ORDERED_FRAMEWORKS` fingerprint ↔ CA-baseline coupling gate; dual-trigger YAML anchor `&drift_paths` |
| F-362 | #363 | `docs/standards/OWASP_COVERAGE.md` added to `&drift_paths` (T020 — a new D5 consistency function in the existing `tests/scripts/test_catalog_drift_guard.py` asserts the doc's LLM-row edition matches the catalog `full_id` edition prefix; whole-module invocation means no pytest-invocation line was needed, only the path-filter addition) |

---

## Tachi Permissions-Verify Workflow

**Workflow file**: `.github/workflows/tachi-permissions-verify.yml`

**Added in Feature 281** (CI & Governance Hardening Tail, F-4/F-5 follow-ups; PR #347, merged 2026-07-01). This workflow reddens CI — on PRs AND direct-to-`main` pushes — when `.claude/settings.json` and its governing doc (`docs/standards/CLAUDE_PERMISSIONS.md`) drift out of sync with each other or become internally invalid. It ports the already-shipped F-4 local pre-commit recipe (jq validity + AC-2 cross-check) into a CI back-stop, so a `--no-verify` commit, an uninstalled hook, or a GitHub-web-UI edit to `.claude/settings.json` cannot land on `main` unchecked.

**Extended in Feature 391** (Isolated and Auditable Operation, Part A; PR #392, merged 2026-11-21, patch release v4.48.3 pending). The same workflow also runs the **agent privilege guard**, `scripts/check-agent-privileges.py`, which pins what §8 of `docs/standards/CLAUDE_PERMISSIONS.md` (the agent and command privilege matrix) says to what the files under `.claude/agents/tachi/` and `.claude/commands/tachi.*.md` declare. It is a drift guard: it makes a privilege change visible in review and in CI, and it sandboxes nothing (§8.1 separates what Claude Code enforces from what the files only declare). **In a fork**, a change to a tachi agent's `tools:`, `model:` pin or frontmatter keys, or to a command's frontmatter keys, fails this workflow until §8 changes in the same pull request.

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/tachi-permissions-verify.yml` |
| Runner | `ubuntu-latest` (single OS — every check is an OS-independent string/JSON assertion) |
| Permissions | `contents: read` (no `security-events: write` — this workflow emits no SARIF) |
| Checkout | Full, non-sparse (`actions/checkout@v4` default) — required by step 3's `git rev-parse --show-toplevel` root resolution and by step 6's `git ls-files` |
| Reused script | `.aod/scripts/bash/claude-permissions-ac2-crosscheck.sh` (delivered #280 — reused verbatim, not reimplemented) |
| Privilege guard | `scripts/check-agent-privileges.py` (F-391) — standard library only, Python 3.9 or later; the runner's system `python3` runs it (no `actions/setup-python`); no network, no installs |

### Trigger Design (F-281 — dual-trigger with YAML anchor)

The workflow fires on **both** `pull_request` and `push: branches: [main]`. The path filter is shared between the two triggers via a single YAML anchor (`&verify_paths` / `*verify_paths`) so the trigger surface stays single-source — no second list to drift out of sync (the same F-250 lock-step rule applied by `tachi-pytest.yml` and `tachi-catalog-drift.yml`).

```yaml
on:
  pull_request:
    paths: &verify_paths
      - .claude/settings.json
      - docs/standards/CLAUDE_PERMISSIONS.md
      - .aod/scripts/bash/claude-permissions-ac2-crosscheck.sh
      - .claude/agents/tachi/**                   # F-391 — guard input: agent roster, tools:/model:/key set, Bash fences
      - .claude/commands/tachi.*.md               # F-391 — guard input: command frontmatter keys
      - scripts/check-agent-privileges.py         # F-391 — the guard itself
      - docs/guides/ISOLATED_OPERATION_TACHI.md   # F-391 — guard input: runbook §5 write-path table
      - .github/workflows/tachi-permissions-verify.yml
  push:
    branches: [main]
    paths: *verify_paths
```

**Why `push: branches: [main]`**: a `.claude/settings.json` or `CLAUDE_PERMISSIONS.md` edit can reach `main` via a direct push that bypasses the `pull_request` trigger entirely — the same direct-to-`main` bypass class already documented for `tachi-pytest.yml` (F-338) and `tachi-catalog-drift.yml` (F-329). The push leg closes that gap: any future direct-to-`main` commit touching the settings/doc pair will immediately fail CI, surfacing the drift in minutes rather than shipping it silently. Since F-391 the same shared anchor also carries the guard's four inputs (the agents, the commands, the guard script and the runbook), so an edit to any of them that lands by direct push is checked too.

### What it checks (six ordered steps)

1. **jq-presence guard** — fails loudly (`::error::jq missing on runner`) if a future runner-image change drops `jq`, rather than erroring ambiguously inside the next step.
2. **`jq empty .claude/settings.json`** — asserts the file is well-formed JSON.
3. **AC-2 cross-check** (`bash .aod/scripts/bash/claude-permissions-ac2-crosscheck.sh`) — the reused #280 script. The job fails on **any** non-zero exit: exit 1 (orphaned rule / mismatched table row) and exit 2 (invariant violation — missing files, jq parse error, empty section) both fail; there is no `continue-on-error` and the exit code is never swallowed.
4. **Doc-presence grep** — asserts `CLAUDE_PERMISSIONS.md` §3 ("Settings precedence") and §4 ("Per-rule rationale table") are present. This covers the two interactive-only acceptance criteria (AC-7, AC-12) that the AC-2 script cannot exercise on its own. The greps match byte-exact live headings — a future heading rename must update both the doc and the greps in the same commit.
5. **python3-presence guard** — fails loudly (`::error::python3 missing on runner`) if a future runner-image change drops `python3`, mirroring the jq guard. There is no `actions/setup-python` step: the guard is standard-library-only and the runner's system `python3` is newer than its 3.9 floor.
6. **Agent privilege guard** (F-391; SC-003, PRD SC-A3; `python3 scripts/check-agent-privileges.py --self-test`) — runs checks C1 to C7 against §8 of `CLAUDE_PERMISSIONS.md`, then C8, its own planted-mutation self-test:
   - **C1 roster** — every file under `.claude/agents/tachi/` that has frontmatter is a `tachi-*` agent with a §8 row, and every §8 row has a file. Any tracked non-`.md` file, any symlink and any `.md` file without frontmatter other than the allow-listed `_TACHI_AGENT_BEST_PRACTICES.md` is red.
   - **C2 to C4, agent declarations** — `tools:` equals the row's Tools cell (as sets), `model:` equals its Model cell, and the frontmatter keys are exactly `name`, `description`, `tools` and `model`.
   - **C5 commands** — each `.claude/commands/tachi.*.md` has a row in the commands table, and its frontmatter keys equal the row's Frontmatter keys cell.
   - **C6 shell fences** — the command families in the `bash`, `sh`, `shell` and `zsh` fences of each Bash-capable agent are a subset of its row's Bash families cell. `$(`, backticks, `eval`, `bash -c`, `sh -c`, `xargs` and process substitution are red.
   - **C7 write paths** — the paths in the runbook's §5 write-locations table (`docs/guides/ISOLATED_OPERATION_TACHI.md`) equal the union of the Writes cells in §8.
   - **C8 self-test** — copies the inputs to a temp directory and plants five mutations (a tool added, a planted `name: helper`, an unlisted file without frontmatter, a duplicate name, the allow-listed file with planted frontmatter). Each mutated copy must gain a finding that the unmutated copy lacked, or the run exits 2.

   Exit `0` means clean, `1` means drift (every finding is listed with its check id and file) and `2` means infrastructure (the matrix, the runbook or a section is missing, a cell or frontmatter shape cannot be parsed, an input is unreadable, git fails, or a mutation fails to fail). The job fails on **any** non-zero exit: there is no `continue-on-error`, and the exit code is never swallowed. The guard needs the default full checkout, because `git ls-files` decides which non-`.md` files in the agents directory count as tracked. Scope: `.claude/agents/tachi/**` and `.claude/commands/tachi.*.md` only. The adapter copies under `adapters/claude-code/` (#369) and skills' `allowed-tools`/`model` (#409) are not covered.

### Local invocation

```bash
# Steps 1-2 (JSON validity)
jq empty .claude/settings.json

# Step 3 (AC-2 cross-check — matches CI exactly)
bash .aod/scripts/bash/claude-permissions-ac2-crosscheck.sh

# Step 4 (doc-presence — manual grep, matches CI exactly)
grep -qE '^## 3\. Settings precedence' docs/standards/CLAUDE_PERMISSIONS.md && echo "§3 OK"
grep -qE '^## 4\. Per-rule rationale table' docs/standards/CLAUDE_PERMISSIONS.md && echo "§4 OK"

# Steps 5-6 (agent privilege guard + planted-mutation self-test — matches CI exactly)
python3 scripts/check-agent-privileges.py --self-test
```

The guard needs no network and writes nothing outside its self-test's temp directory. Add `--json` for a machine-readable summary. The guard's own pytest suite (`tests/scripts/test_agent_privilege_guard.py`) and the session-profile contract test (`tests/scripts/test_isolated_profile_contract.py`) run in `tachi-pytest.yml`, not in this workflow; run pytest in a scratch clone, as "Tachi Install Fidelity Workflow" → "Local invocation" explains (#365).

### Relationship to sibling dual-trigger workflows

`tachi-permissions-verify.yml` follows the same anchor-based dual-trigger pattern as `tachi-pytest.yml` (F-338) and `tachi-catalog-drift.yml` (F-329), but owns its **own** anchor and file — it MUST NOT touch either sibling's anchor (`&hardening_paths` / `&drift_paths`).

| Workflow | Guards | Anchor |
|----------|--------|--------|
| `tachi-pytest.yml` | Substitution-surface hardening (init.sh, template-substitute.sh, etc.) | `&hardening_paths` |
| `tachi-catalog-drift.yml` | ORDERED_FRAMEWORKS catalog fingerprint integrity | `&drift_paths` |
| `tachi-permissions-verify.yml` | `.claude/settings.json` ↔ `CLAUDE_PERMISSIONS.md` sync; tachi agent and command privileges ↔ `CLAUDE_PERMISSIONS.md` §8 (F-391) | `&verify_paths` |

**Reference**: `specs/281-ci-governance-hardening-tail/spec.md` FR-281.1 through FR-281.8. ADR precedent: `docs/architecture/02_ADRs/ADR-037-*.md` D-14 (catalog-drift-guard direct-invocation / single-OS / anchor pattern). F-391 additions: `specs/391-isolated-auditable-operation/plan.md` AD-3, `docs/architecture/02_ADRs/ADR-049-privilege-contract-and-write-confinement.md` and §8 of `docs/standards/CLAUDE_PERMISSIONS.md` (the matrix the guard pins). Neither the workflow nor the guard reads a tachi environment variable — see `docs/devops/environment-variables.md`.

---

## Tachi Install Fidelity Workflow

**Workflow file**: `.github/workflows/tachi-install-fidelity.yml`

**Added in Feature 373** (Adopter Install + Output Fidelity Fixes, PR #375, merged 2026-10-10, patch release v4.48.1 pending). This workflow reddens CI — on PRs AND direct-to-`main` pushes — when `INSTALL_MANIFEST.md` drifts from what an adopter actually needs (a missing skill, agent, command, or distributable script; a manifest hygiene break; a non-stdlib import reaching a distributable script at module load; or a manual-install loop that no longer matches byte-for-byte across `README.md` and `docs/guides/DEVELOPER_GUIDE_TACHI.md`), when the deterministic extraction pipeline regresses, or when a stale `report-data.typ` would silently render with the wrong risk posture.

**Extended in Feature 391** (Isolated and Auditable Operation, Part A; PR #392, merged 2026-11-21, patch release v4.48.3 pending). The same workflow also reddens CI when the agents an install path produces carry `tools:` that differ from §8 of `docs/standards/CLAUDE_PERMISSIONS.md` (SC-004, PRD SC-A4; in `manifest-completeness`), when the isolated-operation runbook `docs/guides/ISOLATED_OPERATION_TACHI.md` drops out of the manifest or is not installed (`manifest-completeness`), and when a report run writes anywhere outside its output directory and `$TMPDIR` (write confinement, SC-005; in `report-posture`).

**Extended in Feature 374** (Large-Architecture Pipeline Resilience, PR 1; PR #423, a `fix(374)` patch release). Three more jobs, `f374-offline`, `f374-py39-floor` and `f374-macos`, run PR 1's offline modules on synthetic fixtures, with no model, no network and no Typst: the planner (`scripts/tachi-stage.py`), the two renderers (`scripts/render-risk-scores.py`, `scripts/render-compensating-controls.py`) and their helper modules. They redden CI when that code or its contract text regresses, when the new scripts' line coverage falls below 80%, when `scripts/tachi_parsers.py`'s coverage falls below its recorded floor, when a shipped script or its tests stops working on Python 3.9, or when SARIF identity breaks on a case-insensitive volume. See "The three F-374 jobs" below.

**Extended again in Feature 374, PR 2** (Track O; PR #425, merged 2026-12-21, `fix(374)`, v4.48.6). The same three jobs also run PR 2's offline modules: the `threats.md` joiner (`scripts/join-threats-md.py`), the rewritten `threats.sarif` generator (`scripts/generate-threats-sarif.py`), the chain script (`scripts/attack-chains.py`), the report assembler (`scripts/assemble-report.py`) and the threat model's checks (`scripts/check-threat-model.py`), with the planner's PR 2 modes. `extraction-fidelity` gains the two chain-outcome modules, and `report-posture`'s write-confinement module also runs each F-374 entry in a project of its own. No job is added.

**Extended in Feature 488** (Scoring and Delta Rules; PR #489, merged 2026-12-22, `fix(488)`, v4.48.8; PR #500, merged 2026-12-26, `fix(488)`, v4.48.9 via #501). `f374-offline` and `f374-py39-floor` gain eight offline modules for the scoring, detection and delta rules, and the coverage gate gains `scripts/tachi_maestro_rules.py`. No job is added. `tachi-maestro-coverage.yml` gains one path, `scripts/join-threats-md.py`, which writes the Section 6 clean/n-a token.

**Extended in Features 502 and 511** (every new finding under its own ID, and links from new findings that may repeat a carried one; PR #512, `fix(502)`, and PR #513, `fix(511)`, both merged 2026-12-28, released together in v4.48.10 via #514). `f374-offline` and `f374-py39-floor` gain two offline modules, both from F-511: `test_repeat_links.py` and `test_links_change_nothing.py`. F-502 adds no module. Both features change the `paths:` list. No workflow or job is added.

**Extended in Feature 503** (a stuck threat agent can't hold a run; PR #521, `fix(503)`, merged 2027-01-01 and released in v4.48.11 via #522). `f374-offline`, `f374-py39-floor` and `f374-macos` gain one module, `test_wave_wait.py`. `paths:` gains it and the contract it is read with, `specs/503-wave-deadline/contracts/wave-wait.md`. No workflow or job is added.

| Property | Value |
|----------|-------|
| Workflow file | `.github/workflows/tachi-install-fidelity.yml` |
| Jobs | `manifest-completeness`, `extraction-fidelity`, `report-posture`; F-374 adds `f374-offline`, `f374-py39-floor` and `f374-macos` |
| Runner | `ubuntu-latest` (all three jobs); the F-374 jobs: `ubuntu-latest`, `ubuntu-24.04` (`f374-py39-floor`) and `macos-latest` (`f374-macos`) |
| Timeout | 10 minutes per job |
| Permissions | `contents: read` |
| Python version | 3.11 (3.9 in `f374-py39-floor`) |
| Pytest dependencies | `pytest>=8`, `pytest-timeout>=2`, `pyyaml>=6`; `f374-offline` adds `pytest-cov>=4.1`, a test dependency only (the shipped scripts stay stdlib-only) |
| Extra tooling | `report-posture` only — `typst-community/setup-typst@v5`, with `TACHI_REQUIRE_TYPST: "1"` set in the job `env:` |

### The three jobs

1. **`manifest-completeness`** — runs `tests/scripts/test_install_manifest_completeness.py` only. This is the K1/K2 guard (FR-K2.2–K2.5): every `.claude/skills/tachi-*` dir, every `.claude/commands/tachi.*.md` file, and every distributable `scripts/*.py` a distributed command/agent/skill/template references must be covered by `INSTALL_MANIFEST.md` or carry an explicit, reasoned exclusion. Since F-391 (T028) the same module also pins the isolated-operation runbook (`docs/guides/ISOLATED_OPERATION_TACHI.md`) as a docs-table row and a manifest-block entry that `install.sh` places byte-for-byte, and asserts **SC-A4**: after each documented install path — `install.sh`, the README's manual install loop under bash, and the same loop under interactive zsh — every installed `.claude/agents/tachi/` agent's `tools:` set equals its row in §8 of `docs/standards/CLAUDE_PERMISSIONS.md` (`test_installed_agent_tools_match_matrix`, with a synthetic negative matrix, `test_installed_tools_negative_matrix`, so the comparison cannot go vacuous). Both sides are read with the privilege guard's own parser (`scripts/check-agent-privileges.py`, loaded by path), so the test and the guard cannot disagree about a cell or a `tools:` shape. The zsh path skips on the CI runner, which has no zsh (#415), so CI asserts SC-A4 on the other two paths. The job's pytest invocation is unchanged: the new cases live in the module it already runs, in `.git`-less throwaway sources and projects under `tmp_path`.
2. **`extraction-fidelity`** — runs the pre-existing extraction/parser modules on a bare `ubuntu-latest` runner for the first time, plus two new F-373 modules: `test_tachi_parsers.py`, `test_extract_infographic_data.py`, `test_extract_report_data.py`, `test_extractor_contract_fixes.py`, `test_executive_architecture_payload.py`, `test_gemini_request_contract.py` (new — the K14 static request-contract test), and `test_extraction_sibling_parity.py` (new — W2, compares posture/severity/delta counts and MAESTRO output between the infographic JSON and `report-data.typ` on shared fixtures). F-374 PR 2 (T098) adds `test_attack_chains.py` and `test_attack_chain_extraction.py`: they read the chain outcome record and the chain headings through `tachi_parsers.py`, drive `extract-report-data.py`'s chain path (FR-K4.1), and the second pins the report templates' text. No `mmdc` is installed on this runner; the five `mmdc`-dependent cases in `test_extract_report_data.py`'s Typst fixture skip rather than fail, and every other case in these nine modules must pass.
3. **`report-posture`** — runs `tests/scripts/test_report_posture_contract.py` and `tests/scripts/test_write_confinement.py` in one pytest session, with Typst installed via `typst-community/setup-typst@v5` and `TACHI_REQUIRE_TYPST: "1"` set so a missing Typst fails this job instead of silently skipping the gate. The posture module asserts that a `report-data.typ` built without the `risk-posture-level`/`risk-posture-label` variables fails Typst compilation with an explicit regenerate-instruction panic, rather than rendering with a stale or default posture. The write-confinement module (F-391, SC-005) runs the report-assembler's three commands (`extract-report-data.py --build-dir`, `typst compile`, `extract-report-data.py --remove-build-dir`) in a throwaway adopter project and fails on any write outside the output directory and `$TMPDIR`. Since F-374 it also runs each of PR 1's and PR 2's installed entries in a project of its own, with the same check (ADR-050 D16); PR 2's groups build their synthetic runs with the builders of `test_threats_md_join.py`, `test_chain_script.py` and `test_report_assembly.py`. Of the write-confinement module, only the cases that compile are Typst-gated; the rest (the command-line refusals, the `TACHI_MMDC_PUPPETEER_CONFIG` cases, the bytecode-cache cases and the static checks of the recipe documents) runs without Typst. See `docs/devops/environment-variables.md` → "F-373 Report-Posture Typst Gate" for the `TACHI_REQUIRE_TYPST` contract.

### The three F-374 jobs

**Added in Feature 374** (PR 1, PR #423; ADR-050 D16). Wired in W1 (T022), with `test_tachi_scoring_rules.py` and `test_render_risk_scores.py` added in W2 (T047) and `test_render_compensating_controls.py` in W3 (T039). PR 2 (PR #425, merged) added `test_threats_md_join.py`, `test_threats_sarif.py`, `test_chain_script.py` and `test_report_assembly.py` in W2′ (T114) and `test_threat_model_checks.py` in W3′ (T098). F-488 added `test_trust_resolver.py`, `test_scoring_rules_488.py` and `test_contract_text_488.py` in PR #489, and `test_maestro_rules.py`, `test_pattern_synthesis.py`, `test_pattern_classification_rules.py`, `test_likelihood_rubric.py` and `test_reassessment_pass.py` in PR #500. F-511 added `test_repeat_links.py` and `test_links_change_nothing.py` in PR #513. F-503 added `test_wave_wait.py` in PR #521.

| Job | Runner | Python | What it runs |
|-----|--------|--------|--------------|
| `f374-offline` | `ubuntu-latest` | 3.11 | The module list below under `pytest-cov`, then the `tachi_parsers.py` ratchet |
| `f374-py39-floor` | `ubuntu-24.04` | 3.9 | The same list without coverage and without `test_sarif_common_affected_assets.py`. 3.9 is pinned to `ubuntu-24.04` because `actions/setup-python` has no 3.9 build for `ubuntu-latest` |
| `f374-macos` | `macos-latest` | 3.11 | `tests/scripts/test_sarif_identity.py` and `tests/scripts/test_wave_wait.py` |

The module list is `test_tachi_parts.py`, `test_tachi_stage.py`, `test_wave_wait.py`, `test_tachi_scoring_rules.py`, `test_trust_resolver.py`, `test_scoring_rules_488.py`, `test_maestro_rules.py`, `test_pattern_synthesis.py`, `test_pattern_classification_rules.py`, `test_likelihood_rubric.py`, `test_reassessment_pass.py`, `test_render_risk_scores.py`, `test_render_compensating_controls.py`, `test_threats_md_join.py`, `test_threats_sarif.py`, `test_chain_script.py`, `test_report_assembly.py`, `test_threat_model_checks.py`, `test_repeat_links.py`, `test_links_change_nothing.py`, `test_runtime_floor_374.py`, `test_tachi_parsers.py`, `test_sarif_identity.py`, `test_fixture_374.py`, `test_contract_text_374.py`, `test_contract_text_488.py`, `test_reference_paths.py` (added by #487) and `test_cvss_category_defaults.py`, all under `tests/scripts/`. `f374-offline` also runs `test_sarif_common_affected_assets.py`, so that `sarif_common.py`'s coverage counts that module's tests.

1. **`f374-offline` — the coverage gate (its first step).** `python3 -m pytest --cov --cov-config=tests/scripts/coverage-f374.ini --cov-report=term-missing <the list>`. The config's `include` names thirteen new or rewritten shipped scripts (F-488 PR 2 added `tachi_maestro_rules.py`, T045): PR 1's seven, `tachi_parts.py`, `tachi_scoring.py`, `sarif_common.py`, `tachi-stage.py`, `tachi_scoring_rules.py`, `render-risk-scores.py` and `render-compensating-controls.py`, and PR 2's five, `join-threats-md.py`, `attack-chains.py`, `assemble-report.py`, the rewritten `generate-threats-sarif.py` (T114) and `check-threat-model.py` (T098). It sets `fail_under = 80` with `precision = 2`, so a total of 79.6% fails rather than rounding up to a pass (constitution VI and VII). Only in-process runs count: the gated tests load each entry through `tests/conftest.py`'s `_load_hyphenated_script` and call its `main(argv)`, and coverage's subprocess support stays off, so a subprocess run adds nothing (H15). A script joins `include` in the commit that wires its tests into the job.
2. **`f374-offline` — the ratchet (its second step).** `tachi_parsers.py` is extended, not new, and its legacy code would dominate its figure, so it is held to the floor that T001 measured (44.9%, `specs/374-large-architecture-pipeline-resilience/test-results/prestate.md`) instead of 80%: `python3 -m pytest --cov=scripts --cov-report= tests/scripts/test_tachi_parsers.py`, then `python3 -m coverage report --include=scripts/tachi_parsers.py --precision=1 --show-missing --fail-under=44.9`. The floor and the check count the same tests, so each new parser function's unit tests go in `test_tachi_parsers.py`. The floor is never lowered within the bundle.
3. **`f374-py39-floor` — the runtime floor (spec S-11).** The shipped scripts run on Python 3.9 and later, so their tests run on 3.9 too, and a later API in a script or a test fails here. No coverage runs: the gate runs once, in `f374-offline`.
4. **`f374-macos` — the case-insensitive volume (ADR-050 D7, KB Entry 24) and the watch's clock (ADR-050 D6).** Three of `test_sarif_identity.py`'s cases need a real case-insensitive volume, and macOS is the platform most adopters use; the other cases fake the filesystem and also run in both Linux jobs. That module renders `risk-scores.sarif` and `compensating-controls.sarif` through both renderers, on `test_render_risk_scores.py`'s project harness (FR-E.2's two-run model). Since PR 2 (T099) it also drives `generate-threats-sarif.py`, on `test_threats_sarif.py`'s project, so a change to either renderer, the generator, the planner, the helpers they import, or either harness reruns this job. `test_wave_wait.py` runs here too (F-503), because on macOS's own Python 3.9 `time.monotonic()` starts at zero in each process. One of its cases starts two real processes, under this job's Python and under `/usr/bin/python3`.

**Lock-step (KB Entry 3).** A module, the surfaces it reads, its `paths:` entries and its invocation line in each `f374-*` job that runs it land in one commit, and the two module lists stay one list apart from the one extra module. At PR 1's W4 push the gate measured 96.35% against 80%, and the ratchet 83.4% against 44.9% (`specs/374-large-architecture-pipeline-resilience/test-results/ci-pr1.md`). At PR 2's W4′ (T127), over the twelve scripts, the gate measured 98.14% and the ratchet 85.9% (`specs/374-large-architecture-pipeline-resilience/test-results/ci-pr2.md`).

**Test-ID length limit (F-488).** `tests/conftest.py` refuses any test ID over 32,768 characters at collection, in every pytest run under `tests/`. The run ends with a usage error that names the test; give the long parameter a short `id=`. The reason: `pytest -v` prints each ID on one line, and GitHub's runner masks secrets in time quadratic in a line's length (actions/runner#4798). A 1 MB `parametrize` ID stalled `f374-py39-floor` this way: the job was cancelled at its limit with no log, and neither the step's timeout nor a per-test timeout ended it. Only that job was hit, because it gets pytest 8 (the last to run on 3.9), which prints the whole value; pytest 9 shortens it. If a job ends that way again, look for an oversized output line first. Record: `specs/488-scoring-delta-rules/test-results/gates.md`, W3′ "TW-CI's cause".

### Trigger Design (F-373 — dual-trigger with YAML anchor)

The workflow fires on **both** `pull_request` and `push: branches: [main]`, following the same shared-anchor pattern as `tachi-pytest.yml` (F-338), `tachi-catalog-drift.yml` (F-329), and `tachi-permissions-verify.yml` (F-281) — a single path list (`&fidelity_paths` / `*fidelity_paths`) so there is no second list to drift out of sync, closing the same direct-to-`main` bypass class issue #338 exploited once before.

```yaml
on:
  pull_request:
    paths: &fidelity_paths
      - INSTALL_MANIFEST.md
      - .claude/skills/**
      - .claude/commands/**
      - .claude/agents/tachi/**
      - templates/tachi/**
      - scripts/*.py
      - scripts/install.sh
      - README.md
      - docs/guides/DEVELOPER_GUIDE_TACHI.md
      # ... (full list in .github/workflows/tachi-install-fidelity.yml)
  push:
    branches: [main]
    paths: *fidelity_paths
```

The `paths:` list is intentionally broad — together with `adapters/**` and the two manual-install-loop docs, it matches **every** `INSTALL_MANIFEST.md` entry — because all three jobs together run in well under a minute. This is the opposite trigger-design trade-off from the installer's own K3 suite below: broad trigger + fast run, instead of narrow trigger + slow run. F-391 added three entries: `tests/scripts/test_write_confinement.py`, and two files the SC-A4 cases read that no other entry covers, `docs/standards/CLAUDE_PERMISSIONS.md` and `docs/guides/ISOLATED_OPERATION_TACHI.md`. The guard script whose parsers those cases load matches `scripts/*.py`, and the agents they compare match `.claude/agents/tachi/**`.

F-374 (T022, T047, T039) added fourteen entries: eleven test modules for the `f374-*` jobs (two of them, `test_cvss_category_defaults.py` and `test_sarif_common_affected_assets.py`, predate it), the fixture generator `tests/scripts/generate_large_arch_fixture.py`, the synthetic fixture tree `tests/scripts/fixtures/large_arch/**` and the coverage config `tests/scripts/coverage-f374.ini`. Its scripts match `scripts/*.py`, and the schemas, skills, agents, commands, adapter copies, output templates and shipped examples that its modules read already match entries above. So any edit to a script also reruns the three `f374-*` jobs, which run several thousand cases and are the slower part of this workflow, each within the 10-minute job timeout. PR 2 (T114, T098) added ten more: the seven test modules named above (five in the `f374-*` jobs, two in `extraction-fidelity`) and three inputs that `test_contract_text_374.py` reads, ADR-050's text and the feature's `contracts/threat-model-records.md` and `contracts/part-files.md`. F-488 added fifteen: its eight test modules, the variance tool `tests/tools/score_variance.py`, the fixture tree `tests/scripts/fixtures/pattern_synthesis/**`, and five documents that its drift checks read (the Tech Stack and system design READMEs, ADR-018, and the feature's `contracts/pr1-scoring.md` and `contracts/pr2-detection.md`).

F-502 (T017) widened two entries, because its contract-text sweep reads every command and every adapter: `.claude/commands/tachi.*.md` became `.claude/commands/**`, and `adapters/claude-code/**` became `adapters/**`. It also added three, so that a change of text alone still runs the modules that read it: `docs/architecture/**`, the F-374 feature's `contracts/cli.md` and its own `contracts/idmap-check.md`. F-511 (T022) added five: its two test modules, its `contracts/links.md`, and `FROZEN.json` and `repeat-linker.frozen.md` under its `test-results/spike/`. F-503 (T013) added two: `tests/scripts/test_wave_wait.py` and its `contracts/wave-wait.md`.

### Relationship to `tachi-pytest.yml`'s K3 installer suite

`tachi-install-fidelity.yml` and the K3 addition to `tachi-pytest.yml` (see "Tachi Pytest Workflow" → "Feature History" above) both ship with F-373 and both guard installer-adjacent surfaces, but they are deliberately **not** the same gate:

| Workflow | Guards | Runner(s) | Why split |
|----------|--------|-----------|-----------|
| `tachi-install-fidelity.yml` | Manifest completeness, extraction/report fidelity, report posture, write confinement (F-391), installed-agent tools vs §8 (F-391) | Single `ubuntu-latest`, 3 jobs | Broad `paths:` trigger is safe because the run takes seconds |
| `tachi-pytest.yml` (K3 addition) | `scripts/install.sh` itself — the `--follow-symlinks` destination-containment pre-flight and the `--version` ref-restore trap | Existing 2-OS bash matrix (macOS bash 3.2.57 + ubuntu bash 5.x) | The installer must be proven on both bash dialects it actually ships to, but that matrix takes 22–29 minutes — too slow for a trigger as broad as `&fidelity_paths`, so `tachi-pytest.yml`'s `paths:` anchor gains only `scripts/install.sh`, the K3 tests, and their helpers/fixtures |

### Relationship to sibling dual-trigger workflows

| Workflow | Guards | Anchor |
|----------|--------|--------|
| `tachi-pytest.yml` | Substitution-surface hardening (init.sh, template-substitute.sh, etc.) | `&hardening_paths` |
| `tachi-catalog-drift.yml` | ORDERED_FRAMEWORKS catalog fingerprint integrity | `&drift_paths` |
| `tachi-permissions-verify.yml` | `.claude/settings.json` ↔ `CLAUDE_PERMISSIONS.md` sync; tachi agent and command privileges ↔ `CLAUDE_PERMISSIONS.md` §8 (F-391) | `&verify_paths` |
| `tachi-install-fidelity.yml` | Manifest completeness + extraction/report fidelity + report posture + write confinement and installed-agent tools vs §8 (F-391) + the offline pipeline modules, their coverage gate and ratchet, the Python 3.9 floor and the case-insensitive-volume SARIF identity cases (F-374) | `&fidelity_paths` |

### Local invocation

```bash
# Run these in a scratch clone of committed HEAD, never in the main working tree:
# the report tests and the extractors re-render tracked example PNGs (#365).
SCRATCH="$(mktemp -d)" && git clone --no-hardlinks . "$SCRATCH/tachi" && cd "$SCRATCH/tachi"

# manifest-completeness (includes the F-391 runbook cases and SC-A4)
python3 -m pytest tests/scripts/test_install_manifest_completeness.py -v

# extraction-fidelity
python3 -m pytest \
  tests/scripts/test_tachi_parsers.py \
  tests/scripts/test_extract_infographic_data.py \
  tests/scripts/test_extract_report_data.py \
  tests/scripts/test_extractor_contract_fixes.py \
  tests/scripts/test_executive_architecture_payload.py \
  tests/scripts/test_gemini_request_contract.py \
  tests/scripts/test_extraction_sibling_parity.py \
  tests/scripts/test_attack_chains.py \
  tests/scripts/test_attack_chain_extraction.py \
  -v

# report-posture (requires Typst on PATH; TACHI_REQUIRE_TYPST=1 matches CI exactly)
TACHI_REQUIRE_TYPST=1 python3 -m pytest \
  tests/scripts/test_report_posture_contract.py \
  tests/scripts/test_write_confinement.py \
  -v

# f374-offline, step 1: the coverage gate (needs pytest-cov>=4.1)
python3 -m pytest \
  --cov --cov-config=tests/scripts/coverage-f374.ini --cov-report=term-missing \
  tests/scripts/test_tachi_parts.py \
  tests/scripts/test_tachi_stage.py \
  tests/scripts/test_wave_wait.py \
  tests/scripts/test_tachi_scoring_rules.py \
  tests/scripts/test_trust_resolver.py \
  tests/scripts/test_scoring_rules_488.py \
  tests/scripts/test_maestro_rules.py \
  tests/scripts/test_pattern_synthesis.py \
  tests/scripts/test_pattern_classification_rules.py \
  tests/scripts/test_likelihood_rubric.py \
  tests/scripts/test_reassessment_pass.py \
  tests/scripts/test_render_risk_scores.py \
  tests/scripts/test_render_compensating_controls.py \
  tests/scripts/test_threats_md_join.py \
  tests/scripts/test_threats_sarif.py \
  tests/scripts/test_chain_script.py \
  tests/scripts/test_report_assembly.py \
  tests/scripts/test_threat_model_checks.py \
  tests/scripts/test_repeat_links.py \
  tests/scripts/test_links_change_nothing.py \
  tests/scripts/test_runtime_floor_374.py \
  tests/scripts/test_tachi_parsers.py \
  tests/scripts/test_sarif_identity.py \
  tests/scripts/test_fixture_374.py \
  tests/scripts/test_contract_text_374.py \
  tests/scripts/test_contract_text_488.py \
  tests/scripts/test_reference_paths.py \
  tests/scripts/test_cvss_category_defaults.py \
  tests/scripts/test_sarif_common_affected_assets.py \
  -v

# f374-offline, step 2: the tachi_parsers.py ratchet
python3 -m pytest --cov=scripts --cov-report= tests/scripts/test_tachi_parsers.py
python3 -m coverage report --include=scripts/tachi_parsers.py --precision=1 --show-missing --fail-under=44.9

# f374-py39-floor: the step 1 list under Python 3.9, without --cov and without
# test_sarif_common_affected_assets.py

# f374-macos (three real-volume cases need a case-insensitive volume, as macOS's default is; the watch's clock differs on macOS)
python3 -m pytest tests/scripts/test_sarif_identity.py tests/scripts/test_wave_wait.py -v
```

### Rollback note (v4.48.1 patch release)

`install.sh --version v4.48.0` is the mechanical way to pin a tachi install to the pre-F-373 release, and it is how an adopter would normally roll back a patch they didn't want. **Do not use it to roll back this one.** `v4.48.0` is the release whose infographic image request is broken — it sends `aspectRatio`/`imageSize` directly under `generationConfig` instead of nested under `generationConfig.imageConfig`, so the Gemini API rejects every image request with HTTP 400 — and it still names the shut-down `-preview` model chain. Pinning back to it does not undo a F-373 regression; it reintroduces the exact rendering failure F-373 exists to fix. If a genuine F-373 regression surfaces, the correct response is a forward fix on top of v4.48.1, not a version-pin rollback.

### Feature History

| Feature | PR | Change |
|---------|----|--------|
| F-373 | #375 | Initial workflow — `manifest-completeness` + `extraction-fidelity` + `report-posture` jobs; dual-trigger YAML anchor `&fidelity_paths`; first CI gate to run the pre-existing extraction/parser modules on a bare `ubuntu-latest` runner |
| F-391 | #392 | `manifest-completeness` gains the runbook's manifest-entry cases and SC-A4 (`test_installed_agent_tools_match_matrix` on the `install-sh`, `manual-loop` and `manual-loop-zsh` paths, plus `test_installed_tools_negative_matrix`) inside its existing module; `report-posture` gains `tests/scripts/test_write_confinement.py` (write confinement, SC-005) in the same pytest session as the K13 stale-data gate; `paths:` gains `tests/scripts/test_write_confinement.py`, `docs/standards/CLAUDE_PERMISSIONS.md` and `docs/guides/ISOLATED_OPERATION_TACHI.md` |
| F-374 (PR 1) | #423 | Three jobs for PR 1's offline modules (ADR-050 D16): `f374-offline` (Python 3.11, with the 80% line-coverage gate over the seven scripts in `tests/scripts/coverage-f374.ini`, counting in-process runs only, then the `tachi_parsers.py` ratchet at T001's 44.9% floor), `f374-py39-floor` (the same list on Python 3.9, pinned to `ubuntu-24.04`, the S-11 runtime floor) and `f374-macos` (`test_sarif_identity.py` alone, for its real case-insensitive-volume cases); `paths:` gains fourteen F-374 entries (eleven test modules, the fixture generator and tree, and the coverage config); wired in W1 (T022), W2 (T047) and W3 (T039) |
| F-374 (PR 2) | #425 | No job added. The `f374-*` module list gains PR 2's five modules (`test_threats_md_join.py`, `test_threats_sarif.py`, `test_chain_script.py`, `test_report_assembly.py`, `test_threat_model_checks.py`), and the coverage gate's `include` its five scripts (twelve in all); `f374-macos` also drives the rewritten `threats.sarif` generator; `extraction-fidelity` gains `test_attack_chains.py` and `test_attack_chain_extraction.py`; `report-posture`'s write-confinement module runs PR 2's entries; `paths:` gains ten entries (seven test modules and three contract inputs); wired in W2′ (T114) and W3′ (T098) |
| F-488 (PR 1) | #489 | No job added. `f374-offline` and `f374-py39-floor` gain `test_trust_resolver.py`, `test_scoring_rules_488.py` and `test_contract_text_488.py`; `paths:` gains eight entries (T029, T086) |
| F-488 (PR 2) | #500 | No job added. The same two jobs gain `test_maestro_rules.py`, `test_pattern_synthesis.py`, `test_pattern_classification_rules.py`, `test_likelihood_rubric.py` and `test_reassessment_pass.py`; the coverage gate's `include` gains `tachi_maestro_rules.py`; `paths:` gains seven entries (T045, T057, T070). `tests/conftest.py`'s test-ID limit applies to every workflow that runs pytest |
| F-502 | #512 | No job or module added. `paths:` widens `.claude/commands/tachi.*.md` to `.claude/commands/**` and `adapters/claude-code/**` to `adapters/**`, and gains three entries (`docs/architecture/**` and two contract inputs) (T017) |
| F-511 | #513 | No job added. `f374-offline` and `f374-py39-floor` gain `test_repeat_links.py` and `test_links_change_nothing.py`; the coverage gate's `include` does not change; `paths:` gains five entries (the two modules and three inputs) (T022) |
| F-503 | #521 | No job added. `f374-offline`, `f374-py39-floor` and `f374-macos` gain `test_wave_wait.py`; the coverage gate's `include` does not change; `paths:` gains two entries (the module and its contract) (T013) |

**Reference**: `specs/373-adopter-install-output-fidelity/spec.md` NFR-7. Contract: `specs/373-adopter-install-output-fidelity/contracts/manifest-completeness.md`. No adopter-facing environment variables introduced; one test-only CI variable (`TACHI_REQUIRE_TYPST`) — see `docs/devops/environment-variables.md` → "F-373 Report-Posture Typst Gate".

**F-391 reference**: `specs/391-isolated-auditable-operation/spec.md` (SC-004, SC-005) and `docs/architecture/02_ADRs/ADR-049-privilege-contract-and-write-confinement.md`. `TACHI_REQUIRE_TYPST` is now also read by `test_write_confinement.py`, with the same contract. The feature's one new variable, `TACHI_MMDC_PUPPETEER_CONFIG`, is adopter-facing and opt-in; the CI jobs leave it unset (the write-confinement tests remove it from their children's environment) — see `docs/devops/environment-variables.md` → "F-391 Isolated and Auditable Operation (Part A) — Adopter Variable".

**F-374 reference**: `specs/374-large-architecture-pipeline-resilience/spec.md` (S-11, the runtime floor) and `docs/architecture/02_ADRs/ADR-050-large-architecture-output-authority.md` D16 (test and CI placement, with its 2026-11-22 coverage amendment). The `f374-*` jobs read no environment variable and need no secret.

---

## Platform Guides

### GitHub Actions (Recommended)

**Best For**: Projects hosted on GitHub, flexible workflow needs

**Setup**:
1. Create `.github/workflows/ci.yml`
2. Define workflow stages (lint, test, build, deploy)
3. Add repository secrets (Settings → Secrets and Variables)

**Example Workflow**:
```yaml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '20'
      - run: npm ci
      - run: npm test
      - run: npm run lint

  deploy-staging:
    needs: test
    if: github.event_name == 'pull_request'
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Staging
        run: |
          # Platform-specific deployment command
          echo "Deploy to staging"

  deploy-production:
    needs: test
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v3
      - name: Deploy to Production
        run: |
          # Platform-specific deployment command
          echo "Deploy to production"
```

**Resources**:
- [GitHub Actions Documentation](https://docs.github.com/en/actions)
- [Workflow Syntax](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions)

---

### Vercel (Frontend/Full-Stack)

**Best For**: Next.js, React, Vue, static sites

**Setup**:
1. Install Vercel CLI: `npm i -g vercel`
2. Link project: `vercel link`
3. Configure via `vercel.json` or dashboard

**Auto-Deploy**:
- **PR**: Auto-deploys to preview URL
- **main branch**: Auto-deploys to production

**Configuration** (`vercel.json`):
```json
{
  "buildCommand": "npm run build",
  "devCommand": "npm run dev",
  "installCommand": "npm install",
  "framework": "{{FRAMEWORK}}",
  "regions": ["{{REGION}}"]
}
```

**Resources**:
- [Vercel Documentation](https://vercel.com/docs)
- [GitHub Integration](https://vercel.com/docs/concepts/git/vercel-for-github)

---

### Railway (Backend/Full-Stack)

**Best For**: Node.js, Python, Go, Docker-based apps

**Setup**:
1. Connect GitHub repository
2. Configure build command
3. Set environment variables
4. Define services in `railway.toml`

**Resources**:
- [Railway Documentation](https://docs.railway.app/)

---

### GitLab CI

**Best For**: Projects on GitLab

**Setup**: Create `.gitlab-ci.yml`

**Example**:
```yaml
stages:
  - test
  - deploy

test:
  stage: test
  script:
    - npm ci
    - npm test

deploy:
  stage: deploy
  script:
    - echo "Deploy to production"
  only:
    - main
```

---

## Essential CI/CD Components

### 1. Linting
```yaml
- name: Lint Code
  run: npm run lint
```

### 2. Type Checking
```yaml
- name: Type Check
  run: npm run typecheck
```

### 3. Unit Tests
```yaml
- name: Run Tests
  run: npm test
```

### 4. Build Verification
```yaml
- name: Build Application
  run: npm run build
```

### 5. Security Scanning
```yaml
- name: Security Audit
  run: npm audit --audit-level=moderate
```

---

## Environment Variables in CI/CD

### GitHub Actions
```yaml
env:
  DATABASE_URL: ${{ secrets.DATABASE_URL }}
  API_KEY: ${{ secrets.API_KEY }}
```

### Vercel
- Set via dashboard: Settings → Environment Variables
- Or CLI: `vercel env add VARIABLE_NAME`

---

## Best Practices

### DO ✅
- Run tests before deployment
- Use separate workflows for staging and production
- Cache dependencies to speed up builds
- Set up failure notifications
- Use environment-specific secrets

### DON'T ❌
- Commit secrets to repository
- Skip tests in CI
- Deploy directly to production without staging
- Ignore failed builds
- Use hardcoded credentials

---

## Monitoring CI/CD

Track these metrics:
- **Build Time**: Target <5 minutes
- **Success Rate**: Target >95%
- **Deployment Frequency**: Measure velocity
- **Mean Time to Recovery**: Track incident response

---

## Troubleshooting

### Build Fails on CI but Works Locally
- Check Node.js versions match
- Verify all dependencies in package.json
- Check environment variables are set
- Review CI logs for specific errors

### Slow Builds
- Enable dependency caching
- Parallelize test suites
- Optimize build commands
- Use smaller Docker base images

---

## Next Steps

After setting up CI/CD:
1. ✅ Add status badges to README
2. ✅ Configure branch protection rules
3. ✅ Set up deployment notifications
4. ✅ Document deployment process in README
5. ✅ Train team on CI/CD workflows

---

**Template Instructions**: Choose ONE platform and set up basic CI/CD. Expand with additional checks as project matures.
