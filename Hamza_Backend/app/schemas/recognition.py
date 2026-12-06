
from typing import Literal

from pydantic import BaseModel, Field, model_validator


class AIRecognitionResponse(BaseModel):

    status: Literal[
        "CANDIDATE_IDENTIFIED",
        "UNCERTAIN",
        "UNKNOWN_OR_UNSUPPORTED"
    ]

    medicine_id: str | None = Field(
        default=None,
        pattern=r"^PK-MED-[0-9]+$"
    )

    accepted: Literal[False]
    verified: Literal[False]
    confirmation_required: Literal[True]

    reasons: list[str]
    model_version: str

    @model_validator(mode="after")
    def validate_candidate(self):

        if self.status == "CANDIDATE_IDENTIFIED":
            if not self.medicine_id:
                raise ValueError("Candidate ID is required")

        elif self.medicine_id is not None:
            raise ValueError(
                "Uncertain results must not expose a medicine ID"
            )

        return self


class DatasetMedicineResponse(BaseModel):

    drug_id: str
    medicine_name: str
    generic_name: str | None = None
    brand_name: str | None = None
    active_ingredient: str | None = None
    strength: str | None = None
    dosage_form: str | None = None
    manufacturer: str | None = None
    disease_category: str | None = None
    proposed_rxcui: str | None = None
    source: str | None = None
    is_active: bool = False
    verification_status: str | None = None
    rxnorm_match_status: str | None = None


class RecognitionResponse(AIRecognitionResponse):

    medicine: DatasetMedicineResponse | None = None

    rxnorm: dict | None = None

    message: str
