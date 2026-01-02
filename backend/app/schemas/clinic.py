from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from enum import Enum


class ClinicType(str, Enum):
    OWN = "own"
    TEMPORARY = "temporary"


class ClinicBase(BaseModel):
    name: str
    address: str
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    clinic_type: ClinicType = ClinicType.TEMPORARY


class ClinicCreate(ClinicBase):
    doctor_id: Optional[str] = None


class ClinicUpdate(BaseModel):
    name: Optional[str] = None
    address: Optional[str] = None
    latitude: Optional[float] = Field(None, ge=-90, le=90)
    longitude: Optional[float] = Field(None, ge=-180, le=180)
    clinic_type: Optional[ClinicType] = None
    is_active: Optional[bool] = None


class ClinicResponse(ClinicBase):
    id: str
    doctor_id: Optional[str] = None
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ClinicWithDistance(ClinicResponse):
    distance_km: float
    travel_time_mins: Optional[int] = None
