"""Configuration for one application and authorization context."""

from typing import Literal

from pydantic import Field, SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_prefix="PDD_",
        env_file=".env",
        env_file_encoding="utf-8",
        env_ignore_empty=True,
        extra="ignore",
        hide_input_in_errors=True,
        allow_inf_nan=False,
        frozen=True,
    )

    client_id: str | None = None
    client_secret: SecretStr | None = None
    access_token: SecretStr | None = None
    pid: str | None = None
    granted_scopes: str | None = None
    image_search_provider: str | None = None
    image_search_api_key: SecretStr | None = None
    image_search_base_url: str | None = None
    image_upload_bucket: str | None = None
    gateway_overrides: dict[str, Literal["router", "ark", "upload"]] = Field(default_factory=dict)
    timeout: float = Field(default=30.0, gt=0)
    max_retries: int = Field(default=3, ge=0, le=20)
    max_concurrency: int = Field(default=5, ge=1)
    requests_per_second: float = Field(default=5.0, gt=0)
    cache_enabled: bool = True
    cache_ttl: float = Field(default=300.0, ge=0)
    cache_max_entries: int = Field(default=256, ge=1)
