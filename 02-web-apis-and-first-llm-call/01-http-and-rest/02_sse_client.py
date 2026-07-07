"""
02_sse_client.py
================
Consume a Server-Sent Events (SSE) stream. This is the CLIENT side -- exactly
what a browser's EventSource does, and what you do when reading a streaming
LLM response over HTTP.

Run it:  python 02_sse_client.py   (needs internet)

An SSE response has Content-Type: text/event-stream and delivers lines like:
    data: some text

We stream the response and print each `data:` line as it arrives.
"""

from __future__ import annotations

import httpx


def stream_sse(url: str) -> None:
    # `stream=True` (via client.stream) keeps the connection open and lets us
    # read the body incrementally instead of waiting for the whole thing.
    with httpx.Client(timeout=30) as client:
        with client.stream("GET", url) as response:
            response.raise_for_status()
            print("content-type:", response.headers.get("content-type"))
            print("--- streaming events ---")
            for line in response.iter_lines():
                if not line:
                    continue  # blank line separates events
                if line.startswith("data:"):
                    data = line[len("data:"):].strip()
                    print("event data:", data)


if __name__ == "__main__":
    # httpbin's /stream sends newline-delimited JSON (not strictly SSE, but it
    # lets us practice incremental reading without an API key).
    print("Reading an incremental HTTP stream (SSE-style)...\n")
    with httpx.Client(timeout=30) as client:
        with client.stream("GET", "https://httpbin.org/stream/5") as response:
            response.raise_for_status()
            for i, line in enumerate(response.iter_lines()):
                if line:
                    print(f"chunk {i}: {line[:70]}...")

    print("\nKey takeaway: you PROCESS each chunk as it arrives, never waiting")
    print("for the full response. That's what makes token streaming feel instant.")
