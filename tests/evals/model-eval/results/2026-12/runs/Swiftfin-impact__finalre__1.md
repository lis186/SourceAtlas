🗺️ SourceAtlas: Impact
───────────────────────────────
💥 UserSession │ ~50 dependents (28 files) │ Risk: HIGH

I did not save this (no `--save`). No cached analysis existed at `.sourceatlas/impact/usersession.md`.

## Definition
- `final class UserSession` is at `Shared/Services/UserSession/UserSession.swift:13`. It is a plain class, not an actor or struct, so identity and reference semantics matter.
  - It holds `let server: ServerState` and `let user: UserState`. Both are immutable per instance.
  - `lazy var client: JellyfinClient` is built from `server.effectiveServerURL` and `user.accessToken`, and uses `NetworkLogger.swiftfin()`.
  - `@MainActor lazy var serverConnectionManager` and `lazy var serverSocketManager` are lazy services.
  - A private `services` list is driven by `willStart() async`, `didStart()` and `willStop()`. These are `@MainActor`, and `willStop` runs in reverse order.
- Related types in the same folder:
  - `UserSessionService` protocol (`UserSessionService.swift:10`), with default no-op implementations.
  - `UserSessionManager` (`UserSessionManager.swift:30`). It holds `@Published currentSession` (line 54), and `Container.currentUserSession` is a `.cached` factory (line 24).
  - `UserSessionError` (`UserSessionError.swift:9`), with `invalidStoredSession` and `missingCurrentSession`.
  - `UserSessionState` (`UserSessionState.swift:9`), which is persisted via `Defaults[.lastSignedInUserID]` (`SwiftfinDefaults.swift:83`).

## Direct Dependents
Counts come from searches of `*.swift`. The type name appears in 20 files.

| Layer | Evidence |
|---|---|
| Lifecycle and DI | `UserSessionManager` (`:303-324` swaps sessions, resets the factory, and resets `mediaPlayerManager` when the server or user id changes). `RootCoordinator.swift:99` observes `$currentSession` for preferences. `SettingsView.swift:50` reads `currentSession`. |
| Services (`UserSessionService` conformers) | `ServerConnectionManager.swift:251` and `ServerSocketManager.swift:208`. Both keep a `weak var userSession`. |
| `currentUserSession` injection | 27 occurrences in 20 files. |
| ViewModel base class | `ViewModel.swift:22` injects it. `requireUserSession()` (`:36`) throws `missingCurrentSession`. `authenticatedClient`, `authenticatedServer` and `authenticatedUser` wrap it (`:45-61`). |
| `requireUserSession` callers | 16 occurrences in 12 files, including `PagingLibraryViewModel`, `EPGViewModel`, `RecordingTimerViewModel`, `ItemEditorViewModel`, `ItemComponentEditorViewModel` (2), `ItemImageViewModel`, `IdentifyItemViewModel`, `ItemSubtitlesViewModel`, `ServerUserAdminViewModel`, `ItemContentGroupProvider` and `LocalUserSecurityView`. |
| Functions taking `UserSession` as a parameter | `BaseItemDto.getFullItem` (`BaseItemDto.swift:642`), `UserDto.getFullUser` (`UserDto.swift:28`), `ItemComponentEditor.search` plus 4 editors, `MediaPlayerItem+Build.swift:190`, `ItemContentGroupProvider.swift:314`, and `PagingLibrary.swift:15` (stored property). |
| Static lookups via `Container.shared.currentUserSession()` | `BaseItemDto+Permissions` (4), `BaseItemDto.swift` (3), `BaseItemDto+Poster` (2), `BaseItemDto+Images`, `LogFile`, `UserViewLibrary:325`, `MediaPlayerManager:453`, `MediaPlayerItem+Build:39`, `ChapterPreviewImageProvider:54`, `TrickplayPreviewImageProvider:127`, `StoredValues+User:30`, `AutoPlayActionButton:47`, `VideoPlayerSettingsView:75`. |
| Views and components | `MainTabView:148`, `UserProfileRow:19`, `UserProfileHeroImage:20`, `ServerUsersRow` (Swiftfin target), `DefaultContentGroupProvider:16`. |

