from datetime import UTC, datetime, timedelta

import jwt

from app.core.config import settings
from app.errors.exceptions import UnauthorizedError
from app.security.schemas import TokenPayload


def create_token(
    payload: TokenPayload,
    expires_delta: timedelta | None = None,
    algorithm: str = "HS256",
) -> str:
    to_encode = payload.model_dump(exclude_unset=True)
    if expires_delta:
        exp = datetime.now(UTC) + expires_delta
    else:
        exp = datetime.now(UTC) + timedelta(
            minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES
        )
    to_encode.update({"exp": exp, "iat": datetime.now(UTC)})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=algorithm)
    return encoded_jwt


def decode_token(token: str, algorithm: str = "HS256") -> TokenPayload:
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[algorithm])
        return TokenPayload(**payload)
    except jwt.InvalidTokenError:
        raise UnauthorizedError(message="Invalid token")
    except jwt.ExpiredSignatureError:
        raise UnauthorizedError(message="Token has expired")
