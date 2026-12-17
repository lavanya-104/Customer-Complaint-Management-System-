from datetime import datetime, timezone
from sqlalchemy import Column, String, Integer, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(String(50), primary_key=True, index=True) # e.g. CUST-1001
    user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    name = Column(String(100), index=True, nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(50), nullable=True)
    location = Column(String(100), nullable=True)
    tier = Column(String(50), default="Standard")
    member_since = Column(String(50), nullable=True)
    lifetime_orders = Column(Integer, default=1)
    total_spent = Column(String(50), default="$0.00")
    sentiment_trend = Column(String(50), default="Neutral")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    user = relationship("User", back_populates="customer_profile")
    complaints = relationship("Complaint", back_populates="customer_record", foreign_keys="Complaint.customer_record_id")
