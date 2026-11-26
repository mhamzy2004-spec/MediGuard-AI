
import httpx

from fastapi import APIRouter, HTTPException, Query
from app.integrations.rxnorm import search_medicine

router = APIRouter(
    prefix="/medicines",
    tags=["Medicines"]
)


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
