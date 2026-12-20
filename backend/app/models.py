from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    ForeignKey,
    Integer,
    Numeric,
    String,
    Text,
)

from app.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, nullable=False, index=True)
    phone = Column(String, nullable=False, index=True)
    blood_group = Column(String, nullable=True)
    password_hash = Column(Text, nullable=False)
    role = Column(String, nullable=False, default="donor")
    created_at = Column(DateTime, default=datetime.utcnow)


class DonorProfile(Base):
    __tablename__ = "donor_profiles"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    blood_group = Column(String, nullable=False, index=True)
    date_of_birth = Column(Date, nullable=True)
    last_donation_date = Column(Date, nullable=True)
    is_available = Column(Boolean, default=True)
    latitude = Column(Numeric, nullable=True)
    longitude = Column(Numeric, nullable=True)


class Hospital(Base):
    __tablename__ = "hospitals"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    hospital_name = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    city = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False)
    latitude = Column(Numeric, nullable=True)
    longitude = Column(Numeric, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BloodBank(Base):
    __tablename__ = "blood_banks"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    bank_name = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    city = Column(String, nullable=False, index=True)
    state = Column(String, nullable=False)
    latitude = Column(Numeric, nullable=True)
    longitude = Column(Numeric, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class BloodInventory(Base):
    __tablename__ = "blood_inventory"

    id = Column(Integer, primary_key=True, index=True)
    blood_bank_id = Column(
        Integer,
        ForeignKey("blood_banks.id"),
        nullable=False,
        index=True
    )
    blood_group = Column(String, nullable=False, index=True)
    units_available = Column(Integer, nullable=False, default=0)
    last_updated = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class DonationRequest(Base):
    __tablename__ = "donation_requests"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    blood_group = Column(String, nullable=False, index=True)
    units_required = Column(Integer, nullable=False)
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    hospital_name = Column(String, nullable=True)
    hospital_address = Column(Text, nullable=True)
    urgency = Column(String, default="normal")
    status = Column(String, default="pending", index=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Donation(Base):
    __tablename__ = "donations"

    id = Column(Integer, primary_key=True, index=True)
    donor_id = Column(
        Integer,
        ForeignKey("donor_profiles.id"),
        nullable=False,
        index=True
    )
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    blood_bank_id = Column(Integer, ForeignKey("blood_banks.id"), nullable=True)
    donation_date = Column(Date, nullable=False)
    units_donated = Column(Integer, nullable=False)
    status = Column(String, default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)


class Appointment(Base):
    __tablename__ = "appointments"

    id = Column(Integer, primary_key=True, index=True)
    donor_id = Column(
        Integer,
        ForeignKey("donor_profiles.id"),
        nullable=False,
        index=True
    )
    request_id = Column(
        Integer,
        ForeignKey("donation_requests.id"),
        nullable=True
    )
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=True)
    appointment_date = Column(DateTime, nullable=False)
    status = Column(String, default="scheduled", index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(
        Integer,
        ForeignKey("users.id"),
        nullable=False,
        index=True
    )
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)