# bot/src/routers/access.py
from aiogram import Router, F
from aiogram.filters import Command, CommandObject
from aiogram.types import Message, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.enums.parse_mode import ParseMode
import re

from ...db import async_session_maker
from ...services.access_service import (
    get_user_by_telegram_id,
    get_user_communities_summary,
)
from ...config import runtime

from src.database import get_db_session_context
from src.services.community_service import create_community_with_tables

router = Router(name="access")

def _is_superadmin(tg_id: int) -> bool:
    return tg_id in set(runtime.superadmins or [])

@router.message(Command("access"))
async def cmd_access(message: Message, command: CommandObject):
    admin_id = message.from_user.id if message.from_user else None
    if not admin_id or not _is_superadmin(admin_id):
        await message.answer("⛔ У вас нет прав для этой команды.")
        return

    args = (command.args or "").strip()
    m = re.match(r"^(\d+)$", args)
    if not m:
        await message.answer("Использование: /access <telegram_user_id>")
        return

    target_tg_id = int(m.group(1))

    async with async_session_maker() as session:
        user = await get_user_by_telegram_id(session, target_tg_id)
        if not user:
            await message.answer(f"Пользователь с TG ID <code>{target_tg_id}</code> не найден.", parse_mode=ParseMode.HTML)
            return

        summary = await get_user_communities_summary(session, user_id=user["id"])

    count = len(summary)
    lines = "\n".join(
        f"• {row['community_name']} — main: {row.get('main_group_name') or '—'}"
        for row in summary
    ) or "—"

    text = (
        "Запрос на выдачу доступа пользователю:\n"
        f"👤 <b>{user.get('first_name') or '—'} {user.get('last_name' or '')}</b> @{user.get('username') or '-'}\n"
        f"🆔 TG: <code>{target_tg_id}</code>\n\n"
        f"Его сообщества: <b>{count}</b>\n{lines}\n\n"
        "Выдать доступы?"
    )

    kb = InlineKeyboardBuilder()
    kb.button(text="✅ Да", callback_data=f"acc|ok|{target_tg_id}")
    kb.button(text="❌ Нет", callback_data=f"acc|no|{target_tg_id}")
    kb.adjust(2)

    await message.answer(text, reply_markup=kb.as_markup(), parse_mode=ParseMode.HTML)

@router.callback_query(F.data.startswith("acc|"))
async def on_access_decision(callback: CallbackQuery):
    admin_id = callback.from_user.id if callback.from_user else None
    if not admin_id or not _is_superadmin(admin_id):
        await callback.answer("Нет прав", show_alert=True)
        return

    try:
        _, action, raw_id = (callback.data or "").split("|", 2)
        target_tg_id = int(raw_id)
    except Exception:
        await callback.answer("Некорректные данные", show_alert=True)
        return

    if action == "no":
        await callback.message.edit_text("❌ Доступы не выданы.")
        await callback.answer("Ок, отменено")
        return

    if action == "ok":
        try:
            async with get_db_session_context() as db:
                community = await create_community_with_tables(
                    db=db,
                    owner_telegram_id=target_tg_id,
                )
            await callback.message.edit_text(
                f"✅ Доступ выдан. Создано сообщество ID={community.id}, key={community.table_key}."
            )
            await callback.answer('Готово')
        except Exception as e:
            await callback.message.edit_text(f"❌ Не удалось выдать доступ: {e!r}")
            await callback.answer('Ошибка выдачи доступов!')
        return

    await callback.answer("Неизвестное действие", show_alert=True)
