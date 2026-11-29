from typing import Annotated

from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.users.models import User
from app.api.users.schemas import UserProfileResponse
from app.api.users.service import delete_user_account, get_current_user
from app.core.enums import RateLimit
from app.services.limiter import limiter
from app.services.postgres import get_session

router = APIRouter(prefix="/users", tags=["Users"])


@router.get(
    "/me", response_model=UserProfileResponse, summary="Get current user profile"
)
@limiter.limit(RateLimit.HIGH)
async def get_user_profile_handle(
    request: Request,
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    return current_user


@router.delete(
    "/me",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete current user account and all data",
)
@limiter.limit(RateLimit.LOW)
async def delete_user_profile_handle(
    request: Request,
    current_user: Annotated[User, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> Response:
    await delete_user_account(session=session, user=current_user)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
