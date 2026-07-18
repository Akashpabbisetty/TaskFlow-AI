from uuid import UUID

import jwt
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import get_settings
from app.core.exceptions import UnauthorizedException
from app.core.security import decode_token
from app.database.postgres import get_db
from app.models import User
from app.repositories.user_repository import UserRepository

settings = get_settings()

# tokenUrl is only used to populate Swagger UI's "Authorize" button with the
# right endpoint -- it doesn't affect how the token itself is validated.
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_V1_PREFIX}/auth/login")


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """Decodes the bearer token, loads the user it names, and rejects
    anything that isn't a currently-valid access token. Every protected
    router depends on this instead of duplicating token-checking logic.
    """
    try:
        payload = decode_token(token)
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Access token has expired", error_code="TOKEN_EXPIRED") from None
    except jwt.InvalidTokenError:
        raise UnauthorizedException("Invalid access token", error_code="TOKEN_INVALID") from None

    if payload.get("type") != "access":
        raise UnauthorizedException(
            "A refresh token was used where an access token is required", error_code="TOKEN_WRONG_TYPE"
        )

    user = await UserRepository(db).get_by_id(UUID(payload["sub"]))
    if user is None or not user.is_active:
        raise UnauthorizedException("User not found or deactivated", error_code="USER_INACTIVE")

    return user
