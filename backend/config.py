from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    GROQ_API_KEY: str = ""
    GROQ_MODEL_MAIN: str = "openai/gpt-oss-120b"
    GROQ_MODEL_CHAT: str = "openai/gpt-oss-20b"
    BEY_API_KEY: str = ""
    BEY_AVATAR_ID: str = "694c83e2-8895-4a98-bd16-56332ca3f449"
    BEY_GROQ_API_ID: str = ""
    VIDEO_PROVIDER: str = "fake"
    TEXT_MAX_MINUTES: int = 30
    TEXT_QUESTION_COUNT: int = 12
    TEXT_MAX_FOLLOW_UPS: int = 5
    VIDEO_MAX_MINUTES: int = 3
    VIDEO_QUESTION_COUNT: int = 3
    VIDEO_MAX_FOLLOW_UPS: int = 0
    DATABASE_URL: str = "sqlite:///./interviews.db"
    BACKEND_URL: str = "http://localhost:8000"
    AUTH_SESSION_DAYS: int = 7
    DEMO_SESSION_HOURS: int = 2


@lru_cache
def get_settings() -> Settings:
    return Settings()
