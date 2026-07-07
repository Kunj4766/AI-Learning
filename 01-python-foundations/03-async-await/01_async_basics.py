"""
01_async_basics.py
==================
Coroutines, await, and asyncio.gather -- with a timing comparison that makes
the benefit obvious.

Run it:  python 01_async_basics.py
"""

from __future__ import annotations

import asyncio
import time


# ---------------------------------------------------------------------------
# An `async def` defines a COROUTINE. Calling it does NOT run it; it returns a
# coroutine object. You must `await` it (or hand it to the event loop).
# ---------------------------------------------------------------------------
async def fake_llm_call(prompt: str, seconds: float = 1.0) -> str:
    """Simulate a network/LLM call that takes `seconds` to respond."""
    # await asyncio.sleep is the async, non-blocking version of time.sleep.
    # While we 'sleep' here, the event loop runs OTHER tasks.
    await asyncio.sleep(seconds)
    return f"Answer to: {prompt!r}"


# ---------------------------------------------------------------------------
# Sequential: await each call one after another. Total time = sum of all.
# ---------------------------------------------------------------------------
async def run_sequential(prompts: list[str]) -> list[str]:
    results: list[str] = []
    for p in prompts:
        results.append(await fake_llm_call(p))  # waits fully before next
    return results


# ---------------------------------------------------------------------------
# Concurrent: gather runs all coroutines at once. Total time ~= the slowest one.
# ---------------------------------------------------------------------------
async def run_concurrent(prompts: list[str]) -> list[str]:
    coroutines = [fake_llm_call(p) for p in prompts]
    # gather preserves order: results line up with the input list.
    return await asyncio.gather(*coroutines)


async def main() -> None:
    prompts = [f"question {i}" for i in range(5)]

    start = time.perf_counter()
    await run_sequential(prompts)
    seq = time.perf_counter() - start
    print(f"sequential: {seq:.2f}s  (5 x ~1s = ~5s)")

    start = time.perf_counter()
    results = await run_concurrent(prompts)
    con = time.perf_counter() - start
    print(f"concurrent: {con:.2f}s  (all at once = ~1s)")

    print("\nresults (order preserved):")
    for r in results:
        print("  ", r)


if __name__ == "__main__":
    # asyncio.run creates the event loop, runs main() to completion, and closes it.
    asyncio.run(main())
