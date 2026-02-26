"""
Configuration for worker service
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database
    DATABASE_URL: str = "postgresql+psycopg://postgres:postgres@localhost:5432/woundwatch"
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    
    # Services
    API_URL: str = "http://localhost:8000"
    INFER_URL: str = "http://localhost:8001"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
