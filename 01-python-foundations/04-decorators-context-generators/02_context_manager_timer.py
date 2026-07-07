"""
02_context_manager_timer.py
===========================
A context manager runs setup code on `with` entry and cleanup on exit --
even if an exception happens. This is how HTTP sessions and DB connections
are safely opened and closed.

We build a Timer two ways:
  1. As a class with __enter__ / __exit__
  2. With the @contextmanager decorator (less boilerplate)

Run it:  python 02_context_manager_timer.py
"""

from __future__ import annotations

import time
from contextlib import contextmanager
from types import TracebackType
from typing import Iterator


# ---------------------------------------------------------------------------
# Approach 1: the class protocol.
#   __enter__  -> runs at `with` start; its return value is bound via `as`
#   __exit__   -> runs at `with` end (always, even on exception)
# ---------------------------------------------------------------------------
class Timer:
    def __init__(self, label: str = "block") -> None:
        self.label = label
        self.elapsed: float = 0.0

    def __enter__(self) -> "Timer":
        self._start = time.perf_counter()
        return self  # this is what `with Timer() as t` binds to `t`

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc_value: BaseException | None,
        traceback: TracebackType | None,
    ) -> bool:
        self.elapsed = time.perf_counter() - self._start
        print(f"[{self.label}] took {self.elapsed:.3f}s")
        # Return False (or None) to let any exception propagate.
        # Return True only if you deliberately want to SUPPRESS the exception.
        return False


# ---------------------------------------------------------------------------
# Approach 2: @contextmanager -- write it as a generator.
#   Everything before `yield` = setup (__enter__)
#   The yielded value = the `as` value
#   Everything after `yield` (in finally) = cleanup (__exit__)
# ---------------------------------------------------------------------------
@contextmanager
def timer(label: str = "block") -> Iterator[None]:
    start = time.perf_counter()
    try:
        yield  # control passes to the `with` body here
    finally:
        # `finally` guarantees cleanup runs even if the body raises.
        print(f"[{label}] took {time.perf_counter() - start:.3f}s")


if __name__ == "__main__":
    print("--- class-based Timer ---")
    with Timer("work") as t:
        total = sum(i * i for i in range(1_000_000))
    print("result:", total, "| stored elapsed:", round(t.elapsed, 3))

    print("\n--- @contextmanager timer ---")
    with timer("sleep-demo"):
        time.sleep(0.25)

    print("\n--- cleanup still runs on error ---")
    try:
        with timer("will-fail"):
            raise ValueError("boom")
    except ValueError as exc:
        print("caught:", exc, "(but the timer still printed above)")
