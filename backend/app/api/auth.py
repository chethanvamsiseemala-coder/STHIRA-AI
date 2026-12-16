from fastapi import APIRouter, Depends

from app.auth.dependencies import get_current_user
from app.schemas.auth import AuthenticatedUser


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"],
)


@router.get(
    "/me",
    response_model=AuthenticatedUser,
)
async def get_authenticated_user(
    current_user: AuthenticatedUser =
    Depends(get_current_user),
):
    return current_user