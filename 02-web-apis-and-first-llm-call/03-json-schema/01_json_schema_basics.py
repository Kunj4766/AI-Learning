"""
01_json_schema_basics.py
========================
Write a JSON Schema by hand, validate data against it (with a tiny hand-rolled
checker so there's no extra dependency), then see how Pydantic GENERATES the
same kind of schema from a model automatically.

Run it:  python 01_json_schema_basics.py
"""

from __future__ import annotations

import json
from typing import Any, Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# A hand-written JSON Schema describing a "weather lookup" argument object.
# ---------------------------------------------------------------------------
WEATHER_SCHEMA: dict[str, Any] = {
    "type": "object",
    "properties": {
        "city": {"type": "string", "description": "City to look up"},
        "units": {
            "type": "string",
            "enum": ["celsius", "fahrenheit"],
            "description": "Temperature units",
        },
    },
    "required": ["city"],
    "additionalProperties": False,
}


def validate_minimal(schema: dict[str, Any], data: dict[str, Any]) -> list[str]:
    """
    A DELIBERATELY tiny validator to build intuition (NOT production-grade).
    In real code use the `jsonschema` library or let Pydantic validate.
    """
    errors: list[str] = []
    props = schema.get("properties", {})

    # required
    for key in schema.get("required", []):
        if key not in data:
            errors.append(f"missing required field '{key}'")

    # type + enum checks
    type_map = {"string": str, "integer": int, "number": (int, float), "boolean": bool}
    for key, value in data.items():
        if key not in props:
            if not schema.get("additionalProperties", True):
                errors.append(f"unexpected field '{key}'")
            continue
        spec = props[key]
        expected = type_map.get(spec.get("type"))
        if expected and not isinstance(value, expected):
            errors.append(f"'{key}' should be {spec['type']}")
        if "enum" in spec and value not in spec["enum"]:
            errors.append(f"'{key}' must be one of {spec['enum']}")
    return errors


# ---------------------------------------------------------------------------
# The Pydantic way: define a model, get the schema for free.
# ---------------------------------------------------------------------------
class WeatherArgs(BaseModel):
    city: str = Field(description="City to look up")
    units: Literal["celsius", "fahrenheit"] = Field(default="celsius", description="Units")


if __name__ == "__main__":
    print("=== Hand-written schema validation ===")
    print("valid:", validate_minimal(WEATHER_SCHEMA, {"city": "Berlin", "units": "celsius"}))
    print("bad units:", validate_minimal(WEATHER_SCHEMA, {"city": "Berlin", "units": "kelvin"}))
    print("missing city:", validate_minimal(WEATHER_SCHEMA, {"units": "celsius"}))

    print("\n=== Pydantic-generated schema (identical idea, zero effort) ===")
    print(json.dumps(WeatherArgs.model_json_schema(), indent=2))
