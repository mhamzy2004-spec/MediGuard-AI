
from datetime import date, time
from unittest.mock import MagicMock, patch

import pytest

from app.schemas.medication_schedule import (
    MedicationScheduleCreate
)

from app.services.schedule_service import (
    create_schedule
)


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def schedule_data():
    return MedicationScheduleCreate(
        prescription_item_id=1,
        scheduled_time=time(9, 0),
        timezone="Asia/Karachi",
        start_date=date(2026, 12, 1),
        end_date=date(2026, 12, 7),
        instructions="Software testing only"
    )


# Test 1: Successful schedule creation
@patch(
    "app.services.schedule_service.check_schedule_eligibility"
)
def test_create_schedule_success(
    mock_eligibility, db, schedule_data
):
    db.get.return_value = MagicMock()

    mock_eligibility.return_value = {
        "eligible": True
    }

    db.query.return_value.filter_by.return_value.first.return_value = None

    result = create_schedule(db, schedule_data)

    assert result.prescription_item_id == 1
    assert result.is_active is False

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


# Test 2: Unverified prescription rejection
@patch(
    "app.services.schedule_service.check_schedule_eligibility"
)
def test_unverified_prescription(
    mock_eligibility, db, schedule_data
):
    db.get.return_value = MagicMock()

    mock_eligibility.return_value = {
        "eligible": False
    }

    with pytest.raises(
        PermissionError,
        match="Prescription verification required"
    ):
        create_schedule(db, schedule_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 3: Duplicate schedule rejection
@patch(
    "app.services.schedule_service.check_schedule_eligibility"
)
def test_duplicate_schedule(
    mock_eligibility, db, schedule_data
):
    db.get.return_value = MagicMock()

    mock_eligibility.return_value = {
        "eligible": True
    }

    db.query.return_value.filter_by.return_value.first.return_value = MagicMock()

    with pytest.raises(
        ValueError,
        match="Schedule already exists"
    ):
        create_schedule(db, schedule_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 4: Invalid prescription item
def test_invalid_prescription_item(
    db, schedule_data
):
    db.get.return_value = None

    with pytest.raises(
        ValueError,
        match="Prescription item not found"
    ):
        create_schedule(db, schedule_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()
