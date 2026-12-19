#!/usr/bin/env bash
# =============================================================================
# models-sync.sh (C3) - apply aod.models.yaml to .claude/agents/*.md
# =============================================================================
# Feature 208 (model and effort configuration). Bash 3.2 and POSIX awk only
# (macOS awk, mawk, busybox awk: no 3-arg match, no gensub, no {n} intervals).
#
# Interface (FROZEN, see specs/208-model-effort-config/contracts/models-sync-cli.md):
#   models-sync.sh [sync [<agent>]] [opts]
#   models-sync.sh --check [opts]
#   models-sync.sh --show  [opts]
#   models-sync.sh --set <agent> <model|effort> <value> [opts]
#   models-sync.sh --offers <old-template> <new-template> [opts]
#   opts: --root <dir> | --config <file> | --skip-invalid | --also <dir> | --machine
#
# Exit codes: 0 ok | 1 --check found events | 2 usage | 3 settings file refused
#             | 4 agents dir / target agent file refused.
#
# Public functions (prefix aod_models_):
#   aod_models_main      argument parsing and dispatch
#   aod_models_parse     settings file -> normalized records (POSIX awk)
#   aod_models_validate  records -> valid list, invalid list, named agents
#   aod_models_sync      two-pass sync (also `sync <agent>`)
#   aod_models_check     report mismatches, exit 1 when any
#   aod_models_show      the settings table plus notices
#   aod_models_set       change one value in the settings file, then sync it
#   aod_models_offers    new-default detection
#
# Self-contained: sources nothing. Never evaluates or sources content from
# --root, --also or --config. Never follows a symlink.
# =============================================================================

# Guard against double-sourcing.
if [ -n "${AOD_MODELS_SYNC_SH_SOURCED:-}" ]; then
  return 0
fi
readonly AOD_MODELS_SYNC_SH_SOURCED=1

set -euo pipefail

_AOD_MODELS_ALLOWED_MODELS="opus sonnet haiku fable inherit"
_AOD_MODELS_ALLOWED_EFFORTS="low medium high xhigh max"
_AOD_MODELS_TMPS=""
_AOD_MODELS_BAD=0
_AOD_MODELS_USAGE='usage: models-sync.sh [sync [<agent>]] | --check | --show | --set <agent> <model|effort> <value> | --offers <old> <new> [--root <dir>] [--config <file>] [--skip-invalid] [--also <dir>] [--machine]'

# -----------------------------------------------------------------------------
# awk programs. No backslash escapes inside regexes (busybox awk): tab, CR and
# quotes are built with sprintf and joined into dynamic regex strings.
# -----------------------------------------------------------------------------

# Settings file -> records. Valid: "<line>\t<agent>\t<model>\t<effort>".
# Invalid: "<line>\tINVALID\t<reason>\t<agent|->\t<value|->\t<first-line|->".
_AOD_MODELS_PARSE_AWK='
BEGIN {
  TAB = sprintf("%c", 9); CR = sprintf("%c", 13)
  DQ = sprintf("%c", 34); SQ = sprintf("%c", 39)
  WS = "[ " TAB "]"; WSS = WS "*"
  TOK = "[^ " TAB ",{}#" DQ SQ "]+"
}
function san(s) {
  gsub("[^A-Za-z0-9._-]", "?", s)
  return substr(s, 1, 64)
}
# agent is "-" or a name that already passed the agent rule: print it unchanged
# (never capped), so a long valid name stays NAMED and matchable.
function inv(n, reason, agent, value, extra) {
  print n TAB "INVALID" TAB reason TAB agent TAB san(value) TAB extra
}
function eat(re) {
  if (match(R, "^" re)) { R = substr(R, RLENGTH + 1); return 1 }
  return 0
}
function val(   v, c) {
  VOK = 0
  c = substr(R, 1, 1)
  if (c == DQ || c == SQ) {
    if (match(R, "^" c TOK c)) {
      v = substr(R, 2, RLENGTH - 2); R = substr(R, RLENGTH + 1); VOK = 1
    }
    return v
  }
  if (match(R, "^" TOK)) {
    v = substr(R, 1, RLENGTH); R = substr(R, RLENGTH + 1); VOK = 1
  }
  return v
}
function lexrest(   m, e) {
  if (!eat(WSS "[{]" WSS "model" WSS ":" WSS)) return 0
  m = val(); if (!VOK) return 0
  if (!eat(WSS "," WSS "effort" WSS ":" WSS)) return 0
  e = val(); if (!VOK) return 0
  if (!eat(WSS "[}]" WSS)) return 0
  if (R != "" && substr(R, 1, 1) != "#") return 0
  MV = m; EV = e
  return 1
}
{
  line = $0
  if (substr(line, length(line)) == CR) line = substr(line, 1, length(line) - 1)
  if (line ~ ("^" WSS "$")) next
  if (line ~ ("^" WSS "#")) next
  if (!match(line, "^" WSS "[A-Za-z0-9_-]+" WSS ":")) { inv(NR, "malformed", "-", "-", "-"); next }
  R = substr(line, RLENGTH + 1)
  name = substr(line, 1, RLENGTH)
  sub("^" WSS, "", name); sub(WSS ":$", "", name)
  if (name !~ /^[a-z0-9][a-z0-9-]*$/) { inv(NR, "bad-name", "-", name, "-"); next }
  if (name in seen) { inv(NR, "duplicate", name, "-", seen[name]); next }
  seen[name] = NR
  if (!lexrest()) { inv(NR, "malformed", name, "-", "-"); next }
  if (index(MV, "claude-") == 1) { inv(NR, "pinned-id", name, MV, "-"); next }
  if (index(" " MODELS " ", " " MV " ") == 0) { inv(NR, "bad-model", name, MV, "-"); next }
  if (index(" " EFFORTS " ", " " EV " ") == 0) { inv(NR, "bad-effort", name, EV, "-"); next }
  print NR TAB name TAB MV TAB EV
}
'

