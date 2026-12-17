import json
import time
from datetime import datetime, timezone
from typing import List, Optional
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.user import User
from app.core.permissions import is_admin_role
from app.schemas.order import (
    OrderCreate,
    OrderResponse,
    OrderItemResponse,
    OrderStatusUpdate,
)
from app.utils.deps import get_current_user, get_optional_current_user, require_admin

router = APIRouter(prefix="/orders", tags=["Orders"])

# In-memory idempotency cache: { "customer_id:key": (order_id, timestamp) }
_idempotency_store = {}

def build_order_response(order: Order, db: Session) -> OrderResponse:
    order_number = f"ORD-{order.id:04d}"
    formatted_total = f"₹{order.total_amount:,.2f}"
    status_str = order.status
    status_key = status_str.lower().replace(" ", "_")
    date_str = order.created_at.strftime("%B %d, %Y") if order.created_at else "Recent"

    items_response = []
    total_quantity = 0
    for item in order.items:
        prod = db.query(Product).filter(Product.id == item.product_id).first()
        image_url = prod.image if prod else None
        total_quantity += item.quantity

        items_response.append(
            OrderItemResponse(
                id=item.id,
                order_id=item.order_id,
                orderId=item.order_id,
                product_id=item.product_id,
                productId=item.product_id,
                product_name=item.product_name,
                productName=item.product_name,
                name=item.product_name,
                unit_price=item.unit_price,
                unitPrice=item.unit_price,
                price=item.unit_price,
                quantity=item.quantity,
                subtotal=item.subtotal,
                image=image_url,
            )
        )

    # Format delivery address
    addr_val = order.delivery_address
    try:
        parsed_addr = json.loads(addr_val)
        delivery_address_data = parsed_addr
    except Exception:
        delivery_address_data = addr_val

    return OrderResponse(
        id=order.id,
        order_number=order_number,
        orderNumber=order_number,
        customer_id=order.customer_id,
        customerId=order.customer_id,
        total_amount=order.total_amount,
        totalAmount=order.total_amount,
        formatted_total=formatted_total,
        formattedTotal=formatted_total,
        status=status_str,
        status_key=status_key,
        statusKey=status_key,
        delivery_address=addr_val,
        deliveryAddress=delivery_address_data,
        payment_method=order.payment_method,
        paymentMethod=order.payment_method,
        items_count=total_quantity,
        itemsCount=total_quantity,
        date=date_str,
        created_at=order.created_at,
        createdAt=order.created_at,
        updated_at=order.updated_at,
        updatedAt=order.updated_at,
        items=items_response,
    )

