from fastapi.middleware.cors import CORSMiddleware
from fastapi import FastAPI, HTTPException, status
from sqlalchemy import text

from app.auth import router as auth_router
from app.donors import router as donors_router
from app.requests import router as requests_router
from app.inventory import router as inventory_router
from app.hospitals import router as hospitals_router
from app.blood_banks import router as blood_banks_router
from app.appointments import router as appointments_router
from app.notifications import router as notifications_router
from app.donations import router as donations_router
from app.database import engine

app = FastAPI(
    title="BloodBridge API",
    description="Blood Donation and Management System API",
    version="1.0.0"
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router)
app.include_router(donors_router)
app.include_router(requests_router)
app.include_router(inventory_router)
app.include_router(hospitals_router)
app.include_router(blood_banks_router)
app.include_router(appointments_router)
app.include_router(notifications_router)
app.include_router(donations_router)


@app.get("/")
def home():
    return {
        "message": "BloodBridge Backend Running Successfully",
        "status": "active"
    }


@app.get("/database-check")
def database_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "success",
            "message": "Database Connected Successfully"
        }

    except Exception:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Database connection failed."
        )