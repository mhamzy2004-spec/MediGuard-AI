
import logging
import httpx

from fastapi import HTTPException
from starlette.concurrency import run_in_threadpool

from app.integrations.ai_client import recognize_image

from app.integrations.rxnorm import get_medicine_details

from app.services.dataset_service import (
    get_medicine_by_drug_id
)

from app.schemas.recognition import RecognitionResponse


logger = logging.getLogger(__name__)


async def recognize_medicine(
    image_bytes: bytes,
    content_type: str
):

    result = await recognize_image(
        image_bytes,
        content_type
    )

    if result.status != "CANDIDATE_IDENTIFIED":

        message = (
            "Medicine could not be confidently identified. "
            "Please capture a clearer packaging image."
            if result.status == "UNCERTAIN"
            else "Unknown or unsupported medicine."
        )

        return RecognitionResponse(
            **result.model_dump(),
            medicine=None,
            rxnorm=None,
            message=message
        )

    try:

        medicine = await run_in_threadpool(
            get_medicine_by_drug_id,
            result.medicine_id
        )

    except Exception:

        logger.exception("Medicine dataset lookup failed")

        raise HTTPException(
            status_code=503,
            detail="Medicine dataset is unavailable"
        )

    if medicine is None:

        raise HTTPException(
            status_code=502,
            detail="AI candidate is missing from the dataset"
        )

    rxnorm = None

    rxcui = medicine.proposed_rxcui

    if rxcui and rxcui.isascii() and rxcui.isdigit():

        try:

            details = await get_medicine_details(rxcui)

            if (
                details
                and details.get("suppression_status") == "N"
            ):

                rxnorm = {
                    "status": "PRELIMINARY_MATCH",
                    "verified": False,
                    "details": details
                }

            else:

                rxnorm = {
                    "status": "NO_ACTIVE_MATCH",
                    "verified": False
                }

        except (httpx.HTTPError, ValueError):

            rxnorm = {
                "status": "UNAVAILABLE",
                "verified": False
            }

    return RecognitionResponse(
        **result.model_dump(),
        medicine=medicine,
        rxnorm=rxnorm,
        message=(
            "Possible medicine identified. "
            "Confirm the name, strength and dosage form "
            "with the original packaging. "
            "This result is not clinically verified."
        )
    )
