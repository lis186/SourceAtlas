🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ LARGE (1302 files)

```yaml
project_fingerprint:
  name: AntennaPod
  type: Android app (podcast manager) + Wear OS companion
  scale: LARGE (1302 tracked files, ~631 Java / 14 Kotlin)
  primary_language: Java (21 source level); Kotlin for Wear OS/Compose
  frameworks: [AndroidX, Media3/ExoPlayer, OkHttp, Glide, RxJava3, EventBus, raw SQLite, WorkManager]
  architecture: Multi-module Gradle (~40 modules), layered by concern (model/storage/net/playback/ui), single app shell
tech_stack:
  version: 3.12.1 (versionCode 3120195, app/build.gradle:15-16)
  android: minSdk 23, compileSdk/targetSdk 36 (common.gradle:2-7)
  build: AGP 9.0.1, Kotlin 2.3.20, version catalog gradle/libs.versions.toml
  playback: media3 1.10.0 (+ cast, androidx.media, car-app)
  network: OkHttp 4.12.0, Conscrypt
  async_events: RxJava 3.1.5 + greenrobot EventBus 3.3.1
  images: Glide 4.16.0
  storage: raw SQLite via PodDBAdapter (DB VERSION 3110000), SharedPreferences
  quality: checkstyle 10.12.0, spotbugs, Android lint, ktlint
  tests: JUnit 4.13, Robolectric 4.16, Mockito 5.20, Espresso 3.5.0
architecture:
  modules:
    - {path: app, role: "App shell: PodcastApp, MainActivity, action buttons, screens, flavors"}
    - {path: app-wearos, role: "Wear OS companion (Kotlin, Compose)"}
    - {path: model, role: "Domain objects: Feed, FeedItem, FeedMedia, Playable, download models"}
    - {path: event, role: "EventBus event classes"}
    - {path: storage/database, role: "Raw SQLite: PodDBAdapter, DBReader/DBWriter, DBUpgrader"}
    - {path: storage/preferences, role: "SharedPreferences wrappers"}
    - {path: storage/importexport, role: "OPML/backup import-export"}
    - {path: net/common, role: "Central OkHttp client (AntennapodHttpClient)"}
    - {path: net/download/service, role: "Feed update + episode download workers (WorkManager)"}
    - {path: net/sync/*, role: "gpodder.net sync"}
    - {path: net/discovery, role: "Podcast search"}
    - {path: parser/feed|media|transcript, role: "RSS/Atom, media metadata, transcripts"}
    - {path: playback/service, role: "PlaybackService (MediaBrowserService), Media3 service, PlaybackController"}
    - {path: playback/base|cast, role: "Player abstractions, Chromecast"}
    - {path: ui/*, role: "Feature UI modules; ui/i18n holds all strings"}
  key_flows:
    - "Startup: PodcastApp.onCreate sets crash handler, RxJava handler, EventBus, DynamicColors, ClientConfigurator, PreferenceUpgrader (PodcastApp.java:14-33)"
    - "Persistence: UI -> DBReader/DBWriter -> PodDBAdapter (CREATE_TABLE_* at PodDBAdapter.java:146; migrations in DBUpgrader)"
    - "Playback: PlaybackController binds PlaybackService (PlaybackService.java:126), registers on EventBus (:260), posts PlayerStatusEvent"
    - "Feed update/download: FeedUpdateWorker / EpisodeDownloadWorker -> AntennapodHttpClient -> parser:feed -> DBWriter"
    - "UI updates arrive via EventBus @Subscribe(threadMode=MAIN), not DI"
hypotheses:
  - {category: architecture, hypothesis: "Strict module layering; no DI framework (static DBReader/DBWriter, EventBus)", confidence: 0.8, evidence: "settings.gradle:15-62; PodcastApp.java:21-26"}
  - {category: architecture, hypothesis: "Hand-written SQLite, not Room; schema changes need manual DBUpgrader steps", confidence: 0.9, evidence: "storage/README.md:4; PodDBAdapter.java:58,146"}
  - {category: tech_stack, hypothesis: "Legacy Java/Rx/EventBus core, Kotlin/Compose only on Wear OS", confidence: 0.7, evidence: "14 .kt files; libs.versions.toml"}
  - {category: development, hypothesis: "CI: checkstyle+lint, per-flavor unit tests, emulator UI tests", confidence: 0.85, evidence: ".github/workflows/checks.yml:46,95-98,151-154"}
  - {category: development, hypothesis: "Unit tests sparse relative to size (~90 test files vs ~645 sources)", confidence: 0.7, evidence: "git ls-files filter on src/test|androidTest"}
  - {category: business, hypothesis: "Community FOSS (GPL-3.0), on Google Play and F-Droid, translated via Weblate", confidence: 0.95, evidence: "README.md:10-38"}
ai_collaboration:
  level: 3
  tools_detected: [AGENTS.md, CLAUDE.md (imports AGENTS.md), Copilot setup workflow]
  evidence: "AGENTS.md: minimal-diff, build/PR/issue rules, strings only in ui/i18n; .github/workflows/copilot-setup-steps.yml, pr-conventions.yml"
risks:
  - "Large central files: PodDBAdapter (1617 lines), MainActivity (873), PlaybackService"
  - "Manual SQL migrations can break upgrades"
  - "EventBus + static access makes data flow implicit and harder to test"
  - "Limited unit coverage; relies on emulator Espresso tests"
  - "Pre-release car-app 1.4.0-rc02; old libs (commons-io 2.5, jsoup 1.15.1)"
  - "Stale kotlin-bom 1.9.24 in catalog alongside Kotlin 2.3.20"
summary:
  - "AntennaPod 3.12.1: GPL podcast manager for Android (minSdk 23) with Wear OS companion"
  - "~40 Gradle modules layered model/storage/net/playback/ui under a thin app shell"
  - "Raw SQLite + EventBus + RxJava, no DI; PlaybackService is the runtime hub"
  - "CI enforces checkstyle/lint and tests; unit tests relatively sparse"
  - "Strong AGENTS.md conventions for AI contributors (level 3)"
```

Next steps:
- `/sourceatlas:flow "episode download"`
- `/sourceatlas:impact storage/database/src/main/java/de/danoeh/antennapod/storage/database/PodDBAdapter.java`

💾 Saved to .sourceatlas/overview.yaml

I didn't read the module internals in depth. The flows come from entry points and grep hits, so confidence is lower for the detailed claims, such as which classes call which.