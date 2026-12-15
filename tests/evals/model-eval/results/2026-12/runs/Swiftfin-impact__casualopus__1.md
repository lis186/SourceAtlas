If you change `UserSession`'s public shape, roughly 55 files break. I found no test files that reference it, so the compiler is the only safety net. How much breaks depends on which member you touch.

## What it exposes and who uses it

`Shared/Services/UserSession/UserSession.swift` is small: `server`, `user`, a lazy `client`, two services, and three lifecycle methods.

| Member | Approx. uses | Where |
|---|---|---|
| `client` | ~60 | Every `*Library` in `Shared/Objects/Libraries/` (`pageState.userSession.client.send`), `BaseItemDto*` extensions, media player (`MediaPlayerItem+Build`, MPV/VLC proxies, trickplay/chapter preview providers), admin views (`DevicesView` reads `client.configuration.deviceID`/`deviceName`) |
| `user` | ~50 | Mostly `user.id` for request parameters. Also `user.data.policy` for permissions in `BaseItemDto+Permissions.swift`, `user.data.configuration` in `AutoPlayActionButton`, `user.accessToken`, `user.username` |
| `server` | ~10 | `SettingsView` (`name`, `isVersionCompatible`), `ServerConnectionManager` (`activeServerConnection`, `isAutoSwitchEnabled`), `ServerConnectionViewModel`, `MainTabView` |
| `serverConnectionManager` | 1 | `Shared/ViewModels/ServerConnectionViewModel.swift:157` |
| `init(server:user:)` | 1 | `UserSessionManager.resolveStoredSession()` (`UserSessionManager.swift:338`) |
| `willStart` / `didStart` / `willStop` | 1 | `UserSessionManager.updateCurrentSession` (`UserSessionManager.swift:303`) |

`ViewModel.swift` wraps it as `authenticatedClient`, `authenticatedServer` and `authenticatedUser`. Every view model subclass goes through those wrappers, so renaming `client`, `user` or `server` there is cheap. The many direct `userSession.client` / `.user.id` calls are a different story: you'd have to edit each one.

## Things that can break without a compile error

1. **It must stay a class.** `ServerConnectionManager` (line 62) and `ServerSocketManager` (line 47) hold `private weak var userSession: UserSession?`. Switching to a struct won't compile there. If you change ownership some other way, the services would keep a stale copy or a dead reference.
2. **`client` is built once.** It's `lazy`, so the URL (`server.effectiveServerURL`) and access token are fixed the first time anything reads `client`. Changing how the URL or token is passed in, or making `server`/`user` mutable, won't reach an existing client. Check the connection-switching path (`.didChangeServerConnection` → `ViewModel.init` resetting `$userSession`) if you touch this.
3. **How it's injected.** `Container.currentUserSession` is `.cached` and reset by hand in `updateCurrentSession` (`UserSessionManager.swift:310`). `@Injected(\.currentUserSession)` resolves when the owner is created: `ViewModel`, `UserProfileRow`, `UserProfileHeroImage`, `MainTabView`, `ServerUsersRow`, `DefaultContentGroupProvider`. If you create sessions differently, keep that reset or those objects will keep the old session.
4. **How "same session" is decided.** Session switching compares `server.id` and `user.id` (`UserSessionManager.swift:154` and `312`), not object identity. If you change what identifies a session, the media player may not reset when the user switches.
5. **Main-actor rules.** The lifecycle methods, `serverConnectionManager` and the `UserSessionService` protocol are `@MainActor`, but `client` and `serverSocketManager` aren't. Changing this will raise concurrency errors at the call sites listed above.
6. **Service order.** `services` starts as `[serverConnectionManager, serverSocketManager]` and stops in reverse. `ServerConnectionManager.willStart` resolves the active connection before the socket starts, so reordering or adding services can change startup behaviour.

## How hard each kind of change is

- **Adding a member:** safe.
- **Renaming or retyping `client`, `user` or `server`:** many mechanical edits across about 55 files, all caught by the compiler.
- **Changing `init`, the lifecycle methods or the service list:** contained in `UserSessionManager` and the two services.
- **Changing it from a class to something else, or touching how `client` is created and cached:** the risky ones. Most of the breakage would show up at runtime, not at compile time.

If you tell me which change you have in mind, I can narrow this down to the exact sites.