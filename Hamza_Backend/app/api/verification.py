
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db

from app.models.user import User

from app.core.dependencies import get_current_user

from app.core.permissions import (
    check_prescription_item_access
)

from app.services.verification_service import (
    check_schedule_eligibility
)


router = APIRouter(
    prefix="/verification",
    tags=["Verification"]
)


@router.get("/eligibility/{prescription_item_id}")
def schedule_eligibility(
    prescription_item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    check_prescription_item_access(
        db,
        current_user,
        prescription_item_id
    )

    try:
        return check_schedule_eligibility(
            db,
            prescription_item_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )
