
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from app.db.database import get_db

from app.schemas.medication_reminder import (
    MedicationReminderCreate,
    MedicationReminderResponse
)

from app.services.reminder_service import (
    create_reminder,
    get_reminder,
    get_schedule_reminders,
    get_patient_reminders
)


router = APIRouter(
    prefix="/reminders",
    tags=["Medication Reminders"]
)


# 1. Create reminder
@router.post(
    "/create",
    response_model=MedicationReminderResponse,
    status_code=201
)
def store_reminder(
    data: MedicationReminderCreate,
    db: Session = Depends(get_db)
):

    try:
        return create_reminder(db, data)

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except ValueError as error:

        message = str(error)

        if message == "Schedule not found":
            status_code = 404

        elif message == "Reminder already exists":
            status_code = 409

        else:
            status_code = 400

        raise HTTPException(
            status_code=status_code,
            detail=message
        )

    except IntegrityError as error:
        if getattr(error.orig, "sqlstate", None) == "23505":
            raise HTTPException(
                status_code=409,
                detail="Duplicate reminder"
            )

        raise HTTPException(
            status_code=500,
            detail="Database integrity error"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


# 2. Retrieve reminder by ID
@router.get(
    "/{reminder_id}",
    response_model=MedicationReminderResponse
)
def reminder_details(
    reminder_id: int,
    db: Session = Depends(get_db)
):

    reminder = get_reminder(db, reminder_id)

    if reminder is None:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found"
        )

    return reminder


# 3. Retrieve schedule reminders
@router.get(
    "/schedule/{schedule_id}",
    response_model=list[MedicationReminderResponse]
)
def schedule_reminders(
    schedule_id: int,
    db: Session = Depends(get_db)
):

    try:
        return get_schedule_reminders(
            db,
            schedule_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# 4. Retrieve patient reminders
@router.get(
    "/patient/{patient_id}",
    response_model=list[MedicationReminderResponse]
)
def patient_reminders(
    patient_id: int,
    db: Session = Depends(get_db)
):

    try:
        return get_patient_reminders(
            db,
            patient_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
