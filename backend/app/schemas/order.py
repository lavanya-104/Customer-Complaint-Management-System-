from datetime import datetime
import json
from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, ConfigDict, Field, model_validator
from app.models.order import OrderStatus

class OrderItemCreate(BaseModel):
    product_id: Optional[str] = Field(None, alias="productId")
    id: Optional[str] = None
    quantity: int = Field(1, ge=1)
    
    # Extra fields sent by frontend cart items can be accepted safely
    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def resolve_product_id(cls, data):
        if isinstance(data, dict):
            pid = data.get("product_id") or data.get("productId") or data.get("id")
            data["product_id"] = str(pid) if pid is not None else None
        return data

class OrderCreate(BaseModel):
    items: List[OrderItemCreate] = Field(..., min_length=1)
    delivery_address: Union[str, Dict[str, Any]] = Field(..., alias="deliveryAddress")
    payment_method: Optional[str] = Field("UPI", alias="paymentMethod")
    idempotency_key: Optional[str] = Field(None, alias="idempotencyKey")

    model_config = ConfigDict(populate_by_name=True, extra="ignore")

    @model_validator(mode="before")
    @classmethod
    def resolve_fields(cls, data):
        if isinstance(data, dict):
            if "deliveryAddress" in data and "delivery_address" not in data:
                data["delivery_address"] = data["deliveryAddress"]
            if "paymentMethod" in data and "payment_method" not in data:
                data["payment_method"] = data["paymentMethod"]
            if "idempotencyKey" in data and "idempotency_key" not in data:
                data["idempotency_key"] = data["idempotencyKey"]
        return data

class OrderItemResponse(BaseModel):
    id: int
    order_id: int
    orderId: int
    product_id: str
    productId: str
    product_name: str
    productName: str
    name: str
    unit_price: float
    unitPrice: float
    price: float
    quantity: int
    subtotal: float
    image: Optional[str] = None

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class OrderResponse(BaseModel):
    id: int
    order_number: str
    orderNumber: str
    customer_id: Any
    customerId: Any
    total_amount: float
    totalAmount: float
    formatted_total: str
    formattedTotal: str
    status: str
    status_key: str
    statusKey: str
    delivery_address: str
    deliveryAddress: Any
    payment_method: str
    paymentMethod: str
    items_count: int
    itemsCount: int
    date: str
    created_at: datetime
    createdAt: datetime
    updated_at: datetime
    updatedAt: datetime
    items: List[OrderItemResponse] = []

    model_config = ConfigDict(from_attributes=True, populate_by_name=True)

class OrderStatusUpdate(BaseModel):
    status: str

    model_config = ConfigDict(populate_by_name=True, extra="ignore")
