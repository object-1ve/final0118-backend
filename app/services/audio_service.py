from pathlib import Path
from datetime import datetime
from typing import Optional
import uuid
from app.core.config import settings


class AudioService:
    
    @staticmethod
    def generate_unique_filename(original_filename: str) -> str:
        ext = Path(original_filename).suffix.lower()
        if ext not in settings.ALLOWED_AUDIO_FORMATS:
            raise ValueError(f"不支持的音频格式: {ext}")
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        unique_id = str(uuid.uuid4())[:8]
        return f"{timestamp}_{unique_id}{ext}"
    
    @staticmethod
    def get_file_path(filename: str) -> Path:
        return Path(settings.AUDIO_DIR) / filename
    
    @staticmethod
    def validate_file_size(file_size: int) -> bool:
        return file_size <= settings.MAX_FILE_SIZE
    
    @staticmethod
    def validate_file_format(filename: str) -> bool:
        ext = Path(filename).suffix.lower()
        return ext in settings.ALLOWED_AUDIO_FORMATS
    
    @staticmethod
    def get_audio_format(filename: str) -> str:
        return Path(filename).suffix.lower().replace('.', '')
    
    @staticmethod
    def save_audio_file(file_content: bytes, filename: str) -> Path:
        file_path = AudioService.get_file_path(filename)
        with open(file_path, "wb") as f:
            f.write(file_content)
        return file_path
    
    @staticmethod
    def delete_audio_file(filename: str) -> bool:
        try:
            file_path = AudioService.get_file_path(filename)
            if file_path.exists():
                file_path.unlink()
                return True
            return False
        except Exception:
            return False
