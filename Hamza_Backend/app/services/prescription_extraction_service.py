
import asyncio
import httpx

from app.integrations.ai_client import (
    extract_prescription_image
)

from app.integrations.rxnorm import (
    search_medicine
)

from app.schemas.prescription_extraction import (
    RxNormReference,
    PrescriptionMedicineResponse,
    PrescriptionExtractionResponse
)


MAX_RXNORM_LOOKUPS = 10


# ==========================================
# RXNORM REFERENCE LOOKUP
# ==========================================

async def lookup_rxnorm_reference(
    medicine_name: str
) -> RxNormReference:

    try:

        result = await asyncio.wait_for(
            search_medicine(medicine_name),
            timeout=15.0
        )

        raw_ids = result.get("rxcui", [])

        if not isinstance(raw_ids, list):

            return RxNormReference(
                status="UNAVAILABLE"
            )

        rxcui = list(dict.fromkeys(
            str(value)
            for value in raw_ids
            if str(value).isascii()
            and str(value).isdigit()
        ))

        if not rxcui:

            return RxNormReference(
                status="NO_MATCH"
            )

        if len(rxcui) > 1:

            return RxNormReference(
                status="MULTIPLE_REFERENCES",
                rxcui=rxcui
            )

        return RxNormReference(
            status="REFERENCE_FOUND",
            rxcui=rxcui
        )

    except (
        httpx.HTTPError,
        TimeoutError,
        ValueError,
        TypeError,
        AttributeError
    ):

        return RxNormReference(
            status="UNAVAILABLE"
        )


# ==========================================
# COMPLETE PRESCRIPTION EXTRACTION SERVICE
# ==========================================

async def process_prescription(
    image_bytes: bytes,
    content_type: str
) -> PrescriptionExtractionResponse:

    result = await extract_prescription_image(
        image_bytes,
        content_type
    )

    medicines = []

    lookup_cache = {}

    # Only send locally matched medicine names
    # to the external RxNorm service.
    # Unknown OCR candidates require review first.

    for medicine in result.medicines:

        name = medicine.medicine_name.strip()

        key = name.casefold()

        if medicine.match_status != "LOCAL_DICTIONARY_MATCH":

            reference = RxNormReference(
                status="NOT_CHECKED"
            )

        elif key in lookup_cache:

            reference = lookup_cache[key]

        elif len(lookup_cache) >= MAX_RXNORM_LOOKUPS:

            reference = RxNormReference(
                status="NOT_CHECKED"
            )

        else:

            reference = await lookup_rxnorm_reference(
                name
            )

            lookup_cache[key] = reference

        medicines.append(
            PrescriptionMedicineResponse(
                **medicine.model_dump(),
                rxnorm=reference
            )
        )

    response_data = result.model_dump(
        exclude={"medicines", "message"}
    )

    if result.status == "NO_TEXT":

        message = (
            "No readable prescription text was found. "
            "Please upload a clearer image."
        )

    elif result.status == "NO_MEDICINE_ENTITIES":

        message = (
            "Text was extracted, but no medication "
            "entities were identified. Manual review "
            "is required."
        )

    else:

        message = (
            "Prescription information extracted. "
            "Review every field against the original "
            "prescription. RxNorm references do not "
            "establish clinical verification."
        )

    return PrescriptionExtractionResponse(
        **response_data,
        medicines=medicines,
        message=message
    )
