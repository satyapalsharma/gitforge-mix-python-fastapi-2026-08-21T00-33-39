from typing import Annotated, Any, Callable

from fastapi import Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.models.team import TeamMembership
from app.models.user import Role, User
from app.db.session import get_session


def require_role(required_role: str) -> Callable[..., Any]:
    def role_checker(current_user: User = Depends(get_current_user)) -> None:
        if current_user.role != Role(required_role):
            raise HTTPException(status_code=403, detail="Insufficient permissions")
        return None
    return role_checker


async def check_team_permission(team_id: int, user: User, db: AsyncSession) -> bool:
    result = await db.execute(
        select(TeamMembership).where(
            TeamMembership.team_id == team_id,
            TeamMembership.user_id == user.id,
            TeamMembership.role == "admin",
        )
    )
    return result.scalar_one_or_none() is not None


async def check_team_admin(
    team_id: int,
    session: Annotated[AsyncSession, Depends(get_session)],
    current_user: Annotated[User, Depends(get_current_user)],
) -> bool:
    result = await session.execute(
        select(TeamMembership).where(
            TeamMembership.team_id == team_id,
            TeamMembership.user_id == current_user.id,
            TeamMembership.role == "admin",
        )
    )
    is_admin = result.scalar_one_or_none() is not None
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Team admin access required",
        )
    return True
