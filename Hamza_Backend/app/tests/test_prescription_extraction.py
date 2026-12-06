
import asyncio

from copy import deepcopy
from unittest.mock import AsyncMock

import httpx
import pytest

from pydantic import ValidationError

from app.schemas.prescription_extraction import (
    AIPrescriptionExtractionResponse
)

from app.services import (
    prescription_extraction_service as service
)


def sample_response():

    return {
        "status": "REVIEW_REQUIRED",
        "raw_text": "ExampleMed 500 mg 1 tablet",
        "ocr_lines": [
            {
                "text": "ExampleMed 500 mg 1 tablet",
                "confidence": 0.95,
                "bounding_box": [
                    [0, 0],
                    [100, 0],
                    [100, 20],
                    [0, 20]
                ]
            }
        ],
        "average_ocr_confidence": 0.95,
        "medicines": [
            {
                "medicine_name": "ExampleMed",
                "strength": "500 mg",
                "dosage": "1 tablet",
                "frequency": None,
                "duration": None,
                "instructions": None,
                "ocr_confidence": 0.95,
                "source_text": (
                    "ExampleMed 500 mg 1 tablet"
                ),
                "match_status": "UNMATCHED_CANDIDATE",
                "verification_status": "pending",
                "review_required": True,
                "missing_fields": [
                    "frequency",
                    "duration"
                ]
            }
        ],
        "medicine_count": 1,
        "unmatched_lines": [],
        "ocr_engine": "PaddleOCR",
        "preprocessing_method": "original",
        "ner_method": (
            "dictionary_and_rule_based_ner_with_fallback"
        ),
        "model_version": "RX-PROTOTYPE-V1",
        "verified": False,
        "review_required": True,
        "message": "Review required"
    }


# ==========================================
# RESPONSE VALIDATION TESTS
# ==========================================

def test_valid_extraction_response():

    result = (
        AIPrescriptionExtractionResponse.model_validate(
            sample_response()
        )
    )

    assert result.medicine_count == 1

    assert result.verified is False


def test_reject_automatic_verification():

    data = sample_response()

    data["verified"] = True

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_reject_verified_medicine():

    data = sample_response()

    data["medicines"][0][
        "verification_status"
    ] = "verified"

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_reject_disabled_review():

    data = sample_response()

    data["review_required"] = False

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_reject_invalid_confidence():

    data = sample_response()

    data["average_ocr_confidence"] = 1.5

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_reject_incorrect_medicine_count():

    data = sample_response()

    data["medicine_count"] = 10

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_reject_inconsistent_status():

    data = sample_response()

    data["status"] = "NO_TEXT"

    with pytest.raises(ValidationError):

        AIPrescriptionExtractionResponse.model_validate(
            data
        )


def test_valid_no_text_response():

    data = sample_response()

    data.update({
        "status": "NO_TEXT",
        "raw_text": "",
        "ocr_lines": [],
        "average_ocr_confidence": 0.0,
        "medicines": [],
        "medicine_count": 0
    })

    result = (
        AIPrescriptionExtractionResponse.model_validate(
            data
        )
    )

    assert result.status == "NO_TEXT"

    assert result.medicine_count == 0


# ==========================================
# RXNORM REFERENCE TESTS
# ==========================================

def test_rxnorm_reference_found(monkeypatch):

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            return_value={
                "found": True,
                "rxcui": ["12345"]
            }
        )
    )

    result = asyncio.run(
        service.lookup_rxnorm_reference(
            "ExampleMed"
        )
    )

    assert result.status == "REFERENCE_FOUND"

    assert result.verified is False


def test_rxnorm_multiple_references(monkeypatch):

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            return_value={
                "found": True,
                "rxcui": ["12345", "67890"]
            }
        )
    )

    result = asyncio.run(
        service.lookup_rxnorm_reference(
            "ExampleMed"
        )
    )

    assert result.status == "MULTIPLE_REFERENCES"

    assert len(result.rxcui) == 2


def test_rxnorm_no_match(monkeypatch):

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            return_value={
                "found": False,
                "rxcui": []
            }
        )
    )

    result = asyncio.run(
        service.lookup_rxnorm_reference(
            "ExampleMed"
        )
    )

    assert result.status == "NO_MATCH"


def test_rxnorm_unavailable(monkeypatch):

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            side_effect=httpx.ConnectError(
                "Connection failed"
            )
        )
    )

    result = asyncio.run(
        service.lookup_rxnorm_reference(
            "ExampleMed"
        )
    )

    assert result.status == "UNAVAILABLE"

    assert result.verified is False


# ==========================================
# PRESCRIPTION SERVICE TESTS
# ==========================================

def test_unknown_candidate_lookup_skipped(
    monkeypatch
):

    ai_result = (
        AIPrescriptionExtractionResponse.model_validate(
            sample_response()
        )
    )

    monkeypatch.setattr(
        service,
        "extract_prescription_image",
        AsyncMock(return_value=ai_result)
    )

    lookup = AsyncMock()

    monkeypatch.setattr(
        service,
        "search_medicine",
        lookup
    )

    result = asyncio.run(
        service.process_prescription(
            b"test-image",
            "image/png"
        )
    )

    assert result.medicine_count == 1

    assert result.medicines[0].rxnorm.status == (
        "NOT_CHECKED"
    )

    assert result.verified is False

    lookup.assert_not_awaited()


def test_known_medicine_reference_lookup(
    monkeypatch
):

    data = deepcopy(sample_response())

    data["medicines"][0]["match_status"] = (
        "LOCAL_DICTIONARY_MATCH"
    )

    ai_result = (
        AIPrescriptionExtractionResponse.model_validate(
            data
        )
    )

    monkeypatch.setattr(
        service,
        "extract_prescription_image",
        AsyncMock(return_value=ai_result)
    )

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            return_value={
                "found": True,
                "rxcui": ["12345"]
            }
        )
    )

    result = asyncio.run(
        service.process_prescription(
            b"test-image",
            "image/png"
        )
    )

    medicine = result.medicines[0]

    assert medicine.rxnorm.status == (
        "REFERENCE_FOUND"
    )

    assert medicine.rxnorm.verified is False

    assert medicine.verification_status == "pending"

    assert medicine.review_required is True


def test_extraction_survives_rxnorm_failure(
    monkeypatch
):

    data = sample_response()

    data["medicines"][0]["match_status"] = (
        "LOCAL_DICTIONARY_MATCH"
    )

    ai_result = (
        AIPrescriptionExtractionResponse.model_validate(
            data
        )
    )

    monkeypatch.setattr(
        service,
        "extract_prescription_image",
        AsyncMock(return_value=ai_result)
    )

    monkeypatch.setattr(
        service,
        "search_medicine",
        AsyncMock(
            side_effect=httpx.ConnectError(
                "Service unavailable"
            )
        )
    )

    result = asyncio.run(
        service.process_prescription(
            b"test-image",
            "image/png"
        )
    )

    assert result.medicine_count == 1

    assert result.medicines[0].rxnorm.status == (
        "UNAVAILABLE"
    )

    assert result.review_required is True
