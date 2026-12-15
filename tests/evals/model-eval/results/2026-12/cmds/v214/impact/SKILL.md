---
name: impact
description: Analyze what is affected if a file, symbol, model, or API changes. Use when the user asks "what will break if I change X", "what depends on X", "is it safe to modify X", or before making significant code changes.
allowed-tools: Bash, Glob, Grep, Read, Write
argument-hint: '[target, e.g. "User model", "api /api/users/{id}", "src/lib/auth.ts"] [--no-save] [--force]'
---

# SourceAtlas: Impact

**Target:** $ARGUMENTS

Goal: before changing the target, the developer knows everything that depends on it, how risky the change is, and what to check.

## Cache

Unless `--force` is given, check `.sourceatlas/impact/<slug>.md` (slug = target lowercased, spaces and `/`→`-`, non-alphanumerics removed, max 50 chars). If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print it, and stop.

## What a good impact analysis covers

First pin down exactly what the target is and what it exports/exposes. Then find usages exhaustively — search by every exported name, not just the file name; use `ast-grep` if installed and plain grep is too noisy.

- **Definition**: what the target provides (functions, fields, endpoints, types) with `path:line`.
- **Direct dependents**: every importer / caller, grouped by layer or module, with counts.
- **Indirect dependents**: what depends on those (e.g. routes using a helper that uses the target), cross-module and client/server effects, serialized/persisted shapes (DB schema, API responses, stored tokens, caches) that would break old data.
- **Behavioral contracts**: invariants callers rely on (return types, error behavior, auth semantics, ordering).
- **Tests**: tests that exercise the target directly or indirectly, and gaps where dependents are untested.
- **Risk**: overall level with reasons; the riskiest call sites.
- **Checklist**: concrete steps to make the change safely.

Every claim needs a `path:line` you actually read; give real counts from searches, not estimates.

## Output

```
🗺️ SourceAtlas: Impact
───────────────────────────────
💥 <target> │ <N> dependents │ Risk: <LOW|MEDIUM|HIGH>
```
Then sections: Definition · Direct Dependents · Indirect / Cascade Impact · Contracts & Data · Tests · Risks · Migration Checklist.
Optionally end with up to 2 suggested next commands with concrete arguments.

## Save

Print the complete answer in chat first; the saved file is a copy of it, never a replacement. Then, unless `--no-save` is given, write the full output to `.sourceatlas/impact/<slug>.md` and end with `💾 Saved to .sourceatlas/impact/<slug>.md`.
