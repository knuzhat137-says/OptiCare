from fastapi import APIRouter, Depends, Request, HTTPException, status
from supabase import Client
from app.database import get_db
from app.services.exotel_service import ExotelService

router = APIRouter()


@router.post("/incoming-call")
async def handle_incoming_call(request: Request, db: Client = Depends(get_db)):
    """
    Webhook handler for incoming Exotel calls
    Exotel will POST call data to this endpoint
    """
    
    try:
        # Get webhook payload
        payload = await request.json() if request.headers.get("content-type") == "application/json" else await request.form()
        
        # Extract call details
        call_sid = payload.get("CallSid") or payload.get("call_sid")
        caller_phone = payload.get("From") or payload.get("from")
        call_status = payload.get("CallStatus") or payload.get("status")
        
        if not call_sid or not caller_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing required call information"
            )
        
        # Log the call
        call_log = ExotelService.log_call(
            call_sid=call_sid,
            caller_phone=caller_phone,
            call_status=call_status,
            webhook_payload=dict(payload)
        )
        
        # Insert into database
        result = db.table("exotel_call_logs").insert(call_log).execute()
        
        return {
            "success": True,
            "message": "Call logged successfully",
            "call_sid": call_sid,
            "caller_phone": caller_phone
        }
    
    except Exception as e:
        # Log error but don't fail the webhook
        print(f"Error processing incoming call: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.post("/call-status")
async def handle_call_status(request: Request, db: Client = Depends(get_db)):
    """
    Webhook handler for call status updates from Exotel
    """
    
    try:
        # Get webhook payload
        payload = await request.json() if request.headers.get("content-type") == "application/json" else await request.form()
        
        call_sid = payload.get("CallSid") or payload.get("call_sid")
        call_status = payload.get("CallStatus") or payload.get("status")
        call_duration = payload.get("Duration") or payload.get("duration")
        
        if not call_sid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Missing call SID"
            )
        
        # Update call log
        update_data = {
            "call_status": call_status,
            "call_duration": int(call_duration) if call_duration else None,
            "webhook_payload": dict(payload)
        }
        
        result = db.table("exotel_call_logs")\
            .update(update_data)\
            .eq("call_sid", call_sid)\
            .execute()
        
        return {
            "success": True,
            "message": "Call status updated",
            "call_sid": call_sid
        }
    
    except Exception as e:
        print(f"Error updating call status: {str(e)}")
        return {
            "success": False,
            "error": str(e)
        }


@router.get("/test-sms")
async def test_sms(phone: str, message: str = "Test message from OptiCare AI"):
    """Test endpoint for sending SMS (for development only)"""
    
    result = ExotelService.send_sms(phone, message)
    
    return result


@router.get("/test-whatsapp")
async def test_whatsapp(phone: str, message: str = "Test WhatsApp from OptiCare AI"):
    """Test endpoint for sending WhatsApp (for development only)"""
    
    result = ExotelService.send_whatsapp(phone, message)
    
    return result
