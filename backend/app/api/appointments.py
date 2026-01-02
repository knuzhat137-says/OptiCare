from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import List, Optional
from app.database import get_db
from app.schemas.appointment import (
    AppointmentCreate, AppointmentUpdate, AppointmentResponse,
    ClinicSuggestionRequest, ClinicSuggestionResponse
)
from app.middleware.auth_middleware import get_current_user
from app.services.appointment_service import AppointmentService
from app.services.location_service import LocationService
from app.services.exotel_service import ExotelService

router = APIRouter()


@router.post("/suggest-clinic", response_model=ClinicSuggestionResponse)
async def suggest_clinic(
    request: ClinicSuggestionRequest,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get nearest clinic suggestions for a patient"""
    
    # Validate coordinates
    if not LocationService.validate_coordinates(
        request.patient_latitude,
        request.patient_longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid patient coordinates"
        )
    
    # Get suggestions
    suggestions = AppointmentService.suggest_nearest_clinics(
        db,
        request.patient_latitude,
        request.patient_longitude,
        request.doctor_id,
        request.requested_date,
        request.requested_time
    )
    
    if not suggestions:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No available clinics found for the requested date"
        )
    
    return ClinicSuggestionResponse(
        suggestions=suggestions,
        patient_location={
            "latitude": request.patient_latitude,
            "longitude": request.patient_longitude
        }
    )


@router.get("/", response_model=List[AppointmentResponse])
async def list_appointments(
    doctor_id: Optional[str] = None,
    status_filter: Optional[str] = None,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List appointments with optional filters"""
    
    query = db.table("appointments").select("*")
    
    if doctor_id:
        query = query.eq("doctor_id", doctor_id)
    
    if status_filter:
        query = query.eq("status", status_filter)
    
    result = query.order("appointment_date", desc=True).execute()
    
    return result.data


@router.get("/{appointment_id}", response_model=AppointmentResponse)
async def get_appointment(
    appointment_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get appointment by ID"""
    
    result = db.table("appointments").select("*").eq("id", appointment_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    return result.data[0]


@router.post("/", response_model=AppointmentResponse, status_code=status.HTTP_201_CREATED)
async def create_appointment(
    appointment_data: AppointmentCreate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Create a new appointment"""
    
    # Validate coordinates
    if not LocationService.validate_coordinates(
        appointment_data.patient_latitude,
        appointment_data.patient_longitude
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid patient coordinates"
        )
    
    # Get clinic details
    clinic_result = db.table("clinics").select("*").eq("id", appointment_data.clinic_id).execute()
    
    if not clinic_result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found"
        )
    
    clinic = clinic_result.data[0]
    
    # Get doctor details
    doctor_result = db.table("users").select("*").eq("id", appointment_data.doctor_id).execute()
    
    if not doctor_result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    doctor = doctor_result.data[0]
    
    # Calculate distance
    distance_km = LocationService.calculate_distance(
        appointment_data.patient_latitude,
        appointment_data.patient_longitude,
        float(clinic["latitude"]),
        float(clinic["longitude"])
    )
    
    # Generate Google Maps link
    google_maps_link = LocationService.generate_google_maps_link(
        float(clinic["latitude"]),
        float(clinic["longitude"])
    )
    
    # Create appointment
    appointment_dict = appointment_data.model_dump()
    appointment_dict["distance_km"] = distance_km
    appointment_dict["google_maps_link"] = google_maps_link
    appointment_dict["created_by"] = current_user["id"]
    
    result = db.table("appointments").insert(appointment_dict).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create appointment"
        )
    
    appointment = result.data[0]
    
    # Generate notification message
    message = AppointmentService.create_appointment_notification_message(
        doctor["full_name"],
        clinic["name"],
        clinic["address"],
        appointment_data.appointment_date,
        appointment_data.appointment_time,
        google_maps_link
    )
    
    # Send SMS notification
    sms_response = ExotelService.send_sms(appointment_data.patient_phone, message)
    
    # Log notification
    notification_log = {
        "appointment_id": appointment["id"],
        "phone_number": appointment_data.patient_phone,
        "message_type": "sms",
        "message_content": message,
        "exotel_response": sms_response,
        "status": "sent" if sms_response.get("success") else "failed"
    }
    
    db.table("notification_logs").insert(notification_log).execute()
    
    # Update appointment notification_sent status
    if sms_response.get("success"):
        db.table("appointments").update({"notification_sent": True}).eq("id", appointment["id"]).execute()
    
    return appointment


@router.put("/{appointment_id}", response_model=AppointmentResponse)
async def update_appointment(
    appointment_id: str,
    appointment_data: AppointmentUpdate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Update appointment"""
    
    # Check if appointment exists
    existing = db.table("appointments").select("*").eq("id", appointment_id).execute()
    
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    # Update appointment
    update_dict = appointment_data.model_dump(exclude_unset=True)
    
    result = db.table("appointments").update(update_dict).eq("id", appointment_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update appointment"
        )
    
    return result.data[0]


@router.delete("/{appointment_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_appointment(
    appointment_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Cancel an appointment"""
    
    result = db.table("appointments")\
        .update({"status": "cancelled"})\
        .eq("id", appointment_id)\
        .execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Appointment not found"
        )
    
    return None
