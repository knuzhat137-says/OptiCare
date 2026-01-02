from supabase import Client
from datetime import date, time
from typing import List, Optional
from app.schemas.schedule import ScheduleConflict, ScheduleValidationResponse


class ScheduleService:
    @staticmethod
    def check_schedule_conflicts(
        db: Client,
        doctor_id: str,
        day_of_week: str,
        start_time: time,
        end_time: time,
        start_date: date,
        end_date: date,
        exclude_schedule_id: Optional[str] = None
    ) -> ScheduleValidationResponse:
        """Check for schedule conflicts"""
        
        # Get all active schedules for the doctor
        query = db.table("doctor_schedules")\
            .select("*, clinics(name)")\
            .eq("doctor_id", doctor_id)\
            .eq("is_active", True)
        
        if exclude_schedule_id:
            query = query.neq("id", exclude_schedule_id)
        
        result = query.execute()
        
        conflicts = []
        
        for schedule in result.data:
            # Check if day of week matches
            if schedule["day_of_week"] != day_of_week:
                continue
            
            # Check if date ranges overlap
            schedule_start = schedule["start_date"]
            schedule_end = schedule["end_date"]
            
            if not ScheduleService._dates_overlap(
                start_date, end_date,
                schedule_start, schedule_end
            ):
                continue
            
            # Check if time ranges overlap
            schedule_start_time = schedule["start_time"]
            schedule_end_time = schedule["end_time"]
            
            if ScheduleService._times_overlap(
                start_time, end_time,
                schedule_start_time, schedule_end_time
            ):
                conflicts.append(ScheduleConflict(
                    schedule_id=schedule["id"],
                    day_of_week=schedule["day_of_week"],
                    start_time=schedule_start_time,
                    end_time=schedule_end_time,
                    clinic_name=schedule["clinics"]["name"]
                ))
        
        if conflicts:
            return ScheduleValidationResponse(
                is_valid=False,
                conflicts=conflicts,
                error_message="Schedule conflicts detected. Please adjust the time or date."
            )
        
        return ScheduleValidationResponse(is_valid=True, conflicts=[])
    
    @staticmethod
    def _dates_overlap(start1: date, end1: date, start2: date, end2: date) -> bool:
        """Check if two date ranges overlap"""
        return start1 <= end2 and end1 >= start2
    
    @staticmethod
    def _times_overlap(start1: time, end1: time, start2: time, end2: time) -> bool:
        """Check if two time ranges overlap"""
        return start1 < end2 and end1 > start2
    
    @staticmethod
    def validate_schedule_fields(
        clinic_id: str,
        start_time: time,
        end_time: time,
        start_date: date,
        end_date: date
    ) -> tuple[bool, Optional[str]]:
        """Validate schedule fields"""
        
        if not clinic_id:
            return False, "Clinic is required"
        
        if not start_time or not end_time:
            return False, "Please provide valid start and end times"
        
        if start_time >= end_time:
            return False, "Start time must be before end time"
        
        if not start_date or not end_date:
            return False, "Please provide valid start and end dates"
        
        if start_date > end_date:
            return False, "Start date must be before or equal to end date"
        
        return True, None
