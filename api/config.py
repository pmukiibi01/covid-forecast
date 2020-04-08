"""
Configuration settings for the COVID-19 Surveillance System
"""

from pydantic_settings import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    """Application settings"""
    
    # Database settings
    database_url: str = "postgresql://postgres:postgres@localhost:5432/covid_forecast"
    
    # Redis settings
    redis_url: str = "redis://localhost:6379"
    
    # API settings
    api_host: str = "0.0.0.0"
    api_port: int = 8000
    
    # Environment
    environment: str = "development"
    debug: bool = True
    
    # Security
    secret_key: str = "your-secret-key-change-in-production"
    access_token_expire_minutes: int = 30
    
    # External APIs
    dhis2_api_url: Optional[str] = None
    dhis2_username: Optional[str] = None
    dhis2_password: Optional[str] = None
    
    # MLflow settings
    mlflow_tracking_uri: str = "http://localhost:5000"
    
    # Kafka settings
    kafka_bootstrap_servers: str = "localhost:9092"
    
    # Monitoring
    prometheus_port: int = 9090
    
    class Config:
        env_file = ".env"
        case_sensitive = False

# Global settings instance
settings = Settings()