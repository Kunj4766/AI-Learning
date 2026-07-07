# Authentication & Authorization — Theory Deep Dive

## 1. Two words people confuse

- **Authentication (authN)** — *Who are you?* Proving identity (a password, an API
  key, a token).
- **Authorization (authZ)** — *What are you allowed to do?* Checking permissions
  after identity is established.

You authenticate first, then authorize. In HTTP terms: failing authN → `401
Unauthorized`; failing authZ → `403 Forbidden`. (The names are historically
swapped-sounding, but that's the rule.)

## 2. Why auth exists in stateless HTTP

HTTP is **stateless** — the server remembers nothing between requests. So identity
must be **re-proven on every single request**, usually by attaching a credential in
a header (`Authorization: Bearer <token>`). This is the fundamental reason tokens
and API keys are sent again and again.

## 3. API keys — the simplest scheme

An **API key** is a single secret string that identifies and authenticates the
caller. You send it in a header:

```
Authorization: Bearer sk-ant-...
# or
x-api-key: sk-ant-...
```

- **How LLM providers work.** Calling Anthropic/OpenAI/Groq = attaching your API key
  to each POST request.
- **Pros:** dead simple, no login flow.
- **Cons:** it's a long-lived, all-or-nothing secret. If it leaks, whoever has it is
  you. Hence the rules below.

**Secret-handling rules (non-negotiable):**
- Never hardcode keys in source code.
- Never commit them to git — keep them in a `.env` that is git-ignored.
- Load them from environment variables at runtime.
- Rotate them if exposed; scope them minimally where providers allow.

## 4. OAuth 2.0 — delegated authorization

**OAuth 2.0** solves a different problem: letting an app act on your behalf on
*another* service **without giving it your password** ("Sign in with Google,"
"Connect your GitHub"). The key idea is **delegation via short-lived tokens**.

The players:
- **Resource Owner** — you, the user.
- **Client** — the app requesting access.
- **Authorization Server** — issues tokens (e.g. Google's login).
- **Resource Server** — holds the protected data (e.g. the API).

The main flow to know — **Authorization Code flow**:
1. The app redirects you to the authorization server to log in and consent.
2. It returns a short-lived **authorization code** to the app.
3. The app exchanges that code (plus a secret) for an **access token**.
4. The app calls the API with the access token; the API never sees your password.

You'll mostly *consume* OAuth (integrating "sign in with…") rather than build an
authorization server early on. The conceptual takeaway: **the app receives a
limited, expiring token instead of your credentials.**

**Access tokens vs. refresh tokens:** access tokens are short-lived (minutes) to
limit damage if leaked; a longer-lived **refresh token** is used to obtain new
access tokens without re-logging-in.

## 5. JWT — self-contained tokens

A **JWT (JSON Web Token)** is a compact, **signed** token format often used as the
access token. It has three base64url-encoded parts joined by dots:

```
header.payload.signature
```

- **Header** — metadata: the signing algorithm (e.g. `HS256`).
- **Payload** — the **claims**: data about the user/token. Standard claims include
  `sub` (subject/user id), `iat` (issued-at), `exp` (expiry), plus custom ones like
  `role`.
- **Signature** — computed from header + payload + a **secret** (or private key).

### The crucial property: signed, not encrypted
The signature makes a JWT **tamper-evident**: if anyone changes the payload, the
signature no longer matches and verification fails. The server can therefore trust
the token **without a database lookup** — it just verifies the signature with its
secret. This "stateless" verification is why JWTs scale well.

> ⚠️ **A JWT is signed, not encrypted.** The payload is only base64-encoded —
> anyone can read it. Never put secrets (passwords, sensitive data) in a JWT payload.

### Verification checks
When you verify a JWT you confirm: (1) the signature is valid (not tampered, right
secret), and (2) it hasn't expired (`exp`). Both are automatic in libraries like
PyJWT. Tampering → invalid-signature error; expiry → expired-token error.

### Symmetric vs asymmetric signing
- **HS256** — one shared secret signs *and* verifies (simplest; used in the demo).
- **RS256** — a private key signs, a public key verifies (better when many services
  need to verify but only one issues tokens).

## 6. Choosing a scheme (mental model)

| Scenario | Typical choice |
| --- | --- |
| Calling a third-party API (Anthropic/OpenAI) | Their **API key** |
| Protecting your own service for machine clients | An **API key** you issue |
| User login in a web/mobile app | **OAuth 2.0** + **JWT** access tokens |
| "Sign in with Google/GitHub" | **OAuth 2.0** (you're the client) |

## 7. Protecting an endpoint (tying back to FastAPI)

In FastAPI, auth is naturally expressed as a **dependency** (`Depends`): a function
that inspects the incoming credential and either returns the identity or raises
`HTTPException(401)`. Because dependencies run before the handler, an invalid key
never reaches your business logic — clean and reusable across endpoints.

**Security detail:** compare secrets with a **constant-time** comparison
(`hmac.compare_digest`) rather than `==`. Ordinary string comparison can leak
information through timing, enabling a timing attack to guess the key.

## 8. Why this matters for AI engineering

- You authenticate *to* providers with API keys on every request.
- You authenticate *your own* service's callers (keys or JWTs) so you can meter
  usage, enforce quotas, and bill.
- Leaked LLM keys are expensive — someone can run up real charges. Secret hygiene is
  a production-critical skill, not an afterthought.

## 9. Common mistakes and misconceptions

| Mistake | Reality |
| --- | --- |
| Hardcoding/committing API keys | Use `.env` + environment variables; git-ignore secrets. |
| Putting secrets in a JWT payload | JWTs are signed, not encrypted — payload is readable. |
| Confusing `401` and `403` | `401` = not authenticated; `403` = authenticated but not permitted. |
| Comparing keys with `==` | Use `hmac.compare_digest` to avoid timing attacks. |
| Long-lived tokens everywhere | Prefer short-lived access tokens + refresh tokens. |
| Thinking OAuth replaces API keys | Different tools: OAuth for delegated user auth; API keys for service auth. |

## 10. How to practice the theory

1. Run the JWT demo, decode the payload at jwt.io (or by base64-decoding the middle
   part) and confirm you can *read* it — proving it isn't encrypted.
2. Tamper with one character of the token and watch verification fail.
3. Protect a FastAPI endpoint with an API-key dependency and confirm a missing key
   returns `401` before any handler code runs.
