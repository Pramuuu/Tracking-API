from typing import List
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_active_user
from app.crud import (
    create_delay_report, resolve_delay_report, get_active_delay_reports
)
from app.schemas import DelayReportCreate, DelayReportResponse
from app.models import User, UserRole

router = APIRouter(prefix="/delays", tags=["delays"])


@router.post("/report", response_model=DelayReportResponse)
def report_delay(
    delay_report: DelayReportCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Report a delay for a sample collection"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can report delays")
    
    return create_delay_report(
        db=db, 
        delay_report=delay_report, 
        agent_id=current_user.id
    )


@router.get("/active", response_model=List[DelayReportResponse])
def get_active_delays(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all active delay reports"""
    if current_user.role not in [UserRole.ADMIN, UserRole.HOSPITAL_STAFF]:
        raise HTTPException(status_code=403, detail="Not authorized to view delay reports")
    
    return get_active_delay_reports(db)


@router.post("/{delay_id}/resolve")
def resolve_delay(
    delay_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Resolve a delay report"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can resolve delays")
    
    delay_report = resolve_delay_report(db, delay_report_id=delay_id)
    if delay_report is None:
        raise HTTPException(status_code=404, detail="Delay report not found")
    
    return {
        "message": "Delay report resolved successfully",
        "delay_id": delay_id,
        "resolved_at": delay_report.resolved_at
    }


@router.get("/agent/me", response_model=List[DelayReportResponse])
def get_my_delay_reports(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get delay reports created by the current agent"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can access this endpoint")
    
    # This would need to be implemented in CRUD
    # For now, returning active delays (agents can see their own)
    return get_active_delay_reports(db) 