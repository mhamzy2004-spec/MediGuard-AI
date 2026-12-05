from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest
from fastapi import HTTPException
from pydantic import ValidationError
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.caregiver import Caregiver
from app.models.caregiver_patient import CaregiverPatient

from app.schemas.caregiver_link import (
    CaregiverLinkRequest,
    LinkStatus
)

from app.services.caregiver_link_service import (
    send_link_request,
    get_sent_requests,
    get_received_requests,
    approve_link_request,
    reject_link_request,
    get_linked_patients,
    get_linked_caregivers,
    revoke_link,
    get_dashboard_summary,
    build_link_response
)

from app.core.permissions import check_patient_access


# ==========================================
# Fixtures
# ==========================================

@pytest.fixture
def caregiver_user():
    return SimpleNamespace(
        id=10,
        full_name="Test Caregiver",
        email="caregiver@example.com",
        role=UserRole.CAREGIVER,
        is_active=True
    )


@pytest.fixture
def patient_user():
    return SimpleNamespace(
        id=20,
        full_name="Test Patient",
        email="patient@example.com",
        role=UserRole.PATIENT,
        is_active=True
    )


@pytest.fixture
def caregiver_profile():
    return SimpleNamespace(
        id=1,
        user_id=10
    )


@pytest.fixture
def patient_profile():
    return SimpleNamespace(
        id=6,
        user_id=20
    )


@pytest.fixture
def link():
    now = datetime.now(timezone.utc)

    return CaregiverPatient(
        id=1,
        caregiver_id=1,
        patient_id=6,
        relationship_type="Sibling",
        status="pending",
        is_approved=False,
        created_at=now,
        updated_at=now,
        responded_at=None
    )


@pytest.fixture
def request_data():
    return CaregiverLinkRequest(
        patient_email="patient@example.com",
        relationship_type="Sibling"
    )


@pytest.fixture
def db(
    caregiver_user,
    patient_user,
    caregiver_profile,
    patient_profile,
    link
):
    database = MagicMock()

    queries = {
        User: MagicMock(),
        Patient: MagicMock(),
        Caregiver: MagicMock(),
        CaregiverPatient: MagicMock()
    }

    for query in queries.values():
        query.filter.return_value = query
        query.join.return_value = query
        query.order_by.return_value = query
        query.with_for_update.return_value = query

    queries[User].first.return_value = patient_user
    queries[Patient].first.return_value = patient_profile
    queries[Caregiver].first.return_value = caregiver_profile

    queries[CaregiverPatient].first.return_value = link
    queries[CaregiverPatient].all.return_value = [link]
    queries[CaregiverPatient].count.return_value = 1

    database.query.side_effect = (
        lambda model: queries[model]
    )

    records = {
        (Caregiver, 1): caregiver_profile,
        (Patient, 6): patient_profile,
        (User, 10): caregiver_user,
        (User, 20): patient_user
    }

    database.get.side_effect = (
        lambda model, record_id:
        records.get((model, record_id))
    )

    def refresh_record(record):
        now = datetime.now(timezone.utc)

        if record.id is None:
            record.id = 1

        if record.created_at is None:
            record.created_at = now

        record.updated_at = now

    database.refresh.side_effect = refresh_record

    return database


# ==========================================
# Linking request tests
# ==========================================

# Test 1: Send valid request

def test_send_link_request(
    db, caregiver_user, request_data
):
    db.query(CaregiverPatient).first.return_value = None

    result = send_link_request(
        db, caregiver_user, request_data
    )

    assert result.status == LinkStatus.PENDING
    assert result.is_approved is False
    assert result.patient_id == 6
    assert result.caregiver_id == 1
    assert result.patient_name is None

    db.add.assert_called_once()
    db.commit.assert_called_once()


# Test 2-5: Duplicate and inactive requests

@pytest.mark.parametrize(
    "status",
    ["pending", "approved", "rejected", "revoked"]
)
def test_existing_request_rejected(
    db, caregiver_user, request_data, link, status
):
    link.status = status
    link.is_approved = status == "approved"

    with pytest.raises(HTTPException) as error:
        send_link_request(
            db, caregiver_user, request_data
        )

    assert error.value.status_code == 409
    db.commit.assert_not_called()


# Test 6: Patient does not exist

