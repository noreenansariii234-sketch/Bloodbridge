from datetime import datetime
from typing import Optional, Literal

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models import DonationRequest, Hospital, User

router = APIRouter(
    prefix="/requests",
    tags=["Donation Requests"]
)


class DonationRequestCreate(BaseModel):
    blood_group: str
    units_required: int = Field(gt=0)
    hospital_id: Optional[int] = None
    hospital_name: Optional[str] = None
    hospital_address: Optional[str] = None
    urgency: Literal["normal", "urgent", "critical"] = "normal"


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_request(
    data: DonationRequestCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    hospital_name = data.hospital_name
    hospital_address = data.hospital_address

    if data.hospital_id is not None:
        hospital = db.query(Hospital).filter(
            Hospital.id == data.hospital_id
        ).first()

        if not hospital:
            raise HTTPException(
                status_code=404,
                detail="Hospital not found"
            )

        hospital_name = hospital.hospital_name
        hospital_address = hospital.address

    new_request = DonationRequest(
        patient_id=current_user.id,
        blood_group=data.blood_group.upper(),
        units_required=data.units_required,
        hospital_id=data.hospital_id,
        hospital_name=hospital_name,
        hospital_address=hospital_address,
        urgency=data.urgency,
        status="pending",
        created_at=datetime.utcnow()
    )

    try:
        db.add(new_request)
        db.commit()
        db.refresh(new_request)
        return new_request

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create donation request"
        )


@router.get("/")
def get_all_requests(db: Session = Depends(get_db)):
    return db.query(DonationRequest).order_by(
        DonationRequest.created_at.desc()
    ).all()


@router.get("/{request_id}")
def get_request(
    request_id: int,
    db: Session = Depends(get_db)
):
    request = db.query(DonationRequest).filter(
        DonationRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    return request


@router.put("/{request_id}/status")
def update_status(
    request_id: int,
    new_status: Literal["pending", "approved", "fulfilled", "cancelled"],
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = db.query(DonationRequest).filter(
        DonationRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    if request.patient_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot update this request"
        )

    request.status = new_status

    db.commit()
    db.refresh(request)

    return {
        "message": "Status updated successfully",
        "status": request.status
    }


@router.delete("/{request_id}")
def delete_request(
    request_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    request = db.query(DonationRequest).filter(
        DonationRequest.id == request_id
    ).first()

    if not request:
        raise HTTPException(
            status_code=404,
            detail="Request not found"
        )

    if request.patient_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="You cannot delete this request"
        )

    db.delete(request)
    db.commit()

    return {
        "message": "Request deleted successfully"
    }