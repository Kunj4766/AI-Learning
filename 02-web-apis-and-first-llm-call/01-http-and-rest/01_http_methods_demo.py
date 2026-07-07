"""
01_http_methods_demo.py
=======================
Make real HTTP requests with httpx and inspect the pieces that matter:
method, status code, headers, and JSON body.

Run it:  python 01_http_methods_demo.py   (needs internet)

httpx is a modern requests-like client that ALSO supports async -- the same
library style the LLM SDKs use under the hood.
"""

from __future__ import annotations

import httpx


def get_demo() -> None:
    print("=== GET (read data) ===")
    # httpbin echoes back info about your request -- great for learning.
    response = httpx.get("https://httpbin.org/get", params={"topic": "http", "level": "beginner"})
    print("status code:", response.status_code)      # 200
    print("content-type:", response.headers["content-type"])
    data = response.json()
    print("server saw our query args:", data["args"])


def post_demo() -> None:
    print("\n=== POST (send a JSON body) ===")
    payload = {"prompt": "Explain HTTP in one sentence.", "max_tokens": 50}
    response = httpx.post(
        "https://httpbin.org/post",
        json=payload,                                  # sets Content-Type: application/json
        headers={"Authorization": "Bearer fake-key"},  # how auth is sent
    )
    print("status code:", response.status_code)
    body = response.json()
    print("server received our JSON:", body["json"])
    print("server saw our auth header:", body["headers"].get("Authorization"))


def status_codes_demo() -> None:
    print("\n=== Status codes ===")
    for code in (200, 404, 429, 500):
        r = httpx.get(f"https://httpbin.org/status/{code}")
        kind = {2: "success", 4: "client error", 5: "server error"}.get(code // 100, "other")
        print(f"  {code} -> {kind}")

    # raise_for_status() turns 4xx/5xx into exceptions -- useful for retry logic.
    print("\n=== raise_for_status ===")
    try:
        httpx.get("https://httpbin.org/status/503").raise_for_status()
    except httpx.HTTPStatusError as exc:
        print("caught:", exc.response.status_code, "(this is what you'd retry)")


if __name__ == "__main__":
    get_demo()
    post_demo()
    status_codes_demo()
