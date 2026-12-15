🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 dependency injection

This repo is the FastAPI framework itself. "Dependency injection" here covers two things: (A) the DI engine in `fastapi/dependencies/`, and (B) how users write and inject dependencies with `Depends`. Most new code is (B).

## Overview
- **Public API:** `Depends()` is at `fastapi/param_functions.py:2283` and `Security()` at `:2372`. They build frozen dataclasses `params.Depends(dependency, use_cache=True, scope=None)` and `params.Security(Depends)` (adds `scopes`) at `fastapi/params.py:746-754`.
- **Graph build (once per route):**
  - `get_dependant()` (`fastapi/dependencies/utils.py:271`) walks the callable's signature.
  - `analyze_param()` (`:381`) classifies each parameter as Depends, Query, Path, Header, Cookie, Body, or a special type (Request, Response, BackgroundTasks, SecurityScopes).
  - Each `Depends` recurses into a child `Dependant` (`:322-331`).
  - `Dependant` is a slotted dataclass at `fastapi/dependencies/models.py:30-50`.
- **Solve (per request):** `solve_dependencies()` (`utils.py:586`) resolves sub-dependants depth-first, applies overrides, checks the cache and runs the callable.
  - Generators go through an exit stack (`:566-574`).
  - Coroutines are awaited.
  - Sync callables run via `run_in_threadpool` (`:655-677`).
  - It is called from `fastapi/routing.py:481` (HTTP) and `:783` (WebSocket).
- **Route-level `dependencies=[...]`** (on app, router or decorator) are "parameterless" deps. They are prepended to the endpoint's dependant by `_build_dependant_with_parameterless_dependencies` (`routing.py:855-869`), which uses `get_parameterless_sub_dependant` (`utils.py:132`).

## Best Examples
1. **Annotated + Depends (current style, copy this):** `docs_src/security/tutorial002_an_py310.py:9,25`
   ```python
   oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")
   async def get_current_user(token: Annotated[str, Depends(oauth2_scheme)]): ...
   ```
   Chained yield dependencies: `docs_src/dependencies/tutorial008_an_py310.py`, where `dependency_b(dep_a: Annotated[DepA, Depends(dependency_a)])` and so on.
2. **Class as dependency:** `docs_src/dependencies/tutorial004_an_py310.py:11-22` uses `commons: Annotated[CommonQueryParams, Depends()]`. An empty `Depends()` takes the callable from the annotation (`utils.py:467`).
3. **Global and decorator deps:**
   - `docs_src/dependencies/tutorial012_an_py310.py:17`: `FastAPI(dependencies=[Depends(verify_token), Depends(verify_key)])`.
   - `docs_src/dependencies/tutorial013_an_py310.py:36`: `@app.get("/generate", dependencies=[Depends(get_user)])`.
4. **Reusable alias (used in tests):** `tests/test_dependency_yield_scope.py:26-28`: `SessionFuncDep = Annotated[Session, Depends(dep_session, scope="function")]`.

**Older style, don't copy:** the default-value form `commons: dict = Depends(common_parameters)`. It is still supported (`tests/test_dependency_overrides.py:14-28` and the non-`_an` docs_src variants). Putting `Depends` in both `Annotated` and the default value is an assertion error (`utils.py:449`).

## Key Conventions
- **Style:** use `Annotated[T, Depends(fn)]` with Python 3.10+ syntax (`X | None`). Each docs_src example comes as a pair: `tutorialNNN_py310.py` (default-value style) and `tutorialNNN_an_py310.py` (Annotated).
- **What counts as a dependency:** any callable. That includes functions, async functions, classes, `functools.partial`, wrapped callables, and instances with `__call__` (for example `fastapi/security/api_key.py:142`). Tests: `test_dependency_class.py`, `test_dependency_partial.py`, `test_dependency_wrapped.py`.
- **`yield` dependencies:** wrap the `yield` in `try/finally`.
  - `scope=None` or `"request"` closes after the response is sent. `"function"` closes after the endpoint returns.
  - A request-scoped generator can't depend on a function-scoped one. That raises `DependencyScopeError` (`utils.py:304-318`, `fastapi/exceptions.py:167`).
  - Endpoints are built with `scope="function"` (`routing.py:861`).
- **Caching:** per request. The key is `(call, sorted oauth scopes if the dep uses scopes, scope)` (`models.py:82`). Opt out with `Depends(fn, use_cache=False)`.
- **Errors and auth:** raise `HTTPException` inside the dependency (`docs_src/dependencies/tutorial012_an_py310.py:7-9`).
  - Security schemes subclass `SecurityBase` and are detected by `_is_security_scheme` (`models.py:123`).
  - Use `Security(dep, scopes=[...])` and a `SecurityScopes` parameter for scoped auth.
- **Special injectables** (no `Depends` needed): Request, WebSocket, HTTPConnection, Response, BackgroundTasks, SecurityScopes. See `add_non_field_param_to_dependency` (`utils.py:350`) and `tests/test_http_connection_injection.py`.
- **Overrides:** `app.dependency_overrides[original] = replacement`. The dict is declared at `applications.py:967` and passed as `dependency_overrides_provider=self` at `:987`. It is applied in `solve_dependencies` (`utils.py:622-640`), keyed by the original callable object. The override's own sub-dependencies are re-resolved.

