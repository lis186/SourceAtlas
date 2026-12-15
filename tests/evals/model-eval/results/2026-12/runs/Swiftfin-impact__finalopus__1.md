```
🗺️ SourceAtlas: Impact
───────────────────────────────
💥 UserSession │ 86 dependent files │ Risk: HIGH
```

There was no cache file (`.sourceatlas/impact/usersession.md` doesn't exist), so this is a fresh analysis.

## Definition

`UserSession` is defined at `Shared/Services/UserSession/UserSession.swift:13`. It's a `final class` and a reference type, so callers compare and hold it by identity.

| Member | Line | Notes |
|---|---|---|
| `let server: ServerState` | :15 | |
| `let user: UserState` | :16 | Carries `accessToken` and `data.policy` |
| `lazy var client: JellyfinClient` | :18 | Built **once** from `server.effectiveServerURL` + `user.accessToken` |
| `@MainActor lazy var serverConnectionManager` | :28 | |
| `lazy var serverSocketManager` | :30 | |
| `private lazy var services: [any UserSessionService]` | :33 | Start order: connection, then socket |
| `willStart()` (async) / `didStart()` / `willStop()` | :47 / :54 / :61 | `willStop` runs the services in **reverse** order |

Related pieces:
- `UserSessionService` protocol (`UserSessionService.swift:10`)
- `UserSessionError` (`UserSessionError.swift:9`)
- DI factory `Container.currentUserSession`, which is `.cached` (`UserSessionManager.swift:24-27`)
- `UserSessionManager.currentSession`, which is `@Published` (`UserSessionManager.swift:54`)

## Direct Dependents

There are 86 files outside the definition file. They reach `UserSession` in these ways:

| Access path | Count |
|---|---|
| Uses of `userSession.client` | 63 |
| Uses of `userSession.user` | 51 |
| Uses of `userSession.server` | 9 |
| Uses of `userSession.serverConnectionManager` | 1 |
| Files naming the type `UserSession` directly | 20 |
| `@Injected(\.currentUserSession)` / `Container.shared.currentUserSession()` | 26 sites |
| `requireUserSession()` | 16 calls in 12 files |
| `$currentSession` publisher subscriptions | 5 |

Files by layer:

| Layer | Files |
|---|---|
| `Shared/Objects` (PagingLibrary, Libraries, MediaPlayerManager) | 36 |
| `Shared/ViewModels` | 10 |
| `Swiftfin/Views` (iOS only) | 9 |
| `Shared/Views` | 6 |
| `Shared/Services` | 6 |
| `Shared/Extensions` (JellyfinAPI) | 6 |
| `Shared/Coordinators` | 2 |
| `Shared/Components` | 2 |
| `Shared/SwiftfinStore` | 1 |

No files under `Swiftfin tvOS/` reference it directly. tvOS is still affected through `Shared/`.

Some notable call sites:
- **Base class:** `ViewModel.swift:22-48` injects `userSession` and provides `requireUserSession()` and `authenticatedClient`. All **38 `ViewModel` subclasses** inherit this.
- **Function signatures that take `UserSession`:** the `ItemComponentEditor.search(_:userSession:)` protocol (`ItemComponentEditor.swift:37`) and its 4 implementations, `BaseItemDto.getFullItem` (`BaseItemDto.swift:642`), `UserDto.getFullUser` (`UserDto.swift:28`), `MediaPlayerItem+Build.swift:190`, `PagingLibrary.swift:15` (`let userSession`), and `ItemContentGroupProvider.swift:314`.
- **Global reads that don't go through a view model:** the `BaseItemDto+Permissions.swift:17,23,37,49` permission checks, `BaseItemDto.swift:482,523,559`, `BaseItemDto+Images.swift:33`, `BaseItemDto+Poster.swift:290,313`, `LogFile.swift:16`, and the Trickplay/Chapter preview providers.

## Indirect / Cascade Impact

- **Per-user storage keys:** `StoredValues.CurrentUserKey` (`StoredValues+User.swift:30`) builds a key's owner ID from `currentUserSession()?.user.id`. If `user` or its `id` changes, per-user settings can silently fall back to their defaults.
- **Socket commands:** `UserSessionManager+SocketCommands.swift:18-44` uses `switchToLatest` on `session?.serverSocketManager.*`. `ServerTasksViewModel.swift:58` and `PlaybackInformationSupplement.swift:288` subscribe the same way. Remote play commands, the admin task list and stream info all depend on the socket manager living on the session.
- **UI rebuilds:** `UserSessionRootView.swift:34` re-creates `MainTabView` with `.id(currentSession?.user.id)`. `RootCoordinator.swift:90-105` switches accent colour and appearance between per-user and app-wide preferences depending on whether the session is nil.
- **Media player reset:** this only happens when `server.id` or `user.id` differs between the old and new session (`UserSessionManager.swift:313`).
- **Data shapes:** `UserSession` itself is never serialized. It's rebuilt from `Defaults[.lastSignedInUserID]`, `StoredValues[.User.users]` and `StoredValues[.Server.servers]` (`UserSessionManager.swift:325-343`). Changing the init inputs means updating `resolveStoredSession`, but no stored data has to be migrated.

## Contracts & Data

1. **Lifecycle order** (`UserSessionManager.swift:303-322`): the old session's `willStop()` runs, then the new session's `await willStart()`, then `currentSession` is assigned, then `currentUserSession.reset()`, then `state` is updated, then `didStart()`. Both managers rely on `willStart` setting their `weak var userSession` before `didStart` starts them (`ServerSocketManager.swift:210-219`, `ServerConnectionManager.swift:253-263`).
2. **Services hold weak references** (`ServerSocketManager.swift:47`, `ServerConnectionManager.swift:62`). The manager's `currentSession` must be the strong owner. If ownership moves, the services quietly do nothing (for example the guard at `ServerSocketManager.swift:115`).
3. **`client` is created once.** It captures `effectiveServerURL` the first time it's accessed. Nothing reassigns `.client` (searched: 0 matches). Two things follow:
   - When `didChangeServerConnection` fires, `ViewModel.swift:31` re-resolves `currentUserSession`. That only returns the **same** cached object, with its old client. The socket reconnects (`ServerSocketManager.swift:201`), but HTTP calls keep the old URL until `appWillEnterForeground` creates a new session (`UserSessionManager.swift` around line 195). This is worth checking before changing how `client` is built, because the code may already depend on this behaviour.
   - A foreground refresh always creates a **new** `UserSession` instance. View models and `PagingLibrary` instances created earlier keep the old, stopped instance.
4. **Nil handling:** `requireUserSession()` throws `UserSessionError.missingCurrentSession` (`ViewModel.swift:36-43`). The permission helpers instead return `false` when there's no session (`BaseItemDto+Permissions.swift:17`).
5. **Threading:** `serverConnectionManager`, `services` and the lifecycle methods are `@MainActor`. `client` and `serverSocketManager` are not.

## Tests

- There are **no tests** covering `UserSession`, `UserSessionManager` or any dependent. The only test target in the repo is `SwiftfinMacros/Tests`.
- Uncovered and riskiest: the lifecycle ordering, socket command routing, `CurrentUserKey` scoping and permission gating. You'll need to check these by hand.

## Risks

| Level | Area | Why |
|---|---|---|
| 🔴 | Renaming or retyping `client` | 63 call sites, plus everything built on `ViewModel.authenticatedClient` and its 38 subclasses |
| 🔴 | `user` / `server` shape | 51 + 9 call sites. Breaks `CurrentUserKey` scoping, permission checks and the player reset condition |
| 🔴 | Lifecycle methods or service order | No tests. A silent failure here kills sockets, remote control and connection auto-switch |
| 🟠 | `class` → `struct` or `actor` | The `weak` references in the services, the `.cached` factory and the `@MainActor` lazy properties all assume a class |
| 🟠 | Factory scope (`.cached`) | All 26 injection sites, plus the `reset()` call in `updateCurrentSession` |
| 🟡 | Adding a new member or service | Low risk. Add it to `services` if it needs lifecycle hooks |

## Migration Checklist

1. Decide which surface you're changing. `client`, `user` and `server` affect 60+ sites; the lifecycle methods only touch `UserSessionManager` and the two services.
2. If you change `client`, update `ViewModel.authenticatedClient`, the `ItemComponentEditor` protocol and its 4 implementations, and the global `Container.shared.currentUserSession()?.client` reads.
3. Keep the order `willStart` → assign → `reset()` → `didStart` in `UserSessionManager.swift:303-322`.
4. If you touch `user.id` or `server.id`, check `StoredValues+User.swift:30`, `UserSessionRootView.swift:34` and `UserSessionManager.swift:313`.
5. Build both the iOS and tvOS schemes, since tvOS uses `UserSession` only through `Shared/`.
6. Smoke-test by hand:
   - sign in, sign out and switch users
   - background the app and come back
   - switch server connections, and confirm HTTP requests go to the new URL
   - remote play/playstate commands
   - the admin Tasks view and the player stream info
   - permission-gated actions such as delete and Live TV management
7. Consider adding unit tests for `UserSessionManager.updateCurrentSession`, using a stub `UserSessionService`, before making the change.

**Suggested next commands**
- `/atlas.impact "UserSessionManager"`
- `/atlas.flow "server connection auto-switch"` (to confirm or rule out the stale-`client` behaviour in Contracts point 3)