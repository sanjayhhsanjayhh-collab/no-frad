import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "ClearEMI"
    APP_VERSION: str = "2.0.0"
    DEBUG: bool = True
    ADMIN_ACCESS_KEY: str = os.getenv("ADMIN_ACCESS_KEY", "clearemi-admin-2026")
    
    # Database URL: defaults to sqlite for out-of-the-box local reliability, easily supports PostgreSQL:
    # e.g. postgresql+psycopg2://user:password@localhost:5432/clearemi
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./clearemi.db")
    
    # AI & Search configurations (configurable per user instructions)
    AI_PROVIDER: str = os.getenv("AI_PROVIDER", "gemini")  # "gemini", "openai", or "verified_offline"
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    SEARCH_PROVIDER: str = os.getenv("SEARCH_PROVIDER", "duckduckgo")  # "duckduckgo", "google_serp", or "direct_crawl"
    GOOGLE_SEARCH_API_KEY: str = os.getenv("GOOGLE_SEARCH_API_KEY", "")
    GOOGLE_SEARCH_ENGINE_ID: str = os.getenv("GOOGLE_SEARCH_ENGINE_ID", "")

    # Storage & Upload limits
    UPLOAD_DIR: str = os.path.join(os.path.dirname(os.path.abspath(__file__)), "uploads")
    MAX_FILE_SIZE_MB: int = 15
    ALLOWED_EXTENSIONS: set = {"pdf", "png", "jpg", "jpeg"}

    class Config:
        env_file = ".env"

settings = Settings()
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)
