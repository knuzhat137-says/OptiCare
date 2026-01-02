from fastapi import APIRouter, Depends, HTTPException, status
from supabase import Client
from typing import List
from app.database import get_db
from app.schemas.user import UserResponse, UserCreate, UserUpdate
from app.middleware.auth_middleware import get_current_admin
from app.services.auth_service import AuthService

router = APIRouter()


@router.get("/", response_model=List[UserResponse])
async def list_doctors(
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """List all doctors (admin only)"""
    result = db.table("users").select("*").execute()
    return result.data


@router.get("/{doctor_id}", response_model=UserResponse)
async def get_doctor(
    doctor_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Get doctor by ID (admin only)"""
    result = db.table("users").select("*").eq("id", doctor_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    return result.data[0]


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_doctor(
    doctor_data: UserCreate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Create a new doctor (admin only)"""
    
    # Check if email already exists
    existing = db.table("users").select("*").eq("email", doctor_data.email).execute()
    
    if existing.data:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already registered"
        )
    
    # Hash password
    hashed_password = AuthService.get_password_hash(doctor_data.password)
    
    # Create doctor
    doctor_dict = doctor_data.model_dump(exclude={"password"})
    doctor_dict["password_hash"] = hashed_password
    
    result = db.table("users").insert(doctor_dict).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create doctor"
        )
    
    return result.data[0]


@router.put("/{doctor_id}", response_model=UserResponse)
async def update_doctor(
    doctor_id: str,
    doctor_data: UserUpdate,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Update doctor information (admin only)"""
    
    # Check if doctor exists
    existing = db.table("users").select("*").eq("id", doctor_id).execute()
    
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Update doctor
    update_dict = doctor_data.model_dump(exclude_unset=True)
    
    result = db.table("users").update(update_dict).eq("id", doctor_id).execute()
    
    if not result.data:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update doctor"
        )
    
    return result.data[0]


@router.delete("/{doctor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_doctor(
    doctor_id: str,
    db: Client = Depends(get_db),
    current_user: dict = Depends(get_current_admin)
):
    """Delete a doctor (admin only)"""
    
    # Check if doctor exists
    existing = db.table("users").select("*").eq("id", doctor_id).execute()
    
    if not existing.data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Doctor not found"
        )
    
    # Delete doctor
    db.table("users").delete().eq("id", doctor_id).execute()
    
    return None
