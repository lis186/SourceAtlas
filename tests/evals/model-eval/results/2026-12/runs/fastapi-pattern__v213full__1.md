🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 Dependency Injection │ 6 core files found (about 20 test files and 35 doc examples)

`find-patterns.sh` doesn't support "dependency injection", so I used Grep and Read directly. I haven't run the verification-guide checks. I did read the cited line ranges in this session.

## Overview
FastAPI's DI is built into the framework. You declare a dependency with `Depends(callable)`, usually inside `Annotated[...]`. At route registration, FastAPI inspects the signatures and builds a `Dependant` tree. On each request, `solve_dependencies` walks that tree depth-first. It calls each dependency (async, threadpool, or generator), caches the results, and passes the values into the endpoint.

## Best Examples

### 1. `fastapi/dependencies/models.py:32` — the `Dependant` tree node
A `@dataclass(slots=True)` holds `call`, `name`, `dependencies: list["Dependant"]`, the param lists (path, query, header, cookie, body), the special-param names (`request_param_name`, `background_tasks_param_name`, and so on), `use_cache`, `scope` ("function" or "request") and the OAuth scopes. The cache key is `(call, sorted scopes, computed scope)` (`models.py:82-97`).

### 2. `fastapi/dependencies/utils.py:271` — `get_dependant` (build time)
- It reads each parameter with `analyze_param` (`utils.py:381`). If the parameter is a `params.Depends`, it recurses with `get_dependant(call=depends.dependency, name=param_name, …)` and appends the result to `dependant.dependencies`.
- `Security(...)` is a `Depends` subclass. Its `scopes` flow down as `parent_oauth_scopes`.
- A generator dependency with `request` scope can't depend on a `function`-scoped one. This raises `DependencyScopeError` (`utils.py:~300`).
- `get_parameterless_sub_dependant` (`utils.py:132`) handles `dependencies=[Depends(...)]`, where there is no parameter to inject into. It is used in `routing.py:861-865`.

### 3. `fastapi/dependencies/utils.py:586` — `solve_dependencies` (request time)
For each sub-dependant it does the following:
1. **Override.** If `dependency_overrides_provider.dependency_overrides` is non-empty, it swaps in the replacement callable and rebuilds the dependant with `get_dependant` (`utils.py:622-640`).
2. **Recurse.** It solves the sub-dependant's own dependencies first.
3. **Run it.** Order of precedence:
   - **Cache hit:** reuse the cached value, if `use_cache` is set and the key is in `dependency_cache`.
   - **Generator or async generator:** enter it on `request_astack` or `function_astack`, depending on scope (`_solve_generator`, `utils.py:566`).
   - **Coroutine:** `await call(**values)`.
   - **Sync function:** `run_in_threadpool(call, **values)`.
4. **Store.** It puts the result in `values[name]` and in the cache.

Validation errors accumulate in `errors` instead of raising immediately. It then resolves path, query, header, cookie and body params the same way.

### Entry points
- `fastapi/param_functions.py:2283` — public `Depends()` returns `params.Depends(dependency, use_cache, scope)`. `Security()` (`:2372`) adds `scopes`.
- `fastapi/routing.py:481` and `:783` — `solve_dependencies` is called from the HTTP and WebSocket handlers.
- `fastapi/applications.py:967` — `self.dependency_overrides: dict[Callable, Callable]`. The app passes itself as `dependency_overrides_provider` (`applications.py:987`) and it's threaded through `routing.py`.

## Key Conventions
- A dependency is any callable: function, class (`__init__` signature), generator, or `functools.partial`. Tests cover these in `test_dependency_class.py`, `test_dependency_partial.py` and `test_dependency_wrapped.py`.
- Prefer `Annotated[T, Depends(fn)]`. The `*_an_py310.py` files in `docs_src/dependencies/` are the Annotated form.
- Dependencies can declare `Request`, `Response`, `BackgroundTasks` and `SecurityScopes` as parameters. These are special-cased in `add_non_field_param_to_dependency` (`utils.py:350`).
- Caching is per request and on by default. Use `Depends(fn, use_cache=False)` to opt out.
- `yield` dependencies handle setup and teardown. Use `scope="function"` to close them before the response is sent, and `"request"` (the default) to keep them open until it finishes.
- Pass `dependencies=[Depends(...)]` on decorators or routers when you don't need the return value.

## Testing Pattern
- Tests live flat in `tests/` as `test_dependency_*.py` (about 20 files) plus `test_depends_hashable.py`.
- Overrides are the main test seam. `tests/test_dependency_overrides.py:209` sets `app.dependency_overrides[common_parameters] = overrider_dependency_simple`. Line 213 resets it with `app.dependency_overrides = {}`.
- Related files: `test_dependency_contextmanager.py`, `test_dependency_yield_scope.py`, `test_dependency_security_overrides.py` and `test_dependency_cache.py`.

## Common Pitfalls to Avoid
1. **Calling the dependency yourself.** Write `Depends(fn)`, not `Depends(fn())`. The docstring says "Don't call it directly" (`param_functions.py`).
2. **Request-scope generator depending on a function-scope one.** This raises `DependencyScopeError`.
3. **Leaving overrides set between tests.** `dependency_overrides` is app-global, so reset it after each test.
4. **Sync dependencies in a threadpool.** Blocking work is fine, but thread-affine state such as contextvars needs care (see `test_dependency_contextvars.py`).
5. **Overrides rebuild the dependant.** Only the overridden callable's signature is used. Scope metadata (`use_cache`, OAuth scopes) is not carried over: the rebuilt `get_dependant` call at `utils.py:632-638` passes only `scope`.
6. **Monkey-patching `solve_dependencies`.** It keeps an unused `async_exit_stack` parameter only for people who do this. It isn't supported.

## Step-by-Step Implementation Guide
1. Write a callable with typed params. Use `async def` for non-blocking work. Use `yield` for resources that need cleanup.
2. Inject it with `x: Annotated[T, Depends(my_dep)]`. If you only need its side effects, put it in `dependencies=[Depends(my_dep)]` on the route or router.
3. Share a type alias, e.g. `CurrentUser = Annotated[User, Depends(get_current_user)]`.
4. For auth, use `Security(dep, scopes=[...])` and declare `SecurityScopes` in the dependency. The classes are in `fastapi/security/`.
5. Test with `app.dependency_overrides[my_dep] = fake`, then clear it in teardown.
6. Add a `tests/test_dependency_<topic>.py` file and a `docs_src/dependencies/` example if it's user-facing.

## Related Patterns
- Security schemes (`fastapi/security/oauth2.py`, `api_key.py`, `http.py`) are `Depends` callables.
- Background tasks (`fastapi/background.py`), injected through the `BackgroundTasks` param.

## Recommended Next
- `/atlas.flow "solve_dependencies"` to trace a request through the resolver.
- `/atlas.impact "fastapi/dependencies/utils.py"`. It is the central, high-fan-in file.
- `/atlas.pattern "authentication"` for the Security layer.

```yaml
verification_summary:
  checks_performed: [paths exist, line ranges read in-session for models.py, utils.py, param_functions.py, applications.py, test_dependency_overrides.py]
  confidence_level: medium
  notes:
    - "Line numbers marked ~ are approximate (DependencyScopeError site)."
    - "The ~20 test files and 35 doc examples are rough counts: I took 35 from a combined `ls | wc -l` of two paths and didn't check it, and I didn't count the test files."
    - "The script didn't support this pattern, so file discovery was manual."
```

💾 Saved a short summary to `.sourceatlas/patterns/dependency-injection.md`. It has the file map only, not this full report.