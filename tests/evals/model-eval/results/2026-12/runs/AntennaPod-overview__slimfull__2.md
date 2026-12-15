🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ 645 Java/Kotlin files (1302 tracked)

```yaml
project_fingerprint:
  project_type: Android podcast manager, with a Wear OS companion (app-wearos)
  primary_language: Java (about 631 Java files and 14 Kotlin files)
  framework: Android SDK (compileSdk 36, minSdk 23), Media3 1.10, Glide, OkHttp, RxJava3, EventBus, hand-written SQLite, partial Compose
  architecture: multi-module Gradle (about 40 modules), with `app` as the composition root
context: {git_branch: "detached HEAD", base_branch: main}

tech_stack:
  build: Gradle with AGP 9.0.1, Kotlin 2.3.20, JDK 21 in CI
  libs: OkHttp 4.12, RxJava 3.1.5, EventBus 3.3.1, Glide 4.16, Compose 1.7.5
  infra: GitHub Actions, Weblate translations, Play and F-Droid flavors (free/play)

hypotheses:
  architecture:
    - Modules are layered by concern: model, event, storage/*, net/*, parser/*, playback/*, ui/*, system (confidence 0.95, evidence settings.gradle:15-52)
    - Data access goes through static DBReader/DBWriter over PodDBAdapter, with no Room (0.85, evidence storage/database/.../DBReader.java)
    - Playback runs in PlaybackService with a Media3PlaybackService alongside it (0.8, evidence playback/service/...)
    - Cross-module communication uses EventBus, with events in the :event module (0.8)
  development:
    - CI runs checkstyle, lint, SpotBugs and an XML formatter before the unit tests (0.95, evidence .github/workflows/checks.yml)
    - The two flavors have their own source sets, app/src/free and app/src/play (0.85, evidence common.gradle:157-158)
    - There are unit tests per module, plus instrumented UI and playback tests in app/src/androidTest (0.8)
  ai_collaboration:
    level: 3
    tools: [CLAUDE.md (imports AGENTS.md), AGENTS.md, .claude/commands/atlas.*, copilot-setup-steps.yml]
    note: AGENTS.md sets rules for minimal diffs, build commands, PR conventions and issue conventions (0.9)
  business:
    - It is a community-driven GPL-3.0 project with a beta program, Weblate localization and milestone/changelog automation (0.9)

key_findings:
  - Large, mature codebase with about 9.5k commits
  - Core domain models are Feed, FeedItem and FeedMedia in :model
  - Sync lives in :net:sync/*, and downloads in :net:download/*
  - Build with `./gradlew :app:assembleDebug`, and check style with `./gradlew checkstyle lint`
```

I checked the key file paths with `test -f` and they all exist. `git branch --show-current` printed nothing because the checkout is a detached HEAD.

💾 Saved to `.sourceatlas/overview.yaml`. It holds a condensed version of the report above, not the full hypothesis list.

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "PlaybackService"` | Trace the playback service lifecycle and Media3 integration |
| 2 | `/sourceatlas:pattern "EventBus"` | Learn how events are posted and subscribed across modules |
| 3 | `/sourceatlas:history` | Find hotspots in a repo with about 9.5k commits |