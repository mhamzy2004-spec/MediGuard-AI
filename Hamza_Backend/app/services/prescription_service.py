
from sqlalchemy.orm import Session

from app.models.prescription import Prescription
from app.models.prescription_item import PrescriptionItem
from app.models.patient import Patient
from app.models.doctor import Doctor
from app.models.medicine import Medicine

from app.schemas.prescription import PrescriptionCreate


def create_prescription(
    db: Session,
    data: PrescriptionCreate
):

    patient = db.get(Patient, data.patient_id)

    if patient is None:
        raise ValueError("Patient not found")

    if data.doctor_id is not None:

        doctor = db.get(Doctor, data.doctor_id)

        if doctor is None:
            raise ValueError("Doctor not found")

    for item in data.items:

        if item.medicine_id is not None:

            medicine = db.get(Medicine, item.medicine_id)

            if medicine is None:
                raise ValueError("Medicine not found")

    try:

        prescription = Prescription(
            patient_id=data.patient_id,
            doctor_id=data.doctor_id,
            prescription_date=data.prescription_date,
            image_url=data.image_url,
            extracted_text=data.extracted_text,
            status="pending_review"
        )

        db.add(prescription)
        db.flush()

        for item in data.items:

            prescription_item = PrescriptionItem(
                prescription_id=prescription.id,
                **item.model_dump(),
                verification_status="pending_review"
            )

            db.add(prescription_item)

        db.commit()
        db.refresh(prescription)

        return get_prescription(db, prescription.id)

    except Exception:

        db.rollback()
        raise


def get_prescription(db: Session, prescription_id: int):

    prescription = db.get(Prescription, prescription_id)

    if prescription is None:
        return None

    items = db.query(PrescriptionItem).filter(
        PrescriptionItem.prescription_id == prescription_id
    ).order_by(PrescriptionItem.id).all()

    return {
        "id": prescription.id,
        "patient_id": prescription.patient_id,
        "doctor_id": prescription.doctor_id,
        "prescription_date": prescription.prescription_date,
        "image_url": prescription.image_url,
        "extracted_text": prescription.extracted_text,
        "status": prescription.status,
        "created_at": prescription.created_at,
        "items": items
    }


def get_patient_prescriptions(db: Session, patient_id: int):

    prescriptions = db.query(Prescription).filter(
        Prescription.patient_id == patient_id
    ).order_by(Prescription.id.desc()).all()

    return [
        get_prescription(db, prescription.id)
        for prescription in prescriptions
    ]
