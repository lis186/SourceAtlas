🗺️ SourceAtlas: Deps
───────────────────────────────
📦 **pydantic** │ inventory │ ~290 usage points (62 in `fastapi/`, 115 in `docs_src/`, 106 in `tests/`, 6 in `scripts/`)

## Current State

| Where | Constraint | Role |
|---|---|---|
| `pyproject.toml:46` | `pydantic>=2.9.0` | Runtime dependency, no upper bound |
| `pyproject.toml:154` | `pydantic >=2.9.0,<3.0.0` | `github-actions` group, used by the repo's scripts |
| `pyproject.toml:74-76, 92-94, 114-116` | `pydantic-settings >=2.0.0`, `pydantic-extra-types >=2.0.0` | Optional extras (`standard`, `standard-no-fastapi-cloud-cli`, `all`) |
| `pyproject.toml:185` | `pydantic-ai >=0.4.10` | Docs/dev group |
| `pyproject.toml:203` | `plugins = ["pydantic.mypy"]` | mypy plugin |
| `pyproject.toml:306` | `known-third-party = [..., "pydantic", ...]` | ruff isort setting |
| `pyproject.toml:32-33` | `Framework :: Pydantic :: 2` | Trove classifier |
| `.github/workflows/test.yml:127-129` | `uv pip install "pydantic==2.9.0"` | CI job for `lowest-direct` resolution |
| `uv.lock:2901` | pydantic 2.13.4 | Resolved version |
| `uv.lock:2986` | pydantic-core 2.46.4 | Resolved version |
| `uv.lock:3119` | pydantic-extra-types 2.11.0 | Resolved version |
| `uv.lock:3147` | pydantic-settings 2.15.0 | Resolved version |

- **Supported range:** 2.9.0 through 2.13.x. There is no ceiling on the runtime dependency, so Pydantic 3 would be picked up automatically.
- **Pydantic v1:** FastAPI no longer supports it. `pydantic.v1` models are detected only so FastAPI can raise a clear error (`fastapi/encoders.py:341`, `fastapi/utils.py:66`, `fastapi/exceptions.py:248`, `fastapi/_compat/shared.py:186-220`).
- **Docs sources:** the `docs_src/pydantic_v1_in_v2/*` examples are excluded from tests and lint (`pyproject.toml:251-255, 382`).

## Usage Inventory

**Compat layer (`fastapi/_compat/`)**
- `_compat/v2.py` is the only place that wraps Pydantic internals. `_compat/shared.py` holds helpers and the version check.
- `ModelField` is FastAPI's own dataclass, defined at `_compat/v2.py:114`. It wraps `FieldInfo` and a `TypeAdapter`, and appears 88 times in `fastapi/`.
- `TypeAdapter` is used 5 times and `validate_python` 3 times.
- `GenerateJsonSchema` is subclassed at `_compat/v2.py:57`.
- `shared.py:19` reads `pydantic.version.VERSION` to build `PYDANTIC_VERSION_MINOR_TUPLE`.
- `shared.py:24` and `shared.py:46` are copies of Pydantic internals (`_typing_extra`, `_utils`).

**Core imports**
- `BaseModel` is used 67 times across `applications.py`, `routing.py`, `encoders.py`, `exceptions.py`, `types.py`, `security/http.py`, `openapi/utils.py` and `sse.py`.
- `FieldInfo` is used 29 times. `params.py` subclasses it for `Query`, `Path` and similar. `dependencies/utils.py` and `utils.py` import it too.
- `ValidationError` is used 31 times.
- Smaller usages:
  - `model_fields`: 22
  - `create_model`: 5 (`exceptions.py`, `_compat/v2.py`)
  - `ConfigDict`: used in `_compat/v2.py` and `openapi/models.py:60`
  - `model_validator` and `AfterValidator`: `sse.py:7`
  - `Json`: `dependencies/utils.py`
  - `AliasChoices` and `AliasPath`: `params.py` and `param_functions.py`
  - `Field`: 1, in `sse.py`

**Private or internal APIs (the most fragile points)**
- `pydantic._internal._typing_extra` at `_compat/v2.py:25`. The code calls `try_eval_type` and falls back to the deprecated `eval_type_lenient` (lines 47-54).
- `pydantic._internal._schema_generation_shared.GetJsonSchemaHandler` at `_compat/v2.py:26`. This is a `type: ignore[attr-defined]` import.
- `pydantic_core`: `CoreSchema`, `PydanticUndefined`, `PydanticUndefinedType`, `Url`, and `core_schema` (`with_info_plain_validator_function` and others).

