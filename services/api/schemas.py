"""
Pydantic schemas for request/response validation
"""
from pydantic import BaseModel, EmailStr
from typing import Optional, Dict, Any
from datetime import datetime
from models import UserRole, AlertTier


class UserCreate(BaseModel):
    email: EmailStr
    password: str
    full_name: str
    role: str = UserRole.PATIENT.value
    phone: Optional[str] = None


class UserResponse(BaseModel):
    id: int
    email: str
    full_name: str
    role: str
    phone: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class EpisodeCreate(BaseModel):
    patient_id: int
    procedure_type: str
    surgery_date: datetime
    surgeon_id: Optional[int] = None
    risk_factors: Optional[Dict[str, Any]] = None


class EpisodeResponse(BaseModel):
    id: int
    patient_id: int
    procedure_type: str
    surgery_date: datetime
    surgeon_id: Optional[int] = None
    risk_factors: Optional[Dict[str, Any]] = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class SubmissionCreate(BaseModel):
    episode_id: int
    temperature: Optional[float] = None
    pain_score: Optional[int] = None
    discharge_text: Optional[str] = None


class SubmissionResponse(BaseModel):
    id: int
    episode_id: int
    captured_at: datetime
    image_uri: str
    temperature: Optional[float] = None
    pain_score: Optional[int] = None
    discharge_text: Optional[str] = None
    status: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class InferenceResultResponse(BaseModel):
    id: int
    submission_id: int
    redness_score: Optional[float] = None
    dehiscence_score: Optional[float] = None
    necrosis_score: Optional[float] = None
    exudate_score: Optional[float] = None
    confidence: float
    overlay_uri: Optional[str] = None
    model_version: str
    features: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class RiskScoreResponse(BaseModel):
    id: int
    submission_id: int
    score: int
    tier: str
    reason_codes: Optional[Dict[str, Any]] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AlertResponse(BaseModel):
    id: int
    episode_id: int
    tier: str
    created_at: datetime
    acknowledged_at: Optional[datetime] = None
    escalated_at: Optional[datetime] = None
    assignee_id: Optional[int] = None
    message: Optional[str] = None
    
    class Config:
        from_attributes = True
