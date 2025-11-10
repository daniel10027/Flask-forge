from __future__ import annotations
import os

DEFAULT_LIMIT = 20
MAX_LIMIT = 200

def env_str(key: str, default: str = "") -> str:
    return os.getenv(key, default)

def env_int(key: str, default: int) -> int:
    try:
        return int(os.getenv(key, str(default)))
    except Exception:
        return default
