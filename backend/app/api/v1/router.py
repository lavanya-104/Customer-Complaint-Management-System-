from fastapi import APIRouter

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

api_router = APIRouter()

api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(products.router)
api_router.include_router(orders.router)
api_router.include_router(complaints.router)
api_router.include_router(customers.router)
api_router.include_router(analytics.router)
api_router.include_router(ai.router)
api_router.include_router(admin.router)
