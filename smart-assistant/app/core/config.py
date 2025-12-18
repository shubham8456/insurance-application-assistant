from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Insurance Smart Assistant"
    log_level: str = "INFO"

    ollama_base_url: str = "http://ollama:11434"
    ollama_model_name: str = "gemma2:2b"

    # URL to user-client API for DB and application access
    user_client_base_url: str = "http://user-client:8000"

    model_config = SettingsConfigDict(env_prefix="SMART_ASSISTANT_", env_file=".env", extra="ignore")


settings = Settings()
