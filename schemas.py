from datetime import date
from pydantic import BaseModel, Field, ConfigDict

class ReadingIn(BaseModel):
    patient: str = Field(min_length=1, max_length=120)
    systolic: int = Field(ge=40, le=300)
    diastolic: int = Field(ge=20, le=200)
    spo2: int = Field(ge=0, le=100)
    heart_rate: int = Field(ge=1, le=300)
    temperature: float = Field(ge=25, le=45)
    source: str = Field(default="wokwi", max_length=40)

class TaskIn(BaseModel):
    task: str = Field(min_length=1, max_length=250)
    patient: str = Field(min_length=1, max_length=120)
    caregiver: str = Field(min_length=1, max_length=120)
    due: str = Field(min_length=1, max_length=80)

class AppointmentIn(BaseModel):
    patient: str = Field(min_length=1, max_length=120)
    type: str = Field(min_length=1, max_length=120)
    date: date
    time: str = Field(min_length=1, max_length=30)
    provider: str = Field(default="To be confirmed", max_length=120)

class ThresholdsIn(BaseModel):
    high_systolic: int = Field(default=140, ge=80, le=300)
    high_diastolic: int = Field(default=90, ge=40, le=200)
    low_systolic: int = Field(default=90, ge=40, le=160)
    low_spo2: int = Field(default=92, ge=50, le=100)
    high_heart_rate: int = Field(default=120, ge=40, le=300)
    low_heart_rate: int = Field(default=50, ge=1, le=150)
    high_temperature: float = Field(default=38.0, ge=30, le=45)

class ProfileIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    age: int = Field(ge=0, le=120)
    guardian_name: str = Field(default="", max_length=120)
    guardian_phone: str = Field(default="", max_length=30)
    guardian_email: str = Field(default="", max_length=254)
    caregiver_name: str = Field(default="", max_length=120)
    device_id: str = Field(default="", max_length=80)
