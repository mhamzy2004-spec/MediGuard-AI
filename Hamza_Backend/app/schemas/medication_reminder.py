
from datetime import datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    AwareDatetime
)


class MedicationReminderCreate(BaseModel):

    schedule_id: int = Field(gt=0)

    scheduled_at: AwareDatetime


class MedicationReminderResponse(BaseModel):

    id: int

    schedule_id: int

    scheduled_at: datetime

    status: str

    sent_at: datetime | None

    responded_at: datetime | None

    created_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )
