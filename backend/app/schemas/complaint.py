from datetime import datetime
from typing import Optional, List, Dict, Any, Union
from pydantic import BaseModel, ConfigDict, Field, model_validator

class NoteCreate(BaseModel):
    text: Optional[str] = None
    note: Optional[str] = None
    author: Optional[str] = "Admin User"

    model_config = ConfigDict(extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def resolve_text(cls, data):
        if isinstance(data, dict):
            val = data.get("text") or data.get("note") or data.get("content")
            data["text"] = val
            data["note"] = val
        return data

    @property
    def resolved_text(self) -> str:
        t = self.text or self.note
        if not t or not t.strip():
            raise ValueError("Note text cannot be empty.")
        return t.strip()

class NoteResponse(BaseModel):
    id: str
    author: str
    text: str
    note: Optional[str] = None
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def populate_note(cls, data):
        if hasattr(data, "text"):
            return {"id": data.id, "author": data.author, "text": data.text, "note": data.text, "timestamp": data.timestamp}
        if isinstance(data, dict):
            txt = data.get("text") or data.get("note")
            data["text"] = txt
            data["note"] = txt
        return data

class AiTriageResponse(BaseModel):
    is_simulated: bool = True
    suggested_category: Optional[str] = None
    confidence_score: Optional[float] = 0.88
    sentiment: Optional[str] = "Neutral"
    sentiment_score: Optional[float] = -0.4
    predicted_priority: Optional[str] = "Medium"
    keywords: List[str] = []
    extracted_entities: List[Dict[str, Any]] = []
    similar_complaints: List[str] = []
    recommended_resolution: Optional[str] = None
    root_cause_cluster: Optional[str] = None
    summary: Optional[str] = None

class ComplaintAnalysisResponse(BaseModel):
    id: Any
    complaint_id: Any
    complaintId: Any
    predicted_category: str
    predictedCategory: str
    sentiment: str
    confidence: Optional[float] = None
    model_version: str
    modelVersion: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class CustomerSummary(BaseModel):
    id: Any
    full_name: str
    fullName: str
    email: str
    role: str

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class OrderSummary(BaseModel):
    id: int
    order_number: str
    orderNumber: str
    total_amount: float
    totalAmount: float
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class ComplaintCreate(BaseModel):
    category: Optional[str] = Field("Other", max_length=100)
    description: Optional[str] = None
    complaint_text: Optional[str] = None
    complaintText: Optional[str] = None
    order_id: Optional[Union[int, str]] = Field(None, alias="orderId")
    orderId: Optional[Union[int, str]] = None
    product_id: Optional[str] = Field(None, alias="productId")
    productId: Optional[str] = None
    attachment_url: Optional[str] = Field(None, alias="attachmentUrl")
    attachmentUrl: Optional[str] = None
    customer_id: Optional[Union[int, str]] = Field(None, alias="customerId")
    customerId: Optional[Union[int, str]] = None
    customer_name: Optional[str] = Field(None, alias="customerName")
    customerName: Optional[str] = None
    customer_email: Optional[str] = Field(None, alias="customerEmail")
    customerEmail: Optional[str] = None
    priority: Optional[str] = "Medium"
    sentiment: Optional[str] = "Neutral"
    status: Optional[str] = "Submitted"
    resolution: Optional[str] = ""
    assigned_to: Optional[str] = Field(None, alias="assignedTo")
    assignedTo: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def resolve_fields(cls, data):
        if isinstance(data, dict):
            # Resolve description / complaintText
            desc = data.get("description") or data.get("complaintText") or data.get("complaint_text")
            data["description"] = desc
            data["complaint_text"] = desc
            data["complaintText"] = desc
            
            # Resolve orderId / order_id
            oid = data.get("order_id") if data.get("order_id") is not None else data.get("orderId")
            if oid is not None:
                if isinstance(oid, int):
                    data["order_id"] = oid
                    data["orderId"] = oid
                elif str(oid).isdigit():
                    data["order_id"] = int(oid)
                    data["orderId"] = int(oid)
                else:
                    digits = "".join(ch for ch in str(oid) if ch.isdigit())
                    data["order_id"] = int(digits) if digits else None
                    data["orderId"] = data["order_id"]
            else:
                data["order_id"] = None
                data["orderId"] = None
                
            # Resolve productId
            pid = data.get("product_id") if data.get("product_id") is not None else data.get("productId")
            data["product_id"] = str(pid) if pid is not None else None
            data["productId"] = data["product_id"]
                
            # Resolve customer info
            c_name = data.get("customer_name") or data.get("customerName")
            if c_name:
                data["customer_name"] = str(c_name)
                data["customerName"] = str(c_name)

            c_email = data.get("customer_email") or data.get("customerEmail")
            if c_email:
                data["customer_email"] = str(c_email)
                data["customerEmail"] = str(c_email)

            # Resolve attachment
            if "attachment" in data and "attachment_url" not in data:
                att = data.get("attachment")
                if isinstance(att, str):
                    data["attachment_url"] = att
                    data["attachmentUrl"] = att
        return data

    @property
    def resolved_description(self) -> str:
        d = self.description or self.complaint_text or self.complaintText
        if not d or not d.strip():
            raise ValueError("Complaint description is required.")
        return d.strip()

class ComplaintUpdate(BaseModel):
    status: Optional[str] = None
    category: Optional[str] = None
    priority: Optional[str] = None
    sentiment: Optional[str] = None
    resolution_notes: Optional[str] = Field(None, alias="resolution")
    resolution: Optional[str] = None
    assigned_to: Optional[str] = Field(None, alias="assignedTo")
    assignedTo: Optional[str] = None

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

class ComplaintResponse(BaseModel):
    id: Any
    complaint_number: str
    complaintNumber: str
    customer_id: Any
    customerId: Any
    customer_name: str
    customerName: str
    customer_email: str
    customerEmail: str
    order_id: Optional[int] = None
    orderId: Optional[int] = None
    product_id: Optional[str] = None
    productId: Optional[str] = None
    product_name: Optional[str] = None
    productName: Optional[str] = None
    collection: Optional[str] = "Living Room"
    product_category: Optional[str] = "Living Room"
    category: str
    description: str
    complaint_text: str
    complaintText: str
    sentiment: str = "Neutral"
    priority: str = "Medium"
    status: str
    resolution: Optional[str] = None
    resolution_notes: Optional[str] = None
    resolutionNotes: Optional[str] = None
    assigned_to: Optional[str] = "Unassigned"
    assignedTo: Optional[str] = "Unassigned"
    attachment_url: Optional[str] = None
    attachmentUrl: Optional[str] = None
    date: str
    created_at: datetime
    createdAt: datetime
    updated_at: datetime
    updatedAt: datetime
    createdTimestamp: Optional[Union[datetime, str]] = None
    updatedTimestamp: Optional[Union[datetime, str]] = None
    internal_notes: List[NoteResponse] = []
    internalNotes: List[NoteResponse] = []
    ai_triage: Optional[AiTriageResponse] = None
    aiTriage: Optional[AiTriageResponse] = None
    analysis: Optional[ComplaintAnalysisResponse] = None
    customer: Optional[CustomerSummary] = None
    order: Optional[OrderSummary] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class PaginatedComplaintResponse(BaseModel):
    items: List[ComplaintResponse]
    total: int
    page: int
    limit: int
    total_pages: int
