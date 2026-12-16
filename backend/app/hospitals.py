from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models
from app.schemas import HospitalCreate, HospitalResponse

router = APIRouter(
    prefix="/hospitals",
    tags=["Hospitals"]
)


@router.post("/", response_model=HospitalResponse)
def create_hospital(
    data: HospitalCreate,
    db: Session = Depends(get_db)
):
    hospital_name = data.hospital_name.strip()
    address = data.address.strip()
    city = data.city.strip()
    state = data.state.strip()

    if not all([hospital_name, address, city, state]):
        raise HTTPException(
            status_code=400,
            detail="All hospital details are required"
        )

    hospital = models.Hospital(
        user_id=data.user_id,
        hospital_name=hospital_name,
        address=address,
        city=city,
        state=state,
        latitude=data.latitude,
        longitude=data.longitude,
        created_at=datetime.utcnow()
    )

    try:
        db.add(hospital)
        db.commit()
        db.refresh(hospital)
        return hospital

    except Exception:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to create hospital"
        )


@router.get("/", response_model=list[HospitalResponse])
def get_hospitals(db: Session = Depends(get_db)):
    return db.query(models.Hospital).order_by(
        models.Hospital.id.desc()
    ).all()


@router.get("/{hospital_id}", response_model=HospitalResponse)
def get_hospital_by_id(
    hospital_id: int,
    db: Session = Depends(get_db)
):
    hospital = db.query(models.Hospital).filter(
        models.Hospital.id == hospital_id
    ).first()

    if not hospital:
        raise HTTPException(
            status_code=404,
            detail="Hospital not found"
        )

    return hospital


@router.put("/{hospital_id}", response_model=HospitalResponse)
def update_hospital(
    hospital_id: int,
    data: HospitalCreate,
    db: Session = Depends(get_db)
):
    hospital = db.query(models.Hospital).filter(
        models.Hospital.id == hospital_id
    ).first()

    if not hospital:
        raise HTTPException(
            status_code=404,
            detail="Hospital not found"
        )

    hospital_name = data.hospital_name.strip()
    address = data.address.strip()
    city = data.city.strip()
    state = data.state.strip()

    if not all([hospital_name, address, city, state]):
        raise HTTPException(
            status_code=400,
            detail="All hospital details are required"
        )

    hospital.user_id = data.user_id
    hospital.hospital_name = hospital_name
    hospital.address = address
    hospital.city = city
    hospital.state = state
    hospital.latitude = data.latitude
    hospital.longitude = data.longitude

    db.commit()
    db.refresh(hospital)

    return hospital


@router.delete("/{hospital_id}")
def delete_hospital(
    hospital_id: int,
    db: Session = Depends(get_db)
):
    hospital = db.query(models.Hospital).filter(
        models.Hospital.id == hospital_id
    ).first()

    if not hospital:
        raise HTTPException(
            status_code=404,
            detail="Hospital not found"
        )

    db.delete(hospital)
    db.commit()

    return {
        "message": "Hospital deleted successfully"
    }