"""
04_chat_and_toolcall.py
=======================
The roadmap exercise: build a ChatMessage model and a ToolCall model, then
practice model_validate with messy dict inputs -- exactly the shapes you get
back from LLM APIs.

Run it:  python 04_chat_and_toolcall.py
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal
from uuid import uuid4

from pydantic import BaseModel, Field, ValidationError, field_validator

Role = Literal["system", "user", "assistant", "tool"]


# ---------------------------------------------------------------------------
# ChatMessage: one turn in a conversation.
# ---------------------------------------------------------------------------
class ChatMessage(BaseModel):
    role: Role
    content: str
    # default_factory generates a fresh value per instance (don't share mutable defaults!)
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    @field_validator("content")
    @classmethod
    def content_not_blank(cls, value: str) -> str:
        cleaned = value.strip()
        if not cleaned:
            raise ValueError("message content cannot be empty")
        return cleaned


# ---------------------------------------------------------------------------
# ToolCall: what an LLM emits when it wants to call a function/tool.
# The `arguments` are free-form JSON, so we type them as dict[str, Any].
# ---------------------------------------------------------------------------
class ToolCall(BaseModel):
    id: str = Field(default_factory=lambda: f"call_{uuid4().hex[:8]}")
    name: str
    arguments: dict[str, Any]

    @field_validator("name")
    @classmethod
    def name_is_identifier(cls, value: str) -> str:
        if not value.isidentifier():
            raise ValueError(f"'{value}' is not a valid tool/function name")
        return value


if __name__ == "__main__":
    # --- Clean input ------------------------------------------------------
    msg = ChatMessage.model_validate({"role": "user", "content": "  What's the weather?  "})
    print("chat message:", msg.model_dump())
    print("content was trimmed:", repr(msg.content))

    # --- Messy input Pydantic still handles -------------------------------
    # `role` provided as an odd-cased string that IS a valid literal after we normalize?
    # Literal is exact, so "User" would fail. Show the failure and a fix.
    print("\n--- invalid role ('User' with capital U) ---")
    try:
        ChatMessage.model_validate({"role": "User", "content": "hi"})
    except ValidationError as exc:
        print(exc)

    # --- A tool call as an LLM would return it ----------------------------
    tool_raw = {
        "name": "get_weather",
        "arguments": {"city": "Berlin", "units": "celsius"},
    }
    call = ToolCall.model_validate(tool_raw)
    print("\ntool call:", call.model_dump())
    print("auto-generated id:", call.id)

    # --- Invalid tool name ------------------------------------------------
    print("\n--- invalid tool name ('get weather' has a space) ---")
    try:
        ToolCall.model_validate({"name": "get weather", "arguments": {}})
    except ValidationError as exc:
        print(exc)

    # --- Build a small conversation --------------------------------------
    conversation = [
        ChatMessage(role="system", content="You are a weather bot."),
        ChatMessage(role="user", content="Weather in Berlin?"),
        ChatMessage(role="assistant", content="Let me check."),
    ]
    print("\n--- conversation as JSON ---")
    for m in conversation:
        print(m.model_dump_json())
