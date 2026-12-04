#!/usr/bin/env bash
# =============================================================================
# scripts/update.sh — Adopter-facing CLI for upstream → downstream template updates
# =============================================================================
# Part of feature 129 (downstream template update mechanism).
#
# This is the entry point invoked by `make update` and the `/aod.update` slash
# command. It orchestrates the full update pipeline:
#
#   preflight → fetch → plan → validate → stage → preview → apply → cleanup
#
# Direction of data flow: upstream template → downstream adopter project.
#
# Bash 3.2 compatible (macOS default `/bin/bash`).
#
# See:
#   - specs/129-downstream-template-update/contracts/cli-contract.md
#   - specs/129-downstream-template-update/contracts/manifest-schema.md
#   - specs/129-downstream-template-update/contracts/version-schema.md
#   - specs/129-downstream-template-update/data-model.md §Entity 5 (lock)
#   - specs/129-downstream-template-update/plan.md §C2 (pipeline)
#
# Exit codes (authoritative — see cli-contract.md):
#   0  success (or dry-run completed)
#   1  generic failure
#   2  lock contention
#   3  missing prerequisites
#   4  cross-filesystem staging
#   5  manifest coverage violation
#   6  guard-list violation
#   7  retag detected without --force-retag
#   8  residual placeholder after substitution
#   9  network failure
#  10  user declined preview
# =============================================================================

set -euo pipefail

# -----------------------------------------------------------------------------
# Library sourcing
# -----------------------------------------------------------------------------
# Resolve our own directory so we can source the template-*.sh libraries
# from `.aod/scripts/bash/` relative to the repo root.
AOD_UPDATE_SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AOD_UPDATE_REPO_ROOT="$(dirname "$AOD_UPDATE_SCRIPT_DIR")"
AOD_UPDATE_LIB_DIR="$AOD_UPDATE_REPO_ROOT/.aod/scripts/bash"

# shellcheck source=/dev/null
. "$AOD_UPDATE_LIB_DIR/template-json.sh"
# shellcheck source=/dev/null
. "$AOD_UPDATE_LIB_DIR/template-validate.sh"
# shellcheck source=/dev/null
. "$AOD_UPDATE_LIB_DIR/template-manifest.sh"
# shellcheck source=/dev/null
. "$AOD_UPDATE_LIB_DIR/template-git.sh"
# shellcheck source=/dev/null
. "$AOD_UPDATE_LIB_DIR/template-substitute.sh"

# template-retired.sh (feature 225, D-2): sourced CONDITIONALLY so an older or
# partially-updated tree that lacks the library still updates. Sourcing must
# never abort update.sh, so every step below is errexit-safe.
#   UPDATE_RETIRED_DISABLED_REASON  ''  library loaded, API 1: removals available
#                                   'missing'       file absent or
#                                                   `aod_retired_parse` undefined
#                                   'api-mismatch'  AOD_RETIRED_API is not 1
# The four user-facing strings are recorded here for the renderers.
# They are shown ONLY when the fetched upstream carries `.aod/retired-paths.txt`
# (R2-4); aod_update_plan_removals decides that and appends the matching
# JSON string to UPDATE_RETIRED_WARNINGS. An old kit with no list prints nothing.
UPDATE_RETIRED_DISABLED_REASON=""
UPDATE_RETIRED_MSG_HUMAN_MISSING='Removals: disabled — .aod/scripts/bash/template-retired.sh is missing.'
UPDATE_RETIRED_MSG_JSON_MISSING='removals: disabled (library missing)'
UPDATE_RETIRED_MSG_HUMAN_API='Removals: disabled — .aod/scripts/bash/template-retired.sh API mismatch (expected 1).'
UPDATE_RETIRED_MSG_JSON_API='removals: disabled (library API mismatch)'
# The subshell probe matters: on bash 3.2 a syntax error inside a sourced file
# terminates the sourcing shell (bash 5 only returns non-zero), so a corrupt
# library is first loaded in a throwaway subshell and sourced for real only if
# that survives. A corrupt library then reads as `missing`.
if [ -f "$AOD_UPDATE_LIB_DIR/template-retired.sh" ] \
   && ( . "$AOD_UPDATE_LIB_DIR/template-retired.sh" ) >/dev/null 2>&1; then
    # shellcheck source=/dev/null
    . "$AOD_UPDATE_LIB_DIR/template-retired.sh"
fi
if ! declare -f aod_retired_parse >/dev/null 2>&1; then
    UPDATE_RETIRED_DISABLED_REASON="missing"
elif [ "${AOD_RETIRED_API:-}" != "1" ]; then
    UPDATE_RETIRED_DISABLED_REASON="api-mismatch"
fi

# -----------------------------------------------------------------------------
# USER_OWNED_GUARD — Hardcoded user-owned guard list (FR-007 / plan §C4)
# -----------------------------------------------------------------------------
# Patterns here are EXACT-PATH MATCHES anchored to the repo root. The glob
# vocabulary matches `aod_template_glob_match` from template-manifest.sh:
#   `**` matches any sequence of characters including `/`
#   `*`  matches any chars within a single segment (no `/`)
#
# Anchored-path semantics examples:
#   - `roadmap.md` matches ONLY `./roadmap.md` at the repo root.
#   - It does NOT match `docs/product/roadmap.md` (that would need
#     `docs/product/roadmap.md` or `**/roadmap.md` explicitly).
#   - `docs/product/**` matches `docs/product/a.md`, `docs/product/nested/b.md`,
#     but NOT `docs/product` (the dir itself — we only protect entries).
#
# Why this array lives in scripts/update.sh (not in a shared library):
#   - Tamper-resistance. A malicious or buggy manifest/library change cannot
#     remove protections by editing one shared location. The executable
#     entry point carries its own floor.
#   - The guard list is fixed behavior of the /aod.update CLI; it is not
#     data callers should be able to substitute.
#
# Precedence (see contracts/manifest-schema.md):
#   ignore > guard > user > scaffold > merge > personalized > owned
# Guard overrides every manifest write category — even if a manifest entry
# says `owned|docs/product/foo.md`, this array blocks the write.
#
# To add or remove patterns, update:
#   1. This array.
#   2. tests/unit/guard-list.bats.
#   3. specs/129-downstream-template-update/plan.md §C4.
# -----------------------------------------------------------------------------
readonly USER_OWNED_GUARD=(
  'docs/product/**'
  'docs/architecture/**'
  'brands/**'
  '.aod/memory/**'
  'specs/**'
  'roadmap.md'
  'okrs.md'
  'CHANGELOG.md'
)

# -----------------------------------------------------------------------------
# RETIRED_INTERNAL_DENY — paths a retired-paths.txt entry may never remove
# (feature 225, D-8 Rev 1). Same glob vocabulary and anchoring as USER_OWNED_GUARD.
# Held here, not in a library, for the same tamper-resistance reason: the
# executable carries its own floor. Matching is done on the ASCII-folded path
# (aod_retired_is_guarded), and any path segment folding to `.git` is also
# refused. Covers update state (.git, update-tmp, version pin, lock,
# personalization) and the updater itself (self-preservation).
# -----------------------------------------------------------------------------
readonly RETIRED_INTERNAL_DENY=(
  '.git/**'
  '.aod/update-tmp/**'
  '.aod/aod-kit-version'
  '.aod/update.lock'
  '.aod/personalization.env'
  'scripts/update.sh'
  '.aod/scripts/bash/template-*.sh'
  '.aod/template-manifest.txt'
  '.aod/retired-paths.txt'
  '.claude/commands/aod.update.md'
)

# -----------------------------------------------------------------------------
# aod_template_update_validate_guards
# -----------------------------------------------------------------------------
# Iterate a list of (path, operation) tuples and assert each path passes
# `aod_template_assert_guard` against USER_OWNED_GUARD. Exit code 6 with a
# list of offenders if any match.
#
# Input: newline-delimited `<path>|<operation>` tuples on stdin. Lines where
# `<operation>` is `skip` or `ignore` are not checked (no write planned).
#
# Exit codes:
#   0 — no violations
#   6 — one or more guard violations (details printed to stderr)
# -----------------------------------------------------------------------------
aod_template_update_validate_guards() {
    local violations=0
    local line path op

    while IFS= read -r line || [ -n "$line" ]; do
        if [ -z "$line" ]; then
            continue
        fi
        case "$line" in
            *'|'*) : ;;
            *)
                echo "[aod] ERROR: validate_guards: malformed tuple '$line' (expected <path>|<op>)" >&2
                violations=$((violations + 1))
                continue
                ;;
        esac
        path="${line%%|*}"
        op="${line#*|}"
        case "$op" in
            skip|ignore)
                # Non-writing operations — guard doesn't apply.
                continue
                ;;
        esac
        if ! aod_template_assert_guard "$path" USER_OWNED_GUARD; then
            violations=$((violations + 1))
        fi
    done

    if [ "$violations" -gt 0 ]; then
        echo "[aod] ERROR: validate_guards: $violations guard violation(s) detected; refusing to apply update" >&2
        exit 6
    fi
    return 0
}

# -----------------------------------------------------------------------------
# aod_template_update_validate_no_symlinks
# -----------------------------------------------------------------------------
# Iterate a list of file paths (one per line on stdin) and assert each is not
# a symlink via `aod_template_assert_no_symlink`. Exit code 1 with a list of
# offenders if any are symlinks (per cli-contract.md step 16).
#
# Exit codes:
#   0 — no symlinks
#   1 — one or more symlinks detected
# -----------------------------------------------------------------------------
aod_template_update_validate_no_symlinks() {
    local violations=0
    local file

    while IFS= read -r file || [ -n "$file" ]; do
        if [ -z "$file" ]; then
            continue
        fi
        if ! aod_template_assert_no_symlink "$file"; then
            violations=$((violations + 1))
        fi
    done

    if [ "$violations" -gt 0 ]; then
        echo "[aod] ERROR: validate_no_symlinks: $violations symlink(s) detected; refusing to apply update" >&2
        exit 1
    fi
    return 0
}

# -----------------------------------------------------------------------------
# aod_template_update_stage_substitute
# -----------------------------------------------------------------------------
# Iterate a list of already-staged personalized files (one absolute path per
# line on stdin) and run, for each file, the substitution + residual-scan
# pair from template-substitute.sh.
#
# Exit codes:
#   0  — all files substituted + clean
#   1  — IO or argument failure
#   3  — personalization.env missing
#   8  — load validation failure OR residual placeholder detected
# -----------------------------------------------------------------------------
aod_template_update_stage_substitute() {
    local env_path="${AOD_PERSONALIZATION_ENV_PATH:-.aod/personalization.env}"

    if [ -z "${AOD_PERSONALIZATION_PROJECT_NAME:-}" ]; then
        if ! aod_template_load_personalization_env "$env_path"; then
            local rc=$?
            echo "[aod] ERROR: stage_substitute: failed to load personalization env ($env_path) — rc=$rc" >&2
            return "$rc"
        fi
    fi

    local file rc
    while IFS= read -r file || [ -n "$file" ]; do
        if [ -z "$file" ]; then
            continue
        fi
        if [ ! -f "$file" ]; then
            echo "[aod] ERROR: stage_substitute: staged file missing or not regular: $file" >&2
            return 1
        fi

        aod_template_substitute_placeholders "$file" "$file"
        rc=$?
        if [ "$rc" -ne 0 ]; then
            echo "[aod] ERROR: stage_substitute: substitution failed for $file (rc=$rc)" >&2
            return "$rc"
        fi

        aod_template_assert_no_residual "$file"
        rc=$?
        if [ "$rc" -ne 0 ]; then
            return "$rc"
        fi
    done

    return 0
}

# =============================================================================
# Pipeline state (populated by each phase)
# =============================================================================

# Flags (populated by argparse)
UPDATE_DRY_RUN=0
UPDATE_YES=0
UPDATE_JSON=0
UPDATE_EDGE=0
UPDATE_FORCE_RETAG=0
UPDATE_UPSTREAM_URL_OVERRIDE=""
UPDATE_APPLY_EXPLICIT=0
UPDATE_MODE=""            # "dry-run" | "apply" after precedence resolution

# Preflight state
UPDATE_ADOPTER_ROOT=""    # absolute path to adopter project root
UPDATE_STAGING_ROOT=""    # parent dir for staging UUID subdirs (typically .aod/update-tmp)
UPDATE_UUID=""            # 16-char hex nonce for this run's staging subdir
UPDATE_RUN_DIR=""         # $UPDATE_STAGING_ROOT/$UPDATE_UUID
UPDATE_STAGED_DIR=""      # $UPDATE_RUN_DIR/staged
UPDATE_UPSTREAM_DIR=""    # $UPDATE_RUN_DIR/upstream
UPDATE_LOCK_PATH=""       # .aod/update.lock
UPDATE_LOCK_NONCE=""      # 16-char hex — this run's lock nonce
UPDATE_LOCK_ACQUIRED=0    # 1 once our process owns the lock

# Fetch/plan state
UPDATE_NEW_SHA=""
UPDATE_NEW_TAG=""
UPDATE_NEW_MANIFEST_SHA=""
UPDATE_MANIFEST_DRIFT=0
# Each entry is TAB-delimited: path<TAB>category<TAB>winning_entry<TAB>change_type<TAB>action
# TAB is used (not `|`) because `winning_entry` itself contains `|` internally
# (format: `<category>|<glob-pattern>`). Using TAB keeps the 5-field shape
# unambiguous under bash 3.2 `${var%%...}` / `${var#...}` parsing.
UPDATE_OPERATIONS=()
UPDATE_START_TS=""

# Feature 225 (retired-path removals). UPDATE_REMOVALS holds TAB-separated
# records (data-model Entity 2), filled by aod_update_plan_removals and
# mutated by index in the main shell. UPDATE_RETIRED_WARNINGS holds the JSON
# `warnings[]` strings for disabled/skipped removals. Both start empty; the
# disabled-reason variable and message strings are set at library-sourcing time.
UPDATE_REMOVALS=()
UPDATE_RETIRED_WARNINGS=()
# N when the fetched list's header says a newer format (D-12): removals were
# skipped for this run. Empty otherwise. Set by aod_update_plan_removals; the
# preview renderer uses it for the "Removals: skipped" line.
UPDATE_RETIRED_SKIPPED_FORMAT=""
# Feature 225: the envelope carries `removals[]`, a minor schema bump.
# A plain shell variable, deliberately NOT exported (D-4), so it does not leak
# into child processes such as the models hook. template-json.sh defaults to 1.0.
AOD_TEMPLATE_JSON_SCHEMA_VERSION=1.1

# Model settings state (feature 208, plan D-B). Filled by
# aod_update_personalize_upstream; read by the preview and JSON renderers.
# UPDATE_MODELS_EVENTS is newline-separated C3 machine lines
# (`[models] <kind> <fields>`, plus the hook's own `[models] info <what>` lines),
# deduplicated in first-seen order. Initialized here so `set -u` holds when the
# hook is skipped (no installed C3).
UPDATE_MODELS_EVENTS=""
UPDATE_MODELS_SO_DISABLED=0   # 1 → no file is "settings-only" (update-preview §Hook rules 8)
UPDATE_MODELS_BUILT=0         # 1 once _aod_update_models_build has run
UPDATE_MODELS_SO_PATHS=""     # newline-separated settings-only agent paths
UPDATE_MODELS_SO_COUNT=0
UPDATE_MODELS_ROUTED=""       # events that survive routing + one-row-per-key, in table order
UPDATE_MODELS_CUSTOM=0        # N for " (N custom settings)"
UPDATE_MODELS_TRIGGERS=0      # 1 when a section-triggering row exists
UPDATE_MODELS_D2_PENDING=0    # 1 → print footer D2 after a successful apply
# Field separator used in UPDATE_OPERATIONS entries. Kept as a variable so the
# parser helpers can reference it consistently.
UPDATE_OP_SEP=$'\t'

# =============================================================================
# Helpers
# =============================================================================

# Parse one UPDATE_OPERATIONS tuple into positional outputs. Callers use
# `IFS=$'\t' read -r path cat winning change action <<< "$op"` inline; this
# helper is here for documentation purposes only.
#
# Tuple format: path<TAB>category<TAB>winning_entry<TAB>change_type<TAB>action
#
# winning_entry itself may contain `|` (format is `<cat>|<pattern>`).

# Portable sha256. BSD has `shasum -a 256`, GNU has `sha256sum`. Both emit
# `<hex>  <file>` — extract the hex prefix.
_aod_update_sha256() {
    local path="$1"
    if command -v sha256sum >/dev/null 2>&1; then
        sha256sum "$path" | awk '{print $1}'
    else
        shasum -a 256 "$path" | awk '{print $1}'
    fi
}

# Portable 16-char hex nonce from /dev/urandom.
_aod_update_random_hex() {
    od -An -N8 -tx1 /dev/urandom 2>/dev/null | tr -d ' \n'
}

# ISO 8601 UTC timestamp.
_aod_update_iso_utc() {
    date -u +%Y-%m-%dT%H:%M:%SZ
}

# Portable mtime in epoch seconds. BSD `stat -f %m`, GNU `stat -c %Y`. We pick
# by `uname` (not trial-and-error) because GNU `stat -f` means `--file-system`
# and would silently print a mount point instead of erroring. Echoes 0 on
# failure so callers can do arithmetic unconditionally.
_aod_update_mtime_epoch() {
    local path="$1"
    local uname_s
    uname_s="$(uname -s 2>/dev/null || echo '')"
    case "$uname_s" in
        Darwin|FreeBSD|NetBSD|OpenBSD|DragonFly)
            stat -f %m "$path" 2>/dev/null || echo 0 ;;
        *)
            stat -c %Y "$path" 2>/dev/null || echo 0 ;;
    esac
}

# Liveness probe for a PID. Returns 0 (alive) only for a numeric PID that
# `kill -0` can signal; empty / non-numeric / dead → returns 1.
_aod_update_pid_alive() {
    local pid="$1"
    case "$pid" in
        ''|*[!0-9]*) return 1 ;;
    esac
    kill -0 "$pid" 2>/dev/null
}

# -----------------------------------------------------------------------------
# Quarantine retention helpers (D-13, D-16, F-01; shared by cleanup and GC).
# -----------------------------------------------------------------------------
# _aod_update_dirs_nonempty <dir>...: 0 when any <dir> holds at least one entry,
# counting symlinks, FIFOs and empty directories (R3-2). The `[ -n "$(...)" ]`
# form uses only the captured text, so the SIGPIPE status `find` can get from
# `head -n 1` under `pipefail` never becomes a false "empty" (A14).
_aod_update_dirs_nonempty() {
    [ -n "$(find "$@" -mindepth 1 -print 2>/dev/null | head -n 1)" ]
}

# _aod_update_has_files <dir>: 0 when <dir> holds a non-directory (file, symlink,
# FIFO). The restore hint keys on this, not on bare directories, so a clean run
# never prints a hint; retention (run dir kept, GC) still counts every entry.
_aod_update_has_files() {
    [ -n "$(find "$@" -mindepth 1 ! -type d -print 2>/dev/null | head -n 1)" ]
}

# _aod_update_hint <text>: one line to fd 9, the terminal's stderr (N-4). Never
# fails, also when fd 9 is closed or the reader is gone.
_aod_update_hint() {
    printf '%s\n' "$*" 2>/dev/null >&9 || true
}

# _aod_update_printable <text>: <text> with every byte outside printable ASCII
# replaced by `?`, for messages that echo adopter-controlled paths.
_aod_update_printable() {
    printf '%s' "$1" | LC_ALL=C tr -c ' -~' '?'
}

# _aod_update_shq <text>: single-quote <text> for a copy-pasteable shell command.
_aod_update_shq() {
    local s="${1-}"
    case "$s" in
        *"'"*) printf "'%s'" "$(printf '%s' "$s" | sed "s/'/'\\\\''/g")" ;;
        *)     printf "'%s'" "$s" ;;
    esac
}

# _aod_update_list_entries <dir>: relative paths of what <dir> holds, one per
# line. Non-directories first choice; when only empty directories are present
# they are listed instead, so a non-empty <dir> never lists nothing.
_aod_update_list_entries() {
    local base="$1" out="" p
    out="$(find "$base" -mindepth 1 ! -type d -print 2>/dev/null | LC_ALL=C sort || true)"
    [ -n "$out" ] || out="$(find "$base" -mindepth 1 -print 2>/dev/null | LC_ALL=C sort || true)"
    [ -n "$out" ] || return 0
    printf '%s\n' "$out" | while IFS= read -r p; do
        printf '%s\n' "${p#"$base"/}"
    done
}

# _aod_update_pending_hint <run-dir>: the no-clobber restore hint for pending/,
# printed once per run dir with the affected paths listed beneath it (R3T-1).
_aod_update_pending_hint() {
    local rd="$1" root="${UPDATE_ADOPTER_ROOT:-.}" p
    _aod_update_hint "[aod] Files moved aside before they could be checked are in $rd/pending. Put them back with: cp -Rpn $(_aod_update_shq "$rd/pending/.") $(_aod_update_shq "$root/")"
    while IFS= read -r p; do
        [ -n "$p" ] || continue
        _aod_update_hint "[aod]   $p was moved aside before it could be checked"
    done <<EOF_PENDING
$(_aod_update_list_entries "$rd/pending")
EOF_PENDING
}

