
from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.caregiver import Caregiver
from app.models.caregiver_patient import CaregiverPatient
from app.models.prescription import Prescription
from app.models.prescription_item import PrescriptionItem
from app.models.medication_schedule import MedicationSchedule
from app.models.medication_reminder import MedicationReminder

def check_patient_access(
    db: Session,
    current_user: User,
    patient_id: int
):

    patient = db.get(Patient, patient_id)

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient not found"
        )

    # Patient can access their own records
    if current_user.role == UserRole.PATIENT:

        if patient.user_id == current_user.id:
            return patient

    # Caregiver can access approved linked patients
    elif current_user.role == UserRole.CAREGIVER:

        caregiver = db.query(Caregiver).filter(
            Caregiver.user_id == current_user.id
        ).first()

        if caregiver:

            approved_link = db.query(
                CaregiverPatient
            ).filter(
                CaregiverPatient.caregiver_id == caregiver.id,
                CaregiverPatient.patient_id == patient_id,
                CaregiverPatient.is_approved.is_(True)
            ).first()

            if approved_link:
                return patient

    raise HTTPException(
        status_code=403,
        detail="Access to this patient is not allowed"
    )

def check_prescription_access(
    db: Session,
    current_user: User,
    prescription_id: int
):

    prescription = db.get(
        Prescription,
        prescription_id
    )

    if prescription is None:
        raise HTTPException(
            status_code=404,
            detail="Prescription not found"
        )

    check_patient_access(
        db,
        current_user,
        prescription.patient_id
    )

    return prescription


def check_prescription_item_access(
    db: Session,
    current_user: User,
    prescription_item_id: int
):

    item = db.get(
        PrescriptionItem,
        prescription_item_id
    )

    if item is None:
        raise HTTPException(
            status_code=404,
            detail="Prescription item not found"
        )

    check_prescription_access(
        db,
        current_user,
        item.prescription_id
    )

    return item

def check_schedule_access(
    db: Session,
    current_user: User,
    schedule_id: int
):

    schedule = db.get(
        MedicationSchedule,
        schedule_id
    )

    if schedule is None:
        raise HTTPException(
            status_code=404,
            detail="Schedule not found"
        )

    check_prescription_item_access(
        db,
        current_user,
        schedule.prescription_item_id
    )

    return schedule


def check_reminder_access(
    db: Session,
    current_user: User,
    reminder_id: int
):

    reminder = db.get(
        MedicationReminder,
        reminder_id
    )

    if reminder is None:
        raise HTTPException(
            status_code=404,
            detail="Reminder not found"
        )

    check_schedule_access(
        db,
        current_user,
        reminder.schedule_id
    )

    return reminder
