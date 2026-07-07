"""
01_models.py
============
Pydantic basics: define a model, validate messy input, serialize output.

Run it:  python 01_models.py

Key idea: Pydantic reads your type hints and ENFORCES them at runtime, unlike
plain type hints. It also *coerces* compatible types (e.g. the string "30" -> 30).
"""

from __future__ import annotations

from pydantic import BaseModel, ValidationError


# ---------------------------------------------------------------------------
# 1. A model is just a class that inherits from BaseModel.
# ---------------------------------------------------------------------------
class User(BaseModel):
    id: int
    name: str
    email: str
    is_active: bool = True  # a default makes the field optional


if __name__ == "__main__":
    # -- Create directly with keyword args --------------------------------
    u = User(id=1, name="Ada", email="ada@example.com")
    print("object:", u)
    print("name field:", u.name)

    # -- model_validate: parse a dict (this is what FastAPI does with JSON) --
    raw = {"id": "42", "name": "Grace", "email": "grace@example.com", "is_active": "false"}
    #             ^str          ^ note the messy types coming in
    parsed = User.model_validate(raw)
    print("\nafter model_validate:", parsed)
    print("id is now an int:", type(parsed.id).__name__, parsed.id)
    print("is_active coerced to bool:", parsed.is_active)

    # -- Serialize back out -----------------------------------------------
    print("\nmodel_dump (dict):", parsed.model_dump())
    print("model_dump_json (str):", parsed.model_dump_json())

    # -- Validation errors are structured and readable --------------------
    print("\n--- triggering a validation error ---")
    try:
        User.model_validate({"id": "not-a-number", "name": "X", "email": "x@x.com"})
    except ValidationError as exc:
        # This is the exact error shape FastAPI returns to API clients.
        print(exc)


# ---------------------------------------------------------------------------
# 2. Nested models: models can contain other models.
# ---------------------------------------------------------------------------
class Address(BaseModel):
    city: str
    country: str


class Company(BaseModel):
    name: str
    address: Address          # nested model
    employees: list[User]     # list of models


def _nested_demo() -> None:
    data = {
        "name": "Acme AI",
        "address": {"city": "Berlin", "country": "DE"},
        "employees": [
            {"id": 1, "name": "Ada", "email": "ada@acme.ai"},
            {"id": 2, "name": "Alan", "email": "alan@acme.ai"},
        ],
    }
    company = Company.model_validate(data)
    print("\n--- nested model ---")
    print("city:", company.address.city)
    print("first employee:", company.employees[0].name)


if __name__ == "__main__":
    _nested_demo()
