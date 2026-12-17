from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class AiTriagePrediction(Base):
    __tablename__ = "ai_triage_predictions"

    id = Column(String(50), primary_key=True, index=True)
    complaint_id = Column(String(50), ForeignKey("complaints.id", ondelete="CASCADE"), unique=True, nullable=False, index=True)
    is_simulated = Column(Boolean, default=True, nullable=False)
    suggested_category = Column(String(100), nullable=True)
    confidence_score = Column(Float, default=0.88, nullable=True)
    sentiment = Column(String(50), default="Neutral", nullable=False)
    sentiment_score = Column(Float, default=-0.4, nullable=True)
    predicted_priority = Column(String(50), nullable=True)
    keywords_json = Column(Text, default="[]", nullable=False)
    entities_json = Column(Text, default="[]", nullable=False)
    similar_complaints_json = Column(Text, default="[]", nullable=False)
    recommended_resolution = Column(Text, nullable=True)
    root_cause_cluster = Column(String(255), nullable=True)
    summary = Column(Text, nullable=True)
    model_version = Column(String(50), default="v1.0-rules", nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    complaint = relationship("Complaint", back_populates="ai_triage")

    # Compatibility properties for ComplaintAnalysis
    @property
    def predicted_category(self) -> str:
        return self.suggested_category or "Other"

    @property
    def confidence(self) -> float:
        return self.confidence_score or 0.85

# Backward compatibility alias
ComplaintAnalysis = AiTriagePrediction
