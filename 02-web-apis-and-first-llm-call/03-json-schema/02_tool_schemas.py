"""
02_tool_schemas.py
==================
LLM tool/function calling is just JSON Schema wrapped in a provider-specific
envelope. Here we define tool ARGUMENTS as Pydantic models, then emit the tool
definitions in BOTH the Anthropic and OpenAI formats.

Run it:  python 02_tool_schemas.py

Compare the two envelopes -- the inner schema is the same; only the wrapper
differs between providers.
"""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# 1. Define the tool arguments as Pydantic models (your source of truth).
# ---------------------------------------------------------------------------
class GetWeatherArgs(BaseModel):
    city: str = Field(description="The city to get weather for, e.g. 'Berlin'")
    units: Literal["celsius", "fahrenheit"] = Field(
        default="celsius", description="Temperature units to return"
    )


class QueryDatabaseArgs(BaseModel):
    table: str = Field(description="Table name to query")
    limit: int = Field(default=10, ge=1, le=100, description="Max rows to return")


# ---------------------------------------------------------------------------
# 2. Anthropic tool format:
#      { "name", "description", "input_schema": <JSON Schema> }
# ---------------------------------------------------------------------------
def to_anthropic_tool(name: str, description: str, args_model: type[BaseModel]) -> dict[str, Any]:
    return {
        "name": name,
        "description": description,
        "input_schema": args_model.model_json_schema(),
    }


# ---------------------------------------------------------------------------
# 3. OpenAI tool format:
#      { "type": "function", "function": { "name", "description", "parameters": <JSON Schema> } }
# ---------------------------------------------------------------------------
def to_openai_tool(name: str, description: str, args_model: type[BaseModel]) -> dict[str, Any]:
    return {
        "type": "function",
        "function": {
            "name": name,
            "description": description,
            "parameters": args_model.model_json_schema(),
        },
    }


if __name__ == "__main__":
    weather_anthropic = to_anthropic_tool(
        "get_weather", "Look up the current weather for a city.", GetWeatherArgs
    )
    weather_openai = to_openai_tool(
        "get_weather", "Look up the current weather for a city.", GetWeatherArgs
    )

    print("=== Anthropic tool definition ===")
    print(json.dumps(weather_anthropic, indent=2))

    print("\n=== OpenAI tool definition ===")
    print(json.dumps(weather_openai, indent=2))

    print("\n=== Same idea, different tool (database query, Anthropic) ===")
    print(json.dumps(
        to_anthropic_tool("query_database", "Run a read-only query.", QueryDatabaseArgs),
        indent=2,
    ))

    print("\nNotice: the inner JSON Schema is IDENTICAL; only the envelope differs.")
    print("This is why you define Pydantic models once and adapt per provider.")
