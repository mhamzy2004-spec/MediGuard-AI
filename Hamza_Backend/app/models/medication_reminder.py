
from sqlalchemy import (
    Column, Integer, String, DateTime,
    ForeignKey, UniqueConstraint,
    CheckConstraint
)
from sqlalchemy.sql import func
from app.db.database import Base


class MedicationReminder(Base):

    __tablename__ = "medication_reminders"

    id = Column(Integer, primary_key=True, index=True)

    schedule_id = Column(
        Integer,
        ForeignKey("medication_schedules.id"),
        nullable=False,
        index=True
    )

    scheduled_at = Column(
        DateTime(timezone=True),
        nullable=False,
        index=True
    )

    status = Column(
        String(30),
        default="pending",
        nullable=False
    )

    sent_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    responded_at = Column(
        DateTime(timezone=True),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    __table_args__ = (

        UniqueConstraint(
            "schedule_id",
            "scheduled_at",
            name="uq_schedule_reminder_time"
        ),

        CheckConstraint(
            "status IN ('pending', 'sent', 'taken', "
            "'missed', 'skipped', 'cancelled')",
            name="ck_reminder_valid_status"
        ),

    )
