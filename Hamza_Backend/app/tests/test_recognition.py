
import pytest

from pydantic import ValidationError

from app.schemas.recognition import AIRecognitionResponse

from app.services.dataset_service import (
    get_medicine_by_drug_id
)


def valid_result():

    return {
        "status": "CANDIDATE_IDENTIFIED",
        "medicine_id": "PK-MED-024",
        "accepted": False,
        "verified": False,
        "confirmation_required": True,
        "reasons": ["HUMAN_CONFIRMATION_REQUIRED"],
        "model_version": "I03"
    }


def test_valid_recognition_response():

    result = AIRecognitionResponse(**valid_result())

    assert result.medicine_id == "PK-MED-024"
    assert result.verified is False


def test_automatic_verification_rejected():

    data = valid_result()
    data["verified"] = True

    with pytest.raises(ValidationError):
        AIRecognitionResponse(**data)


def test_automatic_acceptance_rejected():

    data = valid_result()
    data["accepted"] = True

    with pytest.raises(ValidationError):
        AIRecognitionResponse(**data)


def test_confirmation_is_required():

    data = valid_result()
    data["confirmation_required"] = False

    with pytest.raises(ValidationError):
        AIRecognitionResponse(**data)


def test_candidate_requires_id():

    data = valid_result()
    data["medicine_id"] = None

    with pytest.raises(ValidationError):
        AIRecognitionResponse(**data)


def test_uncertain_result():

    data = valid_result()
    data["status"] = "UNCERTAIN"
    data["medicine_id"] = None

    result = AIRecognitionResponse(**data)

    assert result.medicine_id is None


def test_uncertain_result_cannot_expose_candidate():

    data = valid_result()
    data["status"] = "UNCERTAIN"

    with pytest.raises(ValidationError):
        AIRecognitionResponse(**data)


def test_dataset_medicine_lookup():

    medicine = get_medicine_by_drug_id("PK-MED-024")

    assert medicine is not None
    assert medicine.drug_id == "PK-MED-024"
    assert "norvasc" in medicine.medicine_name.lower()


def test_unknown_dataset_medicine():

    medicine = get_medicine_by_drug_id("PK-MED-999999")

    assert medicine is None
