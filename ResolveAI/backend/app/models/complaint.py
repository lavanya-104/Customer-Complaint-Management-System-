import json
from sqlalchemy import Column, String, Integer, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.base import Base

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(String, primary_key=True, index=True) # e.g. CMP-2026-8801
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False, index=True)
    customer_name = Column(String, nullable=False)
    customer_email = Column(String, nullable=False)
    order_id = Column(String, nullable=True)
    product_id = Column(String, nullable=True)
    product_name = Column(String, nullable=True)
    collection = Column(String, nullable=True)
    complaint_text = Column(Text, nullable=False)
    category = Column(String, index=True, default="Other")
    sentiment = Column(String, index=True, default="Neutral")
    priority = Column(String, index=True, default="Medium")
    status = Column(String, index=True, default="Open")
    resolution = Column(Text, default="")
    assigned_to = Column(String, default="Unassigned")
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    customer = relationship("Customer", back_populates="complaints")
    internal_notes = relationship("InternalNote", back_populates="complaint", cascade="all, delete-orphan", order_by="InternalNote.timestamp.asc()")
    ai_triage = relationship("AiTriagePrediction", back_populates="complaint", uselist=False, cascade="all, delete-orphan")


class InternalNote(Base):
    __tablename__ = "internal_notes"

    id = Column(String, primary_key=True, index=True)
    complaint_id = Column(String, ForeignKey("complaints.id"), nullable=False, index=True)
    author = Column(String, nullable=False)
    text = Column(Text, nullable=False)
    timestamp = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    complaint = relationship("Complaint", back_populates="internal_notes")


class AiTriagePrediction(Base):
    __tablename__ = "ai_triage_predictions"

    id = Column(String, primary_key=True, index=True)
    complaint_id = Column(String, ForeignKey("complaints.id"), nullable=False, unique=True, index=True)
    is_simulated = Column(Boolean, default=True) # Clearly distinguish simulated vs real model
    suggested_category = Column(String, nullable=True)
    confidence_score = Column(Float, default=0.85)
    sentiment_score = Column(Float, default=-0.5)
    predicted_priority = Column(String, nullable=True)
    keywords_json = Column(Text, default="[]")
    entities_json = Column(Text, default="[]")
    similar_complaints_json = Column(Text, default="[]")
    recommended_resolution = Column(Text, nullable=True)
    root_cause_cluster = Column(String, nullable=True)
    summary = Column(Text, nullable=True)

    complaint = relationship("Complaint", back_populates="ai_triage")
