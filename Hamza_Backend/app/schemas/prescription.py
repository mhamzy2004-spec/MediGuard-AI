from datetime import date, datetime

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
)


class PrescriptionItemCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    medicine_id: int | None = Field(default=None, gt=0)

    extracted_medicine_name: str = Field(
        min_length=1,
        max_length=255,
    )

    strength: str | None = Field(
        default=None, max_length=100
    )

    dosage: str | None = Field(
        default=None, max_length=100
    )

    frequency: str | None = Field(
        default=None, max_length=100
    )

    duration: str | None = Field(
        default=None, max_length=100
    )

    instructions: str | None = Field(
        default=None, max_length=5000
    )

    ocr_confidence: float | None = Field(
        default=None, ge=0, le=1
    )


class PrescriptionCreate(BaseModel):

    model_config = ConfigDict(
        extra="forbid",
        str_strip_whitespace=True,
    )

    patient_id: int = Field(gt=0)

    doctor_id: int | None = Field(
        default=None, gt=0
    )

    prescription_date: date | None = None

    image_url: str | None = Field(
        default=None, max_length=500
    )

    extracted_text: str | None = Field(
        default=None, max_length=50000
    )

    items: list[PrescriptionItemCreate] = Field(
        min_length=1,
        max_length=50,
    )

    @field_validator("prescription_date")
    @classmethod
    def validate_prescription_date(cls, value):
        if value is not None and value > date.today():
            raise ValueError(
                "Prescription date cannot be in the future"
            )

        return value


class PrescriptionItemResponse(PrescriptionItemCreate):

    id: int
    prescription_id: int
    verification_status: str

    model_config = ConfigDict(from_attributes=True)


class PrescriptionResponse(BaseModel):

    id: int
    patient_id: int
    doctor_id: int | None
    prescription_date: date | None
    image_url: str | None
    extracted_text: str | None
    status: str
    created_at: datetime | None

    items: list[PrescriptionItemResponse]

    model_config = ConfigDict(from_attributes=True)