import os
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    APP_NAME: str = "ARENA - Agent Debate Platform"
    VERSION: str = "1.0.0"
    
    # API Keys
    GROQ_API_KEY: str | None = None
    
    # Langfuse
    LANGFUSE_PUBLIC_KEY: str | None = None
    LANGFUSE_SECRET_KEY: str | None = None
    LANGFUSE_HOST: str | None = None
    
    # Model - can be overridden via environment variable
    DEFAULT_MODEL: str = "meta-llama/llama-4-scout-17b-16e-instruct"
    
    # Groq API Base URL
    GROQ_BASE_URL: str = "https://api.groq.com/openai/v1"
    
    model_config = SettingsConfigDict(env_file=".env", env_ignore_empty=True)

settings = Settings()
