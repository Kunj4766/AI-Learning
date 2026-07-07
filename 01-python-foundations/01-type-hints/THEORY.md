# Type Hints — Theory Deep Dive

## 1. What problem do type hints solve?

Python is **dynamically typed**: a variable's type is determined at runtime, and
the same variable can hold a string now and an integer later. This flexibility is
great for quick scripts but becomes dangerous in large codebases:

- You can't tell what a function expects just by looking at its signature.
- Bugs (passing the wrong type) are only discovered when the code actually runs
  that line — sometimes in production.
- Editors can't reliably autocomplete because they don't know the types.

**Type hints** (PEP 484, introduced in Python 3.5) are optional annotations that
declare the *intended* type of variables, parameters, and return values. They are
a contract expressed in code.

## 2. The most important thing to understand

> **Python does not enforce type hints at runtime.**

This code runs without error even though it "violates" the hint:

```python
def add(a: int, b: int) -> int:
    return a + b

add("hello", "world")   # returns "helloworld" — no error!
```

Hints are for **humans** and **static analysis tools**, not the interpreter. Two
tools consume them:

1. **Type checkers** — `mypy`, or Pyright (which powers VS Code's **Pylance**).
   They read your code *without running it* and flag mismatches with red squiggles.
2. **Runtime libraries** — a small number of libraries deliberately *read* the
   hints and enforce them. **Pydantic** is the big one, and it's why type hints
   are the prerequisite for the next topic.

## 3. The mental model: annotations are just metadata

When you write `x: int = 5`, Python stores the annotation in a special dict
(`__annotations__`) but otherwise treats `x` as a normal variable. You can even
inspect them:

```python
def greet(name: str) -> str: ...
print(greet.__annotations__)   # {'name': <class 'str'>, 'return': <class 'str'>}
```

This "hints are data" design is what lets frameworks like FastAPI and Pydantic do
their magic — they introspect your annotations to generate validation and docs.

## 4. Categories of hints you must know

### Simple / scalar types
`int`, `float`, `str`, `bool`, `bytes`, `None`.

### Container types (generics)
A container hint has two parts: the container and the element type(s).

```python
list[int]              # a list of ints
dict[str, float]       # keys are str, values are float
tuple[int, str, bool]  # a FIXED-size tuple of exactly these 3 types
tuple[int, ...]        # a variable-length tuple of ints
set[str]               # a set of strings
```

Before Python 3.9 you had to import capitalized versions from `typing`
(`List`, `Dict`). Modern code uses the lowercase built-ins.

### Optional / None
A value that might be absent:

```python
Optional[str]    # same as  str | None
str | None       # modern union syntax (Python 3.10+)
```

`Optional[X]` does **not** mean "optional argument." It means "the type is `X`
*or* `None`." A common beginner confusion.

### Union types
"One of several types":

```python
int | str | float    # 3.10+ syntax
Union[int, str]       # older syntax from typing
```

### Literal
Restrict a value to a *specific set of constant values* — extremely common for
roles, modes, and model names:

```python
Role = Literal["system", "user", "assistant"]
```

A checker will reject `Role = "admin"` because it isn't one of the three literals.

### TypedDict
A dictionary whose keys and value-types are known ahead of time. Lighter than a
class, and perfect for JSON-shaped data:

```python
class ChatMessage(TypedDict):
    role: str
    content: str
```

### Callable
Describes a function's shape (its parameter types and return type):

```python
Callable[[int, int], int]   # takes two ints, returns an int
```

### Any
The escape hatch — "I'm opting out of type checking here." Use sparingly; overusing
`Any` defeats the purpose of hints.

## 5. Advanced concepts (worth understanding, not memorizing)

### Generics with TypeVar
A `TypeVar` is a placeholder that lets one function work for *any* type while
preserving the relationship between input and output:

```python
T = TypeVar("T")
def first(items: list[T]) -> T: ...
```

If you call `first([1, 2, 3])` the checker knows the result is an `int`; call
`first(["a"])` and it knows it's a `str`. Without `TypeVar` you'd lose that
information (it would just be "some element").

### Protocol (structural typing / "duck typing with a contract")
Normally, to satisfy a type you must *inherit* from it (nominal typing). A
`Protocol` says: "any object that *has these methods* qualifies, regardless of its
class." This matches Python's duck-typing philosophy:

```python
class SupportsComplete(Protocol):
    def complete(self, prompt: str) -> str: ...
```

Any object with a matching `complete` method is accepted — no inheritance needed.
This is how you write flexible code that works with multiple LLM providers.

### Forward references and `from __future__ import annotations`
Sometimes you reference a type before it's defined (e.g. a method returning its own
class). Putting `from __future__ import annotations` at the top of a file turns all
annotations into strings that are only evaluated when needed, which avoids these
ordering problems and lets you use modern syntax on older Python versions.

## 6. Why this matters specifically for AI engineering

- The **Anthropic and OpenAI SDKs** are fully typed — your editor tells you exactly
  what each method returns.
- **FastAPI** reads your hints to validate requests and generate API docs.
- **Pydantic** turns your hints into runtime validation for LLM inputs/outputs.
- **Tool/function calling** schemas are generated from typed models.

Type hints are not academic polish here — they are the mechanism the whole
ecosystem is built on.

## 7. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| "Hints make Python run faster." | No — they're ignored at runtime; zero speed change. |
| "`Optional[str]` means the argument is optional." | It means the *type* is `str | None`. Optionality of an argument comes from a default value. |
| "If I add hints, wrong types will crash." | Only if a library like Pydantic enforces them. Plain Python won't. |
| "I should annotate everything, everywhere." | Annotate public function signatures and data models. Local variables usually infer fine. |
| Using `list` instead of `list[int]` | `list` alone means "list of anything" — you lose the benefit. |

## 8. How to practice the theory

1. Turn on Pylance's type checking in VS Code (`"python.analysis.typeCheckingMode": "basic"`).
2. Write a function with hints, then deliberately pass the wrong type and watch the
   squiggle appear — *without* running the code.
3. Inspect `__annotations__` on one of your functions to see hints are just data.
