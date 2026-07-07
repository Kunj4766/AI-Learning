"""
02_advanced_type_hints.py
=========================
The type hints that show up constantly in AI SDKs: Optional, Union / |,
Literal, TypedDict, generics (TypeVar), and Protocol (structural typing).

Run it:  python 02_advanced_type_hints.py
"""

from __future__ import annotations

from typing import Literal, Optional, Protocol, TypedDict, TypeVar


# ---------------------------------------------------------------------------
# 1. Optional / None
#    Optional[str] is the same as `str | None`. Use it when a value can be missing.
# ---------------------------------------------------------------------------


def find_system_prompt(prompt: Optional[str] = None) -> str:
    # modern equivalent:  prompt: str | None = None
    if prompt is None:
        return "You are a helpful assistant."
    return prompt


# ---------------------------------------------------------------------------
# 2. Union types with the | operator (Python 3.10+)
#    "This can be one of several types."
# ---------------------------------------------------------------------------


def to_text(value: str | int | float) -> str:
    return str(value)


# ---------------------------------------------------------------------------
# 3. Literal: restrict a value to a fixed set of choices.
#    Extremely common for roles, model names, and modes.
# ---------------------------------------------------------------------------

Role = Literal["system", "user", "assistant", "tool"]


def make_message(role: Role, content: str) -> dict[str, str]:
    # If you pass role="admin", Pylance flags it -- only the 4 literals are allowed.
    return {"role": role, "content": content}


# ---------------------------------------------------------------------------
# 4. TypedDict: a dict with a known set of keys and value types.
#    Lighter than a class; great for JSON-shaped data.
# ---------------------------------------------------------------------------


class ChatMessage(TypedDict):
    role: Role
    content: str


def transcript(messages: list[ChatMessage]) -> str:
    return "\n".join(f"{m['role']}: {m['content']}" for m in messages)


# ---------------------------------------------------------------------------
# 5. Generics with TypeVar: write ONE function that works for any type
#    while preserving that type in the return.
# ---------------------------------------------------------------------------

T = TypeVar("T")


def first(items: list[T]) -> T:
    """Return the first element; the return type matches the list's element type."""
    return items[0]


# ---------------------------------------------------------------------------
# 6. Protocol: "structural typing" / duck typing with a contract.
#    Anything with a matching method satisfies the Protocol -- no inheritance needed.
# ---------------------------------------------------------------------------


class SupportsComplete(Protocol):
    def complete(self, prompt: str) -> str: ...


class FakeLLM:
    def complete(self, prompt: str) -> str:
        return f"(fake answer to: {prompt})"


def ask(model: SupportsComplete, prompt: str) -> str:
    """Accepts ANY object that has a .complete(str) -> str method."""
    return model.complete(prompt)


if __name__ == "__main__":
    print(find_system_prompt())
    print(find_system_prompt("You are a Python tutor."))
    print(to_text(42), to_text(3.14), to_text("hi"))

    msgs: list[ChatMessage] = [
        {"role": "user", "content": "Define 'token'."},
        {"role": "assistant", "content": "A chunk of text an LLM processes."},
    ]
    print("\n--- transcript ---")
    print(transcript(msgs))

    print("\nfirst of ints:", first([10, 20, 30]))      # inferred as int
    print("first of strs:", first(["a", "b", "c"]))     # inferred as str

    print("\nask FakeLLM:", ask(FakeLLM(), "Why is the sky blue?"))
