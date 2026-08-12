from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException, status

from app.core.logger import log_event
from app.models.team import Team, TeamMembership, TeamRole
from app.models.user import User
from app.schemas.team import (
    InviteRequest,
    MemberResponse,
    MemberUpdate,
    TeamCreate,
    TeamResponse,
    TeamUpdate,
)


class TeamService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: TeamCreate, created_by: int) -> TeamResponse:
        result = await self.session.execute(select(Team).where(Team.name == payload.name))
        existing = result.scalar_one_or_none()
        if existing:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Team with this name already exists",
            )

        team = Team(**payload.model_dump(), created_by=created_by)
        self.session.add(team)
        await self.session.flush()

        membership = TeamMembership(team_id=team.id, user_id=created_by, role=TeamRole.admin)
        self.session.add(membership)
        await self.session.commit()
        await self.session.refresh(team)
        log_event("team_created", team_id=team.id, created_by=created_by)
        return TeamResponse.model_validate(team)

    async def get(self, team_id: int) -> Team | None:
        result = await self.session.execute(select(Team).where(Team.id == team_id))
        return result.scalar_one_or_none()

    async def list_all(self) -> list[TeamResponse]:
        result = await self.session.execute(select(Team))
        teams = result.scalars().all()
        return [TeamResponse.model_validate(t) for t in teams]

    async def update(self, team_id: int, payload: TeamUpdate) -> TeamResponse | None:
        team = await self.get(team_id)
        if not team:
            return None
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(team, key, value)
        await self.session.commit()
        await self.session.refresh(team)
        log_event("team_updated", team_id=team.id)
        return TeamResponse.model_validate(team)

    async def delete(self, team_id: int) -> bool:
        team = await self.get(team_id)
        if not team:
            return False
        await self.session.delete(team)
        await self.session.commit()
        log_event("team_deleted", team_id=team_id)
        return True

    async def invite_member(self, team_id: int, email: str, role: str = "member") -> MemberResponse:
        result = await self.session.execute(select(User).where(User.email == email))
        user = result.scalar_one_or_none()
        if not user:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="User not found",
            )

        result = await self.session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == team_id,
                TeamMembership.user_id == user.id,
            )
        )
        membership = result.scalar_one_or_none()

        if membership:
            membership.role = TeamRole(role)
        else:
            membership = TeamMembership(team_id=team_id, user_id=user.id, role=TeamRole(role))
            self.session.add(membership)

        await self.session.commit()
        await self.session.refresh(membership)

        return MemberResponse(
            user_id=user.id,
            username=user.full_name,
            email=user.email,
            role=membership.role.value,
        )

    async def list_members(self, team_id: int) -> list[MemberResponse]:
        result = await self.session.execute(
            select(TeamMembership).where(TeamMembership.team_id == team_id)
        )
        memberships = result.scalars().all()

        members: list[MemberResponse] = []
        for m in memberships:
            user = m.user
            members.append(
                MemberResponse(
                    user_id=user.id,
                    username=user.full_name,
                    email=user.email,
                    role=m.role.value,
                )
            )
        return members

    async def update_member_role(self, team_id: int, user_id: int, role: str) -> MemberResponse:
        result = await self.session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == team_id,
                TeamMembership.user_id == user_id,
            )
        )
        membership = result.scalar_one_or_none()
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Member not found",
            )

        membership.role = TeamRole(role)
        await self.session.commit()
        await self.session.refresh(membership)

        user = membership.user
        return MemberResponse(
            user_id=user.id,
            username=user.full_name,
            email=user.email,
            role=membership.role.value,
        )

    async def remove_member(self, team_id: int, user_id: int) -> bool:
        result = await self.session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == team_id,
                TeamMembership.user_id == user_id,
            )
        )
        membership = result.scalar_one_or_none()
        if not membership:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Member not found",
            )

        await self.session.delete(membership)
        await self.session.commit()
        return True
