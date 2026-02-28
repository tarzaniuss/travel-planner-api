from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    DATABASE_URL: str = "sqlite:///./travel_planner.db"
    AIC_BASE_URL: str = "https://api.artic.edu/api/v1"
    API_USERNAME: str = "admin"
    API_PASSWORD: str = "secret"
    DEBUG: bool = False

    PROJECT_MAX_PLACES: int = 10


settings = Settings()
