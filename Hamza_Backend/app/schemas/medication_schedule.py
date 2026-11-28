
from datetime import date, time, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator
)


class MedicationScheduleCreate(BaseModel):

    prescription_item_id: int = Field(gt=0)

    scheduled_time: time

    timezone: str = Field(
        default="Asia/Karachi",
        max_length=100
    )

    start_date: date

    end_date: date | None = None

    instructions: str | None = Field(
        default=None,
        max_length=500
    )

    @field_validator("scheduled_time")
    @classmethod
    def validate_time(cls, value):

        if value.tzinfo is not None:
            raise ValueError(
                "Use local time without timezone offset"
            )

        return value

    @field_validator("timezone")
    @classmethod
    def validate_timezone(cls, value):

        try:
            ZoneInfo(value)

        except (ZoneInfoNotFoundError, ValueError):
            raise ValueError("Invalid timezone")

        return value

    @model_validator(mode="after")
    def validate_dates(self):

        if (
            self.end_date is not None
            and self.end_date < self.start_date
        ):
            raise ValueError(
                "End date cannot be before start date"
            )

        return self


class MedicationScheduleResponse(
    MedicationScheduleCreate
):

    id: int

    is_active: bool

    created_at: datetime | None

    updated_at: datetime | None

    model_config = ConfigDict(
        from_attributes=True
    )
