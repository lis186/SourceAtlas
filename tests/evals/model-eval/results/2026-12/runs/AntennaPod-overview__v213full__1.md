🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ MEDIUM by the detection script (648 files), but effectively LARGE: 32 Gradle modules

**Fingerprint**
- **What it is:** an Android podcast manager (GPL-3.0), written in Java 21.
- **Platform:** minSdk 23, target and compile SDK 36. Kotlin is switched off in `common.gradle`.
- **Build:** every module compiles with `-Xlint:all` and `-Werror` (`common.gradle:45-48`).
- **Architecture:** a layered multi-module build (`settings.gradle`): `event`, `model`, `system`, `net/*`, `parser/*`, `playback/*`, `storage/*` and `ui/*`, with `:app` as the integration shell.
- **Libraries:** Media3/ExoPlayer, Glide, OkHttp, jsoup, EventBus and RxJava (`app/build.gradle:95-124`).
- **Wear OS:** a companion `app-wearos` module exists.

**Main findings** (14 reads, about 2% of files, ~70% understanding)
1. **Wiring:** `:app` depends on nearly every module. `ClientConfigurator` registers the download and sync implementations at startup through service-interface modules (`app/README.md`).
2. **Playback:** playback is moving from the legacy `PlaybackService` to `Media3PlaybackService`. External callers go through `PlaybackController`. The Media3 flag is on (`common.gradle:16`, `playback/service/README.md`).
3. **Persistence:** it looks like hand-written SQLite rather than Room (`PodDBAdapter`, `DBReader`, `DBWriter`, `DBUpgrader`). I found no Room dependency in any module's `build.gradle`.
4. **Domain model:** the core types are `Feed`, `FeedItem` and `FeedMedia` in `model/.../model/feed/`.
5. **Quality gates:** checkstyle, spotbugs, ktlint and lint run in `.github/workflows/checks.yml`. About 73 `*Test.java` files exist, plus instrumented tests in `app/src/androidTest`.
6. **AI collaboration, Level 4 (confidence 0.9):** `AGENTS.md` has minimal-diff rules, build commands and PR/issue conventions, and `CLAUDE.md` just imports it. Every module has a short README.
7. **Translations:** English strings live in `ui/i18n`, which has 53 locale directories managed through Weblate.

Some details come from file listings only: the `model/feed/` and `storage/database/` directories, and the workflow list. I didn't read the `.java` source in those.

✅ Verified: 14 scanned paths and the config and evidence files all exist. The file count comes from the script, which was inflated by non-Java files. I also corrected two evidence line references.

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "playback/service/.../PlaybackController.java"` | Trace the Media3 playback entry point |
| 2 | `/sourceatlas:pattern "service-interface"` | Download and sync decoupling across modules |
| 3 | `/sourceatlas:history` | Large project, so find hotspots and coupling |
| 4 | `/sourceatlas:impact "storage/database"` | `DBReader`, `DBWriter` and `PodDBAdapter` are high-risk shared code |

💾 Saved to `.sourceatlas/overview.yaml`