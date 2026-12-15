🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 dependency injection

No cached result was found, so this is a fresh analysis. I didn't pass `--save`, so nothing was written to disk.

## Overview

This repo is FastAPI itself, so "dependency injection" means two things:

1. **The DI engine** in `fastapi/`. A marker object (`Depends` or `Security`) is turned into a tree of `Dependant` objects when routes are registered. That tree is then resolved recursively on every request.
2. **Uses of DI**: the documentation examples in `docs_src/` and the regression tests in `tests/`. This is where most contributions land.

How a dependency flows through the engine:

```
Depends(fn)                       fastapi/param_functions.py:2283  → returns params.Depends (params.py:746)
  └ analyze_param()               fastapi/dependencies/utils.py:381  finds Depends in Annotated[...] or the default value
  └ get_dependant()               fastapi/dependencies/utils.py:271  builds the tree recursively at route registration
  └ route/router `dependencies=[...]`
      → get_parameterless_sub_dependant()   utils.py:132, inserted at routing.py:861-866
  └ solve_dependencies()          fastapi/dependencies/utils.py:586  runs per request: overrides → cache → yield/async/sync
```

## Best Examples

**1. Function dependency, Annotated style (the shape new code should copy).** From `docs_src/dependencies/tutorial001_an_py310.py`:
```python
async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
    return {"q": q, "skip": skip, "limit": limit}

@app.get("/items/")
async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
```
The dependency's own parameters become query, header, cookie, or body fields, exactly like endpoint parameters. That's because `get_dependant` runs the same `analyze_param` on them (`utils.py:294-346`).

**2. Class used as a dependency, with the shortcut `Depends()`.** From `docs_src/dependencies/tutorial004_an_py310.py`:
```python
async def read_items(commons: Annotated[CommonQueryParams, Depends()]):
```
When `dependency` is `None`, the engine uses the type annotation as the callable (`utils.py:468-471`).

**3. Dependencies with `yield` (setup and teardown), chained.** From `docs_src/dependencies/tutorial008_an_py310.py`:
```python
async def dependency_a():
    dep_a = generate_dep_a()
    try:
        yield dep_a
    finally:
        dep_a.close()

async def dependency_b(dep_a: Annotated[DepA, Depends(dependency_a)]): ...
```

**Path and router level dependencies** (side effects only, no value injected). From `docs_src/bigger_applications/app_an_py310/`:
- `main.py:7`: `FastAPI(dependencies=[Depends(get_query_token)])`
- `routers/items.py:8`: `dependencies=[Depends(get_token_header)]`
- `dependencies.py` raises `HTTPException` when validation fails.

**Older vs newer style:** both work. `tests/test_dependency_overrides.py:15` still uses `commons: dict = Depends(common_parameters)`. The docs treat the `*_an_py310.py` (Annotated) variant as primary; for example, `docs/en/docs/tutorial/dependencies/index.md:34` includes the `_an_` file. **New code should use `Annotated[T, Depends(...)]`.**

## Key Conventions

**`Depends` and `Security` are frozen dataclasses** (`params.py:745-754`) with these fields:
- `dependency`
- `use_cache=True`
- `scope: "function" | "request" | None`
- `Security` adds `scopes`

**Public factories live in `param_functions.py`.** They wrap each argument in `Annotated[..., Doc(...)]` for the API docs (`param_functions.py:2283-2369`). `Depends` is re-exported at `fastapi/__init__.py:14`.

**How a parameter is classified** (`analyze_param`):
- In `Annotated`, the last FastAPI-specific marker wins (`utils.py:419-422`).
- `Depends` in both `Annotated` and the default value is an error (`utils.py:448-451`).

**Special types are injected, not resolved as dependencies.** `Request`, `WebSocket`, `HTTPConnection`, `Response`, `BackgroundTasks` and `SecurityScopes` are passed in directly unless an explicit `Depends` is present (`utils.py:350-371`, `473-489`).

**Caching:**
- Per request, a dependency runs once per cache key `(call, sorted oauth scopes if relevant, computed scope)` (`models.py:82-96`).
- `use_cache=False` turns this off (`utils.py:660`).

**How a dependency is executed:**
- Generator dependencies are entered on an `AsyncExitStack`.
- `async def` dependencies are awaited.
- Plain `def` dependencies run in the threadpool (`utils.py:662-676`).

**Scopes for `yield` dependencies:**
- A generator dependency defaults to `"request"` scope (`models.py:229-234`).
- `scope="function"` tears it down before the response is sent, using `fastapi_function_astack` (`utils.py:666-667`). The routing layer sets up both stacks (`routing.py:140-143`).
- The endpoint itself is built with `scope="function"` (`routing.py:861`).

**Callable detection:** the engine unwraps `functools.partial` objects, decorators, and instances that define `__call__` (`models.py:18-28`, `137-226`). Tests: `test_dependency_partial.py`, `test_dependency_wrapped.py`.

**Overrides:**
- Set them with `app.dependency_overrides[original] = replacement` (`applications.py:967-987`). Routers pass the app down as `dependency_overrides_provider`.
- When an override is set, `solve_dependencies` rebuilds the dependant from the replacement on every request (`utils.py:623-638`).

