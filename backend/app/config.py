from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


def _normalize_db_url(url: str) -> str:
    """Railway/Heroku inject `postgresql://` — psycopg v3 needs `postgresql+psycopg://`.
    Also handles the legacy `postgres://` prefix some platforms still use."""
    if url.startswith("postgres://"):
        url = "postgresql://" + url[len("postgres://"):]
    if url.startswith("postgresql://") and "+psycopg" not in url:
        url = "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://postgres:postgres@localhost:5432/nutricion"
    cors_origins: str = "http://localhost:3000"
    auto_seed: bool = True  # seed DB with foods + menus on first boot
    environment: str = "dev"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    @property
    def db_url(self) -> str:
        return _normalize_db_url(self.database_url)


@lru_cache
def get_settings() -> Settings:
    return Settings()
