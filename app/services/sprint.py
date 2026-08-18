from datetime import date
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import log_event
from app.models.sprint import Sprint
from app.schemas.sprint import SprintCreate, SprintResponse, SprintRead, SprintUpdate


class SprintService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: SprintCreate, team_id: int) -> SprintResponse:
        sprint = Sprint(**payload.model_dump(), team_id=team_id)
        self.session.add(sprint)
        await self.session.commit()
        await self.session.refresh(sprint)
        log_event("sprint_created", sprint_id=sprint.id, team_id=sprint.team_id)
        return SprintResponse.model_validate(sprint)

    async def get(self, sprint_id: int) -> Sprint | None:
        result = await self.session.execute(select(Sprint).where(Sprint.id == sprint_id))
        return result.scalar_one_or_none()

    async def list_by_team(self, team_id: int) -> list[SprintRead]:
        result = await self.session.execute(
            select(Sprint)
            .where(Sprint.team_id == team_id)
            .order_by(Sprint.start_date)
        )
        sprints = result.scalars().all()
        return [SprintRead.model_validate(s) for s in sprints]

    async def update(self, sprint_id: int, payload: SprintUpdate) -> SprintRead | None:
        sprint = await self.get(sprint_id)
        if not sprint:
            return None
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(sprint, key, value)
        await self.session.commit()
        await self.session.refresh(sprint)
        log_event("sprint_updated", sprint_id=sprint.id)
        return SprintRead.model_validate(sprint)

    async def delete(self, sprint_id: int) -> bool:
        sprint = await self.get(sprint_id)
        if not sprint:
            return False
        await self.session.delete(sprint)
        await self.session.commit()
        log_event("sprint_deleted", sprint_id=sprint_id)
        return True
