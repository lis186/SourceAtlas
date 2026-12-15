🗺️ SourceAtlas: Impact
───────────────────────────────
💥 **UserSession** (`final class`, `Shared/Services/UserSession/UserSession.swift:13`) │ **90 dependents**

## Impact Summary
- **Risk: 🔴 HIGH.** It has 90 dependents, sits on the authentication path, and has no tests.
- **Dependents by category (they add up to 90, with no overlap):**
  - Services: 6
  - ViewModels: 18
  - Objects, Extensions and Store: 43
  - Views, Coordinators and Components: 23
- **By platform:**
  - `Shared/`: 80 files
  - iOS `Swiftfin/`: 10 files
  - tvOS: none directly, though tvOS builds `Shared/`.
- **How I counted:** a file counts if it names the type (20 files, matched as a whole word). It also counts if it uses `currentUserSession`, `requireUserSession()`, `userSession.` or `UserSessionManager`. A plain substring search finds 55 files, but most of those only mention `UserSessionManager`, `UserSessionState` or `UserSessionError`.

## What it owns
- **Fields:** `server`, `user`, and a lazy `client` (`UserSession.swift:15-18`).
- **Services:** `serverConnectionManager` and `serverSocketManager` (`:28`, `:30`).
- **Lifecycle:** `willStart`, `didStart` and `willStop` (`:47`, `:54`, `:61`) call every `UserSessionService`. `willStop` runs them in reverse order.
- **Objective-C:** there is no `@objc` exposure.

## Direct dependents
- **Creation and swap:** `UserSessionManager.swift:325` creates sessions. `:303` swaps them and resets the `currentUserSession` factory.
- **Service protocol:** `UserSessionService.swift:12-14` takes a `UserSession`. `ServerConnectionManager` and `ServerSocketManager` conform to it and each hold a weak reference (`:62` and `:47`).
- **Injection:** `ViewModel.swift:22`, `DefaultContentGroupProvider.swift:16`, `MainTabView.swift:148`, `UserProfileRow.swift:19`, `UserProfileHeroImage.swift:20` and `ServerUsersRow.swift:18` use `@Injected(\.currentUserSession)`. `requireUserSession()` (`ViewModel.swift:36`) has 16 call sites across 12 files.
- **Signatures that take a `UserSession`:**
  - the five `*ComponentEditor.search` methods
  - three `BaseItemDto` methods
  - `UserDto.getFullUser`
  - `MediaPlayerItem+Build.swift:190`
  - `PagingLibrary.swift:15`
- **Member usage:** `.client` appears 62 times, `.user` 51 times and `.server` 9 times. The two managers are reached from the session 8 times in total.

## Indirect impact
- **ViewModel subclasses:** about 39 of them inherit `userSession` from `ViewModel`.
- **Libraries:** the `PagingLibrary` subclasses (27 files under `Shared/Objects/Libraries`) hold a session through `PagingLibrary`.
- **BaseItemDto:** its Images, Permissions and Poster extensions read `currentUserSession`.
- **Media player:** the player manager and its preview providers depend on it.

## Tests
No test file references `UserSession`. The only tests in the repo are the unrelated macro tests in `SwiftfinMacros/Tests`. Nothing covers the lifecycle ordering, session swapping or the `requireUserSession` error.

## Migration checklist
- [ ] Decide what is changing: the fields, the lifecycle or the constructor.
- [ ] Update the constructor call (`UserSessionManager.swift:325`) and the swap logic (`:303`).
- [ ] Update the protocol and its two conformers.
- [ ] Update the 6 injection sites and the 16 `requireUserSession()` calls.
- [ ] Update the signatures that take a `UserSession`.
- [ ] Recheck the 62 `.client`, 51 `.user` and 9 `.server` uses.
- [ ] Build both the iOS and tvOS targets.
- [ ] Add tests before refactoring.

**Recommendations:**
1. Prefer additive changes, such as new lazy properties. They don't touch any of the 90 dependents.
2. Keep `ViewModel.userSession` and `requireUserSession()` stable as the main entry point.
3. Add tests around `updateCurrentSession` first.

**Swift-specific notes:**
- The `willStart`, `didStart` and `willStop` methods and `serverConnectionManager` are `@MainActor`.
- The `lazy` properties are not thread-safe.
- I didn't run the Swift analyzer script because it isn't available in this worktree.

**Verification:** all 90 paths exist, the categories sum to 90, and the counts come from live grep.

## Recommended Next
| # | Command | Purpose |
|---|---|---|
| 1 | `/sourceatlas:flow "Shared/Services/UserSession/UserSessionManager.swift"` | The start/stop chain runs through the manager, the session and 2 services. |
| 2 | `/sourceatlas:history "Shared/Services/UserSession"` | It is a critical path with 90 dependents, so check how often it changes. |

💾 Saved to `.sourceatlas/impact/usersession.md`

───────────────────────────────
🗺️ v2.13.1 │ Constitution v1.1