def test_patient_not_found(
    db, caregiver_user, request_data
):
    db.query(User).first.return_value = None

    with pytest.raises(HTTPException) as error:
        send_link_request(
            db, caregiver_user, request_data
        )

    assert error.value.status_code == 404
    db.commit.assert_not_called()


# Test 7: Patient cannot send linking request

def test_patient_cannot_send_request(
    db, patient_user, request_data
):
    with pytest.raises(HTTPException) as error:
        send_link_request(
            db, patient_user, request_data
        )

    assert error.value.status_code == 403
    db.commit.assert_not_called()


# ==========================================
# Request retrieval tests
# ==========================================

# Test 8: Caregiver retrieves sent requests

def test_get_sent_requests(db, caregiver_user):
    result = get_sent_requests(
        db, caregiver_user
    )

    assert len(result) == 1
    assert result[0].status == LinkStatus.PENDING
    assert result[0].patient_name is None


# Test 9: Patient retrieves received requests

def test_get_received_requests(db, patient_user):
    result = get_received_requests(
        db, patient_user
    )

    assert len(result) == 1
    assert result[0].patient_id == 6
    assert result[0].caregiver_name == "Test Caregiver"


# ==========================================
# Approval and rejection tests
# ==========================================

# Test 10: Approve pending request

def test_approve_request(db, patient_user):
    result = approve_link_request(
        db, patient_user, 1
    )

    assert result.status == LinkStatus.APPROVED
    assert result.is_approved is True
    assert result.responded_at is not None

    db.commit.assert_called_once()


# Test 11: Reject pending request

def test_reject_request(db, patient_user):
    result = reject_link_request(
        db, patient_user, 1
    )

    assert result.status == LinkStatus.REJECTED
    assert result.is_approved is False
    assert result.responded_at is not None

    db.commit.assert_called_once()


# Test 12: Caregiver cannot approve request

def test_caregiver_cannot_approve(
    db, caregiver_user
):
    with pytest.raises(HTTPException) as error:
        approve_link_request(
            db, caregiver_user, 1
        )

    assert error.value.status_code == 403
    db.commit.assert_not_called()


# Test 13: Request not found in patient scope

def test_approve_unavailable_request(
    db, patient_user
):
    db.query(CaregiverPatient).first.return_value = None

    with pytest.raises(HTTPException) as error:
        approve_link_request(
            db, patient_user, 99
        )

    assert error.value.status_code == 404
    db.commit.assert_not_called()


# Test 14: Already approved request

def test_approve_already_approved(
    db, patient_user, link
):
    link.status = "approved"
    link.is_approved = True

    with pytest.raises(HTTPException) as error:
        approve_link_request(
            db, patient_user, 1
        )

    assert error.value.status_code == 409
    db.commit.assert_not_called()


# Test 15: Inactive Caregiver cannot be approved

def test_inactive_caregiver_approval(
    db, patient_user, caregiver_user
):
    caregiver_user.is_active = False

    with pytest.raises(HTTPException) as error:
        approve_link_request(
            db, patient_user, 1
        )

    assert error.value.status_code == 409
    db.commit.assert_not_called()


# ==========================================
# Linked users and dashboard tests
# ==========================================

# Test 16: Retrieve linked Patients

def test_get_linked_patients(
    db, caregiver_user, link
):
    link.status = "approved"
    link.is_approved = True

    result = get_linked_patients(
        db, caregiver_user
    )

    assert len(result) == 1
    assert result[0].patient_id == 6
    assert result[0].patient_name == "Test Patient"


# Test 17: Retrieve linked Caregivers

def test_get_linked_caregivers(
    db, patient_user, link
):
    link.status = "approved"
    link.is_approved = True

    result = get_linked_caregivers(
        db, patient_user
    )

    assert len(result) == 1
    assert result[0].caregiver_id == 1
    assert result[0].is_approved is True


# Test 18: Dashboard statistics

def test_dashboard_summary(db, caregiver_user):
    db.query(
        CaregiverPatient
    ).count.side_effect = [2, 1]

    result = get_dashboard_summary(
        db, caregiver_user
    )

    assert result.linked_patients == 2
    assert result.pending_requests == 1


# ==========================================
# Revocation tests
# ==========================================

