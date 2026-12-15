🗺️ **SourceAtlas: Deps** — 📦 pydantic │ 48 import points in `fastapi/`

You gave no target version, so this is a usage inventory. I did no web search for a migration guide and applied no upgrade rules, so there is no migration checklist.

**Version**
- **Installed:** 2.13.4, with pydantic-core 2.46.4 (`uv.lock:2901`).
- **Manifest spec:** `pydantic>=2.9.0` (`pyproject.toml:46`), and `>=2.9.0,<3.0.0` in the dev pin (`pyproject.toml:154`).

**Usage**
| Scope | Files importing pydantic |
|---|---|
| `fastapi/` | 16 (48 import statements) |
| `docs_src/` | 115 |
| `tests/` | 106 |

**Findings in `fastapi/`**
- **Compat layer:** most usage sits in `fastapi/_compat/v2.py:21-35`. It imports `BaseModel`, `ConfigDict`, `Field`, `TypeAdapter`, `create_model`, `FieldInfo`, `GenerateJsonSchema` and several pydantic-core types.
- **Private APIs:** `fastapi/_compat/v2.py:25-26` import from `pydantic._internal`, which has no stability guarantee. This is the most likely thing to break on a minor bump.
- **Version gate:** `fastapi/_compat/v2.py:147` branches on pydantic >= 2.12 to use `UnsupportedFieldAttributeWarning` (`v2.py:148`).
- **Deprecated import:** `fastapi/encoders.py:36` imports `pydantic.color.Color`. A `pydantic_extra_types` fallback exists at `encoders.py:45`.
- **`pydantic.v1`:** support is dropped (release notes mention PR #14609). The remaining references are error paths, at `fastapi/encoders.py:343`, `fastapi/utils.py:68`, `fastapi/exceptions.py:248` and `fastapi/_compat/shared.py:192` and `204`.
- **Old v1-style APIs:** I found no `.dict()`, `.parse_obj()`, `@validator` or `class Config:` in `fastapi/`.
- **Docs examples:** four files in `docs_src/pydantic_v1_in_v2/` still use v1 style, and they are excluded from linting and testing (`pyproject.toml:251-255`).

**Risk: 🟢 low** for the current state.
- The `<3.0.0` cap (`pyproject.toml:154`) blocks Pydantic 3.
- The private `_internal` imports would need rework on any large pydantic change.

The `by_category` counts in the cache are approximate groupings of the import grep, not exact per-category searches.

💾 Saved to `.sourceatlas/deps/pydantic.md`

✅ **Dependency analysis complete** — Safe to proceed. For an upgrade plan, rerun with a target, for example `/atlas.deps "pydantic 2 → 3" --force`.