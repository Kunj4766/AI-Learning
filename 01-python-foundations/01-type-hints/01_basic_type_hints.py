"""
01_basic_type_hints.py
=======================
The essential type hints you will see in every AI codebase.

Run it:  python 01_basic_type_hints.py

Remember: Python does NOT enforce these at runtime. They are for humans and
tools (Pylance, mypy). Pydantic is the one library that turns them into real
validation -- you'll see that in the next folder.
"""

from __future__ import annotations  # lets us write modern hints on older runtimes


# ---------------------------------------------------------------------------
# 1. Variable annotations
# ---------------------------------------------------------------------------
model_name: str = "claude-sonnet"
max_tokens: int = 1024
temperature: float = 0.7
streaming: bool = True

# ---------------------------------------------------------------------------
# 2. Function annotations: arguments and return type
# ---------------------------------------------------------------------------


def greet(name: str) -> str:
    """Takes a str, returns a str."""
    return f"Hello, {name}!"


def add(a: int, b: int) -> int:
    return a + b


def log_message(text: str) -> None:
    """`-> None` means the function returns nothing useful (just side effects)."""
    print(f"[log] {text}")


# ---------------------------------------------------------------------------
# 3. Container types: list, dict, tuple, set
#    Since Python 3.9 you can use the built-in generics directly.
# ---------------------------------------------------------------------------


def total_tokens(counts: list[int]) -> int:
    """A list of ints in, one int out."""
    return sum(counts)


def build_headers(api_key: str) -> dict[str, str]:
    """dict[KeyType, ValueType]."""
    return {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}


def coordinates() -> tuple[float, float]:
    """A fixed-size tuple of two floats."""
    return (12.34, 56.78)


def unique_words(text: str) -> set[str]:
    return set(text.lower().split())


# ---------------------------------------------------------------------------
# 4. A realistic AI-flavored example
# ---------------------------------------------------------------------------


def format_chat(messages: list[dict[str, str]]) -> str:
    """
    messages looks like:
        [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]
    Returns a single readable transcript string.
    """
    lines: list[str] = []
    for msg in messages:
        lines.append(f"{msg['role'].upper()}: {msg['content']}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(greet("AI engineer"))
    print("add:", add(2, 3))
    log_message("system started")
    print("total tokens:", total_tokens([10, 20, 30]))
    print("headers:", build_headers("sk-demo-123"))
    print("coords:", coordinates())
    print("unique:", unique_words("the cat sat on the mat"))

    conversation = [
        {"role": "user", "content": "What is an embedding?"},
        {"role": "assistant", "content": "A vector representation of meaning."},
    ]
    print("\n--- transcript ---")
    print(format_chat(conversation))
