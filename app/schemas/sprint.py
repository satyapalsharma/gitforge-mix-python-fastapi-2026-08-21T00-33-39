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


class SprintTaskUpdate(BaseModel):
    task_ids: list[int]
