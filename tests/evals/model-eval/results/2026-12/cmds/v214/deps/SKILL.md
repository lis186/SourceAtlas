---
name: deps
description: Dependency / SDK analysis — usage inventory or upgrade impact for a library, framework, SDK, or runtime. Use when the user asks "upgrade to X", "migrate from X to Y", "what breaks if we upgrade", "how much work is the iOS / Android / React / Python migration", or wants to audit usage of a specific library.
allowed-tools: Bash, Glob, Grep, Read, Write, WebSearch, WebFetch
argument-hint: '[target, e.g. "react", "pandas 1.x → 2.x", "iOS 26", "Android API 36", "Python 3.13"] [--no-save] [--force]'
---

# SourceAtlas: Deps

**Target:** $ARGUMENTS

Goal: know exactly how this codebase depends on the target, and — if a version is given — what an upgrade will break, allow, or require.

## Cache

Unless `--force` is given, check `.sourceatlas/deps/<slug>.md` (slug = target lowercased, spaces/arrows→`-`, non-alphanumerics removed, max 50 chars). If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print it, and stop.

## Mode

- **Inventory** (no version given, e.g. `react`, `pydantic`): where and how the target is used.
- **Upgrade** (version given): inventory plus upgrade impact. Read the target as:
  - `iOS 26`, `Android 15`, `minSdk 35`, `Python 3.13` → raise the **minimum** supported OS/runtime to that version. Old-version code paths become dead; newer APIs become usable unconditionally.
  - `Android API 36`, `targetSdk 36` → raise the **targetSdk**. The behavior changes for apps targeting that level apply; minSdk and `Build.VERSION.SDK_INT` guards stay unless the user also raises minSdk.
  - `iOS SDK 26`, `Xcode 26`, `compileSdk 36` → build with the newer SDK/toolchain; the minimum stays the same.
  - `react 18 → 19`, `pandas 2` → major library upgrade.

Most of the work is in the code. For upgrades, your memory of release notes may be out of date: when a specific breaking or behavior change matters to a usage you found, confirm it against the official migration guide / release notes (WebSearch + WebFetch) and cite the URL. Don't spend the analysis reading docs for changes this code never touches.

## What a good analysis covers

- **Current state**: declared versions/constraints and every place they are set — all manifests including nested/local packages and submodules, lockfiles, build settings, deployment/min/target SDK, CI toolchains — with `path:line`. If the requested upgrade is already done or partly done, say so first. Distinguish runtime requirements from optional extras, dev/test/docs groups, and CI matrices.
- **Usage inventory**: every usage point grouped by API / category, with real counts from searches (`ast-grep`, if installed, gives precise matching); highlight the modules that depend on it most. Imports and calls are only part of it — also find subclasses of its types, implementations of its hooks/protocols/callbacks, re-exports to your own users, private/internal APIs reached into, version-conditional code, and compatibility shims.
- **Upgrade impact** (upgrade mode):
  - breaking or behavior changes that actually apply to this code, with each affected `path:line`
  - deprecated APIs in use and their replacements
  - version checks (`#available`, `@available`, `Build.VERSION.SDK_INT`, `sys.version_info`, feature flags) that become dead code
  - compatibility of related third-party dependencies
  - new APIs worth adopting
- **Risk and effort**: what is risky, what is mechanical, and a migration checklist.

Only report what applies to this codebase; don't list generic changes with no usage here.

## Output

```
🗺️ SourceAtlas: Deps
───────────────────────────────
📦 <target> │ <inventory|upgrade from → to> │ <N> usage points
```
Then sections: Current State · Usage Inventory · Upgrade Impact (upgrade mode) · Risks · Migration Checklist · Sources.
Optionally end with up to 2 suggested next commands with concrete arguments.

## Save

Print the complete answer in chat first; the saved file is a copy of it, never a replacement. Then, unless `--no-save` is given, write the full output to `.sourceatlas/deps/<slug>.md` and end with `💾 Saved to .sourceatlas/deps/<slug>.md`.
