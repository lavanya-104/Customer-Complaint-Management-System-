from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

class NoteCreate(BaseModel):
    text: str
    author: Optional[str] = "Admin User"

class NoteResponse(BaseModel):
    id: str
    author: str
    text: str
    timestamp: datetime

    class Config:
        from_attributes = True

class AiTriageResponse(BaseModel):
    is_simulated: bool = True
    suggested_category: Optional[str] = None
    confidence_score: Optional[float] = 0.85
    sentiment_score: Optional[float] = -0.5
    predicted_priority: Optional[str] = None
    keywords: List[str] = []
    extracted_entities: List[Any] = []
    similar_complaints: List[str] = []
    recommended_resolution: Optional[str] = None
    root_cause_cluster: Optional[str] = None
    summary: Optional[str] = None

class ComplaintBase(BaseModel):
    customer_id: str
    customer_name: str
    customer_email: str
    order_id: Optional[str] = None
    product_id: Optional[str] = None
    product_name: Optional[str] = None
    collection: Optional[str] = None
    complaint_text: str
    category: Optional[str] = "Other"
    sentiment: Optional[str] = "Neutral"
    priority: Optional[str] = "Medium"
    status: Optional[str] = "Open"
    resolution: Optional[str] = ""
    assigned_to: Optional[str] = "Unassigned"

class ComplaintCreate(ComplaintBase):
    pass

class ComplaintUpdate(BaseModel):
    category: Optional[str] = None
    sentiment: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None
    resolution: Optional[str] = None
    assigned_to: Optional[str] = None

class ComplaintResponse(BaseModel):
    id: str
    customer_id: str
    customerId: Optional[str] = None
    customer_name: str
    customerName: Optional[str] = None
    customer_email: str
    customerEmail: Optional[str] = None
    order_id: Optional[str] = None
    orderId: Optional[str] = None
    product_id: Optional[str] = None
    productId: Optional[str] = None
    product_name: Optional[str] = None
    productName: Optional[str] = None
    collection: Optional[str] = None
    product_category: Optional[str] = None
    complaint_text: str
    complaintText: Optional[str] = None
    category: str
    sentiment: str
    priority: str
    status: str
    resolution: str
    assigned_to: str
    assignedTo: Optional[str] = None
    created_at: datetime
    createdTimestamp: Optional[Any] = None
    updated_at: datetime
    updatedTimestamp: Optional[Any] = None
    internal_notes: List[NoteResponse] = []
    internalNotes: Optional[List[NoteResponse]] = None
    ai_triage: Optional[AiTriageResponse] = None
    aiTriage: Optional[AiTriageResponse] = None

    class Config:
        from_attributes = True

class ComplaintListResponse(BaseModel):
    items: List[ComplaintResponse]
    total: int
    page: int
    limit: int
    total_pages: int