# Test 19: Patient revokes approved link

def test_patient_revokes_link(
    db, patient_user, link
):
    link.status = "approved"
    link.is_approved = True

    result = revoke_link(
        db, patient_user, 1
    )

    assert result.status == LinkStatus.REVOKED
    assert result.is_approved is False

    db.commit.assert_called_once()


# Test 20: Caregiver cancels pending request

def test_caregiver_cancels_request(
    db, caregiver_user
):
    result = revoke_link(
        db, caregiver_user, 1
    )

    assert result.status == LinkStatus.REVOKED
    assert result.is_approved is False

    db.commit.assert_called_once()


# Test 21: Cannot revoke twice

def test_revoke_already_revoked(
    db, patient_user, link
):
    link.status = "revoked"
    link.is_approved = False

    with pytest.raises(HTTPException) as error:
        revoke_link(
            db, patient_user, 1
        )

    assert error.value.status_code == 409
    db.commit.assert_not_called()


# Test 22: Link unavailable in user scope

def test_revoke_unavailable_link(
    db, patient_user
):
    db.query(CaregiverPatient).first.return_value = None

    with pytest.raises(HTTPException) as error:
        revoke_link(
            db, patient_user, 99
        )

    assert error.value.status_code == 404
    db.commit.assert_not_called()


# ==========================================
# Medical access permission tests
# ==========================================

# Test 23: Approved Caregiver access

def test_approved_caregiver_access(
    db, caregiver_user, patient_profile, link
):
    link.status = "approved"
    link.is_approved = True

    result = check_patient_access(
        db, caregiver_user, 6
    )

    assert result == patient_profile


# Test 24-26: No approved link means no access

@pytest.mark.parametrize(
    "status",
    ["pending", "rejected", "revoked"]
)
def test_inactive_link_access_denied(
    db, caregiver_user, link, status
):
    link.status = status
    link.is_approved = False

    # Simulate the approved-link query
    # returning no matching database record.
    db.query(CaregiverPatient).first.return_value = None

    with pytest.raises(HTTPException) as error:
        check_patient_access(
            db, caregiver_user, 6
        )

    assert error.value.status_code == 403


# ==========================================
# Privacy tests
# ==========================================

# Test 27: Hide patient name before approval

def test_patient_name_hidden(
    db, caregiver_user, link
):
    result = build_link_response(
        db, link, caregiver_user
    )

    assert result.patient_name is None


# Test 28: Show patient name after approval

def test_patient_name_visible_after_approval(
    db, caregiver_user, link
):
    link.status = "approved"
    link.is_approved = True

    result = build_link_response(
        db, link, caregiver_user
    )

    assert result.patient_name == "Test Patient"


# ==========================================
# Input validation tests
# ==========================================

# Test 29: Invalid patient email

def test_invalid_patient_email():
    with pytest.raises(ValidationError):
        CaregiverLinkRequest(
            patient_email="invalid-email",
            relationship_type="Sibling"
        )


# Test 30: Invalid relationship

def test_invalid_relationship():
    with pytest.raises(ValidationError):
        CaregiverLinkRequest(
            patient_email="patient@example.com",
            relationship_type=""
        )


# Test 31: Unauthorized approval field

def test_approval_field_injection():
    with pytest.raises(ValidationError):
        CaregiverLinkRequest(
            patient_email="patient@example.com",
            relationship_type="Sibling",
            is_approved=True
        )


# ==========================================
# Database transaction tests
# ==========================================

# Test 32: Rollback on database failure

def test_database_failure_rollback(
    db, patient_user
):
    db.commit.side_effect = RuntimeError(
        "Database failure"
    )

    with pytest.raises(RuntimeError):
        approve_link_request(
            db, patient_user, 1
        )

    db.rollback.assert_called_once()


# Test 33: Database integrity conflict

def test_integrity_error_rollback(
    db, caregiver_user, request_data
):
    db.query(CaregiverPatient).first.return_value = None

    db.flush.side_effect = IntegrityError(
        "INSERT",
        {},
        Exception("Duplicate link")
    )

    with pytest.raises(HTTPException) as error:
        send_link_request(
            db, caregiver_user, request_data
        )

    assert error.value.status_code == 409

    db.rollback.assert_called_once()
    db.commit.assert_not_called()