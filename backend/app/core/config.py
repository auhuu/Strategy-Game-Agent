from functools import lru_cache
from os import getenv
from typing import List

from backend.app.core.env_loader import load_env_file


load_env_file()


def _split_csv(value: str) -> List[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


class Settings:
    app_name: str = "AI Strategy Game Agent"
    api_version: str = "0.1.0"
    cors_allowed_origins: List[str]
    database_url: str

    def __init__(self) -> None:
        self.cors_allowed_origins = _split_csv(
            getenv("CORS_ALLOWED_ORIGINS", "http://localhost:3000,http://127.0.0.1:3000")
        )
        self.database_url = getenv("DATABASE_URL", "sqlite:///./data/app.db")


@lru_cache
def get_settings() -> Settings:
    return Settings()
