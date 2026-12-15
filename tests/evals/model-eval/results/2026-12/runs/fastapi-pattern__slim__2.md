🗺️ SourceAtlas: Pattern
───────────────────────────────
🧩 Dependency injection │ 4 key files found

`find-patterns.sh` didn't recognise "dependency injection", so I used Grep and Read on the `fastapi/dependencies/` package instead.

```yaml
overview: >
  DI is built into the framework. Users declare Depends(callable) in a parameter default
  or in Annotated[...]. At route registration, get_dependant() reads function signatures
  and builds a Dependant tree. At request time, solve_dependencies() walks the tree,
  resolves sub-dependencies first, caches results per request, and passes the values in
  as kwargs. Test overrides live in an app.dependency_overrides dict.

best_examples:
  - file: fastapi/dependencies/utils.py:271
    purpose: get_dependant builds the tree when the route is registered
  - file: fastapi/dependencies/utils.py:586
    purpose: solve_dependencies resolves the tree on each request
    key_points: [applies overrides, checks the cache, runs sync/async/generator deps]
  - file: docs_src/dependencies/tutorial001_an_py310.py
    purpose: canonical usage
    snippet: |
      async def common_parameters(q: str | None = None, skip: int = 0, limit: int = 100):
          return {"q": q, "skip": skip, "limit": limit}

      @app.get("/items/")
      async def read_items(commons: Annotated[dict, Depends(common_parameters)]):
          return commons

key_conventions:
  - Depends is a frozen dataclass (fastapi/params.py:746) with dependency, use_cache=True and scope. Security subclasses it. The public Depends() function is in fastapi/param_functions.py:2283.
  - Prefer the Annotated[T, Depends(fn)] form (the *_an_py310.py docs variants).
  - Dependencies can be sync (run in a threadpool), async, or (async) generators.
  - Generators are entered on an AsyncExitStack through _solve_generator (utils.py:566). They have request scope or function scope.
  - The per-request cache key is (call, oauth scopes) (dependencies/models.py:82). Opt out with use_cache=False.
  - A request-scoped generator can't depend on a function-scoped one. That raises DependencyScopeError (utils.py, inside get_dependant).
  - dependencies=[Depends(...)] on routes and routers runs a dependency without injecting its value (get_parameterless_sub_dependant, utils.py:132).
  - Request, WebSocket, Response, BackgroundTasks and SecurityScopes are injected by type, not through Depends (add_non_field_param_to_dependency, utils.py:350).
  - Overrides are set with app.dependency_overrides[original] = replacement (applications.py:967). The override can have its own sub-dependencies.

testing_pattern:
  location: tests/test_dependency_*.py (overrides, cache, contextmanager, class, partial, duplicates, yield scope)
  framework: pytest + TestClient
  approach: >
    Each test file defines a module-level app and hits endpoints with TestClient.
    Overrides are set with app.dependency_overrides[dep] = fake and reset with
    app.dependency_overrides = {} (tests/test_dependency_overrides.py:209-231).
    A docs example is in docs_src/dependency_testing/tutorial001_an_py310.py:30.

common_pitfalls:
  - Pass the callable, not its result. Write Depends(fn), not Depends(fn()).
  - Overrides are keyed by the exact original function object, so a different object won't match.
  - Clear dependency_overrides after each test, or state leaks between tests.
  - The same dependency used twice in one request runs once, unless use_cache=False.
  - Request-scoped generators can't depend on function-scoped ones.

implementation_guide:
  1. Write a typed function, class or generator. It can declare its own query, header or body params and sub-Depends.
  2. Inject it with `x: Annotated[T, Depends(fn)]`. For side-effect-only dependencies, use `dependencies=[Depends(fn)]` on the route, router or app.
  3. For resources that need cleanup, use `yield` and set the scope if needed.
  4. In tests, set app.dependency_overrides[fn] = fake and clear it afterwards.

related_patterns: [security / OAuth2 (fastapi/security), APIRouter, background tasks]
```

I used `test -f` on every claimed file, and none were missing. I checked the snippet and the line numbers by reading the code. I did not run a `grep` on each snippet or run the tests.

💾 Saved to `.sourceatlas/patterns/dependency-injection.md`

## Recommended Next

| # | Command | Purpose |
|---|---------|---------|
| 1 | `/sourceatlas:flow "fastapi/dependencies/utils.py"` | Trace the full request-time resolution flow through routing.py |
| 2 | `/sourceatlas:impact "fastapi/dependencies/utils.py"` | See what depends on the DI core before changing it |
| 3 | `/sourceatlas:pattern "security"` | Security schemes are built on `Depends` and `Security` |