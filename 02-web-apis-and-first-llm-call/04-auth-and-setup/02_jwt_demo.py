"""
02_jwt_demo.py
==============
Create, sign, decode, and verify a JWT (JSON Web Token). See how signing makes
tokens tamper-evident and how expiry works.

Run it:  python 02_jwt_demo.py

A JWT has three base64url parts joined by dots:  header.payload.signature
The signature is computed from header+payload+SECRET, so anyone changing the
payload without the secret produces an invalid signature.
"""

from __future__ import annotations

import time
from datetime import datetime, timedelta, timezone

import jwt  # PyJWT

SECRET = "change-me-to-a-long-random-string"
ALGORITHM = "HS256"


def create_token(user_id: str, expires_in_seconds: int = 3600) -> str:
    now = datetime.now(timezone.utc)
    payload = {
        "sub": user_id,                                   # subject (who the token is about)
        "iat": now,                                       # issued at
        "exp": now + timedelta(seconds=expires_in_seconds),  # expiry
        "role": "user",
    }
    return jwt.encode(payload, SECRET, algorithm=ALGORITHM)


def verify_token(token: str) -> dict:
    # This checks the signature AND the expiry automatically.
    return jwt.decode(token, SECRET, algorithms=[ALGORITHM])


if __name__ == "__main__":
    token = create_token("user-123")
    print("=== A signed JWT ===")
    print(token)
    print("\nNotice the 3 dot-separated parts: header.payload.signature")

    print("\n=== Verifying a valid token ===")
    print("decoded payload:", verify_token(token))

    print("\n=== Tampering breaks the signature ===")
    header, payload, signature = token.split(".")
    tampered = f"{header}.{payload}xxx.{signature}"
    try:
        verify_token(tampered)
    except jwt.InvalidTokenError as exc:
        print("rejected tampered token:", type(exc).__name__)

    print("\n=== Wrong secret is rejected ===")
    try:
        jwt.decode(token, "wrong-secret", algorithms=[ALGORITHM])
    except jwt.InvalidSignatureError as exc:
        print("rejected wrong secret:", type(exc).__name__)

    print("\n=== Expiry is enforced ===")
    short = create_token("user-123", expires_in_seconds=1)
    time.sleep(2)
    try:
        verify_token(short)
    except jwt.ExpiredSignatureError:
        print("rejected expired token: ExpiredSignatureError")
