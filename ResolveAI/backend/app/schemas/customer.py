from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

class CustomerBase(BaseModel):
    name: str
    email: str
    phone: Optional[str] = None
    location: Optional[str] = None
    tier: Optional[str] = "Standard"
    member_since: Optional[str] = None
    lifetime_orders: Optional[int] = 1
    total_spent: Optional[str] = "$0.00"
    sentiment_trend: Optional[str] = "Neutral"
    notes: Optional[str] = None

class CustomerCreate(CustomerBase):
    pass

class CustomerResponse(CustomerBase):
    id: str
    total_complaints: Optional[int] = 0
    resolved_complaints: Optional[int] = 0
    pending_complaints: Optional[int] = 0

    class Config:
        from_attributes = True

class CustomerListResponse(BaseModel):
    items: List[CustomerResponse]
    total: int
