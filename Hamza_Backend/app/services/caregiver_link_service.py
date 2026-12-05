
from datetime import datetime, timezone

from fastapi import HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from app.models.user import User, UserRole
from app.models.patient import Patient
from app.models.caregiver import Caregiver
from app.models.caregiver_patient import CaregiverPatient

from app.schemas.caregiver_link import (
    CaregiverLinkRequest,
    CaregiverLinkResponse,
    CaregiverDashboardSummary,
    LinkStatus
)


# Get logged-in caregiver profile
def get_caregiver(db: Session, current_user: User):

    if current_user.role != UserRole.CAREGIVER:
        raise HTTPException(
            status_code=403,
            detail="Caregiver access required"
        )

    caregiver = db.query(Caregiver).filter(
        Caregiver.user_id == current_user.id
    ).first()

    if caregiver is None:
        raise HTTPException(
            status_code=404,
            detail="Caregiver profile not found"
        )

    return caregiver


# Get logged-in patient profile
def get_patient(db: Session, current_user: User):

    if current_user.role != UserRole.PATIENT:
        raise HTTPException(
            status_code=403,
            detail="Patient access required"
        )

    patient = db.query(Patient).filter(
        Patient.user_id == current_user.id
    ).first()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Patient profile not found"
        )

    return patient


# Convert database record into API response
def build_link_response(
    db: Session,
    link: CaregiverPatient,
    current_user: User
):

    caregiver = db.get(Caregiver, link.caregiver_id)
    patient = db.get(Patient, link.patient_id)

    caregiver_user = (
        db.get(User, caregiver.user_id)
        if caregiver else None
    )

    patient_user = (
        db.get(User, patient.user_id)
        if patient else None
    )

    # Hide patient name from caregiver until approval
    show_patient_name = (
        current_user.role == UserRole.PATIENT
        or link.status == LinkStatus.APPROVED.value
    )

    return CaregiverLinkResponse(
        id=link.id,
        caregiver_id=link.caregiver_id,
        patient_id=link.patient_id,
        caregiver_name=(
            caregiver_user.full_name
            if caregiver_user else None
        ),
        patient_name=(
            patient_user.full_name
            if patient_user and show_patient_name
            else None
        ),
        relationship_type=link.relationship_type,
        status=link.status,
        is_approved=link.is_approved,
        created_at=link.created_at,
        updated_at=link.updated_at,
        responded_at=link.responded_at
    )


# Save changes safely
def save_link(
    db: Session,
    link: CaregiverPatient,
    current_user: User
):

    try:

        db.flush()
        db.refresh(link)

        response = build_link_response(
            db,
            link,
            current_user
        )

        db.commit()

        return response

    except IntegrityError:

        db.rollback()

        raise HTTPException(
            status_code=409,
            detail="Unable to save linking request"
        )

    except Exception:

        db.rollback()
        raise


# Send linking request
def send_link_request(
    db: Session,
    current_user: User,
    data: CaregiverLinkRequest
):

    caregiver = get_caregiver(db, current_user)

    patient_user = db.query(User).filter(
        User.email == data.patient_email,
        User.role == UserRole.PATIENT,
        User.is_active.is_(True)
    ).first()

    if patient_user is None:
        raise HTTPException(
            status_code=404,
            detail="Unable to send request to this account"
        )

    patient = db.query(Patient).filter(
        Patient.user_id == patient_user.id
    ).first()

    if patient is None:
        raise HTTPException(
            status_code=404,
            detail="Unable to send request to this account"
        )

    existing_link = db.query(CaregiverPatient).filter(
        CaregiverPatient.caregiver_id == caregiver.id,
        CaregiverPatient.patient_id == patient.id
    ).with_for_update().first()

    if existing_link:

        if existing_link.status == LinkStatus.PENDING.value:

            raise HTTPException(
                status_code=409,
                detail="A linking request is already pending"
            )

        if existing_link.status == LinkStatus.APPROVED.value:

            raise HTTPException(
                status_code=409,
                detail="Patient is already linked"
            )

        # Rejected or revoked requests cannot
        # be automatically reopened by the caregiver.
        raise HTTPException(
            status_code=409,
            detail="This linking request cannot be reopened"
        )

    link = CaregiverPatient(
        caregiver_id=caregiver.id,
        patient_id=patient.id,
        relationship_type=data.relationship_type,
        status=LinkStatus.PENDING.value,
        is_approved=False
    )

    db.add(link)

    return save_link(db, link, current_user)


# Get requests sent by caregiver
def get_sent_requests(
    db: Session,
    current_user: User
):

    caregiver = get_caregiver(db, current_user)

    links = db.query(CaregiverPatient).filter(
        CaregiverPatient.caregiver_id == caregiver.id
    ).order_by(
        CaregiverPatient.created_at.desc()
    ).all()

    return [
        build_link_response(db, link, current_user)
        for link in links
    ]


# Get requests received by patient
def get_received_requests(
    db: Session,
    current_user: User
):

    patient = get_patient(db, current_user)

    links = db.query(CaregiverPatient).filter(
        CaregiverPatient.patient_id == patient.id
    ).order_by(
        CaregiverPatient.created_at.desc()
    ).all()

    return [
        build_link_response(db, link, current_user)
        for link in links
    ]


