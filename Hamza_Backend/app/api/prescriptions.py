
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db
from app.models.patient import Patient

from app.schemas.prescription import (
    PrescriptionCreate,
    PrescriptionResponse
)

from app.services.prescription_service import (
    create_prescription,
    get_prescription,
    get_patient_prescriptions
)


router = APIRouter(
    prefix="/prescriptions",
    tags=["Prescriptions"]
)


# 1. Create prescription
@router.post(
    "/create",
    response_model=PrescriptionResponse,
    status_code=201
)
def store_prescription(
    data: PrescriptionCreate,
    db: Session = Depends(get_db)
):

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


# 2. Retrieve prescription by ID
@router.get(
    "/{prescription_id}",
    response_model=PrescriptionResponse
)
def prescription_details(
    prescription_id: int,
    db: Session = Depends(get_db)
):

    result = get_prescription(db, prescription_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found"
        )

    return result


# 3. Retrieve all prescriptions of a patient
@router.get(
    "/patient/{patient_id}",
    response_model=list[PrescriptionResponse]
)
def patient_prescriptions(
    patient_id: int,
    db: Session = Depends(get_db)
):

    patient = db.get(Patient, patient_id)

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    return get_patient_prescriptions(db, patient_id)
