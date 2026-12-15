---
name: overview
description: Project overview — what this codebase is, how it is built, and where the risks are. Use when the user asks "what is this project", "give me an overview", "how is this codebase structured", "what tech stack does this use", or when onboarding to an unfamiliar codebase.
allowed-tools: Bash, Glob, Grep, Read, Write
argument-hint: "[path] [--no-save] [--force]"
---

# SourceAtlas: Overview

**Scope:** ${ARGUMENTS:-.} (ignore `--no-save` / `--force` when reading the path)

Goal: a developer new to this codebase reads this once and knows what it is, how it is put together, where the important code lives, and what to watch out for.

## Cache

Unless `--force` is given, check `.sourceatlas/overview.yaml` (or `overview-<path-with-dashes>.yaml` for a subdirectory). If it exists, print `📁 Loaded from cache (N days old) — use --force to re-analyze`, warn if older than 30 days, print it, and stop.

## What a good overview covers

Start from docs and manifests, then read the core code itself until you can explain how the main pieces work — not just what directories exist. Skip vendored/generated dirs (node_modules, .venv, Pods, build output).

- **Identity**: what the project is (app / library / service / CLI), who uses it, version, platforms.
- **Stack**: languages, frameworks, storage, key dependencies — with versions from manifests.
- **Architecture**: the main modules and how a typical request / user action / call moves through them; entry points; state and persistence; DI / navigation / plugin mechanisms.
- **Conventions**: patterns everyone follows (base classes, codegen, localization, docs style, lint rules).
- **Development practice**: tests (where, how many, what kind — say so if nearly absent), CI, release process.
- **Risks**: fragile or complex areas, known debt, missing tests, compatibility layers.
- **AI collaboration**: AI-tool config present (CLAUDE.md, AGENTS.md, .cursor/, copilot-instructions, …; ignore SourceAtlas's own `atlas.*` command files) → level 0 (none) · 1 (one minimal config) · 2 (1–2 configs with real content) · 3 (thorough config + consistent AI-shaped conventions) · 4 (multi-tool / team-wide standards).

Each hypothesis carries a confidence (0–1) and `path:line` evidence you actually read.

## Output

```
🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 <project> │ <SCALE> (<N> files)
```
Then YAML:
```yaml
project_fingerprint: {name, type, scale, primary_language, frameworks, architecture}
tech_stack: {...}
architecture:
  modules: [{path, role}]
  key_flows: ["how a request/action moves through the code, with path:line"]
hypotheses:            # architecture / tech_stack / development / business
  - {category, hypothesis, confidence, evidence}
ai_collaboration: {level, tools_detected, evidence}
risks: ["..."]
summary: ["3-5 key findings"]
```
Optionally finish with up to 2 suggested next commands (`/sourceatlas:pattern`, `/sourceatlas:flow`, `/sourceatlas:history`, `/sourceatlas:impact`) with concrete arguments from what you found.

## Save

Print the complete answer in chat first; the saved file is a copy of it, never a replacement. Then, unless `--no-save` is given, write the YAML to `.sourceatlas/overview.yaml` (subdirectory: `overview-<path-with-dashes>.yaml`) and end with `💾 Saved to <path>`.
