from datetime import datetime
from enum import Enum
from pydantic import BaseModel


class TaskStatus(str, Enum):
    todo = "todo"
    in_progress = "in_progress"
    done = "done"


class TaskBase(BaseModel):
    team_id: int
    sprint_id: int | None = None
    title: str
    description: str | None = None
    status: TaskStatus = TaskStatus.todo
    priority: str = "medium"
    assignee_id: int | None = None
    story_points: int | None = None


class TaskCreate(TaskBase):
    pass


class TaskUpdate(BaseModel):
    sprint_id: int | None = None
    title: str | None = None
    description: str | None = None
    status: TaskStatus | None = None
    priority: str | None = None
    assignee_id: int | None = None
    story_points: int | None = None


class StatusUpdate(BaseModel):
    status: TaskStatus


class TaskRead(TaskBase):
    id: int
    created_by: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
