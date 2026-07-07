"""
anthropic_client.py -- wraps the Anthropic SDK.

Provides two async functions:
  - ask()          -> returns the full answer as a string (non-streaming)
  - stream_answer() -> an async generator yielding text chunks (streaming)

Both are wrapped with async_retry so transient failures are retried with
exponential backoff. When settings.use_mock is True, we skip the network and
produce a fake response -- perfect for validating the app without a key.
"""

from __future__ import annotations

import asyncio
from typing import AsyncIterator

from anthropic import AsyncAnthropic
# These are the transient errors worth retrying (rate limits, 5xx, timeouts).
from anthropic import APIConnectionError, APIStatusError, RateLimitError

from .config import settings
from .retry import async_retry

# Exceptions we retry on. In mock mode we also retry a custom transient error.
RETRYABLE = (APIConnectionError, RateLimitError, APIStatusError, TimeoutError)

# Create the async client once and reuse it.
_client: AsyncAnthropic | None = None


def _get_client() -> AsyncAnthropic:
    global _client
    if _client is None:
        _client = AsyncAnthropic(api_key=settings.anthropic_api_key)
    return _client


# ---------------------------------------------------------------------------
# Non-streaming: get the whole answer at once.
# ---------------------------------------------------------------------------
@async_retry(
    max_attempts=settings.retry_max_attempts,
    base_delay=settings.retry_base_delay,
    exceptions=RETRYABLE,
)
async def ask(question: str, temperature: float = 0.7) -> str:
    if settings.use_mock:
        await asyncio.sleep(0.2)
        return f"[MOCK ANSWER] You asked: {question!r}"

    message = await _get_client().messages.create(
        model=settings.anthropic_model,
        max_tokens=settings.max_tokens,
        temperature=temperature,
        messages=[{"role": "user", "content": question}],
    )
    # The response content is a list of blocks; concatenate the text blocks.
    return "".join(block.text for block in message.content if block.type == "text")


# ---------------------------------------------------------------------------
# Streaming: yield text chunks as they arrive (an async generator).
#
# Note: we retry the SETUP of the stream, but once chunks start flowing we don't
# restart mid-stream (that would duplicate text). Retries protect the initial
# connection -- the most common failure point.
# ---------------------------------------------------------------------------
@async_retry(
    max_attempts=settings.retry_max_attempts,
    base_delay=settings.retry_base_delay,
    exceptions=RETRYABLE,
)
async def _open_stream(question: str, temperature: float):
    """Open and return the Anthropic streaming context manager."""
    return _get_client().messages.stream(
        model=settings.anthropic_model,
        max_tokens=settings.max_tokens,
        temperature=temperature,
        messages=[{"role": "user", "content": question}],
    )


async def stream_answer(question: str, temperature: float = 0.7) -> AsyncIterator[str]:
    if settings.use_mock:
        # Simulate token-by-token streaming without any network call.
        fake = f"[MOCK STREAM] Answer to {question!r}: streaming works end to end."
        for word in fake.split():
            await asyncio.sleep(0.08)
            yield word + " "
        return

    stream_cm = await _open_stream(question, temperature)
    async with stream_cm as stream:
        # text_stream yields the incremental text deltas as they generate.
        async for text in stream.text_stream:
            yield text
