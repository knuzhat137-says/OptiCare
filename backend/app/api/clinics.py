from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import List
from app.database import get_db
from app.schemas.clinic import ClinicCreate, ClinicUpdate, ClinicResponse
from app.middleware.auth_middleware import get_current_admin, get_current_user

router = APIRouter()


@router.get("/", response_model=List[ClinicResponse])
async def list_clinics(
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """List all clinics"""
    result = db.table("clinics").select("*").eq("is_active", True).execute()
    return result.data


@router.get("/{clinic_id}", response_model=ClinicResponse)
async def get_clinic(
    clinic_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_user)
):
    """Get clinic by ID"""
    result = db.table("clinics").select("*").eq("id", clinic_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found"
        )
    
    return result.data[0]


@router.post("/", response_model=ClinicResponse, status_code=status.HTTP_201_CREATED)
async def create_clinic(
    clinic_data: ClinicCreate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Create a new clinic (admin only)"""
    
    clinic_dict = clinic_data.model_dump()
    
    result = db.table("clinics").insert(clinic_dict).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create clinic"
        )
    
    return result.data[0]


@router.put("/{clinic_id}", response_model=ClinicResponse)
async def update_clinic(
    clinic_id: str,
    clinic_data: ClinicUpdate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Update clinic information (admin only)"""
    
    # Check if clinic exists
    existing = db.table("clinics").select("*").eq("id", clinic_id).execute()
    
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found"
        )
    
    # Update clinic
    update_dict = clinic_data.model_dump(exclude_unset=True)
    
    result = db.table("clinics").update(update_dict).eq("id", clinic_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update clinic"
        )
    
    return result.data[0]


@router.delete("/{clinic_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_clinic(
    clinic_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Delete a clinic (admin only)"""
    
    # Soft delete by setting is_active to False
    result = db.table("clinics").update({"is_active": False}).eq("id", clinic_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Clinic not found"
        )
    
    return None
