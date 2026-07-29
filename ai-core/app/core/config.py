# backend/app/core/settings.py
from __future__ import annotations

import secrets
import warnings
from functools import lru_cache
from typing import Annotated, Any, Literal, Self

from pydantic import (
    AnyUrl,
    BeforeValidator,
    PostgresDsn,
    computed_field,
    model_validator,
)
from pydantic_settings import BaseSettings, SettingsConfigDict


def parse_cors(v: Any) -> list[str] | str:
    if isinstance(v, str) and not v.startswith("["):
        return [o.strip() for o in v.split(",")]
    elif isinstance(v, list | str):
        return v
    raise ValueError(f"Invalid CORS value: {v}")


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="../.env",  # Top-level .env file
        case_sensitive=True,
        env_ignore_empty=True,
        extra="ignore",
    )
    # ---- App ----
    LLM_PROVIDER: Literal["ollama", "openai", "azure-openai"] = "ollama"
    LLM_HOST: str = "http://localhost:8000"
    LLM_API_STR: str = "/api/v1"
    ENVIRONMENT: Literal["local", "staging", "production"] = "local"
    PROJECT_NAME: str = "RMIT Career Chatbot"

    # ---- Security/CORS ----
    SECRET_KEY: str = secrets.token_urlsafe(32)
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7  # 7 days
    BACKEND_HOST: str = "http://localhost:8000"
    BACKEND_CORS_ORIGINS: Annotated[
        list[AnyUrl] | str, BeforeValidator(parse_cors)
    ] = []

    # ---- LLM Configuration ----
    LLM_MODEL: str = "gpt-oss:20b"
    LLM_API_KEY: str = ""
    LLM_EMBEDDING_MODEL: str = "llama3"
    LLM_MAX_COMPLETION_TOKENS: int | None = None
    LLM_EMBEDDING_PROVIDER: Literal["ollama", "openai", "azure-openai"] = "ollama"

    # ---- Azure OpenAI Configuration ----
    AZURE_OPENAI_ENDPOINT: str = ""
    AZURE_OPENAI_API_KEY: str = ""
    AZURE_OPENAI_DEPLOYMENT: str = ""
    AZURE_OPENAI_API_VERSION: str = ""
    # ---- Postgres ----
    POSTGRES_SERVER: str = "localhost"
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = ""
    POSTGRES_DB: str = "career_chatbot"
    POSTGRES_PORT: int = 5432

    # ---- Ops ----
    ENABLE_METRICS: bool | None = False
    SENTRY_DSN: AnyUrl | None = None

    # ---- Helpers ----
    @computed_field  # type: ignore[prop-decorator]
    @property
    def all_cors_origins(self) -> list[str]:
        # return [str(origin) for origin in self.BACKEND_CORS_ORIGINS] + [
        #     self.BACKEND_HOST
        # ]
        return ["*"]

    @computed_field  # type: ignore[prop-decorator]
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return PostgresDsn.build(
            scheme="postgresql",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
            query="sslmode=require" if self.ENVIRONMENT != "local" else None,
        )

    # ---- Guards ----
    def _check_default_secret(self, var_name: str, value: str | None) -> None:
        if value == "change_me":
            message = f"{var_name} is set to the default value. This should be changed, at least for deployments."
            if self.ENVIRONMENT == "local":
                warnings.warn(message, stacklevel=1)
            else:
                raise ValueError(message)

    @model_validator(mode="after")
    def _check_secrets(self) -> Self:
        self._check_default_secret("SECRET_KEY", self.SECRET_KEY)
        self._check_default_secret("POSTGRES_PASSWORD", self.POSTGRES_PASSWORD)
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
