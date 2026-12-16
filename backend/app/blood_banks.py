from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from app.database import get_db
from app import models
from app.schemas import BloodBankCreate, BloodBankResponse

router = APIRouter(
    prefix="/blood-banks",
    tags=["Blood Banks"]
)


@router.post("/", response_model=BloodBankResponse)
def create_blood_bank(
    data: BloodBankCreate,
    db: Session = Depends(get_db)
):
    try:
        required_fields = [
            data.bank_name,
            data.address,
            data.city,
            data.state
        ]

        if any(not value or not value.strip() for value in required_fields):
            raise HTTPException(
                status_code=400,
                detail="All required fields must be filled"
            )

        blood_bank = models.BloodBank(
            user_id=data.user_id,
            bank_name=data.bank_name.strip(),
            address=data.address.strip(),
            city=data.city.strip(),
            state=data.state.strip(),
            latitude=data.latitude,
            longitude=data.longitude
        )

        db.add(blood_bank)
        db.commit()
        db.refresh(blood_bank)

        return blood_bank

    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create blood bank"
        )


@router.get("/", response_model=list[BloodBankResponse])
def get_blood_banks(db: Session = Depends(get_db)):
    return db.query(models.BloodBank).order_by(
        models.BloodBank.id.desc()
    ).all()


@router.get("/{bank_id}", response_model=BloodBankResponse)
def get_blood_bank_by_id(
    bank_id: int,
    db: Session = Depends(get_db)
):
    blood_bank = db.query(models.BloodBank).filter(
        models.BloodBank.id == bank_id
    ).first()

    if not blood_bank:
        raise HTTPException(
            status_code=404,
            detail="Blood bank not found"
        )

    return blood_bank


@router.put("/{bank_id}", response_model=BloodBankResponse)
def update_blood_bank(
    bank_id: int,
    data: BloodBankCreate,
    db: Session = Depends(get_db)
):
    blood_bank = db.query(models.BloodBank).filter(
        models.BloodBank.id == bank_id
    ).first()

    if not blood_bank:
        raise HTTPException(
            status_code=404,
            detail="Blood bank not found"
        )

    try:
        required_fields = [
            data.bank_name,
            data.address,
            data.city,
            data.state
        ]

        if any(not value or not value.strip() for value in required_fields):
            raise HTTPException(
                status_code=400,
                detail="All required fields must be filled"
            )

        blood_bank.bank_name = data.bank_name.strip()
        blood_bank.address = data.address.strip()
        blood_bank.city = data.city.strip()
        blood_bank.state = data.state.strip()
        blood_bank.latitude = data.latitude
        blood_bank.longitude = data.longitude

        db.commit()
        db.refresh(blood_bank)

        return blood_bank

    except HTTPException:
        raise
    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to update blood bank"
        )


@router.delete("/{bank_id}")
def delete_blood_bank(
    bank_id: int,
    db: Session = Depends(get_db)
):
    blood_bank = db.query(models.BloodBank).filter(
        models.BloodBank.id == bank_id
    ).first()

    if not blood_bank:
        raise HTTPException(
            status_code=404,
            detail="Blood bank not found"
        )

    try:
        db.delete(blood_bank)
        db.commit()

        return {
            "message": "Blood bank deleted successfully"
        }

    except SQLAlchemyError:
        db.rollback()
        raise HTTPException(
            status_code=400,
            detail="Blood bank cannot be deleted because related records exist"
        )