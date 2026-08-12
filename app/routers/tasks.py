from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, check_team_membership
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.team import TeamMembership
from app.models.user import User
from app.schemas.task import TaskCreate, TaskResponse, TaskUpdate
from app.services.task import TaskService

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.post("/", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    payload: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(session)
    return await service.create(payload, created_by=current_user.id)


@router.get("/{task_id}", response_model=TaskResponse)
async def get_task(
    task_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
    service = TaskService(session)
    task = await service.get(task_id)
    if not task:
        raise NotFoundError("Task not found")
    return TaskResponse.model_validate(task)


@router.patch("/{task_id}", response_model=TaskResponse)
async def update_task(
    task_id: int,
    payload: TaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> TaskResponse:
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


team_tasks_router = APIRouter(prefix="/teams/{team_id}", tags=["team-tasks"])


@team_tasks_router.post("/tasks", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_team_task(
    team_id: int,
    task: TaskCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    membership: TeamMembership = Depends(check_team_membership),
) -> TaskResponse:
    if task.assignee_id is not None:
        result = await session.execute(
            select(TeamMembership).where(
                TeamMembership.team_id == team_id,
                TeamMembership.user_id == task.assignee_id,
            )
        )
        if not result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Assignee is not a member of this team",
            )

    service = TaskService(session)
    return await service.create_team_task(team_id, task, created_by=current_user.id)
