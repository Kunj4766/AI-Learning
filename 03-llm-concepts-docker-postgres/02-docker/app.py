"""A minimal FastAPI app to practice containerizing with Docker."""

from __future__ import annotations

import os

from fastapi import FastAPI

app = FastAPI(title="Dockerized FastAPI Demo")


@app.get("/healthz")
async def healthz() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/")
async def root() -> dict[str, str]:
    # Read an env var so you can see config injected by Docker/compose.
    return {
        "message": "Hello from inside a container!",
        "env": os.getenv("APP_ENV", "local"),
    }
