
from datetime import datetime
from enum import Enum

from pydantic import (
    BaseModel,
    EmailStr,
    Field,
    ConfigDict,
    field_validator
)


class LinkStatus(str, Enum):

    PENDING = "pending"
    APPROVED = "approved"
    REJECTED = "rejected"
    REVOKED = "revoked"


class CaregiverLinkRequest(BaseModel):

    model_config = ConfigDict(extra="forbid")

    patient_email: EmailStr

    relationship_type: str = Field(
        min_length=2,
        max_length=50
    )

    @field_validator("patient_email")
    @classmethod
    def normalize_email(cls, value):

        return str(value).strip().lower()

    @field_validator("relationship_type", mode="before")
    @classmethod
    def validate_relationship(cls, value):

        if isinstance(value, str):
            return value.strip()

        return value


class CaregiverLinkResponse(BaseModel):

    model_config = ConfigDict(from_attributes=True)

    id: int

    caregiver_id: int
    patient_id: int

    caregiver_name: str | None = None
    patient_name: str | None = None

    relationship_type: str | None = None

    status: LinkStatus
    is_approved: bool

    created_at: datetime
    updated_at: datetime
    responded_at: datetime | None = None


class CaregiverLinkMessage(BaseModel):

    message: str


class CaregiverDashboardSummary(BaseModel):

    linked_patients: int = Field(ge=0)
    pending_requests: int = Field(ge=0)
