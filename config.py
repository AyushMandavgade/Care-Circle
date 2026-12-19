from pydantic_settings import BaseSettings, SettingsConfigDict
class Settings(BaseSettings):
    database_url: str = "sqlite:///./care_circle.db"
    gemini_api_key: str | None = None
    google_api_key: str | None = None
    olostep_api_key: str | None = None
    iot_api_key: str | None = None
    timezone: str = "Asia/Kolkata"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")
settings = Settings()
