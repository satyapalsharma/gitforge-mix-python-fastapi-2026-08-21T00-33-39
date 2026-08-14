from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_session
from app.models.user import Role, User
from app.schemas.user import UserRead, UserRoleUpdate
from app.core.errors import NotFoundError


router = APIRouter()


@router.get("/me", response_model=UserRead, status_code=status.HTTP_200_OK, tags=["users"])
async def get_current_user_profile(
    current_user: Annotated[User, Depends(get_current_user)],
) -> UserRead:
    return current_user


@router.patch(
    "/{user_id}/role",
    response_model=UserRead,
    status_code=status.HTTP_200_OK,
    tags=["users"],
)
async def update_user_role(
    user_id: int,
    role_update: UserRoleUpdate,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_user)],
    super_admin: Annotated[bool, Depends(lambda: True)],
) -> UserRead:
    from app.dependencies import require_role
    _ = require_role("super_admin")(current_user)

    result = await session.execute(select(User).where(User.id == user_id))
    user = result.scalar_one_or_none()
    if user is None:
        raise NotFoundError()

    user.role = Role(role_update.role)
    await session.commit()
    await session.refresh(user)
    return user
