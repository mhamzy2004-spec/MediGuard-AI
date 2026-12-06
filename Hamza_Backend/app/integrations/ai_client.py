
import httpx

from fastapi import HTTPException
from pydantic import ValidationError

from app.core.config import (
    AI_SERVICE_URL,
    AI_REQUEST_TIMEOUT
)

from app.schemas.recognition import (
    AIRecognitionResponse
)

from app.schemas.prescription_extraction import (
    AIPrescriptionExtractionResponse
)


# ==========================================
# SHARED AI SERVICE REQUEST
# ==========================================

async def request_ai_service(
    endpoint: str,
    image_bytes: bytes,
    content_type: str,
    filename_prefix: str,
    response_schema
):

    extension = (
        ".png"
        if content_type == "image/png"
        else ".jpg"
    )

    filename = filename_prefix + extension

    try:

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(
                AI_REQUEST_TIMEOUT,
                connect=5.0
            ),
            trust_env=False
        ) as client:

            response = await client.post(
                f"{AI_SERVICE_URL}{endpoint}",
                files={
                    "file": (
                        filename,
                        image_bytes,
                        content_type
                    )
                }
            )

            response.raise_for_status()

            return response_schema.model_validate(
                response.json()
            )

    except httpx.TimeoutException:

        raise HTTPException(
            status_code=504,
            detail="AI service request timed out"
        )

    except httpx.ConnectError:

        raise HTTPException(
            status_code=503,
            detail="AI service is unavailable"
        )

    except httpx.HTTPStatusError as exc:

        status = exc.response.status_code

        if status in {400, 413, 415}:

            raise HTTPException(
                status_code=status,
                detail="AI service rejected the image"
            )

        if status == 503:

            raise HTTPException(
                status_code=503,
                detail="AI service is busy. Please retry."
            )

        raise HTTPException(
            status_code=502,
            detail="AI service processing failed"
        )

    except (ValidationError, ValueError):

        raise HTTPException(
            status_code=502,
            detail="Invalid AI service response"
        )

    except httpx.RequestError:

        raise HTTPException(
            status_code=503,
            detail="Unable to communicate with AI service"
        )


# ==========================================
# MEDICINE RECOGNITION
# ==========================================

async def recognize_image(
    image_bytes: bytes,
    content_type: str
) -> AIRecognitionResponse:

    return await request_ai_service(
        endpoint="/recognize",
        image_bytes=image_bytes,
        content_type=content_type,
        filename_prefix="medicine",
        response_schema=AIRecognitionResponse
    )


# ==========================================
# PRESCRIPTION EXTRACTION
# ==========================================

async def extract_prescription_image(
    image_bytes: bytes,
    content_type: str
) -> AIPrescriptionExtractionResponse:

    return await request_ai_service(
        endpoint="/extract-prescription",
        image_bytes=image_bytes,
        content_type=content_type,
        filename_prefix="prescription",
        response_schema=AIPrescriptionExtractionResponse
    )
