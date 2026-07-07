# FastAPI

> Work through the official tutorial in order: https://fastapi.tiangolo.com

FastAPI is the framework you'll serve your capstone with. It uses the Pydantic
models you already learned for request/response bodies, supports async endpoints
natively, has clean dependency injection, and can stream responses (SSE).

## What the example app demonstrates

[`main.py`](main.py) is one small app covering the whole tutorial's essentials:

- Path parameters (`/items/{item_id}`)
- Query parameters (`/search?q=...&limit=...`)
- Request bodies with Pydantic models (`POST /chat`)
- Async endpoints (`async def`)
- Dependency injection (a shared `Depends` for a fake API key)
- A streaming response (SSE) at `/stream`
- Automatic validation + interactive docs

## Run it

```powershell
# From this folder, with the venv active:
uvicorn main:app --reload
```

Then open:

- http://127.0.0.1:8000/docs — **interactive Swagger UI** (try every endpoint here!)
- http://127.0.0.1:8000/redoc — alternative docs
- http://127.0.0.1:8000/healthz — health check

## Try these requests

```powershell
# GET with a path param
curl http://127.0.0.1:8000/items/42

# GET with query params
curl "http://127.0.0.1:8000/search?q=embeddings&limit=3"

# POST a JSON body (validated by Pydantic)
curl -X POST http://127.0.0.1:8000/chat -H "Content-Type: application/json" -H "x-api-key: secret-key-123" -d "{\"role\":\"user\",\"content\":\"Hello\"}"

# Streaming (watch it arrive chunk by chunk)
curl -N http://127.0.0.1:8000/stream?prompt=hello
```

## Key ideas

- **The interactive `/docs` is generated from your type hints + Pydantic models.**
  This is why the earlier modules matter so much.
- Returning a Pydantic model auto-serializes to JSON and documents the response.
- Invalid request bodies get an automatic `422` with a helpful error — no code needed.

## Practice

- Add a `PUT /items/{item_id}` that accepts an `Item` body.
- Add a `DELETE /items/{item_id}` returning `204 No Content`.
- Protect `/chat` so a missing/wrong `x-api-key` returns `401`.
