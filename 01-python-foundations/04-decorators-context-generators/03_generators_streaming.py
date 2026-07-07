"""
03_generators_streaming.py
==========================
A generator produces values lazily, ONE AT A TIME, using `yield`. It doesn't
build the whole result in memory. This is precisely how LLM streaming works:
tokens/chunks arrive and you process each as it comes.

Run it:  python 03_generators_streaming.py
"""

from __future__ import annotations

import asyncio
import time
from typing import AsyncIterator, Iterator


# ---------------------------------------------------------------------------
# 1. Basic generator: each `yield` hands back one value and PAUSES until the
#    caller asks for the next one.
# ---------------------------------------------------------------------------
def count_up_to(n: int) -> Iterator[int]:
    i = 1
    while i <= n:
        yield i          # pause here, return i
        i += 1


# ---------------------------------------------------------------------------
# 2. Streaming simulation: yield chunks of text with a tiny delay, like an LLM
#    emitting tokens. Notice we never build the full string up front.
# ---------------------------------------------------------------------------
def stream_response(text: str, chunk_size: int = 4) -> Iterator[str]:
    for i in range(0, len(text), chunk_size):
        time.sleep(0.05)  # simulate network/generation latency
        yield text[i : i + chunk_size]


# ---------------------------------------------------------------------------
# 3. Memory efficiency: a generator processing a huge sequence uses ~constant
#    memory. Compare to building a giant list.
# ---------------------------------------------------------------------------
def squares(n: int) -> Iterator[int]:
    for i in range(n):
        yield i * i


# ---------------------------------------------------------------------------
# 4. ASYNC generator: `async def` + `yield`. This is the EXACT shape of the
#    Anthropic/OpenAI streaming SDK responses you iterate with `async for`.
# ---------------------------------------------------------------------------
async def async_stream_response(text: str, chunk_size: int = 4) -> AsyncIterator[str]:
    for i in range(0, len(text), chunk_size):
        await asyncio.sleep(0.05)  # non-blocking pause
        yield text[i : i + chunk_size]


async def _consume_async_stream() -> None:
    print("async streaming: ", end="", flush=True)
    async for chunk in async_stream_response("Streaming works just like an LLM!"):
        print(chunk, end="", flush=True)
    print()


if __name__ == "__main__":
    print("--- basic generator ---")
    print(list(count_up_to(5)))

    print("\n--- streaming (watch it appear piece by piece) ---")
    answer = "The capital of France is Paris."
    print("assistant: ", end="", flush=True)
    for chunk in stream_response(answer):
        print(chunk, end="", flush=True)
    print()

    print("\n--- lazy: sum of squares without a giant list ---")
    print("sum:", sum(squares(1_000_000)))  # constant memory

    print("\n--- async generator (the real LLM streaming shape) ---")
    asyncio.run(_consume_async_stream())
