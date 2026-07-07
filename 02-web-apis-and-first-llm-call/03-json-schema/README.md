# JSON Schema (and LLM tool-calling)

> Read: https://json-schema.org/learn (the "Getting Started" guide).
> Then compare how Anthropic and OpenAI define tools in their API docs.

JSON Schema is a vocabulary for describing the *shape* of JSON data: what fields
exist, their types, which are required, and constraints. **LLM tool/function
calling is defined entirely in JSON Schema** — when you give a model a "tool," you
hand it a JSON Schema describing the arguments it should produce.

## The core keywords

```json
{
  "type": "object",
  "properties": {
    "city":  { "type": "string", "description": "City name" },
    "units": { "type": "string", "enum": ["celsius", "fahrenheit"] }
  },
  "required": ["city"],
  "additionalProperties": false
}
```

- `type` — `object`, `string`, `number`, `integer`, `boolean`, `array`, `null`
- `properties` — the fields of an object
- `required` — which fields must be present
- `enum` — restrict to a fixed set of values
- `items` — the schema for elements of an array
- `description` — plain-English help (the LLM reads this to decide what to pass!)
- `minimum`/`maximum`, `minLength`/`maxLength`, `pattern` — constraints

## Files

1. [`01_json_schema_basics.py`](01_json_schema_basics.py) — validate data against a hand-written schema; see how Pydantic generates schemas for you.
2. [`02_tool_schemas.py`](02_tool_schemas.py) — write tool definitions in both **Anthropic** and **OpenAI** formats, generated from Pydantic.

## Run

```powershell
python 01_json_schema_basics.py
python 02_tool_schemas.py
```

## The big insight

You almost never hand-write these schemas in production. You define a **Pydantic
model** (module 01) and call `.model_json_schema()`. That's why Pydantic is the
foundation of AI tooling — your Python types *become* the tool definitions.

## Practice

- Hand-write a schema for a "database query tool" with fields `table` (string,
  required), `filters` (object), and `limit` (integer, 1–100).
- Convert it into both the Anthropic and OpenAI tool formats.