# Find a request belonging to the logged-in patient
def get_patient_request(
    db: Session,
    current_user: User,
    link_id: int
):

    patient = get_patient(db, current_user)

    link = db.query(CaregiverPatient).filter(
        CaregiverPatient.id == link_id,
        CaregiverPatient.patient_id == patient.id
    ).with_for_update().first()

    if link is None:

        raise HTTPException(
            status_code=404,
            detail="Linking request not found"
        )

    return link


# Approve request
def approve_link_request(
    db: Session,
    current_user: User,
    link_id: int
):

    link = get_patient_request(
        db,
        current_user,
        link_id
    )

    if link.status != LinkStatus.PENDING.value:

        raise HTTPException(
            status_code=409,
            detail="Only pending requests can be approved"
        )

    caregiver = db.get(Caregiver, link.caregiver_id)

    caregiver_user = (
        db.get(User, caregiver.user_id)
        if caregiver else None
    )

    if (
        caregiver_user is None
        or not caregiver_user.is_active
        or caregiver_user.role != UserRole.CAREGIVER
    ):

        raise HTTPException(
            status_code=409,
            detail="Caregiver account is unavailable"
        )

    link.status = LinkStatus.APPROVED.value
    link.is_approved = True
    link.responded_at = datetime.now(timezone.utc)

    return save_link(db, link, current_user)


# Reject request
def reject_link_request(
    db: Session,
    current_user: User,
    link_id: int
):

    link = get_patient_request(
        db,
        current_user,
        link_id
    )

    if link.status != LinkStatus.PENDING.value:

        raise HTTPException(
            status_code=409,
            detail="Only pending requests can be rejected"
        )

    link.status = LinkStatus.REJECTED.value
    link.is_approved = False
    link.responded_at = datetime.now(timezone.utc)

    return save_link(db, link, current_user)


# Get approved linked patients
def get_linked_patients(
    db: Session,
    current_user: User
):

    caregiver = get_caregiver(db, current_user)

    links = db.query(CaregiverPatient).join(
        Patient,
        Patient.id == CaregiverPatient.patient_id
    ).join(
        User,
        User.id == Patient.user_id
    ).filter(
        CaregiverPatient.caregiver_id == caregiver.id,
        CaregiverPatient.status == LinkStatus.APPROVED.value,
        CaregiverPatient.is_approved.is_(True),
        User.is_active.is_(True),
        User.role == UserRole.PATIENT
    ).all()

    return [
        build_link_response(db, link, current_user)
        for link in links
    ]


# Get approved linked caregivers
def get_linked_caregivers(
    db: Session,
    current_user: User
):

    patient = get_patient(db, current_user)

    links = db.query(CaregiverPatient).join(
        Caregiver,
        Caregiver.id == CaregiverPatient.caregiver_id
    ).join(
        User,
        User.id == Caregiver.user_id
    ).filter(
        CaregiverPatient.patient_id == patient.id,
        CaregiverPatient.status == LinkStatus.APPROVED.value,
        CaregiverPatient.is_approved.is_(True),
        User.is_active.is_(True),
        User.role == UserRole.CAREGIVER
    ).all()

    return [
        build_link_response(db, link, current_user)
        for link in links
    ]


# Revoke an approved link or cancel a pending request
def revoke_link(
    db: Session,
    current_user: User,
    link_id: int
):

    query = db.query(CaregiverPatient).filter(
        CaregiverPatient.id == link_id
    )

    if current_user.role == UserRole.PATIENT:

        patient = get_patient(db, current_user)

        query = query.filter(
            CaregiverPatient.patient_id == patient.id
        )

    elif current_user.role == UserRole.CAREGIVER:

        caregiver = get_caregiver(db, current_user)

        query = query.filter(
            CaregiverPatient.caregiver_id == caregiver.id
        )

    else:

        raise HTTPException(
            status_code=403,
            detail="Insufficient permissions"
        )

    link = query.with_for_update().first()

    if link is None:

        raise HTTPException(
            status_code=404,
            detail="Link not found"
        )

    if link.status not in (
        LinkStatus.PENDING.value,
        LinkStatus.APPROVED.value
    ):

        raise HTTPException(
            status_code=409,
            detail="This link is already inactive"
        )

    link.status = LinkStatus.REVOKED.value
    link.is_approved = False

    return save_link(db, link, current_user)


# Get real caregiver dashboard statistics
def get_dashboard_summary(
    db: Session,
    current_user: User
):

    caregiver = get_caregiver(db, current_user)

    linked_patients = db.query(CaregiverPatient).join(
        Patient,
        Patient.id == CaregiverPatient.patient_id
    ).join(
        User,
        User.id == Patient.user_id
    ).filter(
        CaregiverPatient.caregiver_id == caregiver.id,
        CaregiverPatient.status == LinkStatus.APPROVED.value,
        CaregiverPatient.is_approved.is_(True),
        User.is_active.is_(True),
        User.role == UserRole.PATIENT
    ).count()

    pending_requests = db.query(CaregiverPatient).filter(
        CaregiverPatient.caregiver_id == caregiver.id,
        CaregiverPatient.status == LinkStatus.PENDING.value
    ).count()

    return CaregiverDashboardSummary(
        linked_patients=linked_patients,
        pending_requests=pending_requests
    )