# Agent file -> "OK <model|-> <effort|->" or "NOFM". Frontmatter: line 1 is ---,
# a later column-0 --- closes it, and a column-0 name: line lies between them.
_AOD_MODELS_FM_AWK='
BEGIN {
  TAB = sprintf("%c", 9); CR = sprintf("%c", 13)
  DQ = sprintf("%c", 34); SQ = sprintf("%c", 39)
  WS = "[ " TAB "]"; m = "-"; e = "-"
}
function strip(s) {
  if (substr(s, length(s)) == CR) s = substr(s, 1, length(s) - 1)
  return s
}
function value(s,   v, n, c) {
  v = substr(s, index(s, ":") + 1)
  sub("^" WS "+", "", v)
  sub(WS "+#.*$", "", v)
  sub(WS "+$", "", v)
  n = length(v)
  if (n >= 2) {
    c = substr(v, 1, 1)
    if ((c == DQ || c == SQ) && substr(v, n, 1) == c) v = substr(v, 2, n - 2)
  }
  gsub(WS, "_", v)
  # Agent files are untrusted (fetched tree): keep only [A-Za-z0-9._-], cap 64.
  gsub("[^A-Za-z0-9._-]", "?", v)
  v = substr(v, 1, 64)
  if (v == "") v = "-"
  return v
}
{
  l = strip($0)
  if (NR == 1) { if (l != "---") exit; open = 1; next }
  if (l == "---") { closed = 1; exit }
  if (substr(l, 1, 5) == "name:") hasname = 1
  else if (substr(l, 1, 6) == "model:") { if (!hm) { hm = 1; m = value(l) } }
  else if (substr(l, 1, 7) == "effort:") { if (!he) { he = 1; e = value(l) } }
}
END {
  if (open && closed && hasname) print "OK " m " " e
  else print "NOFM"
}
'

# Agent file writer. -v wm=<model|""> -v we=<effort|""> -v nonl=<0|1>.
# Changes only column-0 model:/effort: lines inside the frontmatter; inserts
# effort: after model:, and model: after name:, when missing. Keeps CRs.
_AOD_MODELS_WRITE_AWK='
BEGIN { CR = sprintf("%c", 13) }
function strip(s) {
  if (substr(s, length(s)) == CR) s = substr(s, 1, length(s) - 1)
  return s
}
function crof(s) { return (substr(s, length(s)) == CR) ? CR : "" }
function emit(s, i) {
  if (i == n && nonl == 1) printf "%s", s
  else print s
}
{ L[NR] = $0 }
END {
  n = NR
  ci = 0
  for (i = 2; i <= n; i++) if (strip(L[i]) == "---") { ci = i; break }
  mi = 0; ei = 0; ni = 0
  for (i = 2; i < ci; i++) {
    t = L[i]
    if (!ni && substr(t, 1, 5) == "name:") ni = i
    else if (!mi && substr(t, 1, 6) == "model:") mi = i
    else if (!ei && substr(t, 1, 7) == "effort:") ei = i
  }
  addm = 0; adde = 0
  if (wm != "") { if (mi) { c = crof(L[mi]); L[mi] = "model: " wm c } else addm = 1 }
  if (we != "") { if (ei) { c = crof(L[ei]); L[ei] = "effort: " we c } else adde = 1 }
  for (i = 1; i <= n; i++) {
    emit(L[i], i)
    if (i == mi && adde) emit("effort: " we crof(L[mi]), 0)
    if (i == ni) {
      if (addm) emit("model: " wm crof(L[ni]), 0)
      if (adde && !mi) emit("effort: " we crof(L[ni]), 0)
    }
  }
}
'

# Settings file writer for --set. -v mode=replace|append -v ln=<n> -v name=
# -v nm= -v ne= -v nonl=<0|1>. Rewrites only the agent line (keeps what follows
# the closing brace only when it is blank or a "# comment") or appends a new line.
_AOD_MODELS_CFG_AWK='
BEGIN { TAB = sprintf("%c", 9); CR = sprintf("%c", 13); WS = "[ " TAB "]" }
{ L[NR] = $0 }
END {
  n = NR
  crlf = (n > 0 && substr(L[1], length(L[1])) == CR)
  if (mode == "replace") {
    line = L[ln]
    c = (substr(line, length(line)) == CR) ? CR : ""
    indent = ""
    if (match(line, "^" WS "*")) indent = substr(line, 1, RLENGTH)
    p = index(line, "}")
    rest = (p > 0) ? substr(line, p + 1) : c
    # Keep only blank space or a trailing "# comment". Anything else after the
    # first "}" may be what made the line invalid; keeping it would report a
    # repair that was not made (T051 M-1).
    if (rest !~ ("^" WS "*(#.*)?" CR "?$")) rest = c
    L[ln] = indent name ": { model: " nm ", effort: " ne " }" rest
  }
  for (i = 1; i <= n; i++) {
    if (i == n && nonl == 1 && mode == "replace") printf "%s", L[i]
    else print L[i]
  }
  if (mode == "append") print name ": { model: " nm ", effort: " ne " }" (crlf ? CR : "")
}
'

# Table formatter: tab-separated rows -> aligned columns, two-space gutters.
_AOD_MODELS_TABLE_AWK='
BEGIN { FS = sprintf("%c", 9) }
function pad(s, w,   r) { r = s; while (length(r) < w) r = r " "; return r }
{
  for (i = 1; i <= NF; i++) { c[NR, i] = $i; if (length($i) > w[i]) w[i] = length($i) }
  nf[NR] = NF
}
END {
  for (r = 1; r <= NR; r++) {
    out = ""
    for (i = 1; i <= nf[r]; i++) {
      if (i < nf[r]) out = out pad(c[r, i], w[i]) "  "
      else out = out c[r, i]
    }
    print out
  }
}
'

# -----------------------------------------------------------------------------
# Small helpers
# -----------------------------------------------------------------------------

_aod_models_cleanup() {
  local t
  while IFS= read -r t; do
    if [ -n "$t" ]; then rm -f "$t" 2>/dev/null || true; fi
  done <<EOF
$_AOD_MODELS_TMPS
EOF
  return 0
}

_aod_models_die() { # <code> <message>
  printf '%s\n' "$2" >&2
  exit "$1"
}

# Remove a half-written temp file, then refuse. Errexit is NOT relied on anywhere:
# the modes run inside `|| rc=$?` lists, where bash ignores it (G1-CP RC-1).
_aod_models_write_fail() { # <code> <tmp or ""> <message>
  if [ -n "$2" ]; then rm -f "$2" 2>/dev/null || true; fi
  _aod_models_die "$1" "$3"
}

