---
name: history
description: Git history analysis — hotspots, temporal coupling, knowledge map, and risks. Use when the user asks "what are the hotspots", "what files always change together", "who knows this code", "bus factor", or wants to understand code evolution before refactoring.
allowed-tools: Bash, Glob, Grep, Read, Write, AskUserQuestion
argument-hint: '(optional) [path or period, e.g. "src/", "last 6 months"] [--no-save] [--force]'
---

# SourceAtlas: History

**Scope:** $ARGUMENTS (default: whole repo, last 12 months)

Goal: show where change concentrates, which files secretly change together, who knows what, and what that means for risk — all computed from real git data.

## Cache

Unless `--force` is given, check `.sourceatlas/history.md`. If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print it, and stop.

## Data

Use the current branch (`HEAD`), not `--all`. Anchor the window on the newest commit's date, not today's date, so stale clones still get a real window. State the window and commit count you used.

Temporal coupling is hard to get right by hand — use code-maat:

```bash
# If missing, ask the user before installing (needs Java): download code-maat-1.0.4-standalone.jar
# from https://github.com/adamtornhill/code-maat/releases into ~/.sourceatlas/bin/
JAR="$HOME/.sourceatlas/bin/code-maat-1.0.4-standalone.jar"
SCOPE="<path from arguments, or . for whole repo>"
LOG=$(mktemp "${TMPDIR:-/tmp}/atlas-history.XXXXXX")
END=$(git log -1 --format=%cs); START=$(date -j -v-12m -f %F "$END" +%F 2>/dev/null || date -d "$END -12 months" +%F)
git log --numstat --date=short --no-merges --pretty=format:'--%h--%ad--%aN' --after="$START" -- "$SCOPE" > "$LOG"
java -jar "$JAR" -l "$LOG" -c git2 -a revisions        # hotspots
java -jar "$JAR" -l "$LOG" -c git2 -a coupling         # co-change pairs (degree %, avg revs)
java -jar "$JAR" -l "$LOG" -c git2 -a entity-ownership # who wrote what
```
If code-maat is unavailable, compute the same with `git log` and say so.

## What a good analysis covers

- **Hotspots**: top files by commit count; separate real code hotspots from churn noise (lockfiles, generated files, locale files, release-note/version bumps) and explain what drives each real one.
- **Temporal coupling**: strongest co-change pairs with counts/degree; call out ones that cross module/layer boundaries (hidden dependencies) vs expected ones (impl ↔ test, parallel implementations).
- **Knowledge map**: top contributors overall and per major area; merge identities of the same person (same email / name variants); separate bots from humans.
- **Timeline**: major events in the window (releases, large refactors, features added/removed) with dates.
- **Risks**: bus factor, fragile hotspots without tests, coupling that will bite the next change.

Every number must come from a command you ran.

## Output

```
🗺️ SourceAtlas: History
───────────────────────────────
📜 <repo> │ <window> │ <N> commits
```
Then sections: Hotspots (table) · Temporal Coupling (table) · Knowledge Map · Timeline · Risks · Recommendations.
Optionally end with up to 2 suggested next commands (e.g. `/sourceatlas:impact "<hotspot>"`).

## Save

Print the complete answer in chat first; the saved file is a copy of it, never a replacement. Then, unless `--no-save` is given, write the full output to `.sourceatlas/history.md` and end with `💾 Saved to .sourceatlas/history.md`.
