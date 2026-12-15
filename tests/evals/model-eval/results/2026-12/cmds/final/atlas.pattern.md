---
description: Learn how this codebase implements a pattern, so new code can follow it
allowed-tools: Bash, Glob, Grep, Read, Write
argument-hint: [pattern, e.g. "api endpoint", "viewmodel", "background job"] [--save] [--force]
---

# SourceAtlas: Pattern

**Pattern:** $ARGUMENTS

Goal: someone about to add a new instance of this pattern should be able to do it the way this codebase already does, without reading anything else.

## Cache

Unless `--force` is given, check `.sourceatlas/patterns/<slug>.md` (slug = pattern lowercased, spaces→`-`, non-alphanumerics removed, max 50 chars). If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print the file, and stop.

## What a good answer covers

Investigate as much of the code as you need — the answer's value is in being complete and specific to this repo, not in being fast.

- **Best examples**: 2–3 canonical implementations (file:line), with short key snippets. If implementations vary (older vs newer style), say which one new code should copy.
- **The full recipe**: every file a new instance touches — registration, routing, DI wiring, schemas/contracts, generated code, permissions, config.
- **Conventions**: naming, location, base classes / helpers everyone uses, how errors and auth are handled.
- **Tests**: where tests for this pattern actually live (look next to the implementation too, not only in `test/` dirs), framework, how dependencies are mocked, plus any integration/e2e suite. If there are none, say so explicitly.
- **Pitfalls**: rules enforced by lint/CI/codegen checks, and mistakes the code shows people avoiding.
- **Step-by-step guide** to add a new one.

Every concrete claim needs a `path:line` citation you have actually read. Say so when something is inferred rather than seen.

## Output

Start with:
```
🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 <pattern>
```
Then sections: Overview · Best Examples · Key Conventions · Testing · Pitfalls · Step-by-Step Guide.
Optionally end with up to 2 suggested next commands (`/atlas.flow`, `/atlas.impact`, `/atlas.pattern`) with concrete arguments taken from what you found.

## --save

If `--save` is present, write the full output to `.sourceatlas/patterns/<slug>.md` and end with `💾 Saved to .sourceatlas/patterns/<slug>.md`.
