🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ LARGE (1,302 tracked files · 631 Java + 14 Kotlin · ~68k LOC of main Java)

No cache was found at `.sourceatlas/overview.yaml`, so this is a fresh analysis.

```yaml
project_fingerprint:
  name: AntennaPod
  type: Android app (open-source podcast manager/player) + Wear OS companion app
  scale: LARGE
  version: "3.12.1 (versionCode 3120195)"          # app/build.gradle:15-16
  primary_language: Java (Kotlin only in app-wearos)
  frameworks: [Android SDK 36 / minSdk 23, AndroidX, Media3/ExoPlayer, WorkManager, EventBus, RxJava3, Glide, OkHttp]
  architecture: >
    Multi-module Gradle monolith (~40 modules), split by layer: model / storage / net / parser / playback / ui / app.
    Single activity + fragments for the UI. Static singletons and service locators instead of a DI framework.
    EventBus carries change notifications to the UI. The playback service is partway through a migration to Media3.

tech_stack:
  build: {agp: 9.0.1, gradle_catalog: gradle/libs.versions.toml, java: 21, kotlin: 2.3.20}
  sdk: {compileSdk: 36, targetSdk: 36, minSdk: 23}                      # common.gradle:2-7
  flavors: {free: "no Google Play Services", play: "Cast and Wear sync (src/play)"}  # playFlavor.gradle
  playback: {media3: 1.10.0, cast: play-services-cast-framework 21.2.0}
  persistence: {db: "raw SQLite via SQLiteOpenHelper (Antennapod.db, schema v3110000)", prefs: SharedPreferences wrappers in :storage:preferences}
  background: {androidx.work: 2.10.3}
  networking: {okhttp: 4.12.0, conscrypt: 2.5.3, jsoup: 1.15.1}
  reactive_eventing: {rxjava: 3.1.5, rxandroid: 3.0.2, eventbus: 3.3.1}
  images: {glide: 4.16.0}
  wear_ui: {wear-compose: 1.6.0, compose: 1.7.5}
  testing: {junit: 4.13, robolectric: 4.16, mockito: 5.20.0, espresso: 3.5.0, awaitility: 3.1.6}
  static_analysis: {checkstyle: 10.12.0, spotbugs: 4.8.6, android_lint: "warningsAsErrors", javac: "-Werror", ktlint: 12.3.0}

architecture:
  modules:
    - {path: app, role: "Phone app: MainActivity, fragments under ui/screen (98 files), action buttons, swipe actions, app bootstrap"}
    - {path: app-wearos, role: "Wear OS app in Kotlin + Compose (ViewModels per screen)"}
    - {path: model, role: "POJOs: Feed, FeedItem, FeedMedia, Playable, preferences models"}
    - {path: event, role: "EventBus event classes (QueueEvent, FeedItemEvent, PlayerStatusEvent, …)"}
    - {path: storage/database, role: "PodDBAdapter (SQL), DBReader (sync reads), DBWriter (async writes on a single thread), FeedDatabaseWriter (merges feed updates), DBUpgrader"}
    - {path: storage/preferences, role: "Static preference facades: UserPreferences, PlaybackPreferences, sync settings"}
    - {path: storage/importexport, role: "OPML and database import/export"}
    - {path: net/download/service(-interface), role: "WorkManager workers for feed refresh and episode download; auto-download; interface/impl split"}
    - {path: net/sync/*, role: "gpodder.net and Nextcloud episode-action sync, plus the Wear data layer"}
    - {path: net/discovery, role: "Podcast search providers (iTunes, Podcast Index, …)"}
    - {path: parser/{feed,media,transcript}, role: "RSS/Atom/Podcasting 2.0 parsing, ID3/Vorbis chapter parsing, transcripts"}
    - {path: playback/service, role: "Legacy PlaybackService (with LocalPSMP) AND the new Media3PlaybackService (a MediaLibraryService); PlaybackController"}
    - {path: playback/cast, role: "Cast player wrapper (play flavor only)"}
    - {path: ui/*, role: "Feature UI libraries: i18n (all strings), common, episodes, statistics, widget, notifications, preferences, …"}
  entry_points:
    - "app/src/main/java/de/danoeh/antennapod/PodcastApp.java:16 — Application.onCreate: EventBus, crash handler, ClientConfigurator, PreferenceUpgrader"
    - "app/src/main/java/de/danoeh/antennapod/activity/SplashActivity → MainActivity (single-activity host)"
    - "playback/service/.../Media3PlaybackService.java:83 — MediaLibraryService (Android Auto, notification, media buttons)"
    - "net/download/service/.../FeedUpdateWorker.java:64 and EpisodeDownloadWorker — WorkManager entry points"
  key_flows:
    - >
      Bootstrap: PodcastApp.onCreate (PodcastApp.java:16-33) → ClientConfigurator.initialize (ClientConfigurator.java:32-60)
      sets up the static singletons (PodDBAdapter, UserPreferences, …) and plugs in service implementations
      (DownloadServiceInterface.setImpl, FeedUpdateManager.setInstance, AutoDownloadManager, SynchronizationQueue).
      This is how the app does "DI".
    - >
      Navigation: the bottom navigation or drawer calls MainActivity.loadFragment(tag) (MainActivity.java:468)
      → createFragmentInstance switches on the TAG constant (:419-453) → the fragment replaces
      R.id.main_content_view using commitNowAllowingStateLoss (:485-497).
    - >
      Add to queue: the UI calls DBWriter.addQueueItem (DBWriter.java:378), which runs on the single dbExec thread (:64-67).
      It computes the insert position with ItemEnqueuePositionCalculator, calls adapter.setQueue, then posts
      QueueEvent and FeedItemEvent on EventBus (:414-418) and triggers auto-download (:421).
      Fragments that subscribed with @Subscribe refresh themselves.
    - >
      Feed refresh: FeedUpdateManagerImpl enqueues periodic or manual work (FeedUpdateManagerImpl.java:49-88)
      → FeedUpdateWorker.doWork (:64) → refreshFeeds (:161) → DefaultDownloaderFactory downloads (:217)
      → FeedParserTask parses (:233) → FeedDatabaseWriter.updateFeed merges into the DB (:241)
      → redirect URLs are persisted (:252-255) → auto-download (:116).
    - >
      Play: PlayActionButton.onClick → PlaybackServiceStarter.start (PlaybackServiceStarter.java).
      When BuildConfig.USE_MEDIA3_PLAYBACK_SERVICE is true (the default, set in common.gradle), it binds a
      MediaController and calls setMediaItem(MediaItemAdapter.fromMediaIdStub(id)) / prepare / play.
      Otherwise it calls startForegroundService on the legacy PlaybackService. Media3PlaybackService.onCreate
      builds ExoPlayer, wraps it with CastPlayerWrapper and a ForwardingPlayer that restricts the available commands
      (Media3PlaybackService.java:112-131), and serves a MediaLibrarySession (:205).
  state_and_persistence: >
    SQLite through a hand-written PodDBAdapter (1,617 LOC, PodDBAdapter.java:57-58). Schema migrations live in
    DBUpgrader (360 LOC, 37 version branches). The DB version tracks the app version number.
    Preferences are static facades. EventBus is the change-propagation bus; RxJava handles async loading in the UI.

hypotheses:
  - category: architecture
    hypothesis: "There is no DI framework. Wiring is done with static singletons and setInstance/setImpl service locators. Interface modules (*-interface) exist so feature modules don't depend on implementations."
    confidence: 0.95
    evidence: "app/.../ClientConfigurator.java:41-55; settings.gradle includes net:download:service-interface and net:sync:service-interface"
  - category: architecture
    hypothesis: "Playback is mid-migration from the custom PlaybackService/LocalPSMP to Media3's MediaLibraryService. Both stacks ship, and a build flag plus manifest placeholders choose between them."
    confidence: 0.95
    evidence: "common.gradle (USE_MEDIA3_PLAYBACK_SERVICE=true, oldServiceEnabled=false); playback/service/src/main/AndroidManifest.xml:22-77; 25 flag checks across 14 files (e.g. AudioPlayerFragment.java:191-470, SleepTimerDialog.java:236-410)"
  - category: architecture
    hypothesis: "All DB writes are serialized on one background executor and return Future<?>. Reads through DBReader are synchronous and must happen off the main thread, typically inside Rx."
    confidence: 0.9
    evidence: "storage/database/.../DBWriter.java:56-67 (dbExec single-thread executor), public static Future<?> methods :103-894"
  - category: architecture
    hypothesis: "EventBus is the main way UI state stays in sync: 44 files have @Subscribe handlers and 79 files use RxJava."
    confidence: 0.85
    evidence: "event/src/main/java/.../event/*.java; DBWriter.java:415-418; grep counts"
  - category: tech_stack
    hypothesis: "The phone app is pure Java with viewBinding and XML layouts (117 layouts). Kotlin/Compose is used only in the Wear OS app. common.gradle sets enableKotlin false."
    confidence: 0.9
    evidence: "common.gradle:3; git ls-files: 14 .kt files, all in app-wearos"
  - category: tech_stack
    hypothesis: "The 'free' flavor (F-Droid) excludes Google Play Services. Cast and Wear integration live only in src/play source sets."
    confidence: 0.85
    evidence: "playFlavor.gradle; playback/cast/src/play/java/.../CastPsmp.java; app/build.gradle playImplementation ':net:sync:wear-interface'"
  - category: development
    hypothesis: "Quality gates are strict and enforced in CI: javac -Werror, lint warningsAsErrors, checkstyle, SpotBugs (fails on findings), and an XML layout formatter check."
    confidence: 0.95
    evidence: "common.gradle (compilerArgs -Werror, lint warningsAsErrors, spotbugs parse→throw); .github/workflows/checks.yml static-analysis job"
  - category: development
    hypothesis: "Tests are thin compared with the code size: 63 unit test files and 27 instrumented test files against about 555 main source files. Coverage is concentrated in the parsers (42), downloads (13) and DB (12). App UI and playback have almost no unit tests (app: 3, playback/service: 2)."
    confidence: 0.9
    evidence: "git ls-files '*/src/test/*' grouped by module; CI runs unit tests for PlayDebug/PlayRelease and emulator tests on API 23/30/36 (checks.yml)"
  - category: development
    hypothesis: "Development is concentrated in one maintainer (~231 of ~330 commits since mid-2025). Translations arrive through Weblate. GitHub Actions automate issue and PR hygiene (milestones, changelog, auto-close, PR conventions)."
    confidence: 0.85
    evidence: "git log --since=2025-06-01 author counts; .github/workflows/{assign-milestone,create-changelog,pr-conventions,close-if-no-reply}.yml"
  - category: business
    hypothesis: "This is a privacy-focused, ad-free, community podcast app. It talks to open podcast infrastructure: RSS/Podcasting 2.0, gpodder.net and Nextcloud sync, Podcast Index discovery, Android Auto, Cast, and Wear OS."
    confidence: 0.8
    evidence: "module names net/sync/gpoddernet, net/discovery, parser/transcript; MediaLibrarySessionCallback (Auto/browse); app-wearos"

ai_collaboration:
  level: 3
  tools_detected: [Claude Code (CLAUDE.md → AGENTS.md), GitHub Copilot coding agent, AGENTS.md (generic agents)]
  evidence:
    - "CLAUDE.md is just '@AGENTS.md'; AGENTS.md has detailed rules: minimal diffs, no comments, strings only in ui/i18n values/strings.xml, exact build/test/adb commands, PR and issue template rules, 'mention issue was AI generated'"
    - ".github/workflows/copilot-setup-steps.yml provisions the Copilot agent environment"
    - "14 commits authored by 'Copilot' since 2025-06 (e.g. 'Add unit tests for opml import/export (#8418)', 'Add predictive back…')"
    - "The rules are maintained by the project itself and apply to every contributor's agents, so this is close to level 4. It is rated 3 because there is one shared instruction file rather than separate per-tool standards."

risks:
  - "Two playback stacks: PlaybackService.java (2,074 LOC) + LocalPSMP (801) live alongside Media3PlaybackService (913). UI code branches on USE_MEDIA3_PLAYBACK_SERVICE in 14 files, so playback changes have to be made and tested on both paths until the legacy stack is removed."
  - "God classes: PlaybackService (2,074), PodDBAdapter (1,617), DBWriter (1,003), UserPreferences (916), MainActivity (873). Changes there have a wide blast radius."
  - "Hand-written SQL and migrations (DBUpgrader, 37 version branches, no Room). Schema changes are manual, and only 12 DB test files cover them."
  - "Global static state (singletons, static prefs, the default EventBus) makes testing hard. PodcastApp.java:22 already needs a workaround for Robolectric re-running onCreate."
  - "Low test coverage for the UI (app has 3 unit tests) and for playback services. Emulator tests are the main safety net there."
  - "MainActivity.loadFragment uses commitNowAllowingStateLoss with a TODO about state loss (MainActivity.java:490-497)."
  - "Several dependencies are old: commons-io 2.5, jsoup 1.15.1, guava 31.0.1, a kotlin-bom 1.9.24 constraint against Kotlin 2.3, androidx.test.ext:junit 1.1.1."
  - "Bus factor: one maintainer authors about 70% of recent commits."

summary:
  - "AntennaPod 3.12.1 is a Java Android podcast app of about 40 Gradle modules, layered as model → storage → net/parser → playback → ui → app, with free (F-Droid) and play flavors and a Kotlin/Compose Wear OS companion."
  - "Wiring uses static singletons and setInstance service locators (ClientConfigurator). DB writes are serialized through DBWriter's single-thread executor, and change notifications reach the UI over EventBus."
  - "The biggest architectural fact is the in-progress migration to Media3 playback. Media3 is the default, but the legacy service and the flag branches are still in the code."
  - "Static analysis is strict (-Werror, lint, checkstyle, SpotBugs, XML formatting), but tests are sparse outside the parsers and downloads."
  - "AI-assisted contribution is embraced: AGENTS.md sets strict agent rules (minimal diffs, i18n only via ui/i18n, exact gradle commands), a Copilot agent setup workflow exists, and Copilot-authored PRs have been merged."
```

**Suggested next commands**
- `/atlas.flow "play episode from PlayActionButton to Media3PlaybackService"`: traces both playback paths across the migration boundary.
- `/atlas.impact USE_MEDIA3_PLAYBACK_SERVICE`: sizes the work of removing the legacy playback stack.