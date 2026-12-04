#!/usr/bin/env bash
# =============================================================================
# template-retired.sh — Retired-path list: parse, presence, hashing, decisions
# =============================================================================
# Part of feature 225 (propagate upstream deletions and renames).
#
# Bash 3.2 compatible (no associative arrays, no ${x,,}, no mapfile). Sourced by
# scripts/update.sh (conditionally, D-2) and, through it, by the maintainer
# helper scripts/retire-paths.sh. Every function is safe to call under
# `set -euo pipefail`: no unguarded failing command, errexit-safe captures, and
# no bare empty-array expansion.
#
# API version: AOD_RETIRED_API=1. update.sh refuses the library when this is not
# exactly 1 (N-8). It is a plain assignment (no `readonly`) so that sourcing the
# file twice is harmless, and the file has no other top-level side effect.
#
# Dependencies (this file sources nothing; callers source these first):
#   - template-validate.sh: aod_template_assert_safe_path  (aod_retired_parse)
#   - template-validate.sh: aod_template_assert_guard      (aod_retired_is_guarded)
#   - template-manifest.sh: aod_template_glob_match, which aod_template_assert_guard
#     itself needs
# aod_retired_is_guarded fails closed (reports "guarded") when
# aod_template_assert_guard is missing; aod_retired_parse halts (rc 1) when
# aod_template_assert_safe_path is missing.
#
# Public functions (prefix: aod_retired_):
#   aod_retired_fold <string>                 ASCII-fold to lower case (LC_ALL=C tr).
#   aod_retired_parent <path>                 Part before the last `/`, or `.`.
#   aod_retired_dir_has_leaf <parent> <leaf>  Exact dirent name listed in <parent>.
#   aod_retired_present <path>                PD-4 presence test (cwd-relative).
#   aod_retired_sha256_file <file>            SHA-256 of a regular file.
#   aod_retired_sha256_stdin                  SHA-256 of stdin.
#   aod_retired_fp_match <hash> <fp,list>     Is <hash> one of the fingerprints.
#   aod_retired_more_protective <a> <b>       The more protective category.
#   aod_retired_ancestors_ok <root> <path>    No symlinked ancestor below <root>.
#   aod_retired_is_guarded <path> <guard-array-name> <deny-array-name>
#   aod_retired_parse <file>                  Validate the whole list, emit records.
#
# Format contract: specs/225-propagate-upstream-deletions/contracts/retired-paths-format.md
# Design: specs/225-propagate-upstream-deletions/plan.md §0 and §1.
# =============================================================================

AOD_RETIRED_API=1

# -----------------------------------------------------------------------------
# aod_retired_fold <string>
# -----------------------------------------------------------------------------
# Print <string> folded to lower case with `LC_ALL=C tr 'A-Z' 'a-z'`. ASCII only,
# so the result does not depend on the caller's locale (a Turkish locale must
# not fold `I` to a dotless i).
# Return: 0, or the pipeline status when tr itself fails.
# -----------------------------------------------------------------------------
aod_retired_fold() {
    printf '%s\n' "${1:-}" | LC_ALL=C tr 'A-Z' 'a-z'
}

# -----------------------------------------------------------------------------
# aod_retired_parent <path>
# -----------------------------------------------------------------------------
# Print the part of <path> before its last `/`, or `.` when there is no `/`.
# This is the single parent primitive for the R3-1 comparison: a top-level path
# (`readme.md`) and its alias (`README.md`) both have the parent `.`. The adopter
# root equals the cwd (update.sh), so `.` is the correct root parent.
# -----------------------------------------------------------------------------
aod_retired_parent() {
    local p="${1:-}"
    case "$p" in
        */*)
            p="${p%/*}"
            if [ -z "$p" ]; then
                p="/"
            fi
            printf '%s\n' "$p"
            ;;
        *)
            printf '.\n'
            ;;
    esac
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_dir_has_leaf <parent> <leaf>
# -----------------------------------------------------------------------------
# D-14 listing primitive. True when the directory listing of <parent> contains an
# entry whose name is exactly <leaf>. It is a glob in a subshell with dotglob and
# nullglob (dotfiles are listed, an empty directory yields no entries), compared
# by basename, because `./*` yields `./name`. It never calls `ls` (BSD ls honors
# CLICOLOR_FORCE, and `ls -1` omits dotfiles). On a case-insensitive filesystem
# the glob returns the real on-disk dirent name, which is the point of PD-4.
# The parent is quoted, so `[`, `*` and `?` in a directory name stay literal.
# The glob is always `"<parent>"/*`, never `/*` (R3-1).
# Return: 0 listed; 1 not listed, parent unreadable, or empty/slashed arguments.
# -----------------------------------------------------------------------------
aod_retired_dir_has_leaf() {
    local parent="${1:-}"
    local leaf="${2:-}"

    if [ -z "$parent" ] || [ -z "$leaf" ]; then
        return 1
    fi
    case "$leaf" in
        */*) return 1 ;;
    esac

    (
        shopt -s dotglob nullglob
        for _aod_ret_entry in "$parent"/*; do
            if [ "${_aod_ret_entry##*/}" = "$leaf" ]; then
                exit 0
            fi
        done
        exit 1
    )
}

