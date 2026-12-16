from datetime import date
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models import DonorProfile, User

router = APIRouter(prefix="/donors", tags=["Donors"])


class DonorProfileCreate(BaseModel):
    blood_group: str
    date_of_birth: Optional[date] = None
    last_donation_date: Optional[date] = None
    is_available: bool = True
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class DonorProfileUpdate(BaseModel):
    blood_group: Optional[str] = None
    date_of_birth: Optional[date] = None
    last_donation_date: Optional[date] = None
    is_available: Optional[bool] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


def donor_response(donor):
    return {
        "id": donor.id,
        "user_id": donor.user_id,
        "blood_group": donor.blood_group,
        "date_of_birth": donor.date_of_birth,
        "last_donation_date": donor.last_donation_date,
        "is_available": donor.is_available,
        "latitude": donor.latitude,
        "longitude": donor.longitude,
    }


@router.post("/profile", status_code=status.HTTP_201_CREATED)
def create_donor_profile(
    payload: DonorProfileCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    existing = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Donor profile already exists"
        )

    donor = DonorProfile(
        user_id=current_user.id,
        **payload.dict()
    )

    db.add(donor)
    db.commit()
    db.refresh(donor)

    return donor_response(donor)


@router.get("/profile")
def get_donor_profile(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(
            status_code=404,
            detail="Donor profile not found"
        )

    return donor_response(donor)


@router.put("/profile")
def update_donor_profile(
    payload: DonorProfileUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(
            status_code=404,
            detail="Donor profile not found"
        )

    for key, value in payload.dict(exclude_unset=True).items():
        setattr(donor, key, value)

    db.commit()
    db.refresh(donor)

    return donor_response(donor)


@router.patch("/availability")
def update_availability(
    is_available: bool,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(
            status_code=404,
            detail="Donor profile not found"
        )

    donor.is_available = is_available

    db.commit()
    db.refresh(donor)

    return {
        "message": "Availability updated successfully",
        "is_available": donor.is_available,
    }


@router.get("/search")
def search_donors(
    blood_group: str = Query(...),
    db: Session = Depends(get_db),
):
    donors = db.query(DonorProfile).filter(
        DonorProfile.blood_group.ilike(blood_group.strip()),
        DonorProfile.is_available.is_(True)
    ).all()

    return [donor_response(donor) for donor in donors]