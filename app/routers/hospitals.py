from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_active_user
from app.crud import create_hospital, get_hospital, get_hospitals, get_samples_by_hospital
from app.schemas import HospitalCreate, HospitalResponse
from app.models import User, UserRole

router = APIRouter(prefix="/hospitals", tags=["hospitals"])


@router.post("/", response_model=HospitalResponse)
def create_new_hospital(
    hospital: HospitalCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new hospital"""
    if current_user.role not in [UserRole.ADMIN, UserRole.HOSPITAL_STAFF]:
        raise HTTPException(status_code=403, detail="Not authorized to create hospitals")
    
    return create_hospital(db=db, hospital=hospital)


@router.get("/", response_model=List[HospitalResponse])
def get_all_hospitals(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all hospitals"""
    return get_hospitals(db, skip=skip, limit=limit)


@router.get("/{hospital_id}", response_model=HospitalResponse)
def get_hospital_by_id(
    hospital_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific hospital by ID"""
    hospital = get_hospital(db, hospital_id=hospital_id)
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")
    return hospital


@router.get("/{hospital_id}/samples")
def get_hospital_samples(
    hospital_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all samples for a specific hospital"""
    # Check if hospital exists
    hospital = get_hospital(db, hospital_id=hospital_id)
    if hospital is None:
        raise HTTPException(status_code=404, detail="Hospital not found")
    
    # Check permissions
    if current_user.role not in [UserRole.ADMIN, UserRole.HOSPITAL_STAFF]:
        raise HTTPException(status_code=403, detail="Not authorized to view hospital samples")
    
    samples = get_samples_by_hospital(db, hospital_id=hospital_id)
    return {
        "hospital": hospital,
        "samples": samples,
        "total_samples": len(samples)
    } 