🗺️ **SourceAtlas: Deps**
───────────────────────────────
📦 **pydantic** │ inventory │ about 96 mentions in `fastapi/` (22 files), plus 111 test files and 116 `docs_src` files

I found no cached analysis, so this is a fresh one. No version was given, so it's an inventory, not an upgrade analysis.

## Current State
| Where | Constraint | Kind |
|---|---|---|
| `pyproject.toml:46` | `pydantic>=2.9.0` | **Runtime, required** |
| `pyproject.toml:74,92,114` | `pydantic-settings>=2.0.0`, `pydantic-extra-types>=2.0.0` | Optional extras |
| `pyproject.toml:154-155` | `pydantic>=2.9.0,<3.0.0`, `pydantic-settings>=2.1.0,<3.0.0` | `github-actions` dependency group |
| `pyproject.toml:185` | `pydantic-ai>=0.4.10` | Dev group |
| `pyproject.toml:203` | mypy plugin `pydantic.mypy` | Type checking |
| `.github/workflows/test.yml:128-129` | Pins `pydantic==2.9.0` when `uv-resolution == lowest-direct` | CI floor test (Python 3.10 and 3.12) |
| `uv.lock:2901-2902` | Resolved **pydantic 2.13.4**, pydantic-core 2.46.4 | Lockfile |

- The runtime pin has no upper bound. A future Pydantic 3 would install without any gate.
- Pydantic v1 models are rejected with `PydanticV1NotSupportedError` (`exceptions.py:248`, `encoders.py:341`, `utils.py:66`).
- The v1 docs examples in `docs_src/pydantic_v1_in_v2/` are excluded from tests (`pyproject.toml:251-255`).

## Usage Inventory
**Hub: `fastapi/_compat/v2.py` and `shared.py`.** Most Pydantic access goes through these two files.
- **Validation and models:** `ModelField` wraps `TypeAdapter` (`v2.py:163`). `create_model` builds body models (`v2.py:391`) and `RequestErrorModel` / `WebSocketErrorModel` (`exceptions.py:157-158`).
- **Fields and params:** `FieldInfo` appears in `params.py`, `dependencies/utils.py`, `utils.py` and `v2.py`. `AliasChoices`/`AliasPath` appear in `params.py` and `param_functions.py`.
- **Subclass of a Pydantic type:** `GenerateJsonSchema` (`v2.py:57`).
- **Hooks implemented:** `__get_pydantic_json_schema__` and `__get_pydantic_core_schema__` in `datastructures.py:139-145` and `openapi/models.py:45-51`.
- **Library models:** about 37 `BaseModel` subclasses.
  - These include the OpenAPI model tree, with `extra="allow"` at `openapi/models.py:57-58`.
  - They also include `ServerSentEvent` (`sse.py:52`, which uses `model_validator`) and the HTTP credential models (`security/http.py:16,29`).
- **Serialization:** `model_dump` (`encoders.py:244`) and `model_dump_json` (`routing.py:534`). The encoder also maps `AnyUrl`, `NameEmail`, `SecretStr`/`SecretBytes` and `PydanticUndefinedType`.
- **Tests and docs:** about 356 `BaseModel` subclasses across tests and `docs_src`.

**Private and deprecated API use (the riskiest points)**
- `pydantic._internal._typing_extra` (`try_eval_type`, `eval_type_lenient`) at `v2.py:25,49-52`.
- `pydantic._internal._schema_generation_shared` at `v2.py:26`.
- `pydantic.color.Color`, deprecated since 2.0, guarded by try/except (`encoders.py:36`).
- `pydantic.v1` probing at `shared.py:192,204`, marked TODO for removal.
- A `dataclasses.asdict(field_info)` workaround (`v2.py:~155`), waiting for a minimum of 2.12.3 or later.

**Version-conditional code:** `PYDANTIC_VERSION_MINOR_TUPLE >= (2, 12)` gates the `UnsupportedFieldAttributeWarning` suppression (`shared.py:31`, `v2.py:147`).

**Most dependent files:** `_compat/v2.py` (18 hits), `_compat/shared.py` (16), `encoders.py` (10).

## Risks
1. The `_internal` imports can break on any Pydantic minor release. `try_eval_type` has a `getattr` fallback, but `_schema_generation_shared` has none.
2. The `GenerateJsonSchema` subclass depends on Pydantic's internal JSON-schema generator.
3. The runtime pin has no upper bound.
4. CI tests only the 2.9.0 floor and the locked 2.13.4. Versions in between are covered only by the `>= (2, 12)` branch.

## Migration Checklist for the next Pydantic bump
- [ ] Run the suite at `lowest-direct` (2.9.0) and at the latest version.
- [ ] Confirm the `_internal` symbols still exist.
- [ ] Re-check the `GenerateJsonSchema` subclass and the `__get_pydantic_*__` hooks.
- [ ] If the minimum goes to 2.12.3 or later, drop the `asdict` workaround and the version-tuple branch.
- [ ] If `pydantic.v1` is removed upstream, delete the v1 helpers in `shared.py` and `docs_src/pydantic_v1_in_v2/`.
- [ ] Consider adding `<3` to the runtime pin.

## Sources
Local files only: `pyproject.toml`, `uv.lock`, `.github/workflows/test.yml`, and `fastapi/_compat`, `encoders.py`, `openapi/models.py`, `sse.py`. I consulted no release notes, since no target version was given.

**Next:** `/atlas.deps "pydantic 2.9 → 2.13"` · `/atlas.impact fastapi/_compat/v2.py`

💾 Saved to `.sourceatlas/deps/pydantic.md`