from datetime import datetime
from pydantic import BaseModel, Field


class TeamBase(BaseModel):
    name: str
    description: str | None = None


class TeamCreate(TeamBase):
    name: str = Field(..., min_length=1)


class TeamUpdate(BaseModel):
    name: str | None = None
    description: str | None = None


class TeamResponse(BaseModel):
    id: int
    name: str
    description: str | None
    created_by: int
    created_at: datetime

    model_config = {"from_attributes": True}


class InviteRequest(BaseModel):
    email: str
    role: str = "member"


class MemberUpdate(BaseModel):
    role: str


class MemberResponse(BaseModel):
    user_id: int
    username: str
    email: str
    role: str

    model_config = {"from_attributes": True}


class TeamWithRoleResponse(TeamBase):
    id: int
    user_role: str

    model_config = {"from_attributes": True}


class MemberResponse(BaseModel):
    user_id: int
    username: str
    email: str
    role: str

    model_config = {"from_attributes": True}
