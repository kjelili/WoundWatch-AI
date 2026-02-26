"""
Database models (shared with API)
"""
from sqlalchemy import Column, Integer, String, DateTime, Float, Text, ForeignKey, JSON, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Episode(Base):
    __tablename__ = "episodes"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    procedure_type = Column(String, nullable=False)
    surgery_date = Column(DateTime(timezone=True), nullable=False)
    surgeon_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    risk_factors = Column(JSON, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Submission(Base):
    __tablename__ = "submissions"
    
    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    captured_at = Column(DateTime(timezone=True), server_default=func.now())
    image_uri = Column(String, nullable=False)
    temperature = Column(Float, nullable=True)
    pain_score = Column(Integer, nullable=True)
    discharge_text = Column(Text, nullable=True)
    status = Column(String, default="pending")
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class InferenceResult(Base):
    __tablename__ = "inference_results"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), unique=True, nullable=False)
    redness_score = Column(Float, nullable=True)
    dehiscence_score = Column(Float, nullable=True)
    necrosis_score = Column(Float, nullable=True)
    exudate_score = Column(Float, nullable=True)
    confidence = Column(Float, nullable=False)
    overlay_uri = Column(String, nullable=True)
    model_version = Column(String, nullable=False)
    features = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class RiskScore(Base):
    __tablename__ = "risk_scores"
    
    id = Column(Integer, primary_key=True, index=True)
    submission_id = Column(Integer, ForeignKey("submissions.id"), unique=True, nullable=False)
    score = Column(Integer, nullable=False)
    tier = Column(String, nullable=False)
    reason_codes = Column(JSON, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Alert(Base):
    __tablename__ = "alerts"
    
    id = Column(Integer, primary_key=True, index=True)
    episode_id = Column(Integer, ForeignKey("episodes.id"), nullable=False)
    tier = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    acknowledged_at = Column(DateTime(timezone=True), nullable=True)
    escalated_at = Column(DateTime(timezone=True), nullable=True)
    assignee_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    message = Column(Text, nullable=True)
