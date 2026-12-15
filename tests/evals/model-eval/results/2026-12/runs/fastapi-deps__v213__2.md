🗺️ SourceAtlas: Dependencies
───────────────────────────────
📦 pydantic │ no version change given, so this is a usage inventory

Two limits on this run:
- **Phase 0:** `AskUserQuestion` isn't available in this non-interactive session. I used the built-in inventory rules without asking you to confirm them.
- **Phase 2:** I didn't run a web search for upgrade guides, because no target version was given.

```yaml
dependency_analysis:
  target: "pydantic"
  type: library
  analysis_time: "2026-12-15"
  constitution_version: "1.1"

version_info:
  current: "2.13.4 (locked)"
  source: "uv.lock:2901"
  declared_range: ">=2.9.0 (pyproject.toml:46); <3.0.0 in the dev group (pyproject.toml:154)"
  related_locked: "pydantic-core 2.46.4 (uv.lock:2986)"
  target: null

rules_applied:
  source: built-in
  rule_count: 4   # private API, deprecated modules, pydantic.v1, v2 API surface

usage_inventory:
  files_importing_pydantic:
    fastapi_package: 16
    docs_src: 115
    tests: 106
  by_category:
    core_models_and_fields:   # BaseModel, Field, FieldInfo, create_model, ConfigDict
      - fastapi/_compat/v2.py:21
      - fastapi/params.py:10
      - fastapi/exceptions.py:5
      - fastapi/sse.py:4
    validation_and_schema:    # TypeAdapter, ValidationError, GenerateJsonSchema, core_schema
      - fastapi/_compat/v2.py:21-37
    encoding_types:           # AnyUrl, NameEmail, SecretStr, SecretBytes, PydanticUndefinedType
      - fastapi/encoders.py:24-27
    typing_helpers:
      - fastapi/types.py:7   # pydantic.main.IncEx
    docs_and_tests:           # mostly BaseModel, Field and BaseSettings-style config
      - docs_src/ (115 files)
      - tests/ (106 files)
  hotspots_by_reference_count:
    - fastapi/_compat/v2.py: 18
    - fastapi/_compat/shared.py: 16
    - fastapi/encoders.py: 10
    - fastapi/routing.py: 5
    - fastapi/openapi/models.py: 5

required_changes:
  fragile_pydantic_apis:
    - fastapi/_compat/v2.py:25      # pydantic._internal._typing_extra (private)
    - fastapi/_compat/v2.py:26-28   # pydantic._internal._schema_generation_shared.GetJsonSchemaHandler (private)
  deprecated_apis:
    - fastapi/encoders.py:36        # pydantic.color.Color (deprecated since 2.0b3)
  pydantic_v1_probes:
    - fastapi/_compat/shared.py:192   # `from pydantic import v1`, wrapped in a try/except
    - fastapi/_compat/shared.py:204
    - fastapi/encoders.py:343         # raises "pydantic.v1 models are no longer supported"
    - fastapi/utils.py:68
    - fastapi/exceptions.py:248
  v1_leftovers_in_docs:
    - docs_src/pydantic_v1_in_v2/ (4 tutorials, excluded from lint and tests, pyproject.toml:251-255)

migration_checklist:
  estimated_effort: low   # for any 2.x bump
  recommended_approach: >
    Keep the 2.x range. Before each bump, run the suite and watch
    fastapi/_compat/v2.py first, since it holds the private imports.
    For a 3.0 upgrade, replace the private imports and the pydantic.color
    fallback, and drop the pydantic.v1 probes (the TODOs at shared.py:187
    and 199 say to remove them).

risk_assessment:
  overall_risk: "🟡 medium"
  factors:
    - Private `pydantic._internal` imports can break in any minor release.
    - The dependency is pinned <3.0.0 only in the dev group, not in the main dependency.
    - Almost all other usage goes through public APIs.
  recommendations:
    - Isolate or replace the `_internal` imports (v2.py:25-28).
    - Run `/atlas.deps "pydantic 2 → 3"` once a target version exists, to get a researched checklist.

verification_summary:
  checks_performed:
    - versions re-read from uv.lock and pyproject.toml
    - file:line references re-read in v2.py and shared.py
    - file counts taken from ripgrep per directory
  confidence_level: medium
  notes:
    - "Counts are import statements at the start of a line. Imports inside functions (routing.py, applications.py) are indented, so the pattern counts them."
    - "Usage points, as opposed to files, were only counted for the fastapi package."
```

💾 Saved to `.sourceatlas/deps/pydantic.md` (a short summary, not the full YAML).