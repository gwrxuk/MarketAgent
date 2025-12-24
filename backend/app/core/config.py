"""
Application Configuration
"""
from typing import List
from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables"""
    
    # Application
    APP_NAME: str = "MarketAgent"
    DEBUG: bool = False
    SECRET_KEY: str = "supersecretkey-change-in-production"
    
    # Database
    DATABASE_URL: str = "postgresql://marketagent:marketagent_secret@localhost:5432/marketagent"
    
    # Redis
    REDIS_URL: str = "redis://:redis_secret@localhost:6379/0"
    
    # RabbitMQ
    RABBITMQ_URL: str = "amqp://marketagent:rabbitmq_secret@localhost:5672/"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]
    
    # OpenAI
    OPENAI_API_KEY: str = ""
    OPENAI_MODEL: str = "gpt-4-turbo-preview"
    
    # Exchange APIs
    COINBASE_API_KEY: str = ""
    COINBASE_API_SECRET: str = ""
    ALPACA_API_KEY: str = ""
    ALPACA_API_SECRET: str = ""
    HYPERLIQUID_API_KEY: str = ""
    HYPERLIQUID_API_SECRET: str = ""
    POLYMARKET_API_KEY: str = ""
    
    # Data APIs
    TWITTER_BEARER_TOKEN: str = ""
    NEWS_API_KEY: str = ""
    ETHERSCAN_API_KEY: str = ""
    
    # JWT Settings
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRATION_HOURS: int = 24
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

