# app/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    OLLAMA_URL: str = "http://ollama:11434"
    SERPER_API_KEY: Optional[str] = None
    SCRAPER_API_KEY: Optional[str] = None  # fallback for custom scrapers
    ENABLE_WEB_SCRAPE: bool = True
    LOG_LEVEL: str = "INFO"
    TIMEOUT_OLLAMA: float = 120.0
    TIMEOUT_SERPER: float = 30.0
    TIMEOUT_SCRAPE: float = 45.0

    class Config:
        env_file = ".env"
        extra = "ignore"

settings = Settings()