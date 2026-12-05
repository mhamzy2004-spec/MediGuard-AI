
from datetime import date

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)

from app.models.user import UserRole


# Complete profile response
class ProfileResponse(BaseModel):

    id: int
    full_name: str
    email: EmailStr
    role: UserRole
    is_active: bool

    patient_id: int | None = None
    caregiver_id: int | None = None

    phone_number: str | None = None
    date_of_birth: date | None = None
    gender: str | None = None

    model_config = ConfigDict(from_attributes=True)


# Update profile request
class ProfileUpdate(BaseModel):

    model_config = ConfigDict(extra="forbid")

    full_name: str | None = Field(
        default=None,
        min_length=2,
        max_length=150
    )

    phone_number: str | None = Field(
        default=None,
        max_length=30
    )

    date_of_birth: date | None = None

    gender: str | None = Field(
        default=None,
        max_length=30
    )

    @field_validator("full_name")
    @classmethod
    def validate_name(cls, value):

        if value is None:
            raise ValueError("Full name cannot be null")

        value = value.strip()

        if len(value) < 2:
            raise ValueError("Invalid full name")

        return value

    @field_validator("phone_number")
    @classmethod
    def validate_phone(cls, value):

        if value is None:
            return None

        value = value.strip()

        if not value:
            return None

        allowed = "0123456789+()- "

        if any(char not in allowed for char in value):
            raise ValueError("Invalid phone number")

        digits = sum(char.isdigit() for char in value)

        if digits < 7 or digits > 15:
            raise ValueError("Invalid phone number length")

        return value

    @field_validator("date_of_birth")
    @classmethod
    def validate_date_of_birth(cls, value):

        if value is not None and value > date.today():
            raise ValueError(
                "Date of birth cannot be in the future"
            )

        return value

    @field_validator("gender")
    @classmethod
    def validate_gender(cls, value):

        if value is None:
            return None

        value = value.strip().lower()

        allowed = [
            "male",
            "female",
            "other",
            "prefer not to say"
        ]

        if value not in allowed:
            raise ValueError("Invalid gender")

        return value


# Change password request
class ChangePasswordRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    current_password: str = Field(
        min_length=1,
        max_length=128
    )

    new_password: str = Field(
        min_length=8,
        max_length=128
    )


# General success response
class ProfileMessage(BaseModel):

    message: str
