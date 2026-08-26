import os
from pydantic import BaseModel

class Settings(BaseModel):
    PROJECT_NAME: str = "AI Skill-Gap Analyzer & Job Recommender"
    API_V1_STR: str = "/api"
    DATABASE_PATH: str = os.getenv("DATABASE_PATH", "ai_skillgap.db")
    ESCO_DATA_PATH: str = os.getenv("ESCO_DATA_PATH", "esco_skills_cache.json")
    
    # LLM Settings (Ollama local default with Groq free API fallback / rule-based fallback)
    OLLAMA_BASE_URL: str = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL: str = os.getenv("OLLAMA_MODEL", "llama3.1")
    GROQ_API_KEY: str = os.getenv("GROQ_API_KEY", "")
    GROQ_MODEL: str = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")
    
    # Job API Credentials (Optional, free public endpoints used by default)
    ADZUNA_APP_ID: str = os.getenv("ADZUNA_APP_ID", "7b8eeddc")
    ADZUNA_APP_KEY: str = os.getenv("ADZUNA_APP_KEY", "2c1f621791b73483577e88d64121a572")
    
    # Embedding model
    EMBEDDING_MODEL_NAME: str = "all-MiniLM-L6-v2"
    CHROMA_PERSIST_DIR: str = os.getenv("CHROMA_PERSIST_DIR", "./chroma_db")

settings = Settings()
