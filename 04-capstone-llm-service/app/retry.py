"""
retry.py -- async retry with exponential backoff and jitter.

This is the async cousin of the decorator you built in module 01. LLM/network
calls fail transiently (rate limits: 429, server errors: 5xx). Retrying with an
exponentially growing delay is the standard, well-behaved way to handle that.

Backoff schedule for base_delay=0.5:
    attempt 1 fails -> wait ~0.5s
    attempt 2 fails -> wait ~1.0s
    attempt 3 fails -> wait ~2.0s
Jitter (a small random amount) prevents many clients retrying in lockstep.
"""

from __future__ import annotations

import asyncio
import functools
import random
from typing import Awaitable, Callable, TypeVar

T = TypeVar("T")


def async_retry(
    max_attempts: int = 4,
    base_delay: float = 0.5,
    exceptions: tuple[type[Exception], ...] = (Exception,),
) -> Callable[[Callable[..., Awaitable[T]]], Callable[..., Awaitable[T]]]:
    """Decorator: retry an async function with exponential backoff + jitter."""

    def decorator(func: Callable[..., Awaitable[T]]) -> Callable[..., Awaitable[T]]:
        @functools.wraps(func)
        async def wrapper(*args: object, **kwargs: object) -> T:
            last_error: Exception | None = None
            for attempt in range(1, max_attempts + 1):
                try:
                    return await func(*args, **kwargs)
                except exceptions as exc:
                    last_error = exc
                    if attempt == max_attempts:
                        break
                    delay = base_delay * (2 ** (attempt - 1))
                    delay += random.uniform(0, base_delay)  # jitter
                    print(f"[retry] attempt {attempt} failed ({exc!r}); "
                          f"retrying in {delay:.2f}s")
                    await asyncio.sleep(delay)  # non-blocking wait
            assert last_error is not None
            raise last_error

        return wrapper

    return decorator
