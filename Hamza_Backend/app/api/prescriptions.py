
from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.models.user import (
    User,
    UserRole
)

from app.schemas.prescription import (
    PrescriptionCreate,
    PrescriptionResponse
)

from app.schemas.prescription_extraction import (
    PrescriptionExtractionResponse
)

from app.services.prescription_service import (
    create_prescription,
    get_prescription,
    get_patient_prescriptions
)

from app.services.prescription_extraction_service import (
    process_prescription
)

from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.core.permissions import (
    check_patient_access,
    check_prescription_access
)

from app.core.config import (
    MAX_MEDICINE_IMAGE_SIZE
)


router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)


# ==========================================
# EXTRACT PRESCRIPTION USING OCR + NER
# ==========================================

@router.post(
    "/extract",
    response_model=PrescriptionExtractionResponse
)
async def extract_prescription(
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    try:

        content_type = file.content_type

        if content_type not in {
            "image/jpeg",
            "image/png"
        }:

            raise HTTPException(
                status_code=415,
                detail="Only JPEG and PNG images are supported"
            )

        content = await file.read(
            MAX_MEDICINE_IMAGE_SIZE + 1
        )

        if not content:

            raise HTTPException(
                status_code=400,
                detail="Prescription image is empty"
            )

        if len(content) > MAX_MEDICINE_IMAGE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="Image exceeds 10 MB limit"
            )

        return await process_prescription(
            image_bytes=content,
            content_type=content_type
        )

    finally:

        await file.close()


# ==========================================
# CREATE PRESCRIPTION
# ==========================================

@router.post(
    "/create",
    response_model=PrescriptionResponse,
    status_code=201
)
def store_prescription(
    data: PrescriptionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    check_patient_access(
        db,
        current_user,
        data.patient_id
    )

    if data.doctor_id is not None:

        raise HTTPException(
            status_code=403,
            detail="Doctor assignment requires authorization"
        )

    try:

        return create_prescription(
            db,
            data
        )

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except SQLAlchemyError:

        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


# ==========================================
# PATIENT PRESCRIPTION HISTORY
# ==========================================

@router.get(
    "/patient/{patient_id}",
    response_model=list[PrescriptionResponse]
)
def patient_prescriptions(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    )
):

    check_patient_access(
        db,
        current_user,
        patient_id
    )

    return get_patient_prescriptions(
        db,
        patient_id
    )


# ==========================================
# PRESCRIPTION DETAILS
# ==========================================

@router.get(
    "/{prescription_id}",
    response_model=PrescriptionResponse
)
def prescription_details(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        get_current_user
    )
):

    check_prescription_access(
        db,
        current_user,
        prescription_id
    )

    return get_prescription(
        db,
        prescription_id
    )
