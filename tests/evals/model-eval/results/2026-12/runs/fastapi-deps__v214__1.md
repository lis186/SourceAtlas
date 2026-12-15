🗺️ **SourceAtlas: Deps**
───────────────────────────────
📦 pydantic │ inventory │ about 300 usage points (60 import lines in 17 `fastapi/` files, 111 test files, 116 `docs_src/` files)

## Current State
- **Runtime requirement:** `pydantic>=2.9.0` (`pyproject.toml:46`). It is a hard dependency with no upper bound.
- **Optional extras:** `pydantic-settings >=2.0.0` and `pydantic-extra-types >=2.0.0` (`pyproject.toml:74-76, 92-94, 114-116`).
- **Dev/docs group:** `pydantic >=2.9.0,<3.0.0` and `pydantic-settings >=2.1.0,<3.0.0` (`pyproject.toml:154-155`), plus `pydantic-ai` (`:185`).
- **Locked versions** (`uv.lock`):

  | Package | Version | Line |
  |---|---|---|
  | pydantic | 2.13.4 | `:2901` |
  | pydantic-core | 2.46.4 | `:2986` |
  | pydantic-extra-types | 2.11.0 | `:3119` |
  | pydantic-settings | 2.15.0 | `:3147` |

- **Tooling:** the `pydantic.mypy` plugin (`pyproject.toml:203`) and ruff `known-third-party` (`:306`).
- **CI:** the matrix runs `lowest-direct` and `highest` resolutions (`.github/workflows/test.yml:57-97`). The lowest-direct jobs pin `pydantic==2.9.0` (`test.yml:127-129`), so 2.9 is tested.
- **Pydantic v1 is unsupported.** `pydantic.v1` models raise errors (`fastapi/utils.py:66-68`, `fastapi/encoders.py:341-343`, `fastapi/exceptions.py:248`).

## Usage Inventory
**Public API (imports in `fastapi/`)**
- **`BaseModel`** (21 import lines).
  - It is subclassed in `security/http.py:16,29`.
  - It is also subclassed in `openapi/models.py:57` (`BaseModelWithConfig`), which about 30 OpenAPI models inherit from.
- **`FieldInfo`:** `params.py:10`, `dependencies/utils.py:73`, `utils.py:18`, `_compat/v2.py:29`. The `Query`, `Path` and `Body` param classes subclass it.
- **`TypeAdapter`, `create_model`, `ConfigDict`, `Field`:** `_compat/v2.py:21`. `ModelField` wraps a `TypeAdapter` (`v2.py:163`), and `create_model` builds the body model (`v2.py:391`).
- **`AliasChoices` and `AliasPath`:** `params.py:9`, used in the `validation_alias` signatures.
- **Re-exported errors:** `ValidationError`, `PydanticSchemaGenerationError` and `PydanticUndefinedAnnotation` (`_compat/v2.py:22-24`).
- **`IncEx`:** re-exported via `types.py`, used about 30 times in `applications.py` and in `routing.py`.
- **Encoder types:** `SecretStr`, `SecretBytes`, `AnyUrl` and `NameEmail` in `encoders.py`.
- **JSON schema:** `GenerateJsonSchema` is subclassed to patch `bytes_schema` (`v2.py:57`). `JsonSchemaValue` and `GetJsonSchemaHandler` are used in `v2.py:26-31`.
- **`pydantic_core`:** `Url`, `CoreSchema`, `PydanticUndefined` and `with_info_plain_validator_function` (`v2.py:32-37`).
- **Model methods:**
  - `model_dump` at `encoders.py:244`.
  - `model_dump_json` at `routing.py:533`.
  - `model_rebuild` at `openapi/models.py:433-435`.
  - `model_fields` and `model_config` at `v2.py:397-402`.
- **Custom-type hooks:** `__get_pydantic_core_schema__` in `datastructures.py:145` (`UploadFile`) and `openapi/models.py:51`. Duck-typed checks are in `_compat/shared.py:103-104`.

**Private API (highest risk)**
- `pydantic._internal._typing_extra` (`try_eval_type` with an `eval_type_lenient` fallback): `_compat/v2.py:25,47-54`.
- `pydantic._internal._schema_generation_shared.GetJsonSchemaHandler`: `v2.py:26-28`.

**Version shims**
- `PYDANTIC_VERSION_MINOR_TUPLE` (`_compat/shared.py:31`) gates the `UnsupportedFieldAttributeWarning` suppression for 2.12 and later (`v2.py:147`).
- `v2.py:153-154` has a TODO to replace the `asdict(field_info)` workaround once the minimum is 2.12.3 or later.
- `encoders.py:35-48` has `pydantic.color.Color` and `pydantic_extra_types` fallbacks.
- `_compat/shared.py:186-221` has the `pydantic.v1` detection.

**Concentration**
- `fastapi/_compat/` (755 lines) holds most of the coupling.
- Outside it, `params.py`, `encoders.py`, `routing.py`, `dependencies/utils.py` and `openapi/models.py` use Pydantic most.

**Tests and docs**
- Targeted tests are `test_compat.py`, `test_schema_compat_pydantic_v2.py`, `test_schema_ref_pydantic_v2.py`, `test_filter_pydantic_sub_model_pv2.py`, `test_pydantic_v1_error.py` and `test_pydanticv2_dataclasses_uuid_stringified_annotations.py`.
- `docs_src/pydantic_v1_in_v2/` is excluded from tests.

## Risks
1. **Private `_internal` imports** can break on any minor release. This is the most fragile point.
2. **`FieldInfo` internals** are copied and subclassed (`v2.py:107-108,361-362`). Changes like 2.12's new warning show up here first.
3. **No upper bound.** A Pydantic 3 release would install automatically and likely break the `_internal` imports and the `pydantic.v1` shims.
4. **The 2.9 to 2.13 support range** keeps the shims alive until the minimum is raised.
5. **Docs and tests** use plain public `BaseModel` and are low risk.

## Migration Checklist
- [ ] Decide whether the runtime requirement should get a `<3.0.0` cap. The dev group already has one.
- [ ] If the minimum goes to 2.12.3 or later, use `field_info.asdict()` and drop the `eval_type_lenient` fallback (`v2.py:48-54,153-154`).
- [ ] When `pydantic.v1` is removed upstream, delete the `is_pydantic_v1_*` helpers and their callers.
- [ ] Replace the `_internal` `GetJsonSchemaHandler` import with the public `pydantic.GetJsonSchemaHandler`.
- [ ] Keep the lowest-direct and highest CI jobs.

## Sources
Repo evidence only (`pyproject.toml`, `uv.lock`, `test.yml`, `fastapi/`). No external release notes were checked, since this is inventory mode.

**Next:** `/atlas.impact "fastapi/_compat/v2.py"` · `/atlas.deps "pydantic 2.9 → 2.12"`

💾 Saved to .sourceatlas/deps/pydantic.md