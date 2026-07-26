from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import log_event
from app.models.team import Team
from app.schemas.team import TeamCreate, TeamRead, TeamUpdate


class TeamService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: TeamCreate, created_by: int) -> TeamRead:
        team = Team(**payload.model_dump(), created_by=created_by)
        self.session.add(team)
        await self.session.commit()
        await self.session.refresh(team)
        log_event("team_created", team_id=team.id, created_by=created_by)
        return TeamRead.model_validate(team)

    async def get(self, team_id: int) -> Team | None:
        result = await self.session.execute(select(Team).where(Team.id == team_id))
        return result.scalar_one_or_none()

    async def list_all(self) -> list[TeamRead]:
        result = await self.session.execute(select(Team))
        teams = result.scalars().all()
        return [TeamRead.model_validate(t) for t in teams]

    async def update(self, team_id: int, payload: TeamUpdate) -> TeamRead | None:
        team = await self.get(team_id)
        if not team:
            return None
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(team, key, value)
        await self.session.commit()
        await self.session.refresh(team)
        log_event("team_updated", team_id=team.id)
        return TeamRead.model_validate(team)

    async def delete(self, team_id: int) -> bool:
        team = await self.get(team_id)
        if not team:
            return False
        await self.session.delete(team)
        await self.session.commit()
        log_event("team_deleted", team_id=team_id)
        return True
