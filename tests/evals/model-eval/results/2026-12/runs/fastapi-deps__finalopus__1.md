🗺️ SourceAtlas: Deps
───────────────────────────────
📦 pydantic │ inventory │ 48 import lines in 16 library modules (plus 114 in 106 test files and 116 in 115 docs_src files)

FastAPI supports Pydantic v2 only, from 2.9.0 upward. Almost all the deep coupling sits in one place, the `fastapi/_compat/` layer. It does reach into Pydantic's private internals in two spots, and it carries several version shims that could be deleted if the minimum version went up. I didn't use `--save`, so nothing was written to `.sourceatlas/deps/`.

## Current State

| Where | Constraint | Kind |
|---|---|---|
| `pyproject.toml:46` | `pydantic>=2.9.0` (no upper bound) | **runtime** |
| `pyproject.toml:32-33` | `Framework :: Pydantic :: 2` | classifier |
| `pyproject.toml:74 / 92 / 114` | `pydantic-settings >=2.0.0`, `pydantic-extra-types >=2.0.0` | optional extras `standard`, `standard-no-fastapi-cloud-cli`, `all` |
| `pyproject.toml:154-155` | `pydantic >=2.9.0,<3.0.0`, `pydantic-settings >=2.1.0,<3.0.0` | dev group `github-actions` (scripts only) |
| `pyproject.toml:185` | `pydantic-ai >=0.4.10` | dev group `translations` |
| `pyproject.toml:203` | `plugins = ["pydantic.mypy"]` | type checking |
| `uv.lock:2902` | pydantic **2.13.4**, pydantic-core 2.46.4, pydantic-settings 2.15.0, pydantic-extra-types 2.11.0, pydantic-ai 2.34.0 | lock |
| `.github/workflows/test.yml:127-129` | installs `pydantic==2.9.0` when `uv-resolution == 'lowest-direct'` | CI tests the minimum version |

So CI tests both ends: the locked 2.13.4 and the 2.9.0 minimum. Pydantic v1 is not supported; using `pydantic.v1` models raises an error.

## Usage Inventory

**The modules that depend on Pydantic most heavily**
1. **`fastapi/_compat/v2.py`** is the adapter for all validation, serialization and JSON Schema work:
   - `ModelField` (`:114`) wraps a `TypeAdapter` built from `Annotated[annotation, *metadata, Field(**attrs)]` (`:163`). It calls `validate_python(from_attributes=True)`, `dump_python` and `dump_json`.
   - `get_definitions` (`:285`) builds the OpenAPI schemas through `GenerateJsonSchema.generate_definitions` (`:336`).
   - `create_body_model` uses `create_model` (`:391`). `get_missing_field_error` uses `ValidationError.from_exception_data` (`:380`).
2. **`fastapi/params.py`** subclasses `FieldInfo`, which Pydantic marks `@final`. That needs `ty: ignore[subclass-of-final-class]` at `:26` and `:469`. The class tree is `Param` → `Path`/`Query`/`Header`/`Cookie`, and `Body` → `Form` → `File`, all ending in `super().__init__(**use_kwargs)` (`:131`).
3. **`fastapi/dependencies/utils.py`** detects parameters with `isinstance(..., FieldInfo)` (`:405`, `:426`, `:458`). It also checks `field_info.is_required()`, `type(item) is Json` in `metadata` (`:746`), and whether a body is a `BaseModel` subclass.
4. **`fastapi/encoders.py`** has type-based encoders for `BaseModel`, `AnyUrl`, `NameEmail`, `SecretStr`/`SecretBytes`, `PydanticUndefinedType`, `Url`, the deprecated `pydantic.color.Color` and `pydantic_extra_types` `Color`. It calls `.model_dump`.
5. **`fastapi/openapi/models.py`** holds about 28 `BaseModel` subclasses for the OpenAPI document. They use `model_config = {"extra": "allow"}` (`:58`), `__pydantic_config__` on a TypedDict (`:218`) and `model_rebuild()` three times.

**Hooks and protocols implemented**
- `UploadFile.__get_pydantic_core_schema__` and `__get_pydantic_json_schema__`: `fastapi/datastructures.py:139-151`.
- The fallback `EmailStr` used when email-validator isn't installed: `fastapi/openapi/models.py:23-54`. It defines both the v2 hooks and the v1 `__get_validators__` (`:25`); the v1 hook does nothing under v2.
- `shared.field_annotation_is_complex` treats any type with `__pydantic_core_schema__` or `__get_pydantic_core_schema__` as complex (`fastapi/_compat/shared.py:103-104`).

**Subclasses of Pydantic types:** 8 `FieldInfo` subclasses; about 31 `BaseModel` subclasses (openapi models, `HTTPBasicCredentials` and `HTTPAuthorizationCredentials` at `security/http.py:16,29`, `ServerSentEvent` at `sse.py:52`); 1 `GenerateJsonSchema` subclass (`_compat/v2.py:57`).

**Other APIs used:** `AfterValidator`, `model_validator(mode="after")` and `Field(ge=0)` in `sse.py`; `create_model("Request"/"WebSocket")` in `exceptions.py:157-158`; `AliasChoices`/`AliasPath` in `params.py` and `param_functions.py`; `model_dump_json` duck-typed for SSE data at `routing.py:533`.

