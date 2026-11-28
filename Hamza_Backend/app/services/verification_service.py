
from sqlalchemy.orm import Session

from app.models.prescription import Prescription
from app.models.prescription_item import PrescriptionItem
from app.models.medicine import Medicine


def check_schedule_eligibility(
    db: Session,
    prescription_item_id: int
):

    item = db.get(
        PrescriptionItem,
        prescription_item_id
    )

    if item is None:
        raise ValueError("Prescription item not found")

    prescription = db.get(
        Prescription,
        item.prescription_id
    )

    if prescription is None:
        raise ValueError("Prescription not found")

    reasons = []

    if prescription.status != "verified":
        reasons.append("Prescription is not verified")

    if item.verification_status != "verified":
        reasons.append("Prescription item is not verified")

    if item.medicine_id is None:
        reasons.append("Medicine has not been matched")

    else:
        medicine = db.get(Medicine, item.medicine_id)

        if medicine is None or not medicine.is_active:
            reasons.append("Medicine record is unavailable")

    return {
        "prescription_id": prescription.id,
        "prescription_item_id": item.id,
        "eligible": len(reasons) == 0,
        "reasons": reasons
    }
