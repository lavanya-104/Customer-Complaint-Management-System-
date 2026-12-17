from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, Field, model_validator

class ProductBase(BaseModel):
    name: str
    category: str
    description: str
    price: float
    image: str
    in_stock: bool = True
    rating: float = 4.5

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