**Re-exported to FastAPI users:** `fastapi.types.IncEx`, re-exported from the private `pydantic.main` module (`types.py:7`). `Query()`, `Body()` and the other param functions return `FieldInfo` subclasses. The `fastapi.openapi.models` classes are public Pydantic models.

**Private or internal APIs reached into** ⚠️
- `pydantic._internal._typing_extra`: tries `try_eval_type` first and falls back to `eval_type_lenient` for versions before 2.10 (`_compat/v2.py:25,49-54`).
- `pydantic._internal._schema_generation_shared.GetJsonSchemaHandler` (`_compat/v2.py:26`).
- `GenerateJsonSchema.bytes_schema` override reads `self._config.ser_json_bytes` / `val_json_bytes` (`_compat/v2.py:60-70`). It's a workaround until pydantic/pydantic#12841 lands.
- `_Attrs` / `asdict` (`_compat/v2.py:74-110`) copies the internal attribute list of `FieldInfo`. If a Pydantic release adds a `FieldInfo` attribute, it is silently dropped when the field is rebuilt.
- `lenient_issubclass` and `WithArgsTypes` are copied from Pydantic's `_internal` code (`_compat/shared.py:24-55`).

**Version-conditional code and compatibility shims**

| Shim | Location | Removable once the minimum is |
|---|---|---|
| `eval_type_lenient` fallback | `_compat/v2.py:49-54` | ≥ 2.10 |
| `UnsupportedFieldAttributeWarning` gate | `_compat/v2.py:147` | (gate stays; the import becomes unconditional at ≥ 2.12) |
| `_Attrs` / `asdict` instead of `FieldInfo.asdict()` | `_compat/v2.py:73-110,153-155` | ≥ 2.12.3 |
| `pydantic.color.Color` (deprecated since 2.0b3) | `encoders.py:35-36` | (whenever Pydantic removes it) |
| v1 detection → `PydanticV1NotSupportedError` | `_compat/shared.py:186-222`, `utils.py:66`, `encoders.py:341`, `exceptions.py:246` | (whenever Pydantic removes `pydantic.v1`) |
| Test gate | `tests/test_tutorial/test_query_params_str_validations/test_tutorial010.py:81` (`>= (2,10)`) | ≥ 2.10 |

**Tests and docs:** the most-used symbols are `BaseModel` (202), `Field` (35), `HttpUrl` (7), `pydantic_settings.BaseSettings` (7) and `ConfigDict` (6). Six files exercise `pydantic.v1`: `tests/test_pydantic_v1_error.py`, `tests/test_jsonable_encoder.py` and 4 under `docs_src/pydantic_v1_in_v2/`, which are excluded from linting at `pyproject.toml:251-255`.

## Risks
- **High: private Pydantic internals.** `_internal._typing_extra`, `_internal._schema_generation_shared`, `GenerateJsonSchema._config` and the hand-copied `FieldInfo` attribute list are not covered by Pydantic's semver promise, and there is no upper bound (`pydantic>=2.9.0`). A Pydantic 2.x minor release could break FastAPI at import time, or silently change the schemas it generates. The CI job at the locked version is the only early warning.
- **High: subclassing the `@final` `FieldInfo`.** It's the foundation of `params.py`, it's suppressed in type checkers, and Pydantic could start enforcing it.
- **Medium: the `TypeAdapter` rebuild in `ModelField.__post_init__`.** It works by rebuilding `Field(**attrs)` from the copied attributes, so it depends on how `FieldInfo` merges metadata.
- **Low: the v1 detection and `pydantic.color` code.** Both are already guarded by `try/except ImportError`.
- **Mechanical:** there are about 31 `BaseModel` subclasses using only public, stable APIs.

## Migration Checklist (hardening, no version change requested)
- [ ] Decide whether to add an upper bound (`<3`) to the runtime dependency at `pyproject.toml:46`, given the private API use.
- [ ] Raising the minimum to **≥ 2.12.3** would allow deleting `_Attrs`/`asdict` in favour of `FieldInfo.asdict()`, the `eval_type_lenient` fallback and both `PYDANTIC_VERSION_MINOR_TUPLE` gates, and updating the CI pin at `test.yml:129`.
- [ ] Track pydantic/pydantic#12841 so the `bytes_schema` override can be removed.
- [ ] Remove the dead v1 hook `__get_validators__` from the fallback `EmailStr` (`openapi/models.py:25`).
- [ ] Consider replacing the `_internal._schema_generation_shared` import with the public `pydantic.GetJsonSchemaHandler`, which `datastructures.py` already uses.

## Sources
This comes from the code only: `pyproject.toml`, `uv.lock`, `.github/workflows/test.yml` and `fastapi/**/*.py`, searched with ripgrep and grep. In inventory mode I didn't consult any external release notes.

**Suggested next commands:**
- `/atlas.deps "pydantic 2.12.3"` to see exactly what raising the minimum version would remove or change.
- `/atlas.impact "fastapi/_compat/v2.py ModelField"` to see what depends on the central adapter.