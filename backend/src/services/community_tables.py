# backend/src/services/community_tables.py
from __future__ import annotations

from typing import Optional
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from .dynamic_tables import dynamic_table_manager, DynamicTableFactory
from ..models.community import Community

# ВАЖНО:
# dynamic_table_manager и DynamicTableFactory приходят из твоего модуля динамических таблиц,
# где уже реализовано фактическое создание DDL (create_community_tables, verify, drop и т.д.).
# см. backend/src/services/dynamic_tables.py

async def table_key_exists(db: AsyncSession, table_key: str) -> bool:
    """Проверяем занятость ключа на уровне бизнес-модели (таблица communities)."""
    q = select(func.count(Community.id)).where(
        Community.table_key == table_key,
        Community.deleted_at.is_(None),
    )
    return bool(await db.scalar(q))

async def generate_unique_table_key(db: AsyncSession, *, max_tries: int = 20) -> str:
    """
    Генерация "свободного" ключа таблиц с проверкой в БД.
    Используем родной фабричный генератор (comm_<uuid8>) и не полагаемся только на него.
    """
    for _ in range(max_tries):
        candidate = DynamicTableFactory.generate_table_key()
        if not await table_key_exists(db, candidate):
            return candidate
    raise RuntimeError("Не удалось подобрать уникальный table_key (слишком много попыток)")

async def create_tables_for_key(table_key: str) -> None:
    """
    Создаёт набор таблиц для ПЕРЕДАННОГО ключа (без генерации).
    Полезно, когда мы заранее выбрали/зафиксировали key.
    """
    await dynamic_table_manager.factory.create_community_tables(table_key)

async def ensure_tables_for_key(table_key: str) -> None:
    """
    Идём «проверить или создать» — если набор таблиц отсутствует, создаём.
    Удобно для повторных вызовов/идемпотентности.
    """
    ok = await dynamic_table_manager.verify_community_tables(table_key)
    if not ok:
        await dynamic_table_manager.factory.create_community_tables(table_key)

# Новое: явный дроп набора таблиц по ключу
async def drop_tables_for_key(table_key: str) -> None:
    await dynamic_table_manager.factory.drop_community_tables(table_key)
