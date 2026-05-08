from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    JWT_SECRET: str
    JWT_ALGORITHM: str
    REDIS_HOST: str
    REDIS_PORT: int
    STRIPE_SECRET_KEY: str
    DB_HOST: str = "localhost"
    DB_PORT: int = 5432
    DB_PASSWORD: str = "1234"
    model_config = SettingsConfigDict(
        env_file=Path(__file__).parent.parent / ".env", extra="ignore"
    )


settings = Settings()  # type: ignore
