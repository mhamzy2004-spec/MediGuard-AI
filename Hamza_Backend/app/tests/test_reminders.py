
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
from unittest.mock import MagicMock, patch

import pytest

from app.schemas.medication_reminder import (
    MedicationReminderCreate
)

from app.services.reminder_service import (
    create_reminder
)


@pytest.fixture
def db():
    return MagicMock()


@pytest.fixture
def reminder_data():

    tomorrow = (
        datetime.now(ZoneInfo("Asia/Karachi"))
        + timedelta(days=1)
    ).date()

    scheduled_at = datetime.combine(
        tomorrow,
        time(9, 0),
        tzinfo=ZoneInfo("Asia/Karachi")
    )

    return MedicationReminderCreate(
        schedule_id=1,
        scheduled_at=scheduled_at
    )


@pytest.fixture
def schedule(reminder_data):

    schedule = MagicMock()

    schedule.id = 1
    schedule.prescription_item_id = 1
    schedule.is_active = True
    schedule.timezone = "Asia/Karachi"
    schedule.scheduled_time = time(9, 0)

    schedule.start_date = (
        reminder_data.scheduled_at.date()
    )

    schedule.end_date = (
        schedule.start_date + timedelta(days=7)
    )

    return schedule


# Test 1: Successful reminder creation
@patch(
    "app.services.reminder_service.check_schedule_eligibility"
)
def test_create_reminder_success(
    mock_eligibility, db, schedule, reminder_data
):

    db.get.return_value = schedule

    mock_eligibility.return_value = {
        "eligible": True
    }

    db.query.return_value.filter_by.return_value.first.return_value = None

    result = create_reminder(db, reminder_data)

    assert result.schedule_id == 1
    assert result.status == "pending"
    assert result.scheduled_at == reminder_data.scheduled_at

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()


# Test 2: Inactive schedule rejection
def test_inactive_schedule(
    db, schedule, reminder_data
):

    schedule.is_active = False

    db.get.return_value = schedule

    with pytest.raises(
        PermissionError,
        match="Schedule is inactive"
    ):
        create_reminder(db, reminder_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 3: Duplicate reminder rejection
@patch(
    "app.services.reminder_service.check_schedule_eligibility"
)
def test_duplicate_reminder(
    mock_eligibility, db, schedule, reminder_data
):

    db.get.return_value = schedule

    mock_eligibility.return_value = {
        "eligible": True
    }

    db.query.return_value.filter_by.return_value.first.return_value = MagicMock()

    with pytest.raises(
        ValueError,
        match="Reminder already exists"
    ):
        create_reminder(db, reminder_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 4: Invalid schedule ID
def test_invalid_schedule(
    db, reminder_data
):

    db.get.return_value = None

    with pytest.raises(
        ValueError,
        match="Schedule not found"
    ):
        create_reminder(db, reminder_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 5: Incorrect reminder time
@patch(
    "app.services.reminder_service.check_schedule_eligibility"
)
def test_incorrect_reminder_time(
    mock_eligibility, db, schedule, reminder_data
):

    db.get.return_value = schedule

    mock_eligibility.return_value = {
        "eligible": True
    }

    reminder_data.scheduled_at += timedelta(hours=1)

    with pytest.raises(
        ValueError,
        match="Reminder time does not match schedule"
    ):
        create_reminder(db, reminder_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()


# Test 6: Unverified prescription rejection
@patch(
    "app.services.reminder_service.check_schedule_eligibility"
)
def test_unverified_reminder(
    mock_eligibility, db, schedule, reminder_data
):

    db.get.return_value = schedule

    mock_eligibility.return_value = {
        "eligible": False
    }

    with pytest.raises(
        PermissionError,
        match="Prescription verification required"
    ):
        create_reminder(db, reminder_data)

    db.add.assert_not_called()
    db.commit.assert_not_called()