# -----------------------------------------------------------------------------
# aod_update_gc_staging — startup garbage collection of orphaned run dirs.
# -----------------------------------------------------------------------------
# THE backstop for staging-dir leaks. The EXIT trap (aod_update_cleanup_on_exit)
# only reaps on success (exit 0) or decline (exit 10); failure exits and trapped
# signals (exit 128+n, D-13) intentionally preserve the run dir for forensics,
# and untrappable signals (SIGKILL) skip the trap entirely. Nothing else ever reaps those, so without
# this sweep .aod/update-tmp/ grows without bound. SIGKILL cannot be trapped,
# which is exactly why a startup sweep — not just a broader trap — is mandatory.
#
# Called from the dispatcher (aod_update_main) AFTER lock acquisition, and after
# preflight has created this run's dir; UPDATE_UUID excludes that dir, so it is
# never a candidate. Idempotent.
#
# Each run dir carries a `run-meta` file (pid + started_at epoch) written at
# creation. For a candidate dir D (immediate child of $UPDATE_STAGING_ROOT,
# excluding this run's $UPDATE_UUID):
#
#   age(D)  = now - started_at (from run-meta), or now - mtime(D) when run-meta
#             is absent/unreadable (legacy dirs from before this fix).
#   live(D) = run-meta pid is alive (kill -0). Absent meta => not live.
#
# D is REAPED iff:  age(D) >= GRACE  AND  ( age(D) > TTL  OR
#                   ( not live(D) AND D is not the most-recent dead dir ) )
#
#   - age < GRACE       => never touched (a concurrent run may be mid-creation,
#                          before it has written run-meta).
#   - live              => never touched within TTL (a concurrent run owns it;
#                          note dry-run takes no lock, so live dirs are real).
#   - most-recent dead  => kept as the single forensics slot, within TTL.
#   - age > TTL         => always reaped (expired; also bounds PID-reuse risk).
#
# Retention (D-16, F-01, FR-018), checked before the rules above: a dir whose
# kept/ or pending/ holds any entry (symlinks, FIFOs, empty dirs included) is
# NEVER reaped, at any age, and never taken as the forensics keeper; pass 1 prints
# a reminder note once per such dir. A dir whose removed/ holds a file survives
# its whole TTL even when superseded by a newer failed run.
#
# Net: at most one recent orphan survives for debugging; everything older is
# swept; disk stays bounded across N runs.
#
# Tunables (env-overridable, mainly for tests):
#   AOD_UPDATE_GC_TTL_SECS    forensic TTL grace window (default 604800 = 7d)
#   AOD_UPDATE_GC_GRACE_SECS  min age before a dir is eligible (default 120s)
# -----------------------------------------------------------------------------
aod_update_gc_staging() {
    local root="$UPDATE_STAGING_ROOT"
    [ -n "$root" ] && [ -d "$root" ] || return 0

    local ttl="${AOD_UPDATE_GC_TTL_SECS:-604800}"
    local grace="${AOD_UPDATE_GC_GRACE_SECS:-120}"
    local now
    now="$(date -u +%s 2>/dev/null || echo 0)"
    [ "$now" -gt 0 ] || return 0   # no usable clock → no safe sweep

    local d base started pid age

    # Pass 1: find the most-recent DEAD-and-eligible dir (the forensics keeper).
    local keeper="" keeper_started=-1
    for d in "$root"/*/; do
        [ -d "$d" ] || continue
        base="${d%/}"; base="${base##*/}"
        if [ -n "$UPDATE_UUID" ] && [ "$base" = "$UPDATE_UUID" ]; then continue; fi

        started=""; pid=""
        if [ -f "$d/run-meta" ]; then
            # `|| true`: under `set -o pipefail` a grep no-match makes the
            # pipeline exit 1, which in a `var=$(...)` assignment trips `set -e`
            # and SILENTLY kills the whole script. A concurrent sibling writing
            # its run-meta (or a legacy/corrupt one) can lack a line, so guard
            # every read. Without this the GC aborts update.sh under concurrency.
            started="$(grep -m1 '^started_at=' "$d/run-meta" 2>/dev/null | cut -d= -f2 || true)"
            pid="$(grep -m1 '^pid=' "$d/run-meta" 2>/dev/null | cut -d= -f2 || true)"
        fi
        # A dir holding kept/ or pending/ bytes is never the forensics keeper
        # (N-5, F-01): a permanent one would take the slot and get the most
        # recent real failure reaped inside TTL. Remind once per such dir (R2-I2).
        if _aod_update_dirs_nonempty "$d/kept" "$d/pending"; then
            if ! _aod_update_pid_alive "$pid"; then
                _aod_update_hint "[aod] note: kept or unverified files from an earlier update are in ${d%/} (see DOWNSTREAM_UPDATE.md#removals)"
                if _aod_update_dirs_nonempty "$d/kept"; then
                    _aod_update_hint "[aod]   your changed copies are in ${d%/}/kept; they were never restored over your files"
                fi
                if _aod_update_has_files "$d/pending"; then
                    _aod_update_pending_hint "${d%/}"
                fi
            fi
            continue
        fi
        case "$started" in ''|*[!0-9]*) started="$(_aod_update_mtime_epoch "$d")" ;; esac
        [ "$started" -gt 0 ] || continue          # age unknowable → don't judge
        age=$((now - started))

        [ "$age" -ge "$grace" ] || continue        # too young — skip
        if _aod_update_pid_alive "$pid"; then continue; fi   # live — not a keeper
        [ "$age" -le "$ttl" ] || continue          # expired — not a keeper
        if [ "$started" -gt "$keeper_started" ]; then
            keeper_started="$started"; keeper="$base"
        fi
    done

    # Pass 2: reap.
    for d in "$root"/*/; do
        [ -d "$d" ] || continue
        base="${d%/}"; base="${base##*/}"
        if [ -n "$UPDATE_UUID" ] && [ "$base" = "$UPDATE_UUID" ]; then continue; fi

        started=""; pid=""
        if [ -f "$d/run-meta" ]; then
            # `|| true`: under `set -o pipefail` a grep no-match makes the
            # pipeline exit 1, which in a `var=$(...)` assignment trips `set -e`
            # and SILENTLY kills the whole script. A concurrent sibling writing
            # its run-meta (or a legacy/corrupt one) can lack a line, so guard
            # every read. Without this the GC aborts update.sh under concurrency.
            started="$(grep -m1 '^started_at=' "$d/run-meta" 2>/dev/null | cut -d= -f2 || true)"
            pid="$(grep -m1 '^pid=' "$d/run-meta" 2>/dev/null | cut -d= -f2 || true)"
        fi
        # kept/ and pending/ hold the adopter's bytes or unverified ones: never
        # reaped, at any age (D-16, F-01).
        if _aod_update_dirs_nonempty "$d/kept" "$d/pending"; then continue; fi
        case "$started" in ''|*[!0-9]*) started="$(_aod_update_mtime_epoch "$d")" ;; esac
        [ "$started" -gt 0 ] || continue           # age unknowable → never touch
        age=$((now - started))

        [ "$age" -ge "$grace" ] || continue        # too young — never touch
        if [ "$age" -gt "$ttl" ]; then
            rm -rf "$d" 2>/dev/null || true        # expired — always reap
            continue
        fi
        # A quarantine holding removed files is kept for the whole TTL (FR-018),
        # so a later failed run cannot supersede an earlier one's restore point.
        if _aod_update_has_files "$d/removed"; then continue; fi
        if _aod_update_pid_alive "$pid"; then continue; fi   # live — keep
        [ "$base" = "$keeper" ] && continue        # forensics slot — keep
        rm -rf "$d" 2>/dev/null || true            # dead + superseded — reap
    done

    return 0
}

# -----------------------------------------------------------------------------
# aod_update_print_usage
# -----------------------------------------------------------------------------
aod_update_print_usage() {
    cat <<'EOF'
Usage: scripts/update.sh [flags]

Apply upstream template updates to this adopter project.
Direction: upstream → downstream.

Flags:
  --dry-run, -n          Fetch + preview only. No writes outside staging dir.
                         Wins over --apply.
  --yes, -y              Skip the confirmation prompt (still applies).
  --json                 Emit structured JSON (schema_version 1.1). No colors.
  --edge                 Fetch upstream main HEAD instead of latest tag.
  --force-retag          Proceed even if the upstream tag SHA changed (supply-
                         chain tripwire override; logs a warning).
  --upstream-url=<url>   Override the recorded upstream URL. Must be https://
                         unless --force-retag is also passed.
  --apply                Explicit apply flag. Default in interactive TTY when
                         CI is unset. Dry-run wins if both are passed.
  --help, -h             Print this help and exit.

Exit codes:
   0  success (or dry-run completed)
   1  generic failure
   2  lock contention (another /aod.update is running)
   3  missing prerequisites (.aod/aod-kit-version absent or malformed)
   4  cross-filesystem staging (atomicity violation pre-flight)
   5  manifest coverage violation (upstream has uncategorized files)
   6  guard-list violation (manifest tried to write user-owned path)
   7  retag detected without --force-retag
   8  residual placeholder after substitution
   9  network failure during upstream fetch
  10  user declined preview

Examples:
  scripts/update.sh --dry-run     # preview, do not write
  scripts/update.sh --yes         # apply without confirmation prompt
  make update ARGS=--dry-run      # same, via Make target
  /aod.update --dry-run           # same, via slash command

See docs/guides/DOWNSTREAM_UPDATE.md for the full adopter walkthrough.
EOF
}

# -----------------------------------------------------------------------------
# aod_update_parse_flags "$@"
# -----------------------------------------------------------------------------
# Parse CLI flags into UPDATE_* variables. Invalid flags exit 1 with usage.
# -----------------------------------------------------------------------------
aod_update_parse_flags() {
    while [ $# -gt 0 ]; do
        case "$1" in
            --dry-run|-n)
                UPDATE_DRY_RUN=1
                shift
                ;;
            --yes|-y)
                UPDATE_YES=1
                shift
                ;;
            --json)
                UPDATE_JSON=1
                shift
                ;;
            --edge)
                UPDATE_EDGE=1
                shift
                ;;
            --force-retag)
                UPDATE_FORCE_RETAG=1
                shift
                ;;
            --apply)
                UPDATE_APPLY_EXPLICIT=1
                shift
                ;;
            --upstream-url=*)
                UPDATE_UPSTREAM_URL_OVERRIDE="${1#--upstream-url=}"
                shift
                ;;
            --upstream-url)
                echo "[aod] ERROR: --upstream-url requires a value (use --upstream-url=<url>)" >&2
                aod_update_print_usage >&2
                exit 1
                ;;
            --help|-h)
                aod_update_print_usage
                exit 0
                ;;
            --)
                shift
                break
                ;;
            -*)
                echo "[aod] ERROR: unknown flag: $1" >&2
                aod_update_print_usage >&2
                exit 1
                ;;
            *)
                echo "[aod] ERROR: unexpected positional argument: $1" >&2
                aod_update_print_usage >&2
                exit 1
                ;;
        esac
    done

    # Resolve UPDATE_MODE per cli-contract.md §Flag precedence:
    #   1. --dry-run always wins over --apply.
    #   2. --yes is orthogonal.
    #   3. CI env set + neither --apply nor --dry-run → dry-run.
    #   4. stdin not a TTY + neither --yes nor --dry-run → dry-run (fail-safe).
    if [ "$UPDATE_DRY_RUN" = "1" ]; then
        UPDATE_MODE="dry-run"
    elif [ "$UPDATE_APPLY_EXPLICIT" = "1" ]; then
        UPDATE_MODE="apply"
    elif [ -n "${CI:-}" ]; then
        UPDATE_MODE="dry-run"
    elif [ ! -t 0 ] && [ "$UPDATE_YES" != "1" ]; then
        UPDATE_MODE="dry-run"
    else
        UPDATE_MODE="apply"
    fi
}

# =============================================================================
# Preflight phase
# =============================================================================

# -----------------------------------------------------------------------------
# aod_update_preflight
# -----------------------------------------------------------------------------
# Per cli-contract.md steps 3-5:
#   3. Verify `.aod/aod-kit-version` exists and parses cleanly.
#   4. Verify same-FS staging via device number comparison.
#   5. Create UUID staging subdir.
# -----------------------------------------------------------------------------
aod_update_preflight() {
    UPDATE_ADOPTER_ROOT="$(pwd)"

    # Step 3: read + validate version file.
    local version_file="$UPDATE_ADOPTER_ROOT/.aod/aod-kit-version"
    if [ ! -f "$version_file" ]; then
        echo "[aod] ERROR: .aod/aod-kit-version not found — adopter project not bootstrapped." >&2
        echo "[aod] Run scripts/init.sh to bootstrap, or see docs/guides/DOWNSTREAM_UPDATE.md." >&2
        exit 3
    fi

    # aod_template_read_version_file exits 3 on malformed; propagate.
    if ! aod_template_read_version_file "$version_file"; then
        # function already emitted diagnostic
        exit 3
    fi

    # Step 4: same-filesystem check for staging.
    # Respect AOD_UPDATE_TMP_DIR env override (tests + advanced users).
    local staging_root="${AOD_UPDATE_TMP_DIR:-$UPDATE_ADOPTER_ROOT/.aod/update-tmp}"
    if [ ! -d "$staging_root" ]; then
        if ! mkdir -p "$staging_root" 2>/dev/null; then
            echo "[aod] ERROR: could not create staging dir: $staging_root" >&2
            exit 1
        fi
    fi

    local root_dev staging_dev
    root_dev="$(aod_template_fs_device "$UPDATE_ADOPTER_ROOT" 2>/dev/null || echo '')"
    staging_dev="$(aod_template_fs_device "$staging_root" 2>/dev/null || echo '')"
    if [ -z "$root_dev" ] || [ -z "$staging_dev" ]; then
        echo "[aod] ERROR: could not determine filesystem device for preflight same-fs check" >&2
        echo "[aod] (project root: $UPDATE_ADOPTER_ROOT; staging: $staging_root)" >&2
        exit 4
    fi
    if [ "$root_dev" != "$staging_dev" ]; then
        echo "[aod] ERROR: cross-filesystem staging is not atomic — refusing to run." >&2
        echo "[aod] project root device: $root_dev" >&2
        echo "[aod] staging dir device:  $staging_dev (path: $staging_root)" >&2
        echo "[aod] Set AOD_UPDATE_TMP_DIR to a path on the same filesystem as the project root," >&2
        echo "[aod] or unset it to use the default .aod/update-tmp/." >&2
        exit 4
    fi

    UPDATE_STAGING_ROOT="$staging_root"

    # NOTE: the startup GC sweep (aod_update_gc_staging) runs in the dispatcher
    # AFTER lock acquisition — not here. Doing it pre-lock added variable latency
    # to every racing invocation's path to the lock, which let a fast winner
    # finish and release before the losers contended (spurious extra "winners",
    # SC-007). Sweeping under the lock keeps contention tight and makes the reap
    # exclusive (no two invocations rm-racing the same orphan).

    # Step 5: create per-run UUID subdir.
    UPDATE_UUID="$(_aod_update_random_hex)"
    if [ -z "$UPDATE_UUID" ]; then
        echo "[aod] ERROR: failed to generate UUID from /dev/urandom" >&2
        exit 1
    fi
    UPDATE_RUN_DIR="$UPDATE_STAGING_ROOT/$UPDATE_UUID"
    UPDATE_STAGED_DIR="$UPDATE_RUN_DIR/staged"
    UPDATE_UPSTREAM_DIR="$UPDATE_RUN_DIR/upstream"
    if ! mkdir -p "$UPDATE_STAGED_DIR" 2>/dev/null; then
        echo "[aod] ERROR: could not create run dir: $UPDATE_RUN_DIR" >&2
        exit 1
    fi
    # pending/ and kept/ may come to hold adopter-edited bytes (L-7): owner only.
    # Everything else is created below the run dir. Best-effort and errexit-safe.
    chmod 700 "$UPDATE_RUN_DIR" 2>/dev/null || true

    # Record run ownership for the startup GC sweep (aod_update_gc_staging): a
    # future run reaps this dir only once our PID is dead (or it ages past TTL).
    # Best-effort — a missing run-meta just makes the sweep fall back to mtime.
    {
        printf 'pid=%s\n' "$$"
        printf 'started_at=%s\n' "$(date -u +%s)"
    } > "$UPDATE_RUN_DIR/run-meta" 2>/dev/null || true

    # Export for downstream helpers (tests / subcommands).
    export AOD_STAGING_DIR="$UPDATE_STAGED_DIR"

    UPDATE_START_TS="$(_aod_update_iso_utc)"
}

# =============================================================================
# Lock phase (data-model.md §Entity 5)
# =============================================================================

# -----------------------------------------------------------------------------
# aod_update_acquire_lock
# -----------------------------------------------------------------------------
# Acquire `.aod/update.lock`. Uses flock fast-path where available; otherwise
# PID+nonce+timestamp atomic-create via `set -o noclobber` (macOS primary path).
#
# On contention: examine holder. If the holder PID is alive → exit 2 (regardless
# of age — a live PID means something is running). If the holder PID is dead →
# force-acquire with nonce re-verify; retry up to 3x. A dead-PID lock is always
# reclaimable because `kill -0` failing means there is no holder to protect; PID
# reuse can only surface as a live PID (handled above), never a dead one.
#
# Sets UPDATE_LOCK_ACQUIRED=1 on success. Registers EXIT trap for release.
# Exit 2 on contention.
# -----------------------------------------------------------------------------
aod_update_acquire_lock() {
    UPDATE_LOCK_PATH="$UPDATE_ADOPTER_ROOT/.aod/update.lock"
    UPDATE_LOCK_NONCE="$(_aod_update_random_hex)"
    local pid=$$
    local ts
    ts="$(date -u +%s)"
    local iso_ts
    iso_ts="$(_aod_update_iso_utc)"
    local cmdline="scripts/update.sh"

    # Ensure parent dir exists.
    if ! mkdir -p "$(dirname "$UPDATE_LOCK_PATH")" 2>/dev/null; then
        echo "[aod] ERROR: could not create lock parent dir" >&2
        exit 1
    fi

    local attempt=0
    local max_attempts=3
    while [ $attempt -lt $max_attempts ]; do
        attempt=$((attempt + 1))

        # Try atomic create via noclobber (`set -o noclobber` + `>`). O_EXCL
        # under the hood — fails if target exists.
        if (
            set -o noclobber
            printf 'pid=%s\nnonce=%s\nstarted_at=%s\ncmdline=%s\n' \
                "$pid" "$UPDATE_LOCK_NONCE" "$iso_ts" "$cmdline" \
                > "$UPDATE_LOCK_PATH"
        ) 2>/dev/null; then
            UPDATE_LOCK_ACQUIRED=1
            return 0
        fi

        # Lock exists — inspect holder.
        if [ ! -f "$UPDATE_LOCK_PATH" ]; then
            # Racing with another creator that removed it between the create
            # failure and our read. Retry.
            continue
        fi

        local holder_pid="" holder_nonce="" holder_started=""
        # Parse the lock file safely (no sourcing — we don't trust contents).
        # `|| true` on every read: under `set -o pipefail` a grep no-match makes
        # the pipeline exit non-zero, and in a `var=$(...)` assignment that trips
        # `set -e` and silently kills update.sh. A loser can read the lock in the
        # O_EXCL-create → printf-body window and see missing lines, so guard each.
        holder_pid="$(grep -m1 '^pid=' "$UPDATE_LOCK_PATH" 2>/dev/null | cut -d= -f2 || true)"
        holder_nonce="$(grep -m1 '^nonce=' "$UPDATE_LOCK_PATH" 2>/dev/null | cut -d= -f2 || true)"
        holder_started="$(grep -m1 '^started_at=' "$UPDATE_LOCK_PATH" 2>/dev/null | cut -d= -f2 || true)"

        # Liveness probe (bash 3.2: `kill -0` + `2>/dev/null`). We distinguish
        # THREE states, not two: a numeric PID that is alive, a numeric PID that
        # is dead, and an *unreadable* holder (empty / non-numeric). The third
        # state matters because the lock body is written by `printf` AFTER the
        # O_EXCL create, so a loser can read the file in the create→write window
        # and see an empty `pid=`. That is NOT an ownerless lock — treating it as
        # dead and force-acquiring would clobber the live winner mid-write.
        local alive=0
        local pid_readable=0
        case "$holder_pid" in
            ''|*[!0-9]*)
                pid_readable=0
                ;;
            *)
                pid_readable=1
                if kill -0 "$holder_pid" 2>/dev/null; then
                    alive=1
                fi
                ;;
        esac

        # Staleness — compute age in seconds from ISO timestamp. We parse the
        # ISO by stripping non-numeric and converting via `date -j` (BSD) or
        # `date -d` (GNU). Fallback: treat as fresh if parse fails.
        local holder_epoch=0
        if [ -n "$holder_started" ]; then
            # BSD: date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$ts" +%s
            # GNU: date -u -d "$ts" +%s
            holder_epoch="$(date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$holder_started" +%s 2>/dev/null || \
                            date -u -d "$holder_started" +%s 2>/dev/null || echo 0)"
        fi
        local age=0
        if [ -n "$holder_epoch" ] && [ "$holder_epoch" -gt 0 ]; then
            age=$((ts - holder_epoch))
        fi

        if [ "$alive" = "1" ] && [ "$age" -lt 3600 ]; then
            # Live holder within 1h window — contention.
            echo "[aod] ERROR: update.lock held by PID $holder_pid (nonce $holder_nonce, started $holder_started)" >&2
            echo "[aod] Another /aod.update invocation is running in this adopter project." >&2
            exit 2
        fi

        if [ "$alive" = "1" ] && [ "$age" -ge 3600 ]; then
            # Live but stale — documented ambiguous case. Per data-model.md we
            # refuse to force-acquire on a live PID regardless of age (PID
            # still alive means something is running). Exit 2.
            echo "[aod] ERROR: update.lock held by live PID $holder_pid but started >1h ago ($holder_started)" >&2
            echo "[aod] Refusing to force-acquire a live-held lock. Inspect the holder and kill it if stuck." >&2
            exit 2
        fi

        if [ "$pid_readable" = "0" ]; then
            # Holder PID empty / non-numeric: the lock file EXISTS (someone won
            # the O_EXCL create) but its body (the `pid=` line) is not readable —
            # almost always because we caught the winner in the create→printf
            # window, occasionally a corrupt lock. Either way the lock is taken,
            # so this is contention: exit 2.
            #
            # We deliberately do NOT force-acquire (nor retry-with-sleep) here.
            # Force-acquiring would clobber a live winner mid-write — the
            # regression the concurrent-10 stress test caught. Sleeping to "let
            # the writer finish" is also wrong: it widens the window enough for a
            # fast winner to finish AND release, letting this loser acquire too
            # (two winners). A genuine SIGKILL orphan is different — it leaves a
            # COMPLETE lock with a valid-but-dead PID, handled by the reclaim
            # path below — so exiting 2 here costs that recovery nothing.
            echo "[aod] ERROR: update.lock is held but its holder PID is unreadable (another run is acquiring it, or the lock is corrupt)." >&2
            echo "[aod] Re-run; if this persists, inspect and remove .aod/update.lock manually." >&2
            exit 2
        fi

        # Dead PID (valid numeric, any age). Reclaim it — a `kill -0` failure means there is
        # genuinely no holder, so there is nothing to protect. (PID *reuse*
        # surfaces as a LIVE pid above and exits 2; it never reaches here.) This
        # is the only recovery path for a lock orphaned by an untrappable signal
        # — without it, a SIGKILL'd run produced a spurious exit 2 on the next
        # invocation until the operator manually removed .aod/update.lock (#198,
        # kit#11). Force-acquire is still guarded by the nonce re-verify below,
        # so a concurrent force-acquire race is detected and retried.
        # See data-model.md §Entity 5 step 2c.
        #
        # Write our line to a .tmp, mv over, re-read and confirm our nonce.
        local lock_tmp="${UPDATE_LOCK_PATH}.tmp.$$"
        if ! printf 'pid=%s\nnonce=%s\nstarted_at=%s\ncmdline=%s\n' \
                "$pid" "$UPDATE_LOCK_NONCE" "$iso_ts" "$cmdline" \
                > "$lock_tmp" 2>/dev/null; then
            rm -f "$lock_tmp" 2>/dev/null || true
            continue
        fi
        if ! mv "$lock_tmp" "$UPDATE_LOCK_PATH" 2>/dev/null; then
            rm -f "$lock_tmp" 2>/dev/null || true
            continue
        fi

        # Nonce re-verify. `|| true` guards the same pipefail/set -e foot-gun.
        local observed_nonce
        observed_nonce="$(grep -m1 '^nonce=' "$UPDATE_LOCK_PATH" 2>/dev/null | cut -d= -f2 || true)"
        if [ "$observed_nonce" = "$UPDATE_LOCK_NONCE" ]; then
            UPDATE_LOCK_ACQUIRED=1
            return 0
        fi
        # Someone else won the force-acquire race — retry.
    done

    echo "[aod] ERROR: could not acquire update.lock after $max_attempts attempts (force-acquire race exhausted)" >&2
    exit 2
}

