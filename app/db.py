import os
# pyrefly: ignore [missing-import]
from sqlalchemy import create_engine, Column, Integer, String, Boolean, DateTime
from sqlalchemy.orm import declarative_base, sessionmaker
from datetime import datetime

# Database path in the project root
DB_PATH = "sqlite:///elderly_care.db"

engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

class MedicationSchedule(Base):
    __tablename__ = "medication_schedules"

    id = Column(Integer, primary_key=True, index=True)
    medication_name = Column(String, index=True)
    dosage = Column(String)
    time_of_day = Column(String)
    taken = Column(Boolean, default=False)
    date = Column(DateTime, default=datetime.utcnow)

class DoctorAppointment(Base):
    __tablename__ = "doctor_appointments"

    id = Column(Integer, primary_key=True, index=True)
    doctor_name = Column(String, index=True)
    specialty = Column(String)
    appointment_date = Column(DateTime)
    notes = Column(String, nullable=True)

# Create tables
Base.metadata.create_all(bind=engine)

# Helper queries
def get_daily_medication_schedule():
    """Returns today's medication schedule."""
    db = SessionLocal()
    try:
        schedules = db.query(MedicationSchedule).filter(MedicationSchedule.taken == False).all()
        return [{"id": s.id, "name": s.medication_name, "time": s.time_of_day} for s in schedules]
    finally:
        db.close()

def get_upcoming_appointments():
    """Returns upcoming doctor appointments."""
    db = SessionLocal()
    try:
        appointments = db.query(DoctorAppointment).order_by(DoctorAppointment.appointment_date).all()
        return [{"id": a.id, "doctor": a.doctor_name, "date": str(a.appointment_date)} for a in appointments]
    finally:
        db.close()
