from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.models.user import User
from app.schemas.sprint import SprintCreate, SprintRead, SprintUpdate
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
