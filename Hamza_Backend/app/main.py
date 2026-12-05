
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError

from app.db.database import engine
from app.api.medicines import router as medicine_router
from app.api.prescriptions import router as prescription_router
from app.api.verification import router as verification_router
from app.api.schedules import router as schedule_router
from app.api.reminders import router as reminder_router
from app.api.auth import router as auth_router
from app.api.profile import router as profile_router
from app.api.caregiver_links import router as caregiver_links_router

app = FastAPI(
    title="MediGuard AI",
    description="Intelligent Prescription and Medication Adherence Assistant",
    version="1.0.0"
)

# CORS configuration for Flutter frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(medicine_router)
app.include_router(prescription_router)
app.include_router(verification_router)
app.include_router(schedule_router)
app.include_router(reminder_router)
app.include_router(auth_router)
app.include_router(profile_router)
app.include_router(caregiver_links_router)

@app.get("/")
def home():
    return {
        "project": "MediGuard AI",
        "message": "Backend is running successfully"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }


@app.get("/db-health")
def database_health():

    try:
        with engine.connect() as connection:

            database_name = connection.execute(
                text("SELECT current_database()")
            ).scalar_one()

        return {
            "status": "success",
            "database": database_name,
            "message": "PostgreSQL connected successfully"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Database connection failed"
        )
