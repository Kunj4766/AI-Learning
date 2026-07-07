# HTTP and REST (+ Server-Sent Events)

> Read alongside: MDN HTTP guide, and MDN's EventSource page for the SSE client side.

An LLM API is just an HTTP API. Understanding methods, status codes, headers,
and streaming makes everything else click.

## Core concepts (quick reference)

**HTTP methods**
- `GET` — read data (no body, safe, idempotent)
- `POST` — create / submit (has a body) — LLM completions are POST
- `PUT` — replace a resource, `PATCH` — partial update, `DELETE` — remove

**Status codes**
- `2xx` success (`200 OK`, `201 Created`, `204 No Content`)
- `3xx` redirect
- `4xx` client error (`400` bad request, `401` unauthorized, `403` forbidden, `404` not found, `429` rate-limited)
- `5xx` server error (`500`, `503`) — these are what you retry with backoff

**Headers you'll use constantly**
- `Authorization: Bearer <token>` — auth
- `Content-Type: application/json` — body format
- `Accept: text/event-stream` — ask for a streaming response

**REST** = resources addressed by URLs, manipulated with HTTP methods, usually
exchanging JSON. E.g. `GET /users/1`, `POST /messages`.

**Server-Sent Events (SSE)** = a one-way stream from server to client over a
single HTTP response. The body is `text/event-stream` and looks like:

```
data: {"chunk": "Hello"}

data: {"chunk": " world"}

data: [DONE]
```

This is how ChatGPT/Claude stream tokens to a browser.

## Files

1. [`01_http_methods_demo.py`](01_http_methods_demo.py) — make real GET/POST requests with httpx and inspect status/headers.
2. [`02_sse_client.py`](02_sse_client.py) — consume a Server-Sent Events stream chunk by chunk.

> The **server** side of SSE is shown in the FastAPI folder (`02-fastapi`).

## Run

```powershell
python 01_http_methods_demo.py     # needs internet
python 02_sse_client.py            # needs internet
```