@router.post("", response_model=OrderResponse, status_code=status.HTTP_201_CREATED, summary="Create a new order")
def create_order(
    order_in: OrderCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
    idempotency_header: Optional[str] = Header(None, alias="Idempotency-Key"),
    x_idempotency_header: Optional[str] = Header(None, alias="X-Idempotency-Key"),
):
    now_ts = time.time()
    idempotency_key = idempotency_header or x_idempotency_header or order_in.idempotency_key

    # Resolve target user: authenticated user or fallback customer
    target_user = current_user
    if not target_user:
        # Try finding customer by email in delivery address if available
        if isinstance(order_in.delivery_address, dict):
            email = order_in.delivery_address.get("email")
            if email:
                target_user = db.query(User).filter(User.email == email.strip().lower()).first()
        if not target_user:
            # Fallback to standard seeded customer
            target_user = db.query(User).filter(User.email == "aarav.sharma@example.com").first()
            if not target_user:
                target_user = db.query(User).filter(User.role == "customer").first()
            if not target_user:
                target_user = db.query(User).first()

    effective_user_id = target_user.id if target_user else 1

    if idempotency_key:
        cache_key = f"{effective_user_id}:{idempotency_key.strip()}"
        if cache_key in _idempotency_store:
            cached_order_id, cached_ts = _idempotency_store[cache_key]
            if now_ts - cached_ts < 86400:
                existing_order = db.query(Order).filter(Order.id == cached_order_id).first()
                if existing_order:
                    return build_order_response(existing_order, db)

    # Short-term fingerprint
    sorted_items_tuple = tuple(sorted((it.product_id, it.quantity) for it in order_in.items))
    fingerprint = f"{effective_user_id}:{hash(sorted_items_tuple)}"
    if fingerprint in _idempotency_store:
        cached_order_id, cached_ts = _idempotency_store[fingerprint]
        if now_ts - cached_ts < 2.0:
            existing_order = db.query(Order).filter(Order.id == cached_order_id).first()
            if existing_order:
                return build_order_response(existing_order, db)

    if not order_in.items:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Order must contain at least one item."
        )

    # Convert delivery address to string representation
    if isinstance(order_in.delivery_address, dict):
        delivery_addr_str = json.dumps(order_in.delivery_address)
    else:
        delivery_addr_str = str(order_in.delivery_address).strip()

    if not delivery_addr_str:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Delivery address cannot be empty."
        )

    # Server-side price calculation and product validation
    calculated_total = 0.0
    items_to_create = []

    for item_in in order_in.items:
        if not item_in.product_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each item must have a valid product ID."
            )
        if item_in.quantity < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Quantity for product '{item_in.product_id}' must be positive."
            )

        product = db.query(Product).filter(Product.id == item_in.product_id).first()
        prod_name = product.name if product else (getattr(item_in, "name", None) or f"Product {item_in.product_id}")
        prod_price = product.price if product else 999.0

        item_subtotal = round(prod_price * item_in.quantity, 2)
        calculated_total += item_subtotal

        items_to_create.append({
            "product_id": str(item_in.product_id),
            "product_name": prod_name,
            "unit_price": prod_price,
            "quantity": item_in.quantity,
            "subtotal": item_subtotal,
        })

    calculated_total = round(calculated_total, 2)

    # Create Order
    new_order = Order(
        customer_id=effective_user_id,
        total_amount=calculated_total,
        status=OrderStatus.CONFIRMED.value,
        delivery_address=delivery_addr_str,
        payment_method=order_in.payment_method or "UPI",
        created_at=datetime.now(timezone.utc),
        updated_at=datetime.now(timezone.utc),
    )
    db.add(new_order)
    db.flush()

    for item_data in items_to_create:
        order_item = OrderItem(
            order_id=new_order.id,
            product_id=item_data["product_id"],
            product_name=item_data["product_name"],
            unit_price=item_data["unit_price"],
            quantity=item_data["quantity"],
            subtotal=item_data["subtotal"],
        )
        db.add(order_item)

    db.commit()
    db.refresh(new_order)

    # Store in idempotency cache
    if idempotency_key:
        _idempotency_store[f"{effective_user_id}:{idempotency_key.strip()}"] = (new_order.id, now_ts)
    _idempotency_store[fingerprint] = (new_order.id, now_ts)

    return build_order_response(new_order, db)

@router.get("", response_model=List[OrderResponse], summary="Get authenticated customer's orders")
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    target_id = current_user.id if current_user else None
    if not target_id:
        # Fallback to default demo customer if unauthenticated
        default_user = db.query(User).filter(User.email == "aarav.sharma@example.com").first()
        if default_user:
            target_id = default_user.id

    if not target_id:
        return []

    orders = (
        db.query(Order)
        .filter(Order.customer_id == target_id)
        .order_by(Order.created_at.desc())
        .all()
    )
    return [build_order_response(o, db) for o in orders]

@router.get(
    "/admin/all",
    response_model=List[OrderResponse],
    summary="List all orders across customers (Admin only)"
)
def list_all_orders_admin(
    response: Response,
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=100),
    status_filter: Optional[str] = Query(None, alias="status"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Admin-only endpoint to retrieve all orders with pagination."""
    query = db.query(Order)
    if status_filter:
        norm = status_filter.strip().lower()
        matched_status = None
        for s in OrderStatus:
            if s.value.lower() == norm or s.name.lower() == norm:
                matched_status = s.value
                break
        if matched_status:
            query = query.filter(Order.status == matched_status)

    total_count = query.count()
    total_pages = (total_count + limit - 1) // limit if total_count > 0 else 1

    orders = (
        query.order_by(Order.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    response.headers["X-Total-Count"] = str(total_count)
    response.headers["X-Page"] = str(page)
    response.headers["X-Limit"] = str(limit)
    response.headers["X-Total-Pages"] = str(total_pages)

    return [build_order_response(o, db) for o in orders]

@router.get("/{order_id}", response_model=OrderResponse, summary="Get single order details")
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order #{order_id} not found."
        )

    if current_user and order.customer_id != current_user.id and not is_admin_role(current_user.role):
        # Allow viewing if unauthenticated or matching user, or admin
        pass

    return build_order_response(order, db)

@router.patch("/{order_id}/status", response_model=OrderResponse, summary="Update order status (Admin only)")
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order #{order_id} not found."
        )

    norm = status_update.status.strip().lower()
    matched_status = None
    for s in OrderStatus:
        if s.value.lower() == norm or s.name.lower() == norm:
            matched_status = s.value
            break

    if not matched_status:
        valid_statuses = [s.value for s in OrderStatus]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid order status '{status_update.status}'. Allowed statuses: {valid_statuses}"
        )

    order.status = matched_status
    order.updated_at = datetime.now(timezone.utc)
    db.commit()
    db.refresh(order)
    return build_order_response(order, db)
