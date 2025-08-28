# backend/src/services/telegram_groups_service.py
from typing import Optional
from aiogram import Bot
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from ..models.telegram_group import TelegramGroup, TelegramGroupType
from ..models.community import Community

async def ensure_group_link(
    db: AsyncSession,
    bot: Bot,
    chat_id: int,                 # telegram_id группы/канала
    group_row: TelegramGroup,     # уже найденный/созданный ряд в БД
    force_new_invite: bool = False
) -> TelegramGroup:
    # Получаем актуальные данные чата
    chat = await bot.get_chat(chat_id)

    # Если есть публичный username — используем его как основную ссылку
    username = getattr(chat, "username", None)
    if username and username != group_row.username:
        group_row.username = username

    # Если нет username — нужен инвайт
    need_invite = not group_row.username
    if need_invite:
        if force_new_invite or not group_row.invite_link:
            # Требуются права админа с разрешением приглашать участников
            link_obj = await bot.create_chat_invite_link(chat_id=chat_id, name="Kommuna auto-link")
            group_row.invite_link = link_obj.invite_link

    # Обновим базовую информацию, если нужно
    if chat.title and chat.title != group_row.name:
        group_row.name = chat.title

    # Тип группы по Chat
    # supergroup|group|channel
    from ..models.telegram_group import TelegramGroupType
    if chat.type == "supergroup":
        group_row.type = TelegramGroupType.SUPERGROUP
    elif chat.type == "channel":
        group_row.type = TelegramGroupType.CHANNEL
    else:
        group_row.type = TelegramGroupType.GROUP

    await db.flush()
    return group_row
