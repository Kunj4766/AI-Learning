# Type Hints

> Read alongside: https://docs.python.org/3/library/typing.html (just the basics)

Type hints are annotations that tell readers (and tools like Pylance/mypy) what
type a variable, argument, or return value is expected to be. **Python does not
enforce them at runtime** — they're for humans and static analyzers. Pydantic is
the exception: it *reads* your type hints and enforces them.

## Why AI engineers care

- The OpenAI/Anthropic SDKs, FastAPI, and Pydantic are all fully typed.
- Your editor autocompletes and catches bugs before you run code.
- Pydantic turns a type hint like `age: int` into an actual runtime validation.

## Files

1. [`01_basic_type_hints.py`](01_basic_type_hints.py) — variables, functions, the core containers.
2. [`02_advanced_type_hints.py`](02_advanced_type_hints.py) — `Optional`, `Union`/`|`, `Literal`, `TypedDict`, generics, `Protocol`.

## Run

```powershell
python 01_basic_type_hints.py
python 02_advanced_type_hints.py
```

## Practice

- Add type hints to a function that takes a list of chat messages (each a dict
  with `role` and `content`) and returns the concatenated text.
- Try breaking a hint (pass a `str` where an `int` is annotated) and confirm
  Python still runs it — then see Pylance underline it in VS Code.
