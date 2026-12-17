from sqlalchemy import Column, String, Integer, Text, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.db.base import Base

class Customer(Base):
    __tablename__ = "customers"

    id = Column(String, primary_key=True, index=True) # e.g. CUST-1001
    name = Column(String, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    phone = Column(String, nullable=True)
    location = Column(String, nullable=True)
    tier = Column(String, default="Standard") # VIP, Loyalty Gold, Standard
    member_since = Column(String, nullable=True)
    lifetime_orders = Column(Integer, default=1)
    total_spent = Column(String, default="$0.00")
    sentiment_trend = Column(String, default="Neutral")
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc))

    complaints = relationship("Complaint", back_populates="customer", cascade="all, delete-orphan")
