# bot/src/services/access_service.py
from typing import List, Dict, Any, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text

async def get_user_by_telegram_id(session: AsyncSession, tg_id: int) -> Optional[Dict[str, Any]]:
    res = await session.execute(
        text("""
            SELECT id, username, first_name, last_name 
            FROM users
            WHERE telegram_id = :tg_id
            LIMIT 1
        """),
        {"tg_id": tg_id},
    )
    row = res.mappings().first()
    return dict(row) if row else None

async def get_user_communities_summary(session: AsyncSession, user_id: int) -> List[Dict[str, Any]]:
    """
    Возвращает список коммун, где пользователь является админом/владельцем/модератором,
    с краткой информацией: table_key, domain, названия групп, бот и т.п.
    Поля соответствуют твоим моделям.
    """
    q = text("""
        SELECT
            c.id AS community_id,
            c.table_key AS table_key,
            c.domain AS domain,
            tg_main.name AS main_group_name,
            tg_add.name AS additional_group_name,
            tb.username AS bot_username,
            tb.telegram_id AS bot_telegram_id
        FROM community_admins ca
        JOIN communities c
          ON c.id = ca.community_id
         AND c.deleted_at IS NULL
        LEFT JOIN telegram_groups tg_main
          ON tg_main.id = c.main_group_id
         AND tg_main.deleted_at IS NULL
        LEFT JOIN telegram_groups tg_add
          ON tg_add.id = c.additional_group_id
         AND tg_add.deleted_at IS NULL
        LEFT JOIN telegram_bots tb
          ON tb.id = c.telegram_bot_id
         AND tb.deleted_at IS NULL
        WHERE ca.user_id = :uid
          AND ca.deleted_at IS NULL
        ORDER BY c.domain, c.id
    """)
    res = await session.execute(q, {"uid": user_id})
    return [dict(r) for r in res.mappings().all()]
