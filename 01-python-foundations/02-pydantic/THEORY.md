# Pydantic — Theory Deep Dive

## 1. What Pydantic is, in one sentence

Pydantic is a **data validation and parsing** library that uses your Python type
hints to turn untrusted, messy input (dicts, JSON, form data) into **clean, typed,
guaranteed-valid Python objects** — or to raise a clear, structured error if the
data is wrong.

## 2. Why it exists

Real programs receive data from the outside world: HTTP request bodies, config
files, API responses, database rows, LLM outputs. That data is *untrusted*:

- Fields may be missing.
- Types may be wrong (`"30"` instead of `30`).
- Values may be out of range or malformed.

Without a validation layer you end up sprinkling defensive checks everywhere
(`if not isinstance(x, int): ...`). Pydantic centralizes all of that into a single
declarative model. You describe the *shape* you want; Pydantic enforces it.

## 3. The core mental model

A Pydantic model is a class where each attribute is a **field** with a type. When
you construct or validate the model, Pydantic:

1. **Parses/coerces** — tries to convert compatible types (the string `"42"` → `42`).
2. **Validates** — checks constraints (min length, ranges, custom rules).
3. **Produces a typed object** — attributes are now guaranteed correct.
4. **Or raises `ValidationError`** — with a precise, machine-readable description
   of every problem.

```python
class User(BaseModel):
    id: int
    name: str

User.model_validate({"id": "42", "name": "Ada"})  # id becomes int 42
```

This is the crucial difference from plain type hints: **Pydantic actually enforces
the hints at runtime.**

## 4. Validation vs. parsing (an important distinction)

Pydantic does more than reject bad data — by default it **coerces** compatible
types. `"42"` → `42`, `"true"` → `True`. This is "lax" mode and is usually what you
want for web input where everything arrives as strings.

If you need exactness, Pydantic v2 offers **strict mode**, where `"42"` for an
`int` field is rejected rather than coerced. Understanding that coercion happens by
default prevents surprises.

## 5. Pydantic v1 vs v2 (know which you're using)

This course uses **v2** (the current standard). The method names changed:

| Task | v2 (use this) | v1 (legacy) |
| --- | --- | --- |
| Dict → model | `Model.model_validate(data)` | `Model.parse_obj(data)` |
| JSON str → model | `Model.model_validate_json(s)` | `Model.parse_raw(s)` |
| Model → dict | `obj.model_dump()` | `obj.dict()` |
| Model → JSON str | `obj.model_dump_json()` | `obj.json()` |
| Get schema | `Model.model_json_schema()` | `Model.schema()` |

v2 is also *much* faster because its core is written in Rust (the `pydantic-core`
library).

## 6. The three pillars (matching the docs and example files)

### Models
A class inheriting `BaseModel`. Fields are declared with type hints. Models can
nest other models, contain lists of models, and reference each other. This is your
primary tool for request/response bodies and structured LLM output.

### Fields
`Field(...)` attaches metadata and constraints to a field:

- **Defaults**: `Field(default=0.7)` or a `default_factory` for mutable/dynamic
  values (important: never share a mutable default like `[]` across instances —
  use `default_factory=list`).
- **Constraints**: `ge`, `le`, `gt`, `lt` (numeric bounds), `min_length`,
  `max_length`, `pattern` (regex).
- **Metadata**: `description`, `title` — these flow into the generated JSON Schema,
  which is exactly what LLM tool-calling reads.
- **Aliases**: map an external field name (`"apiKey"`) to a Python attribute
  (`api_key`).
- **Required**: `Field(...)` with the Ellipsis means "required, no default."

### Validators
Custom logic beyond simple constraints:

- **`@field_validator("name")`** — runs for a single field. Can both *validate*
  (raise `ValueError`) and *transform* (return a modified value, e.g. lowercasing).
- **`@model_validator(mode="after")`** — runs once after all fields are set and can
  check relationships *across* fields (e.g. "password must equal password_confirm").

The `mode` matters: `mode="before"` validators see the raw input before parsing;
`mode="after"` validators see the fully parsed object.

## 7. The two methods you'll use constantly

```python
obj = MyModel.model_validate(some_dict)   # parse + validate  → object
data = obj.model_dump()                   # object → plain dict
json_str = obj.model_dump_json()          # object → JSON string
schema = MyModel.model_json_schema()      # model → JSON Schema (for tool-calling)
```

`model_dump()` has useful options: `by_alias=True` (use aliases in output),
`exclude_none=True` (drop null fields), `exclude={"password"}` (hide fields).

## 8. Understanding `ValidationError`

When validation fails, Pydantic raises a `ValidationError` containing a *list* of
individual errors, each with:

- `loc` — the location/path of the bad field (e.g. `("employees", 0, "email")`).
- `msg` — a human-readable message.
- `type` — a machine-readable error code.

This structured shape is **exactly what FastAPI returns to API clients** as a `422`
response. Learning to read it here pays off when you debug APIs later.

## 9. Why Pydantic is the backbone of AI engineering

- **FastAPI** uses Pydantic models as request and response schemas — validation and
  docs come for free.
- **LLM tool/function calling**: you define a Pydantic model for a tool's arguments
  and call `model_json_schema()` to get the JSON Schema the model needs.
- **Structured LLM output**: you can ask a model to return JSON and validate it
  straight into a Pydantic model, catching hallucinated/malformed responses.
- **Configuration**: `pydantic-settings` validates environment variables and `.env`
  files (used in the capstone).

Essentially, Pydantic is the *boundary layer* between your typed Python world and
the untyped, messy outside world (HTTP, JSON, LLMs).

## 10. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Using a mutable default like `Field(default=[])` | All instances share it. Use `default_factory=list`. |
| Expecting v1 methods (`.dict()`, `.parse_obj()`) in v2 | They were renamed to `model_*`. |
| Assuming Pydantic never changes your data | By default it *coerces* types; use strict mode if you need exactness. |
| Putting business logic in `__init__` | Use validators instead — they run in the right order and compose cleanly. |
| Forgetting `Field(...)` for required-with-constraints | `name: str = Field(..., min_length=1)` marks it required *and* constrained. |

## 11. How to practice the theory

1. Feed `model_validate` deliberately messy dicts (wrong types, missing keys) and
   read the `ValidationError` output carefully.
2. Print `Model.model_json_schema()` and notice how `description` and constraints
   appear — that's the tool-calling contract.
3. Write a `@model_validator` that enforces a cross-field rule and confirm it fires.
