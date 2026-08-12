from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_current_user, check_team_membership
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.team import TeamMembership
from app.models.user import User
from app.schemas.team import MemberResponse, TeamCreate, TeamRead, TeamUpdate
from app.services.team import TeamService

router = APIRouter(prefix="/teams", tags=["teams"])


@router.post("/", response_model=TeamRead, status_code=status.HTTP_201_CREATED)
async def create_team(
    payload: TeamCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamRead:
    service = TeamService(session)
    return await service.create(payload, created_by=current_user.id)


@router.get("/", response_model=list[TeamRead])
async def list_teams(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[TeamRead]:
    service = TeamService(session)
    return await service.list_all()


@router.get("/{team_id}", response_model=TeamRead)
async def get_team(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamRead:
    service = TeamService(session)
    team = await service.get(team_id)
    if not team:
        raise NotFoundError("Team not found")
    return TeamRead.model_validate(team)


@router.patch("/{team_id}", response_model=TeamRead)
async def update_team(
    team_id: int,
    payload: TeamUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamRead:
    service = TeamService(session)
    team = await service.update(team_id, payload)
    if not team:
        raise NotFoundError("Team not found")
    return team


@router.delete("/{team_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_team(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    service = TeamService(session)
    ok = await service.delete(team_id)
    if not ok:
        raise NotFoundError("Team not found")


@router.get("/{team_id}/members", response_model=list[MemberResponse])
async def list_team_members(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    membership: TeamMembership = Depends(check_team_membership),
) -> list[MemberResponse]:
    result = await session.execute(
        select(TeamMembership)
        .where(TeamMembership.team_id == team_id)
        .options(selectinload(TeamMembership.user))
    )
    memberships = result.scalars().all()
    return [
        MemberResponse(
            user_id=m.user.id,
            username=m.user.full_name,
            email=m.user.email,
            role=m.role,
        )
        for m in memberships
    ]
