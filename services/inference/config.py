"""
Configuration for inference service
"""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # S3/Object Storage
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minio"
    S3_SECRET_KEY: str = "minio12345"
    S3_BUCKET: str = "woundwatch-images"
    S3_REGION: str = "us-east-1"
    S3_USE_SSL: bool = False
    
    # Model
    MODEL_PATH: str = "/app/models"
    MODEL_VERSION: str = "1.0"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
