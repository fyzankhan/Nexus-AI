from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import jwt
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import PyJWKClient

from .config import get_settings

bearer = HTTPBearer(auto_error=False)


@dataclass(frozen=True)
class UserContext:
    oid: str
    tenant_id: str
    email: str | None
    name: str | None
    roles: frozenset[str]
    employee_id: str | None = None

    @property
    def is_admin(self) -> bool:
        return get_settings().entra_admin_role in self.roles


def _unauthorized(detail: str = "Authentication required") -> HTTPException:
    return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=detail, headers={"WWW-Authenticate": "Bearer"})


@lru_cache(maxsize=4)
def _jwk_client(tenant_id: str) -> PyJWKClient:
    return PyJWKClient(f"https://login.microsoftonline.com/{tenant_id}/discovery/v2.0/keys", cache_jwk_set=True, lifespan=86400)


def _issuer(tenant_id: str) -> str:
    return f"https://login.microsoftonline.com/{tenant_id}/v2.0"


def _decode_token(token: str) -> dict[str, Any]:
    settings = get_settings()
    if not settings.entra_tenant_id or not settings.entra_api_audience:
        raise HTTPException(status_code=503, detail="Microsoft Entra ID is not configured")
    try:
        signing_key = _jwk_client(settings.entra_tenant_id).get_signing_key_from_jwt(token)
        claims = jwt.decode(token, signing_key.key, algorithms=["RS256"], audience=settings.entra_api_audience, issuer=_issuer(settings.entra_tenant_id), options={"require": ["exp", "iat", "iss", "aud", "tid", "oid"]})
    except HTTPException:
        raise
    except Exception as exc:
        raise _unauthorized("Invalid access token") from exc
    if claims.get("tid") != settings.entra_tenant_id:
        raise _unauthorized("Token tenant is not allowed")
    return claims


def get_current_user(credentials: HTTPAuthorizationCredentials | None = Depends(bearer)) -> UserContext:
    settings = get_settings()
    if not settings.auth_enabled:
        return UserContext(oid="local-admin", tenant_id="local", email=None, name="Local administrator", roles=frozenset({settings.entra_admin_role}))
    if not credentials or credentials.scheme.lower() != "bearer":
        raise _unauthorized()
    claims = _decode_token(credentials.credentials)
    roles = frozenset(str(role) for role in claims.get("roles", []))
    allowed_roles = {settings.entra_admin_role, settings.entra_employee_role}
    if not roles.intersection(allowed_roles):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="A Nexus application role is required")
    return UserContext(oid=str(claims["oid"]), tenant_id=str(claims["tid"]), email=claims.get("preferred_username") or claims.get("email"), name=claims.get("name"), roles=roles, employee_id=claims.get("employee_id"))


def require_admin(user: UserContext = Depends(get_current_user)) -> UserContext:
    if not user.is_admin:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Administrator role required")
    return user