## Indirect / Cascade Impact
- **Everything that uses `ViewModel`.** It is the base class, so every subclass inherits `userSession` and `authenticatedClient`. Any change to `client`, `server` or `user` reaches all of them.
- **Permission checks.** `BaseItemDto+Permissions` and `BaseItemDto.swift:523,559` read `user.data.policy`. These feed UI gating such as media playback, Live TV management and admin actions.
- **Network calls.** All API calls go through `client`, which is built lazily once per session with the access token baked in. If the token or URL changes, the client is stale until a new `UserSession` is created.
- **Media player.** `MediaPlayerManager:453` throws if the session is missing. `mediaPlayerManager.reset()` runs on a user or server switch (`UserSessionManager.swift:312`). Preview image providers capture the client at call time.
- **Background services.** The socket manager (commands via `UserSessionManager+SocketCommands.swift`) and the connection manager are started and stopped by session lifecycle. Changing the `willStart` ordering or the `didStart` timing changes when connectivity resolves.
- **Root UI.** `UserSessionRootView.swift:34` uses `.id(currentSession?.user.id)`, which recreates the whole view tree when the user changes.
- **`.cached` factory.** `ViewModel` calls `$userSession.resolve(reset: .scope)` on `.didChangeServerConnection` (`ViewModel.swift:28-32`). `Container.currentUserSession.reset()` runs only in `updateCurrentSession` (`:310`).

## Contracts & Data
- **Optionality.** `currentUserSession` is `UserSession?`. Static `Container.shared.currentUserSession()` callers mostly use `guard let` or `?.`, and 3 throw `missingCurrentSession`. Making it non-optional would touch all 27 occurrences.
- **Immutability.** `server` and `user` are `let`, so a session is a snapshot. `UserSessionManager` replaces it rather than mutating it, and callers rely on that.
- **Lifecycle order.** `willStop` on the old session runs before `willStart` on the new one, and `currentSession` is set after `willStart` (`:305-311`).
- **Persisted data.**
  - `lastSignedInUserID` stores `UserSessionState`, a `RawRepresentable` string. Changing its raw format breaks stored state, though `resolveStoredSession` resets it to `.signedOut` on a mismatch (`:325-340`).
  - The session itself is not persisted. It is rebuilt from `StoredValues[.User.users]` and `StoredValues[.Server.servers]`.
- **Weak references.** The services hold the session weakly. Do not let anything keep it alive in a different way.

## Tests
- The repo has no app-level test target. The only tests I found are `SwiftfinMacros/Tests/SwiftfinMacrosTests/*` (macro tests), none of which cover `UserSession`.
- Coverage of `UserSession`, `UserSessionManager` and every dependent above is therefore zero, so changes can only be verified manually.

## Risks
- **HIGH overall.** The type sits behind app-wide dependency injection, has about 50 dependents across 28 files, and has no automated tests.
- **Riskiest sites:**
  1. `UserSessionManager.updateCurrentSession` (`:303-324`). Ordering and state transitions, and a failure here can leave the user signed out.
  2. `ViewModel.requireUserSession` (`:36`). It is the shared failure path for 12 files.
  3. The `.cached` factory. A stale session is possible if `reset()` is skipped.
  4. The lazy `client` and the service weak references.
  5. The Swiftfin and Swiftfin tvOS targets compile `Shared`. Platform-specific references, such as `ServerUsersRow` in `Swiftfin/`, are only visible by building both.

## Migration Checklist
1. Decide the change type: adding a field is low risk. Renaming or retyping `server`, `user` or `client`, or making the session non-optional, touches every site above.
2. For signature changes, re-grep `UserSession`, `currentUserSession`, `requireUserSession`, `authenticatedClient`, `authenticatedServer` and `authenticatedUser`. Update the `UserSessionService` conformers and the 4 `ItemComponentEditor` implementations together.
3. Keep the `updateCurrentSession` order (stop, start, set, reset factory, reset player, state, `didStart`) unless you have a reason to change it.
4. If you change `UserSessionState`, keep decoding the old raw values, or reset to `.signedOut`.
5. Build both the iOS and tvOS schemes.
6. Test manually: cold launch with a stored session, sign in, sign out, switch user and server, a deep link into another user, and background timeout. Also play a video while switching user, and try an admin action with a non-admin policy.

**Next commands:**
- `/atlas.flow "sign in and session switch"`
- `/atlas.impact "ViewModel.requireUserSession"`