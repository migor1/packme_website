from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "DonePacking API"
    app_env: str = "development"

    database_url: str = "postgresql+psycopg://setandzip:setandzip@db:5432/setandzip"

    jwt_secret: str = "dev-only-change-me-at-least-32-chars-secret"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24 * 7  # 7 days
    cookie_name: str = "donepacking_session"
    cookie_secure: bool = False
    cookie_samesite: str = "lax"

    allow_public_signup: bool = True

    intro_video_url: str = ""
    intro_video_poster_url: str = ""

    admin_email: str = "admin@donepacking.app"
    admin_password: str = "ChangeMe123!"
    admin_display_name: str = "Admin"
    admin_portal_slug: str = "ops-k9m4v2x8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
