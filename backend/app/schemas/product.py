from datetime import datetime
from typing import Optional
import uuid
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ProductBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    category: str = Field(..., min_length=2, max_length=100)
    description: str = Field(..., min_length=5)
    price: float = Field(..., gt=0, description="Product price in INR")
    image: str = Field(..., min_length=2, max_length=500)
    in_stock: bool = True
    rating: float = Field(default=4.5, ge=0.0, le=5.0)

class ProductCreate(ProductBase):
    id: Optional[str] = None
    formatted_price: Optional[str] = None

    @model_validator(mode="after")
    def populate_defaults(self):
        if not self.id:
            self.id = f"prod-{uuid.uuid4().hex[:8]}"
        if not self.formatted_price:
            self.formatted_price = f"₹{int(self.price):,}" if self.price.is_integer() else f"₹{self.price:,.2f}"
        return self

class ProductUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=2, max_length=255)
    category: Optional[str] = Field(None, min_length=2, max_length=100)
    description: Optional[str] = Field(None, min_length=5)
    price: Optional[float] = Field(None, gt=0)
    formatted_price: Optional[str] = None
    image: Optional[str] = Field(None, min_length=2, max_length=500)
    in_stock: Optional[bool] = None
    rating: Optional[float] = Field(None, ge=0.0, le=5.0)

class ProductResponse(BaseModel):
    id: str
    name: str
    category: str
    description: str
    price: float
    formatted_price: Optional[str] = None
    formattedPrice: Optional[str] = None
    image: str
    in_stock: bool
    inStock: bool
    rating: float
    created_at: Optional[datetime] = None

    model_config = ConfigDict(from_attributes=True)

    @model_validator(mode="before")
    @classmethod
    def sync_camel_casing(cls, data):
        # Support both SQLAlchemy model instances and dicts
        if hasattr(data, "__dict__"):
            price = getattr(data, "price", 0.0)
            fmt = getattr(data, "formatted_price", None) or f"₹{int(price):,}"
            stock = getattr(data, "in_stock", True)
            return {
                "id": getattr(data, "id"),
                "name": getattr(data, "name"),
                "category": getattr(data, "category"),
                "description": getattr(data, "description"),
                "price": price,
                "formatted_price": fmt,
                "formattedPrice": fmt,
                "image": getattr(data, "image"),
                "in_stock": stock,
                "inStock": stock,
                "rating": getattr(data, "rating", 4.5),
                "created_at": getattr(data, "created_at", None),
            }
        elif isinstance(data, dict):
            fmt = data.get("formatted_price") or data.get("formattedPrice") or f"₹{data.get('price', 0)}"
            stock = data.get("in_stock", data.get("inStock", True))
            data["formatted_price"] = fmt
            data["formattedPrice"] = fmt
            data["in_stock"] = stock
            data["inStock"] = stock
        return data
