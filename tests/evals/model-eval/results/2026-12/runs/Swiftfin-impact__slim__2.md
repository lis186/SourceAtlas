# 🗺️ SourceAtlas: Impact — `UserSession`

**91 dependent files** (the definition file is excluded) — Risk: 🔴 HIGH. Nothing in the repo tests any of them, it sits on the auth/session path, and more than 15 files depend on it.

## Dependents by layer
Each file is counted once, and the layers sum to 91.

| Layer | Files |
|---|---|
| `Shared/Objects` | 40 |
| `Shared/ViewModels` | 18 |
| `Swiftfin` (iOS) | 9 |
| `Shared/Views` | 7 |
| `Shared/Services` | 6 |
| `Shared/Extensions` | 6 |
| `Shared/Coordinators` | 2 |
| `Shared/Components` | 2 |
| `Shared/SwiftfinStore` | 1 |
| `Swiftfin tvOS` | 0 (reaches it through `Shared`) |

- **Direct:** 33 files use the `UserSession` type or inject `currentUserSession`. Those will break at compile time if the API changes.
- **Transitive:** 58 files only touch the inherited `userSession` property. They may break.

## Definition
- `Shared/Services/UserSession/UserSession.swift:13` is `final class UserSession`. It holds `server` and `user`, a lazy `client`, `serverConnectionManager` and `serverSocketManager`, and the `willStart`, `didStart` and `willStop` lifecycle methods.
- It's exposed through the Factory `Container.currentUserSession` at `UserSessionManager.swift:24`. The factory is cached and reset at `:310`.
- `ViewModel.swift:22` injects it as `userSession`, and `requireUserSession()` is at `:36`. Every `ViewModel` subclass inherits both. The most commonly used part of the class is its members.

## Member usage
These counts come from a search of the code.

| Member | Uses |
|---|---|
| `.client` | 62 |
| `.user` | 51 |
| `.server` | 9 |
| `.serverConnectionManager` | 1 |

`currentUserSession` is looked up or injected in 27 places across 20 files. Renaming or retyping `client` or `user` has the widest reach.

## Swift-specific risks
- There is no ObjC or bridging-header involvement. I found no `@objc` attributes and no `.h` or `.m` references.
- `ServerSocketManager.swift:47` and `ServerConnectionManager.swift:62` hold `UserSession` as `weak var`. A change to who owns the session would turn those references nil without any compile error.
- The lifecycle methods are `@MainActor`. A change to that isolation affects every `UserSessionService` conformer.

## Tests
No test file mentions `UserSession`. The only test file in the repo is `OptionSetMacroTests.swift`. Add tests for the session lifecycle and `UserSessionManager` before refactoring.

The full report, with the line-by-line list and the migration checklist, is saved to `.sourceatlas/impact/usersession.md`.

## Recommended next
1. `/sourceatlas:flow "UserSessionManager sign-in"` traces the session start and stop lifecycle.
2. `/sourceatlas:history "Shared/Services/UserSession"` shows how often this area changes and what changes with it.