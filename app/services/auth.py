from datetime import timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, UnauthorizedError
from app.core.logger import log_event
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserRead


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def register(self, payload: UserCreate) -> UserRead:
        result = await self.session.execute(
            select(User).where(User.email == payload.email)
        )
        if result.scalar_one_or_none():
            raise ConflictError("Email already registered")

        user = User(
            email=payload.email,
            hashed_password=hash_password(payload.password),
            full_name=payload.full_name,
            role=payload.role,
            is_active=payload.is_active,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        log_event("user_registered", user_id=user.id, email=user.email)
        return UserRead.model_validate(user)

    async def authenticate(self, email: str, password: str) -> User:
        result = await self.session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid email or password")
        if not user.is_active:
            raise UnauthorizedError("User account is disabled")
        return user

    def create_token(self, user: User, expires_delta: timedelta | None = None) -> str:
        return create_access_token({"sub": str(user.id), "role": user.role}, expires_delta=expires_delta)
