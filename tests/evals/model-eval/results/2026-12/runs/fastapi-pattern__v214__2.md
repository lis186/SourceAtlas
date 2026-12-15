🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 dependency injection

This is the FastAPI framework repo. The pattern has two layers. The first is the framework machinery that implements DI. The second is the user-facing usage in `docs_src/` and `tests/`, which is what a new instance copies.

I read the files cited below. Line numbers marked `~` are approximate. I didn't run the tests, and I didn't open `scripts/playwright`.

## Overview

- **Marker.** `Depends(callable)` is a frozen dataclass, `params.Depends` (`fastapi/params.py:746`). It holds `dependency`, `use_cache=True` and `scope`. `params.Security` extends it with `scopes` (`params.py:753`). The public factories are `Depends()` at `fastapi/param_functions.py:2283` and `Security()` at `:2372`.
- **Registration time.** `get_dependant` (`fastapi/dependencies/utils.py:271`) inspects the signature and builds a `Dependant` tree (`fastapi/dependencies/models.py:30`).
  - `analyze_param` (`utils.py:381`) finds `Depends` in `Annotated[...]` or in a default value.
  - Each sub-dependency becomes a recursive `get_dependant` call, with OAuth scopes propagated.
- **Request time.** `solve_dependencies` (`utils.py:586`) walks `dependant.dependencies` and does the following:
  - applies `dependency_overrides` (~`:620-635`);
  - uses the per-request cache;
  - calls the dependency by kind:
    - generators go through `_solve_generator` (`:566`) on an `AsyncExitStack`;
    - coroutines are awaited;
    - sync callables go to `run_in_threadpool`;
  - then fills in path, query, header, cookie and body params, plus the special `Request`, `Response`, `BackgroundTasks` and `SecurityScopes` params.
- **Exit stacks.** The stacks are placed in the ASGI scope as `fastapi_inner_astack` and `fastapi_function_astack` (`fastapi/routing.py:120-180`). `solve_dependencies` asserts they exist (`utils.py:~596-604`).

## Best Examples

1. **`docs_src/dependencies/tutorial001_an_py310.py`** is the style new code should copy.

   ```python
   async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100): ...
   @app.get("/items/")
   async def read_items(commons: Annotated[dict, Depends(common_parameters)]): ...
   ```

2. **`docs_src/dependencies/tutorial008_an_py310.py`** shows chained yield dependencies: `dependency_a`, then `dependency_b(dep_a: Annotated[DepA, Depends(dependency_a)])`, then `dependency_c`. Each cleans up in `finally`.
3. **`fastapi/security/api_key.py:147-232`** is the class-based pattern. `APIKeyHeader` and `APIKeyCookie` are `SecurityBase` subclasses. An instance is the dependency, via `async def __call__(self, request)`. They raise 401 when `auto_error=True` and return `None` otherwise.
4. **`tests/test_dependency_yield_scope.py:1-40`** defines reusable `Annotated` aliases such as `Annotated[Session, Depends(dep_session, scope="function")]`.

**Older vs newer style.** The non-`Annotated` form `x: T = Depends(fn)` is still supported and still appears in older tests such as `tests/test_dependency_overrides.py`. New code should use `Annotated`. Every docs example has an `_an_` (Annotated) variant and a plain twin.

## Key Conventions

- **Accepted callables.** Functions, async functions, generators, async generators, classes, callable instances, methods and `partial` objects are all accepted. `tests/test_dependency_class.py:20-70` covers the callable-instance and method cases.
- **`Depends()` with no argument.** It takes the dependency from the type annotation (`utils.py:~470`, `copy(depends)`).
- **Annotated vs default.** Putting `Depends` in both `Annotated` and the default value raises an assertion (`utils.py:~430-445`). `Annotated` field defaults must use `=`.
- **Wiring levels.**

  | Level | Where |
  |---|---|
  | Path-operation parameter | the function signature |
  | Decorator | `dependencies=[Depends(...)]` |
  | `APIRouter` | `dependencies=` (`routing.py:2107-2120`) |
  | `include_router` | `dependencies=` |
  | App | `FastAPI(dependencies=[...])` (`fastapi/applications.py:331-348`) |

  - Parameterless dependencies are inserted by `_build_dependant_with_parameterless_dependencies` (`routing.py:855`), which calls `get_parameterless_sub_dependant` (`utils.py:132`).
  - Router chains concatenate as `[*parent, *own]` (`routing.py:1328, 1441`).
- **Yield scope.**
  - `scope="function"` closes the dependency before the response is sent. The default and `"request"` close it after.
  - A request-scoped yield dependency that depends on a function-scoped one raises `DependencyScopeError` (`fastapi/exceptions.py:167`, raised in `get_dependant`).