_aod_models_usage_err() { # <message>
  printf 'models-sync.sh: %s\n' "$1" >&2
  printf '%s\n' "$_AOD_MODELS_USAGE" >&2
  exit 2
}

# True when the path exists or is a (possibly dangling) symlink.
_aod_models_exists() {
  if [ -e "$1" ] || [ -L "$1" ]; then return 0; fi
  return 1
}

# _aod_models_get <list> <name> <model|effort|line>; list rows: "name model effort line".
_aod_models_get() {
  local a b c d
  while IFS=' ' read -r a b c d; do
    if [ "$a" = "$2" ]; then
      case "$3" in
        model) printf '%s' "$b" ;;
        effort) printf '%s' "$c" ;;
        line) printf '%s' "$d" ;;
      esac
      return 0
    fi
  done <<EOF
$1
EOF
  return 1
}

_aod_models_in_set() { # <word> <space-list>
  case "$1" in
    "" | *[[:space:]]*) return 1 ;;
  esac
  case " $2 " in
    *" $1 "*) return 0 ;;
  esac
  return 1
}

_aod_models_agent_name_ok() {
  case "$1" in
    "" | -* | *[!a-z0-9-]*) return 1 ;;
  esac
  return 0
}

# -----------------------------------------------------------------------------
# Event emitter: one call produces the human sentence or the machine line.
# -----------------------------------------------------------------------------

# Human text of an invalid line, without the "aod.models.yaml line N:" prefix.
_aod_models_inv_text() { # <line> <reason> <agent> <value> <extra>
  case "$2" in
    malformed) printf "expected '<agent>: { model: <m>, effort: <e> }'" ;;
    bad-model) printf "model '%s' not allowed (allowed: %s)" "$4" "$_AOD_MODELS_ALLOWED_MODELS" ;;
    bad-effort) printf "effort '%s' not allowed (allowed: %s)" "$4" "$_AOD_MODELS_ALLOWED_EFFORTS" ;;
    pinned-id) printf "pinned model IDs aren't allowed; use an alias (%s)" "$_AOD_MODELS_ALLOWED_MODELS" ;;
    duplicate) printf '%s is already listed on line %s; delete one of the two lines' "$3" "$5" ;;
    bad-name) printf "agent name '%s' must be lowercase letters, digits and hyphens" "$4" ;;
    *) printf '%s' "$2" ;;
  esac
}

# Reporting modes print events on stdout; sync and --set print warnings on stderr.
_aod_models_note() { # <text>
  case "$_AOD_MODELS_MODE" in
    check | show | offers) printf '%s\n' "$1" ;;
    *) printf '%s\n' "$1" >&2 ;;
  esac
}

_aod_models_ev_invalid() { # <line> <reason> <agent> <value> <extra>
  _AOD_MODELS_BAD=1
  if [ "$MACHINE" = 1 ]; then
    printf '[models] invalid %s %s %s %s\n' "$1" "$2" "$3" "$4"
  else
    _aod_models_note "aod.models.yaml line $1: $(_aod_models_inv_text "$1" "$2" "$3" "$4" "$5")"
  fi
  return 0
}

_aod_models_ev() { # <kind> <fields...>
  local kind=$1
  shift
  case "$kind" in
    pending | differs | unlisted | notfound) _AOD_MODELS_BAD=1 ;;
  esac
  if [ "$MACHINE" = 1 ]; then
    printf '[models] %s' "$kind"
    while [ $# -gt 0 ]; do
      printf ' %s' "$1"
      shift
    done
    printf '\n'
    return 0
  fi
  case "$kind" in
    changed)
      if [ "$3" = "-" ]; then
        printf '✓ %s: %s (not set) → %s\n' "$1" "$2" "$4"
      else
        printf '✓ %s: %s %s → %s\n' "$1" "$2" "$3" "$4"
      fi
      ;;
    pending)
      printf '%s: aod.models.yaml says %s %s, but the agent file still has %s (not applied yet). Run: /aod.models sync\n' "$1" "$2" "$4" "$3"
      ;;
    differs)
      local have=$3 want=$4
      [ "$have" = "-" ] && have="(not set)"
      [ "$want" = "-" ] && want="(not set)"
      printf '%s: the agent file has %s %s, but aod.models.yaml says %s (the agent file was edited directly). Run /aod.models to choose.\n' "$1" "$2" "$have" "$want"
      ;;
    unlisted)
      printf '%s: not in aod.models.yaml (it keeps the values in its own agent file).\n' "$1"
      ;;
    notfound)
      _aod_models_note "aod.models.yaml line $2: no agent named '$1'; line $2 can be deleted. If it was renamed, add a line for the new name"
      ;;
    offer)
      printf 'new default: %s %s %s → %s (you'"'"'re on the old default)\n' "$1" "$2" "$3" "$4"
      ;;
    yours)
      printf '%s %s stays %s (your choice; the template default is now %s)\n' "$1" "$2" "$3" "$4"
      ;;
    override)
      if [ "$1" = "CLAUDE_CODE_EFFORT_LEVEL" ]; then
        printf 'note: %s=%s overrides every agent'"'"'s effort setting.\n' "$1" "$2"
      else
        printf 'note: %s=%s (with CLAUDE_CODE_SUBAGENT_MODEL_FORCE) overrides every agent'"'"'s model setting.\n' "$1" "$2"
      fi
      ;;
    custom)
      printf '%s custom settings (different from the template).\n' "$1"
      ;;
  esac
  return 0
}

# Display-safe form of an untrusted agent NAME: space/tab -> _, any byte outside
# [A-Za-z0-9._-] -> ?. Never capped: a name is used for matching and paths, and
# a truncated name could collide with a real agent.
_aod_models_safe_name() { # <name>
  printf '%s' "$1" | tr ' \t' '__' | LC_ALL=C tr -c 'A-Za-z0-9._-' '?'
}

# Display-safe form of an untrusted VALUE (env overrides): map as above, then
# cap at 64 chars.
_aod_models_safe() { # <value>
  _aod_models_safe_name "$1" | LC_ALL=C cut -c1-64
}

