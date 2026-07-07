"""
02_fields.py
============
Field() lets you add constraints, defaults, descriptions, and aliases.
These descriptions become part of the JSON Schema -- which is exactly what
LLM tool/function calling uses (you'll revisit this in module 02).

Run it:  python 02_fields.py
"""

from __future__ import annotations

from pydantic import BaseModel, Field, ValidationError


class GenerationConfig(BaseModel):
    # Field(default, ...constraints...)
    model: str = Field(default="claude-sonnet", description="The model id to call")

    # Numeric constraints: ge = >=, le = <=, gt = >, lt = <
    temperature: float = Field(default=0.7, ge=0.0, le=2.0,
                               description="Randomness of sampling")
    max_tokens: int = Field(default=1024, gt=0, le=8192,
                            description="Upper bound on generated tokens")

    # String constraints
    system_prompt: str = Field(default="You are helpful.", min_length=1, max_length=2000)

    # `...` (Ellipsis) means REQUIRED with no default.
    user_input: str = Field(..., min_length=1, description="The user's question")


class ApiPayload(BaseModel):
    # `alias` maps an external name to your Python attribute.
    # Handy when JSON uses camelCase but you want snake_case in Python.
    api_key: str = Field(..., alias="apiKey")
    request_id: str = Field(..., alias="requestId")

    model_config = {"populate_by_name": True}  # allow either name when constructing


if __name__ == "__main__":
    cfg = GenerationConfig(user_input="Explain attention in one line.")
    print("defaults applied:", cfg.model_dump())

    print("\n--- JSON Schema (this is what tool-calling consumes) ---")
    import json
    print(json.dumps(GenerationConfig.model_json_schema(), indent=2)[:600], "...")

    print("\n--- constraint violation ---")
    try:
        GenerationConfig(user_input="hi", temperature=5.0)  # > le=2.0
    except ValidationError as exc:
        print(exc)

    print("\n--- aliases ---")
    payload = ApiPayload.model_validate({"apiKey": "sk-1", "requestId": "req-9"})
    print("parsed via alias:", payload.model_dump())
    # Serialize back out using the aliases (what an external API expects):
    print("dump by alias:", payload.model_dump(by_alias=True))
