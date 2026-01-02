from supabase import Client
from datetime import date, time
from typing import List
from app.schemas.appointment import ClinicSuggestion
from app.services.location_service import LocationService


class AppointmentService:
    @staticmethod
    def suggest_nearest_clinics(
        db: Client,
        patient_lat: float,
        patient_lng: float,
        doctor_id: str,
        requested_date: date,
        requested_time: time = None,
        limit: int = 3
    ) -> List[ClinicSuggestion]:
        """
        Suggest nearest clinics based on patient location and doctor's schedule
        """
        
        # Get doctor's active schedules for the requested date
        # First, determine the day of week
        day_of_week = requested_date.strftime("%A").lower()
        
        # Query schedules
        schedules_result = db.table("doctor_schedules")\
            .select("*, clinics(*)")\
            .eq("doctor_id", doctor_id)\
            .eq("day_of_week", day_of_week)\
            .eq("is_active", True)\
            .lte("start_date", str(requested_date))\
            .gte("end_date", str(requested_date))\
            .execute()
        
        if not schedules_result.data:
            return []
        
        suggestions = []
        
        for schedule in schedules_result.data:
            clinic = schedule["clinics"]
            
            if not clinic or not clinic.get("is_active"):
                continue
            
            # Calculate distance
            distance_km = LocationService.calculate_distance(
                patient_lat,
                patient_lng,
                float(clinic["latitude"]),
                float(clinic["longitude"])
            )
            
            # Estimate travel time
            travel_time_mins = LocationService.estimate_travel_time(distance_km)
            
            # Generate time slots (simplified - can be enhanced)
            available_slots = [
                schedule["start_time"],
                # Can add more logic to generate multiple slots
            ]
            
            suggestions.append(ClinicSuggestion(
                clinic_id=clinic["id"],
                clinic_name=clinic["name"],
                clinic_address=clinic["address"],
                latitude=float(clinic["latitude"]),
                longitude=float(clinic["longitude"]),
                distance_km=distance_km,
                travel_time_mins=travel_time_mins,
                schedule_id=schedule["id"],
                available_time_slots=[str(slot) for slot in available_slots]
            ))
        
        # Sort by distance
        suggestions.sort(key=lambda x: x.distance_km)
        
        # Return top N suggestions
        return suggestions[:limit]
    
    @staticmethod
    def create_appointment_notification_message(
        doctor_name: str,
        clinic_name: str,
        clinic_address: str,
        appointment_date: date,
        appointment_time: time,
        google_maps_link: str
    ) -> str:
        """Generate appointment notification message"""
        
        formatted_date = appointment_date.strftime("%d %B %Y")
        formatted_time = appointment_time.strftime("%I:%M %p")
        
        message = f"""Dear Patient,

Your appointment has been confirmed:

Doctor: {doctor_name}
Clinic: {clinic_name}
Address: {clinic_address}
Date: {formatted_date}
Time: {formatted_time}

Directions: {google_maps_link}

Thank you for choosing OptiCare!"""
        
        return message
