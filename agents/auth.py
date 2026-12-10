"""Who is calling the agent API, and with which role (DECISIONS.md 2026-12-08, login with Clerk).

Two modes, chosen by environment:
- **Clerk** (`CLERK_PUBLISHABLE_KEY` set): the front end sends the Clerk session token as `Authorization: Bearer`.
  It is verified with Clerk's public key: `CLERK_JWT_KEY` (PEM, no network) if set, else the instance's JWKS, whose
  URL is read from the publishable key. The role is `metadata.role` in the token, which the Clerk session token
  template must include (`{"metadata": "{{user.public_metadata}}"}`); a missing role means `visitor`.
- **Dev** (`PLANTMIND_AUTH=dev`, never the default): no Clerk; the token is `dev:<user id>:<role>`. For local work
  and tests before the Clerk keys exist. Ignored when Clerk is configured unless set explicitly.

With neither, every authenticated endpoint answers 503.
"""
from __future__ import annotations

import base64
import os
from dataclasses import dataclass
from functools import lru_cache
from typing import Literal

import jwt
from fastapi import Header, HTTPException

Role = Literal["visitor", "approver"]
ROLES: tuple[Role, ...] = ("visitor", "approver")


@dataclass(frozen=True)
class User:
    id: str
    role: Role

    @property
    def is_approver(self) -> bool:
        return self.role == "approver"


def mode() -> str | None:
    if os.environ.get("PLANTMIND_AUTH") == "dev":
        return "dev"
    if os.environ.get("CLERK_PUBLISHABLE_KEY") or os.environ.get("CLERK_JWT_KEY"):
        return "clerk"
    return None


def _role(value: object) -> Role:
    return value if value in ROLES else "visitor"


def jwks_url(publishable_key: str) -> str:
    """Clerk publishable keys are `pk_<env>_<base64 of '<frontend api host>$'>`."""
    encoded = publishable_key.split("_", 2)[2]
    host = base64.b64decode(encoded + "=" * (-len(encoded) % 4)).decode().rstrip("$")
    return f"https://{host}/.well-known/jwks.json"


@lru_cache(maxsize=4)
def _jwks_client(url: str) -> jwt.PyJWKClient:
    return jwt.PyJWKClient(url, cache_keys=True)


def verify_clerk(token: str) -> User:
    pem = os.environ.get("CLERK_JWT_KEY")
    try:
        if pem:
            key = pem.replace("\\n", "\n")
        else:
            key = _jwks_client(jwks_url(os.environ["CLERK_PUBLISHABLE_KEY"])).get_signing_key_from_jwt(token).key
        # 60 s of clock skew: a laptop's Docker VM clock lags after sleep, and Clerk tokens live only ~60 s anyway.
        claims = jwt.decode(token, key, algorithms=["RS256"], options={"require": ["sub", "exp"]}, leeway=60)
    except (jwt.PyJWTError, KeyError, ValueError) as e:
        raise HTTPException(401, f"invalid session token: {e}")
    parties = [p for p in os.environ.get("CLERK_AUTHORIZED_PARTIES", "").split(",") if p]
    if parties and claims.get("azp") not in parties:
        raise HTTPException(401, "session token from an unknown origin")
    meta = claims.get("metadata") or claims.get("public_metadata") or {}
    return User(claims["sub"], _role(meta.get("role") if isinstance(meta, dict) else None))


def verify_dev(token: str) -> User:
    parts = token.split(":")
    if len(parts) != 3 or parts[0] != "dev" or not parts[1]:
        raise HTTPException(401, "dev tokens look like dev:<user id>:<role>")
    return User(f"dev_{parts[1]}", _role(parts[2]))


def current_user(authorization: str | None = Header(default=None)) -> User:
    """FastAPI dependency: the verified caller."""
    m = mode()
    if m is None:
        raise HTTPException(503, "login not configured: set CLERK_PUBLISHABLE_KEY (or PLANTMIND_AUTH=dev locally)")
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "sign in first")
    token = authorization[7:].strip()
    return verify_dev(token) if m == "dev" else verify_clerk(token)
