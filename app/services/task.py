from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ForbiddenError, NotFoundError
from app.core.logger import log_event
from app.models.team import TeamMembership
from app.models.task import Task
from app.models.team import TeamMembership
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: TaskCreate, created_by: int) -> TaskResponse:
        task = Task(**payload.model_dump(), created_by=created_by)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_created", task_id=task.id, team_id=task.team_id)
        return TaskResponse.model_validate(task)

    async def create_team_task(self, team_id: int, payload: TaskCreate, created_by: int) -> TaskResponse:
        if payload.assignee_id is not None:
            result = await self.session.execute(
                select(TeamMembership).where(
                    TeamMembership.team_id == team_id,
                    TeamMembership.user_id == payload.assignee_id,
                )
            )
            if not result.scalar_one_or_none():
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=400,
                    detail="Assignee is not a member of this team",
                )

        task = Task(**payload.model_dump(), team_id=team_id, created_by=created_by)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_created", task_id=task.id, team_id=task.team_id)
        return TaskResponse.model_validate(task)

    async def get(self, task_id: int) -> Task | None:
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def list_by_team(self, team_id: int) -> list[TaskResponse]:
        result = await self.session.execute(
            select(Task).where(Task.team_id == team_id)
        )
        tasks = result.scalars().all()
        return [TaskResponse.model_validate(t) for t in tasks]

    async def list_by_sprint(self, sprint_id: int) -> list[TaskResponse]:
        result = await self.session.execute(
            select(Task).where(Task.sprint_id == sprint_id)
        )
        tasks = result.scalars().all()
        return [TaskResponse.model_validate(t) for t in tasks]

    async def update(self, task_id: int, payload: TaskUpdate) -> TaskResponse | None:
        task = await self.get(task_id)
        if not task:
            return None
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(task, key, value)
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_updated", task_id=task.id)
        return TaskResponse.model_validate(task)

    async def delete(self, task_id: int) -> bool:
        task = await self.get(task_id)
        if not task:
            return False
        await self.session.delete(task)
        await self.session.commit()
        log_event("task_deleted", task_id=task_id)
        return True

    async def update_status(self, task_id: int, status: str, user_id: int) -> TaskRead | None:
        task = await self.get(task_id)
        if not task:
            return None

        is_assignee = task.assignee_id == user_id

        result = await self.session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == task.team_id,
                TeamMembership.user_id == user_id,
                TeamMembership.role == "admin",
            )
        )
        is_team_admin = result.scalar_one_or_none() is not None

        if not is_assignee and not is_team_admin:
            raise ForbiddenError("You are not authorized to update this task's status")

        task.status = status
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_status_updated", task_id=task.id, status=status)
        return TaskRead.model_validate(task)
