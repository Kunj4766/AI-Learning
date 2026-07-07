# Pydantic (v2)

> Read alongside: https://docs.pydantic.dev — work through **Models**, **Fields**, **Validators**.

Pydantic is the data-validation library that AI tooling is built on. FastAPI uses
it for request/response bodies. The Anthropic/OpenAI SDKs use it for structured
output. You define a class with typed fields; Pydantic parses messy input, coerces
types, validates rules, and gives you clean typed objects (or clear errors).

## Files (run in order)

1. [`01_models.py`](01_models.py) — define models, parse dicts with `model_validate`, serialize with `model_dump`.
2. [`02_fields.py`](02_fields.py) — `Field(...)` constraints, defaults, aliases, descriptions.
3. [`03_validators.py`](03_validators.py) — `field_validator` and `model_validator` for custom rules.
4. [`04_chat_and_toolcall.py`](04_chat_and_toolcall.py) — the roadmap exercise: `ChatMessage` + `ToolCall` models fed messy input.

## The two methods you'll use constantly

```python
obj = MyModel.model_validate(some_dict)   # dict/JSON-ish  -> validated object
data = obj.model_dump()                   # object          -> plain dict
json_str = obj.model_dump_json()          # object          -> JSON string
```

## Run

```powershell
python 01_models.py
python 02_fields.py
python 03_validators.py
python 04_chat_and_toolcall.py
```

## Practice

- Add a `ToolResult` model that references a `ToolCall` by id.
- Feed `ChatMessage.model_validate` a dict with an invalid `role` and read the
  `ValidationError` message carefully — that error format is what FastAPI returns to clients.