# -----------------------------------------------------------------------------
# aod_retired_present <path>
# -----------------------------------------------------------------------------
# PD-4 (row 1). The path is present when `-e` or `-L` is true AND the parent's
# directory listing contains the exact leaf name. On a case-insensitive
# filesystem `-e skill.md` is true when only `SKILL.md` exists; the listing test
# says the exact spelling is absent. <path> is relative to the cwd.
# Return: 0 present; 1 absent.
# -----------------------------------------------------------------------------
aod_retired_present() {
    local p="${1:-}"
    local parent

    if [ -z "$p" ]; then
        return 1
    fi
    if [ ! -e "$p" ] && [ ! -L "$p" ]; then
        return 1
    fi
    parent="$(aod_retired_parent "$p")"
    aod_retired_dir_has_leaf "$parent" "${p##*/}"
}

# -----------------------------------------------------------------------------
# Hashing
# -----------------------------------------------------------------------------
# _aod_retired_is_hex64 <text>: 0 only when <text> is exactly 64 characters, each
# one of [0-9a-f]. The one definition of a valid fingerprint. LC_ALL=C makes the
# length a byte count and the bracket range locale-independent.
_aod_retired_is_hex64() {
    local LC_ALL=C
    if [ "${#1}" -ne 64 ]; then
        return 1
    fi
    case "$1" in
        *[!0-9a-f]*) return 1 ;;
    esac
    return 0
}

# _aod_retired_hash_run: read stdin, print one validated 64-hex lower-case hash.
# sha256sum when it exists, else `shasum -a 256`. The tool is chosen by
# existence only: a sha256sum that exists and fails is a failure, not a reason to
# try the other tool. Any non-zero status, or output that is not exactly 64 hex
# characters, is a failure (rc 1, nothing on stdout).
_aod_retired_hash_run() {
    local out=""
    if command -v sha256sum >/dev/null 2>&1; then
        out="$(sha256sum 2>/dev/null)" || return 1
    elif command -v shasum >/dev/null 2>&1; then
        out="$(shasum -a 256 2>/dev/null)" || return 1
    else
        return 1
    fi
    out="${out%% *}"
    out="$(printf '%s' "$out" | LC_ALL=C tr 'A-F' 'a-f')" || return 1
    _aod_retired_is_hex64 "$out" || return 1
    printf '%s\n' "$out"
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_sha256_file <file>
# -----------------------------------------------------------------------------
# Print the SHA-256 (64 lower-case hex) of the raw bytes of a regular file.
# The file is read through stdin, so its name never reaches the hasher. A
# non-regular file (FIFO, device, directory) is refused up front, so a FIFO can
# never hang the hasher while the update lock is held.
# Return: 0 ok (hash on stdout); 1 failure (unreadable, not a regular file,
# hasher missing or failing, malformed output). Never aborts a `set -e` caller.
# -----------------------------------------------------------------------------
aod_retired_sha256_file() {
    local f="${1:-}"
    local out=""
    local rc=0

    if [ -z "$f" ] || [ ! -f "$f" ]; then
        return 1
    fi
    out="$(_aod_retired_hash_run 2>/dev/null < "$f")" || rc=$?
    if [ "$rc" -ne 0 ] || [ -z "$out" ]; then
        return 1
    fi
    printf '%s\n' "$out"
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_sha256_stdin
# -----------------------------------------------------------------------------
# Print the SHA-256 (64 lower-case hex) of stdin. Used by the maintainer helper
# on `git cat-file blob` output.
# Return: 0 ok; 1 failure. Never aborts a `set -e` caller.
# -----------------------------------------------------------------------------
aod_retired_sha256_stdin() {
    local out=""
    local rc=0

    out="$(_aod_retired_hash_run 2>/dev/null)" || rc=$?
    if [ "$rc" -ne 0 ] || [ -z "$out" ]; then
        return 1
    fi
    printf '%s\n' "$out"
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_fp_match <hash> <fp,list>
# -----------------------------------------------------------------------------
# True when <hash> equals one item of the comma-separated fingerprint list.
# Literal comparison (a quoted case pattern); <hash> must itself be 64 lower-case
# hex, so a crafted argument cannot span two list items.
# Return: 0 match; 1 no match or malformed hash.
# -----------------------------------------------------------------------------
aod_retired_fp_match() {
    local h="${1:-}"
    local list="${2:-}"

    _aod_retired_is_hex64 "$h" || return 1
    case ",$list," in
        *",$h,"*) return 0 ;;
    esac
    return 1
}

# -----------------------------------------------------------------------------
# aod_retired_more_protective <a> <b>
# -----------------------------------------------------------------------------
# Print the more protective of two categories. Order, most to least protective:
#   ignore > user > scaffold > merge > personalized > owned
# Anything else (including `-`, the "uncategorized" placeholder, and the empty
# string) loses to every real category. On a tie the first argument wins. When
# neither argument is a real category the output is `-`.
# Return: 0 always.
# -----------------------------------------------------------------------------
_aod_retired_rank() {
    case "${1:-}" in
        ignore)       printf '6' ;;
        user)         printf '5' ;;
        scaffold)     printf '4' ;;
        merge)        printf '3' ;;
        personalized) printf '2' ;;
        owned)        printf '1' ;;
        *)            printf '0' ;;
    esac
}

