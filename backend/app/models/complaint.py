import enum
from datetime import datetime, timezone
from sqlalchemy import Column, Integer, String, Text, Float, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from app.db.base import Base

class ComplaintStatus(str, enum.Enum):
    SUBMITTED = "Submitted"
    OPEN = "Open"
    UNDER_REVIEW = "Under Review"
    IN_PROGRESS = "In Progress"
    ESCALATED = "Escalated"
    RESOLVED = "Resolved"
    CLOSED = "Closed"
    CANCELLED = "Cancelled"

class Complaint(Base):
    __tablename__ = "complaints"

    id = Column(String(50), primary_key=True, index=True) # e.g. CMP-2026-8801 or CMP-0001
    customer_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    customer_record_id = Column(String(50), ForeignKey("customers.id", ondelete="SET NULL"), nullable=True, index=True)
    customer_name = Column(String(255), nullable=False)
    customer_email = Column(String(255), nullable=False)
    order_id = Column(Integer, ForeignKey("orders.id", ondelete="SET NULL"), nullable=True, index=True)
    product_id = Column(String(50), nullable=True)
    product_name = Column(String(255), nullable=True)
    category = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=False) # raw complaint text
    sentiment = Column(String(50), default="Neutral", index=True)
    priority = Column(String(50), default="Medium", index=True)
    status = Column(String(50), default="Submitted", index=True)
    resolution_notes = Column(Text, nullable=True) # official resolution notes
    assigned_to = Column(String(100), default="Unassigned")
    attachment_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False, index=True)
    updated_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc), nullable=False)

    # Aliases for dual schema compatibility
    @property
    def complaint_text(self) -> str:
        return self.description

    @complaint_text.setter
    def complaint_text(self, val: str):
        self.description = val

    @property
    def resolution(self) -> str:
        return self.resolution_notes or ""

    @resolution.setter
    def resolution(self, val: str):
        self.resolution_notes = val

    # Relationships
    customer = relationship("User", back_populates="complaints", foreign_keys=[customer_id])
    customer_record = relationship("Customer", back_populates="complaints", foreign_keys=[customer_record_id])
    order = relationship("Order", back_populates="complaints")
    internal_notes = relationship(
        "InternalNote",
        back_populates="complaint",
        cascade="all, delete-orphan",
        order_by="InternalNote.timestamp.asc()"
    )
    ai_triage = relationship(
        "AiTriagePrediction",
        back_populates="complaint",
        uselist=False,
        cascade="all, delete-orphan"
    )

    @property
    def analysis(self):
        return self.ai_triage
