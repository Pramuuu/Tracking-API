from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime
from app.models import SampleStatus, UserRole


# Base schemas
class UserBase(BaseModel):
    email: EmailStr
    username: str
    full_name: str
    role: UserRole


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserResponse(UserBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class HospitalBase(BaseModel):
    name: str
    address: str
    contact_person: str
    contact_phone: str
    contact_email: EmailStr


class HospitalCreate(HospitalBase):
    pass


class HospitalResponse(HospitalBase):
    id: int
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class SampleBase(BaseModel):
    patient_name: str
    sample_type: str
    priority: str = "normal"
    scheduled_pickup_time: datetime
    notes: Optional[str] = None
    hospital_id: int


class SampleCreate(SampleBase):
    pass


class SampleUpdate(BaseModel):
    patient_name: Optional[str] = None
    sample_type: Optional[str] = None
    priority: Optional[str] = None
    scheduled_pickup_time: Optional[datetime] = None
    notes: Optional[str] = None
    status: Optional[SampleStatus] = None


class SampleResponse(SampleBase):
    id: int
    sample_id: str
    status: SampleStatus
    created_by: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    hospital: HospitalResponse
    
    class Config:
        from_attributes = True


class SampleCollectionBase(BaseModel):
    sample_id: int
    notes: Optional[str] = None
    delay_reason: Optional[str] = None


class SampleCollectionCreate(SampleCollectionBase):
    pass


class SampleCollectionUpdate(BaseModel):
    collection_time: Optional[datetime] = None
    delivery_time: Optional[datetime] = None
    notes: Optional[str] = None
    delay_reason: Optional[str] = None


class SampleCollectionResponse(SampleCollectionBase):
    id: int
    agent_id: int
    collection_time: Optional[datetime] = None
    delivery_time: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    sample: SampleResponse
    agent: UserResponse
    
    class Config:
        from_attributes = True


class DelayReportBase(BaseModel):
    sample_id: int
    delay_reason: str
    estimated_delay_hours: int = Field(..., gt=0)


class DelayReportCreate(DelayReportBase):
    pass


class DelayReportResponse(DelayReportBase):
    id: int
    agent_id: int
    reported_at: datetime
    resolved_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# Authentication schemas
class Token(BaseModel):
    access_token: str
    token_type: str


class TokenData(BaseModel):
    username: Optional[str] = None


# Agent-specific schemas
class AgentSamplesResponse(BaseModel):
    samples: List[SampleResponse]
    total_count: int
    pending_count: int
    collected_count: int


# Statistics schemas
class SampleStatistics(BaseModel):
    total_samples: int
    scheduled_samples: int
    collected_samples: int
    delivered_samples: int
    delayed_samples: int
    cancelled_samples: int 