_aod_models_overrides() {
  local v
  if [ -n "${CLAUDE_CODE_EFFORT_LEVEL:-}" ]; then
    v=$(_aod_models_safe "$CLAUDE_CODE_EFFORT_LEVEL")
    _aod_models_ev override CLAUDE_CODE_EFFORT_LEVEL "$v"
  fi
  if [ -n "${CLAUDE_CODE_SUBAGENT_MODEL:-}" ] && [ -n "${CLAUDE_CODE_SUBAGENT_MODEL_FORCE:-}" ]; then
    v=$(_aod_models_safe "$CLAUDE_CODE_SUBAGENT_MODEL")
    _aod_models_ev override CLAUDE_CODE_SUBAGENT_MODEL "$v"
  fi
  return 0
}

# -----------------------------------------------------------------------------
# Parsing and validation of settings files
# -----------------------------------------------------------------------------

# aod_models_parse <file> -> records on stdout (never evaluates content).
aod_models_parse() {
  LC_ALL=C awk -v MODELS="$_AOD_MODELS_ALLOWED_MODELS" -v EFFORTS="$_AOD_MODELS_ALLOWED_EFFORTS" \
    "$_AOD_MODELS_PARSE_AWK" < "$1"
}

# aod_models_validate <file>: sets CFG_VALID ("name model effort line" rows),
# CFG_INV ("line reason agent value extra" rows), NAMED (agents a
# settings line names: valid lines, and invalid lines whose agent field isn't -).
aod_models_validate() {
  local recs f1 f2 f3 f4 f5 f6
  CFG_VALID=""
  CFG_INV=""
  NAMED=""
  recs=$(aod_models_parse "$1") || _aod_models_die 3 "aod.models.yaml can't be read; nothing was changed."
  while IFS=$'\t' read -r f1 f2 f3 f4 f5 f6; do
    if [ -z "$f1" ]; then continue; fi
    if [ "$f2" = "INVALID" ]; then
      CFG_INV="$CFG_INV$f1 $f3 $f4 $f5 $f6"$'\n'
      if [ "$f4" != "-" ] && ! _aod_models_in_set "$f4" "$NAMED"; then
        NAMED="$NAMED $f4"
      fi
    else
      CFG_VALID="$CFG_VALID$f2 $f3 $f4 $f1"$'\n'
      if ! _aod_models_in_set "$f2" "$NAMED"; then
        NAMED="$NAMED $f2"
      fi
    fi
  done <<EOF
$recs
EOF
  return 0
}

# Values of a template-style file as a "name model effort line" list ("" when
# it is missing, a symlink, unreadable). A parser failure exits 3 from the
# command substitution's subshell; callers add `|| exit 3` (message already printed).
_aod_models_read_valid_list() { # <file>
  local recs f1 f2 f3 f4 out=""
  if [ -L "$1" ] || [ ! -f "$1" ] || [ ! -r "$1" ]; then return 0; fi
  recs=$(aod_models_parse "$1") || _aod_models_die 3 "aod.models.yaml can't be read; nothing was changed."
  while IFS=$'\t' read -r f1 f2 f3 f4; do
    if [ -z "$f1" ] || [ "$f2" = "INVALID" ]; then continue; fi
    out="$out$f2 $f3 $f4 $f1"$'\n'
  done <<EOF
$recs
EOF
  printf '%s' "$out"
  return 0
}

# -----------------------------------------------------------------------------
# Refusal checks (settings file, directories, targets)
# -----------------------------------------------------------------------------

_aod_models_check_config() {
  if [ -L "$CONFIG" ]; then
    _aod_models_die 3 "aod.models.yaml is a symbolic link; AOD won't follow links. Replace it with a regular file. Nothing was changed."
  fi
  if [ ! -f "$CONFIG" ] || [ ! -r "$CONFIG" ]; then
    _aod_models_die 3 "aod.models.yaml can't be read; nothing was changed."
  fi
  return 0
}

_aod_models_symlink_refusal() { # <path>
  _aod_models_die 4 "$1 is a symbolic link (or points outside the project); AOD won't follow links. Nothing was changed."
}

