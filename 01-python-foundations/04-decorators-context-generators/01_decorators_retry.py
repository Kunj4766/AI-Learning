"""
01_decorators_retry.py
======================
A decorator wraps a function to add behavior WITHOUT changing its code.
Here we build a retry decorator with exponential backoff -- the exact pattern
you'll use for flaky LLM/network calls in the capstone project.

Run it:  python 01_decorators_retry.py
"""

from __future__ import annotations

import functools
import random
import time
from typing import Callable, TypeVar

T = TypeVar("T")


# ---------------------------------------------------------------------------
# A decorator that TAKES ARGUMENTS is a function that returns a decorator.
# Three layers:  retry(...) -> decorator(func) -> wrapper(*args, **kwargs)
# ---------------------------------------------------------------------------
def retry(
    max_attempts: int = 3,
    base_delay: float = 0.5,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[..., T]], Callable[..., T]]:
    """Retry a function up to `max_attempts` times with exponential backoff."""

    def decorator(func: Callable[..., T]) -> Callable[..., T]:
        @functools.wraps(func)  # preserves func.__name__, __doc__, etc.
        def wrapper(*args: object, **kwargs: object) -> T:
            last_error: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return func(*args, **kwargs)
                except exceptions as exc:
                    last_error = exc
                    if attempt == max_attempts:
                        break
                    # Exponential backoff: 0.5s, 1s, 2s, 4s ...
                    delay = base_delay * (2 ** (attempt - 1))
                    print(f"  attempt {attempt} failed ({exc}); retrying in {delay:.1f}s")
                    time.sleep(delay)
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator


# ---------------------------------------------------------------------------
# A flaky function that fails ~60% of the time, to exercise the decorator.
# ---------------------------------------------------------------------------
@retry(max_attempts=5, base_delay=0.2, exceptions=(ConnectionError,))
def call_flaky_api(prompt: str) -> str:
    if random.random() < 0.6:
        raise ConnectionError("temporary network glitch")
    return f"SUCCESS: response to {prompt!r}"


# ---------------------------------------------------------------------------
# A simpler decorator with no arguments: log calls and timing.
# ---------------------------------------------------------------------------
def log_calls(func: Callable[..., T]) -> Callable[..., T]:
    @functools.wraps(func)
    def wrapper(*args: object, **kwargs: object) -> T:
        start = time.perf_counter()
        print(f"-> calling {func.__name__}{args}")
        result = func(*args, **kwargs)
        print(f"<- {func.__name__} returned in {time.perf_counter() - start:.3f}s")
        return result

    return wrapper


@log_calls
def add(a: int, b: int) -> int:
    return a + b


if __name__ == "__main__":
    random.seed(1)  # make the demo reproducible
    print("--- retry decorator ---")
    print(call_flaky_api("summarize this text"))

    print("\n--- logging decorator ---")
    add(3, 4)
