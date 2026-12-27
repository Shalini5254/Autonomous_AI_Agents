from pydantic import Field, field_validator
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_url: str
    redis_url: str = "redis://localhost:6379"
    secret_key: str = Field(min_length=32)
    cors_origins: list[str] = ["http://localhost:5173"]
    static_dir: str = ""

    @field_validator("database_url")
    @classmethod
    def driver(cls, v):
        return v.replace("postgresql://", "postgresql+psycopg://", 1)

settings = Settings()
