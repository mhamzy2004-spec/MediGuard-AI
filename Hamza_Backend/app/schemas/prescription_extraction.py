
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    model_validator,
)


class OCRLine(BaseModel):

    text: str

    confidence: float = Field(
        ge=0,
        le=1
    )

    bounding_box: list[tuple[float, float]] = Field(
        min_length=4,
        max_length=4
    )


class ExtractedMedicine(BaseModel):

    medicine_name: str = Field(
        min_length=1,
        max_length=255
    )

    strength: str | None = None

    dosage: str | None = None

    frequency: str | None = None

    duration: str | None = None

    instructions: str | None = None

    ocr_confidence: float = Field(
        ge=0,
        le=1
    )

    source_text: str

    match_status: Literal[
        "LOCAL_DICTIONARY_MATCH",
        "UNMATCHED_CANDIDATE"
    ]

    verification_status: Literal["pending"]

    review_required: Literal[True]

    missing_fields: list[str]


class AIPrescriptionExtractionResponse(BaseModel):

    status: Literal[
        "REVIEW_REQUIRED",
        "NO_TEXT",
        "NO_MEDICINE_ENTITIES"
    ]

    raw_text: str

    ocr_lines: list[OCRLine]

    average_ocr_confidence: float = Field(
        ge=0,
        le=1
    )

    medicines: list[ExtractedMedicine]

    medicine_count: int = Field(ge=0)

    unmatched_lines: list[str]

    ocr_engine: str

    preprocessing_method: str

    ner_method: str

    model_version: str

    verified: Literal[False]

    review_required: Literal[True]

    message: str

    @model_validator(mode="after")
    def validate_extraction(self):

        if self.medicine_count != len(self.medicines):

            raise ValueError(
                "Medicine count does not match extracted medicines"
            )

        if self.status == "REVIEW_REQUIRED":

            if not self.medicines or not self.raw_text.strip():

                raise ValueError(
                    "Review status requires extracted medicines and text"
                )

        else:

            if self.medicines:

                raise ValueError(
                    "Invalid medicines for extraction status"
                )

        if self.status == "NO_TEXT":

            if self.raw_text.strip() or self.ocr_lines:

                raise ValueError(
                    "NO_TEXT status contains OCR text"
                )

        if self.status == "NO_MEDICINE_ENTITIES":

            if not self.raw_text.strip():

                raise ValueError(
                    "Expected OCR text"
                )

        return self


class RxNormReference(BaseModel):

    status: Literal[
        "REFERENCE_FOUND",
        "MULTIPLE_REFERENCES",
        "NO_MATCH",
        "UNAVAILABLE",
        "NOT_CHECKED"
    ]

    rxcui: list[str] = Field(
        default_factory=list
    )

    source: Literal["RxNorm"] = "RxNorm"

    verified: Literal[False] = False


class PrescriptionMedicineResponse(ExtractedMedicine):

    rxnorm: RxNormReference


class PrescriptionExtractionResponse(
    AIPrescriptionExtractionResponse
):

    medicines: list[PrescriptionMedicineResponse]
