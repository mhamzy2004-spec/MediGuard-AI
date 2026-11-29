
from datetime import datetime, timedelta, timezone

import jwt
import pytest

from unittest.mock import MagicMock
from fastapi import HTTPException

from app.core.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from app.core.config import (
    JWT_SECRET_KEY,
    JWT_ALGORITHM
)

from app.core.dependencies import require_roles

from app.core.permissions import check_patient_access

from app.models.user import UserRole


def test_password_hashing():

    password = "DemoTestingPassword123!"

    hashed = hash_password(password)

    assert hashed != password

    assert verify_password(password, hashed)


def test_wrong_password():

    hashed = hash_password("DemoPassword123!")

    assert not verify_password(
        "WrongPassword",
        hashed
    )


def test_valid_token():

    token = create_access_token(2)

    assert decode_access_token(token) == 2


def test_invalid_token():

    with pytest.raises(ValueError):

        decode_access_token("invalid-token")


def test_expired_token():

    now = datetime.now(timezone.utc)

    token = jwt.encode(
        {
            "sub": "2",
            "iat": now - timedelta(minutes=10),
            "exp": now - timedelta(minutes=1),
            "type": "access"
        },
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    with pytest.raises(ValueError):

        decode_access_token(token)


def test_patient_role_rejected_for_admin():

    user = MagicMock()

    user.role = UserRole.PATIENT

    checker = require_roles(UserRole.ADMIN)

    with pytest.raises(HTTPException) as error:

        checker(user)

    assert error.value.status_code == 403


def test_admin_role_allowed():

    user = MagicMock()

    user.role = UserRole.ADMIN

    checker = require_roles(UserRole.ADMIN)

    assert checker(user) == user


def test_own_patient_access():

    db = MagicMock()

    user = MagicMock()

    user.id = 2
    user.role = UserRole.PATIENT

    patient = MagicMock()

    patient.user_id = 2

    db.get.return_value = patient

    result = check_patient_access(
        db, user, 2
    )

    assert result == patient


def test_other_patient_access_denied():

    db = MagicMock()

    user = MagicMock()

    user.id = 2
    user.role = UserRole.PATIENT

    patient = MagicMock()

    patient.user_id = 1

    db.get.return_value = patient

    with pytest.raises(HTTPException) as error:

        check_patient_access(
            db, user, 1
        )

    assert error.value.status_code == 403
