
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.medication_schedule import MedicationSchedule
from app.models.medication_reminder import MedicationReminder
from app.models.prescription_item import PrescriptionItem
from app.models.prescription import Prescription
from app.models.patient import Patient

from app.schemas.medication_reminder import (
    MedicationReminderCreate
)

from app.services.verification_service import (
    check_schedule_eligibility
)


def create_reminder(
    db: Session,
    data: MedicationReminderCreate
):

    schedule = db.get(
        MedicationSchedule,
        data.schedule_id
    )

    if schedule is None:
        raise ValueError("Schedule not found")

    if not schedule.is_active:
        raise PermissionError("Schedule is inactive")

    eligibility = check_schedule_eligibility(
        db,
        schedule.prescription_item_id
    )

    if not eligibility["eligible"]:
        raise PermissionError(
            "Prescription verification required"
        )

    if data.scheduled_at <= datetime.now(timezone.utc):
        raise ValueError(
            "Reminder must be scheduled in the future"
        )

    local_datetime = data.scheduled_at.astimezone(
        ZoneInfo(schedule.timezone)
    )

    local_date = local_datetime.date()

    if local_date < schedule.start_date:
        raise ValueError("Reminder is before schedule start date")

    if (
        schedule.end_date is not None
        and local_date > schedule.end_date
    ):
        raise ValueError("Reminder is after schedule end date")

    if local_datetime.time() != schedule.scheduled_time:
        raise ValueError(
            "Reminder time does not match schedule"
        )

    existing = db.query(
        MedicationReminder
    ).filter_by(
        schedule_id=data.schedule_id,
        scheduled_at=data.scheduled_at
    ).first()

    if existing:
        raise ValueError("Reminder already exists")

    try:

        reminder = MedicationReminder(
            schedule_id=data.schedule_id,
            scheduled_at=data.scheduled_at,
            status="pending"
        )

        db.add(reminder)
        db.commit()
        db.refresh(reminder)

        return reminder

    except IntegrityError:
        db.rollback()
        raise

    except Exception:
        db.rollback()
        raise


def get_reminder(
    db: Session,
    reminder_id: int
):

    return db.get(
        MedicationReminder,
        reminder_id
    )


def get_schedule_reminders(
    db: Session,
    schedule_id: int
):

    schedule = db.get(
        MedicationSchedule,
        schedule_id
    )

    if schedule is None:
        raise ValueError("Schedule not found")

    return db.query(
        MedicationReminder
    ).filter(
        MedicationReminder.schedule_id == schedule_id
    ).order_by(
        MedicationReminder.scheduled_at
    ).all()


def get_patient_reminders(
    db: Session,
    patient_id: int
):

    patient = db.get(Patient, patient_id)

    if patient is None:
        raise ValueError("Patient not found")

    return db.query(
        MedicationReminder
    ).join(
        MedicationSchedule,
        MedicationReminder.schedule_id
        == MedicationSchedule.id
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
        MedicationReminder.scheduled_at
    ).all()
