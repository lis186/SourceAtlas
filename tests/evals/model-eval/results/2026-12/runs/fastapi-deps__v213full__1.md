🗺️ SourceAtlas: Dependencies
───────────────────────────────
📦 pydantic │ 16 runtime files, about 60 import lines

I did a usage inventory, not an upgrade analysis, because you gave no target version. I skipped the Phase 0 rule confirmation because `AskUserQuestion` isn't available in this session. I also skipped the web search for upgrade rules.

**Version**
- The minimum declared is `pydantic>=2.9.0` (`pyproject.toml:46`). The dev group pins `>=2.9.0,<3.0.0` (`pyproject.toml:154`).
- The lockfile has pydantic 2.13.4 and pydantic-core 2.46.4 (`uv.lock:2901`, `uv.lock:2986`).

**Usage**
- 16 `.py` files in `fastapi/` import pydantic. Five more matches are `.md` files under `fastapi/.agents/skills`. Several of the `.py` matches are docstring examples in `applications.py` and `routing.py`.
- 115 files in `docs_src/` and 106 files in `tests/` import it too.
- `fastapi/_compat/v2.py` is the adapter layer. It has 14 pydantic imports (lines 21-35) and holds most of the upgrade risk.
- Main APIs used:
  - Models: `BaseModel`, `ConfigDict`, `Field`, `TypeAdapter`, `create_model`, `ValidationError`, `Json`, `model_validator`.
  - Field API: `FieldInfo`, `AliasChoices`, `AliasPath`.
  - JSON schema: `GenerateJsonSchema`, `GetJsonSchemaHandler`, `__get_pydantic_core_schema__` (`datastructures.py:145`, `openapi/models.py:51`).
  - pydantic-core: `PydanticUndefined`, `Url`, `CoreSchema`.
  - Types: `AnyUrl`, `SecretStr`, `EmailStr`.
- There are no pydantic v1-style calls in the runtime code (`parse_obj`, `.dict()`, `@validator`, `class Config`, `orm_mode`).

**Risk hotspots**
1. 🔴 `_compat/v2.py:25-28` imports private `pydantic._internal` modules, so any release can break it.
2. 🟡 `_compat/v2.py:49-52` falls back to the deprecated `eval_type_lenient`.
3. 🟡 `encoders.py:36` imports the deprecated `pydantic.color`, with a `pydantic_extra_types` fallback at line 45.
4. 🟢 `_compat/v2.py:147` gates a `>=2.12` warning import on the version.
5. 🟢 The pydantic.v1 code only detects v1 models and raises an error (`encoders.py:341`, `utils.py:66`).

**Overall risk is 🟡 medium.** Minor 2.x bumps look low effort. The risk is the private-API use and the open-ended runtime pin (`>=2.9.0`, no upper bound). The suggested steps are to run the test suite with warnings as errors against the new version, re-check the `_internal` symbols, and re-check the `pydantic.color` fallback.

The verification pass was only a spot check (version from `uv.lock`, import counts via grep). Confidence is medium.

💾 Saved to `.sourceatlas/deps/pydantic.md`