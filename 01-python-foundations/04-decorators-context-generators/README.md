# Decorators, Context Managers, Generators

> Read: Real Python's dedicated tutorials — "Real Python decorators",
> "Real Python context managers", "Real Python generators".

These three patterns appear constantly in FastAPI, the LLM SDKs, and streaming code.

## Why AI engineers care

| Pattern | Real AI use |
| --- | --- |
| **Decorator** | Retry-on-failure, timing/logging, FastAPI routes (`@app.get`), auth guards |
| **Context manager** | Open/close HTTP sessions & DB connections, `with` blocks, timers |
| **Generator** | **Streaming tokens** from an LLM one chunk at a time (`yield`) |

## Files

1. [`01_decorators_retry.py`](01_decorators_retry.py) — build a retry decorator with exponential backoff (you'll reuse this idea in the capstone).
2. [`02_context_manager_timer.py`](02_context_manager_timer.py) — a timer context manager two ways (class + `@contextmanager`).
3. [`03_generators_streaming.py`](03_generators_streaming.py) — generators that `yield` chunks of text, simulating streaming.

## Run

```powershell
python 01_decorators_retry.py
python 02_context_manager_timer.py
python 03_generators_streaming.py
```

## Practice

- Extend the retry decorator to accept a list of exception types to retry on.
- Write a context manager that opens a file and guarantees it closes even on error.
- Turn `03`'s generator into an **async generator** (`async def` + `yield`) — this
  is exactly the shape of `stream` responses from the Anthropic/OpenAI SDKs.
