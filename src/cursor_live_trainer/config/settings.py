"""Application configuration via Pydantic Settings."""

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Central application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    app_name: str = Field(default="Cursor Live Trainer", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")

    openai_api_key: str = Field(default="", alias="OPENAI_API_KEY")
    anthropic_api_key: str = Field(default="", alias="ANTHROPIC_API_KEY")

    model_name: str = Field(default="gpt-4o", alias="MODEL_NAME")
    embedding_model: str = Field(default="text-embedding-3-small", alias="EMBEDDING_MODEL")
    llm_provider: Literal["openai", "anthropic"] = Field(default="openai", alias="LLM_PROVIDER")

    vector_db_path: Path = Field(default=Path("./data/chroma"), alias="VECTOR_DB_PATH")
    sqlite_path: Path = Field(default=Path("./data/app.db"), alias="SQLITE_PATH")
    upload_dir: Path = Field(default=Path("./data/uploads"), alias="UPLOAD_DIR")

    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    chunk_size: int = Field(default=1000, alias="CHUNK_SIZE", ge=100)
    chunk_overlap: int = Field(default=200, alias="CHUNK_OVERLAP", ge=0)
    top_k: int = Field(default=5, alias="TOP_K", ge=1)
    summary_top_k: int = Field(default=15, alias="SUMMARY_TOP_K", ge=1)
    similarity_threshold: float = Field(default=0.25, alias="SIMILARITY_THRESHOLD", ge=0.0, le=1.0)
    temperature: float = Field(default=0.1, alias="TEMPERATURE", ge=0.0, le=2.0)
    max_tokens: int = Field(default=1024, alias="MAX_TOKENS", ge=1)
    max_upload_size_mb: int = Field(default=50, alias="MAX_UPLOAD_SIZE_MB", ge=1)
    max_conversation_history: int = Field(default=10, alias="MAX_CONVERSATION_HISTORY", ge=1)

    allowed_document_extensions: str = Field(
        default="docx",
        alias="ALLOWED_DOCUMENT_EXTENSIONS",
    )
    cors_origins: str = Field(default="*", alias="CORS_ORIGINS")

    @field_validator("vector_db_path", "sqlite_path", "upload_dir", mode="before")
    @classmethod
    def parse_path(cls, value: str | Path) -> Path:
        return Path(value)

    @property
    def allowed_extensions_list(self) -> list[str]:
        return [
            ext.strip().lower()
            for ext in self.allowed_document_extensions.split(",")
            if ext.strip()
        ]

    @property
    def cors_origins_list(self) -> list[str]:
        if self.cors_origins.strip() == "*":
            return ["*"]
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]

    @property
    def max_upload_size_bytes(self) -> int:
        return self.max_upload_size_mb * 1024 * 1024

    @property
    def database_url(self) -> str:
        return f"sqlite+aiosqlite:///{self.sqlite_path.as_posix()}"

    def ensure_directories(self) -> None:
        """Create required data directories if they do not exist."""
        self.vector_db_path.mkdir(parents=True, exist_ok=True)
        self.upload_dir.mkdir(parents=True, exist_ok=True)
        self.sqlite_path.parent.mkdir(parents=True, exist_ok=True)


@lru_cache
def get_settings() -> Settings:
    """Return cached settings instance."""
    settings = Settings()
    settings.ensure_directories()
    return settings
