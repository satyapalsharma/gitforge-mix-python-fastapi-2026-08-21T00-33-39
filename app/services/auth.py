from datetime import timedelta
from typing import Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, UnauthorizedError
from app.core.logger import log_event
from app.core.security import create_access_token, hash_password, verify_password
from app.models.user import User
from app.schemas.user import UserCreate, UserResponse


class AuthService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def register(self, payload: UserCreate) -> tuple[UserResponse, str]:
        # Check for duplicate username
        result = await self.session.execute(
            select(User).where(User.username == payload.username)
        )
        if result.scalar_one_or_none():
            raise ConflictError("Username already registered")

        # Check for duplicate email
        result = await self.session.execute(
            select(User).where(User.email == payload.email)
        )
        if result.scalar_one_or_none():
            raise ConflictError("Email already registered")

        user = User(
            username=payload.username,
            email=payload.email,
            password_hash=hash_password(payload.password),
            role="viewer",
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        log_event("user_registered", user_id=user.id, username=user.username, email=user.email)

        token = create_access_token(
            data={"sub": str(user.id), "role": user.role},
            expires_delta=timedelta(minutes=60),
        )
        return UserResponse.model_validate(user), token

    async def authenticate(self, username: str, password: str) -> User:
        result = await self.session.execute(select(User).where(User.username == username))
        user = result.scalar_one_or_none()
        if not user or not verify_password(password, user.password_hash):
            raise UnauthorizedError("Invalid username or password")
        return user

    def create_token(self, user: User, expires_delta: timedelta | None = None) -> str:
        return create_access_token(
            {"sub": str(user.id), "role": user.role}, expires_delta=expires_delta
        )
