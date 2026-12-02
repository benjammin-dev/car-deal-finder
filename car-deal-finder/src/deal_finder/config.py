from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """App settings, read from environment variables or a .env file."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    database_url: str = "postgresql+psycopg://deals:deals@localhost:5432/deals"
    anthropic_api_key: str | None = None  # used starting in Milestone 3


settings = Settings()
