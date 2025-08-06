from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.auth import get_current_active_user
from app.crud import (
    mark_sample_collected, mark_sample_delivered, get_collection_by_sample,
    get_agent_collections, create_sample_collection
)
from app.schemas import (
    SampleCollectionCreate, SampleCollectionResponse, SampleCollectionUpdate
)
from app.models import User, UserRole

router = APIRouter(prefix="/collections", tags=["collections"])


@router.post("/mark-collected")
def mark_sample_as_collected(
    sample_id: int,
    notes: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark a sample as collected by an agent"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can mark samples as collected")
    
    collection = mark_sample_collected(
        db=db, 
        sample_id=sample_id, 
        agent_id=current_user.id, 
        notes=notes
    )
    
    return {
        "message": "Sample marked as collected successfully",
        "collection_id": collection.id,
        "sample_id": sample_id,
        "collection_time": collection.collection_time
    }


@router.post("/mark-delivered")
def mark_sample_as_delivered(
    sample_id: int,
    notes: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Mark a sample as delivered to the lab"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can mark samples as delivered")
    
    collection = mark_sample_delivered(
        db=db, 
        sample_id=sample_id, 
        agent_id=current_user.id, 
        notes=notes
    )
    
    return {
        "message": "Sample marked as delivered successfully",
        "collection_id": collection.id,
        "sample_id": sample_id,
        "delivery_time": collection.delivery_time
    }


@router.get("/sample/{sample_id}", response_model=SampleCollectionResponse)
def get_sample_collection(
    sample_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get collection details for a specific sample"""
    collection = get_collection_by_sample(db, sample_id=sample_id)
    if collection is None:
        raise HTTPException(status_code=404, detail="Collection record not found")
    
    # Check if user has permission to view this collection
    if current_user.role != UserRole.ADMIN and collection.agent_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized to view this collection")
    
    return collection


@router.get("/agent/me", response_model=List[SampleCollectionResponse])
def get_my_collections(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get collections for the currently authenticated agent"""
    if current_user.role != UserRole.AGENT:
        raise HTTPException(status_code=403, detail="Only agents can access this endpoint")
    
    return get_agent_collections(db, agent_id=current_user.id, skip=skip, limit=limit)


@router.get("/agent/{agent_id}", response_model=List[SampleCollectionResponse])
def get_agent_collections_endpoint(
    agent_id: int,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Get collections for a specific agent (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can view other agent's collections")
    
    return get_agent_collections(db, agent_id=agent_id, skip=skip, limit=limit)


@router.post("/", response_model=SampleCollectionResponse)
def create_collection_record(
    collection: SampleCollectionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """Create a new collection record (admin only)"""
    if current_user.role != UserRole.ADMIN:
        raise HTTPException(status_code=403, detail="Only admins can create collection records")
    
    return create_sample_collection(db=db, collection=collection, agent_id=collection.agent_id) 