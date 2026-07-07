# Async / Await (asyncio)

> The single most important Python skill for AI engineering.
> Read: "Python Concurrency with asyncio" (Fowler) ch. 1–4, or ArjanCodes' async series.

Every LLM API call is a **network call**. Your program spends almost all its time
*waiting* for the server to respond. `async`/`await` lets you fire off many calls
and let them wait *concurrently* instead of one-at-a-time — turning minutes into
seconds when you process many prompts.

## Mental model

- **Synchronous:** call URL 1, wait 1s. Call URL 2, wait 1s. ... 10 URLs = ~10s.
- **Async concurrent:** fire all 10, they all wait together = ~1s.
- `await` = "pause here, let other tasks run until this result is ready."
- `asyncio.gather(...)` = "run these coroutines concurrently, give me all results."
- A **semaphore** caps how many run at once (respects rate limits / avoids overload).

## Files (run in order)

1. [`01_async_basics.py`](01_async_basics.py) — coroutines, `await`, `gather`, sync-vs-async timing.
2. [`02_fetch_urls_concurrent.py`](02_fetch_urls_concurrent.py) — the roadmap task: fetch 10 URLs concurrently with aiohttp.
3. [`03_semaphore_limit.py`](03_semaphore_limit.py) — add a semaphore to cap concurrency at 3.

## Run

```powershell
python 01_async_basics.py
python 02_fetch_urls_concurrent.py     # needs internet
python 03_semaphore_limit.py           # needs internet
```

`02` and `03` require `aiohttp` (already in the repo `requirements.txt`).

## Gotchas to remember

- You can only `await` inside an `async def` function.
- Start the whole thing with `asyncio.run(main())`.
- `time.sleep()` blocks the whole loop — use `await asyncio.sleep()` in async code.
- CPU-heavy work does NOT speed up with asyncio (that needs multiprocessing).
  Async wins for **I/O-bound** work like network/LLM calls.
