# app/settings.py
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Model
    MODEL_ID: str = "embeddinggemma-300m"
    DEVICE: str = "cpu"  # "cpu" or "cuda"
    # Embedding output
    NORMALIZE: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8100

    # Optional: HF token (또는 ~/.huggingface/token)
    HF_TOKEN: str | None = None

    MODELS_DIR: str = "./models"
    OFFLINE_ONLY: bool = True

    class Config:
        env_file = ".env"


settings = Settings()