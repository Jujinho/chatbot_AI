from fastapi import APIRouter

from app.api.internal import documents, users

router = APIRouter()

router.include_router(users.router, prefix="/users", tags=["admin-users"])
router.include_router(documents.router, prefix="/documents", tags=["admin-documents"])
