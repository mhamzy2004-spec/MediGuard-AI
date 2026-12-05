from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.models.user import User, UserRole

from app.core.dependencies import (
    get_current_user,
    require_roles
)

from app.core.permissions import (
    check_patient_access,
    check_prescription_item_access,
    check_schedule_access
)

from app.schemas.medication_schedule import (
    MedicationScheduleCreate,
    MedicationScheduleResponse
)

from app.services.schedule_service import (
    create_schedule,
    get_schedule,
    get_item_schedules,
    get_patient_schedules
)


router = APIRouter(
    prefix="/schedules",
    tags=["Medication Schedules"]
)


# 1. Create medication schedule
@router.post(
    "/create",
    response_model=MedicationScheduleResponse,
    status_code=201
)
def store_schedule(
    data: MedicationScheduleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    check_prescription_item_access(
        db,
        current_user,
        data.prescription_item_id
    )

    try:
        return create_schedule(db, data)

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except ValueError as error:

        status_code = (
            409 if str(error) == "Schedule already exists"
            else 404
        )

        raise HTTPException(
            status_code=status_code,
            detail=str(error)
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


# 2. Retrieve schedule by ID
@router.get(
    "/{schedule_id}",
    response_model=MedicationScheduleResponse
)
def schedule_details(
    schedule_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_schedule_access(
        db,
        current_user,
        schedule_id
    )

    schedule = get_schedule(db, schedule_id)

    if schedule is None:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    return schedule


# 3. Retrieve prescription item schedules
@router.get(
    "/item/{prescription_item_id}",
    response_model=list[MedicationScheduleResponse]
)
def item_schedules(
    prescription_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_prescription_item_access(
        db,
        current_user,
        prescription_item_id
    )

    try:
        return get_item_schedules(
            db,
            prescription_item_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# 4. Retrieve patient schedules
@router.get(
    "/patient/{patient_id}",
    response_model=list[MedicationScheduleResponse]
)
def patient_schedules(
    patient_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_patient_access(
        db,
        current_user,
        patient_id
    )

    try:
        return get_patient_schedules(
            db,
            patient_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )