This is **AntennaPod**, the open-source (GPL-3.0) podcast manager for Android, published on Google Play and F-Droid. It's written almost entirely in Java (about 630 `.java` files and 14 Kotlin files), built with Gradle, and supports minSdk 23 and targetSdk 36.

## Structure

It's a multi-module Gradle project. Most module folders have a short `README.md` describing what they do.

| Module | Purpose |
|---|---|
| `:app` | Main app that ties all the modules together. `PodcastApp` starts the app, and `ClientConfigurator` registers the download and sync services. `MainActivity` hosts the mini player (`ExternalPlayerFragment`) as a bottom sheet. Screens too small for their own module live here. |
| `:app-wearos` | Wear OS companion app. It talks to `WearListenerService` in `:app`. |
| `:model` | Plain Java data classes (`Feed`, `Chapter`, …), with no Android dependencies and no logic. |
| `:event` | Event classes passed through GreenRobot EventBus so components can talk to each other. |
| `:system` | Utilities for crash reporting, packages and threads. |
| `net/*` | Networking, all over OkHttp configured in `net:common`: `discovery` (podcast search), `download` (service plus a separate interface module), `sync` (gpodder.net, sync service, Wear interface), `ssl`. |
| `parser/*` | `feed` (RSS/Atom), `media` and `transcript` parsers. Their output is `:model` objects. |
| `playback/*` | `base`, `service` (a Media3 `MediaLibraryService`) and `cast` (Chromecast). The UI controls playback through `PlaybackController`. |
| `storage/*` | `database` (raw SQLite, not Room), `preferences` (wraps SharedPreferences), `importexport` (OPML and similar), and a database maintenance service. |
| `ui/*` | Feature UI modules: `episodes`, `discovery`, `chapters`, `transcript`, `statistics`, `echo` (yearly recap), `widget`, `notifications`, `preferences`, `glide` (image loading). Shared pieces are in `ui:common`, and all strings are in `ui:i18n`. |

## Notable patterns

- **Dependencies point one way:** the `model`/`event` modules are at the bottom, then parsers, storage and network, then playback, then the UI modules, then `:app`. Several features are split into an `*-interface` module and an implementation so other modules don't depend on the implementation directly.
- **Build flavors:** `free` (F-Droid, no Google services) and `play` (Google Play, which adds Cast and Wear support). These are defined in `playFlavor.gradle`. Source sets are in `app/src/{free,play,main}`.
- **Config:** Checkstyle and SpotBugs settings are in `config/`, and dependency versions are in `gradle/libs.versions.toml`.

## Contributor rules (from `AGENTS.md`)

- Keep changes small: no unrelated refactoring and no new code comments.
- Add user-visible strings only to `ui/i18n/src/main/res/values/strings.xml`, never to the translated files.
- Build with `./gradlew :app:assembleDebug`; check style with `./gradlew checkstyle lint`.
- Follow the templates in `.github/` for PRs and issues, and never commit directly to `develop` or `master`.