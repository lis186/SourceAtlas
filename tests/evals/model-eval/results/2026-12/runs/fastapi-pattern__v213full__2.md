🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 Dependency Injection │ ~40 files found (core: 4 source files, 32 docs_src tutorials, 30+ tests)

`find-patterns.sh` doesn't support "dependency injection", so I searched manually with Grep, Read and Bash.

## Overview
FastAPI does dependency injection through function signatures. A parameter marked `Depends(callable)` is a dependency. At route registration, `get_dependant` inspects the signatures and builds a tree of `Dependant` nodes. On each request, `solve_dependencies` walks that tree recursively and resolves each node's own parameters (path, query, header, cookie, body). It then calls the dependency and passes the result into the parent under the parameter name. Resolved values are cached per request, generator (`yield`) dependencies are managed with exit stacks, and tests can swap dependencies through `app.dependency_overrides`.

## Best Examples

### 1. `fastapi/dependencies/utils.py:271` — `get_dependant` (graph construction, runs once per route)
- It reads the callable's signature and runs `analyze_param` on each parameter (`utils.py:296`).
- When a parameter carries `Depends`, it recurses (`utils.py:322-331`):
  ```python
  sub_dependant = get_dependant(
      path=path, call=param_details.depends.dependency, name=param_name,
      own_oauth_scopes=sub_own_oauth_scopes, parent_oauth_scopes=current_scopes,
      use_cache=param_details.depends.use_cache, scope=param_details.depends.scope)
  dependant.dependencies.append(sub_dependant)
  ```
- Special types (`Request`, `Response`, `BackgroundTasks`, `SecurityScopes`) are injected by type annotation via `add_non_field_param_to_dependency` (`utils.py:333`, `:350`).
- Other parameters become path, query, header, cookie or body fields.
- It raises `DependencyScopeError` if a `scope="request"` yield dependency depends on a `scope="function"` one (`utils.py:304-317`).

### 2. `fastapi/dependencies/utils.py:586` — `solve_dependencies` (per-request resolution)
- For each sub-dependant it:
  1. Applies overrides: `dependency_overrides_provider.dependency_overrides.get(original_call, original_call)`, then rebuilds the dependant for the replacement (`utils.py:623-638`).
  2. Recurses to resolve the sub-dependency's own parameters (`utils.py:640`).
  3. Checks the cache (`utils.py:660`).
  4. Otherwise executes it by kind. A generator goes through `_solve_generator` and an exit stack. A coroutine is awaited. A plain function runs via `run_in_threadpool` (`utils.py:662-676`).
  5. Stores the result as `values[sub_dependant.name]` and in `dependency_cache` (`utils.py:677-680`).
- It collects validation errors instead of raising, so one request can report all of them (`utils.py:653-655`).
- `yield` dependencies use two exit stacks. `fastapi_inner_astack` is the default (request scope). `fastapi_function_astack` is used when `scope="function"` (`utils.py:601-608`, `:665-667`).

### 3. `fastapi/params.py:746` — the declaration
```python
@dataclass(frozen=True)
class Depends:
    dependency: Callable[..., Any] | None = None
    use_cache: bool = True
    scope: Literal["function", "request"] | None = None

@dataclass(frozen=True)
class Security(Depends):
    scopes: Sequence[str] | None = None
```
The user-facing factories are `Depends()` (`fastapi/param_functions.py:2283`) and `Security()` (`:2372`). The `Dependant` model and cache keys are in `fastapi/dependencies/models.py:32` (`Dependant`) and `:82` (`_get_cache_key`).

## Key Conventions
- Dependencies are plain callables: functions, async functions, classes, partials, or generators for setup and teardown (see `tests/test_dependency_class.py`, `test_dependency_partial.py`, `test_dependency_contextmanager.py`).
- Sync callables run in a threadpool and async ones are awaited. Callable kind is detected with cached helpers (`models.py:138-223`).
- The same callable is resolved once per request unless `use_cache=False`. The cache key comes from `_get_cache_key` (`models.py:82`).
- The `dependencies=[Depends(...)]` form on routes and routers runs a dependency for its side effects without taking its return value (`tests/test_dependency_overrides.py:19`).
- Overrides are keyed by the original callable: `app.dependency_overrides[original] = replacement`. `FastAPI` stores the dict (`applications.py:967`) and passes itself down as `dependency_overrides_provider` (`applications.py:987`, `routing.py:387`, `:485`).
- Tutorials in `docs_src/dependencies/` come in `_an` (`Annotated`) variants as well as the older default-value style.

## Testing Pattern
- Tests live in `tests/test_dependency_*.py`, about 25 files covering cache, overrides, yield scope, class dependencies, security overrides and websockets.
- The canonical override test is `docs_src/dependency_testing/tutorial001_py310.py:24`, which sets `app.dependency_overrides[common_parameters] = override_dependency`. It then uses `TestClient` and asserts on the JSON response.
- `tests/test_dependency_overrides.py:39-48` shows an override that has its own sub-dependency.

## Common Pitfalls to Avoid
1. A `scope="request"` yield dependency can't depend on a `scope="function"` one. This raises `DependencyScopeError` (`utils.py:314`).
2. Overrides must be keyed by the exact original callable. A different but equivalent function won't match (`utils.py:628-630`).
3. Dependencies are cached per request. Pass `use_cache=False` if each use needs a fresh value.
4. Overrides persist on the shared `app` object. Clear `app.dependency_overrides` after tests.
5. Don't depend on the `async_exit_stack` argument of `solve_dependencies`. It is unused and marked for removal (`utils.py:595-597`).

## Step-by-Step Implementation Guide
1. Write a callable whose parameters are plain query, header, or body params, or further `Depends`.
2. Use `yield` if it needs cleanup, such as a DB session.
3. Inject it with `param: Annotated[T, Depends(fn)]` (or `param = Depends(fn)`). Alternatively, use `dependencies=[Depends(fn)]` on the decorator or `APIRouter` when only the side effect matters.
4. For OAuth scopes, use `Security(fn, scopes=[...])` and take a `SecurityScopes` parameter.
5. Choose `scope="function"` or `"request"` for yield dependencies if teardown timing matters.
6. In tests, set `app.dependency_overrides[fn] = fake`, call through `TestClient`, then clear the overrides.

## Related Patterns
Security schemes (`fastapi/security/`), background tasks and `Request`/`Response` injection, and router-level `dependencies=`.

## Recommended Next
- `/sourceatlas:flow "solve_dependencies"` to trace request handling from `fastapi/routing.py:485`.
- `/sourceatlas:impact "fastapi/dependencies/utils.py"` before changing the resolver.

```yaml
verification_summary:
  checks_performed: [file paths, line numbers, snippets read directly from source, test and docs_src dirs listed]
  confidence_level: high
  notes:
    - "File counts are approximate (±2): 32 docs_src/dependencies entries, about 25 tests/test_dependency_* files"
    - "find-patterns.sh doesn't support this pattern, so I used manual search"
```

💾 Saved a condensed summary to `.sourceatlas/patterns/dependency-injection.md`. The file holds a short reference index of locations, not the full report above.