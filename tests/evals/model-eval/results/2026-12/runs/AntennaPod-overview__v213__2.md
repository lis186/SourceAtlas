🗺️ SourceAtlas: Overview
───────────────────────────────
🔭 AntennaPod │ LARGE (1321 files)

No cache existed, so I ran a fresh analysis. I scanned 12 files, about 0.9%.

**Project type:** `detect-project.sh` classified this as a "Methodology/Documentation project". That is wrong: the `.claude/skills` markdown skewed its counts. AntennaPod is an open-source (GPL-3.0) Android podcast manager with a Wear OS companion.

**Stack:**
- **Languages:** Java (~631 files) with a little Kotlin (~14 files, Wear OS/Compose).
- **Android:** compileSdk 36, minSdk 23.
- **Build:** AGP 9.0.1, Gradle with a version catalog.
- **Playback:** AndroidX Media3/ExoPlayer, plus Cast.
- **Libraries:** RxJava3, EventBus, OkHttp, Glide, WorkManager.
- **Storage:** hand-written SQLite (`PodDBAdapter`).
- **CI and quality:** Checkstyle, Lint, GitHub Actions, emulator tests.

**Architecture:**
- **Modules:** about 40 Gradle modules, one per layer (`event`, `model`, `system`, `net`, `parser`, `playback`, `storage`, `ui`), integrated by `:app`. Each module has a README.
- **Service registration:** `ClientConfigurator` registers the download and sync implementations at startup.
- **Playback:** it is moving from the legacy `PlaybackService` to `Media3PlaybackService`.
- **Screens:** `MainActivity` is the single host activity. The miniplayer is a bottom sheet.
- **Flavors:** `play` and `free` differ in Cast and Wear OS support. I read this from `app/README.md` and the folder names, not from the flavor definitions.

**AI collaboration:** Level 4 (confidence 0.9). `CLAUDE.md` imports `AGENTS.md`. There is also a `.claude/` directory and a Copilot setup workflow. `AGENTS.md` requires minimal diffs, no new code comments, fixed Gradle commands, and PR and issue templates.

**Tests:** 63 unit-test files against about 631 Java source files, plus 27 instrumented test files. Coverage looks thin.

I wrote 15 hypotheses, which is within the target of 12-18. Each has evidence references. I checked every file path I cite, and they all exist. The one match flagged as missing was a shortened path in my own notes (`net/download/service-interface/.../DownloadServiceInterface.java`). The real file exists in that module. I did not run the other self-verification checks (file count, git branch).

💾 Saved to `.sourceatlas/overview.yaml`

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/atlas.flow "playback/service/.../Media3PlaybackService.java"` | Trace the legacy-to-Media3 playback migration |
| 2 | `/atlas.pattern "event bus"` | EventBus and RxJava are used across modules |
| 3 | `/atlas.history` | The project is large enough that hotspots and coupling are worth checking |