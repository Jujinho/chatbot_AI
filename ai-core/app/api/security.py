from datetime import UTC, datetime, timedelta
from typing import Any, Annotated
from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader
import jwt

from app.core.config import settings

ALGORITHM = "HS256"


def create_access_token(subject: str | Any, expire_delta: timedelta) -> str:
    expire: datetime = datetime.now(UTC) + expire_delta
    to_encode: dict[str, Any] = {"sub": subject, "exp": expire}
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt


API_KEY_HEADER = APIKeyHeader(name="x-api-key", auto_error=False)


async def verify_api_key(
    api_key: Annotated[str, Security(API_KEY_HEADER)],
) -> dict:
    """Verify the API key from the x-api-key header"""
    custom_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Invalid API key",
        headers={"WWW-Authenticate": "x-api-key"},
    )
    if not api_key:
        raise custom_exception

    if api_key != settings.LLM_API_KEY:
        raise custom_exception

    return {"sub": "pilot_user"}
