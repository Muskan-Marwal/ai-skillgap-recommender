import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
load_dotenv(ENV_FILE)

class Settings(BaseModel):
    PROJECT_NAME: str = "AI Skill-Gap Analyzer & Job Recommender"
    API_V1_STR: str = "/api"
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "ai_skillgap.db")
    ESCO_DATA_PATH: str = os.getenv("ESCO_DATA_PATH", "esco_skills_cache.json")
    
    # One Gemini API client for screening, explanations, and resume drafts.
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_BASE_URL: str = os.getenv("GEMINI_BASE_URL", "https://generativelanguage.googleapis.com/v1beta")
    GEMINI_MODELS: str = os.getenv("GEMINI_MODELS", "gemini-3.8-flash,gemini-3.5-flash-lite")
    APP_ENV: str = os.getenv("APP_ENV", "production")
    ENABLE_SCREENING_DEV_BYPASS: bool = os.getenv("ENABLE_SCREENING_DEV_BYPASS", "false").lower() in {"1", "true", "yes", "on"}
    
    # Job API Credentials (Optional, free public endpoints used by default)
    ADZUNA_APP_ID: str = os.getenv("ADZUNA_APP_ID", "7b8eeddc")
    ADZUNA_APP_KEY: str = os.getenv("ADZUNA_APP_KEY", "2c1f621791b73483577e88d64121a572")
    
    # Embedding model
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

settings = Settings()


def screening_dev_bypass_enabled() -> bool:
    """Read local dev flags dynamically so .env edits take effect without restart."""
    load_dotenv(ENV_FILE, override=False)
    environment = os.getenv("APP_ENV", settings.APP_ENV).strip().lower()
    enabled = os.getenv("ENABLE_SCREENING_DEV_BYPASS", str(settings.ENABLE_SCREENING_DEV_BYPASS)).strip().lower()
    return environment in {"development", "dev", "local"} and enabled in {"1", "true", "yes", "on"}
