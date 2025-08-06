from sqlalchemy.orm import Session
from sqlalchemy import and_, func
from typing import List, Optional
from datetime import datetime, timedelta
import uuid
from app.models import User, Hospital, Sample, SampleCollection, DelayReport, SampleStatus, UserRole
from app.schemas import UserCreate, HospitalCreate, SampleCreate, SampleCollectionCreate, DelayReportCreate


# User CRUD operations
def create_user(db: Session, user: UserCreate) -> User:
    from app.auth import get_password_hash
    hashed_password = get_password_hash(user.password)
    db_user = User(
        email=user.email,
        username=user.username,
        hashed_password=hashed_password,
        full_name=user.full_name,
        role=user.role
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_user_by_username(db: Session, username: str) -> Optional[User]:
    return db.query(User).filter(User.username == username).first()


def get_user_by_email(db: Session, email: str) -> Optional[User]:
    return db.query(User).filter(User.email == email).first()


def get_users(db: Session, skip: int = 0, limit: int = 100) -> List[User]:
    return db.query(User).offset(skip).limit(limit).all()


def get_agents(db: Session) -> List[User]:
    return db.query(User).filter(User.role == UserRole.AGENT, User.is_active == True).all()


# Hospital CRUD operations
def create_hospital(db: Session, hospital: HospitalCreate) -> Hospital:
    db_hospital = Hospital(**hospital.dict())
    db.add(db_hospital)
    db.commit()
    db.refresh(db_hospital)
    return db_hospital


def get_hospital(db: Session, hospital_id: int) -> Optional[Hospital]:
    return db.query(Hospital).filter(Hospital.id == hospital_id).first()


def get_hospitals(db: Session, skip: int = 0, limit: int = 100) -> List[Hospital]:
    return db.query(Hospital).filter(Hospital.is_active == True).offset(skip).limit(limit).all()


# Sample CRUD operations
def generate_sample_id() -> str:
    return f"SMP-{datetime.now().strftime('%Y%m%d')}-{str(uuid.uuid4())[:8].upper()}"


def create_sample(db: Session, sample: SampleCreate, created_by: int) -> Sample:
    sample_id = generate_sample_id()
    db_sample = Sample(
        sample_id=sample_id,
        **sample.dict(),
        created_by=created_by
    )
    db.add(db_sample)
    db.commit()
    db.refresh(db_sample)
    return db_sample


def get_sample(db: Session, sample_id: int) -> Optional[Sample]:
    return db.query(Sample).filter(Sample.id == sample_id).first()


def get_sample_by_sample_id(db: Session, sample_id: str) -> Optional[Sample]:
    return db.query(Sample).filter(Sample.sample_id == sample_id).first()


def get_samples(db: Session, skip: int = 0, limit: int = 100) -> List[Sample]:
    return db.query(Sample).offset(skip).limit(limit).all()


def update_sample_status(db: Session, sample_id: int, status: SampleStatus) -> Optional[Sample]:
    db_sample = get_sample(db, sample_id)
    if db_sample:
        db_sample.status = status
        db.commit()
        db.refresh(db_sample)
    return db_sample


def get_samples_for_agent(db: Session, agent_id: int, status: Optional[SampleStatus] = None) -> List[Sample]:
    query = db.query(Sample).filter(Sample.status != SampleStatus.DELIVERED)
    
    if status:
        query = query.filter(Sample.status == status)
    
    return query.all()


def get_samples_by_hospital(db: Session, hospital_id: int) -> List[Sample]:
    return db.query(Sample).filter(Sample.hospital_id == hospital_id).all()


# Sample Collection CRUD operations
def create_sample_collection(db: Session, collection: SampleCollectionCreate, agent_id: int) -> SampleCollection:
    db_collection = SampleCollection(
        **collection.dict(),
        agent_id=agent_id
    )
    db.add(db_collection)
    db.commit()
    db.refresh(db_collection)
    return db_collection


def mark_sample_collected(db: Session, sample_id: int, agent_id: int, notes: Optional[str] = None) -> SampleCollection:
    # Create collection record
    collection = SampleCollection(
        sample_id=sample_id,
        agent_id=agent_id,
        collection_time=datetime.utcnow(),
        notes=notes
    )
    db.add(collection)
    
    # Update sample status
    sample = get_sample(db, sample_id)
    if sample:
        sample.status = SampleStatus.COLLECTED
    
    db.commit()
    db.refresh(collection)
    return collection


def mark_sample_delivered(db: Session, sample_id: int, agent_id: int, notes: Optional[str] = None) -> SampleCollection:
    # Find existing collection record
    collection = db.query(SampleCollection).filter(
        and_(SampleCollection.sample_id == sample_id, SampleCollection.agent_id == agent_id)
    ).first()
    
    if collection:
        collection.delivery_time = datetime.utcnow()
        if notes:
            collection.notes = notes
    else:
        # Create new collection record if none exists
        collection = SampleCollection(
            sample_id=sample_id,
            agent_id=agent_id,
            delivery_time=datetime.utcnow(),
            notes=notes
        )
        db.add(collection)
    
    # Update sample status
    sample = get_sample(db, sample_id)
    if sample:
        sample.status = SampleStatus.DELIVERED
    
    db.commit()
    db.refresh(collection)
    return collection


def get_collection_by_sample(db: Session, sample_id: int) -> Optional[SampleCollection]:
    return db.query(SampleCollection).filter(SampleCollection.sample_id == sample_id).first()


def get_agent_collections(db: Session, agent_id: int, skip: int = 0, limit: int = 100) -> List[SampleCollection]:
    return db.query(SampleCollection).filter(
        SampleCollection.agent_id == agent_id
    ).offset(skip).limit(limit).all()


# Delay Report CRUD operations
def create_delay_report(db: Session, delay_report: DelayReportCreate, agent_id: int) -> DelayReport:
    db_delay_report = DelayReport(
        **delay_report.dict(),
        agent_id=agent_id
    )
    db.add(db_delay_report)
    
    # Update sample status to delayed
    sample = get_sample(db, delay_report.sample_id)
    if sample:
        sample.status = SampleStatus.DELAYED
    
    db.commit()
    db.refresh(db_delay_report)
    return db_delay_report


def resolve_delay_report(db: Session, delay_report_id: int) -> Optional[DelayReport]:
    db_delay_report = db.query(DelayReport).filter(DelayReport.id == delay_report_id).first()
    if db_delay_report:
        db_delay_report.resolved_at = datetime.utcnow()
        db.commit()
        db.refresh(db_delay_report)
    return db_delay_report


def get_active_delay_reports(db: Session) -> List[DelayReport]:
    return db.query(DelayReport).filter(DelayReport.resolved_at.is_(None)).all()


# Statistics
def get_sample_statistics(db: Session) -> dict:
    total = db.query(Sample).count()
    scheduled = db.query(Sample).filter(Sample.status == SampleStatus.SCHEDULED).count()
    collected = db.query(Sample).filter(Sample.status == SampleStatus.COLLECTED).count()
    delivered = db.query(Sample).filter(Sample.status == SampleStatus.DELIVERED).count()
    delayed = db.query(Sample).filter(Sample.status == SampleStatus.DELAYED).count()
    cancelled = db.query(Sample).filter(Sample.status == SampleStatus.CANCELLED).count()
    
    return {
        "total_samples": total,
        "scheduled_samples": scheduled,
        "collected_samples": collected,
        "delivered_samples": delivered,
        "delayed_samples": delayed,
        "cancelled_samples": cancelled
    }


def get_agent_statistics(db: Session, agent_id: int) -> dict:
    total_collections = db.query(SampleCollection).filter(SampleCollection.agent_id == agent_id).count()
    today_collections = db.query(SampleCollection).filter(
        and_(
            SampleCollection.agent_id == agent_id,
            func.date(SampleCollection.collection_time) == func.date(datetime.utcnow())
        )
    ).count()
    
    return {
        "total_collections": total_collections,
        "today_collections": today_collections
    } 