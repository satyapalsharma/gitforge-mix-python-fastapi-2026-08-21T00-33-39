from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.sprint import Sprint
from app models.task import Task
from app.models.team_member import TeamMember
from app.models.user import User
from app.schemas.sprint import SprintCreate, SprintRead, SprintSummary, SprintUpdate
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


@router.get("/{sprint_id}/summary", response_model=SprintSummary)
async def sprint_summary(
    sprint_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintSummary:
    # Fetch sprint
    sprint_result = await session.execute(select(Sprint).where(Sprint.id == sprint_id))
    sprint = sprint_result.scalar_one_or_none()
    if not sprint:
        raise NotFoundError("Sprint not found")

    # Verify current user is a member of the sprint's team
    member_result = await session.execute(
        select(TeamMember).where(
            TeamMember.team_id == sprint.team_id,
            TeamMember.user_id == current_user.id,
        )
    )
    if not member_result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not a team member",
        )

    # Query tasks for this sprint
    tasks_result = await session.execute(
        select(Task).where(Task.sprint_id == sprint_id)
    )
    tasks = tasks_result.scalars().all()

    total_tasks = len(tasks)
    completed_count = sum(1 for t in tasks if t.status == "done")
    in_progress_count = sum(1 for t in tasks if t.status == "in_progress")
    completion_percentage = (
        (completed_count / total_tasks * 100) if total_tasks > 0 else 0.0
    )

    return SprintSummary(
        sprint_id=sprint_id,
        total_tasks=total_tasks,
        completed_count=completed_count,
        in_progress_count=in_progress_count,
        completion_percentage=round(completion_percentage, 2),
    )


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
