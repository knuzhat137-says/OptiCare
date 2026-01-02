from geopy.distance import geodesic
from typing import Tuple
import math


class LocationService:
    @staticmethod
    def calculate_distance(
        lat1: float,
        lon1: float,
        lat2: float,
        lon2: float
    ) -> float:
        """
        Calculate distance between two coordinates in kilometers
        using the Haversine formula via geopy
        """
        point1 = (lat1, lon1)
        point2 = (lat2, lon2)
        
        distance_km = geodesic(point1, point2).kilometers
        
        return round(distance_km, 2)
    
    @staticmethod
    def estimate_travel_time(distance_km: float, avg_speed_kmh: float = 30) -> int:
        """
        Estimate travel time in minutes
        Default average speed is 30 km/h (typical city traffic)
        """
        if distance_km <= 0:
            return 0
        
        time_hours = distance_km / avg_speed_kmh
        time_minutes = time_hours * 60
        
        return math.ceil(time_minutes)
    
    @staticmethod
    def generate_google_maps_link(latitude: float, longitude: float) -> str:
        """Generate Google Maps directions link"""
        return f"https://www.google.com/maps/dir/?api=1&destination={latitude},{longitude}"
    
    @staticmethod
    def validate_coordinates(latitude: float, longitude: float) -> bool:
        """Validate latitude and longitude"""
        if not (-90 <= latitude <= 90):
            return False
        if not (-180 <= longitude <= 180):
            return False
        return True
