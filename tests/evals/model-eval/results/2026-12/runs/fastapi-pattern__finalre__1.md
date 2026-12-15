🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 **dependency injection** (FastAPI `Depends` / `Security`)

No cache entry was found at `.sourceatlas/patterns/dependency-injection.md`, so this is a fresh analysis.

## Overview

You use dependency injection in FastAPI in two ways:

- **As a user of the framework.** You declare `Depends(callable)` on a parameter or in a `dependencies=[...]` list. FastAPI builds a dependency tree from the callable's signature and resolves it on every request.
- **As a contributor to FastAPI itself.** The DI engine is a small set of files, and a new DI feature touches all of them.

| Layer | Location |
|---|---|
| Public marker functions `Depends()` and `Security()`, which carry the docs | `fastapi/param_functions.py:2283`, `:2372` |
| Frozen dataclasses `params.Depends` (`dependency`, `use_cache`, `scope`) and `params.Security(Depends)` (adds `scopes`) | `fastapi/params.py:745-754` |
| `Dependant` tree node, plus cache-key helpers | `fastapi/dependencies/models.py:31-96` |
| Tree build at startup: `get_dependant`, `analyze_param`, `get_parameterless_sub_dependant` | `fastapi/dependencies/utils.py:271`, `:381`, `:132` |
| Per-request resolution: `solve_dependencies` | `fastapi/dependencies/utils.py:586` |
| Route wiring | `fastapi/routing.py:861-870` (`_build_dependant_with_parameterless_dependencies`), `:481` and `:783` (solve calls) |
| Test overrides via `app.dependency_overrides` | `fastapi/applications.py:967`, applied at `utils.py:623-638` |

**Flow**
1. At route creation, `get_dependant(path, call, scope="function")` inspects the endpoint's signature (`routing.py:861`).
2. `analyze_param` classifies each parameter as a `Depends`, a query/path/header/cookie/body field, or a special type (`Request`, `Response`, `BackgroundTasks`, `SecurityScopes`, and so on).
3. A `Depends` parameter recurses into `get_dependant`, which appends a sub-`Dependant` (`utils.py:322-331`).
4. Dependencies from `dependencies=[...]` (decorator, router, app) are inserted at the front of the tree (`routing.py:863-867`).
5. On each request, `solve_dependencies` walks the sub-dependants depth-first and then fills in its own params.
6. It calls each dependency in one of three ways:
   - an async generator or generator is entered as a context manager on an exit stack (`utils.py:662-672`);
   - a coroutine function is awaited (`utils.py:673-674`);
   - a plain function runs in the threadpool (`utils.py:675-676`).
7. Results land in `values[sub_dependant.name]` (`utils.py:677-678`) and in the per-request `dependency_cache` (`utils.py:679-680`).

## Best Examples

**1. Canonical simple dependency (the style to copy for new docs and tests).** `docs_src/dependencies/tutorial001_an_py310.py:8-17`:
```python
async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
    return {"q": q, "skip": skip, "limit": limit}

@app.get("/items/")
async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
    return commons
```

**2. Sub-dependencies.** `docs_src/dependencies/tutorial005_an_py310.py:8-21`. A dependency declares its own `Annotated[str, Depends(query_extractor)]` parameter and mixes it with a `Cookie()` field.

**3. Dependencies with `yield`.** `docs_src/dependencies/tutorial008_an_py310.py:6-25` shows chained `try/yield/finally` generators. Engine support is `_solve_generator` at `utils.py:566-574`. It uses `asynccontextmanager` for async generators and `contextmanager_in_threadpool` for sync ones.

**4. Testing with overrides.** `docs_src/dependency_testing/tutorial001_an_py310.py:19-24`:
```python
app.dependency_overrides[common_parameters] = override_dependency
```

**Which style to copy.** Use `Annotated[T, Depends(fn)]`. The `_an_py310` files are the current style. The unsuffixed `tutorial001_py310.py` files use `= Depends(fn)` as a default value, and `analyze_param` still supports that form (`utils.py:447-456`). It rejects using both forms on one parameter (`utils.py:448-451`). Dependency files outside tutorials, such as `tests/test_dependency_overrides.py:17`, also still use `= Depends(...)`.

## Key Conventions

- **Marker vs. dataclass.** The public `Depends()` function only forwards to `params.Depends(...)` (`param_functions.py:2369`). It carries `Annotated[..., Doc(...)]` docstrings for every argument. Mirror that for any new argument. `# noqa: N802` is needed because of the capitalised name.
- **Frozen dataclasses.** `params.Depends` is frozen, so `analyze_param` copies it before changing it (`utils.py:468-471`). That branch handles `Annotated[Cls, Depends()]`, where the class itself becomes the dependency.
- **Dependency identity.** The cache key is `(call, scopes_tuple, computed_scope)` (`models.py:82-96`). Scopes only count if the dependant or a descendant uses OAuth scopes (`_uses_scopes`, `models.py:99-120`).
- **Overrides are keyed by the original callable.** `dependency_overrides.get(original_call, original_call)` (`utils.py:628-630`). The override is rebuilt with `get_dependant`, so it can have its own sub-dependencies. The `dependency_overrides_provider` is threaded from `FastAPI` through routers into every `solve_dependencies` call (`routing.py:1217`, `:1340`, `:1463`).
- **Scopes.** `scope` is `"function"` or `"request"`. Routes start as `"function"` (`routing.py:861`). A generator dependency with request scope cannot depend on a function-scope one, and `get_dependant` raises `DependencyScopeError` (`utils.py:304-317`; class at `fastapi/exceptions.py:167`).
- **Special-type injection.** `Request`, `WebSocket`, `HTTPConnection`, `Response`, `BackgroundTasks` and `SecurityScopes` are detected by type in `add_non_field_param_to_dependency` (`utils.py:350-371`). Add new injected types there and in the tuple at `utils.py:476-485`.
- **Error handling.** Misuse is caught with `assert` and a message at build time (for example `utils.py:432-437`, `:448-455`). Request-time validation errors are collected into `errors` and not raised (`utils.py:653-655`, `:697`).
- **Auth.** Security schemes are dependencies, and `params.Security` adds `scopes`. These flow into `own_oauth_scopes` (`utils.py:137-138`, `:319-321`).

