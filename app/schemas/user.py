from datetime import datetime
from pydantic import BaseModel, EmailStr, field_validator

from app.models.user import Role


class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    role: Role = Role.member
    is_active: bool = True


class UserCreate(UserBase):
    password: str


class UserUpdate(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = None
    role: Role | None = None
    is_active: bool | None = None


class UserRoleUpdate(BaseModel):
    role: str

    @field_validator("role")
    @classmethod
    def validate_role(cls, value: str) -> str:
        allowed = ["admin", "super_admin", "member"]
        if value not in allowed:
            raise ValueError(f"Role must be one of {allowed}")
        return value


class UserRead(UserBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}
