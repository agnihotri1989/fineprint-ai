from pydantic import SecretStr  # NEW
from pydantic_settings import BaseSettings, SettingsConfigDict  # NEW


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")  # NEW

    gemini_api_key: SecretStr  # NEW
    qdrant_url: str
    qdrant_api_key: SecretStr
    log_level: str = "INFO"  # NEW
    cohere_api_key: SecretStr | None = None  # NEW (Settings class ke andar)



settings = Settings()  # NEW