# -----------------------------------------------------------------------------
# aod_update_release_lock
# -----------------------------------------------------------------------------
# Remove the lock file IFF our nonce still matches. Prevents zombie-PID-reuse
# from deleting a lock that some other process force-acquired.
# -----------------------------------------------------------------------------
aod_update_release_lock() {
    if [ "$UPDATE_LOCK_ACQUIRED" != "1" ]; then
        return 0
    fi
    if [ -z "$UPDATE_LOCK_PATH" ] || [ ! -f "$UPDATE_LOCK_PATH" ]; then
        return 0
    fi

    local observed_nonce
    observed_nonce="$(grep -m1 '^nonce=' "$UPDATE_LOCK_PATH" 2>/dev/null | cut -d= -f2 || echo '')"
    if [ "$observed_nonce" = "$UPDATE_LOCK_NONCE" ]; then
        rm -f "$UPDATE_LOCK_PATH" 2>/dev/null || true
    fi
}

# T039 L-10: set while case-normalize holds the adopter's bytes at an .aod-case temp
# name (after step 4, until step 5 resolves); empty otherwise. Old path and temp path.
UPDATE_CASE_INFLIGHT_OLD=""
UPDATE_CASE_INFLIGHT_TMP=""

# -----------------------------------------------------------------------------
# aod_update_cleanup_on_exit — EXIT trap
# -----------------------------------------------------------------------------
# Signals are converted to exits first (`trap 'exit 143' TERM` etc., D-13), so
# this runs once, with the real status in $?, and a signal now preserves the run
# dir like any failure.
#   - Lock: always released.
#   - Run dir: deleted only on exit 0 or 10 AND when kept/ and pending/ are both
#     empty (D-16, F-01). Otherwise it stays, for forensics and GC.
#   - pending/ non-empty (any exit): the no-clobber restore hint, once, with the
#     paths listed (R3T-1). Never covered by the removed/ hint.
#   - kept/ non-empty (any exit): one line per kept path (N-5).
#   - removed/ holds files and the exit is not 0 or 10: the restore hint.
# Hints go to fd 9, the terminal's stderr (N-4), so they survive JSON mode's
# `>/dev/null 2>&1` around apply.
# -----------------------------------------------------------------------------
aod_update_cleanup_on_exit() {
    local exit_code=$?
    # A failing command must not replace the exit status, and a second signal
    # must not cut the cleanup short.
    set +e
    trap '' INT TERM HUP PIPE 2>/dev/null
    # Release lock unconditionally.
    aod_update_release_lock || true

    local rd="${UPDATE_RUN_DIR:-}"
    case "$rd" in ''|/) return 0 ;; esac
    [ -d "$rd" ] || return 0

    local has_kept=0 has_pending=0 p
    if _aod_update_dirs_nonempty "$rd/kept"; then has_kept=1; fi
    if _aod_update_dirs_nonempty "$rd/pending"; then has_pending=1; fi

    # The hint keys on files; retention (below) keys on any entry.
    if _aod_update_has_files "$rd/pending"; then
        _aod_update_pending_hint "$rd"
    fi
    if [ -n "${UPDATE_CASE_INFLIGHT_TMP:-}" ]; then
        _aod_update_hint "[aod] Interrupted during a case rename: your file $(_aod_update_printable "$UPDATE_CASE_INFLIGHT_OLD") is at $(_aod_update_printable "$UPDATE_CASE_INFLIGHT_TMP"). Move it back before you re-run."
    fi
    if [ "$has_kept" -eq 1 ]; then
        while IFS= read -r p; do
            [ -n "$p" ] || continue
            _aod_update_hint "[aod] Your changed copy of $p is kept at $rd/kept/$p; it was not restored because $p changed during the update."
        done <<EOF_KEPT
$(_aod_update_list_entries "$rd/kept")
EOF_KEPT
    fi
    if [ "$exit_code" -ne 0 ] && [ "$exit_code" -ne 10 ] \
       && _aod_update_has_files "$rd/removed"; then
        _aod_update_hint "[aod] Removed files are kept in $rd/removed. To restore them: cp -Rpn $(_aod_update_shq "$rd/removed/.") $(_aod_update_shq "${UPDATE_ADOPTER_ROOT:-.}/")"
    fi

    # Success or user-decline with nothing to keep → remove the run dir.
    if { [ "$exit_code" -eq 0 ] || [ "$exit_code" -eq 10 ]; } \
       && [ "$has_kept" -eq 0 ] && [ "$has_pending" -eq 0 ]; then
        rm -rf -- "$rd" 2>/dev/null || true
    fi
    return 0
}

# =============================================================================
# Fetch phase (cli-contract.md steps 6-9)
# =============================================================================

aod_update_fetch() {
    local url="${UPDATE_UPSTREAM_URL_OVERRIDE:-$AOD_VERSION_UPSTREAM_URL}"
    local target_ref=""
    local fetch_mode=""   # "tag" | "main"

    if [ "$UPDATE_EDGE" = "1" ]; then
        target_ref="main"
        fetch_mode="main"
    else
        # Default: fetch latest tag. Use ls-remote to discover tags before
        # pulling the whole tree.
        local tags_raw=""
        tags_raw="$(git ls-remote --tags --refs "$url" 2>&1)" || {
            echo "[aod] ERROR: could not list upstream tags at $url" >&2
            exit 9
        }
        # Extract tag names (refs/tags/<tag>) and pick the largest version-sorted.
        # version-sort handles semver-ish tags correctly; plain sort as fallback.
        local latest_tag=""
        latest_tag="$(printf '%s\n' "$tags_raw" \
            | awk '{ sub(/refs\/tags\//, "", $2); print $2 }' \
            | grep -v '\^{}$' \
            | sort -V 2>/dev/null | tail -n1 \
            || printf '%s\n' "$tags_raw" | awk '{ sub(/refs\/tags\//, "", $2); print $2 }' \
                 | grep -v '\^{}$' | sort | tail -n1)"

        if [ -n "$latest_tag" ]; then
            target_ref="$latest_tag"
            fetch_mode="tag"
        else
            # No tags — fall back to main.
            target_ref="main"
            fetch_mode="main"
        fi
    fi

    # Fetch the tree at the chosen ref.
    if ! aod_template_fetch_upstream "$url" "$target_ref" "$UPDATE_UPSTREAM_DIR"; then
        local rc=$?
        if [ "$rc" = "9" ]; then
            exit 9
        fi
        exit "$rc"
    fi

    # Resolve fetched HEAD SHA.
    UPDATE_NEW_SHA="$(git -C "$UPDATE_UPSTREAM_DIR" rev-parse HEAD 2>/dev/null || echo '')"
    if [ -z "$UPDATE_NEW_SHA" ]; then
        echo "[aod] ERROR: could not resolve upstream HEAD SHA at $UPDATE_UPSTREAM_DIR" >&2
        exit 9
    fi

    # Record the target tag (may be empty for --edge / untagged).
    if [ "$fetch_mode" = "tag" ]; then
        UPDATE_NEW_TAG="$target_ref"
    else
        UPDATE_NEW_TAG="$(git -C "$UPDATE_UPSTREAM_DIR" describe --tags --exact-match HEAD 2>/dev/null || echo '')"
    fi

    # Compute SHA-256 of fetched manifest.
    local upstream_manifest="$UPDATE_UPSTREAM_DIR/.aod/template-manifest.txt"
    if [ ! -f "$upstream_manifest" ]; then
        echo "[aod] ERROR: upstream is missing .aod/template-manifest.txt" >&2
        exit 5
    fi
    UPDATE_NEW_MANIFEST_SHA="$(_aod_update_sha256 "$upstream_manifest")"

    # Manifest drift detection (informational — does not halt).
    if [ "$UPDATE_NEW_MANIFEST_SHA" != "$AOD_VERSION_MANIFEST_SHA256" ]; then
        UPDATE_MANIFEST_DRIFT=1
    fi

    # Retag detection — only applies when the adopter's pinned tag NAME equals
    # the target tag name but SHAs differ. A different tag name is a normal
    # upgrade, not a retag.
    if [ -n "$UPDATE_NEW_TAG" ] && [ "$UPDATE_EDGE" != "1" ] && [ -n "$AOD_VERSION_VERSION" ]; then
        if [ "$UPDATE_NEW_TAG" = "$AOD_VERSION_VERSION" ] && \
           [ "$UPDATE_NEW_SHA" != "$AOD_VERSION_SHA" ]; then
            if [ "$UPDATE_FORCE_RETAG" != "1" ]; then
                echo "[aod] ERROR: upstream tag $UPDATE_NEW_TAG has been retagged." >&2
                echo "[aod] recorded SHA: $AOD_VERSION_SHA" >&2
                echo "[aod] current SHA:  $UPDATE_NEW_SHA" >&2
                echo "[aod] Re-run with --force-retag if this is expected." >&2
                exit 7
            else
                echo "[aod] WARN: upstream tag $UPDATE_NEW_TAG retagged (recorded $AOD_VERSION_SHA, now $UPDATE_NEW_SHA); override engaged." >&2
            fi
        fi
    fi
}

# =============================================================================
# Personalize phase (feature 208, plan D-B) — between fetch and plan
# =============================================================================
#
# One hook, `aod_update_personalize_upstream`, edits ONLY files under
# $UPDATE_UPSTREAM_DIR (the fetched copy, inside $UPDATE_RUN_DIR). It creates and
# deletes nothing, and it runs in dry-run too, so the adopter tree is never
# touched (AC-2g). Two steps:
#   1. fill {{PLACEHOLDERS}} in the fetched `personalized` files, so an adopter
#      whose files are already substituted compares equal (FR-018);
#   2. apply aod.models.yaml to the fetched agents with the adopter's INSTALLED
#      models-sync.sh, and collect its machine lines into UPDATE_MODELS_EVENTS.
#
# update-preview.md §Hook rules are the contract for step 2: subprocess only,
# rc captured without tripping `set -e`, files tested before C3 is called, each
# run's rc mapped to an `info` event, stdout read only on success.

# Append a non-empty line (or lines) to UPDATE_MODELS_EVENTS.
_aod_update_models_add() {
    if [ -z "${1:-}" ]; then
        return 0
    fi
    UPDATE_MODELS_EVENTS="${UPDATE_MODELS_EVENTS}${1}"$'\n'
}

# Keep only the machine lines whose kind is in $1 (space-separated). Input on stdin.
_aod_update_models_keep() {
    awk -v kinds=" $1 " '$1 == "[models]" && index(kinds, " " $2 " ") > 0 { print }'
}

# Step 1: placeholder pre-fill (FR-018). Skipped when the adopter has no
# personalization.env. Symlinked paths are skipped (never read): the validate
# phase's no-symlink scan stays the single authority for that exit code.
_aod_update_prefill_placeholders() {
    local env_path="$UPDATE_ADOPTER_ROOT/.aod/personalization.env"
    if [ ! -f "$env_path" ]; then
        return 0
    fi

    local manifest="$UPDATE_UPSTREAM_DIR/.aod/template-manifest.txt"
    local tracked="$UPDATE_RUN_DIR/prefill-tracked.txt"
    local candidates="$UPDATE_RUN_DIR/prefill-candidates.txt"
    local hits="$UPDATE_RUN_DIR/prefill-hits.txt"
    local rel

    # A failure here is reported by the plan phase (same command); stay quiet.
    if ! git -C "$UPDATE_UPSTREAM_DIR" ls-files > "$tracked" 2>/dev/null; then
        return 0
    fi

    # Regular, non-symlink files only: `[ -L ]` runs before any grep touches them.
    {
        while IFS= read -r rel || [ -n "$rel" ]; do
            if [ -z "$rel" ]; then continue; fi
            if [ -L "$UPDATE_UPSTREAM_DIR/$rel" ] || [ ! -f "$UPDATE_UPSTREAM_DIR/$rel" ]; then
                continue
            fi
            # The substitute library writes through the fixed side file "<file>.tmp",
            # and that redirect follows a symlink the fetched tree controls (G2-CP R1).
            # Skip any candidate whose side file is present: it is simply not
            # pre-filled and falls back to the stage-time path, and the validate
            # phase's no-symlink scan stays the authority for the diagnostic.
            if [ -e "$UPDATE_UPSTREAM_DIR/$rel.tmp" ] || [ -L "$UPDATE_UPSTREAM_DIR/$rel.tmp" ]; then
                continue
            fi
            printf '%s\0' "$rel"
        done < "$tracked"
    } > "$candidates"

    : > "$hits"
    if [ -s "$candidates" ]; then
        # One grep pass over every candidate; a non-match (rc 1) is normal.
        ( cd "$UPDATE_UPSTREAM_DIR" && xargs -0 grep -lIF -e '{{' -- < "$candidates" ) > "$hits" 2>/dev/null || true
    fi

    # Keep the `personalized` ones. The category lookup re-parses the manifest on
    # every call (about 80 ms), and a real tree has a couple of hundred files
    # containing `{{`. So pre-filter with the manifest's `personalized|` globs,
    # parsed once and matched with `case` (`*` there also crosses `/`, so it only
    # ever over-selects; `?` `[` `]` are escaped below because the manifest matcher
    # treats them literally while `case` would treat them as glob characters, which
    # could under-select), and run the authoritative lookup on that short list only.
    # Any non-zero category rc (5 uncategorized, 1 internal) is skipped silently so
    # the plan phase stays the single reporter of coverage violations
    # (KB 54 / F132: bracket with set +e).
    local pers_globs="" pat matched
    set +e
    pers_globs="$(aod_template_parse_manifest "$manifest" 2>/dev/null | awk -F'|' '$1 == "personalized" { g = substr($0, 14); gsub(/[][?]/, "\\\\&", g); print g }')"
    set -e
    if [ -z "$pers_globs" ]; then
        return 0
    fi
    local substitute_list="" winning cat_rc pdir pphys up_phys
    up_phys="$( (unset CDPATH; cd "$UPDATE_UPSTREAM_DIR" 2>/dev/null && pwd -P) )" || up_phys=""
    if [ -z "$up_phys" ]; then
        return 0
    fi
    while IFS= read -r rel || [ -n "$rel" ]; do
        if [ -z "$rel" ]; then continue; fi
        matched=0
        while IFS= read -r pat || [ -n "$pat" ]; do
            if [ -z "$pat" ]; then continue; fi
            # shellcheck disable=SC2254
            case "$rel" in
                $pat) matched=1; break ;;
            esac
        done <<EOF
$pers_globs
EOF
        if [ "$matched" = "0" ]; then continue; fi
        set +e
        winning="$(aod_template_category_for_path "$rel" "$manifest" 2>/dev/null)"
        cat_rc=$?
        set -e
        if [ "$cat_rc" != "0" ]; then continue; fi
        if [ "${winning%%|*}" != "personalized" ]; then continue; fi
        # Defense in depth (the leaf `-L` test above does not cover a symlinked
        # parent directory): the candidate's parent must resolve physically under
        # the fetched tree, else it is not pre-filled.
        case "$rel" in
            */*) pdir="${rel%/*}" ;;
            *) pdir="." ;;
        esac
        pphys="$( (unset CDPATH; cd "$UPDATE_UPSTREAM_DIR/$pdir" 2>/dev/null && pwd -P) )" || pphys=""
        case "$pphys" in
            "$up_phys" | "$up_phys"/*) ;;
            *) continue ;;
        esac
        if [ -z "$substitute_list" ]; then
            substitute_list="$UPDATE_UPSTREAM_DIR/$rel"
        else
            substitute_list="$substitute_list
$UPDATE_UPSTREAM_DIR/$rel"
        fi
    done < "$hits"

    if [ -n "$substitute_list" ]; then
        export AOD_PERSONALIZATION_ENV_PATH="$env_path"
        local sub_rc=0
        printf '%s\n' "$substitute_list" | aod_template_update_stage_substitute || sub_rc=$?
        if [ "$sub_rc" != "0" ]; then
            # Same rc stage uses today (3 / 8 / 1); staging is preserved.
            exit "$sub_rc"
        fi
    fi
    return 0
}

# Step 2: model settings (FR-018, FR-019). Never aborts update.sh (FR-027).
_aod_update_models_hook() {
    local c3="$UPDATE_ADOPTER_ROOT/.aod/scripts/bash/models-sync.sh"
    local c1="$UPDATE_ADOPTER_ROOT/aod.models.yaml"
    local c2_old="$UPDATE_ADOPTER_ROOT/.aod/templates/aod.models.template.yaml"
    local c2_new="$UPDATE_UPSTREAM_DIR/.aod/templates/aod.models.template.yaml"
    local err="$UPDATE_RUN_DIR/models-sync.err"

    # Only INSTALLED code runs (AC-2h). No regular installed C3 → skip silently.
    if [ ! -f "$c3" ] || [ -L "$c3" ]; then
        return 0
    fi

    # C3 gives exit 3 for both "missing" and "refused", so test C1 first.
    # `[ -e ] || [ -L ]`: a dangling symlink is present (and refused by C3).
    if [ ! -e "$c1" ] && [ ! -L "$c1" ]; then
        _aod_update_models_add "[models] info config-missing"
        return 0
    fi

    local out rc
    local check_ev="" sync_ev="" offers_ev="" info_ev="" sync_rc=0

    # Run 1: --check on the adopter's tree, fetched agents as the --also source.
    rc=0
    out="$(bash "$c3" --check --machine --root "$UPDATE_ADOPTER_ROOT" --config "$c1" \
        --also "$UPDATE_UPSTREAM_DIR/.claude/agents" 2>>"$err" </dev/null)" || rc=$?
    case "$rc" in
        0|1) check_ev="$(printf '%s\n' "$out" | _aod_update_models_keep 'pending differs unlisted notfound invalid override custom')" ;;
        3)   info_ev="${info_ev}[models] info config-refused"$'\n' ;;
        4)   info_ev="${info_ev}[models] info check-refused"$'\n'; UPDATE_MODELS_SO_DISABLED=1 ;;
        *)   info_ev="${info_ev}[models] info models-error $rc"$'\n'; UPDATE_MODELS_SO_DISABLED=1 ;;
    esac

    # Run 2: apply the settings to the FETCHED agents (the only write C3 makes).
    rc=0
    out="$(bash "$c3" sync --machine --root "$UPDATE_UPSTREAM_DIR" --config "$c1" --skip-invalid \
        --also "$UPDATE_ADOPTER_ROOT/.claude/agents" 2>>"$err" </dev/null)" || rc=$?
    sync_rc="$rc"
    case "$rc" in
        0) sync_ev="$(printf '%s\n' "$out" | _aod_update_models_keep 'changed invalid notfound override')" ;;
        3) info_ev="${info_ev}[models] info config-refused"$'\n' ;;
        4) info_ev="${info_ev}[models] info agent-refused"$'\n'; UPDATE_MODELS_SO_DISABLED=1 ;;
        *) info_ev="${info_ev}[models] info models-error $rc"$'\n'; UPDATE_MODELS_SO_DISABLED=1 ;;
    esac

    # Run 3: new-default offers, only when both template references are regular,
    # non-symlink, readable files. A first update (no adopter C2) shows no offers,
    # and an --offers exit 3 can then only come from C1.
    if [ -f "$c2_old" ] && [ ! -L "$c2_old" ] && [ -r "$c2_old" ] \
        && [ -f "$c2_new" ] && [ ! -L "$c2_new" ] && [ -r "$c2_new" ]; then
        rc=0
        out="$(bash "$c3" --offers "$c2_old" "$c2_new" --machine --root "$UPDATE_ADOPTER_ROOT" \
            --config "$c1" 2>>"$err" </dev/null)" || rc=$?
        case "$rc" in
            0)   offers_ev="$(printf '%s\n' "$out" | _aod_update_models_keep 'offer yours')" ;;
            3)   info_ev="${info_ev}[models] info config-refused"$'\n' ;;
            *)   info_ev="${info_ev}[models] info models-error $rc"$'\n' ;;
        esac
    fi

    # Rule 8: a sync pass that failed applied nothing, so drop every event whose
    # tail claims an apply or a keep.
    if [ "$sync_rc" != "0" ]; then
        check_ev="$(printf '%s\n' "$check_ev" | awk '$1 == "[models]" && ($2 == "pending" || $2 == "differs" || $2 == "invalid") { next } { print }')"
    fi

    # Order: check, sync, offers, info. First-seen order survives the dedup.
    UPDATE_MODELS_EVENTS="$(printf '%s\n%s\n%s\n%s\n' "$check_ev" "$sync_ev" "$offers_ev" "$info_ev" \
        | awk 'NF && !seen[$0]++')"
    if [ -n "$UPDATE_MODELS_EVENTS" ]; then
        UPDATE_MODELS_EVENTS="${UPDATE_MODELS_EVENTS}"$'\n'
    fi
    return 0
}

aod_update_personalize_upstream() {
    _aod_update_prefill_placeholders
    _aod_update_models_hook
}

# =============================================================================
# Plan phase (cli-contract.md steps 10-13)
# =============================================================================

# Compare two files byte-by-byte. Returns 0 if identical, 1 if differ, 2 if
# either is missing (caller semantics).
_aod_update_files_identical() {
    local a="$1"
    local b="$2"
    if [ ! -f "$a" ] || [ ! -f "$b" ]; then
        return 2
    fi
    cmp -s "$a" "$b"
}


aod_update_plan() {
    local upstream_manifest="$UPDATE_UPSTREAM_DIR/.aod/template-manifest.txt"

    # Enumerate upstream tracked files.
    local tracked_list="$UPDATE_RUN_DIR/upstream-files.txt"
    if ! git -C "$UPDATE_UPSTREAM_DIR" ls-files > "$tracked_list" 2>/dev/null; then
        echo "[aod] ERROR: could not enumerate upstream tracked files" >&2
        exit 1
    fi

    UPDATE_OPERATIONS=()
    local uncategorized_count=0
    local uncategorized_list=""

    local path winning category action change_type
    local adopter_path upstream_path

    while IFS= read -r path || [ -n "$path" ]; do
        if [ -z "$path" ]; then
            continue
        fi

        # Resolve winning category via precedence. Pipe stderr to /dev/null
        # so coverage-violation path emits ONE error from the collector below.
        # Bracket with set +e / set -e so rc=5 (uncategorized) and rc=1
        # (helper-internal error) are captured in cat_rc instead of aborting
        # the script via errexit. Matches check-manifest-coverage.sh:115-118.
        set +e
        winning="$(aod_template_category_for_path "$path" "$upstream_manifest" 2>/dev/null)"
        local cat_rc=$?
        set -e
        # Route rc=5 (uncategorized) to the coverage-violation collector below.
        # Route any OTHER non-zero rc (helper-internal error: malformed manifest,
        # library not sourced, missing args) to the defensive error branch — this
        # is checked BEFORE the `-z "$winning"` fallback so the rc=1 diagnostic
        # fires instead of being silently treated as uncategorized (FR-002).
        # rc=0 with empty winning is a degenerate "helper succeeded but returned
        # nothing" case handled as uncategorized for safety.
        if [ "$cat_rc" = "5" ]; then
            uncategorized_count=$((uncategorized_count + 1))
            if [ -z "$uncategorized_list" ]; then
                uncategorized_list="$path"
            else
                uncategorized_list="$uncategorized_list
$path"
            fi
            continue
        elif [ "$cat_rc" != "0" ]; then
            echo "[aod] ERROR: category lookup failed for $path (rc=$cat_rc)" >&2
            exit 1
        elif [ -z "$winning" ]; then
            uncategorized_count=$((uncategorized_count + 1))
            if [ -z "$uncategorized_list" ]; then
                uncategorized_list="$path"
            else
                uncategorized_list="$uncategorized_list
$path"
            fi
            continue
        fi

        category="${winning%%|*}"

        # change_type: compare upstream to adopter.
        adopter_path="$UPDATE_ADOPTER_ROOT/$path"
        upstream_path="$UPDATE_UPSTREAM_DIR/$path"
        if [ ! -e "$adopter_path" ]; then
            change_type="added"
        elif _aod_update_files_identical "$upstream_path" "$adopter_path"; then
            change_type="unchanged"
        else
            change_type="modified"
        fi

        # Action by category.
        case "$category" in
            owned)
                # Unchanged owned files don't need a copy operation (would
                # be a no-op mv). Skip to keep the preview honest and avoid
                # write churn when nothing changed.
                if [ "$change_type" = "unchanged" ]; then
                    action="skip"
                else
                    action="copy"
                fi
                ;;
            personalized)
                # A personalized file is `unchanged` iff the upstream raw
                # bytes byte-match the adopter's current bytes. Under that
                # equality, any substitution would be a no-op from the
                # adopter's perspective (either both have placeholders — an
                # uncommon rest state but still nothing for us to churn — or
                # both are already fully substituted to the same values).
                #
                # If the bytes differ, re-substitute to produce the correct
                # adopter-side bytes. (The difference may arise from upstream
                # evolving the file, from the adopter's personalization.env
                # being edited since pin, or from a fresh bootstrap where
                # upstream has raw placeholders but adopter has been
                # substituted already.)
                #
                # This simple raw-byte equality keeps the no-changes path
                # stable while also guaranteeing re-substitute when either
                # side has drifted. See contracts/cli-contract.md step 20/21.
                if [ "$change_type" = "unchanged" ]; then
                    # Raw upstream bytes match adopter bytes — no net change.
                    action="skip"
                else
                    action="substitute"
                fi
                ;;
            user)
                action="skip"
                ;;
            scaffold)
                # P0: copy-if-missing. Skip if adopter already has it. A symlink
                # (even a dangling one) counts as present: `[ -e ]` alone would
                # treat a dangling link as missing and the update would replace
                # the person's link with template values (feature 208, update-preview
                # §Hook rules 3).
                if [ -e "$UPDATE_ADOPTER_ROOT/$path" ] || [ -L "$UPDATE_ADOPTER_ROOT/$path" ]; then
                    action="skip"
                else
                    action="copy"
                fi
                ;;
            merge)
                # Only warn for files that actually changed — unchanged merge
                # files need no adopter action.
                if [ "$change_type" = "unchanged" ]; then
                    action="skip"
                else
                    action="warn-and-skip"
                fi
                ;;
            ignore)
                action="skip"
                ;;
            *)
                echo "[aod] ERROR: unknown category '$category' for $path" >&2
                exit 1
                ;;
        esac

        UPDATE_OPERATIONS+=("${path}${UPDATE_OP_SEP}${category}${UPDATE_OP_SEP}${winning}${UPDATE_OP_SEP}${change_type}${UPDATE_OP_SEP}${action}")
    done < "$tracked_list"

    if [ "$uncategorized_count" -gt 0 ]; then
        echo "[aod] ERROR: manifest coverage violation — $uncategorized_count upstream file(s) not categorized:" >&2
        printf '%s\n' "$uncategorized_list" | sed 's/^/  - /' >&2
        exit 5
    fi
}

# =============================================================================
# Removals plan phase (feature 225, plan §1; cli-contract step 12a)
# =============================================================================
# aod_update_plan_removals decides every retired path that is present on disk
# and stores one TAB-separated record per path in UPDATE_REMOVALS (data-model
# Entity 2):
#   path  recorded_cat  fetched_cat  outcome  reason  candidate  status
# Nothing is added to UPDATE_OPERATIONS (D-3), and nothing outside the run dir
# is written. Every halt happens here, before validate and stage.
# -----------------------------------------------------------------------------

# _aod_update_removals_die <message>: print an ERROR line, exit 1.
_aod_update_removals_die() {
    echo "[aod] ERROR: $1" >&2
    exit 1
}

# _aod_update_removals_add <path> <rcat> <fcat> <outcome> <reason> <candidate>
# Append one record with status `planned`. Main shell only (plan §0).
_aod_update_removals_add() {
    UPDATE_REMOVALS+=("${1}${UPDATE_OP_SEP}${2}${UPDATE_OP_SEP}${3}${UPDATE_OP_SEP}${4}${UPDATE_OP_SEP}${5}${UPDATE_OP_SEP}${6}${UPDATE_OP_SEP}planned")
}

# _aod_update_removals_parent_writable <path> [root]: the parent directory (via
# aod_retired_parent, R3-1) can take a rename (A13). Plan resolves <path> against
# the cwd; apply passes the adopter root, so the same test runs on the absolute
# path there (an empty root stays "/<parent>", never silently the cwd).
_aod_update_removals_parent_writable() {
    local parent
    parent="$(aod_retired_parent "$1")"
    if [ "$#" -ge 2 ]; then
        parent="$2/$parent"
    fi
    [ -d "$parent" ] && [ -w "$parent" ] && [ -x "$parent" ]
}

# _aod_update_removals_fetched_cat <path> <manifest>: print the fetched category
# of <path>, or `-` when it is uncategorized (rc 5, a valid input here, FR-007).
# Any other rc is returned unchanged and prints nothing: the CALLER must die on
# it (`|| _aod_update_removals_die ...`), because an exit inside $( ) would only
# leave the subshell.
_aod_update_removals_fetched_cat() {
    local out rc=0
    out="$(aod_template_category_for_path "$1" "$2" 2>/dev/null)" || rc=$?
    case "$rc" in
        0) out="${out%%|*}"; printf '%s' "${out:--}" ;;
        5) printf '%s' "-" ;;
        *) return "$rc" ;;
    esac
}

# _aod_update_removals_fold_find <exact|prefix> <folded-key>
# Look up the fold index ($UPDATE_RUN_DIR/upstream-fold.txt, `folded<TAB>orig`).
# exact: print the original path of every row whose folded path equals the key.
# prefix: print the original path of the first row whose folded path starts with
# the key. The key travels in ENVIRON and every comparison is a string
# comparison, so no path byte is ever read as a pattern or a number.
_aod_update_removals_fold_find() {
    AOD_RET_MODE="$1" AOD_RET_KEY="$2" LC_ALL=C awk -F'\t' '
        BEGIN { m = ENVIRON["AOD_RET_MODE"]; k = ENVIRON["AOD_RET_KEY"]; n = length(k) }
        {
            if (m == "exact") { hit = (($1 "") == (k "")) }
            else { hit = ((substr($1, 1, n) "") == (k "")) }
            if (hit) { print $2; if (m != "exact") exit }
        }' "$UPDATE_RUN_DIR/upstream-fold.txt"
}

aod_update_plan_removals() {
    local list="$UPDATE_UPSTREAM_DIR/.aod/retired-paths.txt"
    local tracked_list="$UPDATE_RUN_DIR/upstream-files.txt"
    local upstream_manifest="$UPDATE_UPSTREAM_DIR/.aod/template-manifest.txt"
    local fold_tmp="$UPDATE_RUN_DIR/upstream-fold.tmp"
    local fold_file="$UPDATE_RUN_DIR/upstream-fold.txt"
    local sep="$UPDATE_OP_SEP"
    local parsed="" prc=0 n=""
    local recs=() rec i
    local p rcat fps fp fcat hash hrc
    local cands c ef_count ef_first pp cpar reason ccat prot
    local live anc shown_p shown_live

    UPDATE_REMOVALS=()
    UPDATE_RETIRED_SKIPPED_FORMAT=""

    if [ -z "$UPDATE_RUN_DIR" ] || [ "$UPDATE_RUN_DIR" = "/" ]; then
        _aod_update_removals_die "removals: run directory is not set"
    fi

    # Step 1: disabled cases. The list is read from the FETCHED upstream only.
    if [ ! -e "$list" ] && [ ! -L "$list" ]; then
        return 0
    fi
    if [ -n "$UPDATE_RETIRED_DISABLED_REASON" ]; then
        case "$UPDATE_RETIRED_DISABLED_REASON" in
            api-mismatch) UPDATE_RETIRED_WARNINGS+=("$UPDATE_RETIRED_MSG_JSON_API") ;;
            *)            UPDATE_RETIRED_WARNINGS+=("$UPDATE_RETIRED_MSG_JSON_MISSING") ;;
        esac
        return 0
    fi
    if [ -L "$list" ] || [ ! -f "$list" ]; then
        _aod_update_removals_die "retired-paths.txt: not a regular file (a symlink or a non-file is refused)"
    fi

    # Steps 2-3: the header gate (D-12) and the whole-file parse both live in
    # aod_retired_parse. rc 3 = newer format (skip, continue); rc 1 = halt, with
    # the library's own ERROR line already on stderr, before any write.
    parsed="$(aod_retired_parse "$list")" || prc=$?
    case "$prc" in
        0) ;;
        3)
            n="$parsed"
            echo "[aod] WARN: retired-paths.txt format $n is newer than this updater (1); removals skipped. Run /aod.update again after this update completes." >&2
            UPDATE_RETIRED_WARNINGS+=("removals: skipped (list format $n is newer than this updater)")
            UPDATE_RETIRED_SKIPPED_FORMAT="$n"
            return 0
            ;;
        *)
            exit 1
            ;;
    esac

    # Step 4: fold index, built once (O(live files)): `folded<TAB>original`.
    if ! LC_ALL=C tr 'A-Z' 'a-z' < "$tracked_list" > "$fold_tmp" 2>/dev/null \
       || ! paste "$fold_tmp" "$tracked_list" > "$fold_file" 2>/dev/null; then
        rm -f "$fold_tmp"
        _aod_update_removals_die "could not build the upstream case-fold index"
    fi
    rm -f "$fold_tmp"

    # Collect the records first, so no command in the decision loop can consume
    # the here-string's stdin.
    while IFS="$sep" read -r p rcat fps; do
        if [ -z "$p" ]; then
            continue
        fi
        recs+=("${p}${sep}${rcat}${sep}${fps}")
    done <<< "$parsed"

    # Step 5: decide each entry, FR-004 rows in order, first match wins.
    for rec in ${recs[@]+"${recs[@]}"}; do
        IFS="$sep" read -r p rcat fps <<< "$rec"

        # Row 1: absent -> no record. Presence is PD-4 (`-e`/`-L` AND the exact
        # leaf in the parent listing); paths are relative to the adopter root,
        # which is the cwd.
        if ! aod_retired_present "$p"; then
            continue
        fi

        # Fetched category, looked up for every present record (CP-W1 L-2), so the
        # JSON `category` is truthful for rows 2-5 too: `-` means only
        # "uncategorized" (rc 5, a valid input here, not the coverage exit, FR-007).
        fcat="$(_aod_update_removals_fetched_cat "$p" "$upstream_manifest")" \
            || _aod_update_removals_die "category lookup failed for retired path $p (rc=$?)"

        # Row 2: equals a live upstream path -> skip. grep rc 2 is an error.
        hrc=0
        grep -F -x -q -e "$p" "$tracked_list" 2>/dev/null || hrc=$?
        if [ "$hrc" -eq 0 ]; then
            _aod_update_removals_add "$p" "$rcat" "$fcat" "skip" "live-upstream" "-"
            continue
        elif [ "$hrc" -ne 1 ]; then
            _aod_update_removals_die "could not read the upstream file list"
        fi

        # Row 3: guard list, internal deny set, any `.git` segment (folded).
        if aod_retired_is_guarded "$p" USER_OWNED_GUARD RETIRED_INTERNAL_DENY; then
            _aod_update_removals_add "$p" "$rcat" "$fcat" "warn" "guarded" "-"
            continue
        fi

        # Row 4: not a regular file, or a symlinked ancestor below the root.
        if [ ! -f "$p" ] || [ -L "$p" ] \
           || ! aod_retired_ancestors_ok "$UPDATE_ADOPTER_ROOT" "$p"; then
            _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "not-a-file" "-"
            continue
        fi

        # Row 5 (A9 as corrected by N-1): case alias.
        fp="$(aod_retired_fold "$p")" || _aod_update_removals_die "could not fold $p"
        cands="$(_aod_update_removals_fold_find exact "$fp")" \
            || _aod_update_removals_die "could not search the upstream case-fold index"
        ef_count=0
        ef_first=""
        if [ -n "$cands" ]; then
            while IFS= read -r c; do
                if [ -z "$c" ]; then
                    continue
                fi
                if [ "$p" -ef "$c" ]; then
                    ef_count=$((ef_count + 1))
                    if [ -z "$ef_first" ]; then
                        ef_first="$c"
                    fi
                fi
            done <<< "$cands"
        fi
        if [ "$ef_count" -gt 1 ]; then
            _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "case-ambiguous" "$ef_first"
            continue
        elif [ "$ef_count" -eq 1 ]; then
            # Both parents via aod_retired_parent, never ${x%/*} (R3-1): a
            # top-level alias compares `.` with `.`. The byte-equality test
            # runs BEFORE any listing test (N-1).
            pp="$(aod_retired_parent "$p")"
            cpar="$(aod_retired_parent "$ef_first")"
            if [ "$pp" != "$cpar" ]; then
                _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "case-dir" "$ef_first"
                continue
            elif aod_retired_dir_has_leaf "$pp" "${ef_first##*/}"; then
                # Both exact leaves are listed: a hardlink pair on a
                # case-sensitive FS. Fall through to rows 6-9.
                :
            else
                # Security L-4: never rename a file the updater does not own.
                # When the recorded, fetched or live-counterpart category is `user`
                # or `ignore`, the case-only rename is reported for review instead
                # (reason = that category) and nothing is touched.
                ccat="$(_aod_update_removals_fetched_cat "$ef_first" "$upstream_manifest")" \
                    || _aod_update_removals_die "category lookup failed for upstream path $ef_first (rc=$?)"
                prot="$(aod_retired_more_protective "$(aod_retired_more_protective "$rcat" "$fcat")" "$ccat")"
                case "$prot" in
                    user|ignore)
                        _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "$prot" "$ef_first"
                        continue
                        ;;
                esac
                if _aod_update_removals_parent_writable "$p"; then
                    _aod_update_removals_add "$p" "$rcat" "$fcat" "case-normalize" "case-alias" "$ef_first"
                else
                    _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "not-writable" "$ef_first"
                fi
                continue
            fi
        fi

        # Row 6: recorded or fetched category protects the file. fcat was looked
        # up above (CP-W1 L-2).
        if [ "$rcat" != "owned" ] || { [ "$fcat" != "owned" ] && [ "$fcat" != "-" ]; }; then
            reason="$(aod_retired_more_protective "$rcat" "$fcat")"
            _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "$reason" "-"
            continue
        fi

        # Row 7: the bytes cannot be hashed.
        hrc=0
        hash="$(aod_retired_sha256_file "$p")" || hrc=$?
        if [ "$hrc" -ne 0 ] || [ -z "$hash" ]; then
            _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "unreadable" "-"
            continue
        fi

        # Row 8: owned and the bytes match a recorded fingerprint -> remove,
        # unless the parent cannot take the move (A13).
        if aod_retired_fp_match "$hash" "$fps"; then
            if _aod_update_removals_parent_writable "$p"; then
                _aod_update_removals_add "$p" "$rcat" "$fcat" "remove" "fingerprint-match" "-"
            else
                _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "not-writable" "-"
            fi
            continue
        fi

        # Row 9: owned, no fingerprint match.
        _aod_update_removals_add "$p" "$rcat" "$fcat" "review" "modified" "-"
    done

    # Step 6 (FR-009, folded per A12): a present retired path that is not a
    # directory halts the run when upstream needs a directory there, or the
    # reverse. Folded strings, literal prefixes, every FS. Before any write.
    i=0
    while [ "$i" -lt "${#UPDATE_REMOVALS[@]}" ]; do
        p="${UPDATE_REMOVALS[$i]%%${sep}*}"
        i=$((i + 1))
        if [ -d "$p" ]; then
            continue
        fi
        fp="$(aod_retired_fold "$p")" || _aod_update_removals_die "could not fold $p"
        # file -> directory: a live upstream path starts with fold(p)/.
        live="$(_aod_update_removals_fold_find prefix "$fp/")" \
            || _aod_update_removals_die "could not search the upstream case-fold index"
        # directory -> file: an ancestor of fold(p) is itself a live file.
        if [ -z "$live" ]; then
            anc="$fp"
            while :; do
                case "$anc" in
                    */*) anc="${anc%/*}" ;;
                    *) break ;;
                esac
                live="$(_aod_update_removals_fold_find exact "$anc")" \
                    || _aod_update_removals_die "could not search the upstream case-fold index"
                if [ -n "$live" ]; then
                    live="${live%%$'\n'*}"
                    break
                fi
            done
        fi
        if [ -n "$live" ]; then
            shown_p="$(_aod_update_printable "$p")"
            shown_live="$(_aod_update_printable "$live")"
            _aod_update_removals_die "retired path $shown_p conflicts with upstream $shown_live (a file where a directory is needed, or the reverse; compared ignoring case, as case-insensitive filesystems do). Move or remove $shown_p, then run /aod.update again."
        fi
    done

    # Step 7: records are in UPDATE_REMOVALS; UPDATE_OPERATIONS is untouched.
    return 0
}

# =============================================================================
# Validate phase (cli-contract.md steps 14-16)
# =============================================================================

aod_update_validate() {
    local op path cat winning change action
    local guard_input=""
    local symlink_input=""

    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"

        # Safe-path check (always).
        if ! aod_template_assert_safe_path "$path" >/dev/null 2>&1; then
            echo "[aod] ERROR: unsafe upstream path: $path" >&2
            exit 1
        fi

        # Guard check only for write operations.
        case "$action" in
            copy|substitute)
                if [ -z "$guard_input" ]; then
                    guard_input="$path|$action"
                else
                    guard_input="$guard_input
$path|$action"
                fi
                local upstream_abs="$UPDATE_UPSTREAM_DIR/$path"
                if [ -z "$symlink_input" ]; then
                    symlink_input="$upstream_abs"
                else
                    symlink_input="$symlink_input
$upstream_abs"
                fi
                ;;
        esac
    done

    # Guard phase (step 14). Exits 6 on violation.
    if [ -n "$guard_input" ]; then
        printf '%s\n' "$guard_input" | aod_template_update_validate_guards
    fi

    # Symlink phase (step 16). Exits 1 on violation.
    if [ -n "$symlink_input" ]; then
        printf '%s\n' "$symlink_input" | aod_template_update_validate_no_symlinks
    fi
}

# =============================================================================
# Stage phase (cli-contract.md steps 17-19)
# =============================================================================

# Copy a file preserving mode. Creates parent dirs as needed.
_aod_update_copy_preserve_mode() {
    local src="$1"
    local dst="$2"
    local parent
    parent="$(dirname "$dst")"
    if ! mkdir -p "$parent" 2>/dev/null; then
        return 1
    fi
    # cp -p preserves mode + mtime on both BSD and GNU.
    cp -p "$src" "$dst" 2>/dev/null || return 1
    return 0
}

aod_update_stage() {
    local op path cat winning change action
    local substitute_list=""

    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"

        case "$action" in
            copy|substitute)
                local src="$UPDATE_UPSTREAM_DIR/$path"
                local dst="$UPDATE_STAGED_DIR/$path"
                if ! _aod_update_copy_preserve_mode "$src" "$dst"; then
                    echo "[aod] ERROR: stage copy failed for $path" >&2
                    exit 1
                fi
                if [ "$action" = "substitute" ]; then
                    if [ -z "$substitute_list" ]; then
                        substitute_list="$dst"
                    else
                        substitute_list="$substitute_list
$dst"
                    fi
                fi
                ;;
            warn-and-skip)
                echo "[skip ] $path                    (merge category, P0 defer)" >&2
                ;;
            skip)
                : ;;
        esac
    done

    # Point the substitute loader at the adopter's personalization.env.
    export AOD_PERSONALIZATION_ENV_PATH="$UPDATE_ADOPTER_ROOT/.aod/personalization.env"

    # Substitute + residual-scan. aod_template_update_stage_substitute returns
    # 0 on success; 3 on env missing; 8 on residual or load failure; 1 on IO.
    if [ -n "$substitute_list" ]; then
        local sub_rc=0
        printf '%s\n' "$substitute_list" | aod_template_update_stage_substitute || sub_rc=$?
        if [ "$sub_rc" != "0" ]; then
            # Preserve staging; propagate the rc.
            exit "$sub_rc"
        fi
    fi
}

# =============================================================================
# Preview phase (cli-contract.md steps 20-22)
# =============================================================================

# Count non-skip operations that will actually write bytes to the adopter.
# A "write" requires BOTH:
#   - A write action (copy or substitute)
#   - A change_type that is not `unchanged` (unchanged means post-substitution
#     bytes equal the adopter's current bytes; re-writing them is a no-op)
#
# Defense-in-depth: the plan phase already marks personalized:unchanged as
# `skip`, but this check is tolerant of either labelling so future plan-phase
# refactors won't silently break the no-changes short-circuit.
_aod_update_count_writes() {
    local op path cat winning change action
    local count=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"
        # Unchanged never counts, regardless of recorded action.
        if [ "$change" = "unchanged" ]; then
            continue
        fi
        case "$action" in
            copy|substitute)
                count=$((count + 1))
                ;;
        esac
    done
    # Feature 225 (FR-012): removals and case renames are writes too.
    # Guarded expansion: an empty UPDATE_REMOVALS is the steady state on bash 3.2.
    local rec rpath rrcat rfcat routcome
    for rec in ${UPDATE_REMOVALS[@]+"${UPDATE_REMOVALS[@]}"}; do
        IFS="$UPDATE_OP_SEP" read -r rpath rrcat rfcat routcome _ <<< "$rec"
        case "$routcome" in
            remove|case-normalize) count=$((count + 1)) ;;
        esac
    done
    echo "$count"
}

# Count by category+change_type. Emits `<category> <added> <modified> <removed> <unchanged>`
# for each of the 4 non-hidden categories.
_aod_update_category_counts() {
    local op path cat winning change action
    local owned_added=0 owned_modified=0 owned_removed=0 owned_unchanged=0
    local per_added=0 per_modified=0 per_removed=0 per_unchanged=0
    local scaffold_added=0 scaffold_modified=0 scaffold_removed=0 scaffold_unchanged=0
    local merge_added=0 merge_modified=0 merge_removed=0 merge_unchanged=0

    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"
        case "$cat:$change" in
            owned:added)        owned_added=$((owned_added + 1)) ;;
            owned:modified)     owned_modified=$((owned_modified + 1)) ;;
            owned:removed)      owned_removed=$((owned_removed + 1)) ;;
            owned:unchanged)    owned_unchanged=$((owned_unchanged + 1)) ;;
            personalized:added)     per_added=$((per_added + 1)) ;;
            personalized:modified)  per_modified=$((per_modified + 1)) ;;
            personalized:removed)   per_removed=$((per_removed + 1)) ;;
            personalized:unchanged) per_unchanged=$((per_unchanged + 1)) ;;
            scaffold:added)     scaffold_added=$((scaffold_added + 1)) ;;
            scaffold:modified)  scaffold_modified=$((scaffold_modified + 1)) ;;
            scaffold:removed)   scaffold_removed=$((scaffold_removed + 1)) ;;
            scaffold:unchanged) scaffold_unchanged=$((scaffold_unchanged + 1)) ;;
            merge:added)        merge_added=$((merge_added + 1)) ;;
            merge:modified)     merge_modified=$((merge_modified + 1)) ;;
            merge:removed)      merge_removed=$((merge_removed + 1)) ;;
            merge:unchanged)    merge_unchanged=$((merge_unchanged + 1)) ;;
        esac
    done

    printf 'owned %d %d %d %d\n' "$owned_added" "$owned_modified" "$owned_removed" "$owned_unchanged"
    printf 'personalized %d %d %d %d\n' "$per_added" "$per_modified" "$per_removed" "$per_unchanged"
    printf 'scaffold %d %d %d %d\n' "$scaffold_added" "$scaffold_modified" "$scaffold_removed" "$scaffold_unchanged"
    printf 'merge %d %d %d %d\n' "$merge_added" "$merge_modified" "$merge_removed" "$merge_unchanged"
}

# =============================================================================
# Model settings (feature 208, plan D-B) — settings-only files, routing, section
# =============================================================================
# update-preview.md is the single authority for every string below.

# Print the first column-0 `<key>:` line inside the frontmatter (line-1 `---` to
# the next column-0 `---`), CR stripped. rc 1 when the file has no frontmatter or
# no such line. Callers never pass a symlink.
_aod_update_fm_line() {
    awk -v k="$2" '
        { sub(/\r$/, "") }
        NR == 1 { if ($0 == "---") { fm = 1; next } else { exit 1 } }
        fm && $0 == "---" { exit 1 }
        fm && index($0, k ":") == 1 { print; found = 1; exit 0 }
        END { exit (found ? 0 : 1) }
    ' "$1"
}

# `<key>: <value>` line → value with surrounding blanks trimmed; empty → `-`;
# inner spaces → `_` (machine fields never contain spaces).
_aod_update_fm_value() {
    local v="${1#*:}"
    v="${v#"${v%%[![:space:]]*}"}"
    v="${v%"${v##*[![:space:]]}"}"
    v="${v//[ $'\t']/_}"
    # The line comes from the fetched tree (untrusted): keep only
    # [A-Za-z0-9._-] (anything else -> ?) and cap at 64 chars.
    local LC_ALL=C
    v="${v//[!A-Za-z0-9._-]/?}"
    v="${v:0:64}"
    if [ -z "$v" ]; then v="-"; fi
    printf '%s' "$v"
}

# Display-safe agent NAME (same rule as models-sync.sh _aod_models_safe_name):
# space/tab -> _, any byte outside [A-Za-z0-9._-] -> ?, never capped.
_aod_update_safe_name() {
    local v="$1"
    v="${v//[ $'\t']/_}"
    local LC_ALL=C
    v="${v//[!A-Za-z0-9._-]/?}"
    printf '%s' "$v"
}

# The file with column-0 `model:`/`effort:` lines removed INSIDE the frontmatter
# only. Body lines are never stripped.
_aod_update_strip_fm_settings() {
    awk '
        NR == 1 { if ($0 ~ /^---\r?$/) { fm = 1 } print; next }
        fm && $0 ~ /^---\r?$/ { fm = 0; print; next }
        fm && ($0 ~ /^model:/ || $0 ~ /^effort:/) { next }
        { print }
    ' "$1"
}

# -----------------------------------------------------------------------------
# _aod_update_settings_only <path>   (FR-020)
# -----------------------------------------------------------------------------
# True (rc 0) when <path> is `.claude/agents/[a-z0-9]*.md` and the adopter and
# fetched files are byte-equal once the frontmatter model/effort lines are
# removed on both sides. False whenever UPDATE_MODELS_SO_DISABLED=1 (update-preview
# §Hook rules 8: the per-key explanations weren't computed). Symlinks never count.
# -----------------------------------------------------------------------------
_aod_update_settings_only() {
    local path="${1:-}"
    if [ "$UPDATE_MODELS_SO_DISABLED" != "0" ]; then
        return 1
    fi
    case "$path" in
        .claude/agents/[a-z0-9]*.md) ;;
        *) return 1 ;;
    esac
    case "${path#.claude/agents/}" in
        */*) return 1 ;;
    esac
    local a="$UPDATE_ADOPTER_ROOT/$path"
    local b="$UPDATE_UPSTREAM_DIR/$path"
    if [ -L "$a" ] || [ -L "$b" ] || [ ! -f "$a" ] || [ ! -f "$b" ]; then
        return 1
    fi
    cmp -s <(_aod_update_strip_fm_settings "$a") <(_aod_update_strip_fm_settings "$b")
}

# Lines of UPDATE_MODELS_EVENTS whose kind is $1 (and, for `info`, whose first
# field is $2).
_aod_update_models_select() {
    printf '%s\n' "$UPDATE_MODELS_EVENTS" | awk -v k="$1" -v s="${2:-}" \
        '$1 == "[models]" && $2 == k && (s == "" || $3 == s)'
}

# Claims each "[models] <kind> agent key a b" line of $2 whose agent and key
# aren't in the caller's `claims` yet: adds the key to `claims` and the row to
# _UMC_ROWS. Must run in the main shell, never in $(...): it updates the
# caller's local `claims` (bash dynamic scope).
_aod_update_models_claim() {
    local NL=$'\n' _t kind f1 f2 f3 f4
    _UMC_ROWS=""
    while IFS=' ' read -r _t kind f1 f2 f3 f4; do
        if [ -z "$kind" ]; then continue; fi
        case "$claims" in
            *"${NL}${f1} ${f2}${NL}"*) continue ;;
        esac
        claims="${claims}${f1} ${f2}${NL}"
        _UMC_ROWS="${_UMC_ROWS}[models] ${1} ${f1} ${f2} ${f3} ${f4}${NL}"
    done <<EOF
$2
EOF
}

# -----------------------------------------------------------------------------
# _aod_update_models_build
# -----------------------------------------------------------------------------
# Turns UPDATE_MODELS_EVENTS plus the operations list into UPDATE_MODELS_ROUTED:
# the events that survive routing and the one-row-per-agent-and-key rule, in the
# routing table's order, with `reset` events added for settings-only agents.
# Must run in the main shell (sets globals). Memoized; call after plan.
#
# Rank for one agent and key: invalid > pending/differs > offer/yours > reset > changed.
# -----------------------------------------------------------------------------
_aod_update_models_build() {
    if [ "$UPDATE_MODELS_BUILT" = "1" ]; then
        return 0
    fi
    UPDATE_MODELS_BUILT=1

    local NL=$'\n'
    local op path cat winning change action
    local agent key aline uline old new
    local so_paths="$NL" so_count=0 reset_cands=""

    # Settings-only agents and the keys that differ (reset candidates).
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"
        if [ "$action:$change" != "copy:modified" ]; then continue; fi
        if ! _aod_update_settings_only "$path"; then continue; fi
        agent="${path##*/}"
        agent="${agent%.md}"
        # Display only (the path above is what gets read): the name comes from the
        # fetched tree, so map it like models-sync.sh does: whitespace -> _, bytes
        # outside [A-Za-z0-9._-] -> ?, never capped (a name is matched, not just shown).
        agent="$(_aod_update_safe_name "$agent")"
        so_paths="${so_paths}${path}${NL}"
        so_count=$((so_count + 1))
        for key in model effort; do
            aline="$(_aod_update_fm_line "$UPDATE_ADOPTER_ROOT/$path" "$key")" || aline=""
            uline="$(_aod_update_fm_line "$UPDATE_UPSTREAM_DIR/$path" "$key")" || uline=""
            if [ "$aline" = "$uline" ]; then continue; fi
            old="-"; new="-"
            if [ -n "$aline" ]; then old="$(_aod_update_fm_value "$aline")"; fi
            if [ -n "$uline" ]; then new="$(_aod_update_fm_value "$uline")"; fi
            reset_cands="${reset_cands}[models] reset ${agent} ${key} ${old} ${new}${NL}"
        done
    done
    UPDATE_MODELS_SO_PATHS="$so_paths"
    UPDATE_MODELS_SO_COUNT="$so_count"

    local claims="$NL"
    local k_inv="" k_pend="" k_diff="" k_reset="" k_offer="" k_yours="" k_changed=""
    local _t kind f1 f2 f3 f4 af

    # Rank 1: invalid. Always a row. It claims every key the adopter's agent file
    # sets, except for a duplicate (the earlier line applies) or a nameless line.
    while IFS=' ' read -r _t kind f1 f2 f3 f4; do
        if [ -z "$kind" ]; then continue; fi
        k_inv="${k_inv}[models] invalid ${f1} ${f2} ${f3} ${f4}${NL}"
        if [ "$f2" = "duplicate" ] || [ "$f3" = "-" ]; then continue; fi
        af="$UPDATE_ADOPTER_ROOT/.claude/agents/$f3.md"
        if [ -f "$af" ] && [ ! -L "$af" ]; then
            for key in model effort; do
                if _aod_update_fm_line "$af" "$key" >/dev/null; then
                    claims="${claims}${f3} ${key}${NL}"
                fi
            done
        fi
    done <<EOF
$(_aod_update_models_select invalid)
EOF

    # Ranks 2-5, highest first. Each claim keeps only rows whose agent and key
    # no higher rank has claimed.
    _aod_update_models_claim pending "$(_aod_update_models_select pending)"; k_pend=$_UMC_ROWS
    _aod_update_models_claim differs "$(_aod_update_models_select differs)"; k_diff=$_UMC_ROWS
    _aod_update_models_claim offer "$(_aod_update_models_select offer)"; k_offer=$_UMC_ROWS
    _aod_update_models_claim yours "$(_aod_update_models_select yours)"; k_yours=$_UMC_ROWS
    _aod_update_models_claim reset "$reset_cands"; k_reset=$_UMC_ROWS
    # `changed` renders as `yours … (template: …)`.
    _aod_update_models_claim changed "$(_aod_update_models_select changed)"; k_changed=$_UMC_ROWS

    # Assemble in the routing table's order.
    local routed="" g trig=0 w
    for w in config-missing config-refused agent-refused check-refused models-error; do
        g="$(_aod_update_models_select info "$w")"
        if [ -n "$g" ]; then
            routed="${routed}${g}${NL}"
            trig=1
        fi
    done
    local grp
    for grp in "$k_inv" "$(_aod_update_models_select notfound)" "$k_pend" "$k_diff" "$k_reset" "$k_offer" "$k_yours"; do
        if [ -n "$grp" ]; then
            routed="${routed}${grp}"
            case "$grp" in *"$NL") ;; *) routed="${routed}${NL}" ;; esac
            trig=1
        fi
    done
    routed="${routed}${k_changed}"
    g="$(_aod_update_models_select override)"
    if [ -n "$g" ]; then
        routed="${routed}${g}${NL}"
        trig=1
    fi

    # custom N: a missing line means 0. Only N > 0 is routed (JSON) or shown.
    local custom_n=0
    g="$(_aod_update_models_select custom)"
    if [ -n "$g" ]; then
        IFS=' ' read -r _t kind custom_n _t <<< "$g"
    fi
    case "$custom_n" in
        ''|*[!0-9]*) custom_n=0 ;;
    esac
    if [ "$custom_n" -gt 0 ]; then
        routed="${routed}[models] custom ${custom_n}${NL}"
    fi

    UPDATE_MODELS_CUSTOM="$custom_n"
    UPDATE_MODELS_ROUTED="$routed"
    UPDATE_MODELS_TRIGGERS="$trig"
}

# " (N custom settings)" when N > 0, else empty. Needs _aod_update_models_build first.
_aod_update_custom_suffix() {
    if [ "$UPDATE_MODELS_CUSTOM" -gt 0 ]; then
        printf ' (%s custom settings)' "$UPDATE_MODELS_CUSTOM"
    fi
}

# One `invalid` row from `<line> <reason> <agent> <value>` alone.
_aod_update_models_invalid_row() {
    local n="$1" reason="$2" agent="$3" value="$4"
    case "$reason" in
        bad-effort)
            printf "  invalid    aod.models.yaml line %s: effort '%s' not allowed (allowed: low medium high xhigh max); %s keeps its current value until fixed\n" "$n" "$value" "$agent" ;;
        bad-model)
            printf "  invalid    aod.models.yaml line %s: model '%s' not allowed (allowed: opus sonnet haiku fable inherit); %s keeps its current value until fixed\n" "$n" "$value" "$agent" ;;
        pinned-id)
            printf "  invalid    aod.models.yaml line %s: pinned model IDs aren't allowed; use an alias (opus sonnet haiku fable inherit); %s keeps its current value until fixed\n" "$n" "$agent" ;;
        duplicate)
            printf '  invalid    aod.models.yaml line %s: %s is listed more than once; this line is ignored and the earlier line applies\n' "$n" "$agent" ;;
        bad-name)
            printf "  invalid    aod.models.yaml line %s: agent name '%s' must be lowercase letters, digits and hyphens; the line is ignored, so the agent it was meant for uses template values until it's fixed\n" "$n" "$value" ;;
        malformed)
            if [ "$agent" = "-" ]; then
                printf "  invalid    aod.models.yaml line %s can't be read and is ignored; the agent it was meant for uses template values until it's fixed\n" "$n"
            else
                printf "  invalid    aod.models.yaml line %s: expected '<agent>: { model: <m>, effort: <e> }'; %s keeps its current value until fixed\n" "$n" "$agent"
            fi ;;
        *)
            printf "  invalid    aod.models.yaml line %s can't be used and is ignored\n" "$n" ;;
    esac
}

# -----------------------------------------------------------------------------
# _aod_update_models_render_section
# -----------------------------------------------------------------------------
# Prints "Model settings (aod.models.yaml):" and its rows when at least one
# section-triggering row exists; prints nothing otherwise. Must run in the main
# shell: it sets UPDATE_MODELS_D2_PENDING for the post-apply footer.
# -----------------------------------------------------------------------------
_aod_update_models_render_section() {
    _aod_update_models_build
    if [ "$UPDATE_MODELS_TRIGGERS" != "1" ]; then
        return 0
    fi

    local _t kind f1 f2 f3 f4 var_kind
    local differs_printed=0 offer_printed=0

    echo "Model settings (aod.models.yaml):"
    while IFS=' ' read -r _t kind f1 f2 f3 f4; do
        case "$kind" in
            info)
                case "$f1" in
                    config-missing)
                        echo "  aod.models.yaml not found; this update restores it with template values" ;;
                    config-refused)
                        echo "  aod.models.yaml is a symbolic link or can't be read; AOD won't follow links, so your settings aren't applied and agents take template values. Replace it with a regular file." ;;
                    agent-refused)
                        echo "  an agent file or folder is a symbolic link, can't be read or written, or has no frontmatter; your model settings weren't applied, so agents take template values" ;;
                    check-refused)
                        echo "  an agent file or folder in this project is a symbolic link, can't be read, or has no frontmatter, so pending and differs checks were skipped; run /aod.models to see which" ;;
                    models-error)
                        printf "  model settings couldn't be checked (models-sync.sh exit %s); agents take template values\n" "$f2" ;;
                esac ;;
            invalid)
                _aod_update_models_invalid_row "$f1" "$f2" "$f3" "$f4" ;;
            notfound)
                printf "  not found  no agent named '%s'; line %s can be deleted. If it was renamed, add a line for the new name\n" "$f1" "$f2" ;;
            pending)
                printf '  pending    %-14s %-12s (in aod.models.yaml, not applied yet; this update applies it)\n' "$f1" "$f2 $f4" ;;
            differs)
                differs_printed=1
                printf "  differs    %-14s agent file says %s %s, aod.models.yaml says %s (this update applies %s)\n" "$f1" "$f2" "$f3" "$f4" "$f4" ;;
            reset)
                if [ "$f3" = "-" ]; then f3="not set"; fi
                if [ "$f4" = "-" ]; then f4="not set"; fi
                printf '  reset      %-14s %s %s → %s (not set in aod.models.yaml; this update applies the template value)\n' "$f1" "$f2" "$f3" "$f4" ;;
            offer)
                offer_printed=1
                printf "  new default: %s %s %s → %s (you're on the old default)\n" "$f1" "$f2" "$f3" "$f4" ;;
            yours)
                printf '  yours      %-14s %-12s (template now ships %s)\n' "$f1" "$f2 $f3" "$f4" ;;
            changed)
                if [ "$f3" = "-" ]; then f3="not set"; fi
                printf '  yours      %-14s %-12s (template: %s)\n' "$f1" "$f2 $f4" "$f3" ;;
            override)
                case "$f1" in
                    *MODEL*) var_kind="model" ;;
                    *)       var_kind="effort" ;;
                esac
                printf "  note: %s=%s overrides every agent's %s; unset it to use these settings\n" "$f1" "$f2" "$var_kind" ;;
        esac
    done <<EOF
$UPDATE_MODELS_ROUTED
EOF

    # Footers (frozen strings): D1 then A1. D2 is past tense, so an applying
    # --yes run prints it after aod_update_apply succeeds, not here.
    if [ "$differs_printed" = "1" ]; then
        if [ "$UPDATE_YES" = "1" ] && [ "$UPDATE_MODE" = "apply" ]; then
            UPDATE_MODELS_D2_PENDING=1
        else
            echo "  To keep an agent file's value instead of aod.models.yaml's, answer no and run /aod.models first."
        fi
    fi
    if [ "$offer_printed" = "1" ]; then
        echo "  To adopt one later: /aod.models set <agent> <key> <value> (after this update, this notice won't appear again)."
    fi
    return 0
}

# -----------------------------------------------------------------------------
# _aod_update_removals_has_output
# -----------------------------------------------------------------------------
# True when the Removals section has something to print: at least one record, or
# a disabled/skipped state. The state comes from UPDATE_RETIRED_WARNINGS, which
# aod_update_plan_removals fills only when the fetched upstream carries a list
# (CP-W1 L-3). UPDATE_RETIRED_DISABLED_REASON alone is set at source time even
# for an old kit with no list, so it must never drive the output (R2-4, FR-001).
# -----------------------------------------------------------------------------
_aod_update_removals_has_output() {
    [ "${#UPDATE_REMOVALS[@]}" -gt 0 ] || [ "${#UPDATE_RETIRED_WARNINGS[@]}" -gt 0 ]
}

# -----------------------------------------------------------------------------
# _aod_update_removals_render_section
# -----------------------------------------------------------------------------
# Prints the Removals section of the human preview (contracts/update-output-
# delta.md §1) and nothing else. Prints nothing when there is nothing to report.
# Subgroups, in order: will remove, will rename, needs your review, warnings.
# Empty subgroups are omitted. A disabled or skipped state is one line, no
# header. A newer list format already printed its stderr WARN in the plan phase;
# this is the preview's single line for it (CP-W1 I-1). FR-011, FR-013.
# -----------------------------------------------------------------------------
_aod_update_removals_render_section() {
    if ! _aod_update_removals_has_output; then
        return 0
    fi

    local rec path outcome reason cand line
    local n_remove=0 n_rename=0 n_review=0 n_warn=0 width=0
    local out_remove="" out_rename="" out_review="" out_warn=""

    # Disabled or skipped: one line. The list is not read, so there are no
    # records. With no skipped format, the only state the plan can have recorded
    # is the disabled one, and UPDATE_RETIRED_DISABLED_REASON is what it keyed on.
    if [ "${#UPDATE_REMOVALS[@]}" -eq 0 ]; then
        if [ -n "$UPDATE_RETIRED_SKIPPED_FORMAT" ]; then
            printf 'Removals: skipped — retired-paths.txt format %s is newer than this updater; run /aod.update again after this update.\n' \
                "$UPDATE_RETIRED_SKIPPED_FORMAT"
            return 0
        fi
        case "$UPDATE_RETIRED_DISABLED_REASON" in
            api-mismatch) echo "$UPDATE_RETIRED_MSG_HUMAN_API" ;;
            *)            echo "$UPDATE_RETIRED_MSG_HUMAN_MISSING" ;;
        esac
        return 0
    fi

    # First pass: counts, and the widest path in the groups that show a reason.
    for rec in "${UPDATE_REMOVALS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path _ _ outcome _ _ _ <<< "$rec"
        case "$outcome" in
            remove)         n_remove=$((n_remove + 1)) ;;
            case-normalize) n_rename=$((n_rename + 1)) ;;
            review)         n_review=$((n_review + 1)) ;;
            warn|skip)      n_warn=$((n_warn + 1)) ;;
        esac
        case "$outcome" in
            review|warn|skip)
                if [ "${#path}" -gt "$width" ]; then width="${#path}"; fi ;;
        esac
    done

    # Second pass: format every record into its group's buffer, in plan order.
    for rec in "${UPDATE_REMOVALS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path _ _ outcome reason cand _ <<< "$rec"
        case "$outcome" in
            remove)
                printf -v line '    %s\n' "$path"
                out_remove="$out_remove$line" ;;
            case-normalize)
                printf -v line '    %s → %s\n' "$path" "${cand##*/}"
                out_rename="$out_rename$line" ;;
            review)
                if [ "$reason" = "modified" ]; then
                    reason="modified (differs from every shipped version)"
                fi
                printf -v line '    %-*s  %s\n' "$width" "$path" "$reason"
                out_review="$out_review$line" ;;
            warn|skip)
                printf -v line '    %-*s  %s\n' "$width" "$path" "$reason"
                out_warn="$out_warn$line" ;;
        esac
    done

    echo "Removals (from upstream's retired-path list)"

    if [ "$n_remove" -gt 0 ]; then
        printf '  will remove (%d):\n' "$n_remove"
        printf '%s' "$out_remove"
    fi

    if [ "$n_rename" -gt 0 ]; then
        printf '  will rename (%d):\n' "$n_rename"
        printf '%s' "$out_rename"
    fi

    if [ "$n_review" -gt 0 ]; then
        printf '  needs your review (%d):\n' "$n_review"
        printf '%s' "$out_review"
        echo "    Nothing was changed. See docs/guides/DOWNSTREAM_UPDATE.md#removals for what to do."
    fi

    if [ "$n_warn" -gt 0 ]; then
        printf '  warnings (%d):\n' "$n_warn"
        printf '%s' "$out_warn"
    fi
    return 0
}

