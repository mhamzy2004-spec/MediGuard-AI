
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.core.dependencies import require_roles
from app.models.user import User, UserRole

from app.schemas.caregiver_link import (
    CaregiverLinkRequest,
    CaregiverLinkResponse,
    CaregiverDashboardSummary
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
    get_dashboard_summary
)


router = APIRouter(
    prefix="/caregiver-links",
    tags=["Patient-Caregiver Linking"]
)


# Send linking request
@router.post(
    "/request",
    response_model=CaregiverLinkResponse,
    status_code=status.HTTP_201_CREATED
)
def create_link_request(
    data: CaregiverLinkRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CAREGIVER)
    )
):

    return send_link_request(
        db,
        current_user,
        data
    )


# View requests sent by caregiver
@router.get(
    "/sent",
    response_model=list[CaregiverLinkResponse]
)
def sent_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CAREGIVER)
    )
):

    return get_sent_requests(
        db,
        current_user
    )


# View requests received by patient
@router.get(
    "/received",
    response_model=list[CaregiverLinkResponse]
)
def received_requests(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    return get_received_requests(
        db,
        current_user
    )


# Approve linking request
@router.patch(
    "/{link_id}/approve",
    response_model=CaregiverLinkResponse
)
def approve_request(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    return approve_link_request(
        db,
        current_user,
        link_id
    )


# Reject linking request
@router.patch(
    "/{link_id}/reject",
    response_model=CaregiverLinkResponse
)
def reject_request(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    return reject_link_request(
        db,
        current_user,
        link_id
    )


# View approved linked patients
@router.get(
    "/patients",
    response_model=list[CaregiverLinkResponse]
)
def linked_patients(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CAREGIVER)
    )
):

    return get_linked_patients(
        db,
        current_user
    )


# View approved linked caregivers
@router.get(
    "/caregivers",
    response_model=list[CaregiverLinkResponse]
)
def linked_caregivers(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.PATIENT)
    )
):

    return get_linked_caregivers(
        db,
        current_user
    )


# Caregiver dashboard statistics
@router.get(
    "/dashboard-summary",
    response_model=CaregiverDashboardSummary
)
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(UserRole.CAREGIVER)
    )
):

    return get_dashboard_summary(
        db,
        current_user
    )


# Remove link or cancel pending request
@router.delete(
    "/{link_id}",
    response_model=CaregiverLinkResponse
)
def remove_link(
    link_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(
        require_roles(
            UserRole.PATIENT,
            UserRole.CAREGIVER
        )
    )
):

    return revoke_link(
        db,
        current_user,
        link_id
    )
