
from sqlalchemy import (
    Column,
    Integer,
    String,
    Text,
    Boolean,
    DateTime
)
from sqlalchemy.sql import func
from app.db.database import Base


class Medicine(Base):

    __tablename__ = "medicines"

    id = Column(Integer, primary_key=True)

    rxcui = Column(
        String(30),
        nullable=True,
        index=True
    )

    medicine_name = Column(
        String(255),
        nullable=False,
        index=True
    )

    generic_name = Column(
        String(255),
        nullable=True
    )

    brand_name = Column(
        String(255),
        nullable=True
    )

    active_ingredient = Column(
        Text,
        nullable=True
    )

    strength = Column(
        String(100),
        nullable=True
    )

    dosage_form = Column(
        String(100),
        nullable=True
    )

    manufacturer = Column(
        String(255),
        nullable=True
    )

    source = Column(
        String(100),
        nullable=False,
        default="local"
    )

    is_active = Column(
        Boolean,
        nullable=False,
        default=True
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
