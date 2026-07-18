from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.auth.dependencies import get_current_user
from app.database.postgres import get_db
from app.models import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import AccessTokenResponse, LoginRequest, RefreshRequest, TokenResponse
from app.schemas.user import UserCreate, UserResponse
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def get_auth_service(db: AsyncSession = Depends(get_db)) -> AuthService:
    return AuthService(UserRepository(db))


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(data: UserCreate, auth_service: AuthService = Depends(get_auth_service)) -> User:
    return await auth_service.register(data)


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, auth_service: AuthService = Depends(get_auth_service)) -> TokenResponse:
    user = await auth_service.authenticate(data.email, data.password)
    return auth_service.issue_tokens(user)


@router.post("/refresh", response_model=AccessTokenResponse)
async def refresh(
    data: RefreshRequest, auth_service: AuthService = Depends(get_auth_service)
) -> AccessTokenResponse:
    access_token = await auth_service.refresh_access_token(data.refresh_token)
    return AccessTokenResponse(access_token=access_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(current_user: User = Depends(get_current_user)) -> None:
    # These tokens are stateless JWTs -- there's nothing server-side to
    # invalidate, so logout is really the client discarding its stored
    # tokens. This endpoint exists for API completeness and as the natural
    # place to add refresh-token revocation later (e.g. a Mongo collection
    # of issued/revoked refresh token IDs) if that's ever needed.
    return None


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)) -> User:
    return current_user
