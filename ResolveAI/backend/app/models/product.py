from datetime import datetime, timezone
from sqlalchemy import Column, String, Float, Boolean, Text, DateTime
from app.db.base import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(String, primary_key=True, index=True)
    name = Column(String, nullable=False, index=True)
    category = Column(String, nullable=False, index=True)
    description = Column(Text, nullable=False)
    price = Column(Float, nullable=False)
    formatted_price = Column(String, nullable=True)
    image = Column(String, nullable=False)
    in_stock = Column(Boolean, default=True, nullable=False)
    rating = Column(Float, default=4.5, nullable=False)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
