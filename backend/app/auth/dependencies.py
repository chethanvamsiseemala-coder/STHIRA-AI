import httpx

from fastapi import Depends, HTTPException, status

from fastapi.security import (
    HTTPAuthorizationCredentials,
    HTTPBearer,
)

from pydantic import ValidationError

from app.core.config import settings
from app.schemas.auth import AuthenticatedUser


bearer_scheme = HTTPBearer(auto_error=False)


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None =
    Depends(bearer_scheme),
) -> AuthenticatedUser:

    if credentials is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Authentication required",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if (
        not settings.SUPABASE_URL
        or not settings.SUPABASE_PUBLISHABLE_KEY
    ):
        raise HTTPException(
            status_code=503,
            detail="Authentication service is not configured",
        )

    token = credentials.credentials

    headers = {
        "apikey": settings.SUPABASE_PUBLISHABLE_KEY,
        "Authorization": f"Bearer {token}",
    }

    try:
        async with httpx.AsyncClient(
            timeout=10.0
        ) as client:

            response = await client.get(
                f"{settings.SUPABASE_URL}/auth/v1/user",
                headers=headers,
            )

    except httpx.RequestError:
        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable",
        )

    if response.status_code in (400, 401, 403):
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired access token",
            headers={"WWW-Authenticate": "Bearer"},
        )

    if response.status_code == 429:
        raise HTTPException(
            status_code=429,
            detail="Too many authentication requests",
        )

    if response.status_code != 200:
        raise HTTPException(
            status_code=503,
            detail="Unable to validate authentication",
        )

    try:
        data = response.json()

        if not isinstance(data, dict):
            raise ValueError("Invalid user response")

        metadata = data.get("user_metadata") or {}

        if not isinstance(metadata, dict):
            metadata = {}

        user = AuthenticatedUser(
            id=data["id"],
            email=data.get("email"),
            full_name=metadata.get("full_name"),
            email_verified=bool(
                data.get("email_confirmed_at")
            ),
        )

    except (
        ValueError,
        KeyError,
        TypeError,
        ValidationError,
    ):
        raise HTTPException(
            status_code=503,
            detail="Invalid authentication response",
        )

    if not user.email_verified:
        raise HTTPException(
            status_code=403,
            detail="Email verification required",
        )

    return user