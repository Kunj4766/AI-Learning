"""
03_semaphore_limit.py
=====================
Same 10-URL fetch, but limit concurrency to 3 at a time with a semaphore.

Run it:  python 03_semaphore_limit.py   (needs internet)

WHY THIS MATTERS: LLM providers enforce rate limits (e.g. N requests/second).
A semaphore is how you stay under the limit while still being concurrent.
"""

from __future__ import annotations

import asyncio
import time

import aiohttp

URLS = [f"https://httpbin.org/delay/1?n={i}" for i in range(10)]
MAX_CONCURRENT = 3


async def fetch_limited(
    session: aiohttp.ClientSession,
    semaphore: asyncio.Semaphore,
    url: str,
) -> tuple[str, int]:
    # `async with semaphore` acquires a slot; only MAX_CONCURRENT can hold one
    # at the same time. The rest wait here until a slot frees up.
    async with semaphore:
        start = time.perf_counter()
        async with session.get(url) as response:
            await response.read()
            elapsed = time.perf_counter() - start
            print(f"  [{time.strftime('%H:%M:%S')}] {response.status} {url}  ({elapsed:.1f}s)")
            return url, response.status


async def fetch_all(urls: list[str]) -> list[tuple[str, int]]:
    semaphore = asyncio.Semaphore(MAX_CONCURRENT)
    async with aiohttp.ClientSession() as session:
        tasks = [fetch_limited(session, semaphore, url) for url in urls]
        return await asyncio.gather(*tasks)


async def main() -> None:
    print(f"Fetching {len(URLS)} URLs, max {MAX_CONCURRENT} at a time...")
    print("Watch the timestamps: they arrive in batches of 3.\n")
    start = time.perf_counter()
    await fetch_all(URLS)
    elapsed = time.perf_counter() - start
    # 10 URLs / 3 at a time ~= 4 batches x ~1s = ~4s (vs ~1s unlimited, ~10s serial)
    print(f"\nTotal: {elapsed:.2f}s  (~4 batches of 3).")


if __name__ == "__main__":
    asyncio.run(main())
