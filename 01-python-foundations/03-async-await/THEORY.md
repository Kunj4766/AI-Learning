# Async / Await — Theory Deep Dive

## 1. The problem async solves: waiting is wasteful

Most AI/web programs are **I/O-bound**: they spend the vast majority of their time
*waiting* — for a network response, a database query, a file read. During that
wait, the CPU sits idle.

Consider calling an LLM API 10 times, each taking 1 second:

- **Synchronous**: call 1 (wait 1s), call 2 (wait 1s)… = **~10 seconds total**.
- The CPU did almost nothing for 10 seconds — it just waited.

Async lets you start all 10 calls, then let them wait *at the same time*:

- **Async concurrent**: fire all 10, they all wait together = **~1 second total**.

For a service that makes many LLM calls, this is the difference between usable and
unusably slow.

## 2. Concurrency vs. parallelism (a critical distinction)

These words are often confused:

- **Concurrency**: dealing with many things at once by *interleaving* them on a
  single thread. While task A waits, task B runs. This is what `asyncio` provides.
- **Parallelism**: doing many things at *literally the same instant* on multiple
  CPU cores. This needs multiprocessing or threads.

`asyncio` gives you **concurrency, not parallelism**. It runs on a single thread.
The magic is that when one task is *waiting* on I/O, the thread switches to another
task instead of blocking.

> **Key consequence:** async speeds up **I/O-bound** work (network, disk). It does
> **not** speed up **CPU-bound** work (heavy math, image processing). For CPU-bound
> work you need `multiprocessing`. LLM API calls are I/O-bound — perfect for async.

## 3. The event loop: the engine underneath

At the heart of asyncio is the **event loop**. Think of it as a manager with a
to-do list of tasks:

1. It picks a task and runs it until the task hits an `await` on something not yet
   ready (like a network response).
2. The task says "I'm waiting — wake me when this is done" and yields control back
   to the loop.
3. The loop picks the *next* ready task and runs it.
4. When the awaited thing completes, the loop resumes the original task where it
   left off.

This cooperative hand-off is why thousands of network calls can be "in flight" on a
single thread. `asyncio.run(main())` is what creates this loop, runs your top-level
coroutine, and closes the loop when done.

## 4. Coroutines: functions that can pause

An `async def` function is a **coroutine function**. Two things make it special:

```python
async def fetch():        # defining a coroutine function
    await something()     # a pause point
```

- **Calling it does not run it.** `fetch()` returns a *coroutine object* — a
  paused, not-yet-started computation. You must `await` it (or hand it to the loop)
  to actually execute it. Forgetting to await is the #1 beginner bug (you get a
  "coroutine was never awaited" warning).
- **`await` is a pause point.** It means "suspend here until this result is ready,
  and let the event loop run other tasks in the meantime." You can only use `await`
  *inside* an `async def`.

## 5. Running things concurrently: `gather` and tasks

Awaiting coroutines one by one is still sequential:

```python
a = await call_one()   # waits fully
b = await call_two()   # only starts after call_one finished
```

To run them concurrently, schedule them together:

```python
results = await asyncio.gather(call_one(), call_two())
```

`gather`:
- Starts all the coroutines concurrently.
- Waits until *all* complete.
- Returns results **in the same order** as the inputs (regardless of which finished
  first).
- With `return_exceptions=True`, a failure in one won't cancel the others — you get
  the exception object in the results list instead.

Related tools: `asyncio.create_task()` schedules a coroutine to run in the
background; `asyncio.as_completed()` yields results as they finish (useful for
streaming progress).

## 6. Semaphores: controlling how many run at once

Firing 10,000 requests concurrently would overwhelm the server (and hit rate
limits). A **semaphore** is a counter that caps concurrency:

```python
semaphore = asyncio.Semaphore(3)   # at most 3 at a time

async with semaphore:              # acquire a slot (wait if none free)
    await make_request()           # only 3 of these run simultaneously
```

Every LLM provider enforces rate limits (e.g. N requests/second). A semaphore is
the standard way to stay concurrent *and* under the limit. This is one of the most
practically important patterns in the whole course.

## 7. The golden rule: never block the event loop

Because everything shares one thread, a single blocking call freezes *all* tasks.

- ❌ `time.sleep(1)` — blocks the entire loop for a second. Nothing else runs.
- ✅ `await asyncio.sleep(1)` — yields to the loop; other tasks proceed.

The same applies to any synchronous, long-running call (a blocking DB driver, a
`requests` call, heavy CPU work). Inside async code you must use async-native
libraries (`aiohttp`/`httpx` instead of `requests`, async DB drivers, etc.). If you
*must* run blocking code, offload it with `asyncio.to_thread(...)`.

## 8. Async context managers and async generators

Async has its own versions of two patterns you'll meet in the next topic:

- **`async with`** — an async context manager, used to open/close resources that
  themselves do I/O (like an `aiohttp.ClientSession`). Its setup and teardown can
  `await`.
- **`async for`** — iterates an **async generator** (`async def` + `yield`). This
  is *exactly* the shape of streaming LLM responses: you `async for chunk in
  stream` and process each token as it arrives.

## 9. Why this is THE key AI-engineering skill

- Every LLM API call is a network call — inherently I/O-bound and slow to return.
- Real apps make *many* calls: batch processing, multiple tools, parallel agents,
  fan-out/fan-in pipelines.
- Streaming responses are delivered as async generators.
- FastAPI endpoints are `async def` so the server can handle many requests
  concurrently on few threads.

Master async and you can build responsive, high-throughput AI services. Skip it and
your services will be slow and won't scale.

## 10. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Calling a coroutine without awaiting it | It never runs; you get a warning. Always `await` or schedule it. |
| Using `time.sleep()` in async code | Blocks the whole loop. Use `await asyncio.sleep()`. |
| Expecting async to speed up CPU-heavy work | It won't. Async helps I/O-bound work only. |
| Using `requests` inside async code | It blocks. Use `httpx`/`aiohttp`. |
| Awaiting calls in a loop one-by-one | That's sequential. Use `gather` for concurrency. |
| Unlimited concurrency | You'll hit rate limits / exhaust resources. Use a `Semaphore`. |

## 11. How to practice the theory

1. Run the timing demo (`01_async_basics.py`) and confirm sequential ≈ N seconds
   while concurrent ≈ 1 second.
2. Add a `time.sleep()` inside a coroutine and observe how it destroys concurrency
   — then swap it for `await asyncio.sleep()`.
3. Change the semaphore limit in `03_semaphore_limit.py` and watch how the batch
   size in the output changes.