**Errors:**
- User dependencies raise `HTTPException`.
- Validation errors from a dependency's parameters are collected along with the endpoint's own errors (`utils.py:653-655`, `697`).
- Configuration mistakes are `assert`s or `DependencyScopeError` (`exceptions.py:167`).

## Testing

**Docs example tests** live in `tests/test_tutorial/test_dependencies/test_tutorialNNN.py`.
- Each one imports `docs_src.dependencies.<module>` through a parametrized fixture that covers both the plain and `_an_` variants (`test_tutorial005.py:10-21`). They then exercise the module's `app` with `TestClient` and compare against `inline_snapshot.snapshot`.
- For examples that call undefined helpers, the helpers are patched with `unittest.mock.patch(..., create=True)` (`test_tutorial008.py:41-60`).

**Core engine tests** are flat files at `tests/test_dependency_*.py`, for example:
- `test_dependency_cache.py`
- `test_dependency_overrides.py`
- `test_dependency_yield_scope.py`
- `test_dependency_partial.py`
- `test_dependency_wrapped.py`
- `test_security_scopes*.py`

They define a small app inline and use `TestClient`.

**Mocking:** the codebase replaces dependencies with `app.dependency_overrides` rather than mock libraries. See `docs_src/dependency_testing/tutorial001_an_py310.py` and `tests/test_dependency_overrides.py`.

There's no separate e2e suite; `TestClient` tests are the integration layer.

## Pitfalls

**CI requires 100% coverage** (`.github/workflows/test.yml:311`, `coverage report --fail-under=100`). Coverage includes `docs_src`, `tests` and `fastapi` (`pyproject.toml:238-242`).
- Every new `docs_src` file needs a test, or an entry in the `omit` list (see `pyproject.toml:249-250`).
- Unreachable branches in the engine use `# pragma: no cover`.

**Lint:**
- `B008` (function calls in argument defaults) is ignored globally, so `= Depends(...)` is allowed (`pyproject.toml:278`).
- Examples that reference undefined names need a per-file `F821` ignore (`pyproject.toml:286-288`).

**Type checking:** pre-commit runs `mypy fastapi` and `ty check` (`.pre-commit-config.yaml:41,48`). `docs_src` has relaxed mypy rules (`pyproject.toml:217-220`).

**Scope errors:** a `"request"`-scoped generator dependency can't depend on a `scope="function"` one; this raises `DependencyScopeError` (`utils.py:304-317`).

**Annotation pitfalls:**
- A stringified annotation that only exists under `TYPE_CHECKING` falls back to a forward ref (`utils.py:198-210`).
- The Annotated variant of tutorial008 is marked `xfail` before Python 3.14 because of `NameError: DepA` (`test_tutorial008.py:15-21`).

**Overrides are keyed by the original callable object**, so an override must use the exact function or class object that was passed to `Depends` (`utils.py:628-630`).

**Docs layout:**
- Example files are named `tutorialNNN_py310.py` plus `tutorialNNN_an_py310.py`.
- Docs pull them in with `{* ../../docs_src/dependencies/<file>.py hl[...] *}` (`docs/en/docs/tutorial/dependencies/index.md:34`).

## Step-by-Step Guide

**A. Adding a dependency to an app, or a docs example**

1. Write the dependency as a `def` or `async def` function, or a class.
   - Its parameters can use `Query`, `Header`, `Cookie` or `Body`, or other `Depends`.
   - For teardown, use `yield` inside `try/finally`.
2. Inject it with `x: Annotated[T, Depends(dep)]`. If it's only needed for its side effects, use `dependencies=[Depends(dep)]` on the path decorator, the `APIRouter` or `FastAPI`.
3. Raise `HTTPException` for auth or validation failures.
4. Docs example only:
   - Add both `docs_src/dependencies/tutorialNNN_py310.py` and `tutorialNNN_an_py310.py`.
   - Include them in the matching `docs/en/docs/tutorial/dependencies/*.md` page.
   - Add `tests/test_tutorial/test_dependencies/test_tutorialNNN.py` following `test_tutorial005.py`.
5. Test it with `TestClient`. Swap out expensive dependencies through `app.dependency_overrides`.

**B. Changing the engine itself (a new `Depends` option)**

1. Add the field to `params.Depends` (`params.py:746`).
2. Add a documented argument to `param_functions.Depends` (`param_functions.py:2283`), and to `Security` if it applies.
3. Add the field to `Dependant` (`models.py:32`).
4. Thread it through `get_dependant` (`utils.py:271` and `322-330`), `get_parameterless_sub_dependant` (`utils.py:132`) and the override rebuild (`utils.py:632-638`).
5. If it affects identity, update `_get_cache_key` (`models.py:82`).
6. Apply it in `solve_dependencies` (`utils.py:619-680`).
7. Add a `tests/test_dependency_<feature>.py`, keep coverage at 100%, and run `ruff`, `mypy fastapi` and `ty check`.

*Inferred, not seen:* recipe B is pieced together from how `scope` and `use_cache` are threaded through today; I didn't find a contributor guide that lays it out.

**Suggested next commands**
- `/atlas.flow "request through solve_dependencies to endpoint"`
- `/atlas.impact fastapi/dependencies/utils.py:solve_dependencies`