_aod_models_check_dirs() {
  local r a also_parent
  if [ -L "$ROOT/.claude" ]; then _aod_models_symlink_refusal "$ROOT/.claude"; fi
  if [ -L "$AGENTS" ]; then _aod_models_symlink_refusal "$AGENTS"; fi
  if [ -d "$AGENTS" ]; then
    r=$(cd "$ROOT" && pwd -P) || r=""
    a=$(cd "$AGENTS" && pwd -P) || a=""
    if [ -z "$r" ] || [ -z "$a" ]; then _aod_models_symlink_refusal "$AGENTS"; fi
    case "$a" in
      "$r"/*) ;;
      *) _aod_models_symlink_refusal "$AGENTS" ;;
    esac
  fi
  if [ -n "$ALSO" ]; then
    also_parent=$(dirname "$ALSO")
    if [ -L "$ALSO" ] || [ -L "$also_parent" ]; then _aod_models_symlink_refusal "$ALSO"; fi
  fi
  return 0
}

# Settings-file validation shared by every mode: config checks, load, and in
# writing modes the invalid-line refusal. Offers skip the agents directories.
_aod_models_prepare() { # <writing 0|1>
  _aod_models_check_config
  if [ "$_AOD_MODELS_MODE" != "offers" ]; then _aod_models_check_dirs; fi
  aod_models_validate "$CONFIG"
  if [ "$1" = 1 ] && [ "$SKIP" != 1 ] && [ -n "$CFG_INV" ]; then
    local l reason agent value extra n=0
    while IFS=' ' read -r l reason agent value extra; do
      if [ -z "$l" ]; then continue; fi
      printf 'Nothing changed: fix line %s first (aod.models.yaml line %s: %s).\n' "$l" "$l" "$(_aod_models_inv_text "$l" "$reason" "$agent" "$value" "$extra")" >&2
      n=1
    done <<EOF
$CFG_INV
EOF
    if [ "$n" = 1 ]; then exit 3; fi
  fi
  return 0
}

# Targets: named agents whose file exists under --root, in settings order.
# Also sets NOTFOUND ("agent line" rows) for valid lines found in no tree.
_aod_models_targets() { # <agent filter or "">
  local a vl
  TARGETS=""
  NOTFOUND=""
  for a in $NAMED; do
    if [ -n "$1" ] && [ "$a" != "$1" ]; then continue; fi
    vl=$(_aod_models_get "$CFG_VALID" "$a" line) || vl=""
    if _aod_models_exists "$AGENTS/$a.md"; then
      TARGETS="$TARGETS $a"
    elif [ -n "$vl" ]; then
      if [ -n "$ALSO" ] && _aod_models_exists "$ALSO/$a.md"; then
        :
      else
        NOTFOUND="$NOTFOUND$a $vl"$'\n'
      fi
    fi
  done
  return 0
}

_aod_models_fm_read() { # <file> -> "OK m e" | "NOFM"
  LC_ALL=C awk "$_AOD_MODELS_FM_AWK" < "$1"
}

# Pass 1: target checks in the contract order. Fills STATE ("agent model effort 0")
# and, for sync under --skip-invalid, ALSOSTATE for invalid-named agents.
_aod_models_pass1() { # <writing 0|1> <alsoread 0|1>
  local a f fm m e bad=0 vl af
  STATE=""
  ALSOSTATE=""
  for a in $TARGETS; do
    f="$AGENTS/$a.md"
    if [ -L "$f" ]; then
      printf "%s.md is a symbolic link; AOD won't follow links. Nothing was changed.\n" "$a" >&2
      bad=1
      continue
    fi
    if [ ! -f "$f" ] || [ ! -r "$f" ] || { [ "$1" = 1 ] && [ ! -w "$f" ]; }; then
      printf "%s.md isn't readable or writable; nothing was changed.\n" "$a" >&2
      bad=1
      continue
    fi
    fm=$(_aod_models_fm_read "$f") || fm="READFAIL"
    case "$fm" in
      "OK "*)
        read -r _ m e <<<"$fm"
        STATE="$STATE$a $m $e 0"$'\n'
        ;;
      READFAIL)
        printf "%s.md isn't readable or writable; nothing was changed.\n" "$a" >&2
        bad=1
        ;;
      *)
        printf '%s.md has no frontmatter with a name: line; nothing was changed.\n' "$a" >&2
        bad=1
        ;;
    esac
    if [ "$2" = 1 ] && [ "$SKIP" = 1 ] && [ -n "$ALSO" ]; then
      vl=$(_aod_models_get "$CFG_VALID" "$a" line) || vl=""
      af="$ALSO/$a.md"
      if [ -z "$vl" ] && _aod_models_exists "$af"; then
        if [ -L "$af" ]; then
          printf "%s.md is a symbolic link; AOD won't follow links. Nothing was changed.\n" "$a" >&2
          bad=1
        elif [ -f "$af" ] && [ -r "$af" ]; then
          fm=$(_aod_models_fm_read "$af") || fm="READFAIL"
          case "$fm" in
            "OK "*)
              read -r _ m e <<<"$fm"
              # C2: these values reach awk -v (which expands backslash escapes), so
              # carry only plain tokens; anything else counts as "no value" (-).
              case "$m" in *[!A-Za-z0-9._-]*) m="-" ;; esac
              case "$e" in *[!A-Za-z0-9._-]*) e="-" ;; esac
              ALSOSTATE="$ALSOSTATE$a $m $e 0"$'\n'
              ;;
            READFAIL)
              printf "%s.md isn't readable or writable; nothing was changed.\n" "$a" >&2
              bad=1
              ;;
          esac
        fi
      fi
    fi
  done
  if [ "$1" = 1 ] && [ -n "$TARGETS" ] && [ ! -w "$AGENTS" ]; then
    printf "%s isn't readable or writable; nothing was changed.\n" ".claude/agents" >&2
    bad=1
  fi
  if [ "$bad" = 1 ]; then exit 4; fi
  return 0
}

# -----------------------------------------------------------------------------
# Writers (temp file + mv in the same directory; no stat)
# -----------------------------------------------------------------------------

_aod_models_register_tmp() {
  _AOD_MODELS_TMPS="$_AOD_MODELS_TMPS$1"$'\n'
}

# Exit 0 when the file lacks a final newline, 1 when it has one, 2 when tail fails.
_aod_models_last_byte_missing_newline() { # <file>
  local lastb
  if [ ! -s "$1" ]; then return 1; fi
  lastb=$(tail -c1 "$1") || return 2
  if [ -n "$lastb" ]; then return 0; fi
  return 1
}

# Rewrites <file> through <awk-prog> via a temp file in the same folder. Every
# step is checked by hand; a failure removes the temp file, leaves the real file
# untouched and exits <code> (G1-CP RC-1).
_aod_models_rewrite() { # <file> <code> <msg> <awk-prog> [awk -v args...]
  local f=$1 code=$2 msg=$3 prog=$4 dir tmp="" nonl=0 rc=0
  shift 4
  dir=$(dirname "$f") || _aod_models_write_fail "$code" "" "$msg"
  tmp=$(mktemp "$dir/.aod-models.XXXXXX") || _aod_models_write_fail "$code" "" "$msg"
  _aod_models_register_tmp "$tmp"
  cp -p "$f" "$tmp" || _aod_models_write_fail "$code" "$tmp" "$msg"
  _aod_models_last_byte_missing_newline "$f" || rc=$?
  case $rc in
    0) nonl=1 ;;
    1) ;;
    *) _aod_models_write_fail "$code" "$tmp" "$msg" ;;
  esac
  awk "$@" -v nonl="$nonl" "$prog" < "$f" > "$tmp" || _aod_models_write_fail "$code" "$tmp" "$msg"
  mv -f "$tmp" "$f" || _aod_models_write_fail "$code" "$tmp" "$msg"
  return 0
}

_aod_models_write_agent() { # <agent> <new model|""> <new effort|"">
  _aod_models_rewrite "$AGENTS/$1.md" 4 \
    "$1.md couldn't be written; it was left as it was. Agents marked ✓ above were changed." \
    "$_AOD_MODELS_WRITE_AWK" -v wm="$2" -v we="$3"
}

_aod_models_write_config() { # <mode> <ln> <name> <model> <effort>
  _aod_models_rewrite "$CONFIG" 3 \
    "aod.models.yaml couldn't be written; it was left as it was. Nothing was changed." \
    "$_AOD_MODELS_CFG_AWK" -v mode="$1" -v ln="$2" -v name="$3" -v nm="$4" -v ne="$5"
}

# -----------------------------------------------------------------------------
# sync
# -----------------------------------------------------------------------------

# aod_models_sync [<agent>] [<quiet 0|1>]
aod_models_sync() {
  local filter="${1:-}" quiet="${2:-0}" a nf l reason agent value extra
  local cm ce wm we am ae vl changed=0 wmc wec
  if [ -n "$filter" ] && ! _aod_models_in_set "$filter" "$NAMED"; then
    if [ "$MACHINE" != 1 ] && [ "$quiet" != 1 ]; then printf 'Nothing to change.\n'; fi
    _aod_models_overrides
    return 0
  fi
  if [ "$SKIP" = 1 ]; then
    _aod_models_emit_invalids
  fi
  _aod_models_targets "$filter"
  _aod_models_pass1 1 1
  while IFS=' ' read -r a nf; do
    if [ -z "$a" ]; then continue; fi
    _aod_models_ev notfound "$a" "$nf"
  done <<EOF
$NOTFOUND
EOF
  for a in $TARGETS; do
    cm=$(_aod_models_get "$STATE" "$a" model)
    ce=$(_aod_models_get "$STATE" "$a" effort)
    vl=$(_aod_models_get "$CFG_VALID" "$a" line) || vl=""
    wm=""
    we=""
    if [ -n "$vl" ]; then
      wm=$(_aod_models_get "$CFG_VALID" "$a" model)
      we=$(_aod_models_get "$CFG_VALID" "$a" effort)
    else
      # Invalid-named agent under --skip-invalid: keep the --also value per key.
      am=$(_aod_models_get "$ALSOSTATE" "$a" model) || am=""
      ae=$(_aod_models_get "$ALSOSTATE" "$a" effort) || ae=""
      if [ -n "$am" ] && [ "$am" != "-" ]; then wm=$am; fi
      if [ -n "$ae" ] && [ "$ae" != "-" ]; then we=$ae; fi
    fi
    wmc=""
    wec=""
    if [ -n "$wm" ] && [ "$wm" != "$cm" ]; then wmc=$wm; fi
    if [ -n "$we" ] && [ "$we" != "$ce" ]; then wec=$we; fi
    if [ -z "$wmc" ] && [ -z "$wec" ]; then continue; fi
    _aod_models_write_agent "$a" "$wmc" "$wec"
    changed=1
    if [ -n "$wmc" ]; then _aod_models_ev changed "$a" model "$cm" "$wmc"; fi
    if [ -n "$wec" ]; then _aod_models_ev changed "$a" effort "$ce" "$wec"; fi
  done
  if [ "$changed" = 0 ] && [ "$MACHINE" != 1 ] && [ "$quiet" != 1 ]; then
    printf 'Nothing to change.\n'
  fi
  _aod_models_overrides
  return 0
}

# -----------------------------------------------------------------------------
# --check and --show
# -----------------------------------------------------------------------------

# One `invalid` event per CFG_INV row, in settings-file order.
_aod_models_emit_invalids() {
  local l reason agent value extra
  while IFS=' ' read -r l reason agent value extra; do
    if [ -z "$l" ]; then continue; fi
    _aod_models_ev_invalid "$l" "$reason" "$agent" "$value" "$extra"
  done <<EOF
$CFG_INV
EOF
}

# --show table row for <agent> <model> <effort>: appends to the caller's `rows`
# and marks a value that differs from the caller's `tpl_list` with ` *`.
_aod_models_add_row() {
  local tm te mc=$2 ec=$3 tcell="-"
  tm=$(_aod_models_get "$tpl_list" "$1" model) || tm=""
  te=$(_aod_models_get "$tpl_list" "$1" effort) || te=""
  if [ -n "$tm" ]; then
    tcell="$tm/$te"
    if [ "$2" != "$tm" ]; then mc="$2 *"; fi
    if [ "$3" != "$te" ]; then ec="$3 *"; fi
  fi
  rows="$rows$1"$'\t'"$mc"$'\t'"$ec"$'\t'"$tcell"$'\n'
}

_aod_models_report() { # <check|show>
  local what=$1 a f fn m e cm ce tm te tpl_list rows="" unl="" custom=0
  local l reason agent value extra nf vl cfgm cfge key cur cfgv tv label
  _aod_models_targets ""
  _aod_models_pass1 0 0
  tpl_list=$(_aod_models_read_valid_list "$ROOT/.aod/templates/aod.models.template.yaml") || exit 3

  # Table rows (targets) and unlisted agents (unnamed files with frontmatter).
  for a in $TARGETS; do
    cm=$(_aod_models_get "$STATE" "$a" model)
    ce=$(_aod_models_get "$STATE" "$a" effort)
    _aod_models_add_row "$a" "$cm" "$ce"
  done
  for f in "$AGENTS"/[a-z0-9]*.md; do
    if [ ! -e "$f" ] && [ ! -L "$f" ]; then continue; fi
    fn=${f##*/}
    a=${fn%.md}
    if _aod_models_in_set "$a" "$TARGETS"; then continue; fi
    if _aod_models_in_set "$a" "$NAMED"; then continue; fi
    if [ -L "$f" ] || [ ! -f "$f" ] || [ ! -r "$f" ]; then continue; fi
    a=$(_aod_models_safe_name "$a")
    f=$(_aod_models_fm_read "$f") || _aod_models_die 4 "$a.md isn't readable or writable; nothing was changed."
    case "$f" in
      "OK "*)
        read -r _ m e <<<"$f"
        unl="$unl$a"$'\n'
        _aod_models_add_row "$a" "$m" "$e"
        ;;
    esac
  done

  if [ "$what" = show ] && [ "$MACHINE" != 1 ]; then
    {
      printf 'Agent\tModel\tEffort\tTemplate\n'
      if [ -n "$rows" ]; then printf '%s' "$rows" | LC_ALL=C sort; fi
    } | awk "$_AOD_MODELS_TABLE_AWK"
    printf '\n'
  fi

  # Events: invalid lines first, then per settings line, unlisted, custom, overrides.
  _aod_models_emit_invalids
  while IFS=' ' read -r a cfgm cfge l; do
    if [ -z "$a" ]; then continue; fi
    if _aod_models_in_set "$a" "$TARGETS"; then
      cm=$(_aod_models_get "$STATE" "$a" model)
      ce=$(_aod_models_get "$STATE" "$a" effort)
      for key in model effort; do
        if [ "$key" = model ]; then cur=$cm; cfgv=$cfgm; else cur=$ce; cfgv=$cfge; fi
        if [ "$cur" = "$cfgv" ]; then continue; fi
        tv=$(_aod_models_get "$tpl_list" "$a" "$key") || tv=""
        label=differs
        if [ -n "$tv" ] && [ "$cur" = "$tv" ]; then label=pending; fi
        _aod_models_ev "$label" "$a" "$key" "$cur" "$cfgv"
      done
    elif [ -n "$ALSO" ] && _aod_models_exists "$ALSO/$a.md"; then
      :
    else
      _aod_models_ev notfound "$a" "$l"
    fi
  done <<EOF
