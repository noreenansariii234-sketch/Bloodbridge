from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_db, get_current_user
from app.models import Donation, DonorProfile, User
from app.schemas import DonationCreate

router = APIRouter(
    prefix="/donations",
    tags=["Donations"]
)


@router.post("/", status_code=status.HTTP_201_CREATED)
def create_donation(
    data: DonationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(
            status_code=404,
            detail="Donor profile not found"
        )

    new_donation = Donation(
        donor_id=donor.id,
        hospital_id=data.hospital_id,
        blood_bank_id=data.blood_bank_id,
        donation_date=data.donation_date,
        units_donated=data.units_donated,
        status=data.status or "completed",
        created_at=datetime.utcnow()
    )

    try:
        db.add(new_donation)
        db.commit()
        db.refresh(new_donation)
        return new_donation

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create donation"
        )


@router.get("/")
def get_all_donations(db: Session = Depends(get_db)):
    return db.query(Donation).order_by(
        Donation.donation_date.desc()
    ).all()


@router.get("/{donation_id}")
def get_donation(
    donation_id: int,
    db: Session = Depends(get_db)
):
    donation = db.query(Donation).filter(
        Donation.id == donation_id
    ).first()

    if not donation:
        raise HTTPException(
            status_code=404,
            detail="Donation not found"
        )

    return donation


@router.put("/{donation_id}")
def update_donation(
    donation_id: int,
    data: DonationCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(status_code=404, detail="Donor profile not found")

    donation = db.query(Donation).filter(
        Donation.id == donation_id,
        Donation.donor_id == donor.id
    ).first()

    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    donation.hospital_id = data.hospital_id
    donation.blood_bank_id = data.blood_bank_id
    donation.donation_date = data.donation_date
    donation.units_donated = data.units_donated
    donation.status = data.status or "completed"

    db.commit()
    db.refresh(donation)

    return donation


@router.delete("/{donation_id}")
def delete_donation(
    donation_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.user_id == current_user.id
    ).first()

    if not donor:
        raise HTTPException(status_code=404, detail="Donor profile not found")

    donation = db.query(Donation).filter(
        Donation.id == donation_id,
        Donation.donor_id == donor.id
    ).first()

    if not donation:
        raise HTTPException(status_code=404, detail="Donation not found")

    db.delete(donation)
    db.commit()

    return {"message": "Donation deleted successfully"}