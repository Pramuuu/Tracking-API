from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text, Enum, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base
import enum
from datetime import datetime


class SampleStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    IN_TRANSIT = "in_transit"
    COLLECTED = "collected"
    DELIVERED = "delivered"
    DELAYED = "delayed"
    CANCELLED = "cancelled"


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    AGENT = "agent"
    HOSPITAL_STAFF = "hospital_staff"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False)  # Changed from Enum to String for SQLite
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    agent_collections = relationship("SampleCollection", back_populates="agent")
    hospital_samples = relationship("Sample", back_populates="hospital")


class Hospital(Base):
    __tablename__ = "hospitals"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    address = Column(Text, nullable=False)
    contact_person = Column(String, nullable=False)
    contact_phone = Column(String, nullable=False)
    contact_email = Column(String, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    samples = relationship("Sample", back_populates="hospital")


class Sample(Base):
    __tablename__ = "samples"
    
    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(String, unique=True, index=True, nullable=False)
    patient_name = Column(String, nullable=False)
    sample_type = Column(String, nullable=False)
    priority = Column(String, default="normal")  # low, normal, high, urgent
    status = Column(String, default=SampleStatus.SCHEDULED)  # Changed from Enum to String
    scheduled_pickup_time = Column(DateTime, nullable=False)
    notes = Column(Text)
    hospital_id = Column(Integer, ForeignKey("hospitals.id"), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    hospital = relationship("Hospital", back_populates="samples")
    collections = relationship("SampleCollection", back_populates="sample")


class SampleCollection(Base):
    __tablename__ = "sample_collections"
    
    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    collection_time = Column(DateTime)
    delivery_time = Column(DateTime)
    notes = Column(Text)
    delay_reason = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    sample = relationship("Sample", back_populates="collections")
    agent = relationship("User", back_populates="agent_collections")


class DelayReport(Base):
    __tablename__ = "delay_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    sample_id = Column(Integer, ForeignKey("samples.id"), nullable=False)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    delay_reason = Column(Text, nullable=False)
    estimated_delay_hours = Column(Integer, nullable=False)
    reported_at = Column(DateTime, default=datetime.utcnow)
    resolved_at = Column(DateTime)
    
    # Relationships
    sample = relationship("Sample")
    agent = relationship("User") 