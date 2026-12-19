# Downstream Update Guide

**Purpose**: Step-by-step guide for AOD template adopters to safely pull upstream AOD-kit template updates into their customized projects.

**Script**: `scripts/update.sh`
**Slash command**: `/aod.update`
**Make target**: `make update`

**Direction**: `upstream → your project` — pulling the latest AOD-kit template changes into your local repo.

---

## Release Notes — Upstream deletions and renames (Feature 225)

Run `/aod.update` twice for this release: the first run installs the new updater, the second applies removals.

`/aod.update` runs the `update.sh` already installed in your project, not the one it fetches. Your first run with this release still uses the old updater: it copies in the new one and removes nothing. The second run uses the new updater and acts on upstream's retired-path list. The same applies if you skip this release and update straight to a later one from an earlier version.

### What changes

- **Upstream retirements now reach your project.** The kit ships `.aod/retired-paths.txt`, a list of template files upstream deleted or renamed. `/aod.update` removes the ones you never changed, fixes case-only renames such as `skill.md` → `SKILL.md`, and lists everything else for your review. See [Removals](#removals).
- **The list starts with #219's 37 retired paths.** If you already did the [v4 cleanup](#release-notes--v4-cleanup-feature-219) by hand, the second run finds nothing to remove. If you did not, it does most of that cleanup for you; files you changed or own still show under "needs your review".
- **JSON output is `schema_version` "1.1".** It adds a top-level `removals` array and fills the `removed` counts. Consumers pinned on the `"1."` prefix keep working; consumers that reject unknown keys must allow `removals`.
- **A signal now stops the run with a failure status** (129, 130, 141 or 143) and keeps the run dir under `.aod/update-tmp/`, like any other failure. That includes Ctrl-C at `scripts/update.sh`'s own confirmation prompt, which used to count as declining. A later run's cleanup reaps the dir.
- **A failed version-pin write now exits non-zero.** It used to report success.

---

## Release Notes — Model and effort settings (Feature 208)

Each agent's model and effort now live in one file you own, `aod.models.yaml` at the repo root, one line per agent: `tester: { model: sonnet, effort: medium }`. `/aod.models` shows and changes them, and `/aod.update` keeps them. The full guide is [`MODEL_EFFORT_CONFIG.md`](MODEL_EFFORT_CONFIG.md).

### Before you update

- **Write down any `model:` or `effort:` line you changed by hand** in `.claude/agents/*.md`. This update replaces the agent files with the template's versions, which now carry the template values. Afterwards, put your values back with `/aod.models set <agent> <model|effort> <value>`; from then on, updates keep them.
- `web-researcher` moves from `haiku` to `sonnet`, and every agent gains an `effort:` line. To keep `haiku`, run `/aod.models set web-researcher model haiku` after the update.

### Your first update with this release

- `aod.models.yaml` is copied in, because your project doesn't have it yet. It's copied only when missing and never overwritten after that.
- This first run still uses your **previous** `update.sh`, which doesn't know about settings. That's harmless: nothing is customized yet, and the incoming agents already match the new file.
- There are no new-default notices on this update. They start with the next one.

### Every later update

- Your settings are applied to the incoming agent files before the comparison. An agent you customized that the template didn't change no longer shows up as changed, and keeps your values.
- The preview adds a "Model settings (aod.models.yaml)" section when there's something to report: a broken line, a setting not applied yet, an agent file edited directly, a new default.
- **An agent file edited directly takes `aod.models.yaml`'s value** (a `differs` row). `/aod.update` lets you answer no and run `/aod.models` first to keep the agent file's value. A direct `scripts/update.sh --yes` doesn't ask: it reverts that edit, then prints `/aod.models set <agent> <key> <value>` as the way back.
- **New defaults are printed once.** `/aod.update` asks "adopt all, none, or pick?" only in an interactive run without `--yes`. `scripts/update.sh` run directly, `--yes`, and non-interactive or `--json` runs print the `new default:` lines and never change `aod.models.yaml`. The next update won't repeat them, so read them in that output, or adopt one later with `/aod.models set <agent> <key> <value>`.
- **"Already up to date" now works.** Before this release, every update reported changes because placeholder files were compared before your values were filled in. Now it prints `Already up to date (N custom settings)` and doesn't prompt.
- **One rare side effect:** if a personalized file in your project still holds raw `{{…}}` placeholders (for example one never filled in at init), the next update shows it as modified once and writes it with your values filled in.

### Commands without Claude

`Makefile` and `CLAUDE.md` are `merge` files, so this update doesn't add the new make targets or the `/aod.models` command line for you. The script works directly:

```bash
bash .aod/scripts/bash/models-sync.sh          # apply aod.models.yaml to the agent files
bash .aod/scripts/bash/models-sync.sh --check  # report mismatches; exits 1 if any
bash .aod/scripts/bash/models-sync.sh --show   # the settings table
```

To add the make targets, paste this into your `Makefile` (recipe lines start with a tab):

```make
models-sync: ## Apply aod.models.yaml model/effort settings to .claude/agents/
	@bash .aod/scripts/bash/models-sync.sh

models-check: ## Check agents match aod.models.yaml (exit 1 on drift)
	@bash .aod/scripts/bash/models-sync.sh --check
```

To list the command in your `CLAUDE.md`, add `- /aod.models — See and change each agent's model and effort` under Supporting commands.

---

## Release Notes — v4 cleanup (Feature 219)

This release removes dead scaffolding and renames one skill file. `/aod.update` does not delete files that upstream removed, so clean up your project with the steps below.

### Safe to delete

Upstream removed these paths and nothing reads them. Run from your repo root:

```bash
git rm -r --ignore-unmatch .claude/lib/
git rm -r --ignore-unmatch .claude/config/feature-flags.json
git rm -r --ignore-unmatch .claude/skills/~aod-build/
git rm -r --ignore-unmatch .claude/skills/~aod-project-plan/
git rm -r --ignore-unmatch .claude/skills/code-execution-helper/
git rm -r --ignore-unmatch .claude/skills/triad/
```

### Review first

You own these files, so `/aod.update` leaves them alone. Check them before you delete anything:

- `docs/devops/FEATURE_MATRIX.md` and `docs/devops/MIGRATION.md`: upstream removed both. Delete them if you have not customized them.
- `.claude/mcp-config.json`: Claude Code does not read this file. If it holds real servers, move them to `.mcp.json`, the file Claude Code reads, then delete it.
- The `AOD_*` feature-flag environment variables are now no-ops. You can unset them.

### Rename skill.md to SKILL.md

`.claude/skills/~aod-define/skill.md` is now `SKILL.md`. This snippet leaves only `SKILL.md` tracked on case-sensitive and case-insensitive checkouts, before or after `/aod.update`:

```bash
d='.claude/skills/~aod-define'; names="$(command ls "$d")"
if printf '%s\n' "$names" | grep -qx 'skill.md' && printf '%s\n' "$names" | grep -qx 'SKILL.md'; then
  git rm -q "$d/skill.md" && git add "$d/SKILL.md"   # case-sensitive FS, after /aod.update added SKILL.md
elif git ls-files --error-unmatch "$d/skill.md" >/dev/null 2>&1; then
  git mv "$d/skill.md" "$d/skill.md.tmp" && git mv "$d/skill.md.tmp" "$d/SKILL.md"
fi
git ls-files "$d"   # expect only .claude/skills/~aod-define/SKILL.md
```

Automated deletion propagation for `/aod.update` is tracked in [#225](https://github.com/davidmatousek/product-led-spec-kit/issues/225).

---

## Release Notes — Stack Pack Test Contract

This release introduces a **stack pack test contract requirement**: every app-stack pack's `STACK.md` must declare a machine-readable contract block under Section 7 (Testing Conventions) so `/aod.deliver` can validate E2E tests deterministically. See [`docs/stacks/TEST_COMMAND_CONTRACT.md`](../stacks/TEST_COMMAND_CONTRACT.md) for the canonical schema, examples, and lint exit codes.

A **one-release grace period** existed in the release prior to this one and has been removed (Feature 142 — Issue #142). Stack packs missing a contract block now fail delivery with an explicit error — migrate per [`docs/stacks/TEST_COMMAND_CONTRACT.md`](../stacks/TEST_COMMAND_CONTRACT.md).

> **Historical note**: The grace-period implicit-opt-out behavior was removed by Feature 142 (Issue #142). The prior release warned adopters that contract blocks would become mandatory; this release enforces that requirement. Adopters without contract blocks will see `e2e_validation.status = "error"` during `/aod.deliver`.

Run `bash .aod/scripts/bash/stack-contract-lint.sh stacks/<pack>/STACK.md` against each active pack to verify compliance before the next upstream update.

---

## What is this?

`/aod.update` applies the latest AOD-kit template updates to your project. It protects your customizations — product docs, architecture, brands, constitution, feature specs — and re-applies your placeholder values to personalized files so nothing leaks.

Running it regularly keeps your project aligned with new commands, skills, agents, governance rules, and security patches from upstream without manual merge work.

---

## When to run it

- **After a new AOD-kit release** — upstream tag changes trigger new `owned` + `personalized` file updates
- **Periodically** — a monthly cadence is typical; catches incremental improvements between major releases
- **Before starting a major new feature** — make sure your commands, skills, and rules reflect the latest best practices

Not required for routine daily development. AOD-kit releases are versioned, so you decide when to adopt.

---

## Prerequisites

- **git** >= 2.30 installed
- **bash** (macOS 3.2+ or Linux 4+)
- `.aod/aod-kit-version` exists (created by `scripts/init.sh` on fresh install)
- `.aod/personalization.env` exists (created by `scripts/init.sh`)
- `flock` is optional — a PID+nonce+timestamp fallback is used on macOS

If you installed AOD-kit before this mechanism shipped, you are a "pre-mechanism adopter" — `.aod/aod-kit-version` and `.aod/personalization.env` will be absent. See the [Bootstrap (pre-F129 adopters)](#bootstrap-pre-f129-adopters) section below for the one-command on-ramp that auto-discovers most values and writes both files atomically.

---

## Quick start

```bash
make update
```

That's it. The script will:

1. Acquire a lock to prevent concurrent runs
2. Verify staging dir is on the same filesystem (atomicity requirement)
3. Fetch the latest upstream tag into a temp dir
4. Download and hash the upstream `.aod/template-manifest.txt`
5. Categorize every file in the upstream repo (owned / personalized / user / scaffold / merge / ignore)
6. Validate operations (guard list, symlinks, path traversal)
7. Stage files, running placeholder substitution on personalized files
8. Show a preview grouped by category
9. Prompt for confirmation (skip with `--yes`)
10. Apply atomically: each file is `mv`'d into place, then retired files are removed and case renames fixed (see [Removals](#removals)), and `.aod/aod-kit-version` is updated last
11. Clean up staging on success; preserve it on failure for inspection

Expect the run to complete in under a minute for typical adopter projects (100-500 tracked files).

---

## Flags

| Flag | Default | Description |
|---|---|---|
| `--dry-run`, `-n` | false | Fetch + preview only. No writes outside the staging dir. Wins over `--apply`. |
| `--yes`, `-y` | false | Skip the confirmation prompt (still applies). |
| `--json` | false | Emit structured JSON (schema_version 1.1; 1.0 before Feature 225). No colors or progress. |
| `--edge` | false | Fetch upstream `main` HEAD instead of the latest tag. |
| `--force-retag` | false | Proceed even if the upstream tag SHA changed (supply-chain tripwire override; logs a warning). |
| `--upstream-url=<url>` | read from pin | Override the recorded upstream URL. Must be `https://` unless `--force-retag` is also passed. |
| `--apply` | context-dependent | Explicit apply flag. Default in interactive TTY when `CI` env is unset. `--dry-run` wins if both are passed. |
| `--help`, `-h` | — | Print help and exit. |

### Default behavior (when no explicit `--apply` / `--dry-run`)

- **Interactive TTY, `CI` env unset**: interactive confirm-then-apply (preview, prompt, user approves or declines)
- **`CI` env set**: `--dry-run` (automation safety net — pass `--apply` to override)
- **`--yes` passed**: skip the prompt but still apply (unless `--dry-run` is also passed)
- **stdin is NOT a TTY** (piped, redirected, cron): treat as `--dry-run` (fail-safe)

### Flag precedence

1. `--dry-run` ALWAYS wins: `--dry-run` + `--apply` = dry-run
2. `--yes` is orthogonal: it suppresses the confirmation prompt but does not force apply
3. `CI` env set + no explicit `--apply` / `--dry-run` → treat as `--dry-run`
4. Non-TTY stdin + no `--yes` / `--dry-run` → treat as `--dry-run` (cannot prompt)

---

## Exit codes

| Code | Meaning | What to do |
|---|---|---|
| 0 | Success (or dry-run completed) | Nothing — you're done |
| 1 | Generic failure | Read the error message; re-run with `--dry-run` to investigate. Also raised for a malformed upstream retired-path list, a retired file where upstream now needs a directory (or the reverse), and a failed removal or rename. See [Removals](#removals) |
| 2 | Lock contention | Another `/aod.update` is **actively** running (holder PID alive). Wait and retry. A lock left by a crashed/killed run (dead PID) is reclaimed automatically on the next run — no manual `rm` needed. |
| 3 | Missing prerequisites | `.aod/aod-kit-version` or `.aod/personalization.env` absent. See the [Bootstrap (pre-F129 adopters)](#bootstrap-pre-f129-adopters) section |
| 4 | Cross-filesystem staging | Staging dir is on a different filesystem than project root. Override with `AOD_UPDATE_TMP_DIR=<path-on-same-fs>` |
| 5 | Manifest coverage violation | Upstream has an uncategorized file. stderr lists each uncategorized path under `[aod] ERROR: manifest coverage violation — N upstream file(s) not categorized:` — this is the restored F132 diagnostic, not a new failure. File a bug report against AOD-kit upstream with the listed paths |
| 6 | Guard-list violation | Upstream manifest tried to write a user-owned path (e.g., `docs/product/**`). Supply-chain red flag — inspect upstream before retrying |
| 7 | Retag detected | Upstream tag SHA differs from recorded SHA (possible adversarial retag). Inspect, then retry with `--force-retag` if benign |
| 8 | Residual placeholder | Personalized file has `{{VAR}}` left after substitution. Add the missing placeholder to `.aod/personalization.env` and retry |
| 9 | Network failure | Check your network and upstream URL. Run with `--upstream-url=<url>` to override |
| 10 | User declined preview | Not an error — you said no at the prompt. Nothing written |
| 129, 130, 141, 143 | Stopped by a signal (HUP, INT, PIPE, TERM) | The run dir under `.aod/update-tmp/` is kept, and the pin is not advanced if the run stopped before it. If stderr printed a `cp -Rpn` restore command, see [Removals](#removals). In `--json` mode no final JSON is printed |

---

## Safety guarantees

- **Zero user-owned file writes**: files under `docs/product/**`, `docs/architecture/**`, `brands/**`, `.aod/memory/**`, `specs/**`, and `roadmap.md` / `okrs.md` / `CHANGELOG.md` are protected by a hardcoded guard list embedded directly in `scripts/update.sh`. Even a malicious or buggy upstream manifest cannot override this — the script halts with exit 6 if it tries.
- **Atomic version pin**: `.aod/aod-kit-version` is written last, via temp + `mv` on the same filesystem. Any mid-run failure leaves the pin either pre-update or post-update — never partial.
- **Lock contention safety**: primary concurrency path uses PID + nonce + timestamp (works without `flock`, which is absent on macOS). Nonce re-verify before lock removal prevents zombie-PID-reuse from deleting another runner's lock. A live holder always wins (exit 2); a lock whose holder PID is dead is reclaimed automatically on the next run, so a SIGKILL'd run never leaves you stuck with a manual `rm`.
- **No symlinks**: neither the fetched upstream tree nor the staged tree may contain symlinks. Rejected at validate phase.
- **No path traversal**: `..`, `~`, and absolute paths are rejected in manifest entries at parse time.
- **Retag detection**: upstream tag SHA is recorded in `.aod/aod-kit-version`. If the resolved SHA changes, the run halts (supply-chain defense against adversarial retagging) unless `--force-retag` is passed.
- **Staging preserved on failure, auto-reaped later**: `.aod/update-tmp/<uuid>/` is kept for inspection when any phase after fetch fails, when a signal stops the run, or when a SIGKILL leaves it behind. You don't need to clean it manually — a later run's startup GC sweep reaps stale staging dirs (older than 7 days, or superseded by a newer failure), keeping the directory bounded. The most recent failure is always kept for debugging. Two exceptions protect removed files: a dir whose `removed/` holds a file is not reaped within the 7 days, and a dir whose `kept/` or `pending/` holds anything is never reaped at all (see [Removals](#removals)).
- **Fail-safe automation**: non-TTY stdin or `CI` env set defaults to `--dry-run`. You cannot accidentally write from a cron job or piped script. That covers removals and renames too: they run only after your confirmation or `--yes`.
- **Removals are fingerprint-gated**: a retired file is removed only when its category is `owned` and its bytes match a version the kit actually shipped. Anything else (your edits, your own files, symlinks, files the updater cannot read or move) is listed for review and left alone.
- **Nothing is deleted outright**: a removed file is moved into the run's quarantine (`.aod/update-tmp/<uuid>/removed/`), and a case rename is a two-step `mv` that keeps the bytes. Emptied directories are pruned with `rmdir` only, so a directory that still holds anything stays.
- **Protected paths stay protected in any letter case**: retired-path entries never touch the guard list above, the updater's own files and state (`scripts/update.sh`, `.aod/scripts/bash/template-*.sh`, `.aod/template-manifest.txt`, `.aod/retired-paths.txt`, `.claude/commands/aod.update.md`, the version pin, the lock, `.aod/personalization.env`, `.aod/update-tmp/`), or anything under a `.git` directory. Paths are compared ignoring case, so `Docs/Product/x` is guarded like `docs/product/x`.
- **Your edits during an update are never overwritten**: a file that changes between the check and the removal is put back with a link that refuses to replace an existing file, or, when that is not possible, kept at `.aod/update-tmp/<uuid>/kept/<path>`.
- **The git index is never written**: when a case rename leaves your git index on the old name, the update prints the `git mv` commands and you run them.

---

## Removals

Upstream ships `.aod/retired-paths.txt`, a list of template files it has deleted or renamed. Each entry records the file's category at retirement and a SHA-256 fingerprint of every version the kit shipped. `/aod.update` reads the list from the upstream it just fetched and decides each retired path that is still in your project. An upstream without the list means no removals and no message.

Removals and renames are writes. They run only after your confirmation or `--yes`, never with `--dry-run`, and never in the non-TTY or `CI` default.

**Run `/aod.update` twice for the release that introduces removals** (Feature 225). The first run installs the updater that knows about the list; the second applies the removals. See the [release notes](#release-notes--upstream-deletions-and-renames-feature-225).

### What the preview shows

```
Removals (from upstream's retired-path list)
  will remove (30):
    .claude/lib/version/detect.sh
    ...
  will rename (1):
    .claude/skills/~aod-define/skill.md → SKILL.md
  needs your review (6):
    .claude/skills/~aod-build/README.md      modified (differs from every shipped version)
    docs/devops/FEATURE_MATRIX.md            user
    .claude/mcp-config.json                  scaffold
    ...
    Nothing was changed. See docs/guides/DOWNSTREAM_UPDATE.md#removals for what to do.
```

Empty groups are left out, and the whole section is left out when none of the retired paths is in your project. When the only items are reviews or warnings, nothing would be written: the section prints after the `Already up to date` line, and the run exits 0 without asking. When removals or renames are the only changes, there is no `Already up to date` line and you are asked to confirm.

### What is removed

- **will remove**: a retired file whose category is `owned` and whose bytes match a version the kit shipped. Apply moves it into the run's quarantine, `.aod/update-tmp/<run>/removed/<path>`, which is deleted when the run succeeds.
- Directories the removals emptied are then pruned with `rmdir`, deepest first. The repo root, a symlinked directory, and any directory on the path to a file upstream still ships are never pruned. A leftover file such as `.DS_Store` keeps its directory.
- If a run fails part-way, rerunning it is safe: files already removed are simply no longer there. Directories that run emptied are not pruned by the rerun; they are empty, and git does not track empty directories.

### What is renamed

- **will rename**: a case-only rename, where your file differs from the upstream name only in the case of the file name, such as `skill.md` → `SKILL.md`. The file is renamed in two steps through a temporary name; its bytes do not change and it is never deleted.
- The update never writes your git index. If the index still lists the old name, the output prints the two `git mv` commands that record the rename; run them yourself.
- If a rename fails, the output names a `.aod-case.<hex>` file in the same folder (in `--json` mode it is printed on stderr). It holds your original bytes. Compare it with the file now at the new name, keep the one you want (`mv` it into place if the new name is free), and delete the other. Nothing removes it automatically.
- After a failed update that renamed files, check `git ls-files` for the old case: the `git mv` hint may not have printed.

### What needs your review, and why

Nothing is done to these files. Each line shows a reason:

| Reason | Why the update left it alone |
|---|---|
| `modified` | The file differs from every version the kit shipped: you edited it. Files that `init.sh` personalized, such as ones where `{{PROJECT_NAME}}` was replaced with your project name, also show as `modified`, because their bytes are now yours. |
| `user`, `scaffold`, `merge`, `personalized`, `ignore` | The file's category says you own it or it is merged by hand. The update only removes `owned` files. A case-only rename shows `user` or `ignore` when the file with the new name is in that category; the update never renames a file you own. |
| `not-a-file` | The path is a symlink, a directory, or something else that is not a regular file, or it sits under a symlinked directory. If your `.claude/` is a symlink (for example to share config between projects), every retired path under it shows here. That is deliberate: the update fails closed rather than follow the link. |
| `unreadable` | The file could not be read or hashed (permissions, for example). |
| `not-writable` | The folder holding the file is not writable, so it could not be moved. |
| `case-ambiguous` | More than one upstream file matches the name when case is ignored, so the update will not guess which one it is. |
| `case-dir` | The name differs from upstream's in the case of a folder, not just the file name. Only file-name case is fixed automatically; rename the folder yourself. |

**Keeping a review item is fine.** The list is informational. It repeats on each update until the file is gone. If you no longer want a file, `git rm` it yourself.

### Warnings

- `guarded`: the path is protected (the guard list, the updater's own files and state, or anything under `.git`; see [Safety guarantees](#safety-guarantees)). It is never touched, and the run still exits 0.
- `live-upstream`: the path is on the retired list but upstream still ships it. That is a mistake in the list; report it to the template maintainer. Nothing is done.

### When removals do not run

The Removals section can be a single line instead. The rest of the update still runs, and the exit code is 0.

| Message | What to do |
|---|---|
| `Removals: skipped — retired-paths.txt format <N> is newer than this updater; run /aod.update again after this update.` | Upstream's list uses a newer format. This update installs a newer updater; run `/aod.update` again to apply removals. |
| `Removals: disabled — .aod/scripts/bash/template-retired.sh is missing.` | The removals library is missing or could not be loaded. It ships with the kit, so run `/aod.update` again once this update has completed. If the line repeats after an update has completed, restore `.aod/scripts/bash/template-retired.sh` from git or report it. |
| `Removals: disabled — .aod/scripts/bash/template-retired.sh API mismatch (expected 1).` | The removals library and `scripts/update.sh` come from different releases. Run `/aod.update` again once this update has completed. |

These print only when upstream ships a retired-path list. In `--json` output, `removals` is `[]` and `warnings[]` carries `removals: skipped (list format <N> is newer than this updater)`, `removals: disabled (library missing)` or `removals: disabled (library API mismatch)`.

### Restoring a removed file

- **After a successful run**, the quarantine is deleted with the run dir. Restore the file from git: `git checkout <rev> -- <path>`, where `<rev>` is a commit from before the update. If your project is not a git repo, take the file from the kit's history.
- **After a failed run**, the output prints the quarantine path and a restore command:

  ```bash
  cp -Rpn '<run>/removed/.' '<root>/'
  ```

  `-n` never overwrites a file that exists now. A run dir whose `removed/` holds files is kept for at least 7 days; after that, a later run may reap it. Everything in `removed/` matched a shipped version, so it is also recoverable from the kit's history.

### Files moved aside but not checked (`pending/`)

Each removal first moves the file into `.aod/update-tmp/<run>/pending/`, checks it, and only then moves it on to `removed/`. If the run is killed in between (Ctrl-C, a signal, a crash), the file stays in `pending/`: it was moved but never checked. Files in `pending/` are never deleted automatically. The run dir is kept, the output names each path, and later runs remind you. Put them back with:

```bash
cp -Rpn '<run>/pending/.' '<root>/'
```

`-n` never overwrites a file that exists now, and missing parent folders are created. Once you have what you need, delete the run dir.

### Copies kept because a file changed during the update (`kept/`)

If a file changes after the update checked it and before it was moved (you edited it, or something replaced it), your version is never overwritten. Usually the file is put back where it was and reported `changed-since-plan`. When it cannot be put back safely, your copy is kept at `.aod/update-tmp/<run>/kept/<path>`, the output says where, and later runs print:

```
[aod] note: kept or unverified files from an earlier update are in <dir> (see DOWNSTREAM_UPDATE.md#removals)
```

A run dir with anything in `kept/` is never reaped. Move your copy where you want it, then delete the run dir to stop the reminder. If a directory appeared at the file's path during the update, a `[note ]` line may also name a stray link inside that directory; it holds your bytes, so check it before deleting anything. On filesystems without hard links (exFAT, some network or FUSE mounts), every file changed during an update ends up in `kept/`.

### Retired file where upstream now needs a directory

If a retired file in your project sits where upstream now has a directory, or the reverse, the update stops before writing anything (exit 1). Paths are compared ignoring case. The message names the path; move or remove it, then run `/aod.update` again. This only happens when the conflicting file is in your project.

### Upstream can change between preview and apply

`/aod.update` previews with one run and applies with a second, and the apply run fetches upstream again. If upstream published new retirements in between (most likely with `--edge` or an untagged kit), the apply can act on entries your preview did not show. Each one still passes the same checks, so the apply can only remove unchanged `owned` template files, or make case renames, which never delete bytes. To preview and apply from a single fetch, run `scripts/update.sh` in a terminal and answer its own prompt. This needs a TTY and no `CI` variable set; otherwise the run falls back to a dry-run.

---

## FAQ

### Can I roll back an update?

Yes — `.aod/aod-kit-version` records the previous tag + SHA before each update. To roll back:

1. Use `git` to revert the files that were changed (your repo is a git repo, right?)
2. Restore the previous `.aod/aod-kit-version` from git history

Because every update advances the pin atomically, a roll-back is just a git revert of the commits the update produced.

### What if my local changes conflict with upstream?

`/aod.update` NEVER touches files in the user-owned guard list (product docs, architecture, brands, constitution, specs, roadmap/OKRs/CHANGELOG). So your personal customizations are safe by construction.

For `owned` files (commands, skills, agents, scripts), upstream wins — if you've locally customized a file marked `owned`, your changes are overwritten. If you want to keep customizations, fork the file to a different path or discuss with AOD-kit maintainers about marking it `personalized` or `merge`.

For `personalized` files, the upstream template ships with `{{PLACEHOLDER}}` tokens and your `.aod/personalization.env` values are re-applied on each update — so your project-specific content survives intact.

### Where does it download upstream from?

The recorded URL in `.aod/aod-kit-version` is the canonical source. By default, `scripts/init.sh` points it at the public AOD-kit repo on GitHub. Override per-run with `--upstream-url=<url>` (must be `https://`; add `--force-retag` to change the recorded URL).

### How does it know which files are mine vs the template's?

Upstream ships a `.aod/template-manifest.txt` that categorizes every file in the AOD-kit template repo (`owned`, `personalized`, `user`, `scaffold`, `merge`, `ignore`). `/aod.update` fetches this manifest fresh on every run, hashes it, and compares to the hash recorded in `.aod/aod-kit-version`. Any `user → owned|personalized|scaffold|merge` transitions (which would expand what upstream owns) are flagged as security warnings in the preview.

On top of the manifest, the hardcoded guard list in `scripts/update.sh` unconditionally protects your most sensitive paths — the manifest cannot override it.

### Can I run it in CI?

Yes. `CI` env set defaults to `--dry-run`, which is the automation-safe mode. If you want to auto-apply in CI (e.g., a scheduled bot), pass `--apply --yes`. Use `--json` for machine-readable output.

### What's the `merge` category?

Files marked `merge` (e.g., `Makefile`, `.gitignore`) require human judgment when they change — P0 behavior is "warn and skip" (the preview lists the change, the apply phase leaves your local copy alone). A future release will add interactive merge assistance; for now, after each update run, inspect merge-category files with `git diff upstream/main` (via `/aod.sync-upstream`) and apply changes manually.

### How long does a typical run take?

Under 1 minute for 100-500 tracked files (SC-001 target: <5 minutes). Preview renders in under 30 seconds. The staging + apply phase is dominated by filesystem `mv` calls, which are fast on local disks.

---

## README Lifecycle

The root `README.md` and `.aod/scaffold/README.md` have distinct lifecycle roles. Understanding the split helps when customizing your project's README and when running `/aod.update`.

### The two files

| File | Role | Manifest category | Owner |
|---|---|---|---|
| `README.md` (root) | Your project's hand-edited README. Public-facing on your repo's GitHub landing page. | `user|` (silent skip on update) | You — edit freely. |
| `.aod/scaffold/README.md` | Token-bearing seed used by `init.sh` during bootstrap. Never rendered to a public surface; lives buried under `.aod/`. | `owned|` (refreshed verbatim on update) | Upstream — do not hand-edit. |

### What happens at each lifecycle moment

**Clone** — When you `git clone` AOD Kit (or the consumer-facing template repo), GitHub renders the root `README.md` as a polished marketing landing page describing AOD itself. The scaffold under `.aod/scaffold/` is not rendered anywhere — it's just a file waiting for `init.sh`.

**`make init` (one-shot bootstrap)** — `scripts/init.sh` copies `.aod/scaffold/README.md` over the root `README.md`, then `replace_in_files()` substitutes all `{{PROJECT_NAME}}` and other tokens with the values you provided at the prompts. The result: your root `README.md` describes *your* project, with your project name baked in.

> **`make init` is one-shot per project.** Re-running it overwrites your customized root `README.md` with the scaffold (then re-substitutes tokens). If you want to refresh tokens after init, edit `README.md` directly — do not re-run `init.sh`. This matches the existing init.sh behavior; the scaffold copy step (Feature 169) does not change it.

**`/aod.update` (periodic upstream sync)** — Because root `README.md` is classified `user|`, `/aod.update` **silently skips it** — no preview, no warning, no overwrite. Your customizations are safe forever after init. `.aod/scaffold/README.md` is `owned|`, so upstream improvements to the scaffold flow through automatically (you'll see it as `update` or `skip` in the preview).

### Why the scaffold persists after init

After `make init` runs, `.aod/scaffold/README.md` remains in your repo. This is intentional: future `/aod.update` runs may refresh it from upstream so a *fresh re-clone* of the AOD template still has the latest scaffold. The scaffold is never re-substituted on your side (that would defeat its purpose as a seed for re-clone scenarios). You can leave it alone — it is `owned|` and managed by upstream.

If you don't expect to re-init or re-clone, deleting `.aod/scaffold/` is harmless. `init.sh` will still run for fresh installs because it has a defensive existence check on the file. But removing it offers no upside, and `/aod.update` would re-add it on the next run.

---

## Bootstrap (pre-F129 adopters)

If you installed AOD-kit before Feature 129 (the `/aod.update` mechanism) shipped, your repo is missing two prerequisite files that `make update` expects: `.aod/aod-kit-version` and `.aod/personalization.env`. Running `make update` in this state exits with code 3 ("missing prerequisites"). This section walks you end-to-end from "error" to "updated" without external references.

The bootstrap command auto-discovers 8 of the 12 canonical placeholder values from your repo state (manifest files, git config, `gh` metadata) and prompts you for 4 architecture values (database, vector store, auth provider, cloud provider). After a confirmation summary, it writes both prerequisite files atomically using the F129-delivered helpers. You stay in control — no file is touched until you confirm, and the overwrite-guard refuses to clobber an existing bootstrap.

### Dual-repo model

This template spans two repositories: `product-led-spec-kit` (PLSK) is the meta-template repo where the methodology, governance, and helper scripts are authored; `agentic-oriented-development-kit` (AOD-kit) is the downstream-facing upstream that adopters track via `/aod.update`. PLSK syncs its deliverables into AOD-kit; your adopter project pulls from AOD-kit. The bootstrap command always targets AOD-kit as the upstream — never PLSK. A dedicated PLSK-fingerprint guard (FR-002-b) refuses to bootstrap if the working tree looks like PLSK itself, preventing a confused-deputy scenario where you accidentally run bootstrap inside the meta-template.

### Walkthrough

1. **Verify you are a pre-F129 adopter.** From your project root:

   ```bash
   ls -la .aod/aod-kit-version .aod/personalization.env
   # Both files should be absent (ls will report "No such file or directory")
   ```

   If either file exists, you are already bootstrapped — do not run bootstrap; run `make update` directly.

2. **Set the 4 always-prompt env vars** (only required for `--yes` mode; interactive mode will prompt):

   ```bash
   export AOD_BOOTSTRAP_TECH_STACK_DATABASE=Postgres
   export AOD_BOOTSTRAP_TECH_STACK_VECTOR=pgvector
   export AOD_BOOTSTRAP_TECH_STACK_AUTH=JWT
   export AOD_BOOTSTRAP_CLOUD_PROVIDER=Vercel
   ```

   Substitute your own values. See the troubleshooting table below for what happens if any of these are unset in `--yes` mode.

3. **Run the bootstrap**. For interactive mode (recommended for first-time adopters):

   ```bash
   make update-bootstrap
   ```

   For unattended / CI usage:

   ```bash
   make update-bootstrap YES=1
   ```

4. **Review the summary table**. Interactive mode displays all 12 canonical values with confidence markers (`high` / `prompt` / `low`) before writing. Expected format:

   ```
   Resolving upstream URL... https://github.com/davidmatousek/agentic-oriented-development-kit.git
   Fetching upstream (shallow clone)... done
   Computing manifest SHA-256... done
   Auto-discovering 8 canonical values... done

   +------------------------------+-----------------+------------+
   | Field                        | Value           | Confidence |
   +------------------------------+-----------------+------------+
   | PROJECT_NAME                 | my-project      | high       |
   | PROJECT_DESCRIPTION          | (none found)    | low        |
   | GITHUB_ORG                   | my-org          | high       |
   | GITHUB_REPO                  | my-project      | high       |
   | AI_AGENT                     | Claude Code     | prompt     |
   | TECH_STACK                   | Python          | high       |
   | TECH_STACK_DATABASE          | Postgres        | prompt     |
   | TECH_STACK_VECTOR            | pgvector        | prompt     |
   | TECH_STACK_AUTH              | JWT             | prompt     |
   | RATIFICATION_DATE            | 2025-11-01      | high       |
   | CURRENT_DATE                 | 2026-04-24      | high       |
   | CLOUD_PROVIDER               | Vercel          | prompt     |
   +------------------------------+-----------------+------------+

   Confirm and write? [y/N]: y
   Writing .aod/personalization.env... done
   Writing .aod/aod-kit-version... done

   Bootstrap complete. Next: make update --check-placeholders && make update --dry-run
   ```

   Answer `y` to write both files, or `n` to decline cleanly (exit 0, no writes, staging dir cleaned up).

5. **Verify the writes succeeded**:

   ```bash
   cat .aod/aod-kit-version
   cat .aod/personalization.env
   bash -c 'set -e; source .aod/personalization.env; echo "sourced OK, PROJECT_NAME=$PROJECT_NAME"'
   ```

   The `source` command must succeed with zero parse errors — this proves the conditional-quoting contract is intact.

### Conditional-quoting convention

The `aod_template_init_personalization` helper applies a conditional-quoting rule when writing `.aod/personalization.env`: values matching the regex `^[A-Za-z0-9._/:@+=-]+$` are written **bare** (unquoted), and all other values are written **double-quoted**. This rule exists so that routine values (hostnames, project names, semantic versions, simple paths) stay readable while values containing shell metacharacters (spaces, quotes, `$`, `;`, `&`, etc.) stay safe under `source`. An external F129 adopter review (2026-04-19) surfaced this requirement as previously undocumented — adopters hand-crafting the file before bootstrap shipped hit silent shell-injection / source failures because the rule was implicit. If you hand-edit `.aod/personalization.env` after bootstrap, apply the same rule: bare for simple values matching `^[A-Za-z0-9._/:@+=-]+$`, double-quoted otherwise.

### Troubleshooting

| Symptom / exit code | Likely cause | Fix |
|---|---|---|
| Exit 2 immediately, stderr `refusing to overwrite existing .aod/aod-kit-version` | The repo is already bootstrapped (file exists with any content) | This is the overwrite-guard working as designed. Either you are not a pre-F129 adopter (skip bootstrap, run `make update` directly), or you want to re-bootstrap — in which case move the existing file aside first: `mv .aod/aod-kit-version .aod/aod-kit-version.bak` |
| Exit 2 immediately, stderr `refusing to bootstrap from within PLSK itself` | PLSK-fingerprint guard triggered because you are running from inside the `product-led-spec-kit` meta-template, not from a downstream adopter project | Change directory to your actual adopter project (the repo that tracks AOD-kit as upstream) and retry |
| Exit 9 | Upstream URL unreachable (no network, DNS failure, GitHub outage, firewall) | Check connectivity; optionally set `AOD_UPSTREAM_URL=file:///path/to/local/clone` to bootstrap from a local clone for air-gapped testing |
| Error about `gh: command not found` during auto-discovery | `gh` CLI is not installed; auto-discovery for `GITHUB_ORG` / `GITHUB_REPO` / `PROJECT_DESCRIPTION` degrades | In interactive mode, the command prompts for those fields. In `--yes` mode, set `AOD_BOOTSTRAP_GITHUB_ORG` / `AOD_BOOTSTRAP_GITHUB_REPO` / `AOD_BOOTSTRAP_PROJECT_DESCRIPTION` explicitly, OR install `gh` from https://cli.github.com/ |
| `bash: declare: -A: invalid option` or similar | You are running on macOS system bash (3.2), but a newer bash feature slipped into the code path | File a bug report — all code in this project is bash 3.2 compatible per the CLAUDE.md constraint. Meanwhile, install a newer bash (`brew install bash`) and invoke explicitly: `/opt/homebrew/bin/bash scripts/update.sh --bootstrap` |
| Exit 1 in `--yes` mode, stderr names a specific `AOD_BOOTSTRAP_*` variable | `--yes` mode refuses to proceed when any always-prompt field (database / vector / auth / cloud) or low-confidence auto-discovered field lacks an env var override | Export the named variable and retry. There is no global `--accept-all-defaults` escape hatch by design — each field is addressable individually |

### Next steps

Once bootstrap succeeds, run these two follow-up commands in order to clean up any legacy placeholder drift and preview the first real update:

```bash
make update --check-placeholders   # Detect any legacy {{PLACEHOLDER}} names not in the canonical 12 (per FR-010 scanner behavior)
make update --dry-run              # Preview the first upstream update without writing
```

`make update --check-placeholders` is the drift detector. It scans every git-tracked file (excluding documentation-literal paths like PRDs, specs, `.claude/`, and `CHANGELOG.md`) and reports occurrences of legacy names like `{{DATABASE_TYPE}}` or `{{VECTOR_DB}}` with a version-stamped migration table. Exit code 13 signals drift found; exit 0 means clean. `make update --dry-run` then shows you exactly what the first real update would change, with no writes outside the staging directory — safe to run multiple times. Once both commands are clean and the preview looks right, run `make update` to apply.

---

## Troubleshooting

| Problem | Solution |
|---|---|
| "Missing .aod/aod-kit-version" | You're a pre-mechanism adopter. See the [Bootstrap (pre-F129 adopters)](#bootstrap-pre-f129-adopters) section for the one-command on-ramp |
| "Cross-filesystem staging" (exit 4) | Set `AOD_UPDATE_TMP_DIR=<path-on-same-fs-as-project-root>` and retry |
| "Lock contention" (exit 2) | Another run is **actively** running. Check `cat .aod/update.lock` for the holder PID and confirm it's alive (`ps -p <pid>`). A dead-PID lock self-heals on the next run; only remove `.aod/update.lock` by hand if a live holder is genuinely stuck |
| "Manifest coverage violation" (exit 5) | Expected adopter-visible diagnostic restored by Feature 132 (Issue #132, PR #152). stderr header is `[aod] ERROR: manifest coverage violation — N upstream file(s) not categorized:` followed by a hyphen-prefixed list. **This is not a new failure** — it is the safety net becoming visible. Copy the listed paths into a bug report against AOD-kit upstream |
| "Guard-list violation" (exit 6) | Upstream is trying to write a user-owned path. Inspect the manifest, report to AOD-kit upstream, retry once resolved |
| "Retag detected" (exit 7) | Upstream tag SHA changed. Investigate first (`git log` on upstream); retry with `--force-retag` if benign |
| "Residual placeholder" (exit 8) | Upstream introduced a new placeholder. Add it to `.aod/personalization.env` and retry |
| "Network failure" (exit 9) | Check network; verify upstream URL is reachable; retry |
| Preview shows unexpected changes | Run `make update --dry-run --json | jq` for full detail; inspect staging dir under `.aod/update-tmp/<uuid>/` |

---

## Full walkthrough example

```bash
# Fresh adopter, ran init.sh a week ago; new AOD-kit tag released yesterday.
cd my-project
cat .aod/aod-kit-version           # pins v2.0.0

make update --dry-run              # preview v2.0.0 -> v2.1.0
# See 8 changes: 6 owned (new commands), 2 personalized (rule updates).

make update                        # interactive: preview, confirm, apply
# [apply] .claude/commands/aod.foo.md         (copy)
# [apply] .claude/rules/scope.md              (substitute)
# [skip ] CLAUDE.md                           (merge category, P0 defer)
# [apply] .aod/aod-kit-version                (atomic write)
# [done ] Update complete in 23 seconds.

cat .aod/aod-kit-version           # now pins v2.1.0
git diff .claude/commands/         # inspect what changed
git commit -am "chore: update AOD-kit template to v2.1.0"
```

---

## Recommended update cadence

- **Monthly**: Check for upstream changes on the first week of each month (`make update --dry-run`)
- **On-demand**: When upstream releases important bug fixes or new features
- **Before new features**: Update before starting major new feature work

---

## Reference

- **Script source**: `scripts/update.sh`
- **Slash command**: `.claude/commands/aod.update.md`
- **Make target**: `Makefile` (search for `update:`)
- **CLI contract**: [`specs/129-downstream-template-update/contracts/cli-contract.md`](../../specs/129-downstream-template-update/contracts/cli-contract.md)
- **Manifest schema**: [`specs/129-downstream-template-update/contracts/manifest-schema.md`](../../specs/129-downstream-template-update/contracts/manifest-schema.md)
- **Version pin schema**: [`specs/129-downstream-template-update/contracts/version-schema.md`](../../specs/129-downstream-template-update/contracts/version-schema.md)
- **JSON output schema**: [`specs/129-downstream-template-update/contracts/json-output-schema.md`](../../specs/129-downstream-template-update/contracts/json-output-schema.md)
- **Predecessor (archived)**: [`archive/UPSTREAM_SYNC.md`](archive/UPSTREAM_SYNC.md) — the older `scripts/sync-upstream.sh` walkthrough, superseded by this guide
