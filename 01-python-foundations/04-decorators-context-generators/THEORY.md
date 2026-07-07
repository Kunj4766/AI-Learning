# Decorators, Context Managers, Generators — Theory Deep Dive

These three patterns share a theme: they let you **wrap** or **control** behavior
cleanly. They appear everywhere in FastAPI, the LLM SDKs, and streaming code.

---

## Part A — Decorators

### 1. The foundational idea: functions are objects

In Python, functions are **first-class objects**. You can assign them to variables,
pass them as arguments, return them from other functions, and store them in lists.
This is the whole basis of decorators.

```python
def shout(text): return text.upper()
f = shout          # assign a function to a variable
f("hi")            # "HI"
```

### 2. What a decorator actually is

A **decorator** is a function that takes a function and returns a *new* function
that usually adds behavior around the original. The `@` syntax is pure sugar:

```python
@my_decorator
def greet(): ...

# is EXACTLY equivalent to:
def greet(): ...
greet = my_decorator(greet)
```

So `@my_decorator` just means "pass `greet` through `my_decorator` and rebind the
name `greet` to the result."

### 3. The wrapper pattern

The returned function is usually a nested `wrapper` that calls the original in the
middle and does extra work before/after:

```python
def log_calls(func):
    def wrapper(*args, **kwargs):
        print("before")
        result = func(*args, **kwargs)   # call the real function
        print("after")
        return result
    return wrapper
```

`*args, **kwargs` let the wrapper accept *any* arguments and forward them, so the
decorator works on functions of any signature.

### 4. Decorators that take arguments (three layers)

To parameterize a decorator (e.g. `@retry(max_attempts=3)`), you add an outer layer
— a function that *returns* a decorator:

```
retry(max_attempts=3)   →  returns decorator
    decorator(func)     →  returns wrapper
        wrapper(*a,**k) →  runs func with retry logic
```

This three-level nesting is confusing at first but is a fixed, recognizable shape.

### 5. `functools.wraps` — don't forget it

Wrapping a function replaces its identity: `greet.__name__` would become `"wrapper"`
and its docstring would be lost. `@functools.wraps(func)` copies the original's
metadata onto the wrapper so debugging, docs, and introspection still work. Always
use it.

### 6. Why AI engineers care

- **Retry with backoff** for flaky network/LLM calls (you build this in the exercise
  and reuse it in the capstone).
- **FastAPI routes** are decorators: `@app.get("/")`, `@app.post("/chat")`.
- **Timing/logging/metrics** wrappers around expensive calls.
- **Caching** (`@functools.lru_cache`) to avoid repeat work.
- **Auth guards** that check credentials before running an endpoint.

---

## Part B — Context Managers

### 1. The problem: guaranteed cleanup

Some resources must be released no matter what: files must be closed, network
sessions shut down, database connections returned to the pool, locks released. If an
exception happens midway, naive code leaks the resource.

### 2. The `with` statement

A **context manager** guarantees setup and teardown around a block:

```python
with open("file.txt") as f:
    data = f.read()
# f is AUTOMATICALLY closed here — even if read() raised an exception
```

The cleanup runs on *both* normal exit and exceptional exit. This is safer and
cleaner than manual `try/finally`.

### 3. Two ways to write one

**Class protocol** — implement `__enter__` and `__exit__`:

- `__enter__` runs at the start of the `with` block; its return value is what `as`
  binds to.
- `__exit__(exc_type, exc_value, traceback)` runs at the end, *always*. It receives
  info about any exception. Returning `True` **suppresses** the exception; returning
  `False`/`None` lets it propagate (the usual choice).

**`@contextmanager` decorator** — write a generator with a single `yield`:

```python
@contextmanager
def timer():
    start = time.perf_counter()      # setup (like __enter__)
    try:
        yield                        # the 'with' body runs here
    finally:
        print(time.perf_counter() - start)   # cleanup (like __exit__)
```

Everything before `yield` is setup; the yielded value is the `as` value; the
`finally` block is guaranteed cleanup. This is less boilerplate than a class.

### 4. Why AI engineers care

- HTTP clients (`with httpx.Client() as client:`) and sessions open/close cleanly.
- Database connections and cursors are managed with `with`.
- Timers and profilers around LLM calls.
- The async variant `async with` manages async resources (an `aiohttp` session, a
  streaming response) — same concept, but setup/teardown can `await`.

---

## Part C — Generators

### 1. The problem: not everything fits in memory (or time)

Building a giant list of a million items uses a lot of memory. And for streaming,
you don't *have* the whole result yet — tokens arrive one at a time. Generators
solve both: they produce values **lazily, one at a time, on demand**.

### 2. What `yield` does

A function containing `yield` is a **generator function**. Calling it returns a
**generator object** without running any code. Each time you ask for the next value
(via a `for` loop or `next()`):

1. The function runs until it hits `yield`.
2. It hands back the yielded value and **pauses**, freezing all its local state.
3. On the next request it *resumes* exactly where it paused.

```python
def count_up(n):
    i = 1
    while i <= n:
        yield i     # pause here, return i
        i += 1
```

This pause/resume is the same underlying machinery that powers `async`/`await`.

### 3. Lazy evaluation and memory efficiency

A generator holds only its current state, not the whole sequence. `sum(x*x for x in
range(10_000_000))` uses roughly constant memory because values are produced and
consumed one at a time, never all stored at once.

### 4. Generators ARE streaming

This is the direct link to LLMs. When a model streams a response, tokens/chunks
arrive incrementally. You process each as it comes rather than waiting for the full
answer:

```python
for chunk in stream_response(text):
    print(chunk, end="")     # appears piece by piece
```

The **async generator** (`async def` + `yield`, iterated with `async for`) is the
*exact* interface the Anthropic and OpenAI streaming SDKs expose. Understanding
generators is understanding streaming.

### 5. Generators vs. lists (when to use which)

| Use a list when… | Use a generator when… |
| --- | --- |
| You need the whole thing at once | You process items one at a time |
| You'll iterate multiple times | You iterate once |
| The data is small | The data is large or infinite |
| You need indexing/`len()` | You're streaming/piping |

Note: a generator is **single-use** — once exhausted, you must create a new one to
iterate again.

---

## Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Forgetting `functools.wraps` in a decorator | The wrapped function loses its name/docstring. |
| Thinking `with` is only for files | It works for any resource with setup/teardown. |
| Returning `True` from `__exit__` by accident | It silently swallows exceptions — a nasty bug. |
| Iterating a generator twice | It's exhausted after one pass; recreate it. |
| Building a huge list when you only iterate once | Wastes memory; a generator is better. |

## How to practice the theory

1. Rewrite the retry decorator both with and without `functools.wraps` and inspect
   `func.__name__` to see the difference.
2. Add a `raise` inside a `with timer():` block and confirm the timer still prints
   (cleanup runs on exceptions).
3. Convert the streaming generator to an `async def` generator and consume it with
   `async for` — you've just built the LLM streaming interface.
