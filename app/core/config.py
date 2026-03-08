from pydantic_settings import BaseSettings
from pathlib import Path


class Settings(BaseSettings):
    APP_NAME: str = "FastAPI Application"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "mysql+mysqlconnector://root:123456@localhost:3306/speech_qc_system"

    SECRET_KEY: str = "123456"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24

    UPLOAD_DIR: str = "data"
    AUDIO_DIR: str = "data/audio"
    MAX_FILE_SIZE: int = 100 * 1024 * 1024
    ALLOWED_AUDIO_FORMATS: list = [".wav", ".mp3", ".ogg", ".flac", ".m4a", ".aac"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
Path(settings.AUDIO_DIR).mkdir(exist_ok=True, parents=True)
