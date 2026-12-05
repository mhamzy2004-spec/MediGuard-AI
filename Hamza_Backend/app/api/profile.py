
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db
from app.models.user import User, UserRole
from app.core.dependencies import require_roles

from app.schemas.profile import (
    ProfileResponse,
    ProfileUpdate,
    ChangePasswordRequest,
    ProfileMessage
)

from app.services.profile_service import (
    get_profile,
    update_profile,
    change_password
)


router = APIRouter(
    prefix="/profile",
    tags=["Profile"]
)


# Retrieve authenticated user's profile
@router.get(
    "/me",
    response_model=ProfileResponse
)
def read_my_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.PATIENT,
            UserRole.CAREGIVER
        )
    )
):

    try:

        return get_profile(db, current_user)

    except PermissionError as error:

        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to retrieve profile"
        )


# Update authenticated user's profile
@router.patch(
    "/me",
    response_model=ProfileResponse
)
def edit_my_profile(
    data: ProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.PATIENT,
            UserRole.CAREGIVER
        )
    )
):

    try:

        return update_profile(
            db,
            current_user,
            data
        )

    except PermissionError as error:

        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except LookupError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to update profile"
        )


# Change authenticated user's password
@router.post(
    "/change-password",
    response_model=ProfileMessage
)
def change_my_password(
    data: ChangePasswordRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.PATIENT,
            UserRole.CAREGIVER
        )
    )
):

    try:

        return change_password(
            db,
            current_user,
            data
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except SQLAlchemyError:

        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to change password"
        )
