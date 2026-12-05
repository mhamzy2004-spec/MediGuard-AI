
from sqlalchemy.orm import Session

from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.caregiver import Caregiver

from app.schemas.profile import (
    ProfileResponse,
    ProfileUpdate,
    ChangePasswordRequest
)

from app.core.security import (
    hash_password,
    verify_password
)


# Retrieve role-specific profile record
def get_role_profile(db: Session, user: User):

    if user.role == UserRole.PATIENT:

        profile = db.query(Patient).filter(
            Patient.user_id == user.id
        ).first()

    elif user.role == UserRole.CAREGIVER:

        profile = db.query(Caregiver).filter(
            Caregiver.user_id == user.id
        ).first()

    else:
        raise PermissionError(
            "Profile management is not available for this role"
        )

    if profile is None:
        raise LookupError("Profile not found")

    return profile


# Retrieve complete profile
def get_profile(
    db: Session,
    user: User
) -> ProfileResponse:

    profile = get_role_profile(db, user)

    response = {
        "id": user.id,
        "full_name": user.full_name,
        "email": user.email,
        "role": user.role,
        "is_active": user.is_active,
        "phone_number": profile.phone_number,
        "patient_id": None,
        "caregiver_id": None,
        "date_of_birth": None,
        "gender": None
    }

    if user.role == UserRole.PATIENT:

        response["patient_id"] = profile.id
        response["date_of_birth"] = profile.date_of_birth
        response["gender"] = profile.gender

    elif user.role == UserRole.CAREGIVER:

        response["caregiver_id"] = profile.id

    return ProfileResponse(**response)


# Update authenticated user's profile
def update_profile(
    db: Session,
    user: User,
    data: ProfileUpdate
) -> ProfileResponse:

    profile = get_role_profile(db, user)

    updates = data.model_dump(exclude_unset=True)

    # Caregivers cannot update patient-specific fields
    if user.role == UserRole.CAREGIVER:

        if "date_of_birth" in updates or "gender" in updates:
            raise PermissionError(
                "These fields are only available for patients"
            )

    try:

        # Update users table
        if "full_name" in updates:
            user.full_name = updates["full_name"]

        # Update role-specific profile
        if "phone_number" in updates:
            profile.phone_number = updates["phone_number"]

        if user.role == UserRole.PATIENT:

            if "date_of_birth" in updates:
                profile.date_of_birth = updates["date_of_birth"]

            if "gender" in updates:
                profile.gender = updates["gender"]

        db.flush()

        response = get_profile(db, user)

        db.commit()

        return response

    except Exception:

        db.rollback()

        raise


# Change authenticated user's password
def change_password(
    db: Session,
    user: User,
    data: ChangePasswordRequest
):

    # Verify current password
    if not verify_password(
        data.current_password,
        user.password_hash
    ):
        raise ValueError("Current password is incorrect")

    # Prevent reuse of current password
    if verify_password(
        data.new_password,
        user.password_hash
    ):
        raise ValueError(
            "New password must be different from current password"
        )

    try:

        user.password_hash = hash_password(
            data.new_password
        )

        db.commit()

        return {
            "message": "Password changed successfully"
        }

    except Exception:

        db.rollback()

        raise
