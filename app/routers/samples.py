from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_active_user
from app.crud import (
    create_sample, get_sample, get_samples, get_samples_for_agent,
    update_sample_status, get_sample_statistics, get_agent_statistics
)
from app.schemas import (
    SampleCreate, SampleResponse, SampleUpdate, AgentSamplesResponse,
    SampleStatistics
)
from app.models import User, SampleStatus, UserRole

router = APIRouter(prefix="/samples", tags=["samples"])


@router.post("/", response_model=SampleResponse)
def add_new_sample(
    sample: SampleCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Add a new sample for collection"""
    return create_sample(db=db, sample=sample, created_by=current_user.id)


@router.get("/", response_model=List[SampleResponse])
def get_all_samples(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    status: Optional[SampleStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get all samples with optional filtering by status"""
    samples = get_samples(db, skip=skip, limit=limit)
    if status:
        samples = [s for s in samples if s.status == status]
    return samples


@router.get("/{sample_id}", response_model=SampleResponse)
def get_sample_by_id(
    sample_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get a specific sample by ID"""
    sample = get_sample(db, sample_id=sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return sample


@router.put("/{sample_id}", response_model=SampleResponse)
def update_sample(
    sample_id: int,
    sample_update: SampleUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update sample information"""
    sample = get_sample(db, sample_id=sample_id)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    
    # Update fields
    update_data = sample_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(sample, field, value)
    
    db.commit()
    db.refresh(sample)
    return sample


@router.put("/{sample_id}/status")
def update_sample_status_endpoint(
    sample_id: int,
    status: SampleStatus,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Update sample status"""
    sample = update_sample_status(db, sample_id=sample_id, status=status)
    if sample is None:
        raise HTTPException(status_code=404, detail="Sample not found")
    return {"message": f"Sample status updated to {status}", "sample_id": sample_id}


@router.get("/agent/{agent_id}", response_model=AgentSamplesResponse)
def get_samples_for_agent_endpoint(
    agent_id: int,
    status: Optional[SampleStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Fetch samples assigned to a specific agent"""
    # Verify the current user is the agent or an admin
    if current_user.role != UserRole.ADMIN and current_user.id != agent_id:
        raise HTTPException(status_code=403, detail="Not authorized to view other agent's samples")
    
    samples = get_samples_for_agent(db, agent_id=agent_id, status=status)
    
    # Calculate counts
    total_count = len(samples)
    pending_count = len([s for s in samples if s.status in [SampleStatus.SCHEDULED, SampleStatus.IN_TRANSIT]])
    collected_count = len([s for s in samples if s.status == SampleStatus.COLLECTED])
    
    return AgentSamplesResponse(
        samples=samples,
        total_count=total_count,
        pending_count=pending_count,
        collected_count=collected_count
    )


@router.get("/agent/me/samples", response_model=AgentSamplesResponse)
def get_my_samples(
    status: Optional[SampleStatus] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Fetch samples for the currently authenticated agent"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can access this endpoint")
    
    samples = get_samples_for_agent(db, agent_id=current_user.id, status=status)
    
    # Calculate counts
    total_count = len(samples)
    pending_count = len([s for s in samples if s.status in [SampleStatus.SCHEDULED, SampleStatus.IN_TRANSIT]])
    collected_count = len([s for s in samples if s.status == SampleStatus.COLLECTED])
    
    return AgentSamplesResponse(
        samples=samples,
        total_count=total_count,
        pending_count=pending_count,
        collected_count=collected_count
    )


@router.get("/statistics/overview", response_model=SampleStatistics)
def get_sample_statistics_endpoint(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get overall sample statistics"""
    if current_user.role not in [UserRole.ADMIN, UserRole.HOSPITAL_STAFF]:
        raise HTTPException(status_code=403, detail="Not authorized to view statistics")
    
    return get_sample_statistics(db)


@router.get("/agent/me/statistics")
def get_my_agent_statistics(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get statistics for the currently authenticated agent"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can access this endpoint")
    
    return get_agent_statistics(db, agent_id=current_user.id) 