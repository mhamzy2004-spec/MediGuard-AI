
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint
)
from sqlalchemy.sql import func
from app.db.database import Base


class CaregiverPatient(Base):

    __tablename__ = "caregiver_patients"

    __table_args__ = (
        UniqueConstraint(
            "caregiver_id",
            "patient_id",
            name="uq_caregiver_patient"
        ),
    )

    id = Column(Integer, primary_key=True)

    caregiver_id = Column(
        Integer,
        ForeignKey("caregivers.id"),
        nullable=False
    )

    patient_id = Column(
        Integer,
        ForeignKey("patients.id"),
        nullable=False
    )

    relationship_type = Column(
        String(50),
        nullable=True
    )

    is_approved = Column(
        Boolean,
        default=False,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )
