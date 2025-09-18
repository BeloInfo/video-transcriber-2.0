from pydantic_settings import BaseSettings
from enum import Enum
import os
from typing import Optional

class ModelType(str, Enum):
    WHISPER_LOCAL = "whisper_local"
    OPENAI = "openai"
    GOOGLE = "google"

class Settings(BaseSettings):
    # Model configuration
    DEFAULT_MODEL: ModelType = ModelType.WHISPER_LOCAL
    WHISPER_MODEL_SIZE: str = "base"
    OPENAI_API_KEY: Optional[str] = None
    GOOGLE_CREDENTIALS_PATH: Optional[str] = None

    # Processing
    MAX_FILE_SIZE: int = 500 * 1024 * 1024  # 500MB
    SUPPORTED_FORMATS: list = [".mp4", ".avi", ".mkv", ".mov", ".wmv"]

    # Processing device (GPU or CPU)
    DEVICE: str = "cuda"  # "cuda" for GPU, "cpu" for CPU
    
    class Config:
        env_file = ".env"

settings = Settings()