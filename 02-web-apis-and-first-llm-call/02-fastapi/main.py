"""
main.py -- a compact FastAPI app covering the tutorial essentials.

Run it:
    uvicorn main:app --reload

Then open http://127.0.0.1:8000/docs for interactive, auto-generated API docs.

This single file demonstrates:
  - path parameters, query parameters
  - request bodies with Pydantic models
  - async endpoints
  - dependency injection (Depends)
  - a streaming (SSE-style) response
  - automatic validation + docs
"""

from __future__ import annotations

import asyncio
from typing import Annotated, Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query, status
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

app = FastAPI(
    title="FastAPI Learning App",
    description="A tiny tour of FastAPI's core features.",
    version="1.0.0",
)


# ===========================================================================
# Pydantic models = your request/response schemas (from module 01!)
# ===========================================================================
class Item(BaseModel):
    id: int
    name: str
    price: float = Field(gt=0)


class ChatMessage(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=4000)


class ChatResponse(BaseModel):
    reply: str
    echoed_role: str


# ===========================================================================
# 1. Health check -- the simplest possible endpoint.
# ===========================================================================
@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


# ===========================================================================
# 2. Path parameter: the {item_id} in the URL becomes a typed argument.
#    Visiting /items/abc auto-returns 422 because it's not an int.
# ===========================================================================
@app.get("/items/{item_id}")
async def get_item(item_id: int) -> Item:
    return Item(id=item_id, name=f"Item #{item_id}", price=9.99)


# ===========================================================================
# 3. Query parameters: everything after ? -- with validation via Query().
#    e.g. /search?q=embeddings&limit=3
# ===========================================================================
@app.get("/search")
async def search(
    q: Annotated[str, Query(min_length=1, description="Search text")],
    limit: Annotated[int, Query(ge=1, le=10)] = 5,
) -> dict[str, object]:
    results = [f"{q} result {i}" for i in range(1, limit + 1)]
    return {"query": q, "count": len(results), "results": results}


# ===========================================================================
# 4. Dependency injection: a reusable piece of logic FastAPI runs for you.
#    Here it validates an API key header and is shared across endpoints.
# ===========================================================================
async def require_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    if x_api_key != "secret-key-123":
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid x-api-key header",
        )
    return x_api_key


# ===========================================================================
# 5. POST with a request body (Pydantic) + a dependency guard.
# ===========================================================================
@app.post("/chat", response_model=ChatResponse)
async def chat(
    message: ChatMessage,
    _api_key: Annotated[str, Depends(require_api_key)],
) -> ChatResponse:
    # `message` is already validated and typed for you.
    return ChatResponse(
        reply=f"You said: {message.content}",
        echoed_role=message.role,
    )


# ===========================================================================
# 6. Streaming response (SSE-style): yield chunks as they're produced.
#    This is the pattern the capstone uses to stream LLM tokens.
# ===========================================================================
async def token_generator(prompt: str):
    words = f"You asked: {prompt}. Here is a streamed answer.".split()
    for word in words:
        await asyncio.sleep(0.15)          # simulate generation latency
        yield f"data: {word}\n\n"          # SSE frame: "data: ...\n\n"
    yield "data: [DONE]\n\n"


@app.get("/stream")
async def stream(prompt: str = "hello") -> StreamingResponse:
    return StreamingResponse(
        token_generator(prompt),
        media_type="text/event-stream",    # the SSE content type
    )


# Run directly with `python main.py` too (uvicorn is the usual way).
if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
