# bot/src/config.py
from pydantic import BaseModel
from typing import List

class RuntimeConfig(BaseModel):
    superadmins: List[int] = []

runtime = RuntimeConfig()

def configure_from_backend(*, superadmins: list[int]) -> None:
    runtime.superadmins = list(superadmins)
