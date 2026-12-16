from pydantic import BaseModel, ConfigDict
from typing import Optional
from datetime import datetime


class BloodInventoryCreate(BaseModel):
    blood_bank_id: int
    blood_group: str
    units_available: int


class BloodInventoryResponse(BaseModel):
    id: int
    blood_bank_id: int
    blood_group: str
    units_available: int

    model_config = ConfigDict(from_attributes=True)


class DonationRequestCreate(BaseModel):
    patient_id: int
    blood_group: str
    units_required: int
    hospital_id: int
    urgency: Optional[str] = "normal"


class DonationRequestResponse(BaseModel):
    id: int
    patient_id: int
    blood_group: str
    units_required: int
    hospital_id: int
    status: str

    model_config = ConfigDict(from_attributes=True)


class HospitalCreate(BaseModel):
    user_id: Optional[int] = None
    hospital_name: str
    address: str
    city: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class HospitalResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    hospital_name: str
    address: str
    city: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)


class BloodBankCreate(BaseModel):
    user_id: Optional[int] = None
    bank_name: str
    address: str
    city: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class BloodBankResponse(BaseModel):
    id: int
    user_id: Optional[int] = None
    bank_name: str
    address: str
    city: str
    state: str
    latitude: Optional[float] = None
    longitude: Optional[float] = None

    model_config = ConfigDict(from_attributes=True)
    


class AppointmentCreate(BaseModel):
    donor_id: int
    request_id: Optional[int] = None
    hospital_id: Optional[int] = None
    appointment_date: datetime
    notes: Optional[str] = None


class AppointmentResponse(BaseModel):
    id: int
    donor_id: int
    request_id: Optional[int] = None
    hospital_id: Optional[int] = None
    appointment_date: datetime
    status: Optional[str] = None
    notes: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

class DonationCreate(BaseModel):
    donor_id: Optional[int] = None
    hospital_id: Optional[int] = None
    blood_bank_id: Optional[int] = None
    donation_date: datetime
    units_donated: int
    status: Optional[str] = "completed"


class DonationResponse(BaseModel):
    id: int
    donor_id: int
    hospital_id: Optional[int] = None
    blood_bank_id: Optional[int] = None
    donation_date: datetime
    units_donated: int
    status: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)