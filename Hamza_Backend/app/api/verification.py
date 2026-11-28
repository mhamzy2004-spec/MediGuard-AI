
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.services.verification_service import (
    check_schedule_eligibility
)


router = APIRouter(
    prefix="/verification",
    tags=["Verification"]
)


@router.get("/eligibility/{prescription_item_id}")
def verify_schedule_eligibility(
    prescription_item_id: int,
    db: Session = Depends(get_db)
):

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