aod_retired_more_protective() {
    local a="${1:-}"
    local b="${2:-}"
    local ra rb

    ra="$(_aod_retired_rank "$a")"
    rb="$(_aod_retired_rank "$b")"
    if [ "$ra" -eq 0 ] && [ "$rb" -eq 0 ]; then
        printf -- '-\n'
    elif [ "$ra" -ge "$rb" ]; then
        printf '%s\n' "$a"
    else
        printf '%s\n' "$b"
    fi
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_ancestors_ok <root> <path>
# -----------------------------------------------------------------------------
# Row 4 ancestor walk (N5). <path> is relative to <root>. Walks only the
# components BELOW the root, meaning every proper ancestor directory of <path>
# (for `a/b/c`: `a`, then `a/b`). The root itself and anything above it (for
# example a symlinked /tmp or /var) are not examined, and neither is the leaf:
# the caller tests the leaf with `-f` and `! -L`.
# Return: 0 no ancestor below the root is a symlink; 1 one is, or bad arguments.
# -----------------------------------------------------------------------------
aod_retired_ancestors_ok() {
    local root="${1:-}"
    local rest="${2:-}"
    local acc=""
    local seg

    if [ -z "$root" ] || [ -z "$rest" ]; then
        return 1
    fi
    if [ "$root" != "/" ]; then
        root="${root%/}"
        if [ -z "$root" ]; then
            root="/"
        fi
    fi
    while :; do
        case "$rest" in
            */*)
                seg="${rest%%/*}"
                rest="${rest#*/}"
                ;;
            *)
                break
                ;;
        esac
        if [ -z "$acc" ]; then
            acc="$seg"
        else
            acc="$acc/$seg"
        fi
        if [ "$root" = "/" ]; then
            if [ -L "/$acc" ]; then
                return 1
            fi
        elif [ -L "$root/$acc" ]; then
            return 1
        fi
    done
    return 0
}

