from datetime import datetime
from pydantic import BaseModel


class TaskCreate(BaseModel):
    title: str
    description: str | None = None
    assignee_id: int | None = None


class TaskUpdate(BaseModel):
    sprint_id: int | None = None
    title: str | None = None
    description: str | None = None
    status: str | None = None
    priority: str | None = None
    assignee_id: int | None = None
    story_points: int | None = None


class TaskResponse(BaseModel):
    id: int
    team_id: int
    title: str
    description: str | None = None
    status: str
    priority: str
    assignee_id: int | None = None
    created_by: int
    story_points: int | None = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class TaskResponse(TaskRead):
    pass
