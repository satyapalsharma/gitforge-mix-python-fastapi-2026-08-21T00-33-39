from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.dependencies import check_team_permission
from app.models.sprint import Sprint
from app.models.sprint_task import SprintTask
from app.models.task import Task
from app.models.user import User
from app.schemas.sprint import SprintCreate, SprintRead, SprintTaskUpdate, SprintUpdate
from app.services.sprint import SprintService

router = APIRouter(prefix="/sprints", tags=["sprints"])


@router.post("/", response_model=SprintRead, status_code=status.HTTP_201_CREATED)
async def create_sprint(
    payload: SprintCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintRead:
    service = SprintService(session)
    return await service.create(payload)


@router.get("/{sprint_id}", response_model=SprintRead)
async def get_sprint(
    sprint_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintRead:
    service = SprintService(session)
    sprint = await service.get(sprint_id)
    if not sprint:
        raise NotFoundError("Sprint not found")
    return SprintRead.model_validate(sprint)


@router.patch("/{sprint_id}", response_model=SprintRead)
async def update_sprint(
    sprint_id: int,
    payload: SprintUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintRead:
    service = SprintService(session)
    sprint = await service.update(sprint_id, payload)
    if not sprint:
        raise NotFoundError("Sprint not found")
    return sprint


@router.delete("/{sprint_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sprint(
    sprint_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> None:
    service = SprintService(session)
    ok = await service.delete(sprint_id)
    if not ok:
        raise NotFoundError("Sprint not found")


@router.patch("/{sprint_id}/tasks", status_code=status.HTTP_200_OK)
async def assign_tasks_to_sprint(
    sprint_id: int,
    payload: SprintTaskUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> dict:
    sprint = await session.get(Sprint, sprint_id)
    if not sprint:
        raise NotFoundError("Sprint not found")

    is_admin = await check_team_permission(sprint.team_id, current_user, session)
    if not is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Only team admins can assign tasks to a sprint",
        )

    if payload.task_ids:
        result = await session.execute(
            select(Task).where(Task.id.in_(payload.task_ids))
        )
        tasks = result.scalars().all()
        task_map = {task.id: task for task in tasks}

        for task_id in payload.task_ids:
            task = task_map.get(task_id)
            if not task:
                raise NotFoundError(f"Task {task_id} not found")
            if task.team_id != sprint.team_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail=f"Task {task_id} does not belong to the sprint's team",
                )

        await session.execute(
            delete(SprintTask).where(SprintTask.sprint_id == sprint_id)
        )

        for task_id in payload.task_ids:
            sprint_task = SprintTask(sprint_id=sprint_id, task_id=task_id)
            session.add(sprint_task)

    else:
        await session.execute(
            delete(SprintTask).where(SprintTask.sprint_id == sprint_id)
        )

    await session.commit()
    return {"message": "Tasks assigned to sprint"}
