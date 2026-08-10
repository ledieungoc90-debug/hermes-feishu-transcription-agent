from pathlib import Path

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


_PLACEHOLDERS = {
    "replace_me",
    "cli_replace_me",
    "replace_with_random_32_byte_value",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.local",
        env_file_encoding="utf-8",
        extra="ignore",
        frozen=True,
    )

    feishu_app_id: str = Field(alias="FEISHU_APP_ID")
    feishu_app_secret: SecretStr = Field(alias="FEISHU_APP_SECRET")
    hermes_api_url: str = Field(alias="HERMES_API_URL")
    hermes_api_key: SecretStr = Field(alias="HERMES_API_KEY")
    hermes_model_id: str = Field(alias="HERMES_MODEL_ID")
    bridge_db_path: Path = Field(alias="BRIDGE_DB_PATH")

    @field_validator("hermes_api_url")
    @classmethod
    def require_loopback_hermes(cls, value: str) -> str:
        normalized = value.rstrip("/")
        if not normalized.startswith("http://127.0.0.1:"):
            raise ValueError("Hermes API URL must use 127.0.0.1")
        return normalized

    @field_validator(
        "feishu_app_id",
        "feishu_app_secret",
        "hermes_api_key",
        "hermes_model_id",
        mode="before",
    )
    @classmethod
    def reject_placeholders(cls, value: object) -> object:
        raw = value.get_secret_value() if isinstance(value, SecretStr) else str(value)
        if raw.strip().lower() in _PLACEHOLDERS:
            raise ValueError("placeholder values are not allowed")
        return value
