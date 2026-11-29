
from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import get_db
from app.core.dependencies import get_current_user, require_roles
from app.models.user import User, UserRole

from app.schemas.auth import (
    UserRegister,
    UserLogin,
    UserResponse,
    TokenResponse
)

from app.services.auth_service import (
    register_user,
    login_user
)


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# 1. User registration
@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201
)
def register(
    data: UserRegister,
    db: Session = Depends(get_db)
):

    try:
        return register_user(db, data)

    except PermissionError as error:
        raise HTTPException(
            status_code=403,
            detail=str(error)
        )

    except ValueError as error:
        raise HTTPException(
            status_code=409,
            detail=str(error)
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )


# 2. User login
@router.post(
    "/login",
    response_model=TokenResponse
)
def login(
    data: UserLogin,
    db: Session = Depends(get_db)
):

    try:
        return login_user(
            db,
            str(data.email),
            data.password
        )

    except ValueError:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password",
            headers={"WWW-Authenticate": "Bearer"}
        )

    except SQLAlchemyError:
        raise HTTPException(
            status_code=500,
            detail="Database operation failed"
        )

# 3. Get current logged-in user
@router.get(
    "/me",
    response_model=UserResponse
)
def current_user_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user

# 4. Admin access verification
@router.get("/admin-check")
def admin_access_check(
    current_user: User = Depends(
        require_roles(UserRole.ADMIN)
    )
):

    return {
        "message": "Admin access granted",
        "user_id": current_user.id
    }