- **Caching.** `use_cache=True` shares one result per call within a request. `use_cache=False` re-runs it.
- **Security.**
  - `Security(dep, scopes=[...])` plus a `SecurityScopes` parameter accumulates OAuth2 scopes (`fastapi/security/oauth2.py:653`).
  - Scheme classes subclass `SecurityBase` (`fastapi/security/base.py`).
  - They are exported from `fastapi/security/__init__.py`.
- **Docstrings.** Public API docstrings use `Annotated[..., Doc("...")]` from `annotated_doc`, as in `param_functions.py` and `security/*.py`.
- **Overrides.** `app.dependency_overrides[original] = replacement`. The override is re-analysed with `get_dependant`, so it can have its own sub-dependencies.

## Testing

- **Framework.** pytest with `TestClient`. Config is at `pyproject.toml:222-232`: `filterwarnings=error`, a 20s timeout, and `--ignore=docs_src`.
- **Core tests** are flat files in `tests/`:
  - `test_dependency_{class,cache,overrides,contextmanager,yield_scope,partial,wrapped,paramless,duplicates,…}.py`;
  - `test_security_*.py`, one per scheme, with `_optional` and `_description` variants;
  - `test_ws_dependencies.py`.
- **Tutorial tests** live in `tests/test_tutorial/test_dependencies/` (14 files), `test_testing_dependencies/` and `test_security/`.
  - They import the `docs_src` modules with `importlib`, parametrised over the plain and `_an_` variants (`test_tutorial008.py:11-30`).
  - Python-version gating uses `needs_py310` from `tests/utils`.
- **Mocking** is done with `app.dependency_overrides[dep] = fake` (`tests/test_dependency_overrides.py:50+`, `docs_src/dependency_testing/tutorial001_an_py310.py`). Tests reset it by setting `app.dependency_overrides = None` (`test_testing_dependencies/test_tutorial001.py:74`).
- **OpenAPI.** Security and OpenAPI output is asserted with inline-snapshot `snapshot({...})` (`tests/test_security_api_key_header.py:~45`).
- **E2E.** I found no separate integration suite for DI. `scripts/playwright` exists but I didn't inspect it.

## Pitfalls

- **Coverage gate.** CI runs `coverage report --fail-under=100` (`.github/workflows/test.yml:311`). Coverage includes `docs_src`, so every new docs example needs a test. Otherwise it has to go in the coverage `omit` list in `pyproject.toml`.
- **Lint and type checks.**
  - ruff ignores `B008`, so `Depends()` in defaults is allowed.
  - Examples with deliberately undefined names need a per-file `F821` ignore in `pyproject.toml` (see the `tutorial008*` entries).
  - Pre-commit also runs ruff format, `mypy fastapi`, `ty check` and `typos` (`.pre-commit-config.yaml`).
- **Don't call the dependency yourself.** Pass the callable (`param_functions.py` docstring).
- **Yield with `except`.** A yield dependency that catches exceptions must re-raise them (see the docs link at `routing.py:154`).
- **Python version quirk.** `_an_` variants with forward references fail on Python below 3.14. `test_tutorial008.py:17-23` marks them xfail.
- **Scope rule.** A request-scoped yield dependency can't use function-scoped sub-dependencies (see Key Conventions above).

## Step-by-Step Guide

1. Write the dependency as an async function, or a generator if it holds a resource.
2. Inject it with `Annotated[Type, Depends(dep)]`. Make a type alias if it's reused. Add `scope="function"` if cleanup must happen before the response is sent.
3. For cross-cutting dependencies, use `dependencies=[Depends(dep)]` on the decorator, `APIRouter`, `include_router` or `FastAPI(...)`.
4. For a new auth scheme:
   - subclass `SecurityBase` with a `model`, a `scheme_name` and `async __call__(self, request)`;
   - raise `HTTPException` when `auto_error` is true, and return `None` otherwise;
   - export it from `fastapi/security/__init__.py`;
   - use `Security(..., scopes=[...])` for scopes.
5. For framework changes, touch `params.py`, `param_functions.py` (with a `Doc` docstring), `dependencies/utils.py`, `dependencies/models.py` and then the `routing.py` wiring.
6. Add tests:
   - a `tests/test_dependency_<name>.py` file using `TestClient` and overrides;
   - for a docs example, `docs_src/dependencies/tutorialNNN_an_py310.py` plus the plain twin, and `tests/test_tutorial/test_dependencies/test_tutorialNNN.py`;
   - docs in `docs/en/docs/tutorial/dependencies/`.
7. Run `scripts/lint.sh` and `scripts/test.sh`, and keep coverage at 100%.

**Next:**
- `/sourceatlas:flow "solve_dependencies request lifecycle"`
- `/sourceatlas:impact fastapi/dependencies/utils.py`

💾 Saved to .sourceatlas/patterns/dependency-injection.md