from pydantic import BaseSettings, AnyHttpUrl
from typing import Optional

class Settings(BaseSettings):
    APP_ENV: str = "dev"
    APP_HOST: str = "0.0.0.0"
    APP_PORT: int = 8000

    DATABASE_URL: str
    REDIS_URL: str

    JWT_SECRET: str
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    EXTERNAL_TIMEOUT: int = 10
    EXTERNAL_RETRIES: int = 3

    ALLOWED_ORIGIN: Optional[str] = None

    class Config:
        env_file = ".env"

settings = Settings()
