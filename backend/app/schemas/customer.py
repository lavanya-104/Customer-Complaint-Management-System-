from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, ConfigDict, EmailStr

class CustomerBase(BaseModel):
    name: str
    email: EmailStr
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
    user_id: Optional[Any] = None
    created_at: Optional[datetime] = None
    total_complaints: Optional[int] = 0
    resolved_complaints: Optional[int] = 0
    pending_complaints: Optional[int] = 0
    complaints_count: Optional[int] = 0
    complaintsCount: Optional[int] = 0

    model_config = ConfigDict(from_attributes=True, extra="ignore")

class CustomerListResponse(BaseModel):
    items: List[CustomerResponse]
    total: int
