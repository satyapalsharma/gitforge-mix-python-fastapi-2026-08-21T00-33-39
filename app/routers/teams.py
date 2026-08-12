from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.team import TeamMembership, TeamRole
from app.models.user import User
from app.schemas.team import (
    InviteRequest,
    MemberResponse,
    MemberUpdate,
    TeamCreate,
    TeamResponse,
    TeamUpdate,
)
from app.services.team import TeamService

router = APIRouter(prefix="/teams", tags=["teams"])


@router.post("/", response_model=TeamResponse, status_code=status.HTTP_201_CREATED)
async def create_team(
    team: TeamCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamResponse:
    service = TeamService(session)
    return await service.create(team, created_by=current_user.id)


@router.get("/", response_model=list[TeamResponse])
async def list_teams(
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> list[TeamResponse]:
    service = TeamService(session)
    return await service.list_all()


@router.get("/{team_id}", response_model=TeamResponse)
async def get_team(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamResponse:
    service = TeamService(session)
    team = await service.get(team_id)
    if not team:
        raise NotFoundError("Team not found")
    return TeamResponse.model_validate(team)


@router.patch("/{team_id}", response_model=TeamResponse)
async def update_team(
    team_id: int,
    payload: TeamUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TeamResponse:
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


@router.post(
    "/{team_id}/invite",
    response_model=MemberResponse,
    status_code=status.HTTP_201_CREATED,
)
async def invite_member(
    team_id: int,
    invite: InviteRequest,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    admin: bool = Depends(check_team_admin),
) -> MemberResponse:
    service = TeamService(session)
    return await service.invite_member(team_id, invite.email, invite.role)


@router.get("/{team_id}/members", response_model=list[MemberResponse])
async def list_members(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    membership: TeamMembership = Depends(check_team_membership),
) -> list[MemberResponse]:
    service = TeamService(session)
    return await service.list_members(team_id)


@router.patch("/{team_id}/members/{user_id}", response_model=MemberResponse)
async def update_member_role(
    team_id: int,
    user_id: int,
    update: MemberUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    admin: bool = Depends(check_team_admin),
) -> MemberResponse:
    service = TeamService(session)
    return await service.update_member_role(team_id, user_id, update.role)


@router.delete("/{team_id}/members/{user_id}")
async def remove_member(
    team_id: int,
    user_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    admin: bool = Depends(check_team_admin),
) -> dict:
    if user_id == current_user.id:
        result = await session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == team_id,
                TeamMembership.role == TeamRole.admin,
            )
        )
        admin_memberships = result.scalars().all()
        if len(admin_memberships) == 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot remove yourself as the only admin",
            )

    service = TeamService(session)
    await service.remove_member(team_id, user_id)
    return {"detail": "Member removed"}
