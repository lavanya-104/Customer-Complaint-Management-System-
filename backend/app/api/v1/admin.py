from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.complaint import Complaint
from app.models.order import Order
from app.models.user import User
from app.schemas.complaint import ComplaintResponse, ComplaintUpdate
from app.schemas.order import OrderResponse, OrderStatusUpdate
from app.utils.deps import require_admin
from app.api.v1.complaints import (
    list_all_complaints_admin,
    update_complaint,
)
from app.api.v1.orders import (
    build_order_response,
    update_order_status,
)
from app.services.complaint_service import complaint_service

router = APIRouter(prefix="/admin", tags=["Admin"])

# Admin complaint endpoints
@router.get(
    "/complaints",
    response_model=List[ComplaintResponse],
    summary="Admin list complaints with filters & pagination"
)
def admin_get_complaints(
    response: Response,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    return list_all_complaints_admin(
        response=response,
        page=page,
        limit=limit,
        status=status,
        category=category,
        sentiment=sentiment,
        start_date=start_date,
        end_date=end_date,
        db=db,
        current_user=current_user,
    )

@router.get(
    "/complaints/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Admin retrieve single complaint"
)
def admin_get_complaint_detail(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    c = complaint_service.get_by_id(db, complaint_id)
    if not c:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )
    return ComplaintResponse(**c)

@router.patch(
    "/complaints/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Admin update complaint"
)
def admin_patch_complaint(
    complaint_id: str,
    update_data: ComplaintUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    return update_complaint(
        complaint_id=complaint_id,
        update_data=update_data,
        db=db,
        current_user=current_user,
    )

# Admin order endpoints
@router.get(
    "/orders",
    response_model=List[OrderResponse],
    summary="Admin list orders with pagination"
)
def admin_get_orders(
    response: Response,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    status: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    query = db.query(Order)
    if status:
        query = query.filter(Order.status == status.strip())

    total = query.count()
    orders = query.order_by(Order.created_at.desc()).offset((page - 1) * limit).limit(limit).all()

    response.headers["X-Total-Count"] = str(total)
    response.headers["X-Page"] = str(page)
    response.headers["X-Limit"] = str(limit)
    response.headers["X-Total-Pages"] = str((total + limit - 1) // limit if total > 0 else 1)

    return [build_order_response(o, db) for o in orders]

@router.get(
    "/orders/{order_id}",
    response_model=OrderResponse,
    summary="Admin retrieve single order"
)
def admin_get_order_detail(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order #{order_id} not found."
        )
    return build_order_response(order, db)

@router.patch(
    "/orders/{order_id}/status",
    response_model=OrderResponse,
    summary="Admin update order status"
)
def admin_patch_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    return update_order_status(
        order_id=order_id,
        status_update=status_update,
        db=db,
        current_user=current_user,
    )