$CFG_VALID
EOF
  while IFS= read -r a; do
    if [ -z "$a" ]; then continue; fi
    _aod_models_ev unlisted "$a"
  done <<EOF
$unl
EOF
  while IFS=' ' read -r a cfgm cfge l; do
    if [ -z "$a" ]; then continue; fi
    tm=$(_aod_models_get "$tpl_list" "$a" model) || continue
    te=$(_aod_models_get "$tpl_list" "$a" effort)
    if [ "$cfgm" != "$tm" ]; then custom=$((custom + 1)); fi
    if [ "$cfge" != "$te" ]; then custom=$((custom + 1)); fi
  done <<EOF
$CFG_VALID
EOF
  if [ "$custom" -gt 0 ]; then
    if [ "$what" = check ] || [ "$MACHINE" = 1 ]; then _aod_models_ev custom "$custom"; fi
  fi
  _aod_models_overrides
  if [ "$what" = show ] && [ "$MACHINE" != 1 ]; then
    printf '* = differs from the template.  Change one: /aod.models <what you want>\n'
  fi
  return 0
}

aod_models_check() {
  _aod_models_prepare 0
  _aod_models_report check
  if [ "$_AOD_MODELS_BAD" = 1 ]; then return 1; fi
  return 0
}

aod_models_show() {
  _aod_models_prepare 0
  _aod_models_report show
  return 0
}

