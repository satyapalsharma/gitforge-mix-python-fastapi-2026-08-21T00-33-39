from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.core.deps import get_current_user
from app.core.errors import ConflictError, UnauthorizedError
from app.core.security import create_access_token
from app.db.session import get_session
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse, Token
from app.services.auth import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def signup(
    user: UserCreate,
    session: AsyncSession = Depends(get_session),
) -> UserResponse:
    service = AuthService(session)
    try:
        user_response, token = await service.register(user)
    except ConflictError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    # Return user info with token in response body
    return user_response


@router.post("/login", response_model=Token)
async def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    session: AsyncSession = Depends(get_session),
) -> Token:
    service = AuthService(session)
    try:
        user = await service.authenticate(form_data.username, form_data.password)
    except UnauthorizedError as exc:
        raise HTTPException(status_code=exc.status_code, detail=exc.message) from exc

    access_token = service.create_token(
        user, expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    return Token(access_token=access_token, token_type="bearer")
