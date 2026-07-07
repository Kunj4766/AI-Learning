# 04 · Capstone — Streaming LLM Service

> Original roadmap: **Week 4**. This ties everything together.

A FastAPI service that:

1. Exposes a `POST /ask` endpoint accepting a question
2. Calls the Anthropic API using the official `anthropic` Python SDK
3. Streams the response back as **Server-Sent Events (SSE)**
4. Includes **retry logic with exponential backoff**
5. Has a `/healthz` endpoint
6. Is **containerized with Docker**

Every earlier module shows up here: Pydantic models, async/await, a decorator-style
retry, generators for streaming, FastAPI, SSE, env-based config, and Docker.

## Project layout

```
04-capstone-llm-service/
├── app/
│   ├── __init__.py
│   ├── config.py            # env-based settings (pydantic-settings)
│   ├── schemas.py           # Pydantic request/response models
│   ├── retry.py             # async retry with exponential backoff + jitter
│   ├── anthropic_client.py  # wraps the Anthropic SDK (non-stream + stream)
│   └── main.py              # FastAPI app: /healthz, /ask, /ask/stream
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
└── .env.example
```

## Build it in this order (each step validates the previous one)

1. **/healthz first** — confirm FastAPI runs.
   ```powershell
   uvicorn app.main:app --reload
   curl http://127.0.0.1:8000/healthz
   ```
2. **Basic Anthropic call (non-streaming)** — `POST /ask`.
3. **Streaming** — `POST /ask/stream` (SSE).
4. **Retries** — already wired into the client via `app/retry.py`.
5. **Dockerize** — `docker build` / `docker compose up`.

## Setup

```powershell
# From this folder, with the repo venv active (or a fresh one):
uv pip install -r requirements.txt

# Configure your key:
copy .env.example .env
#   then edit .env and set ANTHROPIC_API_KEY=sk-ant-...
```

## Run locally

```powershell
uvicorn app.main:app --reload
```

Test each endpoint:

```powershell
# Health
curl http://127.0.0.1:8000/healthz

# Non-streaming answer
curl -X POST http://127.0.0.1:8000/ask -H "Content-Type: application/json" -d "{\"question\":\"Explain embeddings in one sentence.\"}"

# Streaming answer (SSE) -- -N disables curl buffering so you see tokens arrive
curl -N -X POST http://127.0.0.1:8000/ask/stream -H "Content-Type: application/json" -d "{\"question\":\"Write a haiku about Python.\"}"
```

Interactive docs: http://127.0.0.1:8000/docs

## Run in Docker

```powershell
# Build & run with compose (reads .env automatically):
docker compose up --build

# Or manually:
docker build -t capstone-llm .
docker run --rm -p 8000:8000 --env-file .env capstone-llm
```

## No API key yet? Use mock mode

Set `USE_MOCK=true` in `.env` (it's the default in `.env.example`) to run the whole
service — including streaming and retries — **without calling Anthropic**. This lets
you validate the plumbing first, then flip `USE_MOCK=false` once your key is set.

## What to study in the code

- [`app/schemas.py`](app/schemas.py) — request/response validation (module 01).
- [`app/retry.py`](app/retry.py) — async exponential backoff (module 01 decorators idea).
- [`app/anthropic_client.py`](app/anthropic_client.py) — async SDK usage + an async generator for streaming (modules 01 & 02).
- [`app/main.py`](app/main.py) — FastAPI + `StreamingResponse` SSE (module 02).
- [`Dockerfile`](Dockerfile) — multi-stage build (module 03).
