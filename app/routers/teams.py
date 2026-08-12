from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.team import Team, TeamMembership
from app.models.user import User
from app.schemas.team import TeamCreate, TeamRead, TeamUpdate, TeamWithRoleResponse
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


@router.get("/", response_model=list[TeamWithRoleResponse])
async def list_current_user_teams(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[TeamWithRoleResponse]:
    result = await session.execute(
        select(Team, TeamMembership)
        .join(TeamMembership, Team.id == TeamMembership.team_id)
        .where(TeamMembership.user_id == current_user.id)
    )
    rows = result.all()
    return [
        TeamWithRoleResponse(
            id=team.id,
            name=team.name,
            description=team.description,
            user_role=membership.role,
        )
        for team, membership in rows
    ]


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
