from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    """Application configuration settings"""
    
    # API Keys
    openai_api_key: str
    huggingface_api_key: str = ""
    langsmith_api_key: str = ""
    
    # LLM Configuration
    primary_llm: str = "gpt-4-turbo-preview"
    fallback_llm: str = "gpt-3.5-turbo"
    embedding_model: str = "text-embedding-3-small"
    
    # Vector Store
    vector_store_type: str = "faiss"
    vector_store_path: str = "./data/vector_store"
    
    # API Configuration
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    cors_origins: List[str] = ["http://localhost:8501"]
    
    # Observability
    langsmith_project: str = "autoresearch-copilot"
    langsmith_tracing_v2: bool = True
    
    # Optional services
    redis_url: str = "redis://localhost:6379"
    
    class Config:
        env_file = "../.env"
        env_file_encoding = 'utf-8'
        case_sensitive = False

settings = Settings()
