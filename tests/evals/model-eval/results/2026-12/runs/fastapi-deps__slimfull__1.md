🗺️ SourceAtlas: Deps
───────────────────────────────
📦 pydantic │ usage inventory (no target version given, so no migration rules were applied)

**Version**
- The installed version is **2.13.4**, with pydantic-core 2.46.4 (`uv.lock:2901`).
- The manifest spec is `pydantic>=2.9.0` (`pyproject.toml:46`). The dev pin is `>=2.9.0,<3.0.0` (`pyproject.toml:154`).

**Usage (244 files)**
- 17 files in `fastapi/`, 111 in `tests/`, and 116 in `docs_src/`.
- The library has 48 import lines across 16 files.
- Most of the Pydantic-specific code is in `fastapi/_compat/v2.py`:
  - `TypeAdapter`: line 163
  - `GenerateJsonSchema` subclass: line 57
  - `create_model`: line 391
  - `ConfigDict`: line 118
- `pydantic_core` is used in 5 files, including `fastapi/encoders.py:27`.
- The Pydantic-v1 references (`pydantic.v1`) in `_compat/shared.py:192` and `:204`, `encoders.py:343`, `utils.py:68` and `exceptions.py:248` only reject v1 models.
- I found no v1-style APIs (`parse_obj`, `orm_mode`, `@validator`) in `fastapi/`.

**Fragile spots**
- `fastapi/_compat/v2.py:25-26` imports from `pydantic._internal`, which is private API. This is the first place to check on any Pydantic release.
- `fastapi/encoders.py:36` imports the deprecated `pydantic.color`, kept for backward compatibility.
- `pyproject.toml:230` sets pytest `filterwarnings = "error"`, so any new Pydantic deprecation warning fails the tests.
- `fastapi/_compat/v2.py:153` has a TODO to drop an `asdict()` workaround once the minimum version is 2.12.3 or later.

**Risk:** 🟡 medium for any future bump. The library usage is concentrated in one compat layer and test coverage is high, but the private imports are fragile.

I checked that the cited source files exist and that the counts come from fresh searches. I did not re-run the searches after writing the report. The report is saved to `.sourceatlas/deps/pydantic.md`.

✅ **Dependency analysis complete.** To get a migration checklist, rerun with a target, for example `/atlas.deps "pydantic 2.13 → 3"`.