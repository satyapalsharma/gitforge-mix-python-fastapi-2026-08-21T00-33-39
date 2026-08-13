from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.logger import log_event
from app.models.task import Task
from app.models.team_member import TeamMember
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate


class TaskService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: TaskCreate, created_by: int) -> TaskRead:
        task = Task(**payload.model_dump(), created_by=created_by)
        self.session.add(task)
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_created", task_id=task.id, team_id=task.team_id)
        return TaskRead.model_validate(task)

    async def get(self, task_id: int) -> Task | None:
        result = await self.session.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()

    async def list_by_team(self, team_id: int) -> list[TaskRead]:
        result = await self.session.execute(
            select(Task).where(Task.team_id == team_id)
        )
        tasks = result.scalars().all()
        return [TaskRead.model_validate(t) for t in tasks]

    async def list_by_sprint(self, sprint_id: int) -> list[TaskRead]:
        result = await self.session.execute(
            select(Task).where(Task.sprint_id == sprint_id)
        )
        tasks = result.scalars().all()
        return [TaskRead.model_validate(t) for t in tasks]

    async def update(self, task_id: int, payload: TaskUpdate) -> TaskRead | None:
        task = await self.get(task_id)
        if not task:
            return None
        for key, value in payload.model_dump(exclude_unset=True).items():
            setattr(task, key, value)
        await self.session.commit()
        await self.session.refresh(task)
        log_event("task_updated", task_id=task.id)
        return TaskRead.model_validate(task)

    async def update_assignee(
        self, task_id: int, assignee_id: int
    ) -> tuple[TaskRead | None, str | None]:
        task = await self.get(task_id)
        if not task:
            return None, "Task not found"

        member_result = await self.session.execute(
            select(TeamMember).where(
                TeamMember.team_id == task.team_id,
                TeamMember.user_id == assignee_id,
            )
        )
        if not member_result.scalar_one_or_none():
            return None, "Assignee is not a member of the team"

        task.assignee_id = assignee_id
        await self.session.commit()
        await self.session.refresh(task)
        log_event(
            "task_assignee_updated", task_id=task.id, assignee_id=assignee_id
        )
        return TaskRead.model_validate(task), None

    async def delete(self, task_id: int) -> bool:
        task = await self.get(task_id)
        if not task:
            return False
        await self.session.delete(task)
        await self.session.commit()
        log_event("task_deleted", task_id=task_id)
        return True

    async def is_team_admin(self, team_id: int, user_id: int) -> bool:
        result = await self.session.execute(
            select(TeamMember).where(
                TeamMember.team_id == team_id,
                TeamMember.user_id == user_id,
                TeamMember.role == "admin",
            )
        )
        return result.scalar_one_or_none() is not None
