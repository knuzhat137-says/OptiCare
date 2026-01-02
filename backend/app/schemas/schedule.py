from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime, date, time
from enum import Enum


class DayOfWeek(str, Enum):
    MONDAY = "monday"
    TUESDAY = "tuesday"
    WEDNESDAY = "wednesday"
    THURSDAY = "thursday"
    FRIDAY = "friday"
    SATURDAY = "saturday"
    SUNDAY = "sunday"


class ScheduleBase(BaseModel):
    doctor_id: str
    clinic_id: str
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    start_date: date
    end_date: date
    
    @validator('end_time')
    def validate_time_range(cls, v, values):
        if 'start_time' in values and v <= values['start_time']:
            raise ValueError('end_time must be after start_time')
        return v
    
    @validator('end_date')
    def validate_date_range(cls, v, values):
        if 'start_date' in values and v < values['start_date']:
            raise ValueError('end_date must be on or after start_date')
        return v


class ScheduleCreate(ScheduleBase):
    pass


class ScheduleUpdate(BaseModel):
    clinic_id: Optional[str] = None
    day_of_week: Optional[DayOfWeek] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    is_active: Optional[bool] = None


class ScheduleResponse(ScheduleBase):
    id: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ScheduleValidationRequest(BaseModel):
    doctor_id: str
    clinic_id: str
    day_of_week: DayOfWeek
    start_time: time
    end_time: time
    start_date: date
    end_date: date
    exclude_schedule_id: Optional[str] = None


class ScheduleConflict(BaseModel):
    schedule_id: str
    day_of_week: str
    start_time: time
    end_time: time
    clinic_name: str


class ScheduleValidationResponse(BaseModel):
    is_valid: bool
    conflicts: list[ScheduleConflict] = []
    error_message: Optional[str] = None
