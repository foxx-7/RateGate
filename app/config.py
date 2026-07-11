from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # Do not hardcode secrets in source code.
    DB_URL: str
    REDIS_URL: str

    # Still supports local .env for development, but never commit it.
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")


settings = Settings()

