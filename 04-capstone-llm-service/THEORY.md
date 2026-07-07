# Capstone Architecture — Theory Deep Dive

This document explains the *why* behind the capstone's design. The service is small,
but every decision reflects a real production pattern and reuses a concept from an
earlier module.

## 1. What we're building and why it's the "final boss"

A **streaming LLM API service**: accept a question over HTTP, call Anthropic, and
stream the answer back token by token — with retries, health checks, config, and
Docker packaging. It's the capstone because it forces every earlier skill to work
*together*:

| Capstone feature | Concept it exercises | Module |
| --- | --- | --- |
| Request/response models | Pydantic validation | 01 |
| `async def` endpoints & client | async/await | 01 |
| Retry with backoff | decorators + async | 01 |
| Streaming responses | generators (async) | 01 |
| POST + Bearer auth to Anthropic | HTTP/REST | 02 |
| SSE token streaming | Server-Sent Events | 02 |
| The web service itself | FastAPI | 02 |
| Env-based secrets | auth/config hygiene | 02 |
| Containerization | Docker multi-stage | 03 |

## 2. Layered architecture (separation of concerns)

The app is split into single-responsibility modules:

```
config.py           → load & validate settings from env/.env
schemas.py          → Pydantic request/response contracts
retry.py            → cross-cutting retry policy
anthropic_client.py → talk to the LLM (non-stream + stream)
main.py             → HTTP layer: routes, SSE framing
```

**Why layer it?** Each file has one reason to change. You can swap the LLM provider
by editing only `anthropic_client.py`; change the API shape in only `schemas.py`;
tune retries in only `retry.py`. This **separation of concerns** is what keeps
services maintainable as they grow, and it makes each piece independently testable.

## 3. Configuration: settings as validated data

`config.py` uses `pydantic-settings` to read environment variables and `.env` into a
typed, validated `Settings` object. Two principles:

- **Twelve-Factor config** — configuration (keys, model names, limits) comes from the
  **environment**, not hardcoded constants. The same image runs in dev and prod with
  different env values.
- **Secrets never touch code or git** — the API key lives in `.env` (git-ignored) and
  is injected at runtime. This is the auth-hygiene rule from module 02 in practice.

A single shared `settings` instance is imported everywhere, so config is loaded once.

## 4. The client layer: wrapping the SDK

`anthropic_client.py` exposes two functions that hide the SDK details:

- `ask()` — non-streaming: returns the whole answer.
- `stream_answer()` — an **async generator** yielding text chunks.

Design points worth understanding:

- **`AsyncAnthropic`** is used (not the sync client) so calls integrate with the
  event loop and don't block other requests — the async lesson applied.
- **Mock mode** (`USE_MOCK`) lets the entire service run — including streaming and
  retries — *without an API key or network*. This embodies a key engineering value:
  make the plumbing testable in isolation before adding external dependencies. You
  validate the FastAPI/SSE/retry machinery first, then flip to the real provider.
- The streaming function is an **async generator**, so `main.py` can `async for` over
  it — exactly the generator/streaming theory from module 01.

## 5. Retry logic: resilience against transient failure

Networks and LLM APIs fail intermittently — rate limits (`429`) and server errors
(`5xx`). `retry.py` wraps calls in **exponential backoff with jitter**:

- **Exponential backoff** — wait 0.5s, 1s, 2s… between attempts. Growing delays give
  an overloaded server room to recover instead of hammering it.
- **Jitter** — a small random addition to each delay. Without it, many clients that
  failed at the same moment would all retry in lockstep (a "thundering herd") and
  overload the server again. Jitter spreads retries out.
- **Retry only transient errors** — the code retries connection/rate-limit/5xx
  errors, *not* `4xx` like a malformed request (which would just fail again).

Subtlety for streaming: we retry **opening** the stream (the common failure point),
but we do **not** restart mid-stream — replaying would duplicate already-sent tokens.
Understanding *what* is safe to retry is as important as the backoff math.

## 6. The HTTP layer and SSE framing

`main.py` defines three endpoints, built in the roadmap's incremental order:

1. **`GET /healthz`** — returns `{"status": "ok"}`. Built **first** so you confirm
   FastAPI runs before adding anything. It's also what load balancers, Kubernetes,
   and the Docker `HEALTHCHECK` poll to know the service is alive ("liveness probe").
2. **`POST /ask`** — non-streaming; validates the body with a Pydantic model, calls
   `ask()`, returns JSON. Proves the LLM integration works end to end.
3. **`POST /ask/stream`** — wraps the async generator in a `StreamingResponse` with
   `media_type="text/event-stream"`, emitting SSE frames (`data: ...\n\n`) and a
   final `data: [DONE]` sentinel.

**SSE details that matter:**
- Each chunk is wrapped in a `data:` frame terminated by a blank line (the SSE format
  from module 02).
- Newlines inside a chunk are escaped so one frame stays a single valid `data:` line.
- A `try/except/finally` around the stream sends an `event: error` frame on failure
  and *always* emits `[DONE]`, so clients never hang waiting for an end signal.
- `X-Accel-Buffering: no` disables proxy buffering so tokens reach the client in
  real time rather than being held back.

## 7. Build order = incremental validation

The roadmap insists on this order: **healthz → basic call → streaming → retries →
Docker**. The principle is **each step validates the previous one**. If streaming
breaks, you already know `/ask` and `/healthz` work, so the problem is isolated to
the streaming layer. Building bottom-up with a working checkpoint at each stage is a
disciplined way to develop *any* system — you're never debugging ten new things at
once.

## 8. Containerization and health checks

The `Dockerfile` uses the **multi-stage build** from module 03 (small, secure image,
non-root user) and adds a `HEALTHCHECK` that curls `/healthz`. `docker-compose.yml`
injects the `.env` at runtime so secrets stay out of the image. This is how the
service ships to any environment identically.

## 9. Request lifecycle (putting it together)

```
Client ──POST /ask/stream {question}──▶ FastAPI
   │                                       │ validate body (Pydantic)
   │                                       ▼
   │                              stream_answer() [async generator]
   │                                       │ (retry on open, backoff+jitter)
   │                                       ▼
   │                              AsyncAnthropic.messages.stream()
   │◀── data: token ──┐                    │ tokens arrive
   │◀── data: token ──┤ SSE frames  ◀──────┘ async for chunk
   │◀── data: [DONE] ─┘
```

## 10. What to study in the code, in order

1. `schemas.py` — the smallest file; see the request/response contracts.
2. `config.py` — how settings/secrets load from the environment.
3. `retry.py` — the backoff+jitter policy and which errors are retried.
4. `anthropic_client.py` — async SDK use, mock mode, and the streaming generator.
5. `main.py` — routes and SSE framing tying it all together.
6. `Dockerfile` / `docker-compose.yml` — how it's packaged and run.

## 11. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Retrying a stream mid-flight | Replays duplicate tokens; only retry the *open*. |
| Retrying `4xx` errors | They'll fail again; only retry `429`/`5xx`. |
| Backoff without jitter | Causes synchronized retry storms (thundering herd). |
| Hardcoding the API key | Load from env/`.env`; never commit it. |
| Buffering the whole answer before responding | Defeats streaming; yield chunks as they arrive. |
| No `[DONE]`/error frame | Clients hang waiting for an end that never comes. |

## 12. Extension ideas (to deepen understanding)

- Add per-client API-key auth on your own endpoints (module 02 dependency).
- Persist questions/answers to Postgres (module 03).
- Add embeddings + pgvector retrieval to make it a RAG service.
- Add a semaphore to cap concurrent upstream calls (module 01 async).
