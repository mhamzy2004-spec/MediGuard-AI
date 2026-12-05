
"""add caregiver patient linking request status

Revision ID: 6e803981996d
Revises: 97d239ea8c73
Create Date: 2026-12-05 15:02:58.985084

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# Revision identifiers
revision: str = "6e803981996d"
down_revision: Union[str, Sequence[str], None] = "97d239ea8c73"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:

    # Add request status
    op.add_column(
        "caregiver_patients",
        sa.Column(
            "status",
            sa.String(length=20),
            server_default="pending",
            nullable=False
        )
    )

    # Add last modification timestamp
    op.add_column(
        "caregiver_patients",
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False
        )
    )

    # Add patient response timestamp
    op.add_column(
        "caregiver_patients",
        sa.Column(
            "responded_at",
            sa.DateTime(timezone=True),
            nullable=True
        )
    )

    # Set default approval value
    op.alter_column(
        "caregiver_patients",
        "is_approved",
        existing_type=sa.Boolean(),
        existing_nullable=False,
        server_default=sa.text("false")
    )

    # Preserve any previously approved links
    op.execute(
        """
        UPDATE caregiver_patients
        SET status = 'approved'
        WHERE is_approved = TRUE
        """
    )

    # Allow only valid request statuses
    op.create_check_constraint(
        "ck_caregiver_patient_status",
        "caregiver_patients",
        "status IN ('pending', 'approved', 'rejected', 'revoked')"
    )

    # Ensure approval and status remain consistent
    op.create_check_constraint(
        "ck_caregiver_patient_approval",
        "caregiver_patients",
        "(status = 'approved' AND is_approved = TRUE) OR "
        "(status != 'approved' AND is_approved = FALSE)"
    )


def downgrade() -> None:

    # Remove check constraints
    op.drop_constraint(
        "ck_caregiver_patient_approval",
        "caregiver_patients",
        type_="check"
    )

    op.drop_constraint(
        "ck_caregiver_patient_status",
        "caregiver_patients",
        type_="check"
    )

    # Remove the added server default
    op.alter_column(
        "caregiver_patients",
        "is_approved",
        existing_type=sa.Boolean(),
        existing_nullable=False,
        server_default=None
    )

    # Remove added columns
    op.drop_column("caregiver_patients", "responded_at")
    op.drop_column("caregiver_patients", "updated_at")
    op.drop_column("caregiver_patients", "status")
