
from sqlalchemy.orm import Session

from app.models.medication_schedule import MedicationSchedule
from app.models.prescription_item import PrescriptionItem
from app.models.prescription import Prescription
from app.models.patient import Patient

from app.schemas.medication_schedule import (
    MedicationScheduleCreate
)

from app.services.verification_service import (
    check_schedule_eligibility
)


def create_schedule(
    db: Session,
    data: MedicationScheduleCreate
):

    item = db.get(
        PrescriptionItem,
        data.prescription_item_id
    )

    if item is None:
        raise ValueError("Prescription item not found")

    eligibility = check_schedule_eligibility(
        db,
        data.prescription_item_id
    )

    if not eligibility["eligible"]:
        raise PermissionError(
            "Prescription verification required"
        )

    existing_schedule = db.query(
        MedicationSchedule
    ).filter_by(
        prescription_item_id=data.prescription_item_id,
        scheduled_time=data.scheduled_time,
        timezone=data.timezone,
        start_date=data.start_date,
        end_date=data.end_date
    ).first()

    if existing_schedule:
        raise ValueError("Schedule already exists")

    try:

        schedule = MedicationSchedule(
            **data.model_dump(),
            is_active=False
        )

        db.add(schedule)
        db.commit()
        db.refresh(schedule)

        return schedule

    except Exception:

        db.rollback()
        raise


def get_schedule(
    db: Session,
    schedule_id: int
):

    return db.get(
        MedicationSchedule,
        schedule_id
    )


def get_item_schedules(
    db: Session,
    prescription_item_id: int
):

    item = db.get(
        PrescriptionItem,
        prescription_item_id
    )

    if item is None:
        raise ValueError("Prescription item not found")

    return db.query(
        MedicationSchedule
    ).filter(
        MedicationSchedule.prescription_item_id
        == prescription_item_id
    ).order_by(
        MedicationSchedule.scheduled_time
    ).all()


def get_patient_schedules(
    db: Session,
    patient_id: int
):

    patient = db.get(Patient, patient_id)

    if patient is None:
        raise ValueError("Patient not found")

    return db.query(
        MedicationSchedule
    ).join(
        PrescriptionItem,
        MedicationSchedule.prescription_item_id
        == PrescriptionItem.id
    ).join(
        Prescription,
        PrescriptionItem.prescription_id
        == Prescription.id
    ).filter(
        Prescription.patient_id == patient_id
    ).order_by(
        MedicationSchedule.scheduled_time
    ).all()