# -----------------------------------------------------------------------------
# aod_retired_is_guarded <path> <guard-array-name> <deny-array-name>
# -----------------------------------------------------------------------------
# Row 3. Print nothing. True ("guarded") when any of these holds:
#   - the ASCII-folded path matches a folded pattern of either named array
#     (USER_OWNED_GUARD and RETIRED_INTERNAL_DENY in update.sh), through
#     aod_template_assert_guard;
#   - any path segment folds to `.git` (nested repos and submodules);
#   - the check could not be completed. This fails closed: an empty path, a
#     malformed array name, an array that is not set, a missing
#     aod_template_assert_guard, or ANY non-zero status from it other than "no
#     match" (rc 6 = match, rc 1 = malformed arguments) counts as guarded. Its
#     stderr is suppressed.
# The arrays are passed BY NAME and copied through eval with a validated
# identifier (bash 3.2 has no namerefs). An empty array is never handed to
# aod_template_assert_guard: that would trip `set -u` on bash 3.2.
# Return: 0 guarded; 1 not guarded.
# -----------------------------------------------------------------------------
_aod_retired_valid_ident() {
    local LC_ALL=C
    case "${1:-}" in
        ''|[0-9]*|*[!A-Za-z0-9_]*) return 1 ;;
    esac
    return 0
}

