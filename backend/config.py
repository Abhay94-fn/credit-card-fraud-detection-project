"""
Backend Configuration - loads from .env
"""
from pathlib import Path
from pydantic_settings import BaseSettings

BASE_DIR = Path(__file__).resolve().parent.parent  # project root


class Settings(BaseSettings):
    SECRET_KEY: str = "change-me-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "admin123"
    DATABASE_URL: str = f"sqlite:///{BASE_DIR / 'database' / 'fraud_detection.db'}"
    CORS_ORIGINS: str = "*"
    MODEL_PATH: str = str(BASE_DIR / "models" / "fraud_classifier.h5")
    SCALER_PATH: str = str(BASE_DIR / "models" / "scaler.pkl")
    CONFIG_PATH: str = str(BASE_DIR / "models" / "model_config.json")

    class Config:
        env_file = str(BASE_DIR / ".env")
        extra = "ignore"


settings = Settings()
