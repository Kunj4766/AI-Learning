"""
config.py -- environment-based settings.

pydantic-settings reads values from environment variables and a .env file,
validating them just like any Pydantic model. This keeps secrets OUT of code.
"""

from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Loads from a .env file in the working directory; env vars override it.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # When True, we return a fake stream instead of calling Anthropic.
    # Great for validating the plumbing before you have a key.
    use_mock: bool = True

    anthropic_api_key: str = "sk-ant-not-set"
    anthropic_model: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 1024

    # Retry configuration
    retry_max_attempts: int = 4
    retry_base_delay: float = 0.5


# A single shared settings instance imported across the app.
settings = Settings()
