from fastapi import APIRouter

from app.api.internal import admin
from app.api.routes import auth, chat, profiles, users
from app.core.config import settings

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["auth"])
api_router.include_router(users.router, prefix="/users", tags=["users"])
api_router.include_router(admin.router, prefix="/admin")
api_router.include_router(chat.router, prefix="/chat", tags=["chat"])
api_router.include_router(profiles.router, prefix="/profiles", tags=["profiles"])

if settings.ENVIRONMENT == "local":
    # include private for testing maybe
    pass
