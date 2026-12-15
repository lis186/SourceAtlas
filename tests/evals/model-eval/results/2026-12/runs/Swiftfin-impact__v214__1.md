🗺️ SourceAtlas: Impact
───────────────────────────────
💥 UserSession │ 51 dependent files (108 textual refs) │ Risk: **HIGH**

I read the four `UserSession` files in full: `UserSession.swift`, `UserSessionManager.swift`, `UserSessionState.swift` and `UserSessionService.swift`. The usage counts come from grep. I did not open every dependent file, and I did not build the project.

## Definition
- **`UserSession`** is a final class at `Shared/Services/UserSession/UserSession.swift:13`.
  - It holds `server: ServerState` (:15) and `user: UserState` (:16).
  - A lazy `client: JellyfinClient` (:18) is built from `server.effectiveServerURL` and `user.accessToken`.
  - It also holds `serverConnectionManager` (:28) and `serverSocketManager` (:30).
  - The lifecycle methods are `willStart` (:47), `didStart` (:54) and `willStop` (:61). `willStop` runs the services in reverse order.
- **`UserSessionService`** is a `@MainActor` protocol with default no-op implementations (`UserSessionService.swift:10-22`).
- **`UserSessionManager`** is a singleton `ObservableObject` (`UserSessionManager.swift:30`). It owns `currentSession` (:54), `state` (:51) and `pendingDeepLink` (:57). It also implements sign-in and sign-out (:111, :121), deep links (:145), the background timeout (:194), `updateCurrentSession` (:303) and `resolveStoredSession` (:325).
- **Dependency injection:** `Container.userSessionManager` is a singleton (:19). `Container.currentUserSession` is `.cached` (:24).
- **`UserSessionState`** is a persisted enum (`UserSessionState.swift:9`). An empty raw value means signed out, and any other value is the user ID. It is stored as `lastSignedInUserID` at `SwiftfinDefaults.swift:83`.
- **`UserSessionError`** has two cases: `invalidStoredSession` and `missingCurrentSession`.

## Direct Dependents
- **Container accessor:** 27 references use `Container.shared.currentUserSession()` or `@Injected(\.currentUserSession)` outside the manager. They include:
  - `StoredValues+User.swift:30`
  - `MediaPlayerItem+Build.swift:39`
  - `MediaPlayerManager.swift:453`
  - `UserViewLibrary.swift:325`
  - `LogFile.swift:16`
  - `BaseItemDto.swift:482`, `:523` and `:559`
  - `BaseItemDto+Permissions.swift` (4 refs)
  - `BaseItemDto+Images.swift:33`
  - `BaseItemDto+Poster.swift:290` and `:313`
  - `ChapterPreviewImageProvider.swift:54` and `TrickplayPreviewImageProvider.swift:127`
  - Views: `MainTabView`, `UserProfileRow`, `UserProfileHeroImage`, `ServerUsersRow`, `AutoPlayActionButton:47` and `VideoPlayerSettingsView:75`
- **Base `ViewModel`:** `ViewModel.swift:22` injects `userSession`. It exposes `requireUserSession()` (:36), `authenticatedClient`, `authenticatedServer` and `authenticatedUser` (:45-59), and `send(_:)`. About 85 call sites use these helpers.
- **Functions that take a `UserSession`:**
  - `getFullItem` (`BaseItemDto.swift:642`)
  - `getFullUser` (`UserDto.swift:28`)
  - `ItemComponentEditor.search` and its four implementations
  - `MediaPlayerItem+Build.swift:190`
  - `ItemContentGroupProvider.swift:314`
  - `PagingLibrary.swift:15`, which stores a `UserSession`
- **Service conformers:** `ServerSocketManager.swift:208` and `ServerConnectionManager.swift:251`. Both hold a weak `userSession`.
- **`UserSessionManager` consumers (7 files):**
  - `RootCoordinator`
  - `ServerConnectionViewModel`
  - `UserSignInView`
  - `SelectUserView`
  - `SettingsView`
  - `ExperimentalSettingsView`
  - `ServerBackupDetailsView`

## Indirect / Cascade Impact
- Every `ViewModel` subclass inherits the session, so a change to `client`, `server` or `user` reaches all network-backed view models.
- `StoredValues+User.swift:30` scopes per-user stored values by the current session's user. Changing identity semantics changes where user data is read and written.
- The `BaseItemDto` permission, image and poster helpers read the session from the global container. Their callers are spread across many views and don't mention `UserSession`.
- `updateCurrentSession` resets `mediaPlayerManager` when the server or user changes (`UserSessionManager.swift:312-314`).

## Contracts & Data
- **Stale sessions:** `currentUserSession` is cached and reset in `updateCurrentSession` (:310). `ViewModel` also resets its scope on `.didChangeServerConnection` (`ViewModel.swift:28-30`). Anything holding an old `UserSession` keeps the old client and token.
- **Lifecycle order:** the old session gets `willStop`, then the new one gets `willStart`, then `currentSession` is assigned, then `didStart` runs (:306-322).
- **Lazy client:** `client` is built on first use. It is not rebuilt if the server or user changes in place (`UserSession.swift:18-25`).
- **Nil handling:** accessors return `UserSession?`. Callers throw `missingCurrentSession` when it is nil.
- **Persistence:** `UserSessionState`'s raw-string encoding is stored on disk, so changing it strands existing installs. `resolveStoredSession` falls back to signed out when the stored user or server is missing (:326-336).

## Tests
I found no tests that reference `UserSession`. The only test directory I saw was `SwiftfinMacros/Tests`, which is unrelated. Nothing covers session lifecycle, background sign-out, deep-link user switching, or stale-session handling.

## Risks
This is HIGH risk. The type is the app's authentication and identity boundary, it is reached through a global container, and it has no tests. The 27 container accessors and about 85 view-model helper calls are easy to miss when searching by type name.

The riskiest sites are:
- `UserSessionManager.updateCurrentSession` (:303)
- `ViewModel.swift:22-60`
- `StoredValues+User.swift:30`
- `MediaPlayerManager.swift:453` and `MediaPlayerItem+Build.swift:39`
- the `UserSessionState` encoding
- the two `UserSessionService` conformers

## Migration Checklist
1. Decide what kind of change this is: adding or renaming a field, changing the init, changing the service lifecycle, or changing persistence.
2. After the change, re-grep `UserSession`, `currentUserSession`, `requireUserSession` and `authenticated*` across `Shared/`, `Swiftfin/` and `Swiftfin tvOS/`. The baseline is 51 files.
3. If you change the init or `server`/`user`, update `resolveStoredSession` (:338) and any other `UserSession(` construction.
4. If you change the lifecycle, update both conformers and keep the reverse stop order.
5. Don't change `UserSessionState.rawValue` without migrating the stored `lastSignedInUserID`.
6. Keep the `currentUserSession.reset()` call and the `mediaPlayerManager` reset on identity change.
7. Test these by hand:
   - sign-in and sign-out
   - switching users
   - a deep link to another user
   - background-timeout sign-out, with and without playback
   - a server connection change
   - cold launch with a stored session
   - a tvOS build
8. If you can, add tests first, starting with a `UserSessionState` round-trip and `UserSessionManager` state transitions.

**Next:** `/atlas.flow "sign in and session switching"` · `/atlas.impact "ViewModel"`

💾 Saved to .sourceatlas/impact/usersession.md