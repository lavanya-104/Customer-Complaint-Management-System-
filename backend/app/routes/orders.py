from datetime import datetime
import json
import time
from typing import Any, Dict, List, Optional, Tuple
from fastapi import APIRouter, Depends, Header, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.order import Order, OrderItem, OrderStatus
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.order import (
    OrderCreate,
    OrderItemResponse,
    OrderResponse,
    OrderStatusUpdate,
)
from app.utils.deps import get_current_user, require_admin

router = APIRouter(prefix="/orders", tags=["Orders"])

# In-memory idempotency cache: key -> (order_id, timestamp)
_idempotency_store: Dict[str, Tuple[int, float]] = {}

def get_order_status_key(status_val: Any) -> str:
    status_str = status_val.value if hasattr(status_val, "value") else str(status_val)
    mapping = {
        "Pending": "ordered",
        "Confirmed": "confirmed",
        "Shipped": "shipped",
        "Delivered": "delivered",
        "Cancelled": "cancelled",
    }
    return mapping.get(status_str, "ordered")

def format_delivery_address(raw_addr: str, customer_name: str = "") -> Any:
    try:
        data = json.loads(raw_addr)
        if isinstance(data, dict):
            return data
    except Exception:
        pass
    return {
        "fullName": customer_name,
        "address": raw_addr,
        "city": "",
        "state": "",
        "pincode": "",
    }

def build_order_response(order: Order, db: Session) -> OrderResponse:
    order_number = f"ORD-{order.id:04d}"
    items_count = sum(it.quantity for it in order.items)
    amt = order.total_amount
    formatted_total = f"₹{int(amt):,}" if amt.is_integer() else f"₹{amt:,.2f}"
    date_str = order.created_at.strftime("%B %d, %Y") if order.created_at else "Recent"
    status_str = order.status.value if hasattr(order.status, "value") else str(order.status)
    status_key = get_order_status_key(order.status)

    customer_name = order.customer.full_name if order.customer else ""
    parsed_address = format_delivery_address(order.delivery_address, customer_name)

    # Pre-fetch product images
    prod_ids = [it.product_id for it in order.items]
    prods = {p.id: p for p in db.query(Product).filter(Product.id.in_(prod_ids)).all()} if prod_ids else {}

    item_responses = []
    for it in order.items:
        prod = prods.get(it.product_id)
        item_responses.append(
            OrderItemResponse(
                id=it.id,
                order_id=it.order_id,
                orderId=it.order_id,
                product_id=it.product_id,
                productId=it.product_id,
                product_name=it.product_name,
                productName=it.product_name,
                name=it.product_name,
                unit_price=it.unit_price,
                unitPrice=it.unit_price,
                price=it.unit_price,
                quantity=it.quantity,
                subtotal=it.subtotal,
                image=prod.image if prod else None,
            )
        )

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
        delivery_address=order.delivery_address,
        deliveryAddress=parsed_address,
        payment_method=order.payment_method,
        paymentMethod=order.payment_method,
        items_count=items_count,
        itemsCount=items_count,
        date=date_str,
        created_at=order.created_at,
        createdAt=order.created_at,
        updated_at=order.updated_at,
        updatedAt=order.updated_at,
        items=item_responses,
    )