# -----------------------------------------------------------------------------
# aod_update_preview_human (T070)
# -----------------------------------------------------------------------------
# Render the human-readable preview per contracts/cli-contract.md §Stdout/Stderr.
#
# Sections (in order):
#   1. Header banner — `AOD-kit update: upstream → downstream`
#   2. Current pin + Target lines with version, sha, manifest sha256
#   3. (optional) Manifest-drift banner
#   4. Category summary table — owned / personalized / scaffold / merge, plus
#      hidden/not-inspected rows for user + ignore
#   5. Per-file lists grouped by section:
#      - Owned changes (action=copy): `+` added / `~` modified
#      - Personalized changes (action=substitute): `+` added / `~` modified
#      - Merge changes (action=warn-and-skip): `!` (P0 defer)
#
# When there are zero pending writes, emit a single short "Already up to
# date" line and exit early (the no-changes short-circuit).
# -----------------------------------------------------------------------------
aod_update_preview_human() {
    local writes
    writes="$(_aod_update_count_writes)"

    # Model settings events → routed rows (feature 208). Main shell: sets globals.
    _aod_update_models_build

    # Short-cut: no pending writes → "already up to date". The Model settings
    # section still prints first when it has a row (an invalid line, a not-found
    # line, an override, a missing settings file); nothing is written either way.
    if [ "$writes" = "0" ]; then
        local custom_sfx
        custom_sfx="$(_aod_update_custom_suffix)"
        cat <<EOF
AOD-kit update: upstream → downstream

Current pin:  ${AOD_VERSION_VERSION:-<untagged>}  (sha ${AOD_VERSION_SHA}, manifest sha256 ${AOD_VERSION_MANIFEST_SHA256})
Target:       ${UPDATE_NEW_TAG:-<untagged>}  (sha ${UPDATE_NEW_SHA}, manifest sha256 ${UPDATE_NEW_MANIFEST_SHA})

Already up to date${custom_sfx} — 0 added, 0 modified, 0 removed.
EOF
        # FR-013: review, warn and skip records, or a disabled/skipped state, still
        # print after the "Already up to date" line (no remove record can exist here).
        if _aod_update_removals_has_output; then
            echo ""
            _aod_update_removals_render_section
        fi
        if [ "$UPDATE_MODELS_TRIGGERS" = "1" ]; then
            echo ""
            _aod_update_models_render_section
        fi
        return 0
    fi

    cat <<EOF
AOD-kit update: upstream → downstream

Current pin:  ${AOD_VERSION_VERSION:-<untagged>}  (sha ${AOD_VERSION_SHA}, manifest sha256 ${AOD_VERSION_MANIFEST_SHA256})
Target:       ${UPDATE_NEW_TAG:-<untagged>}  (sha ${UPDATE_NEW_SHA}, manifest sha256 ${UPDATE_NEW_MANIFEST_SHA})

EOF

    if [ "$UPDATE_MANIFEST_DRIFT" = "1" ]; then
        echo "Manifest drift: manifest SHA-256 changed since last pin (inspect diff)"
        echo ""
    fi

    echo "Category      Added  Modified  Removed  Unchanged"
    local line
    _aod_update_category_counts | while read -r line; do
        # Each line: "<category> <a> <m> <r> <u>"
        set -- $line
        local modified_cell="$3"
        # Settings-only agents stay counted as owned Modified (apply still writes
        # them) but are listed in the Model settings section, so annotate.
        if [ "$1" = "owned" ] && [ "$UPDATE_MODELS_SO_COUNT" -gt 0 ]; then
            modified_cell="$3 ($UPDATE_MODELS_SO_COUNT in Model settings)"
        fi
        printf '%-13s %-6s %-9s %-8s %s\n' "$1" "$2" "$modified_cell" "$4" "$5"
    done
    echo "user          —      —         —        —        (hidden by policy)"
    echo "ignore        —      —         —        —        (not inspected)"
    echo ""

    # Per-file lists, grouped by category. We iterate UPDATE_OPERATIONS ONCE PER
    # CATEGORY (three passes) rather than a single path-ordered pass. A single
    # pass printed each header on first occurrence, but UPDATE_OPERATIONS is
    # path-sorted (git ls-files order), so an owned file sorting AFTER the first
    # merge file rendered under the "Merge changes" header — making an overwrite
    # look like a skip (the invisible-clobber bug, #191). Per-category passes keep
    # each section contiguous and correctly labelled regardless of path order.
    local op path category winning change_type action
    local printed_any=0 printed_header
    local nl=$'\n'

    # Pass 1 — owned (will be overwritten verbatim).
    printed_header=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path category winning change_type action <<< "$op"
        if [ "$category:$action" != "owned:copy" ]; then continue; fi
        # Settings-only agents are listed in the Model settings section instead.
        case "$UPDATE_MODELS_SO_PATHS" in
            *"${nl}${path}${nl}"*) continue ;;
        esac
        if [ "$printed_header" = "0" ]; then
            if [ "$printed_any" = "1" ]; then echo ""; fi
            echo "Owned changes (will be overwritten):"
            printed_header=1; printed_any=1
        fi
        case "$change_type" in
            added)    printf '  + %s\n' "$path" ;;
            modified) printf '  ~ %s\n' "$path" ;;
            *)        printf '  = %s\n' "$path" ;;
        esac
    done

    # Pass 2 — personalized (placeholders re-applied).
    printed_header=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path category winning change_type action <<< "$op"
        if [ "$category:$action" != "personalized:substitute" ]; then continue; fi
        if [ "$printed_header" = "0" ]; then
            if [ "$printed_any" = "1" ]; then echo ""; fi
            echo "Personalized changes (placeholders re-applied):"
            printed_header=1; printed_any=1
        fi
        case "$change_type" in
            added)    printf '  + %s\n' "$path" ;;
            modified) printf '  ~ %s\n' "$path" ;;
            *)        printf '  = %s\n' "$path" ;;
        esac
    done

    # Pass 3 — merge (warn-and-skip; NOT written in P0).
    printed_header=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path category winning change_type action <<< "$op"
        if [ "$category:$action" != "merge:warn-and-skip" ]; then continue; fi
        if [ "$printed_header" = "0" ]; then
            if [ "$printed_any" = "1" ]; then echo ""; fi
            echo "Merge changes (P0 warn-and-skip — resolve manually):"
            printed_header=1; printed_any=1
        fi
        printf '  ! %s\n' "$path"
    done
    echo ""

    # Removals section (feature 225, FR-011): after the per-category passes,
    # before Model settings.
    if _aod_update_removals_has_output; then
        _aod_update_removals_render_section
        echo ""
    fi

    # Model settings section: settings-only agents, new defaults, invalid lines.
    if [ "$UPDATE_MODELS_TRIGGERS" = "1" ]; then
        _aod_update_models_render_section
        echo ""
    fi
}

# -----------------------------------------------------------------------------
# _aod_update_json_counts_for_cat <category>
# -----------------------------------------------------------------------------
# Helper for JSON renderer: emit the `{added, modified, removed, unchanged}`
# counts for <category> as a pre-formatted JSON object body (no outer braces).
# Used to build the counts_by_category object in the envelope.
# -----------------------------------------------------------------------------
_aod_update_json_counts_for_cat() {
    local target_cat="$1"
    local op path cat winning change action
    local a=0 m=0 r=0 u=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"
        if [ "$cat" != "$target_cat" ]; then
            continue
        fi
        case "$change" in
            added)     a=$((a + 1)) ;;
            modified)  m=$((m + 1)) ;;
            removed)   r=$((r + 1)) ;;
            unchanged) u=$((u + 1)) ;;
        esac
    done
    # Feature 225 (data-model Entity 2): a `remove` record counts in its bucket.
    # Guarded expansion: UPDATE_REMOVALS is empty on every run without a list.
    local rec rcat fcat outcome
    for rec in ${UPDATE_REMOVALS[@]+"${UPDATE_REMOVALS[@]}"}; do
        IFS="$UPDATE_OP_SEP" read -r _ rcat fcat outcome _ _ _ <<< "$rec"
        if [ "$outcome" = "remove" ] \
           && [ "$(_aod_update_removal_bucket "$rcat" "$fcat")" = "$target_cat" ]; then
            r=$((r + 1))
        fi
    done
    printf '{"added":%d,"modified":%d,"removed":%d,"unchanged":%d}' "$a" "$m" "$r" "$u"
}

# -----------------------------------------------------------------------------
# _aod_update_removal_bucket <recorded_cat> <fetched_cat>
# -----------------------------------------------------------------------------
# The category bucket of a removal record (data-model Entity 2, Entity 4): the
# more protective of the two. The recorded category is always a real one (the
# list parser rejects any other), and aod_retired_more_protective ranks `-`
# (uncategorized) and empty below every real category, so an uncategorized
# fetched_cat yields the recorded one. fetched_cat is looked up for every present
# record (CP-W1 L-2). Row 8 forces `owned`.
# -----------------------------------------------------------------------------
_aod_update_removal_bucket() {
    aod_retired_more_protective "$1" "$2"
}

# -----------------------------------------------------------------------------
# _aod_update_render_removals_json
# -----------------------------------------------------------------------------
# Emit the `removals` array (data-model Entity 4): one {path, category, outcome,
# reason, status} object per record, in plan order, `[]` when there are none.
# `path` is the verbatim list entry. Status is `planned` until apply sets it.
# -----------------------------------------------------------------------------
_aod_update_render_removals_json() {
    local rec body="" obj p rcat fcat outcome reason status
    for rec in ${UPDATE_REMOVALS[@]+"${UPDATE_REMOVALS[@]}"}; do
        IFS="$UPDATE_OP_SEP" read -r p rcat fcat outcome reason _ status <<< "$rec"
        obj="$(printf '{"path":"%s","category":"%s","outcome":"%s","reason":"%s","status":"%s"}' \
            "$(aod_template_json_escape "$p")" \
            "$(aod_template_json_escape "$(_aod_update_removal_bucket "$rcat" "$fcat")")" \
            "$(aod_template_json_escape "$outcome")" \
            "$(aod_template_json_escape "$reason")" \
            "$(aod_template_json_escape "$status")")"
        aod_template_json_array_append body "$obj"
    done
    printf '[%s]' "$body"
}

# -----------------------------------------------------------------------------
# _aod_update_json_hidden_count <category>
# -----------------------------------------------------------------------------
# Emit the count of operations in <category> as JSON (`user` and `ignore` are
# reported as `{"hidden":N}` and `{"excluded":N}` respectively per the schema).
# -----------------------------------------------------------------------------
_aod_update_json_hidden_count() {
    local target_cat="$1"
    local field="$2"  # "hidden" or "excluded"
    local op path cat winning change action
    local n=0
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"
        if [ "$cat" = "$target_cat" ]; then
            n=$((n + 1))
        fi
    done
    printf '{"%s":%d}' "$field" "$n"
}

# -----------------------------------------------------------------------------
# _aod_update_total_upstream_files
# -----------------------------------------------------------------------------
_aod_update_total_upstream_files() {
    echo "${#UPDATE_OPERATIONS[@]}"
}

# -----------------------------------------------------------------------------
# _aod_update_render_operation_json <path> <category> <winning> <change_type>
#                                   <action>
# -----------------------------------------------------------------------------
# Emit a single `operations[]` element as a JSON object string. Fields per
# contracts/json-output-schema.md §operations[]. Optional fields (upstream_sha,
# local_sha, status, reason, placeholders_applied) are elided when not known.
# -----------------------------------------------------------------------------
_aod_update_render_operation_json() {
    local path="$1"
    local category="$2"
    local winning="$3"
    local change_type="$4"
    local action="$5"

    # Each value is escape-safe via aod_template_json_escape.
    local p_esc c_esc w_esc ct_esc a_esc status
    p_esc="$(aod_template_json_escape "$path")"
    c_esc="$(aod_template_json_escape "$category")"
    w_esc="$(aod_template_json_escape "$winning")"
    ct_esc="$(aod_template_json_escape "$change_type")"
    a_esc="$(aod_template_json_escape "$action")"

    # status field: "planned" for preview/dry-run output. Apply-time output
    # would rewrite this to "applied" etc., but current path only emits once
    # at preview time.
    if [ "$UPDATE_MODE" = "dry-run" ]; then
        status="planned"
    else
        # In apply mode, this JSON is emitted AFTER the apply phase so we use
        # "applied" for writes + "skipped" for skips + "protected" for user.
        case "$category:$action" in
            user:*)              status="protected" ;;
            *:skip|*:warn-and-skip) status="skipped" ;;
            *)                   status="applied" ;;
        esac
    fi

    printf '{"path":"%s","category":"%s","winning_entry":"%s","change_type":"%s","action":"%s","status":"%s"}' \
        "$p_esc" "$c_esc" "$w_esc" "$ct_esc" "$a_esc" "$status"
}

# -----------------------------------------------------------------------------
# _aod_update_render_manifest_drift_json
# -----------------------------------------------------------------------------
# Emit the `manifest_drift` object per schema. Currently P0 only populates
# `hash_changed` and empty transition arrays; richer drift analysis (entry-by-
# entry diff) is 129b scope.
# -----------------------------------------------------------------------------
_aod_update_render_manifest_drift_json() {
    local changed="false"
    if [ "$UPDATE_MANIFEST_DRIFT" = "1" ]; then
        changed="true"
    fi
    printf '{"hash_changed":%s,"user_to_owned_transitions":[],"user_to_personalized_transitions":[],"added_entries":0,"removed_entries":0,"category_changed_entries":0}' "$changed"
}

# -----------------------------------------------------------------------------
# _aod_update_render_summary_json
# -----------------------------------------------------------------------------
# Emit the `summary` object: total_upstream_files + counts_by_category.
# -----------------------------------------------------------------------------
_aod_update_render_summary_json() {
    local total owned_c per_c scaff_c merge_c user_c ignore_c
    total="$(_aod_update_total_upstream_files)"
    owned_c="$(_aod_update_json_counts_for_cat owned)"
    per_c="$(_aod_update_json_counts_for_cat personalized)"
    scaff_c="$(_aod_update_json_counts_for_cat scaffold)"
    merge_c="$(_aod_update_json_counts_for_cat merge)"
    user_c="$(_aod_update_json_hidden_count user hidden)"
    ignore_c="$(_aod_update_json_hidden_count ignore excluded)"
    printf '{"total_upstream_files":%d,"counts_by_category":{"owned":%s,"personalized":%s,"scaffold":%s,"merge":%s,"user":%s,"ignore":%s}}' \
        "$total" "$owned_c" "$per_c" "$scaff_c" "$merge_c" "$user_c" "$ignore_c"
}

# -----------------------------------------------------------------------------
# aod_update_render_json (T071)
# -----------------------------------------------------------------------------
# Emit the schema_version 1.1 JSON envelope per contracts/json-output-schema.md.
# One line, no pretty-printing. Written to stdout. No colors, no prompts, no
# progress bars. The `--json` flag selects this renderer over the human one.
#
# Uses template-json.sh helpers (aod_template_json_emit_envelope) with `@raw`
# sentinels for numeric/array/object values. String values pass through
# aod_template_json_escape inside _kv.
#
# Inputs (from module state populated by preflight/fetch/plan):
#   AOD_VERSION_*           — the "before" pin (version, sha, manifest_sha256, upstream_url)
#   UPDATE_NEW_TAG, SHA, MANIFEST_SHA   — the "after" pin
#   UPDATE_OPERATIONS       — populated by plan phase
#   UPDATE_MANIFEST_DRIFT   — 0 or 1
#   UPDATE_MODE             — "dry-run" or "apply" — determines `operation` field
#   UPDATE_START_TS         — ISO 8601 UTC when preflight completed
#
# Operation semantics (per contracts/json-output-schema.md):
#   - `operation: "dry-run"` when --dry-run is in effect
#   - `operation: "preview"` when preview is emitted before user decline or
#     before apply (we emit JSON at preview time in apply mode too so adopters
#     can see the plan before confirming)
#   - `operation: "apply"` when this JSON is rendered AFTER apply succeeds
# -----------------------------------------------------------------------------
aod_update_render_json() {
    local operation="${1:-preview}"
    local exit_code="${2:-0}"

    local end_ts duration started_epoch ended_epoch
    end_ts="$(_aod_update_iso_utc)"
    started_epoch="$(date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$UPDATE_START_TS" +%s 2>/dev/null || \
                     date -u -d "$UPDATE_START_TS" +%s 2>/dev/null || echo 0)"
    ended_epoch="$(date -u +%s)"
    if [ "$started_epoch" -gt 0 ]; then
        duration=$((ended_epoch - started_epoch))
    else
        duration=0
    fi

    # Build "before" object (pin state prior to run).
    local before_obj after_obj
    before_obj="$(printf '{"version":"%s","sha":"%s","manifest_sha256":"%s","upstream_url":"%s"}' \
        "$(aod_template_json_escape "${AOD_VERSION_VERSION:-}")" \
        "$(aod_template_json_escape "${AOD_VERSION_SHA:-}")" \
        "$(aod_template_json_escape "${AOD_VERSION_MANIFEST_SHA256:-}")" \
        "$(aod_template_json_escape "${AOD_VERSION_UPSTREAM_URL:-}")")"

    # Build "after" object. On dry-run / preview / decline, `after` equals `before`
    # (nothing was applied yet). On apply success, `after` reflects the fetched
    # target. We conservatively use the fetched target for both preview and
    # apply here; on abort the caller should set operation=preview with the
    # expectation that the consumer reads operation to decide.
    if [ "$operation" = "dry-run" ] || [ "$operation" = "preview" ]; then
        # For preview/dry-run, `after` is the PROSPECTIVE target — what the
        # apply would land on.
        after_obj="$(printf '{"version":"%s","sha":"%s","manifest_sha256":"%s"}' \
            "$(aod_template_json_escape "${UPDATE_NEW_TAG:-${AOD_VERSION_VERSION:-}}")" \
            "$(aod_template_json_escape "${UPDATE_NEW_SHA:-${AOD_VERSION_SHA:-}}")" \
            "$(aod_template_json_escape "${UPDATE_NEW_MANIFEST_SHA:-${AOD_VERSION_MANIFEST_SHA256:-}}")")"
    else
        # apply
        after_obj="$(printf '{"version":"%s","sha":"%s","manifest_sha256":"%s"}' \
            "$(aod_template_json_escape "${UPDATE_NEW_TAG:-${AOD_VERSION_VERSION:-}}")" \
            "$(aod_template_json_escape "${UPDATE_NEW_SHA:-${AOD_VERSION_SHA:-}}")" \
            "$(aod_template_json_escape "${UPDATE_NEW_MANIFEST_SHA:-${AOD_VERSION_MANIFEST_SHA256:-}}")")"
    fi

    # Build operations[] array — one object per UPDATE_OPERATIONS entry.
    local ops_body=""
    local op path category winning change_type action op_json
    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path category winning change_type action <<< "$op"
        op_json="$(_aod_update_render_operation_json "$path" "$category" "$winning" "$change_type" "$action")"
        aod_template_json_array_append ops_body "$op_json"
    done
    local ops_array="[${ops_body}]"

    # manifest_drift object
    local drift_obj summary_obj
    drift_obj="$(_aod_update_render_manifest_drift_json)"
    summary_obj="$(_aod_update_render_summary_json)"

    # warnings[]: one `models: <kind> <fields>` string per routed Model settings
    # event, in the routing table's order (FR-026). `changed` and `unlisted` never
    # appear; `custom` appears only when N > 0 (the build drops it at 0).
    _aod_update_models_build
    local warnings_array="[]"
    local errors_array="[]"
    local warn_body="" warn_line
    while IFS= read -r warn_line || [ -n "$warn_line" ]; do
        case "$warn_line" in
            "[models] "*) ;;
            *) continue ;;
        esac
        case "$warn_line" in
            "[models] changed "*|"[models] unlisted "*) continue ;;
        esac
        aod_template_json_array_append warn_body \
            "\"$(aod_template_json_escape "models: ${warn_line#"[models] "}")\""
    done <<EOF
$UPDATE_MODELS_ROUTED
EOF
    # Feature 225: the removal strings (library missing, API mismatch, newer list
    # format) follow the models strings, in the existing string shape (R-8).
    local rw
    for rw in ${UPDATE_RETIRED_WARNINGS[@]+"${UPDATE_RETIRED_WARNINGS[@]}"}; do
        aod_template_json_array_append warn_body "\"$(aod_template_json_escape "$rw")\""
    done
    if [ -n "$warn_body" ]; then
        warnings_array="[${warn_body}]"
    fi
    local removals_array
    removals_array="$(_aod_update_render_removals_json)"

    # Assemble via the envelope helper. Keys with @raw suffix emit value
    # literally (for numbers/arrays/objects).
    aod_template_json_emit_envelope \
        command         "aod.update" \
        operation       "$operation" \
        started_at      "${UPDATE_START_TS:-}" \
        ended_at        "$end_ts" \
        "duration_seconds@raw" "$duration" \
        "exit_code@raw"        "$exit_code" \
        "before@raw"           "$before_obj" \
        "after@raw"            "$after_obj" \
        "manifest_drift@raw"   "$drift_obj" \
        "summary@raw"          "$summary_obj" \
        "operations@raw"       "$ops_array" \
        "removals@raw"         "$removals_array" \
        "warnings@raw"         "$warnings_array" \
        "errors@raw"           "$errors_array"
}

# -----------------------------------------------------------------------------
# aod_update_preview — the dispatcher-facing preview entry point
# -----------------------------------------------------------------------------
# Chooses between JSON and human-readable renderers based on UPDATE_JSON.
# -----------------------------------------------------------------------------
aod_update_preview() {
    if [ "$UPDATE_JSON" = "1" ]; then
        local op
        if [ "$UPDATE_MODE" = "dry-run" ]; then
            op="dry-run"
        else
            op="preview"
        fi
        aod_update_render_json "$op" 0
    else
        aod_update_preview_human
    fi
}

# -----------------------------------------------------------------------------
# aod_update_confirm (T072)
# -----------------------------------------------------------------------------
# Interactive confirmation prompt. Returns 0 on approve, non-zero on decline.
#
# Call sites in the dispatcher ALREADY gate on `--yes` and `--dry-run` so this
# function only runs when a prompt is appropriate. It also handles:
#
#   - TTY detection for input source: prefers /dev/tty (so prompt works even
#     when stdin was consumed by a pipe); falls back to stdin.
#   - Strict y/Y-only acceptance per contract (anything else, including empty
#     reply, declines).
#   - No `${var^^}` / `${var,,}` (bash 3.2 incompat) — uses `case` directly.
#
# The dispatcher is responsible for verifying:
#   - --yes is absent
#   - --dry-run is absent
#   - CI env is not set (handled via UPDATE_MODE resolution in parse_flags)
# -----------------------------------------------------------------------------
aod_update_confirm() {
    # Prefer /dev/tty for prompt I/O — lets the prompt work even when the
    # caller piped stdin (e.g., `echo y | make update`).
    local tty_src
    if [ -r /dev/tty ]; then
        tty_src="/dev/tty"
    else
        tty_src=""
    fi

    printf 'Continue? [y/N] '
    local reply=""
    if [ -n "$tty_src" ]; then
        IFS= read -r reply < "$tty_src" || reply=""
    else
        IFS= read -r reply || reply=""
    fi

    # Strict case-insensitive y acceptance via `case` (bash 3.2 has no
    # ${var,,} case-lowering). Anything else → decline.
    case "$reply" in
        y|Y) return 0 ;;
        *)   return 1 ;;
    esac
}

