"""
03_validators.py
=================
Custom validation logic with:
  - @field_validator : validate/transform a single field
  - @model_validator : validate across multiple fields (whole object)

Run it:  python 03_validators.py
"""

from __future__ import annotations

from pydantic import BaseModel, Field, ValidationError, field_validator, model_validator


class SignupForm(BaseModel):
    username: str
    email: str
    password: str
    password_confirm: str
    temperature: float = Field(default=0.7)

    # ---- field_validator: runs for ONE field -----------------------------
    @field_validator("username")
    @classmethod
    def username_no_spaces(cls, value: str) -> str:
        if " " in value:
            raise ValueError("username must not contain spaces")
        return value.lower()  # you can also TRANSFORM the value

    @field_validator("email")
    @classmethod
    def email_must_have_at(cls, value: str) -> str:
        if "@" not in value:
            raise ValueError("not a valid email address")
        return value

    @field_validator("temperature")
    @classmethod
    def clamp_temperature(cls, value: float) -> float:
        # Instead of erroring, gently clamp into range.
        return max(0.0, min(2.0, value))

    # ---- model_validator: runs AFTER all fields, sees the whole object ----
    @model_validator(mode="after")
    def passwords_match(self) -> "SignupForm":
        if self.password != self.password_confirm:
            raise ValueError("passwords do not match")
        return self


if __name__ == "__main__":
    ok = SignupForm(
        username="Ada_Lovelace",
        email="ada@example.com",
        password="secret123",
        password_confirm="secret123",
        temperature=9.0,  # will be clamped to 2.0
    )
    print("valid:", ok.model_dump())
    print("username lowercased:", ok.username)
    print("temperature clamped:", ok.temperature)

    print("\n--- field error (bad email) ---")
    try:
        SignupForm(username="x", email="bad", password="a", password_confirm="a")
    except ValidationError as exc:
        print(exc)

    print("\n--- model error (password mismatch) ---")
    try:
        SignupForm(username="x", email="x@x.com", password="a", password_confirm="b")
    except ValidationError as exc:
        print(exc)
