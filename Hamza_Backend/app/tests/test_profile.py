
from datetime import date, timedelta
from unittest.mock import MagicMock

import pytest
from pydantic import ValidationError

from app.models.user import UserRole

from app.core.security import (
    hash_password,
    verify_password
)

from app.schemas.profile import (
    ProfileUpdate,
    ChangePasswordRequest
)

from app.services.profile_service import (
    get_profile,
    update_profile,
    change_password
)


# ==============================
# Fixtures
# ==============================

@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def patient_user():

    user = MagicMock()

    user.id = 3
    user.full_name = "Test Patient"
    user.email = "patient@example.com"
    user.role = UserRole.PATIENT
    user.is_active = True

    return user


@pytest.fixture
def caregiver_user():

    user = MagicMock()

    user.id = 4
    user.full_name = "Test Caregiver"
    user.email = "caregiver@example.com"
    user.role = UserRole.CAREGIVER
    user.is_active = True

    return user


@pytest.fixture
def patient_profile():

    profile = MagicMock()

    profile.id = 1
    profile.phone_number = "03001234567"
    profile.date_of_birth = date(2000, 5, 15)
    profile.gender = "female"

    return profile


@pytest.fixture
def caregiver_profile():

    profile = MagicMock()

    profile.id = 2
    profile.phone_number = "03123456789"

    return profile


# ==============================
# Profile retrieval tests
# ==============================

# Test 1: Retrieve patient profile
def test_get_patient_profile(
    db, patient_user, patient_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        patient_profile
    )

    result = get_profile(db, patient_user)

    assert result.id == 3
    assert result.patient_id == 1
    assert result.caregiver_id is None
    assert result.role == UserRole.PATIENT
    assert result.phone_number == "03001234567"
    assert result.gender == "female"


# Test 2: Retrieve caregiver profile
def test_get_caregiver_profile(
    db, caregiver_user, caregiver_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        caregiver_profile
    )

    result = get_profile(db, caregiver_user)

    assert result.id == 4
    assert result.caregiver_id == 2
    assert result.patient_id is None
    assert result.role == UserRole.CAREGIVER
    assert result.date_of_birth is None
    assert result.gender is None


# Test 3: Missing profile
def test_profile_not_found(db, patient_user):

    db.query.return_value.filter.return_value.first.return_value = None

    with pytest.raises(
        LookupError,
        match="Profile not found"
    ):
        get_profile(db, patient_user)


# Test 4: Unsupported role
def test_unsupported_profile_role(db):

    user = MagicMock()
    user.role = UserRole.ADMIN

    with pytest.raises(PermissionError):

        get_profile(db, user)


# ==============================
# Profile update tests
# ==============================

# Test 5: Successful patient update
def test_update_patient_profile(
    db, patient_user, patient_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        patient_profile
    )

    data = ProfileUpdate(
        full_name="Updated Patient",
        phone_number="03211234567",
        date_of_birth=date(2001, 6, 10),
        gender="male"
    )

    result = update_profile(
        db, patient_user, data
    )

    assert result.full_name == "Updated Patient"
    assert result.phone_number == "03211234567"
    assert result.date_of_birth == date(2001, 6, 10)
    assert result.gender == "male"

    db.commit.assert_called_once()


# Test 6: Successful caregiver update
def test_update_caregiver_profile(
    db, caregiver_user, caregiver_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        caregiver_profile
    )

    data = ProfileUpdate(
        full_name="Updated Caregiver",
        phone_number="03331234567"
    )

    result = update_profile(
        db, caregiver_user, data
    )

    assert result.full_name == "Updated Caregiver"
    assert result.phone_number == "03331234567"

    db.commit.assert_called_once()


# Test 7: Caregiver restricted fields
def test_caregiver_restricted_fields(
    db, caregiver_user, caregiver_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        caregiver_profile
    )

    data = ProfileUpdate(
        gender="male",
        date_of_birth=date(2000, 1, 1)
    )

    with pytest.raises(
        PermissionError,
        match="These fields are only available for patients"
    ):
        update_profile(db, caregiver_user, data)

    db.commit.assert_not_called()


# Test 8: Partial profile update
def test_partial_profile_update(
    db, patient_user, patient_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        patient_profile
    )

    data = ProfileUpdate(
        full_name="New Patient Name"
    )

    result = update_profile(
        db, patient_user, data
    )

    assert result.full_name == "New Patient Name"
    assert result.phone_number == "03001234567"
    assert result.gender == "female"

    db.commit.assert_called_once()


# ==============================
# Input validation tests
# ==============================

# Test 9: Invalid phone number
def test_invalid_phone_number():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            phone_number="abcdef"
        )


# Test 10: Future date of birth
def test_future_date_of_birth():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            date_of_birth=date.today() + timedelta(days=1)
        )


# Test 11: Invalid gender
def test_invalid_gender():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            gender="invalid"
        )


# Test 12: Empty name
def test_empty_name():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            full_name="   "
        )


# Test 13: Unauthorized role modification
def test_role_modification_rejected():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            role="admin"
        )


# Test 14: Unauthorized email modification
def test_email_modification_rejected():

    with pytest.raises(ValidationError):

        ProfileUpdate(
            email="new@example.com"
        )


# ==============================
# Password change tests
# ==============================

# Test 15: Successful password change
def test_change_password_success(
    db, patient_user
):

    patient_user.password_hash = hash_password(
        "OldPassword123!"
    )

    data = ChangePasswordRequest(
        current_password="OldPassword123!",
        new_password="NewPassword123!"
    )

    result = change_password(
        db, patient_user, data
    )

    assert result["message"] == (
        "Password changed successfully"
    )

    assert verify_password(
        "NewPassword123!",
        patient_user.password_hash
    )

    assert not verify_password(
        "OldPassword123!",
        patient_user.password_hash
    )

    db.commit.assert_called_once()


# Test 16: Incorrect current password
def test_incorrect_current_password(
    db, patient_user
):

    patient_user.password_hash = hash_password(
        "OldPassword123!"
    )

    data = ChangePasswordRequest(
        current_password="WrongPassword",
        new_password="NewPassword123!"
    )

    with pytest.raises(
        ValueError,
        match="Current password is incorrect"
    ):
        change_password(db, patient_user, data)

    db.commit.assert_not_called()


# Test 17: Reusing current password
def test_same_password_rejected(
    db, patient_user
):

    patient_user.password_hash = hash_password(
        "OldPassword123!"
    )

    data = ChangePasswordRequest(
        current_password="OldPassword123!",
        new_password="OldPassword123!"
    )

    with pytest.raises(
        ValueError,
        match="New password must be different"
    ):
        change_password(db, patient_user, data)

    db.commit.assert_not_called()


# Test 18: Password below minimum length
def test_weak_password_rejected():

    with pytest.raises(ValidationError):

        ChangePasswordRequest(
            current_password="OldPassword123!",
            new_password="123"
        )


# ==============================
# Database transaction test
# ==============================

# Test 19: Rollback on database failure
def test_profile_update_rollback(
    db, patient_user, patient_profile
):

    db.query.return_value.filter.return_value.first.return_value = (
        patient_profile
    )

    db.commit.side_effect = RuntimeError(
        "Database failure"
    )

    data = ProfileUpdate(
        full_name="Updated Patient"
    )

    with pytest.raises(RuntimeError):

        update_profile(db, patient_user, data)

    db.rollback.assert_called_once()
