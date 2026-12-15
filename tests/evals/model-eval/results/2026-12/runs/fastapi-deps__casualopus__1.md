Pydantic v2 is FastAPI's core engine for validation, serialization and OpenAPI schema generation. It's a hard dependency (`pydantic>=2.9.0` in `pyproject.toml`), and Pydantic v1 models are explicitly rejected.

## 1. One compatibility layer: `fastapi/_compat/`
Most of the deeper Pydantic usage goes through this package, so the rest of the code doesn't touch Pydantic internals directly.

- **`_compat/v2.py`** is the main adapter:
  - **`ModelField`** (`fastapi/_compat/v2.py:114`) is FastAPI's own wrapper around a Pydantic `FieldInfo`. When it's created, it builds a `TypeAdapter(Annotated[annotation, *metadata, Field(...)])`. All validation and serialization of parameters, bodies and responses runs through it:
    - `validate()` calls `TypeAdapter.validate_python(..., from_attributes=True)` and turns `ValidationError` into FastAPI-style error dicts with a location prefix (`_regenerate_error_with_loc`).
    - `serialize()` and `serialize_json()` call `dump_python` / `dump_json`. `dump_json` writes JSON bytes directly in Rust, skipping the `json.dumps` step.
  - **`GenerateJsonSchema`** subclasses Pydantic's JSON schema generator to fix how `bytes` is represented (there's a TODO pointing at an upstream Pydantic PR).
  - **Schema helpers:** `get_definitions`, `get_flat_models_from_*` and `get_model_name_map` collect every model's JSON schema for OpenAPI.
  - **`create_body_model`** uses `pydantic.create_model` to combine several `Body()` params into one synthetic model.
  - **Private internals and version workarounds:**
    - It uses `pydantic._internal._typing_extra` to evaluate forward refs.
    - It has its own `asdict(FieldInfo)` for Pydantic versions below 2.12.3.
    - It silences `UnsupportedFieldAttributeWarning` on 2.12 and later.
- **`_compat/shared.py`** holds version detection (`PYDANTIC_VERSION_MINOR_TUPLE`), annotation helpers (scalar, sequence, `UploadFile`, bytes), and the `pydantic.v1` detection functions.

## 2. Parameter declarations are Pydantic `FieldInfo`s
In `fastapi/params.py`, `Param` (the base of `Query`, `Path`, `Header`, `Cookie`) and `Body` (the base of `Form`, `File`) subclass `pydantic.fields.FieldInfo`. That's why `Query(min_length=3, alias=..., examples=...)` accepts the same constraints as `pydantic.Field`. `AliasChoices` and `AliasPath` are also supported.

## 3. Request handling (`fastapi/dependencies/utils.py`)
Endpoint signatures are inspected, and each parameter becomes a `ModelField` through `create_model_field` (`fastapi/utils.py:58`). Incoming query, path, header, cookie, form and body values are validated with `field.validate()`. Errors are gathered into `RequestValidationError`. Some error-location models in `fastapi/exceptions.py:157` are built with `create_model("Request")`.

## 4. Response handling (`fastapi/routing.py`)
`response_model` (or the return annotation) becomes a `response_field`. At request time, `serialize_response` (around `routing.py:317`):
1. validates the endpoint's return value with the field;
2. serializes it with `serialize_json` or `serialize`, honouring `include`, `exclude`, `by_alias` and `exclude_unset`.

Streaming and SSE items get the same treatment through `stream_item_field`. `fastapi/sse.py` defines `ServerSentEvent` as a `BaseModel` with a `model_validator` and `AfterValidator`.

## 5. `jsonable_encoder` (`fastapi/encoders.py`)
This is the fallback encoder. It handles `BaseModel` instances (using `model_dump`), Pydantic types such as `SecretStr`, `SecretBytes`, `AnyUrl`, `NameEmail` and `Color`, and `pydantic_extra_types.Color` if it's installed.

## 6. OpenAPI
- **The spec itself is Pydantic models.** `fastapi/openapi/models.py` describes OpenAPI (`OpenAPI`, `Operation`, `Schema` and so on) as Pydantic models built on `BaseModelWithConfig` (`extra="allow"`). It uses `EmailStr` when `email-validator` is installed.
- **Schema generation.** `fastapi/openapi/utils.py` builds the document by asking `_compat` for each field's JSON schema in "validation" or "serialization" mode. That's how separate input and output schemas work for models with computed fields or defaults.
- **Custom types.** `fastapi/datastructures.py` uses `GetJsonSchemaHandler` so `UploadFile` gets a proper JSON schema.

## 7. Pydantic v1 is rejected
`pydantic.v1` models are detected and raise `PydanticV1NotSupportedError`:
- when a field is built (`fastapi/utils.py:66`);
- when an instance is encoded (`fastapi/encoders.py:341`).

## Tooling
- mypy runs with the `pydantic.mypy` plugin.
- `pydantic-settings` and `pydantic-extra-types` are optional extras.
- The docs have a `pydantic_v1_in_v2` migration section.

**Summary:** FastAPI turns every parameter and response type into a `TypeAdapter`-backed `ModelField`. It relies on Pydantic to validate input, serialize output and generate JSON Schema for OpenAPI. Version-specific details are kept in `fastapi/_compat/`.