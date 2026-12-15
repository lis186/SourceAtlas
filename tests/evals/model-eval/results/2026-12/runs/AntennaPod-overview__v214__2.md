🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ LARGE (~1300 files)

```yaml
project_fingerprint:
  name: AntennaPod
  type: Android podcast manager (GPL-3.0) plus a Wear OS companion
  scale: LARGE (~1300 tracked files)
  primary_language: Java 21 (Kotlin/Compose only in app-wearos)
  frameworks: [Android SDK, AndroidX, Media3/ExoPlayer, RxJava3, EventBus, Glide, OkHttp, WorkManager]
  architecture: Multi-module Gradle monorepo, Fragment/Activity UI, static-singleton data layer, EventBus between modules

tech_stack:
  version: 3.12.1 (versionCode 3120195)      # app/build.gradle:15-16
  build: AGP 9.0.1, compileSdk/targetSdk 36, minSdk 23   # gradle/libs.versions.toml:2, common.gradle:2-8
  playback: media3 1.10.0; the legacy MediaBrowserServiceCompat service is still present
  storage: raw SQLite via PodDBAdapter (VERSION=3110000), SharedPreferences
  network: OkHttp 4.12, Conscrypt, jsoup 1.15.1
  async: RxJava 3.1.5, single-thread DB executor
  quality: Checkstyle, SpotBugs, Lint, javac -Xlint:all -Werror
  flavors: play / free

architecture:
  modules:
    - {path: app, role: "Shell: PodcastApp, MainActivity, fragments, action buttons, swipe actions"}
    - {path: model, role: "Plain data classes (Feed, FeedItem, FeedMedia)"}
    - {path: storage/database, role: "PodDBAdapter, DBReader/DBWriter, DBUpgrader, FeedDatabaseWriter"}
    - {path: storage/preferences, role: "UserPreferences, PlaybackPreferences, sync credentials"}
    - {path: storage/importexport, role: "OPML and backup import/export"}
    - {path: event, role: "Shared EventBus event classes"}
    - {path: net/common, role: "AntennapodHttpClient, NetworkUtils"}
    - {path: net/download/service (+service-interface), role: "WorkManager-based downloads, feed updates, auto-download"}
    - {path: net/sync/*, role: "gpodder.net sync, sync queue, wear interface"}
    - {path: net/discovery, role: "Podcast directory search"}
    - {path: parser/feed|media|transcript, role: "RSS/Atom/OPML, media metadata, transcripts"}
    - {path: playback/base|service|cast, role: "Player abstraction, PlaybackService / Media3PlaybackService, Cast"}
    - {path: ui/*, role: "Feature UI modules (common, episodes, discovery, echo, statistics, preferences, widget, ...) and i18n strings"}
    - {path: app-wearos, role: "Wear OS app (Compose, Kotlin)"}
  key_flows:
    - "Startup: PodcastApp.onCreate installs the EventBus default bus, then ClientConfigurator.initialize wires the static singletons and the interface implementations (app/.../PodcastApp.java:14-30, ClientConfigurator.java:30-60)."
    - "DI is manual: *-interface modules declare singletons (DownloadServiceInterface, FeedUpdateManager, SynchronizationQueue) and ClientConfigurator injects the implementations. There is no Dagger or Hilt."
    - "DB writes: DBWriter runs on a single 'DatabaseExecutor' thread, then posts EventBus events (FeedItemEvent, QueueEvent, ...) that fragments subscribe to (DBWriter.java:56-70, 110, 195, 247)."
    - "Feed update: FeedUpdateManagerImpl schedules FeedUpdateWorker (WorkManager), which downloads and parses through parser:feed. FeedDatabaseWriter then persists the result, and events refresh the UI (net/download/service/.../feed)."
    - "Playback: PlaybackController binds to the service. The legacy PlaybackService throws if USE_MEDIA3_PLAYBACK_SERVICE is true, so Media3PlaybackService is the active path (PlaybackService.java:241-243)."

hypotheses:
  - {category: architecture, hypothesis: "Layered modules with interface/impl split; feature modules depend on ui:common and ui:i18n", confidence: 0.9, evidence: "settings.gradle, ui/README.md"}
  - {category: architecture, hypothesis: "Cross-module communication uses EventBus and static singletons, not DI", confidence: 0.9, evidence: "ClientConfigurator.java, DBWriter.java"}
  - {category: architecture, hypothesis: "Mid-migration from legacy PlaybackService to Media3 behind a BuildConfig flag", confidence: 0.8, evidence: "common.gradle (USE_MEDIA3_PLAYBACK_SERVICE), PlaybackService.java:241"}
  - {category: tech_stack, hypothesis: "Java-first: Kotlin is disabled globally except in the Wear module", confidence: 0.85, evidence: "common.gradle:3"}
  - {category: development, hypothesis: "Strict quality gates in CI: -Werror, Checkstyle, SpotBugs, Lint, XML formatter", confidence: 0.9, evidence: ".github/workflows/checks.yml, common.gradle"}
  - {category: development, hypothesis: "Moderate testing: 63 JVM test files across 18 modules, 27 instrumented tests in app", confidence: 0.8, evidence: "src/test and src/androidTest counts"}
  - {category: business, hypothesis: "Community open-source app on Google Play and F-Droid, translated on Weblate", confidence: 0.9, evidence: "README.md"}

ai_collaboration:
  level: 2
  tools_detected: [AGENTS.md, CLAUDE.md (imports AGENTS.md), copilot-setup-steps.yml]
  evidence: "AGENTS.md has real content: minimal-diff style, exact build/test commands, PR and issue conventions, i18n rules. There is no .cursor or copilot-instructions.md."

risks:
  - "PlaybackService.java is 2074 lines and legacy, but it is kept next to Media3PlaybackService, so there are two code paths."
  - "PodDBAdapter (1617 lines), DBWriter (1003) and DBUpgrader (360) hold hand-written SQL and migrations, so schema changes are high risk."
  - "Static singletons make init order matter. PodcastApp.java:19 already has a Robolectric workaround."
  - "EventBus makes data flow implicit, and event changes can reach many subscribers."
  - "-Werror means any new javac warning breaks the build."
  - "Only 63 JVM test files for roughly 500 source files, so UI coverage leans on instrumented tests."
  - "Some dependencies are old: commons-io 2.5, jsoup 1.15.1, Guava 31."

summary:
  - "AntennaPod 3.12.1 is a mature Java Android podcast app in about 45 Gradle modules, plus a Compose Wear OS app."
  - "Manual DI in ClientConfigurator, interface modules and EventBus drive the architecture. DBWriter serialises writes on one executor and broadcasts events."
  - "Playback is moving from the legacy PlaybackService to Media3."
  - "Static analysis is strict, and tests are moderate."
  - "AI collaboration is level 2, with a detailed AGENTS.md."
```

Suggested next:
- `/atlas.flow feed update and refresh`
- `/atlas.impact storage/database/PodDBAdapter.java`

💾 Saved to .sourceatlas/overview.yaml

I didn't read the code in depth. I sampled the manifests, build config, the startup path, `DBWriter` and `PlaybackService`. The file counts and the test counts come from `find` over `src/test` and `src/androidTest`.