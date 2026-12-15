This repo is FastAPI itself, so "add a new one" could mean two things. I'll cover both.

## How DI works here

There's no container or registry. A dependency is any callable, and the injection graph comes from function signatures when routes are registered.

**1. Declaring a dependency.** You write `Depends(callable)` or `Security(callable, scopes=[...])`. The public functions are in `fastapi/param_functions.py:2283`. They return small frozen dataclasses from `fastapi/params.py:746`:
```python
class Depends:
    dependency: Callable[..., Any] | None = None
    use_cache: bool = True
    scope: Literal["function", "request"] | None = None
```

**2. Building the graph at startup.** `get_dependant()` (`fastapi/dependencies/utils.py:271`) inspects each parameter with `analyze_param()` and puts it in one of these buckets:
- **`Depends`/`Security`**: calls itself recursively to build a sub-`Dependant` and appends it to `dependant.dependencies`.
- **Special framework types** (`Request`, `WebSocket`, `Response`, `BackgroundTasks`, `SecurityScopes`, …): `add_non_field_param_to_dependency()` (`utils.py:350`) records the parameter name on the `Dependant`.
- **Anything else**: becomes a path, query, header, cookie or body field.

The `Dependant` dataclass that holds all this is in `fastapi/dependencies/models.py:32`.

**3. Resolving per request.** `solve_dependencies()` (`utils.py:586`) walks the tree depth-first. For each sub-dependency it:
- applies `app.dependency_overrides` (and rebuilds the sub-dependant if overridden)
- checks the per-request cache, keyed on the callable plus its security scopes, when `use_cache=True`
- runs generators (`yield` dependencies) through an `AsyncExitStack`: the request-scoped stack by default, or the function-scoped one if `scope="function"`
- `await`s async callables and sends sync ones to a threadpool

After that it fills in the request params and the special types from step 2.

## Option A: adding a dependency to an app (the usual case)

You don't touch the framework. Write a function and annotate the parameter:

```python
from typing import Annotated
from fastapi import Depends

async def get_db():
    db = SessionLocal()
    try:
        yield db          # teardown runs after the response
    finally:
        db.close()

DB = Annotated[Session, Depends(get_db)]

@app.get("/items")
async def read_items(db: DB): ...
```

Dependencies can take their own `Depends` parameters, plus query, header, `Request` and so on. In tests, swap them with `app.dependency_overrides[get_db] = fake_db`. The docs for this are in `docs/en/docs/tutorial/dependencies/`.

## Option B: adding a new injectable type to FastAPI

To make something like `BackgroundTasks` injectable by type annotation alone, mirror the existing pattern:
1. Add a `<thing>_param_name: str | None = None` field to `Dependant` in `models.py`.
2. Add an `elif lenient_issubclass(type_annotation, YourType)` branch in `add_non_field_param_to_dependency()`.
3. Fill in the value near the end of `solve_dependencies()`, next to the `background_tasks` and `response` handling.
4. Add tests under `tests/`. The existing `test_dependency_*` files are good models.

If you tell me which one you mean and what the dependency should provide, I can write it.