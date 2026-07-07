"""
02_fetch_urls_concurrent.py
===========================
The roadmap task: fetch 10 URLs concurrently with aiohttp.

Run it:  python 02_fetch_urls_concurrent.py   (needs internet)

Compare the elapsed time to how long it would take to fetch them one by one.
"""

from __future__ import annotations

import asyncio
import time

import aiohttp

# httpbin.org/delay/N waits N seconds before responding -- perfect for demos.
URLS = [f"https://httpbin.org/delay/1?n={i}" for i in range(10)]


async def fetch(session: aiohttp.ClientSession, url: str) -> tuple[str, int]:
    """Fetch one URL and return (url, status_code)."""
    async with session.get(url) as response:
        # We must await reading the body; the response streams over the network.
        await response.read()
        return url, response.status


async def fetch_all(urls: list[str]) -> list[tuple[str, int]]:
    # ONE session is shared across all requests (reuses connections -- important!).
    async with aiohttp.ClientSession() as session:
        tasks = [fetch(session, url) for url in urls]
        # return_exceptions=True: one failure won't cancel the others.
        results = await asyncio.gather(*tasks, return_exceptions=True)

    cleaned: list[tuple[str, int]] = []
    for url, result in zip(urls, results):
        if isinstance(result, Exception):
            print(f"  FAILED {url}: {result!r}")
        else:
            cleaned.append(result)
    return cleaned


async def main() -> None:
    print(f"Fetching {len(URLS)} URLs concurrently (each ~1s delay)...")
    start = time.perf_counter()
    results = await fetch_all(URLS)
    elapsed = time.perf_counter() - start

    for url, status in results:
        print(f"  {status}  {url}")
    print(f"\nTotal: {elapsed:.2f}s for {len(results)} URLs.")
    print("Done sequentially this would take ~10s; concurrently it's ~1-2s.")


if __name__ == "__main__":
    asyncio.run(main())
