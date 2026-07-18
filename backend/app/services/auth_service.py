from uuid import UUID

import jwt

from app.core.exceptions import ConflictException, UnauthorizedException
from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import TokenResponse
from app.schemas.user import UserCreate


class AuthService:
    def __init__(self, user_repo: UserRepository) -> None:
        self.user_repo = user_repo

    async def register(self, data: UserCreate) -> User:
        if await self.user_repo.get_by_email(data.email) is not None:
            raise ConflictException("An account with this email already exists", error_code="EMAIL_TAKEN")

        return await self.user_repo.create(
            email=data.email,
            hashed_password=hash_password(data.password),
            full_name=data.full_name,
        )

    async def authenticate(self, email: str, password: str) -> User:
        user = await self.user_repo.get_by_email(email)
        # Same error for "no such user" and "wrong password" -- confirming
        # which one it was would let an attacker enumerate registered emails.
        if user is None or not verify_password(password, user.hashed_password):
            raise UnauthorizedException("Incorrect email or password", error_code="INVALID_CREDENTIALS")
        if not user.is_active:
            raise UnauthorizedException("This account has been deactivated", error_code="USER_INACTIVE")
        return user

    def issue_tokens(self, user: User) -> TokenResponse:
        return TokenResponse(
            access_token=create_access_token(user.id),
            refresh_token=create_refresh_token(user.id),
        )

    async def refresh_access_token(self, refresh_token: str) -> str:
        try:
            payload = decode_token(refresh_token)
        except jwt.ExpiredSignatureError:
            raise UnauthorizedException("Refresh token has expired", error_code="TOKEN_EXPIRED") from None
        except jwt.InvalidTokenError:
            raise UnauthorizedException("Invalid refresh token", error_code="TOKEN_INVALID") from None

        if payload.get("type") != "refresh":
            raise UnauthorizedException(
                "An access token was used where a refresh token is required", error_code="TOKEN_WRONG_TYPE"
            )

        user = await self.user_repo.get_by_id(UUID(payload["sub"]))
        if user is None or not user.is_active:
            raise UnauthorizedException("User not found or deactivated", error_code="USER_INACTIVE")

        return create_access_token(user.id)
