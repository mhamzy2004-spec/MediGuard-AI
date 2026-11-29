
from datetime import datetime

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)

from app.models.user import UserRole


class UserRegister(BaseModel):

    full_name: str = Field(
        min_length=2,
        max_length=150
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    role: UserRole = UserRole.PATIENT

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value):

        value = value.strip()

        if len(value) < 2:
            raise ValueError("Invalid full name")

        return value

    @field_validator("role")
    @classmethod
    def validate_role(cls, value):

        if value not in [
            UserRole.PATIENT,
            UserRole.CAREGIVER
        ]:
            raise ValueError(
                "This role requires administrator approval"
            )

        return value


class UserLogin(BaseModel):

    email: EmailStr

    password: str = Field(
        min_length=1,
        max_length=128
    )


class UserResponse(BaseModel):

    id: int

    full_name: str

    email: EmailStr

    role: UserRole

    is_active: bool

    created_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )


class TokenResponse(BaseModel):

    access_token: str

    token_type: str = "bearer"
