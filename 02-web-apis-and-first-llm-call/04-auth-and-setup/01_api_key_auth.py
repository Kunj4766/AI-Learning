"""
01_api_key_auth.py
==================
Protect a FastAPI endpoint with an API key sent in a header. This is the exact
pattern you use to secure your own LLM service AND the shape of how you send
your key TO Anthropic/OpenAI.

Run it:
    uvicorn 01_api_key_auth:app --reload

Try:
    curl http://127.0.0.1:8000/secure
        -> 401 Unauthorized (no key)
    curl -H "x-api-key: dev-secret" http://127.0.0.1:8000/secure
        -> 200 with data
"""

from __future__ import annotations

import os
from typing import Annotated

from fastapi import Depends, FastAPI, Header, HTTPException, status

app = FastAPI(title="API Key Auth Demo")

# In real code the key comes from an environment variable, never hardcoded.
# We fall back to "dev-secret" so the demo runs without setup.
VALID_API_KEY = os.getenv("DEMO_API_KEY", "dev-secret")


def verify_api_key(x_api_key: Annotated[str | None, Header()] = None) -> str:
    """A dependency that checks the x-api-key header on every protected route."""
    if x_api_key is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing x-api-key header",
        )
    # Constant-time comparison avoids timing attacks on the secret.
    import hmac

    if not hmac.compare_digest(x_api_key, VALID_API_KEY):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )
    return x_api_key


@app.get("/public")
async def public() -> dict[str, str]:
    return {"message": "anyone can see this"}


@app.get("/secure")
async def secure(_key: Annotated[str, Depends(verify_api_key)]) -> dict[str, str]:
    # If we reach here, the key was valid (the dependency raised otherwise).
    return {"message": "you are authorized", "secret_data": "42"}
