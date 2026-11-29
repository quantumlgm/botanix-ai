from collections.abc import Sequence


from fastapi import HTTPException, status
from sqlalchemy import func, select
from uuid import UUID
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.chat.models import Chat, ChatMessage
from app.core.functions import extract_object_key
from app.services.s3 import delete_images


async def create_chat(
    session: AsyncSession, user_id: UUID, title: str, plant_context: str | None = None
) -> Chat:
    chat = Chat(title=title, user_id=user_id, plant_context=plant_context)

    session.add(chat)
    await session.commit()
    await session.refresh(chat)

    return chat


async def get_user_chat(
    session: AsyncSession,
    chat_id: UUID,
    user_id: UUID,
) -> Chat:
    query = select(Chat).where(Chat.user_id == user_id, Chat.id == chat_id)
    result = await session.execute(query)
    chat_record = result.scalar_one_or_none()

    if chat_record is None:
        raise HTTPException(
            detail="Chat not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    return chat_record


async def get_user_chats(session: AsyncSession, user_id: UUID) -> Sequence[Chat]:
    query = (
        select(Chat)
        .where(Chat.user_id == user_id)
        .order_by(Chat.updated_at.desc())
    )
    result = await session.execute(query)
    return result.scalars().all()


async def get_chat_messages(
    session: AsyncSession,
    chat_id: UUID,
    limit: int | None = None,
    offset: int = 0,
) -> Sequence[ChatMessage]:
    query = (
        select(ChatMessage)
        .where(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.created_at.desc())
        .offset(offset)
    )

    if limit is not None:
        query = query.limit(limit)

    result = await session.execute(query)
    messages = result.scalars().all()

    return list(reversed(messages))


async def delete_chat(session: AsyncSession, user_id: UUID, chat_id: UUID) -> None:
    query = select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
    result = await session.execute(query)
    chat = result.scalar_one_or_none()

    if chat is None:
        raise HTTPException(
            detail="Chat not found",
            status_code=status.HTTP_404_NOT_FOUND,
        )

    urls_query = select(ChatMessage.image_urls).where(
        ChatMessage.chat_id == chat_id,
        func.jsonb_array_length(ChatMessage.image_urls) > 0,
    )
    urls_result = await session.execute(urls_query)
    object_keys = [
        key
        for urls in urls_result.scalars().all()
        for url in urls
        if (key := extract_object_key(url)) is not None
    ]

    await session.delete(chat)
    await session.commit()
    
    await delete_images(object_keys)
