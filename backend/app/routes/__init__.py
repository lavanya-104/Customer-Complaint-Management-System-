"""Backward compatibility package for routes"""
from app.api.v1 import (
    health,
    auth,
    products,
    orders,
    complaints,
    customers,
    analytics,
    ai,
    admin,
)

__all__ = [
    "health",
    "auth",
    "products",
    "orders",
    "complaints",
    "customers",
    "analytics",
    "ai",
    "admin",
]