# =============================================================================
# Apply phase (cli-contract.md steps 23-24)
# =============================================================================

# Apply sub-steps for feature 225 (plan §3). Each returns non-zero on failure and
# is called as `<step> || return $?` from aod_update_apply (D-18).

# -----------------------------------------------------------------------------
# Feature 225 apply helpers (plan §3, §0)
# -----------------------------------------------------------------------------

# TEST-ONLY race hooks (plan §3 "Race hooks", security brief item 13).
# _aod_update_test_hook <point> runs `sh -c "$AOD_UPDATE_TEST_HOOK_CMD"` once per
# run, for the first record that reaches the named point, when ALL of these hold:
#   - AOD_UPDATE_TEST_HOOK_AT equals <point> literally,
#   - AOD_UPDATE_TEST_HOOK_CMD is non-empty,
#   - BATS_TEST_FILENAME is non-empty (a test-only sentinel: no adopter shell
#     sets it, so the hook is inert in any real run).
# Otherwise it is a no-op with no side effects. The command sees
# AOD_UPDATE_TEST_PID (this shell's pid), AOD_UPDATE_TEST_RUN_DIR and
# AOD_UPDATE_TEST_PATH (the record's path). Its rc and output are ignored. It
# grants nothing the caller's own environment does not already allow.
# Points: before-removal-recheck, after-removal-recheck, after-removal-move,
# before-kept-move, after-case-temp-move.
# Companion stage hook (like AOD_UPDATE_TEST_FAIL_AT_STAGE=24 and =pin):
# AOD_UPDATE_TEST_FAIL_AT_STAGE=removal-1 fails apply right after the first
# successful removal.
UPDATE_TEST_HOOK_FIRED=0
UPDATE_TEST_CUR_PATH=""
_aod_update_test_hook() {
    local point="${1:-}"
    if [ "$UPDATE_TEST_HOOK_FIRED" = "1" ] \
       || [ -z "${BATS_TEST_FILENAME:-}" ] \
       || [ -z "${AOD_UPDATE_TEST_HOOK_CMD:-}" ] \
       || [ "${AOD_UPDATE_TEST_HOOK_AT:-}" != "$point" ]; then
        return 0
    fi
    UPDATE_TEST_HOOK_FIRED=1
    AOD_UPDATE_TEST_PID="$$" AOD_UPDATE_TEST_RUN_DIR="$UPDATE_RUN_DIR" \
        AOD_UPDATE_TEST_PATH="$UPDATE_TEST_CUR_PATH" \
        sh -c "$AOD_UPDATE_TEST_HOOK_CMD" </dev/null >/dev/null 2>&1 || true
    return 0
}

# _aod_update_apply_path_ok <rel>: the §0 assertions that precede every
# mv/ln/rm/rmdir on a computed path (FR-036, CP-W1 I-6, security item 6).
#   - <rel> is non-empty, not absolute, and has no `..` segment;
#   - the adopter root and the run dir are set and are not `/`;
#   - "$root/<rel>" lies under "$root/" and NOT under the run dir or the staging
#     root (AOD_UPDATE_TMP_DIR may point inside the tree).
# Return 0 when the path may be touched.
_aod_update_apply_path_ok() {
    local rel="${1:-}" abs
    case "$UPDATE_ADOPTER_ROOT" in ''|/) return 1 ;; esac
    case "$UPDATE_RUN_DIR" in ''|/) return 1 ;; esac
    case "$rel" in ''|/*|.|./*|*/.|*/./*|*//*|*/|..|../*|*/..|*/../*) return 1 ;; esac
    abs="$UPDATE_ADOPTER_ROOT/$rel"
    case "$abs" in "$UPDATE_ADOPTER_ROOT/"*) ;; *) return 1 ;; esac
    case "$abs/" in "$UPDATE_RUN_DIR/"*) return 1 ;; esac
    if [ -n "$UPDATE_STAGING_ROOT" ]; then
        case "$abs/" in "$UPDATE_STAGING_ROOT/"*) return 1 ;; esac
    fi
    return 0
}

# _aod_update_removal_set_status <index> <status>: replace the last field of one
# record. Main shell only, by index (plan §0).
_aod_update_removal_set_status() {
    local i="$1" st="$2" rec
    rec="${UPDATE_REMOVALS[$i]}"
    UPDATE_REMOVALS[$i]="${rec%${UPDATE_OP_SEP}*}${UPDATE_OP_SEP}${st}"
}

# _aod_update_mark_changed <index> <path>: the record changed since plan; set its
# status and print the skip line. The caller advances its own loop.
_aod_update_mark_changed() {
    _aod_update_removal_set_status "$1" "changed-since-plan"
    printf '[skip ] %s                 (changed-since-plan)\n' "$2"
}

# CP-W1 L-4: the one finalizer. Turns every still-`planned` actionable record
# (remove, case-normalize) into `not-applied`. Called from the JSON failure
# handler before the failure envelope is rendered, so a copy-loop failure (which
# returns before the removals run) or any record the run never reached is marked.
# Generic on purpose: only `planned` changes.
_aod_update_mark_not_applied() {
    local i=0 rec outcome status
    while [ "$i" -lt "${#UPDATE_REMOVALS[@]}" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        IFS="$UPDATE_OP_SEP" read -r _ _ _ outcome _ _ status <<< "$rec"
        if [ "$status" = "planned" ]; then
            case "$outcome" in
                remove|case-normalize) _aod_update_removal_set_status "$i" "not-applied" ;;
            esac
        fi
        i=$((i + 1))
    done
    return 0
}

# _aod_update_pending_prune <rel>: after <rel>'s bytes have left pending/ (moved
# on to removed/ or kept/, or restored to the tree), rmdir the now-empty parent
# directories under pending/. The cleanup counts an empty directory as an entry
# (R3-2), so leftovers would keep the run dir after a clean exit 0. rmdir never
# removes bytes; it stops at the first non-empty directory and never touches
# pending/ itself.
_aod_update_pending_prune() {
    local d
    d="$(dirname -- "${1:-.}")"
    while [ -n "$d" ] && [ "$d" != "." ] && [ "$d" != "/" ]; do
        rmdir -- "$UPDATE_RUN_DIR/pending/$d" 2>/dev/null || break
        d="$(dirname -- "$d")"
    done
    return 0
}

# _aod_update_apply_keep <index> <path> <q>: move the unverified or adopter-edited
# bytes at <q> (in pending/) to kept/<path> and set kept-in-quarantine. A failed
# move sets `failed` and returns 1 (R3-3): it never falls through to exit 0, and
# the bytes stay where they are.
_aod_update_apply_keep() {
    local i="$1" p="$2" q="$3" kq="$UPDATE_RUN_DIR/kept/$2"
    _aod_update_test_hook before-kept-move
    if ! _aod_update_apply_path_ok "$p" \
       || ! mkdir -p -- "$(dirname -- "$kq")" 2>/dev/null \
       || ! mv -- "$q" "$kq" 2>/dev/null; then
        _aod_update_removal_set_status "$i" "failed"
        printf '[fail ] %s                 (failed: could not move into kept/; the bytes remain at %s)\n' "$p" "$q"
        echo "[aod] ERROR: could not move $p into $UPDATE_RUN_DIR/kept; its bytes remain at $q." >&2
        return 1
    fi
    _aod_update_pending_prune "$p"
    _aod_update_removal_set_status "$i" "kept-in-quarantine"
    printf '[keep ] %s                 (kept-in-quarantine: %s)\n' "$p" "${kq#"$UPDATE_ADOPTER_ROOT"/}"
    return 0
}

# _aod_update_apply_removals (plan §3 Removals steps 1-5). Statuses are
# written by index into UPDATE_REMOVALS. Every command is checked explicitly:
# apply runs without errexit in JSON mode (D-18).
_aod_update_apply_removals() {
    local sep="$UPDATE_OP_SEP"
    local list="$UPDATE_UPSTREAM_DIR/.aod/retired-paths.txt"
    local n="${#UPDATE_REMOVALS[@]}"
    local i=0 rec p outcome status parsed="" prc=0 lp lcat lfps fps
    local abs q rq hash hrc leaf removed_count=0 any=0 ok

    # Anything to do? Only `remove` records still `planned`.
    while [ "$i" -lt "$n" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        IFS="$sep" read -r _ _ _ outcome _ _ status <<< "$rec"
        if [ "$outcome" = "remove" ] && [ "$status" = "planned" ]; then
            any=1
            break
        fi
        i=$((i + 1))
    done
    if [ "$any" -eq 0 ]; then
        return 0
    fi

    # Fingerprints come from the fetched list again (never from the plan-time
    # hash). The list is unchanged since plan, so this cannot newly halt; if it
    # does, nothing has been touched yet.
    parsed="$(aod_retired_parse "$list")" || prc=$?
    if [ "$prc" -ne 0 ]; then
        echo "[aod] ERROR: could not re-read the retired-path list in apply (rc=$prc); no file was changed." >&2
        return 1
    fi

    i=0
    while [ "$i" -lt "$n" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        IFS="$sep" read -r p _ _ outcome _ _ status <<< "$rec"
        if [ "$outcome" != "remove" ] || [ "$status" != "planned" ]; then
            i=$((i + 1))
            continue
        fi
        abs="$UPDATE_ADOPTER_ROOT/$p"
        q="$UPDATE_RUN_DIR/pending/$p"
        UPDATE_TEST_CUR_PATH="$p"

        _aod_update_test_hook before-removal-recheck

        # Step 1: assert the path, then re-run rows 3 and 4 and parent
        # writability on the live path (security item 6, requirement 2).
        if ! _aod_update_apply_path_ok "$p"; then
            echo "[aod] ERROR: refusing to touch unsafe removal path: $p" >&2
            _aod_update_removal_set_status "$i" "failed"
            return 1
        fi
        ok=1
        if aod_retired_is_guarded "$p" USER_OWNED_GUARD RETIRED_INTERNAL_DENY; then
            ok=0
        elif [ ! -f "$abs" ] || [ -L "$abs" ] \
             || ! aod_retired_ancestors_ok "$UPDATE_ADOPTER_ROOT" "$p"; then
            ok=0
        elif ! _aod_update_removals_parent_writable "$p" "$UPDATE_ADOPTER_ROOT"; then
            ok=0
        fi
        if [ "$ok" -eq 0 ]; then
            _aod_update_mark_changed "$i" "$p"
            i=$((i + 1))
            continue
        fi

        _aod_update_test_hook after-removal-recheck

        # Step 2: move to pending/ (unverified staging, F-01). pending/ is never
        # reaped; removed/ only ever receives fingerprint-verified bytes.
        if ! mkdir -p -- "$(dirname -- "$q")" 2>/dev/null \
           || ! mv -- "$abs" "$q" 2>/dev/null; then
            _aod_update_pending_prune "$p"
            _aod_update_removal_set_status "$i" "failed"
            printf '[fail ] %s                 (failed: could not move to quarantine)\n' "$p"
            echo "[aod] ERROR: could not move $p into $UPDATE_RUN_DIR/pending." >&2
            return 1
        fi

        _aod_update_test_hook after-removal-move

        # Step 3: type check, so a FIFO is never hashed while the lock is held (A8).
        if [ ! -f "$q" ] || [ -L "$q" ]; then
            _aod_update_apply_keep "$i" "$p" "$q" || return 1
            i=$((i + 1))
            continue
        fi

        # Step 4: hash the quarantined bytes now (never the plan-time hash).
        fps=""
        while IFS="$sep" read -r lp lcat lfps; do
            if [ "$lp" = "$p" ]; then
                fps="$lfps"
                break
            fi
        done <<< "$parsed"
        hrc=0
        hash="$(aod_retired_sha256_file "$q")" || hrc=$?
        if [ "$hrc" -eq 0 ] && [ -n "$fps" ] && aod_retired_fp_match "$hash" "$fps"; then
            rq="$UPDATE_RUN_DIR/removed/$p"
            if ! mkdir -p -- "$(dirname -- "$rq")" 2>/dev/null \
               || ! mv -- "$q" "$rq" 2>/dev/null; then
                _aod_update_removal_set_status "$i" "failed"
                printf '[fail ] %s                 (failed: could not move to removed/; the bytes remain at %s)\n' "$p" "$q"
                echo "[aod] ERROR: could not move $p from pending/ to removed/; its bytes remain at $q." >&2
                return 1
            fi
            _aod_update_pending_prune "$p"
            _aod_update_removal_set_status "$i" "removed"
            printf '[apply] %s                 (remove → quarantine)\n' "$p"
            removed_count=$((removed_count + 1))
            if [ "$removed_count" -eq 1 ] && [ "${AOD_UPDATE_TEST_FAIL_AT_STAGE:-}" = "removal-1" ]; then
                echo "[aod] ERROR: TEST-ONLY removal-1 failure injection (AOD_UPDATE_TEST_FAIL_AT_STAGE=removal-1); version pin NOT advanced." >&2
                return 1
            fi
            i=$((i + 1))
            continue
        fi

        # Step 5: mismatch or hash failure. Restore with ln (never clobbers a
        # file; -n so a symlink-to-directory is not followed), then require
        # -ef: ln links INTO a directory recreated meanwhile (N-2, D-15).
        if ln -n -- "$q" "$abs" 2>/dev/null; then
            if [ "$abs" -ef "$q" ]; then
                _aod_update_mark_changed "$i" "$p"
                if rm -f -- "${q:?}" 2>/dev/null; then
                    _aod_update_pending_prune "$p"
                else
                    # R3T-5: restored in place; a harmless extra hardlink stays.
                    printf '[note ] %s                 (restored; an extra hardlink stays at %s. Delete it once you have checked it)\n' "$p" "$q"
                fi
            else
                # The link landed inside a recreated directory. Leave the stray
                # (it holds the adopter's bytes), report it, keep q.
                leaf="${p##*/}"
                printf '[note ] %s/%s                 (stray link: a directory appeared at %s during apply)\n' "$p" "$leaf" "$p"
                _aod_update_apply_keep "$i" "$p" "$q" || return 1
            fi
        else
            _aod_update_apply_keep "$i" "$p" "$q" || return 1
        fi
        i=$((i + 1))
    done
    UPDATE_TEST_CUR_PATH=""
    return 0
}

# _aod_update_apply_prune (plan §3 Prune). For each `removed` record,
# deepest first, walk up from the parent directory and rmdir. Stop at: the root;
# a symlinked directory (or a symlinked ancestor); a folded prefix of any folded
# live upstream path (fail-closed: an unreadable fold index stops too); the first
# failing rmdir. rmdir never gets a trailing slash.
_aod_update_apply_prune() {
    local sep="$UPDATE_OP_SEP"
    local i=0 n="${#UPDATE_REMOVALS[@]}" rec p status
    local lines="" depth dir fdir live

    if [ "$n" -eq 0 ]; then
        return 0
    fi
    while [ "$i" -lt "$n" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        i=$((i + 1))
        IFS="$sep" read -r p _ _ _ _ _ status <<< "$rec"
        if [ "$status" != "removed" ]; then
            continue
        fi
        # depth = number of slashes in the path
        depth="$(printf '%s' "$p" | LC_ALL=C tr -cd '/' | LC_ALL=C wc -c | tr -d ' ')"
        lines="${lines}${depth}${sep}${p}
"
    done
    if [ -z "$lines" ]; then
        return 0
    fi
    lines="$(printf '%s' "$lines" | LC_ALL=C sort -t "$sep" -k1,1nr)" || return 0

    while IFS="$sep" read -r _ p; do
        if [ -z "$p" ]; then
            continue
        fi
        dir="$(aod_retired_parent "$p")"
        while :; do
            # 1. the repo root (parent "." or empty)
            case "$dir" in ''|.) break ;; esac
            if ! _aod_update_apply_path_ok "$dir"; then
                break
            fi
            # 2. a symlinked directory, or a symlinked ancestor below the root
            if [ -L "$UPDATE_ADOPTER_ROOT/$dir" ] \
               || ! aod_retired_ancestors_ok "$UPDATE_ADOPTER_ROOT" "$dir"; then
                break
            fi
            # 3. a folded prefix of any folded live upstream path (A18)
            fdir="$(aod_retired_fold "$dir")" || break
            live="$(_aod_update_removals_fold_find prefix "$fdir/" 2>/dev/null)" || break
            if [ -n "$live" ]; then
                break
            fi
            # 4. rmdir, and stop at the first failure
            if ! rmdir -- "${UPDATE_ADOPTER_ROOT:?}/${dir:?}" 2>/dev/null; then
                break
            fi
            printf '[apply] %s/                 (pruned)\n' "$dir"
            dir="$(aod_retired_parent "$dir")"
        done
    done <<< "$lines"
    return 0
}

# _aod_update_case_fail <index> <old> <tmp> <detail>: record a case-normalize
# failure (status `failed`) and print the report. The temp path is always named.
_aod_update_case_fail() {
    _aod_update_removal_set_status "$1" "failed"
    printf '[fail ] %s                 (failed: %s; temp name %s)\n' "$2" "$4" "$3"
    _aod_update_case_err "[aod] ERROR: case rename of $2 failed: $4. Temp name: $3."
}

# _aod_update_case_err <line>: a case-normalize error line for the human. Human
# mode: stderr, as every other apply ERROR. --json mode: apply's stdout and
# stderr are /dev/null, so the line goes to fd 9 (the terminal's stderr) instead,
# otherwise the .aod-case.<hex> temp path holding the adopter's bytes would never
# be shown (CP-W3 M-1). One path per mode, so the line never prints twice.
_aod_update_case_err() {
    if [ "$UPDATE_JSON" = "1" ]; then
        _aod_update_hint "$1"
    else
        echo "$1" >&2
    fi
}

