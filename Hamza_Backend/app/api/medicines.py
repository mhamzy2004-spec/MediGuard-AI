
from fastapi import UploadFile, File

from app.core.config import MAX_MEDICINE_IMAGE_SIZE

from app.schemas.recognition import RecognitionResponse

from app.services.recognition_service import (
    recognize_medicine
)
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

from app.models.user import User, UserRole

from app.core.dependencies import (
    get_current_user,
    require_roles
)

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


@router.get("/search")
async def medicine_search(
    name: str = Query(
        ..., min_length=2, max_length=150
    ),
    current_user: User = Depends(get_current_user)
):

    try:
        return await search_medicine(name)

    except httpx.HTTPError:
        raise HTTPException(
            status_code=502,
            detail="RxNorm service is unavailable"
        )


@router.get("/details/{rxcui}")
async def medicine_details(
    rxcui: str = Path(
        ..., pattern=r"^[0-9]{1,30}$"
    ),
    current_user: User = Depends(get_current_user)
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


@router.post(
    "/save",
    response_model=MedicineResponse
)
async def store_medicine(
    medicine: MedicineCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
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


@router.get(
    "/saved",
    response_model=list[MedicineResponse]
)
def saved_medicines(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return get_all_medicines(db)

@router.post(
    "/recognize",
    response_model=RecognitionResponse
)
async def medicine_recognition(
    file: UploadFile = File(...),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    try:

        if file.content_type not in {
            "image/jpeg",
            "image/png"
        }:

            raise HTTPException(
                status_code=415,
                detail="Only JPEG and PNG images are supported"
            )

        image_bytes = await file.read(
            MAX_MEDICINE_IMAGE_SIZE + 1
        )

        if not image_bytes:

            raise HTTPException(
                status_code=400,
                detail="Empty image"
            )

        if len(image_bytes) > MAX_MEDICINE_IMAGE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="Image exceeds 10 MB limit"
            )

        return await recognize_medicine(
            image_bytes,
            file.content_type
        )

    finally:
        await file.close()
