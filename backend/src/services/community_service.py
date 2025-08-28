# backend/src/services/community_service.py
from __future__ import annotations

import logging
import secrets
import string
from typing import Optional

from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from ..models.user import User
from ..models.community import Community
from ..models.community_admin import CommunityAdmin, CommunityRole  # если используешь Enum ролей, подставь его здесь
from .community_tables import (
    generate_unique_table_key,
    create_tables_for_key,
    drop_tables_for_key,
)
# Примечание: фактическая логика DDL/создания таблиц берётся из dynamic_tables.py вашего проекта,
# за обоснование см. модуль dynamic_tables (генератор ключей, create_community_tables и пр.). :contentReference[oaicite:1]{index=1}
logger = logging.getLogger(__name__)

# ========= Генерация домена с проверкой =========
_ALPHABET = string.ascii_lowercase + string.digits  # [a-z0-9]

def _rand_slug(length: int = 6) -> str:
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))

async def domain_exists(db: AsyncSession, domain: str) -> bool:
    q = select(func.count(Community.id)).where(
        Community.domain == domain,
        Community.deleted_at.is_(None),
    )
    return bool(await db.scalar(q))

async def generate_unique_domain(db: AsyncSession, *, prefix: str = "c", length: int = 6, max_tries: int = 20) -> str:
    """
    Возвращает свободный домен (например: c-1a2b3c).
    """
    for _ in range(max_tries):
        candidate = f"{prefix}-{_rand_slug(length)}"
        if not await domain_exists(db, candidate):
            return candidate
    raise RuntimeError("Не удалось подобрать уникальный domain (слишком много попыток)")


# ========= Основной сервис =========

async def create_community_with_tables(
    db: AsyncSession,
    owner_telegram_id: int,
    *,
    domain: Optional[str] = None,
    table_key: Optional[str] = None,
    max_insert_retries: int = 5,
) -> Community:
    """
    Создаёт Community и физический набор таблиц.

    Гарантии:
    - owner_id обязателен -> ищем User по telegram_id
    - domain и table_key генерируются при необходимости и проверяются на уникальность
    - при любых гонках по уникальным ограничениями ловим IntegrityError и пробуем ещё раз
    """

    # 1) Ищем владельца (user)
    user = await db.scalar(select(User).where(User.telegram_id == owner_telegram_id))
    if not user:
        raise ValueError(f"User with telegram_id={owner_telegram_id} not found")

    # 2) Предварительные значения
    current_domain = domain or await generate_unique_domain(db)
    current_key = table_key or await generate_unique_table_key(db)

    # 3) Пытаемся создать таблицы и записать Community, при коллизиях — повтор
    for attempt in range(1, max_insert_retries + 1):
        tables_created = False
        try:
            # 3.1) Создаём физические динамические таблицы ПОД ЭТОТ ключ
            # (в твоём модуле dynamic_tables это делает factory.create_community_tables)
            await create_tables_for_key(current_key)
            tables_created = True

            # 3.2) Записываем Community (owner_id и domain обязательны по модели)
            community = Community(
                table_key=current_key,
                owner_id=user.id,
                domain=current_domain,
            )
            db.add(community)
            await db.flush()  # получим ID

            # 3.3) Зеркалим факт владения в ролевой таблице
            db.add(CommunityAdmin(
                community_id=community.id,
                user_id=user.id,
                role=CommunityRole.OWNER,  # подставь enum/константу при наличии
            ))

            await db.commit()
            await db.refresh(community)
            logger.info("✅ Community %s создан (attempt=%s)", community.id, attempt)
            return community

        except IntegrityError as e:
            # Откатываем транзакцию и пробуем заново с новыми значениями,
            # если это «ожидаемая» коллизия по уникальности.
            await db.rollback()

            # на всякий случай чистим таблицы текущего ключа (чтобы не оставлять «хвосты»)
            if tables_created:
                try:
                    await drop_tables_for_key(current_key)
                    logger.warning("🧹 Откат: удалены таблицы для ключа %s", current_key)
                except Exception as drop_err:
                    logger.error("Не удалось удалить таблицы %s: %s", current_key, drop_err)
            err = str(getattr(e, "orig", e)).lower()
            if "domain" in err and ("unique" in err or "duplicate" in err):
                domain_val = await generate_unique_domain(db)
                continue
            if ("table_key" in err or "table key" in err) and ("unique" in err or "duplicate" in err):
                key_val = await generate_unique_table_key(db)
                continue
            # Любая другая ошибка — наружу
            raise

        except Exception as e:
            # Любая другая ошибка — откат + дроп физики + проброс ошибки
            await db.rollback()
            if tables_created:
                try:
                    await drop_tables_for_key(current_key)
                    logger.warning("🧹 Откат: удалены таблицы для ключа %s из-за ошибки: %s", current_key, e)
                except Exception as drop_err:
                    logger.error("Не удалось удалить таблицы %s после ошибки: %s", current_key, drop_err)
            raise

    raise RuntimeError("Не удалось создать сообщество: слишком много попыток вставки с уникальными конфликтами")
