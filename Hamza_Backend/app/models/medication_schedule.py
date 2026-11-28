
from sqlalchemy import (
    Column, Integer, String, Boolean,
    Date, DateTime, Time, ForeignKey,
    CheckConstraint
)
from sqlalchemy.sql import func
from app.db.database import Base


class MedicationSchedule(Base):

    __tablename__ = "medication_schedules"

    id = Column(Integer, primary_key=True, index=True)

    prescription_item_id = Column(
        Integer,
        ForeignKey("prescription_items.id"),
        nullable=False,
        index=True
    )

    scheduled_time = Column(Time, nullable=False)

    timezone = Column(String(100), nullable=False)

    start_date = Column(Date, nullable=False)

    end_date = Column(Date, nullable=True)

    instructions = Column(String(500), nullable=True)

    is_active = Column(
        Boolean,
        default=False,
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now()
    )

    __table_args__ = (
        CheckConstraint(
            "end_date IS NULL OR end_date >= start_date",
            name="ck_schedule_valid_dates"
        ),
    )
