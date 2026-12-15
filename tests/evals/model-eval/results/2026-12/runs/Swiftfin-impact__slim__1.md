🗺️ **SourceAtlas: Impact — `UserSession`**

💾 Saved to `.sourceatlas/impact/usersession.md`

**Risk: 🔴 HIGH.** `UserSession` is the core session object. It has many dependents, and I found no tests for it.

**Definition:** `Shared/Services/UserSession/UserSession.swift:13`
- It is a `final class` holding `server` and `user`, plus a lazy `client`.
- It also holds `serverConnectionManager` and `serverSocketManager`, and drives the service lifecycle (`willStart`, `didStart`, `willStop`).
- `UserSessionManager.swift:54` holds the current session. The `currentUserSession` factory at `:24` exposes it.

**Counts (from actual searches):**
- 19 files name the `UserSession` type.
- 82 files use a `userSession` value, excluding the definition file.
- 20 files call or inject `currentUserSession` (27 occurrences).
- 37 `ViewModel` subclasses inherit `ViewModel.userSession` (`ViewModel.swift:23`).
- Member usage through `userSession.`:

| Member | Uses |
|---|---|
| `.client` | 62 |
| `.user` | 51 |
| `.server` | 9 |
| `.serverConnectionManager` | 1 |
| `.serverSocketManager` | 0 |

**Direct dependents (break immediately):**
- The `UserSessionService` protocol and its two conformers, `ServerSocketManager` and `ServerConnectionManager`.
- `UserSessionManager` and its `+SocketCommands` extension.
- `ViewModel`.
- Functions that take a `UserSession` parameter: the item component editors, `MediaPlayerItem+Build`, `UserDto.getFullUser`, `BaseItemDto.getFullItem`, and `ItemContentGroupProvider`.

**Transitive (may break):**
- The 20 `currentUserSession` files, including the `BaseItemDto+Permissions` policy checks.
- The 37 `ViewModel` subclasses.
- The preview image providers.

**Tests:** None reference `UserSession`. The only test directory I found is `SwiftfinMacros/Tests`, which is unrelated.

**Swift risks:**
- The class has no `@objc` exposure, and there's no bridging header at the repo root.
- Both services hold weak references to the session. I found no `unowned` uses.
- `client` is lazy and built from `user.accessToken` on first access. A token change after init won't reach an existing client.

The Migration Checklist is in the saved report.

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "UserSessionManager.setCurrentSession"` | Trace how a session is created, started and stopped across the services |
| 2 | `/sourceatlas:history "Shared/Services/UserSession"` | Check how often this area changes before refactoring |