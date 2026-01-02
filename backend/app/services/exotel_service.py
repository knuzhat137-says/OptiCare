import requests
from typing import Optional
from app.config import settings


class ExotelService:
    @staticmethod
    def send_sms(phone_number: str, message: str) -> dict:
        """Send SMS via Exotel API"""
        
        url = f"{settings.EXOTEL_BASE_URL}/Accounts/{settings.EXOTEL_SID}/Sms/send"
        
        auth = (settings.EXOTEL_API_KEY, settings.EXOTEL_API_TOKEN)
        
        data = {
            'From': settings.EXOTEL_SENDER_ID,
            'To': phone_number,
            'Body': message
        }
        
        try:
            response = requests.post(url, auth=auth, data=data, timeout=10)
            response.raise_for_status()
            return {
                "success": True,
                "response": response.json(),
                "status_code": response.status_code
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }
    
    @staticmethod
    def send_whatsapp(phone_number: str, message: str) -> dict:
        """Send WhatsApp message via Exotel API"""
        
        url = f"{settings.EXOTEL_BASE_URL}/Accounts/{settings.EXOTEL_SID}/Messages"
        
        auth = (settings.EXOTEL_API_KEY, settings.EXOTEL_API_TOKEN)
        
        data = {
            'From': settings.EXOTEL_SENDER_ID,
            'To': phone_number,
            'Body': message,
            'Channel': 'whatsapp'
        }
        
        try:
            response = requests.post(url, auth=auth, data=data, timeout=10)
            response.raise_for_status()
            return {
                "success": True,
                "response": response.json(),
                "status_code": response.status_code
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": getattr(e.response, 'status_code', None) if hasattr(e, 'response') else None
            }
    
    @staticmethod
    def log_call(
        call_sid: str,
        caller_phone: str,
        call_status: str,
        webhook_payload: dict
    ) -> dict:
        """Prepare call log data"""
        
        return {
            "call_sid": call_sid,
            "caller_phone": caller_phone,
            "call_status": call_status,
            "webhook_payload": webhook_payload
        }
