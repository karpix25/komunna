import logging

from aiogram import Dispatcher
from .handlers.start import router as start_router
from .handlers.access import router as access_router


def build_dispatcher() -> Dispatcher:
    dp = Dispatcher()
    dp.include_router(start_router)
    dp.include_router(access_router)
    return dp