"""
SQLAlchemy database models
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON, Boolean, Enum
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import enum
from database import Base


class UserRole(str, enum.Enum):
    PATIENT = "patient"
    NURSE = "nurse"
    SURGEON = "surgeon"
    ADMIN = "admin"


class AlertTier(str, enum.Enum):
    GREEN = "green"
    AMBER = "amber"
    RED = "red"


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    full_name = Column(String, nullable=False)
    role = Column(String, nullable=False, default=UserRole.PATIENT.value)
    phone = Column(String, nullable=True)
    org_id = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    episodes_as_patient = relationship("Episode", foreign_keys="Episode.patient_id", back_populates="patient")
    episodes_as_surgeon = relationship("Episode", foreign_keys="Episode.surgeon_id", back_populates="surgeon")


class Episode(Base):
    __tablename__ = "episodes"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    procedure_type = Column(String, nullable=False)
    surgery_date = Column(DateTime(timezone=True), nullable=False)
    surgeon_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    risk_factors = Column(JSON, nullable=True)  # e.g., {"diabetes": true, "obesity": true}
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relationships
    patient = relationship("User", foreign_keys=[patient_id], back_populates="episodes_as_patient")
    surgeon = relationship("User", foreign_keys=[surgeon_id], back_populates="episodes_as_surgeon")
    submissions = relationship("Submission", back_populates="episode", cascade="all, delete-orphan")


class Submission(Base):
    __tablename__ = "submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())
    image_uri = Column(String, nullable=False)
    temperature = Column(Float, nullable=True)
    pain_score = Column(Integer, nullable=True)  # 0-10
    discharge_text = Column(Text, nullable=True)
    status = Column(String, default="pending")  # pending, processed, error
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    episode = relationship("Episode", back_populates="submissions")
    inference_result = relationship("InferenceResult", back_populates="submission", uselist=False)
    risk_score = relationship("RiskScore", back_populates="submission", uselist=False)


class InferenceResult(Base):
    __tablename__ = "inference_results"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), unique=True, nullable=False)
    redness_score = Column(Float, nullable=True)  # 0-1
    dehiscence_score = Column(Float, nullable=True)  # 0-1
    necrosis_score = Column(Float, nullable=True)  # 0-1
    exudate_score = Column(Float, nullable=True)  # 0-1
    confidence = Column(Float, nullable=False)  # 0-1
    overlay_uri = Column(String, nullable=True)  # Heatmap overlay image
    model_version = Column(String, nullable=False)
    features = Column(JSON, nullable=True)  # Additional extracted features
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    submission = relationship("Submission", back_populates="inference_result")


class RiskScore(Base):
    __tablename__ = "risk_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), unique=True, nullable=False)
    score = Column(Integer, nullable=False)  # 0-100
    tier = Column(String, nullable=False)  # green, amber, red
    reason_codes = Column(JSON, nullable=True)  # List of reason codes
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relationships
    submission = relationship("Submission", back_populates="risk_score")


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    tier = Column(String, nullable=False)  # amber, red
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    escalated_at = Column(DateTime(timezone=True), nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    message = Column(Text, nullable=True)
    
    # Relationships
    episode = relationship("Episode")
    assignee = relationship("User", foreign_keys=[assignee_id])