## Testing

- **Framework.** pytest with `fastapi.testclient.TestClient`, for example `tests/test_dependency_overrides.py:2-3`.
- **Engine and behaviour tests** are flat files under `tests/`:
  - `test_dependency_cache.py`, `test_dependency_class.py`, `test_dependency_contextmanager.py`
  - `test_dependency_overrides.py`, `test_dependency_paramless.py`, `test_dependency_partial.py`, `test_dependency_wrapped.py`
  - `test_dependency_after_yield_*.py`, `test_dependency_yield_scope*.py`
  - `test_dependency_security_overrides.py`, `test_security_scopes_sub_dependency.py`
  - `test_dependency_models.py` and `test_dependencies_utils.py` for the internals
  - `test_ws_dependencies.py` for WebSockets
  - Python-version-specific files: `test_dependency_pep695.py`, `test_stringified_annotation_dependency*.py`
- **Mocking.** There is no mock library in what I read. Dependencies are swapped with `app.dependency_overrides[orig] = replacement`, and the test resets it afterwards with `app.dependency_overrides = {}` (`tests/test_dependency_overrides.py:209-231`).
- **Docs-example tests.** These live in `tests/test_tutorial/test_dependencies/` (`test_tutorial001_tutorial001_02.py` through `test_tutorial012.py`) and `tests/test_tutorial/test_testing_dependencies/test_tutorial001.py`.
  - They import `docs_src` modules by parametrised name, with `pytest.param("tutorial001_an_py310", marks=needs_py310)` (`test_tutorial001.py:9-21`).
  - The `docs_src/dependency_testing` example contains its own `test_*` functions. The test file calls them (`test_tutorial001.py:24-32`).
- **No separate e2e suite.** Everything is TestClient-based.

## Pitfalls

- Don't use both `Depends` in `Annotated` and as a default value. Don't combine `Depends` with `Query()` or similar on the same parameter. Both are asserted at `utils.py:448-455`.
- `Annotated` field defaults must be set with `=`, not inside `Annotated` (`utils.py:432-440`).
- Path params can't be given defaults (`utils.py:439`).
- A request-scope generator dependency can't depend on a function-scope one (`utils.py:304-317`).
- Cache keys include the OAuth scopes, so the same callable under different `Security(scopes=...)` is not shared (`models.py:87-96`).
- `solve_dependencies` has an unused `async_exit_stack` parameter. A comment says it is kept because people monkey-patch the function (`utils.py:595-597`). Don't remove it casually.
- Some `docs_src/dependencies` examples are intentionally not runnable. They carry `F821` and `B904` lint ignores (`pyproject.toml:286-289`), and `tutorial013` and `tutorial014` are omitted from coverage (`pyproject.toml:249-250`).
- Several `docs_src` dependency files reference undefined names such as `DepA` and `generate_dep_a`. Their tests, if any, don't run them.
- I did not read `_is_gen_callable`, `_is_async_gen_callable` or `_is_coroutine_callable`. I assume they unwrap `partial` and wrapped callables, based on `models.py:18-28` and the `test_dependency_partial.py` and `test_dependency_wrapped.py` file names. This is inferred, not seen.
- I did not open the lint, CI or codegen configuration beyond `pyproject.toml`. There may be further checks, for example on docs includes.

## Step-by-Step Guide

**A. Add a dependency to an app, or a new tutorial example**
1. Write the callable. Use `async def` unless it must block. Sync functions run in the threadpool (`utils.py:675-676`). Use `yield` for resources that need cleanup.
2. Declare it as `x: Annotated[T, Depends(fn)]` on the endpoint or on another dependency.
3. For dependencies that return nothing, use `dependencies=[Depends(fn)]` on the decorator, router or app. Those go through `get_parameterless_sub_dependant` (`utils.py:132`).
4. For OAuth, use `Security(fn, scopes=[...])`.
5. If it is a tutorial example, add `docs_src/dependencies/tutorialNNN_an_py310.py` and a `tests/test_tutorial/test_dependencies/test_tutorialNNN.py` that parametrises the module name.
6. Reference the example from `docs/en/docs/tutorial/dependencies/*.md`. I did not check the exact include syntax.

**B. Add an engine feature, such as a new `Depends` option or a new injectable type**
1. Add the field to `params.Depends` (`params.py:746-749`).
2. Add it to the `Depends()` signature with a `Doc(...)`, and pass it through (`param_functions.py:2283-2369`). Do the same for `Security()` if relevant.
3. Add it to the `Dependant` dataclass (`models.py:31-51`). Change `_get_cache_key` if it affects identity.
4. Carry it through `get_dependant` (`utils.py:322-330`), `get_parameterless_sub_dependant` (`utils.py:139-144`) and the override rebuild (`utils.py:632-638`).
5. Honour it in `solve_dependencies` (`utils.py:586-731`).
6. Add a flat `tests/test_dependency_<feature>.py` using `TestClient`. Cover the override path and the cache path.

## Suggested next commands
- `/atlas.flow "request solving: solve_dependencies in routing.py:481"`
- `/atlas.impact fastapi/dependencies/utils.py`