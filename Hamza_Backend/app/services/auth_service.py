
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.caregiver import Caregiver

from app.schemas.auth import UserRegister

from app.core.security import hash_password
from app.core.security import verify_password, create_access_token

def register_user(
    db: Session,
    data: UserRegister
):

    email = str(data.email).strip().lower()

    if data.role not in [
        UserRole.PATIENT,
        UserRole.CAREGIVER
    ]:
        raise PermissionError(
            "Registration for this role is not allowed"
        )

    existing_user = db.query(User).filter(
        User.email == email
    ).first()

    if existing_user:
        raise ValueError(
            "Email already registered"
        )

    try:

        user = User(
            full_name=data.full_name,
            email=email,
            password_hash=hash_password(data.password),
            role=data.role,
            is_active=True
        )

        db.add(user)

        db.flush()

        if user.role == UserRole.PATIENT:

            profile = Patient(
                user_id=user.id
            )

            db.add(profile)

        elif user.role == UserRole.CAREGIVER:

            profile = Caregiver(
                user_id=user.id
            )

            db.add(profile)

        db.commit()

        db.refresh(user)

        return user

    except IntegrityError as error:

        db.rollback()

        if getattr(error.orig, "sqlstate", None) == "23505":
            raise ValueError(
                "Account already exists"
            ) from None

        raise

    except Exception:

        db.rollback()

        raise

def login_user(
    db: Session,
    email: str,
    password: str
):

    email = email.strip().lower()

    user = db.query(User).filter(
        User.email == email
    ).first()

    if user is None:
        raise ValueError(
            "Invalid email or password"
        )

    if not verify_password(
        password,
        user.password_hash
    ):
        raise ValueError(
            "Invalid email or password"
        )

    if not user.is_active:
        raise ValueError(
            "Invalid email or password"
        )

    access_token = create_access_token(user.id)

    return {
        "access_token": access_token,
        "token_type": "bearer"
    }