## Testing
- **Location:** all tests are in `tests/`, none next to the `fastapi/` sources.
  - Engine tests: flat `tests/test_dependency_*.py` (cache, class, contextmanager, overrides, partial, wrapped, paramless, duplicates, yield scope/exceptions/websockets/streaming, security_overrides, pep695, contextvars), plus `test_depends_hashable.py` and `test_dependencies_utils.py`.
  - Docs-example tests: `tests/test_tutorial/test_dependencies/test_tutorialNNN.py` and `tests/test_tutorial/test_testing_dependencies/test_tutorial001.py`.
- **Framework:** pytest with `TestClient` and `inline_snapshot`. Docs-example tests parametrize over both variants with `importlib.import_module(f"docs_src.dependencies.{request.param}")` (`test_tutorial012.py:7-17`).
- **Mocking:** set `app.dependency_overrides[dep] = fake` (`tests/test_dependency_overrides.py:209-213`; docs example `docs_src/dependency_testing/tutorial001_an_py310.py:30`), then reset with `app.dependency_overrides = {}`. No mocking library is needed.
- **Config:** `pyproject.toml:222-233` sets `--strict-config`, `--strict-markers`, `filterwarnings=error`, a 20s timeout and `--ignore=docs_src`. Coverage includes `docs_src`, `tests` and `fastapi` (`:235-241`), so docs_src code must be exercised by a test.
- **Integration/e2e:** I didn't look for a separate e2e suite beyond `TestClient`-based tests.

## Pitfalls
- **Lint:** `scripts/lint.sh:6-9` runs `mypy fastapi`, `ty check`, `ruff check` and `ruff format --check`. Ruff rules are E, W, F, I, B, C4 and UP (`pyproject.toml:265-274`). `B008` is ignored, so `= Depends(...)` defaults are fine. A new docs_src file with an intentional violation needs a `per-file-ignores` entry (see `pyproject.toml:281-289`).
- **Ambiguous params:** you can't mix `Depends` with Query, Body etc. on one parameter. These are asserts in `analyze_param`; I didn't open `tests/test_ambiguous_params.py`, so I'm inferring it covers them.
- **Overrides:** they match the exact callable object. Use stable module-level functions, not lambdas or fresh partials. Reset overrides after each test, because the `app` is module-level.
- **After-`yield` exceptions:** see `tests/test_dependency_after_yield_raise.py` and `test_dependency_yield_except_httpexception.py`. `routing.py:154` links to the docs on this.
- **Exit stacks:** the `async_exit_stack` parameter of `solve_dependencies` is vestigial (`utils.py:597`, TODO). The real stacks come from `request.scope["fastapi_inner_astack"]` and `["fastapi_function_astack"]` (`routing.py:141-143`).
- **Sync dependencies** run in a threadpool, so prefer `async def` when there is no blocking IO.
- **Not read (inferred):** the docs prose under `docs/en/docs/tutorial/dependencies/`. Translations are inferred to come from `scripts/translate.py`, so don't hand-edit non-English docs.

## Step-by-Step Guide
**A. Add a dependency (user-style code):**
1. Write a module-level `def`, `async def` or class. Take its own params via `Annotated[..., Query()/Header()/Depends(...)]`. Raise `HTTPException` on failure, and use `yield` with `try/finally` for resources.
2. Inject it with `name: Annotated[T, Depends(fn)]`, or define `TDep = Annotated[T, Depends(fn)]` and reuse it. For side effects only, use `dependencies=[Depends(fn)]` on the decorator, `APIRouter(...)` or `FastAPI(...)`.
3. Use `scope="function"` only if cleanup must happen before the response is sent. Use `use_cache=False` if it must run every time.

**B. Add a docs example:**
1. Create both `docs_src/<topic>/tutorialNNN_py310.py` and `tutorialNNN_an_py310.py`.
2. Add `tests/test_tutorial/test_<topic>/test_tutorialNNN.py`, parametrized on both modules (copy `test_tutorial012.py`).
3. Reference it from `docs/en/docs/tutorial/...md`, and add ruff ignores if needed.

**C. Add a test:** create `tests/test_dependency_<what>.py` with a module-level `app` and `TestClient`. Override via `app.dependency_overrides` and clean up afterwards.

**D. Change the engine:**
1. Edit `get_dependant`, `analyze_param` and `solve_dependencies` in `fastapi/dependencies/utils.py`, and `Dependant` in `models.py`.
2. For a new `Depends` option, also edit `params.py:746` and `param_functions.py:2283` (with `Doc(...)` annotations).
3. Propagate it through `get_dependant` (`:271`), `get_parameterless_sub_dependant` (`:132`) and the override rebuild in `solve_dependencies` (`:632`). That rebuild currently does not pass `use_cache`.
4. Run `scripts/lint.sh` and `scripts/test.sh`.

**Suggested next:**
- `/sourceatlas:flow "request to endpoint dependency resolution (solve_dependencies)"`
- `/sourceatlas:impact fastapi/dependencies/utils.py`

💾 Saved to .sourceatlas/patterns/dependency-injection.md