# -----------------------------------------------------------------------------
# --set
# -----------------------------------------------------------------------------

# aod_models_set <agent> <model|effort> <value>
aod_models_set() {
  local agent=$1 key=$2 val=$3 f="$AGENTS/$1.md" cm ce vl om oe nm ne old tm te tpl l reason ag iv oldtok cfg_changed=0
  _aod_models_prepare 1
  if ! _aod_models_exists "$f"; then
    _aod_models_die 4 "$agent.md isn't readable or writable; nothing was changed."
  fi
  TARGETS=$agent
  _aod_models_pass1 1 0
  cm=$(_aod_models_get "$STATE" "$agent" model)
  ce=$(_aod_models_get "$STATE" "$agent" effort)
  vl=$(_aod_models_get "$CFG_VALID" "$agent" line) || vl=""
  tpl=$(_aod_models_read_valid_list "$ROOT/.aod/templates/aod.models.template.yaml") || exit 3
  tm=$(_aod_models_get "$tpl" "$agent" model) || tm=""
  te=$(_aod_models_get "$tpl" "$agent" effort) || te=""
  if [ -n "$vl" ]; then
    om=$(_aod_models_get "$CFG_VALID" "$agent" model)
    oe=$(_aod_models_get "$CFG_VALID" "$agent" effort)
  else
    # No valid line: take the agent's current value per key when it is an allowed
    # value, else the template value, else a neutral default.
    om=$cm
    oe=$ce
    if ! _aod_models_in_set "$om" "$_AOD_MODELS_ALLOWED_MODELS"; then
      om=${tm:-inherit}
    fi
    if ! _aod_models_in_set "$oe" "$_AOD_MODELS_ALLOWED_EFFORTS"; then
      oe=${te:-medium}
    fi
  fi
  nm=$om
  ne=$oe
  if [ "$key" = model ]; then
    nm=$val
    old=$om
  else
    ne=$val
    old=$oe
  fi
  if [ -n "$vl" ]; then
    if [ "$nm" != "$om" ] || [ "$ne" != "$oe" ]; then
      _aod_models_write_config replace "$vl" "$agent" "$nm" "$ne"
      cfg_changed=1
      if [ "$MACHINE" != 1 ]; then printf '✓ aod.models.yaml: %s %s %s → %s\n' "$agent" "$key" "$old" "$val"; fi
    fi
  else
    # An invalid first line for this agent (only under --skip-invalid) is rewritten
    # in place; otherwise a new line is appended.
    ag=""
    oldtok="-"
    while IFS=' ' read -r l reason ag iv _; do
      if [ -z "$l" ]; then continue; fi
      if [ "$ag" = "$agent" ]; then
        case "$reason:$key" in
          bad-model:model | pinned-id:model | bad-effort:effort) oldtok=$iv ;;
        esac
        _aod_models_write_config replace "$l" "$agent" "$nm" "$ne"
        break
      fi
      ag=""
    done <<EOF
$CFG_INV
EOF
    if [ "$ag" != "$agent" ]; then
      _aod_models_write_config append 0 "$agent" "$nm" "$ne"
    fi
    cfg_changed=1
    if [ "$MACHINE" != 1 ]; then printf '✓ aod.models.yaml: %s %s %s → %s\n' "$agent" "$key" "$oldtok" "$val"; fi
  fi
  aod_models_validate "$CONFIG"
  # Quiet only when the settings line already reported a change; otherwise sync
  # prints "Nothing to change." itself when the agent file is current too (RC-5).
  aod_models_sync "$agent" "$cfg_changed"
  return 0
}

# -----------------------------------------------------------------------------
# --offers
# -----------------------------------------------------------------------------

