---
name: flow
description: Trace a business flow through the code, from entry point to its boundaries. Use when the user asks "how does X work", "what happens when X", "trace this flow", "where does this data come from", or "who calls X".
allowed-tools: Bash, Glob, Grep, Read, Write
argument-hint: '[flow or entry point, e.g. "user checkout", "from OrderService.create()", "who calls X", "error path of Y"] [--no-save] [--force]'
---

# SourceAtlas: Flow

**Flow:** $ARGUMENTS

Goal: someone debugging or changing this flow can follow it step by step, knowing where each step lives, what can go wrong, and where it leaves the codebase.

## Cache

Unless `--force` is given, check `.sourceatlas/flows/<slug>.md` (slug = flow lowercased, spaces→`-`, non-alphanumerics removed, max 50 chars). If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print it, and stop.

## What a good trace covers

Read the actual code along the path; don't stop at the first layer. Follow it across the client/server boundary, through middleware, helpers and query functions.

- **Entry point(s)**: where the flow starts (UI, route, CLI, job, event). If several candidates exist, pick the main one and name the others.
- **Main path**: ordered steps, each with `path:line`, what it does in business terms, and the data passed along.
- **Branches**: config/feature flags, modes (e.g. cloud vs self-hosted, cache on/off), auth variants, alternate paths such as 2FA or retries.
- **Error handling**: what fails, how it is reported, what the caller sees.
- **Boundaries**: where the flow leaves the code — network/API calls, database, cache, file system, keychain/secure storage, queues, third-party SDKs — and what is stored where.
- **Side effects & state**: tokens/sessions created, records written, events emitted, UI state changed.

If the request is a variant — reverse trace ("who calls X"), error path, data flow of a field, state machine, event/message trace, permission path, cache behavior — answer that question in the same spirit.

Every step needs a `path:line` you actually read. Mark anything inferred.

## Output

```
🗺️ SourceAtlas: Flow
───────────────────────────────
🔀 <flow> │ <N> steps
```
Then a numbered step list (ASCII tree or indented list, with `📍 path:line` per step and boundary markers like `[API]` `[DB]` `[CACHE]` `[FILE]` `[AUTH]`), followed by Branches, Error Handling, Boundaries, and Notable findings (risks, surprises).
Optionally end with up to 2 suggested next commands with concrete arguments.

## Save

Print the complete answer in chat first; the saved file is a copy of it, never a replacement. Then, unless `--no-save` is given, write the full output to `.sourceatlas/flows/<slug>.md` and end with `💾 Saved to .sourceatlas/flows/<slug>.md`.
