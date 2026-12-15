🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ 645 code files (631 Java, 14 Kotlin)

```yaml
project_fingerprint:
  project_type: Android podcast manager app, plus a Wear OS companion
  primary_language: Java 21 (Kotlin and Compose only in app-wearos)
  framework: Android SDK, AndroidX, Media3/ExoPlayer, Gradle (Groovy)
  architecture: multi-module layered (app -> ui/* -> playback, net, storage -> model, event, system)
  context: branch is detached HEAD at d3c01a5cd (git branch --show-current is empty)
tech_stack:
  - minSdk 23, compileSdk and targetSdk 36, app version 3.12.1
  - Raw SQLite through PodDBAdapter (a SQLiteOpenHelper), with no Room
  - OkHttp 4.12, Glide 4.16, RxJava 3, EventBus 3.3.1, Media3 1.10, Google Cast
  - CI on GitHub Actions
  - Checkstyle, SpotBugs, ktlint and lint, with javac -Xlint:all -Werror
  - Weblate for translations, Play and F-Droid flavors
```

**Hypotheses** (all at 0.8 confidence or higher)
- **Modules:** `settings.gradle` lists about 40 modules. `model` holds plain Java objects with no Android dependencies, and `event` holds the EventBus events. Confidence 0.9.
- **Persistence:** it is hand-written SQLite in `storage:database`, spread across `DBReader`, `DBWriter`, `PodDBAdapter` and `DBUpgrader`. Confidence 0.9.
- **Playback:** `PlaybackService` runs on Media3, and `common.gradle` sets `USE_MEDIA3_PLAYBACK_SERVICE=true`. Confidence 0.85.
- **Messaging:** EventBus is imported in 84 files and RxJava in 79. Confidence 0.85.
- **Quality gates:** warnings fail the build and the static-analysis job runs in `checks.yml`. Confidence 0.9.
- **Tests:** there are 56 unit-test files (JUnit4, Robolectric, Mockito) and 17 instrumented ones. Confidence 0.8.
- **Business:** it is GPL-3.0 open source, distributed on Google Play and F-Droid. Confidence 0.95.
- **AI collaboration: level 3 (systematic).** `CLAUDE.md` imports `AGENTS.md`, and `.claude/commands/` holds the atlas commands. `AGENTS.md` sets rules such as minimal diffs, no added comments, and strings only in `ui:i18n`. There is also a `copilot-setup-steps.yml` workflow. Confidence 0.8.

I read 11 files: README, CLAUDE.md, AGENTS.md, `settings.gradle`, the root, `app` and `common` Gradle files, the version catalog, `checks.yml`, `model/README.md` and `PodDBAdapter.java`. I checked that every path in the report exists. The test and EventBus/RxJava counts come from greps, not from reading the files.

💾 Saved to `.sourceatlas/overview.yaml`

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "PlaybackService"` | Trace the Media3 playback service and its task and state managers |
| 2 | `/sourceatlas:pattern "eventbus"` | EventBus is used in 84 files |
| 3 | `/sourceatlas:flow "DBWriter"` | Trace how writes reach the raw SQLite layer |
| 4 | `/sourceatlas:history` | Find hotspots in a codebase this size |