# aod_models_offers <old-template> <new-template>
aod_models_offers() {
  local old_list new_list a cm ce om oe nm ne key o n c l reason agent value extra
  _aod_models_check_config
  for a in "$1" "$2"; do
    if [ -L "$a" ] || [ ! -f "$a" ] || [ ! -r "$a" ]; then
      _aod_models_die 3 "$a is a symbolic link or can't be read; no offers computed."
    fi
  done
  aod_models_validate "$CONFIG"
  old_list=$(_aod_models_read_valid_list "$1") || exit 3
  new_list=$(_aod_models_read_valid_list "$2") || exit 3
  _aod_models_emit_invalids
  while IFS=' ' read -r a cm ce l; do
    if [ -z "$a" ]; then continue; fi
    om=$(_aod_models_get "$old_list" "$a" model) || continue
    nm=$(_aod_models_get "$new_list" "$a" model) || continue
    oe=$(_aod_models_get "$old_list" "$a" effort)
    ne=$(_aod_models_get "$new_list" "$a" effort)
    for key in model effort; do
      if [ "$key" = model ]; then o=$om; n=$nm; c=$cm; else o=$oe; n=$ne; c=$ce; fi
      if [ "$o" = "$n" ]; then continue; fi
      if [ "$c" = "$o" ]; then
        _aod_models_ev offer "$a" "$key" "$o" "$n"
      elif [ "$c" != "$n" ]; then
        _aod_models_ev yours "$a" "$key" "$c" "$n"
      fi
    done
  done <<EOF
$CFG_VALID
EOF
  _aod_models_overrides
  return 0
}

# -----------------------------------------------------------------------------
# Entry point
# -----------------------------------------------------------------------------

aod_models_main() {
  unset CDPATH # an exported CDPATH makes `cd` print and corrupts the pwd -P capture
  export LC_ALL=C
  local npos=0 pos1="" pos2="" pos3="" arg
  _AOD_MODELS_MODE=""
  ROOT=""
  CONFIG=""
  ALSO=""
  SKIP=0
  MACHINE=0
  _AOD_MODELS_BAD=0
  trap _aod_models_cleanup EXIT

  while [ $# -gt 0 ]; do
    arg=$1
    case "$arg" in
      sync | --check | --show | --set | --offers)
        if [ "$arg" = sync ] && [ -n "$_AOD_MODELS_MODE" ]; then
          # A second word "sync" after a mode is a stray positional.
          npos=$((npos + 1))
          case $npos in 1) pos1=$arg ;; 2) pos2=$arg ;; 3) pos3=$arg ;; esac
        else
          if [ -n "$_AOD_MODELS_MODE" ]; then _aod_models_usage_err "only one mode at a time"; fi
          _AOD_MODELS_MODE=${arg#--}
        fi
        ;;
      --root | --config | --also)
        if [ $# -lt 2 ]; then _aod_models_usage_err "$arg needs a value"; fi
        case "$arg" in
          --root) ROOT=$2 ;;
          --config) CONFIG=$2 ;;
          --also) ALSO=$2 ;;
        esac
        shift
        ;;
      --skip-invalid) SKIP=1 ;;
      --machine) MACHINE=1 ;;
      -h | --help)
        printf '%s\n' "$_AOD_MODELS_USAGE"
        return 0
        ;;
      -*) _aod_models_usage_err "unknown option '$arg'" ;;
      *)
        npos=$((npos + 1))
        case $npos in 1) pos1=$arg ;; 2) pos2=$arg ;; 3) pos3=$arg ;; *) _aod_models_usage_err "too many arguments" ;; esac
        ;;
    esac
    shift
  done
  if [ -z "$_AOD_MODELS_MODE" ]; then _AOD_MODELS_MODE=sync; fi

  case "$_AOD_MODELS_MODE" in
    sync)
      if [ "$npos" -gt 1 ]; then _aod_models_usage_err "sync takes at most one agent"; fi
      if [ "$npos" = 1 ] && ! _aod_models_agent_name_ok "$pos1"; then
        _aod_models_usage_err "agent name '$pos1' must be lowercase letters, digits and hyphens"
      fi
      ;;
    check | show)
      if [ "$npos" -gt 0 ]; then _aod_models_usage_err "--$_AOD_MODELS_MODE takes no arguments"; fi
      ;;
    set)
      if [ "$npos" != 3 ]; then _aod_models_usage_err "--set needs <agent> <model|effort> <value>"; fi
      if ! _aod_models_agent_name_ok "$pos1"; then
        _aod_models_usage_err "agent name '$pos1' must be lowercase letters, digits and hyphens"
      fi
      case "$pos2" in
        model)
          if ! _aod_models_in_set "$pos3" "$_AOD_MODELS_ALLOWED_MODELS"; then
            _aod_models_usage_err "model '$pos3' not allowed (allowed: $_AOD_MODELS_ALLOWED_MODELS)"
          fi
          ;;
        effort)
          if ! _aod_models_in_set "$pos3" "$_AOD_MODELS_ALLOWED_EFFORTS"; then
            _aod_models_usage_err "effort '$pos3' not allowed (allowed: $_AOD_MODELS_ALLOWED_EFFORTS)"
          fi
          ;;
        *) _aod_models_usage_err "unknown key '$pos2' (use model or effort)" ;;
      esac
      ;;
    offers)
      if [ "$npos" != 2 ]; then _aod_models_usage_err "--offers needs <old-template> <new-template>"; fi
      ;;
  esac

  if [ -z "$ROOT" ]; then
    ROOT=$(git rev-parse --show-toplevel 2>/dev/null) || ROOT=$PWD
  fi
  if [ "$ROOT" != "/" ]; then ROOT=${ROOT%/}; fi
  if [ -n "$ALSO" ] && [ "$ALSO" != "/" ]; then ALSO=${ALSO%/}; fi
  if [ -z "$CONFIG" ]; then CONFIG="$ROOT/aod.models.yaml"; fi
  AGENTS="$ROOT/.claude/agents"

  local rc=0
  case "$_AOD_MODELS_MODE" in
    sync)
      _aod_models_prepare 1
      aod_models_sync "$pos1" 0 || rc=$?
      ;;
    check) aod_models_check || rc=$? ;;
    show) aod_models_show || rc=$? ;;
    set) aod_models_set "$pos1" "$pos2" "$pos3" || rc=$? ;;
    offers) aod_models_offers "$pos1" "$pos2" || rc=$? ;;
  esac
  return "$rc"
}

# Run guard: execute only when invoked directly, not when sourced.
if [ "${BASH_SOURCE[0]}" = "$0" ]; then
  aod_models_main "$@"
  exit $?
fi
