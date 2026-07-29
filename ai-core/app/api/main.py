from fastapi import APIRouter
from fastapi.params import Depends
from .routes import chat
from .security import verify_api_key

api_router = APIRouter()

api_router.include_router(
    chat.router, prefix="/chat", tags=["chat"], dependencies=[Depends(verify_api_key)]
)