# _aod_update_apply_case_normalize (plan §3 Case normalize steps 1-6).
# Statuses are written by index. A case-only rename goes through a temp name in
# the same directory (atomic, same filesystem) and never unlinks. Every command
# is checked explicitly (apply runs without errexit in JSON mode, D-18).
#   old = the retired spelling (record field 1), new = the live upstream path
#   (field 6). Both are asserted, guard-checked and symlink-checked; neither is
#   ever renamed onto or from a guarded path (security-review item 5).
_aod_update_apply_case_normalize() {
    local n="${#UPDATE_REMOVALS[@]}" i=0 rec p cand outcome status
    local par cpar oleaf nleaf tmp tmpleaf abs_old abs_new abs_tmp
    local has_old has_new ok why

    while [ "$i" -lt "$n" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        IFS="$UPDATE_OP_SEP" read -r p _ _ outcome _ cand status <<< "$rec"
        if [ "$outcome" != "case-normalize" ] || [ "$status" != "planned" ]; then
            i=$((i + 1))
            continue
        fi
        UPDATE_TEST_CUR_PATH="$p"

        # Both spellings: path assertion first, then re-run row 3 (guard list,
        # internal deny set, any `.git` segment) and the row 4 ancestor walk.
        if ! _aod_update_apply_path_ok "$p" || ! _aod_update_apply_path_ok "$cand"; then
            echo "[aod] ERROR: refusing to touch unsafe case-rename path: $p -> $cand" >&2
            _aod_update_removal_set_status "$i" "failed"
            return 1
        fi
        par="$(aod_retired_parent "$p")"
        cpar="$(aod_retired_parent "$cand")"
        oleaf="${p##*/}"
        nleaf="${cand##*/}"
        abs_old="$UPDATE_ADOPTER_ROOT/$p"
        abs_new="$UPDATE_ADOPTER_ROOT/$cand"

        ok=1
        if aod_retired_is_guarded "$p" USER_OWNED_GUARD RETIRED_INTERNAL_DENY \
           || aod_retired_is_guarded "$cand" USER_OWNED_GUARD RETIRED_INTERNAL_DENY; then
            ok=0
        elif ! aod_retired_ancestors_ok "$UPDATE_ADOPTER_ROOT" "$p" \
             || ! aod_retired_ancestors_ok "$UPDATE_ADOPTER_ROOT" "$cand"; then
            ok=0
        fi
        # Step 3 (N-1, R3-1): byte-equal parents, both from aod_retired_parent.
        if [ "$ok" -eq 1 ] && [ "$par" != "$cpar" ]; then
            ok=0
        fi
        if [ "$ok" -eq 1 ] \
           && ! _aod_update_removals_parent_writable "$p" "$UPDATE_ADOPTER_ROOT"; then
            ok=0
        fi

        # Step 1: re-read the on-disk leaf now that the copies have run (N3).
        has_old=0
        has_new=0
        if aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$oleaf"; then has_old=1; fi
        if aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$nleaf"; then has_new=1; fi

        # Step 2: the leaf already has the live spelling. A reported no-op.
        if [ "$ok" -eq 1 ] && [ "$has_new" -eq 1 ] && [ "$has_old" -eq 0 ] \
           && [ -f "$abs_new" ] && [ ! -L "$abs_new" ]; then
            _aod_update_removal_set_status "$i" "no-op"
            printf '[apply] %s → %s  (case rename: already correct)\n' "$p" "$nleaf"
            i=$((i + 1))
            continue
        fi

        # Step 3: the old spelling must be the single on-disk name, a regular
        # file (never a symlink), the same file as the live counterpart, and the
        # live exact leaf must be absent.
        if [ "$ok" -eq 1 ] && { [ "$has_old" -ne 1 ] || [ "$has_new" -ne 0 ] \
             || [ ! -f "$abs_old" ] || [ -L "$abs_old" ] || [ -L "$abs_new" ] \
             || [ ! "$abs_old" -ef "$abs_new" ]; }; then
            ok=0
        fi
        if [ "$ok" -eq 0 ]; then
            _aod_update_mark_changed "$i" "$p"
            i=$((i + 1))
            continue
        fi

        # Step 4: move to a temp name in the same directory, after asserting the
        # name is free (no clobber). mv -n plus the post-check closes the window
        # between the assertion and the move.
        tmpleaf=".aod-case.$(_aod_update_random_hex)"
        if [ "$par" = "." ]; then
            tmp="$tmpleaf"
        else
            tmp="$par/$tmpleaf"
        fi
        abs_tmp="$UPDATE_ADOPTER_ROOT/$tmp"
        if ! _aod_update_apply_path_ok "$tmp" || [ -e "$abs_tmp" ] || [ -L "$abs_tmp" ]; then
            _aod_update_mark_changed "$i" "$p"
            i=$((i + 1))
            continue
        fi
        if ! mv -n -- "$abs_old" "$abs_tmp" 2>/dev/null \
           || [ ! -f "$abs_tmp" ] || [ -L "$abs_tmp" ] \
           || aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$oleaf"; then
            if [ ! -e "$abs_tmp" ] && [ ! -L "$abs_tmp" ] \
               && aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$oleaf"; then
                # Nothing moved (mv refused): the old name is intact.
                _aod_update_removal_set_status "$i" "failed"
                printf '[fail ] %s                 (failed: could not move to a temporary name)\n' "$p"
                _aod_update_case_err "[aod] ERROR: could not rename $p to a temporary name; nothing was changed."
                return 1
            fi
            _aod_update_case_fail "$i" "$p" "$tmp" "unexpected state after the move to the temporary name; check the temp name for your bytes"
            return 1
        fi

        UPDATE_CASE_INFLIGHT_OLD="$p"
        UPDATE_CASE_INFLIGHT_TMP="$tmp"
        _aod_update_test_hook after-case-temp-move

        # Step 5: assert the live leaf is free (not -e, not -L, not listed), then
        # take the new name with ln (a hard link): link(2) is atomic and fails
        # with EEXIST on any squatter, so a squatter is never overwritten, the same
        # primitive step 6 uses. On a case-insensitive FS the old name was freed in
        # step 4, so the link works. Only when the link itself fails AND nothing is
        # at the new name (a filesystem without hard links: EPERM/EXDEV-style) does
        # it fall back to mv -n, which is fail-closed but not atomic: BSD/macOS mv
        # -n is an lstat followed by rename(2), so a squatter created inside that
        # microsecond window could be replaced. The post-checks below catch every
        # outcome except that replaced squatter.
        why=""
        if [ -e "$abs_new" ] || [ -L "$abs_new" ] \
           || aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$nleaf"; then
            why="a file appeared at the new name during apply"
        elif ln -n -- "$abs_tmp" "$abs_new" 2>/dev/null; then
            if [ "$abs_new" -ef "$abs_tmp" ] && [ -f "$abs_new" ] && [ ! -L "$abs_new" ]; then
                if ! rm -f -- "${abs_tmp:?}" 2>/dev/null \
                   || [ -e "$abs_tmp" ] || [ -L "$abs_tmp" ]; then
                    why="the new name was linked but the temp link could not be removed"
                fi
            else
                # A directory appeared at the new name: the link landed inside it.
                why="a directory appeared at the new name during apply"
            fi
        elif [ -e "$abs_new" ] || [ -L "$abs_new" ] \
             || aod_retired_dir_has_leaf "$UPDATE_ADOPTER_ROOT/$par" "$nleaf"; then
            why="a file appeared at the new name during apply"
        elif ! mv -n -- "$abs_tmp" "$abs_new" 2>/dev/null \
             || [ -e "$abs_tmp" ] || [ -L "$abs_tmp" ] \
             || [ ! -f "$abs_new" ] || [ -L "$abs_new" ]; then
            why="could not move onto the new name"
        fi
        UPDATE_CASE_INFLIGHT_OLD=""
        UPDATE_CASE_INFLIGHT_TMP=""
        if [ -z "$why" ]; then
            _aod_update_removal_set_status "$i" "renamed"
            printf '[apply] %s → %s  (case rename)\n' "$p" "$nleaf"
            i=$((i + 1))
            continue
        fi

        # Step 6: restore the old name. ln is atomic and refuses an existing file;
        # a directory at the old name is not refused (ln links INTO it), so
        # require -ef before removing the temp name (N-2).
        if [ -f "$abs_tmp" ] && [ ! -L "$abs_tmp" ]; then
            if ln -n -- "$abs_tmp" "$abs_old" 2>/dev/null; then
                if [ "$abs_old" -ef "$abs_tmp" ]; then
                    if rm -f -- "${abs_tmp:?}" 2>/dev/null; then
                        _aod_update_removal_set_status "$i" "failed"
                        printf '[fail ] %s                 (failed: %s; the old name was restored; temp name was %s)\n' "$p" "$why" "$tmp"
                        _aod_update_case_err "[aod] ERROR: case rename of $p failed ($why); the old name was restored. Temp name used: $tmp."
                    else
                        _aod_update_case_fail "$i" "$p" "$tmp" "$why; the old name was restored but the temp link could not be removed. Delete it once you have checked it"
                    fi
                    return 1
                fi
                # The link landed inside a directory at the old name. Leave the
                # stray (it holds the adopter's bytes) and the temp name.
                printf '[note ] %s/%s                 (stray link: a directory appeared at %s during apply)\n' "$p" "$tmpleaf" "$p"
                # --json: the stdout line above is discarded; show it on fd 9 too (M-1).
                if [ "$UPDATE_JSON" = "1" ]; then
                    _aod_update_hint "[note ] $p/$tmpleaf                 (stray link: a directory appeared at $p during apply)"
                fi
                _aod_update_case_fail "$i" "$p" "$tmp" "$why; the old name is occupied by a directory"
                return 1
            fi
            _aod_update_case_fail "$i" "$p" "$tmp" "$why; the old name could not be restored. Your file is at the temp name"
            return 1
        fi
        _aod_update_case_fail "$i" "$p" "$tmp" "$why; the temp name is not a regular file, nothing was removed"
        return 1
    done
    UPDATE_TEST_CUR_PATH=""
    return 0
}

# _aod_update_print_index_hint (plan §3 Index hint, FR-021). After the pin,
# for each case-normalize record that ended `renamed` or `no-op`: when the
# adopter is a git repo whose index lists the OLD spelling (an exact match in
# `git ls-files -z`), print the two-step `git mv` command. Read-only: the index is
# never written. A non-git adopter prints nothing. Paths are quoted by printf %q.
_aod_update_print_index_hint() {
    local i=0 n="${#UPDATE_REMOVALS[@]}" rec p cand status outcome tracked="" printed=0 hrc

    while [ "$i" -lt "$n" ]; do
        rec="${UPDATE_REMOVALS[$i]}"
        i=$((i + 1))
        IFS="$UPDATE_OP_SEP" read -r p _ _ outcome _ cand status <<< "$rec"
        if [ "$outcome" != "case-normalize" ]; then
            continue
        fi
        case "$status" in renamed|no-op) ;; *) continue ;; esac
        if [ -z "$tracked" ]; then
            tracked="$(git -C "$UPDATE_ADOPTER_ROOT" ls-files -z 2>/dev/null | tr '\0' '\n')" || tracked=""
            if [ -z "$tracked" ]; then
                return 0
            fi
        fi
        hrc=0
        # Here-string, not a pipe: with `grep -q` on the right of a pipe, an early match
        # SIGPIPEs the writer on a large index and pipefail reads that as "not tracked"
        # (T039 L-9).
        grep -F -x -q -e "$p" <<< "$tracked" || hrc=$?
        if [ "$hrc" -ne 0 ]; then
            continue
        fi
        if [ "$printed" -eq 0 ]; then
            printf '[note ] Your git index still lists the old name. To record the rename in git:\n'
            printed=1
        fi
        printf '        git mv %s %s\n' "$(printf '%q' "$p")" "$(printf '%q' "$p.tmp")"
        printf '        git mv %s %s\n' "$(printf '%q' "$p.tmp")" "$(printf '%q' "$cand")"
    done
    return 0
}

# TEST-ONLY (AOD_UPDATE_TEST_FAIL_AT_STAGE=pin): stands in for
# aod_template_write_version_file and fails with rc 3, so the real rc capture in
# the pin block (N-3) is exercised.
_aod_update_test_pin_stub() { return 3; }

# aod_update_apply is RETURN-BASED (D-18): it never calls `exit`. Every failure
# is `return <rc>` so that, in JSON mode, the caller (`aod_update_apply >/dev/null
# 2>&1 || {...}`) reaches the failure-envelope renderer. In JSON mode apply runs
# on the left of `||`, where `set -e` is off, so nothing in here may rely on
# errexit: every command is checked explicitly. Human mode calls it plainly, and
# errexit then ends the run with apply's rc.
aod_update_apply() {
    local op path cat winning change action
    local applied_count=0

    for op in "${UPDATE_OPERATIONS[@]}"; do
        IFS="$UPDATE_OP_SEP" read -r path cat winning change action <<< "$op"

        case "$action" in
            copy|substitute)
                local staged="$UPDATE_STAGED_DIR/$path"
                local target="$UPDATE_ADOPTER_ROOT/$path"
                local target_parent
                target_parent="$(dirname "$target")"
                if ! mkdir -p "$target_parent" 2>/dev/null; then
                    echo "[aod] ERROR: could not create parent dir: $target_parent" >&2
                    return 1
                fi
                if ! mv "$staged" "$target" 2>/dev/null; then
                    echo "[aod] ERROR: atomic rename failed: $staged → $target" >&2
                    return 1
                fi
                case "$action" in
                    copy)
                        printf '[apply] %s                 (copy)\n' "$path"
                        ;;
                    substitute)
                        printf '[apply] %s                 (substitute)\n' "$path"
                        ;;
                esac
                applied_count=$((applied_count + 1))
                ;;
            warn-and-skip)
                # Already logged in stage phase.
                : ;;
            skip)
                : ;;
        esac
    done

    # Feature 225 sub-steps, between the copy loop and the pin (plan §3): removals
    # to quarantine, case normalization, then prune.
    _aod_update_apply_removals || return $?
    _aod_update_apply_case_normalize || return $?
    _aod_update_apply_prune || return $?

    # TEST-ONLY injection point for partial-failure integration test (T054).
    # Gated behind AOD_UPDATE_TEST_FAIL_AT_STAGE=24 env var — unset in all
    # production paths. When set, emits a synthetic failure AT the stage-24
    # boundary (after all stage-23 copies succeeded, before version-file write)
    # to exercise §Failure semantics invariants: staging preserved, version
    # pin unchanged, lock released.
    if [ "${AOD_UPDATE_TEST_FAIL_AT_STAGE:-}" = "24" ]; then
        echo "[aod] ERROR: TEST-ONLY stage-24 failure injection (AOD_UPDATE_TEST_FAIL_AT_STAGE=24). Applied $applied_count file(s); version pin NOT advanced." >&2
        return 1
    fi

    # Write new version file (LAST). This is the commit point.
    local version_file="$UPDATE_ADOPTER_ROOT/.aod/aod-kit-version"
    local new_url="${UPDATE_UPSTREAM_URL_OVERRIDE:-$AOD_VERSION_UPSTREAM_URL}"
    local now
    now="$(_aod_update_iso_utc)"

    # N-3: capture the REAL status. Inside `if ! cmd; then`, `$?` is the status of
    # the `!` (0), so a failed pin write used to report success. Here the status is
    # taken from the command itself, and the failure is returned, not swallowed.
    # AOD_UPDATE_TEST_FAIL_AT_STAGE=pin swaps in a stub that returns 3.
    local pin_rc=0
    if [ "${AOD_UPDATE_TEST_FAIL_AT_STAGE:-}" = "pin" ]; then
        _aod_update_test_pin_stub || pin_rc=$?
    else
        aod_template_write_version_file \
                "$version_file" \
                "${UPDATE_NEW_TAG:-$AOD_VERSION_VERSION}" \
                "$UPDATE_NEW_SHA" \
                "$now" \
                "$new_url" \
                "$UPDATE_NEW_MANIFEST_SHA" || pin_rc=$?
    fi
    if [ "$pin_rc" -ne 0 ]; then
        echo "[aod] ERROR: failed to write version file (rc=$pin_rc). Applied $applied_count file(s); version pin NOT advanced." >&2
        # L-3: a rename already happened and the rerun has no record of it, so the
        # git mv hint would be lost. Print it now, on fd 9 (apply's stdout is
        # /dev/null in --json mode). The success path prints it once, below.
        _aod_update_print_index_hint 2>/dev/null >&9 || true
        return "$pin_rc"
    fi

    printf '[apply] %s                 (atomic write)\n' ".aod/aod-kit-version"
    # W-1 (FR-021): in --json mode apply's stdout is /dev/null, so the hint goes to
    # fd 9 like the L-3 pin-failure path above. One path per mode: never printed twice.
    if [ "$UPDATE_JSON" = "1" ]; then
        _aod_update_print_index_hint 2>/dev/null >&9 || true
    else
        _aod_update_print_index_hint
    fi
    return 0
}

# =============================================================================
# Dispatcher
# =============================================================================

aod_update_main() {
    # Hint fd (N-4): duplicate the terminal's stderr to fd 9 before any other
    # work, so restore hints and kept-path notes (>&9) still reach the terminal
    # while a later `>/dev/null 2>&1` redirect (JSON apply) is active.
    exec 9>&2

    aod_update_parse_flags "$@"

    aod_update_preflight

    # Register traps AFTER preflight succeeds (so we have sane state).
    # A signal becomes an exit with status 128+n (D-13), so the single EXIT trap
    # sees the real status: the run dir (quarantine, kept/, pending/) is
    # preserved for forensics and GC like any failure, and the lock is still
    # released. HUP (terminal/SSH disconnect) and PIPE (output piped to
    # `head`/a pager that closes early) are included. SIGKILL still cannot be
    # trapped: the startup GC sweep (aod_update_gc_staging) and the dead-PID
    # lock reclaim are the backstops for whatever a kill leaves behind (#198,
    # kit#11). A trap runs once the foreground child (a hook's `sh -c`) returns.
    trap 'exit 130' INT
    trap 'exit 143' TERM
    trap 'exit 129' HUP
    trap 'exit 141' PIPE
    trap 'aod_update_cleanup_on_exit' EXIT

    # Dry-run never writes outside its own UUID staging dir, so it does not need
    # the cross-process lock. Keeping the read-only preview lock-free is also
    # defense-in-depth: even with PIPE now trapped, an untrappable SIGKILL during
    # a piped preview would otherwise orphan the lock. A leaked lock is recovered
    # next run anyway (dead-PID reclaim), but a dry-run should never have taken
    # one in the first place (#189).
    if [ "$UPDATE_MODE" != "dry-run" ]; then
        aod_update_acquire_lock
    fi

    # Startup GC: reap orphaned run dirs from past failed/killed runs. Runs AFTER
    # the lock so apply-mode losers exit 2 immediately (tight contention, exactly
    # one winner per SC-007) and the winner sweeps exclusively (no rm-race). For
    # dry-run there is no lock, but dry-runs do not race for one. UPDATE_UUID is
    # set by now, so the sweep correctly excludes this run's own dir. This is the
    # only reliable reaper for SIGKILL orphans — see aod_update_gc_staging.
    aod_update_gc_staging

    # TEST-ONLY injection point for lock-contention integration test (T053).
    # Gated behind AOD_UPDATE_TEST_STALL_AFTER_LOCK env var (secs as integer)
    # — unset in all production paths. When set, holds the lock for N seconds
    # so concurrent invocations deterministically observe the held lock.
    if [ -n "${AOD_UPDATE_TEST_STALL_AFTER_LOCK:-}" ]; then
        sleep "$AOD_UPDATE_TEST_STALL_AFTER_LOCK"
    fi

    aod_update_fetch
    aod_update_personalize_upstream
    aod_update_plan
    aod_update_plan_removals
    aod_update_validate
    aod_update_stage

    # In JSON mode, the preview is the ENTIRE stdout product — emit it in
    # apply-or-dry-run mode. Apply mode re-emits JSON (with operation="apply")
    # after apply completes; the preview call here emits operation="preview".
    local writes
    writes="$(_aod_update_count_writes)"

    if [ "$UPDATE_JSON" = "1" ]; then
        # JSON mode: emit a single JSON line describing the planned changes
        # (dry-run or preview). For --dry-run we emit and exit; for apply
        # mode we still emit the preview JSON, then (silently — no prompt)
        # short-circuit apply when writes==0 OR skip-prompt when --yes.
        # Prompts are unavailable in --json mode: adopters must pair --json
        # with --yes or --dry-run per cli-contract.md.
        aod_update_preview

        if [ "$UPDATE_MODE" = "dry-run" ]; then
            exit 0
        fi
        if [ "$writes" = "0" ]; then
            exit 0
        fi
        # JSON + apply: must have --yes (otherwise we can't prompt in JSON
        # mode). If --yes was not passed, we already fell back to dry-run
        # via stdin-non-TTY rule in parse_flags (when stdin is not a TTY).
        # Belt-and-suspenders: refuse to prompt in JSON mode.
        if [ "$UPDATE_YES" != "1" ]; then
            # Fall back to dry-run behavior.
            exit 0
        fi
        # aod_update_apply returns instead of exiting (D-18), so a failure reaches
        # this handler and the failure envelope is rendered. `$?` is apply's rc.
        aod_update_apply >/dev/null 2>&1 || {
            local rc=$?
            # CP-W1 L-4: records the failed run never reached are `not-applied`.
            _aod_update_mark_not_applied
            aod_update_render_json "apply" "$rc"
            exit "$rc"
        }
        aod_update_render_json "apply" 0
        exit 0
    fi

    # Human-readable flow.
    aod_update_preview

    if [ "$UPDATE_MODE" = "dry-run" ]; then
        # Dry-run: clean staging (trap handles), exit 0.
        echo "[done ] Dry-run complete; no files written."
        exit 0
    fi

    if [ "$writes" = "0" ]; then
        # Nothing to apply — don't churn version pin.
        echo "[done ] Already up to date$(_aod_update_custom_suffix); nothing to apply."
        exit 0
    fi

    # Confirm before apply unless --yes or explicit CI automation.
    if [ "$UPDATE_YES" != "1" ]; then
        if ! aod_update_confirm; then
            echo "[abort] User declined. Staging cleaned." >&2
            exit 10
        fi
    fi

    # Plain call: under `set -e` a non-zero return ends the run with apply's rc
    # (aod_update_apply is return-based, D-18).
    aod_update_apply

    # D2 is past tense, so it prints only once the apply has returned 0. A failed
    # apply returns non-zero, errexit ends the run, and this line is never reached.
    if [ "$UPDATE_MODELS_D2_PENDING" = "1" ]; then
        echo "This update applied aod.models.yaml's value. To go back to the agent file's value: /aod.models set <agent> <key> <value>."
    fi

    local end_ts duration
    end_ts="$(date -u +%s)"
    local start_epoch
    start_epoch="$(date -u -j -f '%Y-%m-%dT%H:%M:%SZ' "$UPDATE_START_TS" +%s 2>/dev/null || \
                   date -u -d "$UPDATE_START_TS" +%s 2>/dev/null || echo "$end_ts")"
    duration=$((end_ts - start_epoch))

    echo "[done ] Update complete in ${duration}s."
}

# =============================================================================
# Feature 134 subcommand dispatch (--bootstrap, --check-placeholders)
# =============================================================================
# Per FR-001, scripts/update.sh recognizes two additional subcommand entry
# points that are routed to dedicated library modules BEFORE the main F129
# update pipeline runs.
#
# Mutual exclusivity (FR-001):
#   - --bootstrap and --check-placeholders cannot appear together
#   - Neither can be combined with --dry-run / --apply / --json (which are
#     flags of the existing `make update` pipeline, not these subcommands)
#
# Violations exit 1 with a specific stderr message naming the conflicting
# flags. All other flag parsing (including --yes, --upstream-url=<url>) is
# delegated to the subcommand module's own parser.
#
# See: specs/134-update-bootstrap-placeholder-migration/contracts/cli-contract.md
# -----------------------------------------------------------------------------

aod_update_feature134_dispatch() {
    # Scan caller-forwarded args for the four flag classes we care about.
    # This is a pre-scan: it does NOT consume the args; the subcommand's
    # own parser (or aod_update_parse_flags for the default path) handles
    # that.
    local has_bootstrap=0
    local has_check_placeholders=0
    local has_dry_run=0
    local has_apply=0
    local has_json=0

    local arg
    for arg in "$@"; do
        case "$arg" in
            --bootstrap)               has_bootstrap=1 ;;
            --check-placeholders)      has_check_placeholders=1 ;;
            --dry-run|-n)              has_dry_run=1 ;;
            --apply)                   has_apply=1 ;;
            --json)                    has_json=1 ;;
        esac
    done

    # If neither subcommand flag present, fall through to the default F129
    # update pipeline (aod_update_main).
    if [ "$has_bootstrap" -eq 0 ] && [ "$has_check_placeholders" -eq 0 ]; then
        return 0
    fi

    # Mutex 1: --bootstrap + --check-placeholders
    if [ "$has_bootstrap" -eq 1 ] && [ "$has_check_placeholders" -eq 1 ]; then
        printf 'Error: --bootstrap and --check-placeholders are mutually exclusive.\n' >&2
        printf 'Usage: scripts/update.sh --bootstrap | --check-placeholders | --apply | --dry-run ...\n' >&2
        exit 1
    fi

    # Mutex 2: --bootstrap + any of --dry-run / --apply / --json
    if [ "$has_bootstrap" -eq 1 ]; then
        if [ "$has_dry_run" -eq 1 ]; then
            printf 'Error: --bootstrap and --dry-run are mutually exclusive.\n' >&2
            exit 1
        fi
        if [ "$has_apply" -eq 1 ]; then
            printf 'Error: --bootstrap and --apply are mutually exclusive.\n' >&2
            exit 1
        fi
        if [ "$has_json" -eq 1 ]; then
            printf 'Error: --bootstrap and --json are mutually exclusive.\n' >&2
            exit 1
        fi
    fi

    # Mutex 3: --check-placeholders + any of --dry-run / --apply / --json
    if [ "$has_check_placeholders" -eq 1 ]; then
        if [ "$has_dry_run" -eq 1 ]; then
            printf 'Error: --check-placeholders and --dry-run are mutually exclusive.\n' >&2
            exit 1
        fi
        if [ "$has_apply" -eq 1 ]; then
            printf 'Error: --check-placeholders and --apply are mutually exclusive.\n' >&2
            exit 1
        fi
        if [ "$has_json" -eq 1 ]; then
            printf 'Error: --check-placeholders and --json are mutually exclusive.\n' >&2
            exit 1
        fi
    fi

    # ---- Dispatch to the appropriate library module ----
    if [ "$has_bootstrap" -eq 1 ]; then
        # T015: source bootstrap.sh and invoke aod_bootstrap_main. Library
        # path is relative to scripts/update.sh via the already-resolved
        # AOD_UPDATE_LIB_DIR.
        # shellcheck disable=SC1091
        . "$AOD_UPDATE_LIB_DIR/bootstrap.sh"
        aod_bootstrap_main "$@"
        exit $?
    fi

    if [ "$has_check_placeholders" -eq 1 ]; then
        # T023: source check-placeholders.sh and invoke aod_check_placeholders_main.
        # Library path is relative to scripts/update.sh via the already-resolved
        # AOD_UPDATE_LIB_DIR.
        # shellcheck disable=SC1091
        . "$AOD_UPDATE_LIB_DIR/check-placeholders.sh"
        aod_check_placeholders_main "$@"
        exit $?
    fi

    # Unreachable.
    return 0
}

# -----------------------------------------------------------------------------
# Entry — only dispatch when executed directly (not when sourced by tests).
# -----------------------------------------------------------------------------
if [ "${BASH_SOURCE[0]}" = "${0}" ]; then
    # Feature 134 subcommand dispatch runs BEFORE the default F129 pipeline
    # so --bootstrap / --check-placeholders can intercept and short-circuit.
    # On mutex violation this calls exit 1; on successful subcommand routing
    # it calls exit $? (either exit 0 for success or the subcommand's own
    # failure code). If neither flag present, this returns 0 and the default
    # pipeline runs.
    aod_update_feature134_dispatch "$@"
    aod_update_main "$@"
fi
