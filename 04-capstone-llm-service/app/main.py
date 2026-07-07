"""
main.py -- the FastAPI application.

Endpoints:
  GET  /healthz     -> liveness check (build this first!)
  POST /ask         -> non-streaming answer (JSON)
  POST /ask/stream  -> streaming answer as Server-Sent Events (SSE)

Run:
    uvicorn app.main:app --reload
"""

from __future__ import annotations

from typing import AsyncIterator

from fastapi import FastAPI
from fastapi.responses import StreamingResponse

from .anthropic_client import ask, stream_answer
from .config import settings
from .schemas import AskRequest, AskResponse, HealthResponse

app = FastAPI(
    title="Streaming LLM Service (Capstone)",
    description="FastAPI + Anthropic + SSE streaming + retries.",
    version="1.0.0",
)


# ---------------------------------------------------------------------------
# Step 1: /healthz -- confirms the server runs before anything else.
# ---------------------------------------------------------------------------
@app.get("/healthz", response_model=HealthResponse)
async def healthz() -> HealthResponse:
    return HealthResponse(status="ok", mock_mode=settings.use_mock)


# ---------------------------------------------------------------------------
# Step 2: /ask -- non-streaming call to the LLM.
# ---------------------------------------------------------------------------
@app.post("/ask", response_model=AskResponse)
async def ask_endpoint(body: AskRequest) -> AskResponse:
    answer = await ask(body.question, temperature=body.temperature)
    model = "mock" if settings.use_mock else settings.anthropic_model
    return AskResponse(answer=answer, model=model)


# ---------------------------------------------------------------------------
# Step 3: /ask/stream -- stream the answer as SSE.
#
# We wrap each text chunk in an SSE frame ("data: <text>\n\n") and end with a
# sentinel "[DONE]" event -- the same convention OpenAI/Anthropic use over HTTP.
# ---------------------------------------------------------------------------
async def _sse_frames(question: str, temperature: float) -> AsyncIterator[str]:
    try:
        async for chunk in stream_answer(question, temperature=temperature):
            # Replace newlines so a single SSE "data:" line stays valid.
            safe = chunk.replace("\n", "\\n")
            yield f"data: {safe}\n\n"
    except Exception as exc:  # surface errors to the client instead of hanging
        yield f"event: error\ndata: {exc!r}\n\n"
    finally:
        yield "data: [DONE]\n\n"


@app.post("/ask/stream")
async def ask_stream_endpoint(body: AskRequest) -> StreamingResponse:
    return StreamingResponse(
        _sse_frames(body.question, body.temperature),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",  # disable proxy buffering for real-time streaming
        },
    )


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
