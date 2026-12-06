from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    ForeignKey,
    Float,
    DateTime
)

from sqlalchemy.sql import func
from app.db.database import Base


class PrescriptionItem(Base):

    __tablename__ = "prescription_items"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    prescription_id = Column(
        Integer,
        ForeignKey("prescriptions.id"),
        nullable=False
    )

    medicine_id = Column(
        Integer,
        ForeignKey("medicines.id"),
        nullable=True
    )

    extracted_medicine_name = Column(
        String(255),
        nullable=False
    )

    strength = Column(String(100), nullable=True)

    dosage = Column(String(100), nullable=True)

    frequency = Column(String(100), nullable=True)

    duration = Column(String(100), nullable=True)

    instructions = Column(Text, nullable=True)

    ocr_confidence = Column(Float, nullable=True)

    verification_status = Column(
        String(30),
        default="pending_review",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )