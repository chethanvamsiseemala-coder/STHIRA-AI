import httpx

from fastapi import HTTPException

from app.core.config import settings


class SupabaseClient:

    def __init__(self, access_token: str):

        self.base_url = (
            f"{settings.SUPABASE_URL}/rest/v1"
        )

        self.headers = {
            "apikey": settings.SUPABASE_PUBLISHABLE_KEY,
            "Authorization": f"Bearer {access_token}",
            "Content-Type": "application/json",
            "Prefer": "return=representation",
        }

    async def request(
        self,
        method: str,
        table: str,
        params: dict | None = None,
        payload: dict | None = None,
    ):

        try:
            async with httpx.AsyncClient(
                timeout=15.0
            ) as client:

                response = await client.request(
                    method=method,
                    url=f"{self.base_url}/{table}",
                    headers=self.headers,
                    params=params,
                    json=payload,
                )

        except httpx.RequestError:
            raise HTTPException(
                status_code=503,
                detail="Database service unavailable",
            )

        if response.status_code == 401:
            raise HTTPException(
                status_code=401,
                detail="Authentication expired",
            )

        if response.status_code == 403:
            raise HTTPException(
                status_code=403,
                detail="Access denied",
            )

        if response.status_code == 409:
            raise HTTPException(
                status_code=409,
                detail="Database record conflict",
            )

        if response.status_code == 400:
            raise HTTPException(
                status_code=400,
                detail="Invalid database request",
            )

        if response.status_code == 429:
            raise HTTPException(
                status_code=429,
                detail="Too many database requests",
            )

        if not response.is_success:
            raise HTTPException(
                status_code=502,
                detail="Database operation failed",
            )

        if not response.content:
            return []

        try:
            return response.json()

        except ValueError:
            raise HTTPException(
                status_code=502,
                detail="Invalid database response",
            )

    async def select(
        self,
        table: str,
        params: dict,
    ):
        return await self.request(
            method="GET",
            table=table,
            params=params,
        )

    async def insert(
        self,
        table: str,
        payload: dict,
    ):
        return await self.request(
            method="POST",
            table=table,
            payload=payload,
        )

    async def update(
        self,
        table: str,
        params: dict,
        payload: dict,
    ):
        return await self.request(
            method="PATCH",
            table=table,
            params=params,
            payload=payload,
        )
    async def rpc(
        self,
        function_name: str,
        payload: dict,
    ):

        return await self.request(
            method="POST",
            table=f"rpc/{function_name}",
            payload=payload,
        )