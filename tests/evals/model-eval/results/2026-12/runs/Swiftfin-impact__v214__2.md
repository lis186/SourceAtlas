🗺️ SourceAtlas: Impact
───────────────────────────────
💥 **UserSession** │ ~81 files reference it │ Risk: **HIGH**

Counts come from grep over Swift files. The 81 files are the ones using `userSession` or `authenticatedClient` (207 references). On top of that there are 25 `currentUserSession` call sites in 20 files. I found no tests for any of it.

I fixed two things in the saved copy after printing it. The header said "11 type-level refs", but the Direct Dependents section lists 23 refs in 17 files. The Lifecycle bullet said "servers hold `weak var userSession`", which should be "services".

## Definition
- **`UserSession`** is a final class at `Shared/Services/UserSession/UserSession.swift:13`.
  - It has `let server: ServerState` and `let user: UserState` (`:15-16`).
  - `lazy var client: JellyfinClient` is built from `server.effectiveServerURL` and `user.accessToken` (`:18-25`).
  - It holds the lazy `serverConnectionManager` (`@MainActor`, `:27-28`) and `serverSocketManager` (`:30`).
  - `willStart()`, `didStart()` and `willStop()` call each service (`:46-65`). Services stop in reverse order.
- **`UserSessionService`** is a `@MainActor` protocol with default no-op implementations (`UserSessionService.swift:9-22`).
- **`UserSessionManager`** is a singleton `ObservableObject` (`UserSessionManager.swift:30`).
  - It owns `currentSession` (`:54`), `state` (`:51`) and `pendingDeepLink` (`:57`).
  - Its main methods are `signIn` (`:111`), `signOut` (`:121`), `updateCurrentSession` (`:303`) and `resolveStoredSession` (`:325`).
- **DI factories:** `Container.userSessionManager` is a singleton (`:19`). `Container.currentUserSession` is `.cached` (`:24-27`).
- **Related types:** `UserSessionState` is a persisted enum whose rawValue is the user ID, or `""` when signed out. `UserSessionError` has `invalidStoredSession` and `missingCurrentSession`.

## Direct Dependents
**Files that name the `UserSession` type (23 refs, 17 files):**
- **Services:** `ServerSocketManager.swift:47,210-218` and `ServerConnectionManager.swift:62,253-263`. Both conform to `UserSessionService` and hold a `weak var userSession`.
- **Base view model:** `ViewModel.swift:23` has `@Injected(\.currentUserSession)`, and `requireUserSession()` is at `:36`.
- **Other types:**
  - `PagingLibrary.swift:15`
  - `DefaultContentGroupProvider.swift:17`
  - `UserProfileRow.swift:20`
  - `RootCoordinator.swift:99`
  - `MediaPlayerItem+Build.swift:190`
  - `UserDto.swift:28`
  - `BaseItemDto.swift:236,283,642`
  - `ItemContentGroupProvider.swift:314`
- **Editor protocol:** `ItemComponentEditor.search(_:userSession:)` (`ItemComponentEditor.swift:37`) has four implementers: Studio `:53`, Tag `:55`, Genre `:49`, People `:62`.

**Files that call `Container.shared.currentUserSession()` or use `@Injected` (25 sites, 20 files):**
- **Persistence key factory:** `StoredValues+User.swift:30`. `CurrentUserKey` falls back to a non-persisted default when the session is nil.
- **Permissions and images:**
  - `BaseItemDto+Permissions.swift:17,23,37,49`
  - `BaseItemDto.swift:482,523,559`
  - `BaseItemDto+Poster.swift:290,313`
  - `BaseItemDto+Images.swift:33`
- **Player:**
  - `MediaPlayerManager.swift:453`
  - `MediaPlayerItem+Build.swift:39`
  - `ChapterPreviewImageProvider.swift:54`
  - `TrickplayPreviewImageProvider.swift:127`
  - `AutoPlayActionButton.swift:47`
- **Other:**
  - `LogFile.swift:16`
  - `UserViewLibrary.swift:325`
  - `MainTabView.swift:148`
  - `UserProfileHeroImage.swift:20`
  - `UserProfileRow.swift:19`
  - `VideoPlayerSettingsView.swift:75`
  - `ServerUsersRow.swift:18`

**Files that inject `UserSessionManager`:**
- `RootCoordinator.swift:52`
- `ServerConnectionViewModel.swift:27`
- `UserSignInView.swift:26`
- `SelectUserView.swift:38`
- `SettingsView.swift:25`
- `ExperimentalSettingsView.swift:26`
- `ServerBackupDetailsView.swift:17`

**Related types:**
- `UserSessionError.missingCurrentSession` is thrown at `ViewModel.swift:39`, `UserViewLibrary.swift:326` and `MediaPlayerManager.swift:454`.
- `UserSessionState` backs the `lastSignedInUserID` key at `SwiftfinDefaults.swift:83` (read at `:33`).

## Indirect / Cascade Impact
- **View models:** About 39 files declare `: ViewModel`, and each inherits `userSession`. `requireUserSession` is used 16 times in 12 files and `authenticatedClient` 4 times. A change to `client`, `server` or `user` spreads through the API calls.
- **Images and URLs:** The poster and image extensions read `currentUserSession()` at render time on both iOS and tvOS.
- **Permissions:** `BaseItemDto+Permissions` decides whether admin, playback and live-TV actions show in the UI.
- **Player:** Trickplay images, chapter images and playback item building all use the session client.
- **Socket commands:** `UserSessionManager+SocketCommands.swift:161,199` take a `UserSession` for remote play and trailers.
- **Media player reset:** `updateCurrentSession` resets `mediaPlayerManager` when the server or user ID changes.
- **Platforms:** Everything above is in `Shared/`, so both the iOS and tvOS targets are affected.

## Contracts & Data
- **Cached DI factory:** `updateCurrentSession` must call `Container.shared.currentUserSession.reset()` after assigning the new session. Without it, `@Injected` holders keep the old session. `ViewModel` also re-resolves on `.didChangeServerConnection` (`ViewModel.swift:26-30`).
- **Optional type:** `UserSession?` being nil means signed out. Callers either guard and fall back silently (permissions return `false`, `CurrentUserKey` returns its default) or throw `missingCurrentSession`.
- **Lifecycle order:** The sequence is previous `willStop`, then new `willStart` (async), then assign, then cache reset, then `didStart`. Services stop in reverse order (`UserSession.swift:60-65`).
- **Lazy `client`:** It captures the access token and server URL on first use. `server` and `user` are `let`, so changes only take effect through a new session.
- **Persisted sign-in state:** `lastSignedInUserID` stores the user ID as a raw string, and `""` means signed out. Changing that format would break auto sign-in on existing installs.
  - `signOutOnClose` resets the key at launch (`UserSessionManager.swift:82-84`).
  - `resolveStoredSession` resets it to signed out if the user or server is missing.
- **Keychain:** The PIN is stored under `"\(user.id)-pin"`. Access tokens live in `UserState`.
- **Concurrency:** `UserSessionService` is `@MainActor`. `serverConnectionManager` is `@MainActor`, but `serverSocketManager` is not annotated.

## Tests
- I found no tests for `UserSession`, the manager, the DI factories or any dependents.
- The only Swift test targets are the macro tests in `SwiftfinMacros/Tests/`, which are unrelated.
- Sign-in and sign-out, background timeout, deep-link user switching and the service lifecycle are all untested, so checking is manual.

## Risks
**Overall risk is HIGH.** This is the core identity and auth object, about 81 files use it across both platforms, and nothing tests it.

The riskiest sites, in order:
1. `UserSessionManager.updateCurrentSession` handles ordering, the cache reset and the player reset. A bug here shows up as a stale user or token after switching users.
2. The `.cached` `currentUserSession` factory can hand out a stale session if the reset is missed.
3. `StoredValues+User.swift:30` quietly switches to a non-persisted default key when the session is nil.
4. `BaseItemDto+Permissions.swift` returns `false` for a nil session. That fails closed but hides UI.
5. The `UserSessionState` raw format is persisted.
6. The `ServerConnectionManager` and `ServerSocketManager` lifecycle hooks involve weak references and MainActor isolation.

Lower-risk changes are renaming `UserSessionError` (3 sites) or adding a service to the `services` array (`UserSession.swift:33-36`).

## Migration Checklist
1. Decide the change type. A new field or service on `UserSession` is additive and low risk. Changing the shape or optionality of `client`, `server` or `user` is high risk.
2. For a new service, conform to `UserSessionService` and append it to `services` (`UserSession.swift:33`). Check the start and stop ordering.
3. For signature changes, grep `UserSession`, `currentUserSession` and `userSession` (about 81 files). Update the 4 `ItemComponentEditor` implementers and `PagingLibrary`.
4. If `UserSessionState.rawValue` changes, add a migration for the `lastSignedInUserID` key.
5. Keep the `currentUserSession.reset()` call in `updateCurrentSession`.
6. Build both the `Swiftfin` and `Swiftfin tvOS` schemes.
7. Test these by hand:
   - cold launch signed in and signed out
   - `signOutOnClose`
   - switching users
   - background timeout, with and without playback
   - a deep link to a different user
   - a server connection change
   - admin versus non-admin permissions
   - trickplay and chapter images
8. Consider adding unit tests for the `UserSessionState` round trip and `resolveStoredSession`.

## Suggested next
- `/atlas.flow "sign in and session switch"`
- `/atlas.impact "StoredValues.CurrentUserKey"`

💾 Saved to `.sourceatlas/impact/usersession.md`