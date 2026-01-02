from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime, date, time
from enum import Enum


class AppointmentStatus(str, Enum):
    SCHEDULED = "scheduled"
    CONFIRMED = "confirmed"
    CANCELLED = "cancelled"
    COMPLETED = "completed"


class AppointmentBase(BaseModel):
    patient_phone: str
    patient_name: Optional[str] = None
    patient_location: str
    patient_latitude: float = Field(..., ge=-90, le=90)
    patient_longitude: float = Field(..., ge=-180, le=180)
    doctor_id: str
    clinic_id: str
    appointment_date: date
    appointment_time: time


class AppointmentCreate(AppointmentBase):
    schedule_id: Optional[str] = None
    exotel_call_sid: Optional[str] = None
    created_by: Optional[str] = None


class AppointmentUpdate(BaseModel):
    patient_name: Optional[str] = None
    status: Optional[AppointmentStatus] = None
    appointment_date: Optional[date] = None
    appointment_time: Optional[time] = None


class AppointmentResponse(AppointmentBase):
    id: str
    schedule_id: Optional[str] = None
    distance_km: Optional[float] = None
    status: AppointmentStatus
    exotel_call_sid: Optional[str] = None
    notification_sent: bool
    google_maps_link: Optional[str] = None
    created_by: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ClinicSuggestionRequest(BaseModel):
    patient_latitude: float = Field(..., ge=-90, le=90)
    patient_longitude: float = Field(..., ge=-180, le=180)
    doctor_id: str
    requested_date: date
    requested_time: Optional[time] = None


class ClinicSuggestion(BaseModel):
    clinic_id: str
    clinic_name: str
    clinic_address: str
    latitude: float
    longitude: float
    distance_km: float
    travel_time_mins: int
    schedule_id: str
    available_time_slots: list[str] = []


class ClinicSuggestionResponse(BaseModel):
    suggestions: list[ClinicSuggestion]
    patient_location: dict
