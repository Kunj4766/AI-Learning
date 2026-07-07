# FastAPI — Theory Deep Dive

## 1. What FastAPI is and why it won

**FastAPI** is a modern Python web framework for building APIs. It became the
default for AI/ML services because it combines three things well:

- **Speed** — built on ASGI (async), it handles many concurrent requests
  efficiently. Perfect for I/O-bound LLM calls.
- **Type-driven** — it uses your Python type hints and Pydantic models to validate
  requests, serialize responses, and generate documentation automatically.
- **Developer experience** — automatic interactive docs, clear errors, minimal
  boilerplate.

Everything you learned in modules 01 (type hints, Pydantic, async) pays off here —
FastAPI is essentially those three ideas assembled into a web framework.

## 2. ASGI vs WSGI (why FastAPI is async-native)

Older Python frameworks (Flask, Django's classic mode) run on **WSGI**, a
synchronous standard: one request blocks a worker until it finishes. FastAPI runs on
**ASGI** (Asynchronous Server Gateway Interface), which supports `async def`
handlers. While one request awaits an LLM response, the server handles others on the
same worker. **Uvicorn** is the ASGI *server* that actually runs your app; FastAPI
is the framework that defines the routes.

```
Browser/client ──HTTP──▶ Uvicorn (ASGI server) ──▶ FastAPI app ──▶ your endpoint
```

## 3. The core building block: path operations

A "path operation" is a URL path + an HTTP method bound to a function via a
decorator:

```python
@app.get("/items/{item_id}")
async def get_item(item_id: int): ...
```

- `@app.get(...)` — the decorator (remember module 01: decorators register the
  function as a route handler).
- The function is your handler. It can be `async def` (for I/O work) or plain `def`
  (FastAPI runs sync handlers in a threadpool so they don't block the loop).

## 4. Where parameters come from (FastAPI's cleverest idea)

FastAPI decides where each function argument comes from by its **type and
declaration**:

- **Path parameters** — names that appear in the URL template:
  `/items/{item_id}` → `item_id: int`. FastAPI extracts and *converts* it (a
  non-int path yields an automatic `422`).
- **Query parameters** — function args *not* in the path become query string params:
  `/search?q=hi&limit=5` → `q: str, limit: int = 5`. Defaults make them optional.
- **Request body** — an argument typed as a **Pydantic model** is parsed from the
  JSON body and validated.
- **Headers / cookies / dependencies** — declared with `Header()`, `Cookie()`,
  `Depends()`.

This "declare what you want, FastAPI wires it up" approach is why endpoints stay so
clean.

## 5. Pydantic models = your request/response contracts

Because a body argument is a Pydantic model:

- Invalid JSON is rejected automatically with a structured `422` (no manual checks).
- The parsed object is fully typed inside your handler.
- Declaring `response_model=...` (or a return type) makes FastAPI **serialize** and
  **filter** the output to match — e.g. stripping a `password` field.

This is the direct link back to the Pydantic module: those models *are* your API's
schema.

## 6. Dependency Injection (`Depends`)

**Dependency injection** means: instead of a function creating what it needs, it
*declares* its needs and the framework provides them. In FastAPI you write a
function and reference it with `Depends`:

```python
async def require_api_key(x_api_key: str = Header(...)): ...

@app.get("/secure")
async def secure(_key = Depends(require_api_key)): ...
```

FastAPI runs the dependency *before* your handler, injects its return value, and —
crucially — if the dependency raises `HTTPException`, your handler never runs. This
is how you share cross-cutting logic (auth, DB sessions, rate limits, pagination)
across many endpoints without repetition. Dependencies can themselves depend on
other dependencies, forming a tree.

## 7. Responses and status codes

- Returning a dict or Pydantic model → FastAPI serializes it to JSON with `200`.
- You can set custom status codes (`status_code=201`) and raise `HTTPException(404,
  "not found")` to return errors.
- Special response classes exist for non-JSON output: `StreamingResponse`,
  `FileResponse`, `HTMLResponse`, `RedirectResponse`.

## 8. Streaming responses (the LLM-relevant part)

`StreamingResponse` takes an (async) generator and sends each yielded chunk as it's
produced, instead of buffering the whole body. Set `media_type="text/event-stream"`
and yield SSE frames (`data: ...\n\n`) to stream tokens — exactly what the capstone
does. This ties together three earlier ideas: **async generators** (module 01),
**SSE** (previous topic), and FastAPI.

```python
async def gen():
    for token in ...:
        yield f"data: {token}\n\n"

@app.get("/stream")
async def stream():
    return StreamingResponse(gen(), media_type="text/event-stream")
```

## 9. Automatic documentation (OpenAPI)

FastAPI generates an **OpenAPI** schema (a machine-readable description of your API)
from your hints and models, and serves two interactive UIs:

- `/docs` — Swagger UI, where you can call every endpoint from the browser.
- `/redoc` — an alternative reference view.

You didn't write any of it — it's derived from your types. This is a direct payoff
of taking type hints and Pydantic seriously.

## 10. Middleware and lifespan (brief)

- **Middleware** wraps every request/response — used for logging, CORS, timing,
  auth. It runs before and after your handlers globally.
- **Lifespan events** run code at startup/shutdown (open a DB pool, load a model,
  create an HTTP client) so expensive resources are created once, not per request.

## 11. Why this matters for AI engineering

- It's the standard way to *serve* LLM functionality as an API (your capstone).
- Async handlers let one service juggle many slow LLM calls concurrently.
- Pydantic integration gives you free validation of prompts and structured outputs.
- `StreamingResponse` delivers the token-by-token UX users expect.
- Auto docs make your service easy for teammates and frontends to consume.

## 12. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Doing blocking I/O in an `async def` handler | It blocks the event loop; use async libs or a plain `def` (threadpool). |
| Manually parsing/validating JSON bodies | Declare a Pydantic model and let FastAPI do it. |
| Returning secrets in responses | Use `response_model` to filter output fields. |
| Repeating auth checks in every endpoint | Extract a dependency and use `Depends`. |
| Confusing FastAPI and Uvicorn | FastAPI = framework; Uvicorn = the ASGI server that runs it. |

## 13. How to practice the theory

1. Run the app and open `/docs`; call each endpoint and watch validation happen.
2. Send a bad body to `/chat` and read the automatic `422` — it's a Pydantic
   `ValidationError` in HTTP form.
3. Trace how the `require_api_key` dependency blocks a request before the handler
   runs by omitting the header.
