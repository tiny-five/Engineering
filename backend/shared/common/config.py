from __future__ import annotations

from functools import lru_cache
from typing import Literal, Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: Literal["local", "dev", "staging", "prod"] = "local"

    database_url: str = Field(default="sqlite+aiosqlite:///./local.db", alias="DATABASE_URL")
    ops_database_url: str = Field(default="sqlite+aiosqlite:///./local_ops.db", alias="OPS_DATABASE_URL")

    jwt_secret: str = Field(alias="JWT_SECRET")
    encryption_salt: str = Field(alias="ENCRYPTION_SALT")

    redis_url: str = Field(default="redis://localhost:6379/0", alias="REDIS_URL")
    minio_endpoint: Optional[str] = Field(default=None, alias="MINIO_ENDPOINT")
    minio_access_key: Optional[str] = Field(default=None, alias="MINIO_ACCESS_KEY")
    minio_secret_key: Optional[str] = Field(default=None, alias="MINIO_SECRET_KEY")
    minio_bucket: str = Field(default="kid-basketball", alias="MINIO_BUCKET")

    openai_api_key: Optional[str] = Field(default=None, alias="OPENAI_API_KEY")
    claude_api_key: Optional[str] = Field(default=None, alias="CLAUDE_API_KEY")

    wechat_mch_id: Optional[str] = Field(default=None, alias="WECHAT_MCH_ID")
    wechat_app_id: Optional[str] = Field(default=None, alias="WECHAT_APP_ID")
    wechat_v3_key: Optional[str] = Field(default=None, alias="WECHAT_V3_KEY")
    wechat_private_key_path: Optional[str] = Field(default=None, alias="WECHAT_PRIVATE_KEY_PATH")
    wechat_serial_no: Optional[str] = Field(default=None, alias="WECHAT_SERIAL_NO")
    wechat_notify_url: Optional[str] = Field(default=None, alias="WECHAT_NOTIFY_URL")

    alipay_app_id: Optional[str] = Field(default=None, alias="ALIPAY_APP_ID")
    alipay_private_key: Optional[str] = Field(default=None, alias="ALIPAY_PRIVATE_KEY")
    alipay_public_key: Optional[str] = Field(default=None, alias="ALIPAY_PUBLIC_KEY")

    metrics_hmac_secret: str = Field(default="dev-metrics-secret", alias="METRICS_HMAC_SECRET")
    request_timeout_seconds: int = Field(default=20, alias="REQUEST_TIMEOUT_SECONDS")

    @property
    def is_local(self) -> bool:
        return self.app_env in {"local", "dev"}

def get_settings() -> Settings:
    return Settings()
