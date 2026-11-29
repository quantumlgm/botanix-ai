import logging
import secrets
from typing import Annotated

from fastapi import Depends, Header, HTTPException, Request, status
from sqlalchemy import func, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.chat.models import Chat, ChatMessage
from app.api.users.models import User
from app.api.users.schemas import TelegramUserPayload
from app.core.config import settings
from app.core.functions import extract_object_key
from app.core.security import validate_init_data
from app.services.postgres import get_session
from app.services.s3 import delete_images

logger = logging.getLogger(__name__)


async def get_or_create_user(
    session: AsyncSession, payload: TelegramUserPayload
) -> User:
    tg_id = payload.telegram_id

    query = (
        insert(User)
        .values(
            telegram_id=tg_id,
            username=payload.username,
            first_name=payload.first_name,
        )
        .on_conflict_do_nothing(index_elements=[User.telegram_id])
        .returning(User)
    )
    result = await session.execute(query)
    user = result.scalar_one_or_none()

    if user is None:
        result = await session.execute(select(User).where(User.telegram_id == tg_id))
        user = result.scalar_one()

    await session.commit()
    return user


async def get_current_user(
    request: Request,
    session: Annotated[AsyncSession, Depends(get_session)],
    x_telegram_init_data: Annotated[
        str | None, Header(alias="X-Telegram-Init-Data")
    ] = None,
    x_bot_secret: Annotated[str | None, Header(alias="X-Bot-Secret")] = None,
    x_telegram_user_id: Annotated[
        int | None, Header(alias="X-Telegram-User-Id")
    ] = None,
) -> User:
    if x_bot_secret is not None:
        if not secrets.compare_digest(
            x_bot_secret, settings.BOT_INTERNAL_SECRET.get_secret_value()
        ):
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid bot secret",
            )

        if not x_telegram_user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing X-Telegram-User-Id header",
            )

        user_payload = TelegramUserPayload(
            telegram_id=x_telegram_user_id,
            first_name=request.headers.get("X-Telegram-First-Name", "Telegram User"),
            username=request.headers.get("X-Telegram-Username"),
        )
        user = await get_or_create_user(session=session, payload=user_payload)
        request.state.user_id = str(user.id)
        return user

    if not x_telegram_init_data:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing X-Telegram-Init-Data header",
        )

    user_payload = validate_init_data(
        init_data=x_telegram_init_data,
    )

    user = await get_or_create_user(session=session, payload=user_payload)
    request.state.user_id = str(user.id)

    return user


async def delete_user_account(session: AsyncSession, user: User) -> None:
    urls_query = (
        select(ChatMessage.image_urls)
        .join(Chat, ChatMessage.chat_id == Chat.id)
        .where(
            Chat.user_id == user.id,
            func.jsonb_array_length(ChatMessage.image_urls) > 0,
        )
    )
    urls_result = await session.execute(urls_query)
    object_keys = [
        key
        for urls in urls_result.scalars().all()
        for url in urls
        if (key := extract_object_key(url)) is not None
    ]

    await session.delete(user)
    await session.commit()

    if object_keys:
        deleted = await delete_images(object_keys)
        if not deleted:
            logger.warning(
                "Failed to delete S3 objects for user %s: %s",
                user.id,
                object_keys,
            )
