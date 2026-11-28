
from sqlalchemy.orm import Session
from app.models.medicine import Medicine


def save_medicine(db: Session, details: dict):

    existing_medicine = db.query(Medicine).filter(
        Medicine.rxcui == details["rxcui"]
    ).first()

    if existing_medicine:
        return existing_medicine

    medicine = Medicine(
        rxcui=details["rxcui"],
        medicine_name=details["medicine_name"],
        generic_name=(
            details["medicine_name"]
            if details["term_type"] == "IN"
            else None
        ),
        source="RxNorm",
        is_active=True
    )

    try:
        db.add(medicine)
        db.commit()
        db.refresh(medicine)

        return medicine

    except Exception:
        db.rollback()
        raise


def get_all_medicines(db: Session):

    return db.query(Medicine).order_by(
        Medicine.id
    ).all()
