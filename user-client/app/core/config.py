from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Insurance User Client"
    debug: bool = True
    log_level: str = "INFO"

    database_url: str = "sqlite+aiosqlite:///./user_client.db"

    smart_assistant_host: str = "smart-assistant"
    smart_assistant_port: int = 8100

    jwt_secret_key: str = "SUPER_SECRET_KEY"
    jwt_algorithm: str = "HS256"
    jwt_access_token_expires_minutes: int = 30

    model_config = SettingsConfigDict(env_prefix="USER_CLIENT_", env_file=".env", extra="ignore")


settings = Settings()
