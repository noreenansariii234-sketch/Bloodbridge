from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models import Appointment, DonorProfile, DonationRequest, Hospital
from app.schemas import AppointmentCreate, AppointmentResponse

router = APIRouter(
    prefix="/appointments",
    tags=["Appointments"]
)


@router.post("/", response_model=AppointmentResponse)
def create_appointment(
    data: AppointmentCreate,
    db: Session = Depends(get_db)
):
    donor = db.query(DonorProfile).filter(
        DonorProfile.id == data.donor_id
    ).first()

    if not donor:
        raise HTTPException(status_code=404, detail="Donor not found")

    if data.request_id is not None:
        request = db.query(DonationRequest).filter(
            DonationRequest.id == data.request_id
        ).first()

        if not request:
            raise HTTPException(status_code=404, detail="Donation request not found")

    if data.hospital_id is not None:
        hospital = db.query(Hospital).filter(
            Hospital.id == data.hospital_id
        ).first()

        if not hospital:
            raise HTTPException(status_code=404, detail="Hospital not found")

    if data.appointment_date <= datetime.utcnow():
        raise HTTPException(status_code=400, detail="Appointment date must be in the future")

    new_appointment = Appointment(
        donor_id=data.donor_id,
        request_id=data.request_id,
        hospital_id=data.hospital_id,
        appointment_date=data.appointment_date,
        status="pending",
        notes=data.notes,
        created_at=datetime.utcnow()
    )

    db.add(new_appointment)
    db.commit()
    db.refresh(new_appointment)

    return new_appointment


@router.get("/", response_model=list[AppointmentResponse])
def get_all_appointments(db: Session = Depends(get_db)):
    return db.query(Appointment).all()


@router.get("/{appointment_id}", response_model=AppointmentResponse)
def get_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    return appointment


@router.put("/{appointment_id}/status")
def update_appointment_status(
    appointment_id: int,
    status: str,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    allowed_statuses = ["pending", "confirmed", "completed", "cancelled"]

    if status not in allowed_statuses:
        raise HTTPException(status_code=400, detail="Invalid appointment status")

    appointment.status = status
    db.commit()
    db.refresh(appointment)

    return {
        "message": "Appointment status updated successfully",
        "status": appointment.status
    }


@router.delete("/{appointment_id}")
def delete_appointment(
    appointment_id: int,
    db: Session = Depends(get_db)
):
    appointment = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).first()

    if not appointment:
        raise HTTPException(status_code=404, detail="Appointment not found")

    db.delete(appointment)
    db.commit()

    return {"message": "Appointment deleted successfully"}