🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ LARGE (~1,300 tracked files; 631 Java, 14 Kotlin, 428 XML, about 40 Gradle modules)

```yaml
project_fingerprint:
  name: AntennaPod
  type: Android app (podcast manager) plus a Wear OS companion
  scale: large, multi-module Gradle project
  primary_language: Java (631 files). Kotlin (14 files) is used for newer code, mostly Compose and Wear.
  frameworks: [Android Views/Fragments, Jetpack Compose (wear), Media3, WorkManager, EventBus, RxJava3, Glide, OkHttp]
  architecture: Layered multi-module. Model and event modules sit at the bottom. Storage, net, parser, playback and ui feature modules sit above them, and `:app` wires everything together. Events flow over a global EventBus.
  version: 3.12.1 (versionCode 3120195)
  platforms: Android minSdk 23, target/compile 36. Flavors `free` and `play` (playFlavor.gradle). Wear OS in `:app-wearos`.

tech_stack:
  build: AGP 9.0.1, Kotlin 2.3.20, JDK 21 in CI (gradle/libs.versions.toml:2-3)
  ui: androidx appcompat 1.7.1, fragment 1.8.9, recyclerview 1.4.0, Material 1.14.0, Compose 1.7.5 (wear-compose 1.6.0)
  async_events: EventBus 3.3.1, RxJava 3.1.5 / RxAndroid 3.0.2, WorkManager 2.10.3
  media: Media3 playback service, Cast (play-services-cast-framework 21.2.0), androidx.media 1.6.0
  net: OkHttp 4.12.0, Conscrypt 2.5.3, jsoup 1.15.1, own feed/media/transcript parsers
  storage: raw SQLite via PodDBAdapter (NOT Room), SharedPreferences
  images: Glide 4.16.0
  test: JUnit 4.13, Robolectric 4.16, Mockito 5.20, Espresso 3.5, NanoHTTPD, Awaitility
  static_analysis: checkstyle (config/checkstyle), Android lint, SpotBugs (common.gradle:91-97)

architecture:
  modules:
    - {path: app, role: "Entry point and glue. PodcastApp, MainActivity, the screens under ui/screen (home, queue, subscriptions, feed, episode, search, ...), and the ItemActionButton variants in actionbutton/."}
    - {path: model, role: "Plain domain POJOs: Feed, FeedItem, FeedMedia, Chapter, DownloadResult and others. Almost no dependencies."}
    - {path: event, role: "EventBus event classes such as FeedEvent, FeedItemEvent, EpisodeDownloadEvent."}
    - {path: system, role: "Android-level helpers shared across modules."}
    - {path: storage/database, role: "SQLite layer: PodDBAdapter (1617 lines), DBReader (842), DBWriter (1003), DBUpgrader, mappers, filters and sorting."}
    - {path: storage/preferences, role: "Wrapper around SharedPreferences."}
    - {path: storage/importexport, role: "OPML, backup and export."}
    - {path: storage/database-maintenance-service, role: "Database maintenance service."}
    - {path: net/download/service, role: "Download work. EpisodeDownloadWorker, FeedUpdateWorker and FeedUpdateManagerImpl run on WorkManager. Also has the auto-download logic and receivers for connectivity and power changes."}
    - {path: "net/{common,discovery,ssl,sync/*}", role: "HTTP utilities, podcast directory search, TLS, and sync with gpodder.net (the sync modules include a Wear interface)."}
    - {path: "parser/{feed,media,transcript}", role: "RSS/Atom feed parsing, media metadata parsing, and transcript parsing."}
    - {path: playback/service, role: "PlaybackService and Media3PlaybackService, PlaybackController (the UI-side handle), PlaybackServiceStarter, media button receiver, quick-settings tile."}
    - {path: "playback/{base,cast}", role: "Player abstractions and Chromecast support."}
    - {path: "ui/*", role: "Feature UI libraries: common, episodes, chapters, discovery, echo, glide, i18n, notifications, preferences, statistics, transcript, widget, app-start-intent."}
    - {path: ui/i18n, role: "The single home of all string resources, with 53 resource dirs for translations."}
    - {path: app-wearos, role: "Wear OS companion app (Kotlin and Compose)."}
  key_flows:
    - "App start: PodcastApp.onCreate sets up the RxJava error handler and installs the default EventBus (PodcastApp.java:19-27). The user then lands in MainActivity. It uses loadFragment(tag, args) for navigation (MainActivity.java:140,185,189) and restores the last or default page from preferences."
    - "Data access: UI code calls static DBReader methods for reads. For writes it calls DBWriter, which runs on a single-thread ExecutorService (`dbExec`, DBWriter.java:64-67) and returns Futures. Both go through PodDBAdapter, which opens SQLite directly. Schema migrations live in DBUpgrader, keyed on a version int (PodDBAdapter.java:58 VERSION=3110000). After a write, an EventBus event (FeedEvent, FeedItemEvent, ...) is posted and subscribed screens refresh."
    - "Feed refresh: FeedUpdateManagerImpl schedules a FeedUpdateWorker (WorkManager). The worker downloads through net/download, parses with parser/feed, merges into the database through FeedDatabaseWriter, then posts events and shows NewEpisodesNotification."
    - "Episode download: DownloadActionButton triggers DownloadServiceInterfaceImpl, which queues an EpisodeDownloadWorker (WorkManager). MediaDownloadedHandler then updates the DB and DownloadAnnouncer posts EpisodeDownloadEvent."
    - "Playback: PlaybackServiceStarter starts PlaybackService, which registers on EventBus (PlaybackService.java:260), emits SERVICE_STARTED (:270), and plays through Media3. The UI binds through PlaybackController."

hypotheses:
  - {category: architecture, hypothesis: "The data layer is static-method facades over raw SQLite, not Room or a repository interface. The database is accessed from everywhere through DBReader/DBWriter.", confidence: 0.9, evidence: "storage/README.md:3; DBWriter.java:56-67; PodDBAdapter.java:1590"}
  - {category: architecture, hypothesis: "The UI is mainly Fragments plus RecyclerView. Compose is limited to the Wear app and a few new components.", confidence: 0.8, evidence: "app/.../ui/screen/*Fragment.java; Kotlin has only 14 files; wear-compose in the version catalog"}
  - {category: architecture, hypothesis: "The codebase is mid-migration to Media3, so two playback service classes coexist.", confidence: 0.6, evidence: "playback/service has both PlaybackService.java and Media3PlaybackService.java. I did not read the Media3 one."}
  - {category: tech_stack, hypothesis: "Dependencies are managed centrally in a version catalog. Some are old: jsoup 1.15.1, commons-io 2.5, guava 31, junit 4.13.", confidence: 0.85, evidence: "gradle/libs.versions.toml:60-77"}
  - {category: tech_stack, hypothesis: "Distribution has two flavors. `play` carries Google-specific parts such as Cast. `free` is the F-Droid-friendly build.", confidence: 0.7, evidence: "playFlavor.gradle; app/src/{free,play} dirs. I did not read the per-flavor sources."}
  - {category: development, hypothesis: "Testing is moderate. There are about 73 JUnit/Robolectric unit tests and 17 Espresso tests (the 17 is a count of androidTest files). For a codebase of this size, UI coverage is thin.", confidence: 0.7, evidence: "find '*Test.java|kt' count; .github/workflows/checks.yml:55-98"}
  - {category: development, hypothesis: "CI runs wrapper validation, an XML style check, `./gradlew checkstyle lint` (with SpotBugs applied in common.gradle), unit tests for every variant, and emulator tests across API levels.", confidence: 0.9, evidence: "checks.yml:11-46,55-98,106"}
  - {category: development, hypothesis: "Project operations are heavily automated with GitHub workflows: milestone assignment, changelog generation, PR conventions checks, auto-closing issues with no reply, and label assignment.", confidence: 0.85, evidence: ".github/workflows/*.yml"}
  - {category: business, hypothesis: "It is a privacy-focused, community-run open-source podcast manager. It offers gpodder.net sync, OPML import/export, a podcast directory search, Chromecast, a widget, Wear OS and statistics. The Echo module looks like a year-in-review feature.", confidence: 0.7, evidence: "settings.gradle modules; I did not read the README"}

ai_collaboration:
  level: 2
  tools_detected: ["CLAUDE.md (only imports @AGENTS.md)", "AGENTS.md (55 lines)", ".github/workflows/copilot-setup-steps.yml", "GitHub issue and PR automation"]
  evidence: "AGENTS.md has substantial project-specific rules: minimal-diff style, the strings-only-in-:ui:i18n rule, exact build and test commands, PR and issue conventions, and a ban on `cd`. The config is shared by several agents (Claude, Copilot) but there are no .cursor rules or multi-tool config beyond that. The .claude/commands/atlas.* files were ignored as instructed."

risks:
  - "PodDBAdapter, DBWriter and DBReader are large static facades (about 3.5k lines together). Schema changes need a DBUpgrader migration and have wide blast radius."
  - "Mixed async models (EventBus, RxJava3, WorkManager, a single-thread executor, Futures) make ordering and threading bugs likely. Some events are posted from background threads."
  - "A global EventBus gives implicit coupling: subscribers are hard to find by static reading."
  - "Two playback service classes (PlaybackService and Media3PlaybackService) suggest a transitional state."
  - "Old libraries (jsoup 1.15.1, commons-io 2.5, guava 31 android, kotlin-bom 1.9.24 next to Kotlin 2.3.20) are potential security or compatibility debt."
  - "minSdk 23 with targetSdk 36 means a large compatibility matrix. Playback, background work and notifications behave differently across versions."
  - "The unit-test count (73) is small for about 1,300 files. UI correctness relies on emulator tests, which are slower and flakier."
  - "Strings must go in ui/i18n only, and translations are edited elsewhere (Weblate-style). Breaking that convention causes problems. This is a process risk, not a code risk."

summary:
  - "AntennaPod 3.12.1 is a mature, multi-module Android podcast app (Java-dominant, with Kotlin and Compose in the Wear app) and a Wear OS companion."
  - "Raw SQLite behind static DBReader/DBWriter/PodDBAdapter is the data core. DB writes run on one executor, and EventBus notifies the UI."
  - "Background work (feed refresh, downloads) is WorkManager-based and sits in net/download/service. Playback is in playback/service."
  - "The project has strict quality gates (checkstyle, lint, SpotBugs, unit and emulator tests) and heavy repository automation."
  - "AGENTS.md encodes strict minimal-diff rules for AI contributors, so read it before making changes."
```

Next commands you could run:
- `/atlas.flow "feed refresh and episode download"`
- `/atlas.history storage/database`