@router.post(
    "",
    response_model=OrderResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a new order for the authenticated customer"
)
def create_order(
    order_in: OrderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
    idempotency_header: Optional[str] = Header(None, alias="Idempotency-Key"),
    x_idempotency_header: Optional[str] = Header(None, alias="X-Idempotency-Key"),
):
    """Create an order with server-side price calculation and validation.
    Customer ID is derived strictly from current JWT user.
    """
    # Resolve idempotency key
    idempotency_key = idempotency_header or x_idempotency_header or order_in.idempotency_key
    now_ts = time.time()
    
    if idempotency_key:
        cache_key = f"{current_user.id}:{idempotency_key.strip()}"
        if cache_key in _idempotency_store:
            cached_order_id, cached_ts = _idempotency_store[cache_key]
            # Valid for 24 hours
            if now_ts - cached_ts < 86400:
                existing_order = db.query(Order).filter(Order.id == cached_order_id).first()
                if existing_order:
                    return build_order_response(existing_order, db)

    # Automatic short-term fingerprint to prevent rapid double-clicks (within 2 seconds)
    sorted_items_tuple = tuple(sorted((it.product_id, it.quantity) for it in order_in.items))
    fingerprint = f"{current_user.id}:{hash(sorted_items_tuple)}"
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

    # Validate products & availability, calculate server-authoritative totals
    validated_items = []
    total_amount = 0.0

    for item in order_in.items:
        if not item.product_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Each item must have a valid product ID."
            )
        if item.quantity < 1:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Quantity for product '{item.product_id}' must be positive."
            )

        product = db.query(Product).filter(Product.id == item.product_id).first()
        if not product:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product with ID '{item.product_id}' does not exist in the catalogue."
            )

        if not product.in_stock:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Product '{product.name}' is currently out of stock."
            )

        # Server-authoritative unit price from PostgreSQL (never client-supplied)
        unit_price = float(product.price)
        subtotal = round(unit_price * item.quantity, 2)
        total_amount += subtotal

        validated_items.append({
            "product_id": product.id,
            "product_name": product.name,
            "unit_price": unit_price,
            "quantity": item.quantity,
            "subtotal": subtotal,
        })

    total_amount = round(total_amount, 2)

    # Serialize delivery address
    if isinstance(order_in.delivery_address, dict):
        delivery_address_str = json.dumps(order_in.delivery_address)
    else:
        delivery_address_str = str(order_in.delivery_address).strip()
        if not delivery_address_str:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Delivery address cannot be empty."
            )

    payment_method = (order_in.payment_method or "UPI").strip()

    # Save order transactionally
    try:
        order = Order(
            customer_id=current_user.id,
            total_amount=total_amount,
            status=OrderStatus.CONFIRMED,
            delivery_address=delivery_address_str,
            payment_method=payment_method,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow(),
        )
        db.add(order)
        db.flush()

        for it in validated_items:
            order_item = OrderItem(
                order_id=order.id,
                product_id=it["product_id"],
                product_name=it["product_name"],
                unit_price=it["unit_price"],
                quantity=it["quantity"],
                subtotal=it["subtotal"],
            )
            db.add(order_item)

        db.commit()
        db.refresh(order)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to persist order in database."
        )

    # Store in idempotency cache
    if idempotency_key:
        _idempotency_store[f"{current_user.id}:{idempotency_key.strip()}"] = (order.id, now_ts)
    _idempotency_store[fingerprint] = (order.id, now_ts)

    return build_order_response(order, db)


@router.get(
    "",
    response_model=List[OrderResponse],
    summary="List authenticated customer's orders"
)
def get_my_orders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all orders placed by the currently authenticated customer."""
    orders = (
        db.query(Order)
        .filter(Order.customer_id == current_user.id)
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
                matched_status = s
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


@router.get(
    "/{order_id}",
    response_model=OrderResponse,
    summary="Get single order details by ID"
)
def get_order_by_id(
    order_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve a single order. Enforces ownership: customers can only view their own orders."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order #{order_id} not found."
        )

    # Ownership check: Customer can only view their own order
    if order.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this order."
        )

    return build_order_response(order, db)


@router.patch(
    "/{order_id}/status",
    response_model=OrderResponse,
    summary="Update order status (Admin only)"
)
def update_order_status(
    order_id: int,
    status_update: OrderStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Admin-only endpoint to update an order's status."""
    order = db.query(Order).filter(Order.id == order_id).first()
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Order #{order_id} not found."
        )

    # Normalize status
    norm_status = status_update.status.strip().lower()
    matched_status = None
    for s in OrderStatus:
        if s.value.lower() == norm_status or s.name.lower() == norm_status:
            matched_status = s
            break

    if not matched_status:
        valid_statuses = [s.value for s in OrderStatus]
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid status '{status_update.status}'. Allowed statuses: {valid_statuses}"
        )

    order.status = matched_status
    order.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(order)

    return build_order_response(order, db)
