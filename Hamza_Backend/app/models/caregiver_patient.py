
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime,
    UniqueConstraint,
    CheckConstraint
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
        CheckConstraint(
            "status IN ('pending', 'approved', 'rejected', 'revoked')",
            name="ck_caregiver_patient_status"
        ),
        CheckConstraint(
            "(status = 'approved' AND is_approved = TRUE) OR "
            "(status != 'approved' AND is_approved = FALSE)",
            name="ck_caregiver_patient_approval"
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
        server_default="false",
        nullable=False
    )

    status = Column(
        String(20),
        default="pending",
        server_default="pending",
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False
    )

    responded_at = Column(
        DateTime(timezone=True),
        nullable=True
    )
