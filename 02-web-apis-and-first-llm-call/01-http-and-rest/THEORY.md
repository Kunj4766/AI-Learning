# HTTP, REST & Server-Sent Events — Theory Deep Dive

## 1. What HTTP is

**HTTP (HyperText Transfer Protocol)** is the request/response protocol that powers
the web and virtually every API, including every LLM provider. The model is simple:

1. A **client** (your code, a browser) sends a **request** to a **server**.
2. The server processes it and sends back a **response**.
3. The connection is (classically) **stateless** — each request is independent and
   carries everything the server needs; the server remembers nothing between
   requests by default.

Statelessness is why authentication tokens are sent on *every* request — the server
has no memory of who you are otherwise.

## 2. Anatomy of a request

Every HTTP request has these parts:

- **Method** — the verb: what action to perform (`GET`, `POST`, …).
- **URL / path** — which resource (`/v1/messages`).
- **Headers** — key/value metadata (auth, content type, accept format).
- **Body** — optional payload (JSON for a POST). GET requests usually have none.

And a response has:

- **Status code** — a number summarizing the outcome (`200`, `404`, `500`).
- **Headers** — metadata about the response (content type, caching).
- **Body** — the actual data (JSON, HTML, a stream).

## 3. HTTP methods (verbs) and their semantics

| Method | Purpose | Has body? | Safe? | Idempotent? |
| --- | --- | --- | --- | --- |
| `GET` | Read a resource | No | Yes | Yes |
| `POST` | Create / submit / trigger | Yes | No | No |
| `PUT` | Replace a resource entirely | Yes | No | Yes |
| `PATCH` | Partially update a resource | Yes | No | No |
| `DELETE` | Remove a resource | No | No | Yes |

Two important properties:

- **Safe** = doesn't change server state (only reads). `GET` is safe.
- **Idempotent** = doing it multiple times has the same effect as once. `GET`,
  `PUT`, `DELETE` are idempotent; `POST` is not (two POSTs may create two records).
  This matters for **retries**: safely retrying a non-idempotent `POST` can cause
  duplicates, which is why LLM APIs use idempotency keys.

LLM completions are **POST** requests (you submit a prompt in the body).

## 4. Status codes (the response's summary)

Codes are grouped by their first digit:

- **1xx** — informational (rare in app code).
- **2xx — success**: `200 OK`, `201 Created`, `204 No Content`.
- **3xx — redirection**: `301` moved, `304` not modified.
- **4xx — client error** (you did something wrong):
  - `400` Bad Request, `401` Unauthorized (not authenticated),
    `403` Forbidden (authenticated but not allowed), `404` Not Found,
    `422` Unprocessable Entity (validation failed — FastAPI/Pydantic use this),
    `429` Too Many Requests (**rate limited** — very common with LLM APIs).
- **5xx — server error** (the server failed): `500` Internal Server Error,
  `502` Bad Gateway, `503` Service Unavailable.

**Retry rule of thumb**: retry `429` and `5xx` (transient) with backoff; do **not**
blindly retry `4xx` like `400`/`401` (they'll fail again — fix the request instead).

## 5. Headers you'll use constantly

- `Authorization: Bearer <token>` — the standard way to send an API key/token.
- `Content-Type: application/json` — "my request body is JSON."
- `Accept: application/json` or `text/event-stream` — "send me back this format."
- `User-Agent`, `Content-Length`, caching headers (`Cache-Control`).

Headers are how metadata (auth, format negotiation, caching) travels alongside the
body.

## 6. What REST actually means

**REST (Representational State Transfer)** is an architectural *style*, not a
protocol. A RESTful API models the world as **resources** identified by URLs and
manipulated with HTTP methods:

```
GET    /users        → list users
POST   /users        → create a user
GET    /users/42     → read user 42
PUT    /users/42     → replace user 42
DELETE /users/42     → delete user 42
```

Principles: resources have stable URLs; methods convey the action; representations
(usually JSON) are exchanged; interactions are stateless. Most "REST" APIs you meet
follow these loosely — the practical takeaway is the URL + method + JSON convention.

## 7. JSON — the data format of APIs

Nearly all modern APIs exchange **JSON**. It maps cleanly to Python:
objects → dicts, arrays → lists, plus strings, numbers, booleans, null. This is why
Pydantic (which validates JSON-shaped data) sits at the center of API work.

## 8. Request/response vs. streaming

The classic model is **one request → one complete response**. But LLMs generate
text token by token over several seconds. Waiting for the entire answer before
showing anything feels slow. **Streaming** sends the response incrementally so the
user sees words appear immediately. Two common mechanisms:

- **Server-Sent Events (SSE)** — one-way server→client stream over a single HTTP
  response. Simple, HTTP-native, perfect for LLM token streaming.
- **WebSockets** — full two-way (bidirectional) real-time channel. More powerful but
  heavier; overkill for pure text streaming.

For LLM output, SSE is the standard choice.

## 9. Server-Sent Events (SSE) in depth

SSE keeps a single HTTP response open and streams text with `Content-Type:
text/event-stream`. The body is a sequence of **events**, each made of lines:

```
data: Hello

data: world

event: error
data: something broke

data: [DONE]
```

Rules of the format:

- Each event's payload is on `data:` lines.
- A **blank line** terminates one event.
- Optional fields: `event:` (a named event type), `id:` (for resume), `retry:`
  (reconnect delay).
- There's no built-in "end" signal, so APIs adopt a convention like a final
  `data: [DONE]` sentinel.

On the **client** side, browsers have a native `EventSource` API; in Python you read
the response incrementally (`iter_lines`). On the **server** side (next topic),
FastAPI streams these frames from an async generator. Because it's plain HTTP, SSE
passes through proxies and firewalls easily — though you sometimes disable proxy
buffering (`X-Accel-Buffering: no`) so chunks aren't held back.

## 10. Why this matters for AI engineering

- LLM APIs *are* HTTP APIs — you call them with POST + JSON + a Bearer token.
- Understanding status codes tells you what to retry (`429`, `5xx`) vs. fix (`4xx`).
- SSE is how you deliver that "typing" streaming experience users expect from chat.
- The capstone streams its answers over SSE — this is the theory behind it.

## 11. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Retrying every failed request | Only retry transient errors (`429`, `5xx`), not `400`/`401`. |
| Confusing `401` and `403` | `401` = not authenticated; `403` = authenticated but not permitted. |
| Thinking REST is a protocol | It's an architectural style layered on HTTP. |
| Forgetting the blank line between SSE events | Events won't be parsed correctly without it. |
| Expecting streaming to reduce total time | It reduces *time-to-first-token*, not total tokens — but feels much faster. |

## 12. How to practice the theory

1. Use the demo to hit `httpbin.org/status/{code}` for `200`, `404`, `429`, `500`
   and connect each to the categories above.
2. Inspect the headers httpbin echoes back — find your `Authorization` and
   `Content-Type`.
3. Read an incremental stream and notice you process each chunk *before* the
   response finishes — the essence of SSE.
