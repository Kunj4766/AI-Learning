# Authentication Basics + Toolchain Setup

> Read (conceptually): Auth0's explainers on API keys, OAuth 2.0, and JWTs.
> https://auth0.com/docs

You don't need to master auth to build LLM apps, but you need the vocabulary and
the ability to protect an endpoint and send credentials correctly.

## Concepts in 60 seconds

**API key** — a single secret string identifying the caller. Sent in a header:
`Authorization: Bearer <key>` or `x-api-key: <key>`. This is how you call
Anthropic/OpenAI/Groq. Simple, but the key must be kept secret (env vars, never
in code or git).

**OAuth 2.0** — a *delegated authorization* framework ("Sign in with Google").
The app never sees your password; it receives a short-lived **access token**.
Key flow to know: **Authorization Code** flow. You mostly *consume* OAuth, rarely
implement it early on.

**JWT (JSON Web Token)** — a signed, self-contained token: `header.payload.signature`,
base64url-encoded. The server can verify it without a database lookup because it's
signed. Used as the access token in many APIs and for user sessions.

## Files

1. [`01_api_key_auth.py`](01_api_key_auth.py) — protect a FastAPI endpoint with an API key header (the real pattern you'll use).
2. [`02_jwt_demo.py`](02_jwt_demo.py) — create, sign, decode, and verify a JWT; see what happens with tampering/expiry.

## Run

```powershell
# 1) API-key protected API:
uvicorn 01_api_key_auth:app --reload
#   Then: curl http://127.0.0.1:8000/secure                     -> 401
#         curl -H "x-api-key: dev-secret" http://127.0.0.1:8000/secure  -> 200

# 2) JWT demo (pure Python):
python 02_jwt_demo.py
```

## Toolchain setup checklist

- [ ] Install **uv**: https://astral.sh/uv  →  `uv --version`
- [ ] Python 3.11+: `uv python install 3.11`
- [ ] VS Code + **Pylance** extension (type-checking + autocomplete)
- [ ] Create a venv: `uv venv` then `.venv\Scripts\Activate.ps1`
- [ ] Install deps: `uv pip install -r ..\..\requirements.txt`
- [ ] Get API keys and put them in a `.env` (copy from [`.env.example`](.env.example)):
  - Anthropic: https://console.anthropic.com
  - OpenAI: https://platform.openai.com
  - Groq (free tier): https://console.groq.com

**Golden rule:** secrets live in `.env`, which is git-ignored. Never hardcode keys.
