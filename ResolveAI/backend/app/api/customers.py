from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional, List
from app.db.session import get_db
from app.schemas.customer import CustomerResponse
from app.services.customer_service import customer_service

router = APIRouter(prefix="/customers", tags=["Customers"])

@router.get("", response_model=List[CustomerResponse])
def list_customers(
    search: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """
    List customers with dispute counts, resolution statistics, and contact info.
    """
    return customer_service.get_customers(db=db, search=search)

@router.get("/{customer_id}", response_model=CustomerResponse)
def get_customer(customer_id: str, db: Session = Depends(get_db)):
    """
    Retrieve customer 360 profile with complete resolution history.
    """
    cust = customer_service.get_by_id(db, customer_id)
    if not cust:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Customer {customer_id} not found")
    return cust
