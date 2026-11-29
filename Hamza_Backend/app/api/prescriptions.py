
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.models.user import User, UserRole

from app.schemas.prescription import (
    PrescriptionCreate,
    PrescriptionResponse
)

from app.services.prescription_service import (
    create_prescription,
    get_prescription,
    get_patient_prescriptions
)

from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.core.permissions import (
    check_patient_access,
    check_prescription_access
)


router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)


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
        db, current_user, data.patient_id
    )

    if data.doctor_id is not None:
        raise HTTPException(
            status_code=403,
            detail="Doctor assignment requires authorization"
        )

    try:
        return create_prescription(db, data)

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


@router.get(
    "/{prescription_id}",
    response_model=PrescriptionResponse
)
def prescription_details(
    prescription_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_prescription_access(
        db, current_user, prescription_id
    )

    return get_prescription(
        db, prescription_id
    )


@router.get(
    "/patient/{patient_id}",
    response_model=list[PrescriptionResponse]
)
def patient_prescriptions(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_patient_access(
        db, current_user, patient_id
    )

    return get_patient_prescriptions(
        db, patient_id
    )