aod_retired_is_guarded() {
    local LC_ALL=C
    local p="${1:-}"
    local names="${2:-} ${3:-}"
    local name fp rc line folded
    local _aod_ret_src _aod_ret_farr

    if [ -z "$p" ]; then
        return 0
    fi
    if ! _aod_retired_valid_ident "${2:-}" || ! _aod_retired_valid_ident "${3:-}"; then
        return 0
    fi
    if ! declare -f aod_template_assert_guard >/dev/null 2>&1; then
        return 0
    fi

    fp="$(aod_retired_fold "$p")" || return 0
    if [ -z "$fp" ]; then
        return 0
    fi
    case "/$fp/" in
        */.git/*) return 0 ;;
    esac

    for name in $names; do
        if ! declare -p "$name" >/dev/null 2>&1; then
            return 0
        fi
        _aod_ret_src=()
        eval "_aod_ret_src=(\${${name}[@]+\"\${${name}[@]}\"})" 2>/dev/null || return 0
        if [ "${#_aod_ret_src[@]}" -eq 0 ]; then
            continue
        fi
        folded="$(printf '%s\n' "${_aod_ret_src[@]}" | LC_ALL=C tr 'A-Z' 'a-z')" || return 0
        _aod_ret_farr=()
        while IFS= read -r line; do
            _aod_ret_farr[${#_aod_ret_farr[@]}]="$line"
        done <<< "$folded"
        if [ "${#_aod_ret_farr[@]}" -eq 0 ]; then
            continue
        fi
        rc=0
        aod_template_assert_guard "$fp" _aod_ret_farr >/dev/null 2>&1 || rc=$?
        if [ "$rc" -ne 0 ]; then
            return 0
        fi
    done
    return 1
}

# -----------------------------------------------------------------------------
# aod_retired_parse <file>
# -----------------------------------------------------------------------------
# Validate the WHOLE list (contract §2) before any decision is made, and emit the
# validated records.
#
# Header gate (D-12, N-7): line 1 must be `# aod-retired-paths: <N>`. <N> is
# classified with `case` under LC_ALL=C, never with integer tests:
#     1)                     format 1: parse strictly
#     ''|0*|*[!0-9]*)        bad-header (halt)
#     *)                     newer format: removals are skipped, not a halt
# A glob like `[1-9][0-9]*` would accept `1abc`, and `-gt` fails on overflow.
#
# Then every other line is a comment (`#...`), blank, or an entry
# `path|category|fp[,fp...]`, checked in the order of the contract's rule table:
#   unsafe-path, bad-char (CR, TAB, NUL, quote, backslash), non-ascii, trailing-slash,
#   empty-segment, dot-segment, field-count, bad-category, bad-fingerprint,
#   duplicate. NUL bytes cannot survive a bash variable, so the file is read
#   through `tr '\000' '\001'` and a \001 in a path is reported as bad-char.
#
# stdout (only on rc 0): one record per entry, TAB-separated:
#     <path> TAB <category> TAB <fp[,fp...]>
#   A path cannot contain a TAB (bad-char), so the split is unambiguous.
#   Nothing is written to stdout on rc 1: the records are buffered and printed
#   only when the whole file validated.
# stdout (rc 3): the numeric header value <N> (digits only), so the caller can
#   word its own warning. No stderr output.
#
# Return codes:
#   0  ok
#   1  halt: `[aod] ERROR: retired-paths.txt line <N>: <rule>: <path>` on stderr
#      (bytes outside printable ASCII in the echoed text are shown as `?`).
#      Also rc 1 for an unreadable file or a missing aod_template_assert_safe_path.
#   3  newer format (header N > 1): skip removals, continue the update
# -----------------------------------------------------------------------------
_aod_retired_halt() {
    local lineno="${1:-0}"
    local rule="${2:-}"
    local text="${3:-}"
    local shown

    shown="$(printf '%s' "$text" | LC_ALL=C tr -c ' -~' '?')" || shown="?"
    echo "[aod] ERROR: retired-paths.txt line ${lineno}: ${rule}: ${shown}" >&2
    return 1
}

aod_retired_parse() {
    local LC_ALL=C
    local file="${1:-}"
    local content="" line="" n=0
    local p r c f pipes item rest_f
    local out="" seen=""
    local nl='
'
    local hdr='# aod-retired-paths: '
    local rc=0

    if ! declare -f aod_template_assert_safe_path >/dev/null 2>&1; then
        echo "[aod] ERROR: retired-paths.txt: aod_template_assert_safe_path is not defined (source template-validate.sh first)" >&2
        return 1
    fi
    if [ -z "$file" ] || [ ! -f "$file" ] || [ ! -r "$file" ]; then
        echo "[aod] ERROR: retired-paths.txt: cannot read: ${file}" >&2
        return 1
    fi
    content="$(LC_ALL=C tr '\000' '\001' < "$file")" || rc=$?
    if [ "$rc" -ne 0 ]; then
        echo "[aod] ERROR: retired-paths.txt: cannot read: ${file}" >&2
        return 1
    fi

    seen="$nl"
    while IFS= read -r line || [ -n "$line" ]; do
        n=$((n + 1))

        # ---- Header gate (line 1) -------------------------------------------
        if [ "$n" -eq 1 ]; then
            case "$line" in
                "$hdr"*) ;;
                *) _aod_retired_halt "$n" bad-header "$line"; return 1 ;;
            esac
            r="${line#"$hdr"}"
            case "$r" in
                1)
                    ;;
                ''|0*|*[!0-9]*)
                    _aod_retired_halt "$n" bad-header "$line"
                    return 1
                    ;;
                *)
                    printf '%s\n' "$r"
                    return 3
                    ;;
            esac
            continue
        fi

        # ---- Comments and blanks --------------------------------------------
        case "$line" in
            '') continue ;;
            '#'*) continue ;;
        esac

        # ---- Entry: path|category|fp[,fp...] --------------------------------
        p="${line%%|*}"

        if ! aod_template_assert_safe_path "$p" >/dev/null 2>&1; then
            _aod_retired_halt "$n" unsafe-path "$p"; return 1
        fi
        case "$p" in
            *$'\r'*|*$'\t'*|*$'\001'*|*'"'*|*'\'*)
                _aod_retired_halt "$n" bad-char "$p"; return 1 ;;
        esac
        case "$p" in
            *[!\ -~]*)
                _aod_retired_halt "$n" non-ascii "$p"; return 1 ;;
        esac
        case "$p" in
            */)
                _aod_retired_halt "$n" trailing-slash "$p"; return 1 ;;
        esac
        case "$p" in
            *//*)
                _aod_retired_halt "$n" empty-segment "$p"; return 1 ;;
        esac
        case "$p" in
            .|./*|*/./*|*/.)
                _aod_retired_halt "$n" dot-segment "$p"; return 1 ;;
        esac

        pipes="${line//[!|]/}"
        if [ "${#pipes}" -ne 2 ]; then
            _aod_retired_halt "$n" field-count "$p"; return 1
        fi
        r="${line#*|}"
        c="${r%%|*}"
        f="${r#*|}"

        case "$c" in
            owned|personalized|merge|scaffold|user|ignore) ;;
            *) _aod_retired_halt "$n" bad-category "$p"; return 1 ;;
        esac

        rest_f="$f,"
        while [ -n "$rest_f" ]; do
            item="${rest_f%%,*}"
            rest_f="${rest_f#*,}"
            if ! _aod_retired_is_hex64 "$item"; then
                _aod_retired_halt "$n" bad-fingerprint "$p"; return 1
            fi
        done

        case "$seen" in
            *"$nl$p$nl"*)
                _aod_retired_halt "$n" duplicate "$p"; return 1 ;;
        esac
        seen="$seen$p$nl"

        out="$out$p"$'\t'"$c"$'\t'"$f$nl"
    done <<< "$content"

    printf '%s' "$out"
    return 0
}
