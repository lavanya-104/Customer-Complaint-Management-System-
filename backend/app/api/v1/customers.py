from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from app.db.session import get_db
from app.schemas.customer import CustomerResponse, CustomerListResponse
from app.services.customer_service import customer_service
from app.utils.deps import require_support_or_admin
from app.models.user import User

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", summary="List customers (CRM Directory)")
def get_customers(
    search: Optional[str] = Query(None, description="Search by name, email, or customer ID"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_support_or_admin),
):
    """Admin/Support-only CRM directory lookup."""
    customers = customer_service.get_customers(db, search=search)
    return {
        "items": [CustomerResponse(**c) for c in customers],
        "total": len(customers)
    }

@router.get("/{customer_id}", response_model=CustomerResponse, summary="Get single customer details")
def get_customer_by_id(
    customer_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_support_or_admin),
):
    """Retrieve complete customer CRM profile including lifetime metrics."""
    cust = customer_service.get_by_id(db, customer_id)
    if not cust:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Customer with ID '{customer_id}' was not found."
        )
    return CustomerResponse(**cust)
