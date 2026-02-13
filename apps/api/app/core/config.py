from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "local"
    app_name: str = "RiskForge AI"
    log_level: str = "INFO"

    database_url: str
    redis_url: str


settings = Settings()
