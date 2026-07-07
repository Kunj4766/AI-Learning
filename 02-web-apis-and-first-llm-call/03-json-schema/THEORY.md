# JSON Schema & LLM Tool-Calling — Theory Deep Dive

## 1. What JSON Schema is

**JSON Schema** is a standardized vocabulary — itself written in JSON — for
describing the **structure and constraints** of JSON data. It answers questions
like: What fields exist? What are their types? Which are required? What values are
allowed? What's the valid range?

Think of it as a *contract* or *blueprint* for a piece of JSON. You can then
**validate** any JSON document against the schema to check it conforms.

```json
{
  "type": "object",
  "properties": {
    "city":  { "type": "string" },
    "units": { "type": "string", "enum": ["celsius", "fahrenheit"] }
  },
  "required": ["city"]
}
```

## 2. Why it matters enormously for AI engineering

This is the key insight of the whole topic:

> **LLM tool/function calling is defined entirely in JSON Schema.**

When you give an LLM a "tool" it can call (get_weather, query_database, send_email),
you describe that tool's **arguments** as a JSON Schema. The model reads the schema —
including your plain-English `description` fields — and produces JSON arguments that
*conform to it*. The schema is how you communicate to the model "here is exactly the
shape of data I need back."

The same schemas also drive **structured output** (forcing a model to return JSON in
a fixed shape) and validation of that output.

## 3. The core keywords

### `type`
The fundamental data type: `object`, `array`, `string`, `number`, `integer`,
`boolean`, `null`. An LLM tool's arguments are almost always an `object`.

### `properties`
For an object, the named fields and each field's own schema:

```json
"properties": {
  "table": { "type": "string" },
  "limit": { "type": "integer" }
}
```

### `required`
An array listing which properties **must** be present. Anything not listed is
optional. (Note: "required" is separate from "has a default"; a field can be
optional in the schema but have a default in your code.)

### `enum`
Restricts a value to a fixed set of allowed constants — the schema equivalent of
Python's `Literal`:

```json
"units": { "type": "string", "enum": ["celsius", "fahrenheit"] }
```

### `items`
For arrays, the schema each element must satisfy:

```json
"tags": { "type": "array", "items": { "type": "string" } }
```

### `description`
Plain-English documentation for a field. **For tool-calling this is not optional
fluff** — the LLM literally reads descriptions to decide what to pass. Good
descriptions dramatically improve tool-use accuracy.

### Constraints
- Numbers: `minimum`, `maximum`, `exclusiveMinimum`, `multipleOf`.
- Strings: `minLength`, `maxLength`, `pattern` (regex), `format` (e.g. `email`,
  `date-time`).
- Objects: `additionalProperties: false` forbids unexpected extra fields.

## 4. Validation as the mental model

A schema by itself does nothing; a **validator** checks data against it and reports
whether it conforms (and if not, precisely where it failed). This is conceptually
identical to what Pydantic does — and indeed Pydantic *generates* JSON Schema from
your models and *validates* against the same rules. In production you rarely
hand-write schemas or validators; you write a Pydantic model and let it produce both.

## 5. From Pydantic model to tool definition (the practical pipeline)

The real workflow, used everywhere:

```
Pydantic model  ──.model_json_schema()──▶  JSON Schema  ──wrap──▶  provider tool definition
```

1. Define the tool's arguments as a Pydantic model (your single source of truth).
2. Call `.model_json_schema()` to get the JSON Schema for free — with your
   `description`s and constraints included.
3. Wrap it in the provider-specific envelope.

## 6. Provider formats: same schema, different envelope

The *inner* JSON Schema is identical across providers; only the wrapper differs.

**Anthropic (Claude):**
```json
{
  "name": "get_weather",
  "description": "Look up the weather for a city.",
  "input_schema": { ...JSON Schema... }
}
```

**OpenAI:**
```json
{
  "type": "function",
  "function": {
    "name": "get_weather",
    "description": "Look up the weather for a city.",
    "parameters": { ...JSON Schema... }
  }
}
```

Notice: Anthropic uses `input_schema`; OpenAI nests under `function` and uses
`parameters`. The schema you plug into both is the same. This is why you define the
model once and adapt the envelope per provider.

## 7. How the tool-calling loop works (context)

1. You send the model your prompt **plus** a list of tool definitions (schemas).
2. If the model decides a tool is needed, it returns a **tool call**: the tool name
   and JSON arguments that conform to your schema.
3. **Your code** executes the real function with those arguments.
4. You send the result back to the model, which uses it to produce the final answer.

The schema governs step 2 — it constrains and guides what the model emits. (Recall
the `ToolCall` Pydantic model from the Pydantic exercise — that's the object you
validate the model's output into.)

## 8. Why this bridges everything

- It reuses **JSON** (the HTTP data format) and **Pydantic** (validation).
- It's how LLMs interact with the real world (APIs, databases, code) — the basis of
  "agents."
- Well-designed schemas with clear descriptions and tight `enum`/constraints reduce
  hallucinated or malformed tool arguments.

## 9. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Omitting `description` fields | The LLM relies on them; vague/missing descriptions cause wrong tool use. |
| Hand-writing schemas in production | Generate them from Pydantic models to avoid drift and errors. |
| Assuming all providers share one format | The inner schema matches; the envelope (`input_schema` vs `parameters`) differs. |
| Forgetting `required` | The model may omit fields you assumed were mandatory. |
| Not constraining values | Use `enum`/ranges so the model can't pass nonsense. |

## 10. How to practice the theory

1. Hand-write a schema for a "database query tool" (`table` required string,
   `filters` object, `limit` integer 1–100), then validate a few sample inputs.
2. Define the same tool as a Pydantic model and confirm `model_json_schema()`
   produces an equivalent schema.
3. Wrap that schema in both the Anthropic and OpenAI envelopes and compare them
   side by side.
