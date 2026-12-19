from datetime import datetime, timezone
from sqlalchemy import Boolean, Date, DateTime, Float, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column
from backend.database import Base

def now_utc():
    return datetime.now(timezone.utc)

class Patient(Base):
    __tablename__ = "patients"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(120), unique=True, index=True)
    age: Mapped[int] = mapped_column(Integer, default=68)
    guardian_name: Mapped[str] = mapped_column(String(120), default="")
    guardian_phone: Mapped[str] = mapped_column(String(30), default="")
    guardian_email: Mapped[str] = mapped_column(String(254), default="")
    caregiver_name: Mapped[str] = mapped_column(String(120), default="")
    device_id: Mapped[str] = mapped_column(String(80), default="")

class HealthReading(Base):
    __tablename__ = "health_readings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient: Mapped[str] = mapped_column(String(120), index=True)
    systolic: Mapped[int] = mapped_column(Integer)
    diastolic: Mapped[int] = mapped_column(Integer)
    spo2: Mapped[int] = mapped_column(Integer)
    heart_rate: Mapped[int] = mapped_column(Integer)
    temperature: Mapped[float] = mapped_column(Float)
    source: Mapped[str] = mapped_column(String(40), default="wokwi")
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, index=True)

class Alert(Base):
    __tablename__ = "alerts"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient: Mapped[str] = mapped_column(String(120), index=True)
    title: Mapped[str] = mapped_column(String(200))
    detail: Mapped[str] = mapped_column(Text)
    severity: Mapped[str] = mapped_column(String(20), default="warning")
    acknowledged: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc, index=True)

class CareTask(Base):
    __tablename__ = "care_tasks"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    task: Mapped[str] = mapped_column(String(250))
    patient: Mapped[str] = mapped_column(String(120), index=True)
    caregiver: Mapped[str] = mapped_column(String(120))
    due: Mapped[str] = mapped_column(String(80))
    done: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)

class Appointment(Base):
    __tablename__ = "appointments"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    patient: Mapped[str] = mapped_column(String(120), index=True)
    type: Mapped[str] = mapped_column(String(120))
    date: Mapped[object] = mapped_column(Date)
    time: Mapped[str] = mapped_column(String(30))
    provider: Mapped[str] = mapped_column(String(120))

class Threshold(Base):
    __tablename__ = "thresholds"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, default=1)
    high_systolic: Mapped[int] = mapped_column(Integer, default=140)
    high_diastolic: Mapped[int] = mapped_column(Integer, default=90)
    low_systolic: Mapped[int] = mapped_column(Integer, default=90)
    low_spo2: Mapped[int] = mapped_column(Integer, default=92)
    high_heart_rate: Mapped[int] = mapped_column(Integer, default=120)
    low_heart_rate: Mapped[int] = mapped_column(Integer, default=50)
    high_temperature: Mapped[float] = mapped_column(Float, default=38.0)

class MessageLog(Base):
    __tablename__ = "message_log"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    recipient: Mapped[str] = mapped_column(String(120))
    channel: Mapped[str] = mapped_column(String(30), default="in_app")
    message: Mapped[str] = mapped_column(Text)
    status: Mapped[str] = mapped_column(String(30), default="simulated")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=now_utc)
