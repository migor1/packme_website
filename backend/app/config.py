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

    # Private Wardrobe photo storage: 'local' (dev/localhost) or 's3' (Cloudflare R2 / AWS S3 presigned URLs)
    wardrobe_storage_backend: str = "local"
    wardrobe_local_dir: str = "local_wardrobe_media"
    wardrobe_max_items_per_user: int = 120
    wardrobe_s3_bucket: str = ""
    wardrobe_s3_endpoint_url: str = ""  # Set for Cloudflare R2: https://<account_id>.r2.cloudflarestorage.com
    wardrobe_s3_region: str = "auto"
    wardrobe_s3_access_key_id: str = ""
    wardrobe_s3_secret_access_key: str = ""

    admin_email: str = "admin@donepacking.app"
    admin_password: str = "ChangeMe123!"
    admin_display_name: str = "Admin"
    admin_portal_slug: str = "ops-k9m4v2x8"


@lru_cache
def get_settings() -> Settings:
    return Settings()
