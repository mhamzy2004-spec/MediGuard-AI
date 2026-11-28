
import httpx

from fastapi import (
    APIRouter,
    HTTPException,
    Query,
    Path,
    Depends
)

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db

from app.integrations.rxnorm import (
    search_medicine,
    get_medicine_details
)

from app.schemas.medicine import (
    MedicineCreate,
    MedicineResponse
)

from app.services.medicine_service import (
    save_medicine,
    get_all_medicines
)


router = APIRouter(
    prefix="/medicines",
    tags=["Medicines"]
)


# 1. Search medicine by name
@router.get("/search")
async def medicine_search(
    name: str = Query(..., min_length=2, max_length=150)
):

    try:
        return await search_medicine(name)

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="RxNorm service is unavailable"
        )


# 2. Retrieve medicine details
@router.get("/details/{rxcui}")
async def medicine_details(
    rxcui: str = Path(..., pattern=r"^[0-9]{1,30}$")
):

    try:
        result = await get_medicine_details(rxcui)

        if not result:
            raise HTTPException(
                status_code=404,
                detail="Medicine not found"
            )

        return result

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="RxNorm service is unavailable"
        )


# 3. Save medicine in PostgreSQL
@router.post("/save", response_model=MedicineResponse)
async def store_medicine(
    medicine: MedicineCreate,
    db: Session = Depends(get_db)
):

    try:
        details = await get_medicine_details(
            medicine.rxcui
        )

        if not details:
            raise HTTPException(
                status_code=404,
                detail="Medicine not found"
            )

        if details.get("suppression_status") != "N":
            raise HTTPException(
                status_code=400,
                detail="Suppressed or unknown RxNorm concept"
            )

        return save_medicine(db, details)

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="RxNorm service is unavailable"
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


# 4. Retrieve all saved medicines
@router.get("/saved", response_model=list[MedicineResponse])
def saved_medicines(
    db: Session = Depends(get_db)
):

    return get_all_medicines(db)
