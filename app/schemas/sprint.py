from datetime import date, datetime
from pydantic import BaseModel


class SprintBase(BaseModel):
    team_id: int
    name: str
    goal: str | None = None
    start_date: date
    end_date: date
    status: str = "planned"


class SprintCreate(SprintBase):
    pass


class SprintUpdate(BaseModel):
    name: str | None = None
    goal: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: str | None = None


class SprintRead(SprintBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SprintSummary(BaseModel):
    sprint_id: int
    total_tasks: int
    completed_count: int
    in_progress_count: int
    completion_percentage: float
