🗺️ SourceAtlas: Impact
───────────────────────────────
💥 **UserSession** │ 103 dependent files

**What it is:** `final class UserSession` (`Shared/Services/UserSession/UserSession.swift:13`). It holds `server`, `user`, a lazy Jellyfin `client`, and two services (`serverConnectionManager`, `serverSocketManager`). It also runs the `willStart` / `didStart` / `willStop` lifecycle. `UserSessionManager.currentSession` (`UserSessionManager.swift:54`) owns it. It reaches the rest of the app through the cached DI factory `currentUserSession` (`:24`).

**Risk: 🔴 HIGH.** It sits on the auth path, has 103 dependent files, and has no tests.

**Dependents** (103 files; the categories don't overlap)

| Category | Files |
|---|---|
| Session core | 7 |
| Coordinators and root views | 3 |
| Other services and store | 5 |
| ViewModels and Objects | 60 |
| JellyfinAPI extensions | 6 |
| Views and Components | 22 |

- Shared has 76 files and the iOS app has 9.
- tvOS has none directly. It reaches the session only through the shared ViewModels.

**Member usage** (counted with grep)
- `.client`: 63 uses in 53 files. This is the riskiest member to change.
- `.user`: 51 uses in 31 files, including the permission checks in `BaseItemDto+Permissions.swift:17,23,37,49`.
- `.server`: 9 uses.
- `Container.shared.currentUserSession()`: 27 uses in 20 files.
- `requireUserSession()`: 16 uses.
- `authenticatedClient`: 4 uses.

**Indirect reach**
- The base `ViewModel.userSession` (`ViewModel.swift:23`) is inherited by about 38 subclasses, plus the iOS admin views that read it.
- `ItemComponentEditor.search(userSession:)` and its four conformers take a `UserSession` parameter.
- `ServerConnectionManager` and `ServerSocketManager` conform to `UserSessionService`.

**Tests:** none reference it. The only test directory is `SwiftfinMacros/Tests`, and those tests are unrelated.

**Things to watch**
- The `@MainActor` isolation on the lazy members, and `willStart` being async while the other two hooks are sync.
- Both services hold `userSession` weakly (`ServerConnectionManager.swift:62`, `ServerSocketManager.swift:47`). Keep it that way.
- `ServerUsersRow.swift:69` force-unwraps `userSession!.client`.
- `UserSessionManager.swift:310` resets the factory, and the ViewModel re-resolves it on `didChangeServerConnection`. Both need to keep working.

**Recommendations**
1. Keep `client`, `user` and `server` source-compatible, and add new members instead of renaming.
2. Prefer `requireUserSession()` or `authenticatedClient` in new code.
3. Add tests for `updateCurrentSession` ordering before any refactor.
4. Run `/atlas.impact "UserSessionManager"` or `/atlas.flow "sign in"` next.

I skipped the Swift analyzer script and ast-grep, and used plain grep. The 60/22 split is by file path. The 103 count is case-insensitive, so it may include a few comments.

💾 Saved to `.sourceatlas/impact/usersession.md`