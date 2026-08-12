from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, check_team_membership
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.team_membership import TeamMembership
from app.models.user import User
from app.schemas.task import TaskCreate, TaskRead, TaskResponse, TaskUpdate
from app.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    service = TaskService(session)
    return await service.create(payload, created_by=current_user.id)


@router.get("/{task_id}", response_model=TaskRead)
async def get_task(
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    service = TaskService(session)
    task = await service.get(task_id)
    if not task:
        raise NotFoundError("Task not found")
    return TaskRead.model_validate(task)


@router.get("/teams/{team_id}/tasks", response_model=List[TaskResponse])
async def list_tasks(
    team_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    membership: TeamMembership = Depends(check_team_membership),
) -> List[TaskResponse]:
    service = TaskService(session)
    return await service.list_by_team(team_id)


@router.patch("/{task_id}", response_model=TaskRead)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskRead:
    service = TaskService(session)
    task = await service.update(task_id, payload)
    if not task:
        raise NotFoundError("Task not found")
    return task


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    service = TaskService(session)
    ok = await service.delete(task_id)
    if not ok:
        raise NotFoundError("Task not found")
