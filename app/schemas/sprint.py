from datetime import date, datetime
from pydantic import BaseModel, field_validator


class SprintBase(BaseModel):
    name: str
    goal: str | None = None
    start_date: date
    end_date: date
    status: str = "planned"


class SprintCreate(SprintBase):
    @field_validator("end_date")
    @classmethod
    def end_date_not_before_start_date(cls, v: date, info) -> date:
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("end_date must be after or equal to start_date")
        return v


class SprintUpdate(BaseModel):
    name: str | None = None
    goal: str | None = None
    start_date: date | None = None
    end_date: date | None = None
    status: str | None = None


class SprintRead(SprintBase):
    id: int
    team_id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class SprintResponse(BaseModel):
    id: int
    name: str
    start_date: date
    end_date: date
    team_id: int

    model_config = {"from_attributes": True}
