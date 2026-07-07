"""
schemas.py -- Pydantic request/response models (module 01 in action).
"""

from __future__ import annotations

from pydantic import BaseModel, Field


class AskRequest(BaseModel):
    """Body for POST /ask and POST /ask/stream."""

    question: str = Field(
        ...,
        min_length=1,
        max_length=4000,
        description="The user's question for the LLM.",
    )
    # Optional per-request override of sampling temperature.
    temperature: float = Field(default=0.7, ge=0.0, le=1.0)


class AskResponse(BaseModel):
    """Response for the non-streaming POST /ask."""

    answer: str
    model: str


class HealthResponse(BaseModel):
    status: str = "ok"
    mock_mode: bool
