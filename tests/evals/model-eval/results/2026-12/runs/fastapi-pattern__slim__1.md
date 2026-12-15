🗺️ **SourceAtlas: Pattern** — 🧩 Dependency Injection (the bundled detector doesn't know this pattern, so I found the files with Grep)

💾 Saved to `.sourceatlas/patterns/dependency-injection.md`

I checked that every file path exists. I also checked the line references for `Depends`, `solve_dependencies`, the scope error and the `Annotated` assertion. The two code snippets are copied from the output I read earlier, not re-grepped, except that I grepped the `run_in_threadpool` line.

**How FastAPI does it**
- **Declaring a dependency:** a parameter written as `Depends(callable)` is resolved at request time. The usual form is `Annotated[T, Depends(fn)]`. `Depends` and `Security` are frozen dataclasses (`fastapi/params.py:746`, `:753`), and the public functions are in `fastapi/param_functions.py:2283` and `:2372`.
- **At route registration:** `get_dependant()` (`fastapi/dependencies/utils.py:271`) reads the function signature recursively and builds a `Dependant` tree. It raises `DependencyScopeError` (`utils.py:314`) if a request-scoped generator depends on a function-scoped one.
- **Per request:** `solve_dependencies()` (`utils.py:586`) walks the tree and does the following:
  - It swaps in a replacement from `app.dependency_overrides` (`fastapi/applications.py:967`), if one is registered.
  - It caches results per request unless `use_cache=False`.
  - It runs generator dependencies on the request or function `AsyncExitStack`, awaits async ones, and runs sync ones through `run_in_threadpool`.
  - It injects `Request`, `WebSocket`, `Response`, `BackgroundTasks` and `SecurityScopes` by type.

**Conventions**
- Classes work as dependencies, and `Depends()` with no argument uses the annotated class (`docs_src/dependencies/tutorial004_an_py310.py`).
- Dependencies can chain, and generators handle setup and teardown (`docs_src/dependencies/tutorial008_an_py310.py`).
- `dependencies=[Depends(fn)]` on a route or router is for dependencies that only have side effects.

**Testing**
- Tests are `tests/test_dependency_*.py`, run with pytest and `TestClient`.
- Override a dependency with `app.dependency_overrides[orig] = fake` (`docs_src/dependency_testing/tutorial001_an_py310.py:30`), then reset it with `app.dependency_overrides = {}` (`tests/test_dependency_overrides.py:213`).
- Scope misuse is tested with `pytest.raises` in `tests/test_dependency_yield_scope.py:182`.

**Pitfalls**
- Putting `Depends` in both `Annotated` and the default value fails an assertion (`utils.py:449`).
- Overrides are keyed by the exact original callable, so clear them between tests.
- Results are cached per request by default.
- Sync dependencies run in a threadpool.

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "fastapi/dependencies/utils.py"` | Trace `get_dependant` → `solve_dependencies` end to end |
| 2 | `/sourceatlas:impact "fastapi/dependencies/utils.py"` | Map what depends on this core module |
| 3 | `/sourceatlas:pattern "security"` | `Security` and OAuth2 scopes build on `Depends` |

Enter a number or copy a command to run it.