**Hooks implemented on types**
- `__get_pydantic_core_schema__` is defined 3 times: `datastructures.py:145` (`UploadFile`), `openapi/models.py:51` (`EmailStr` fallback), and `_compat/shared.py:103-104` (detection only).
- `__get_pydantic_json_schema__` is defined 2 times (`datastructures.py`, `openapi/models.py:46`).
- `GetJsonSchemaHandler` is used 6 times.
- `BaseModelWithConfig` (`openapi/models.py:60`) sets `extra="allow"`. The OpenAPI models (all `BaseModel` subclasses) are re-exported to users, who can pass them to `FastAPI(...)`.
- `json_schema_extra` appears 59 times, mostly passing OpenAPI examples through `FieldInfo`.

**Version-conditional code and shims**
- `_compat/v2.py:147` branches on `>= (2, 12)` to suppress `UnsupportedFieldAttributeWarning`.
- `_compat/v2.py:152` has a TODO to drop `asdict(self.field_info)` once the minimum is 2.12.3.
- `_compat/v2.py:47` handles the `eval_type_lenient` deprecation from 2.10.
- `encoders.py:35-47` has two try/except imports:
  - `pydantic.color.Color`: deprecated, with an ImportError fallback.
  - `pydantic_extra_types.color.Color`: optional.
- `encoders.py` also uses `SecretStr`, `SecretBytes`, `AnyUrl` and `NameEmail`.
- `ModelField` is an internal equivalent of the removed v1 `ModelField`.

**Other usage**
- `docs_src/` has 115 files and `tests/` has 106 files that import Pydantic, mostly `BaseModel`, `Field` and `SecretStr`. `pydantic_settings` is used in about 5 `docs_src` examples.
- `scripts/` has 6 files. Five use `pydantic_settings`/`BaseModel` and one uses `pydantic_ai`.
- The mypy plugin is enabled (`pyproject.toml:203`).

**Most dependent modules:** `_compat/v2.py`, `routing.py`, `dependencies/utils.py`, `params.py`, `encoders.py`, `openapi/utils.py`.

## Risks

1. **Internal imports break first.** `_typing_extra` and `_schema_generation_shared` are private and can move in any minor release. The `type: ignore` on the second one shows it is already known to be fragile. These two imports are what a Pydantic 2.x or 3.0 release is most likely to break.
2. **No upper bound.** `pydantic>=2.9.0` would pull in Pydantic 3 as soon as it ships, with no CI gate. Only the `github-actions` group is capped at `<3.0.0`.
3. **Wide support window.** 2.9.0 to 2.13.x is tested through the `lowest-direct` job and the locked version. Versions in between only get coverage from user reports.
4. **Warnings.** `UnsupportedFieldAttributeWarning` is silenced only inside `__post_init__`. A new Pydantic warning elsewhere could fail tests if warnings are treated as errors.
5. **Pydantic-extra-types and pydantic-settings** are loose (`>=2.0.0`), but the locked versions are recent. Both are optional, so impact is limited.

## Migration Checklist (if Pydantic bumps)

- [ ] Run the suite against the newest Pydantic and watch for new warnings and import errors in `_compat/v2.py`.
- [ ] Check `_typing_extra.try_eval_type`, `GetJsonSchemaHandler` and `GenerateJsonSchema` for signature changes.
- [ ] If the minimum moves to 2.12.3 or later, remove the `asdict()` workaround and the `PYDANTIC_VERSION_MINOR_TUPLE >= (2, 12)` branch.
- [ ] Consider an upper bound or a pre-release CI job before Pydantic 3 lands.
- [ ] Update the `lowest-direct` pin in `test.yml:129` whenever the floor changes.

## Sources

I made no web calls. Every finding comes from reading this repo, so Pydantic release notes are not cited. If a specific version upgrade is planned, run the command below to get upgrade-mode analysis against the migration guide.

**Next:**
- `/atlas.deps "pydantic 2.13 → 3"`
- `/atlas.impact "fastapi/_compat/v2.py"`