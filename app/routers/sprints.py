from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.core.errors import NotFoundError
from app.db.session import get_session
from app.dependencies import check_team_admin
from app.models.user import User
from app.schemas.sprint import SprintCreate, SprintResponse, SprintUpdate
from app.services.sprint import SprintService

router = APIRouter(prefix="/sprints", tags=["sprints"])


@router.post("/", response_model=SprintResponse, status_code=status.HTTP_201_CREATED)
async def create_sprint(
    team_id: int,
    sprint: SprintCreate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
    admin: bool = Depends(check_team_admin),
) -> SprintResponse:
    service = SprintService(session)
    return await service.create(sprint, team_id=team_id)


@router.get("/{sprint_id}", response_model=SprintResponse)
async def get_sprint(
    sprint_id: int,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintResponse:
    service = SprintService(session)
    sprint = await service.get(sprint_id)
    if not sprint:
        raise NotFoundError("Sprint not found")
    return SprintResponse.model_validate(sprint)


@router.patch("/{sprint_id}", response_model=SprintResponse)
async def update_sprint(
    sprint_id: int,
    payload: SprintUpdate,
    session: AsyncSession = Depends(get_session),
    current_user: User = Depends(get_current_user),
) -> SprintResponse:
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
