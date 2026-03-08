from app.routers.items import router as items_router
from app.routers.auth import auth_router
from app.routers.users import user_router
from app.routers.audio import audio_router
from app.routers.quality import quality_router

__all__ = ["items_router", "auth_router", "user_router", "audio_router", "quality_router"]
