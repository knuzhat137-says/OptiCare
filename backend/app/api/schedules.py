from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import List
from app.database import get_db
from app.schemas.schedule import (
    ScheduleCreate, ScheduleUpdate, ScheduleResponse,
    ScheduleValidationRequest, ScheduleValidationResponse
)
from app.middleware.auth_middleware import get_current_doctor_or_admin, get_current_user
from app.services.schedule_service import ScheduleService

router = APIRouter()


@router.post("/validate", response_model=ScheduleValidationResponse)
async def validate_schedule(
    validation_data: ScheduleValidationRequest,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_doctor_or_admin)
):
    """Validate schedule for conflicts"""
    
    # First validate fields
    is_valid, error_msg = ScheduleService.validate_schedule_fields(
        validation_data.clinic_id,
        validation_data.start_time,
        validation_data.end_time,
        validation_data.start_date,
        validation_data.end_date
    )
    
    if not is_valid:
        return ScheduleValidationResponse(
            is_valid=False,
            conflicts=[],
            error_message=error_msg
        )
    
    # Check for conflicts
    return ScheduleService.check_schedule_conflicts(
        db,
        validation_data.doctor_id,
        validation_data.day_of_week,
        validation_data.start_time,
        validation_data.end_time,
        validation_data.start_date,
        validation_data.end_date,
        validation_data.exclude_schedule_id
    )


@router.get("/doctor/{doctor_id}", response_model=List[ScheduleResponse])
async def get_doctor_schedules(
    doctor_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get all schedules for a doctor"""
    result = db.table("doctor_schedules")\
        .select("*")\
        .eq("doctor_id", doctor_id)\
        .eq("is_active", True)\
        .execute()
    
    return result.data


@router.post("/", response_model=ScheduleResponse, status_code=status.HTTP_201_CREATED)
async def create_schedule(
    schedule_data: ScheduleCreate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_doctor_or_admin)
):
    """Create a new schedule"""
    
    # Validate fields
    is_valid, error_msg = ScheduleService.validate_schedule_fields(
        schedule_data.clinic_id,
        schedule_data.start_time,
        schedule_data.end_time,
        schedule_data.start_date,
        schedule_data.end_date
    )
    
    if not is_valid:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=error_msg
        )
    
    # Check for conflicts
    validation = ScheduleService.check_schedule_conflicts(
        db,
        schedule_data.doctor_id,
        schedule_data.day_of_week,
        schedule_data.start_time,
        schedule_data.end_time,
        schedule_data.start_date,
        schedule_data.end_date
    )
    
    if not validation.is_valid:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=validation.error_message
        )
    
    # Create schedule
    schedule_dict = schedule_data.model_dump()
    
    result = db.table("doctor_schedules").insert(schedule_dict).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create schedule"
        )
    
    return result.data[0]


@router.put("/{schedule_id}", response_model=ScheduleResponse)
async def update_schedule(
    schedule_id: str,
    schedule_data: ScheduleUpdate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_doctor_or_admin)
):
    """Update a schedule (minor edits)"""
    
    # Check if schedule exists
    existing = db.table("doctor_schedules").select("*").eq("id", schedule_id).execute()
    
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schedule not found"
        )
    
    # Update schedule
    update_dict = schedule_data.model_dump(exclude_unset=True)
    
    result = db.table("doctor_schedules").update(update_dict).eq("id", schedule_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update schedule"
        )
    
    return result.data[0]


@router.delete("/{schedule_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_schedule(
    schedule_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_doctor_or_admin)
):
    """Delete a schedule"""
    
    # Soft delete by setting is_active to False
    result = db.table("doctor_schedules")\
        .update({"is_active": False})\
        .eq("id", schedule_id)\
        .execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Schedule not found"
        )
    
    return None
