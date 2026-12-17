from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app.models.complaint import Complaint, ComplaintStatus, ComplaintAnalysis
from app.models.order import Order
from app.models.product import Product
from app.models.user import User, UserRole
from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintAnalysisResponse,
    CustomerSummary,
    OrderSummary,
    ComplaintResponse,
)
from app.utils.deps import get_current_user, require_admin

router = APIRouter(prefix="/complaints", tags=["Complaints"])

# Map common status aliases to official ComplaintStatus
STATUS_ALIASES = {
    "submitted": ComplaintStatus.SUBMITTED,
    "open": ComplaintStatus.SUBMITTED,
    "under review": ComplaintStatus.UNDER_REVIEW,
    "under_review": ComplaintStatus.UNDER_REVIEW,
    "review": ComplaintStatus.UNDER_REVIEW,
    "in progress": ComplaintStatus.IN_PROGRESS,
    "in_progress": ComplaintStatus.IN_PROGRESS,
    "progress": ComplaintStatus.IN_PROGRESS,
    "resolved": ComplaintStatus.RESOLVED,
    "closed": ComplaintStatus.RESOLVED,
    "cancelled": ComplaintStatus.CANCELLED,
    "canceled": ComplaintStatus.CANCELLED,
}

def normalize_complaint_status(raw_status: str) -> Optional[ComplaintStatus]:
    norm = raw_status.strip().lower()
    if norm in STATUS_ALIASES:
        return STATUS_ALIASES[norm]
    for s in ComplaintStatus:
        if s.value.lower() == norm or s.name.lower() == norm:
            return s
    return None

def build_complaint_response(complaint: Complaint, db: Session) -> ComplaintResponse:
    complaint_number = f"CMP-{complaint.id:04d}"
    date_str = complaint.created_at.strftime("%B %d, %Y") if complaint.created_at else "Recent"
    status_str = complaint.status.value if hasattr(complaint.status, "value") else str(complaint.status)

    # Product details lookup if product_id is linked
    product_name = None
    if complaint.product_id:
        prod = db.query(Product).filter(Product.id == complaint.product_id).first()
        if prod:
            product_name = prod.name

    # Analysis response if present (do not fabricate AI predictions)
    analysis_resp = None
    if complaint.analysis:
        an = complaint.analysis
        analysis_resp = ComplaintAnalysisResponse(
            id=an.id,
            complaint_id=an.complaint_id,
            complaintId=an.complaint_id,
            predicted_category=an.predicted_category,
            predictedCategory=an.predicted_category,
            sentiment=an.sentiment,
            confidence=an.confidence,
            model_version=an.model_version,
            modelVersion=an.model_version,
            created_at=an.created_at,
        )

    # Safe customer summary without hashed passwords or secrets
    customer_summary = None
    if complaint.customer:
        c = complaint.customer
        customer_summary = CustomerSummary(
            id=c.id,
            full_name=c.full_name,
            fullName=c.full_name,
            email=c.email,
            role=c.role.value if hasattr(c.role, "value") else str(c.role),
        )

    # Linked order summary
    order_summary = None
    if complaint.order:
        o = complaint.order
        order_summary = OrderSummary(
            id=o.id,
            order_number=f"ORD-{o.id:04d}",
            orderNumber=f"ORD-{o.id:04d}",
            total_amount=o.total_amount,
            totalAmount=o.total_amount,
            status=o.status.value if hasattr(o.status, "value") else str(o.status),
            created_at=o.created_at,
        )

    return ComplaintResponse(
        id=complaint.id,
        complaint_number=complaint_number,
        complaintNumber=complaint_number,
        customer_id=complaint.customer_id,
        customerId=complaint.customer_id,
        order_id=complaint.order_id,
        orderId=complaint.order_id,
        product_id=complaint.product_id,
        productId=complaint.product_id,
        product_name=product_name,
        productName=product_name,
        category=complaint.category,
        description=complaint.description,
        status=status_str,
        resolution=complaint.resolution_notes,
        resolution_notes=complaint.resolution_notes,
        resolutionNotes=complaint.resolution_notes,
        attachment_url=complaint.attachment_url,
        attachmentUrl=complaint.attachment_url,
        date=date_str,
        created_at=complaint.created_at,
        createdAt=complaint.created_at,
        updated_at=complaint.updated_at,
        updatedAt=complaint.updated_at,
        analysis=analysis_resp,
        customer=customer_summary,
        order=order_summary,
    )


@router.post(
    "",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new customer complaint"
)
def create_complaint(
    complaint_in: ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Submit a complaint.
    Customer ID is derived strictly from current JWT user.
    If order_id is provided, validates that order belongs to current customer.
    If product_id is provided, validates that product exists.
    """
    category = complaint_in.category.strip()
    if not category:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint category is required."
        )

    description = complaint_in.description.strip()
    if len(description) < 5:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint description must be at least 5 characters long."
        )

    # Optional order validation: ensure referenced order exists and belongs to customer
    if complaint_in.order_id:
        order = db.query(Order).filter(Order.id == complaint_in.order_id).first()
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Referenced order #{complaint_in.order_id} does not exist."
            )
        if order.customer_id != current_user.id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Order #{complaint_in.order_id} does not belong to your account."
            )

    # Optional product validation
    if complaint_in.product_id:
        prod = db.query(Product).filter(Product.id == complaint_in.product_id).first()
        if not prod:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Referenced product '{complaint_in.product_id}' does not exist in the catalogue."
            )

    # Create complaint record
    complaint = Complaint(
        customer_id=current_user.id,
        order_id=complaint_in.order_id,
        product_id=complaint_in.product_id,
        category=category,
        description=description,
        status=ComplaintStatus.SUBMITTED,
        attachment_url=complaint_in.attachment_url,
        created_at=datetime.utcnow(),
        updated_at=datetime.utcnow(),
    )
    db.add(complaint)
    db.commit()
    db.refresh(complaint)

    return build_complaint_response(complaint, db)


@router.get(
    "/my",
    response_model=List[ComplaintResponse],
    summary="List authenticated customer's own complaints"
)
def get_my_own_complaints(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve all complaints submitted by the authenticated customer."""
    complaints = (
        db.query(Complaint)
        .filter(Complaint.customer_id == current_user.id)
        .order_by(Complaint.created_at.desc())
        .all()
    )
    return [build_complaint_response(c, db) for c in complaints]


@router.get(
    "",
    response_model=List[ComplaintResponse],
    summary="List complaints (all for admin/support, customer-scoped for customers)"
)
def get_complaints(
    search: Optional[str] = Query(None, description="Search keyword"),
    status: Optional[str] = Query(None, description="Filter by status"),
    category: Optional[str] = Query(None, description="Filter by category"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    page: Optional[int] = Query(None, ge=1),
    limit: Optional[int] = Query(None, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """
    Retrieve complaints:
    - If customer: strictly scoped to complaints owned by the current customer.
    - If admin/support: returns all complaints across the ecosystem with optional filters.
    """
    query = db.query(Complaint)

    if current_user.role not in [UserRole.ADMIN, UserRole.SUPPORT]:
        query = query.filter(Complaint.customer_id == current_user.id)
    else:
        # Admin / Support filters
        if status and status != "All":
            norm_status = normalize_complaint_status(status)
            if norm_status:
                query = query.filter(Complaint.status == norm_status)
            else:
                query = query.filter(func.lower(Complaint.status).ilike(f"%{status.strip().lower()}%"))

        if category and category != "All":
            query = query.filter(func.lower(Complaint.category) == category.strip().lower())

        if priority and priority != "All":
            query = query.filter(func.lower(Complaint.priority) == priority.strip().lower())

        if search:
            q = f"%{search.strip().lower()}%"
            query = query.filter(
                (func.lower(Complaint.description).ilike(q)) |
                (func.lower(Complaint.category).ilike(q)) |
                (func.lower(Complaint.product_name).ilike(q)) |
                (func.lower(Complaint.customer_name).ilike(q))
            )

    query = query.order_by(Complaint.created_at.desc())

    if limit is not None:
        p = page or 1
        query = query.offset((p - 1) * limit).limit(limit)

    complaints = query.all()
    return [build_complaint_response(c, db) for c in complaints]


@router.get(
    "/admin/all",
    response_model=List[ComplaintResponse],
    summary="List all complaints with filtering and pagination (Admin only)"
)
def list_all_complaints_admin(
    response: Response,
    page: int = Query(1, ge=1, description="Page number"),
    limit: int = Query(20, ge=1, le=100, description="Items per page"),
    status: Optional[str] = Query(None, description="Filter by complaint status"),
    category: Optional[str] = Query(None, description="Filter by complaint category"),
    sentiment: Optional[str] = Query(None, description="Filter by sentiment (Phase D prepared)"),
    start_date: Optional[str] = Query(None, description="ISO format start date"),
    end_date: Optional[str] = Query(None, description="ISO format end date"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Admin-only listing of all complaints with filtering and pagination."""
    query = db.query(Complaint)

    if status:
        norm_status = normalize_complaint_status(status)
        if norm_status:
            query = query.filter(Complaint.status == norm_status)
        else:
            query = query.filter(func.lower(Complaint.status).ilike(f"%{status.strip().lower()}%"))

    if category:
        query = query.filter(func.lower(Complaint.category) == category.strip().lower())

    if sentiment:
        # Join ComplaintAnalysis if filtering by sentiment
        query = query.join(ComplaintAnalysis, isouter=True).filter(
            func.lower(ComplaintAnalysis.sentiment) == sentiment.strip().lower()
        )

    if start_date:
        try:
            dt_start = datetime.fromisoformat(start_date.replace("Z", "+00:00"))
            query = query.filter(Complaint.created_at >= dt_start)
        except Exception:
            pass

    if end_date:
        try:
            dt_end = datetime.fromisoformat(end_date.replace("Z", "+00:00"))
            query = query.filter(Complaint.created_at <= dt_end)
        except Exception:
            pass

    total_count = query.count()
    total_pages = (total_count + limit - 1) // limit if total_count > 0 else 1

    complaints = (
        query.order_by(Complaint.created_at.desc())
        .offset((page - 1) * limit)
        .limit(limit)
        .all()
    )

    response.headers["X-Total-Count"] = str(total_count)
    response.headers["X-Page"] = str(page)
    response.headers["X-Limit"] = str(limit)
    response.headers["X-Total-Pages"] = str(total_pages)

    return [build_complaint_response(c, db) for c in complaints]


@router.get(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Get single complaint details by ID"
)
def get_complaint_by_id(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Retrieve details for a single complaint. Customers can only view their own complaints."""
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    if complaint.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this complaint."
        )

    return build_complaint_response(complaint, db)


@router.get(
    "/{complaint_id}/status",
    summary="Get current status tracking for a complaint"
)
def get_complaint_status_tracking(
    complaint_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Lightweight endpoint for tracking complaint progress and status."""
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    if complaint.customer_id != current_user.id and current_user.role != UserRole.ADMIN:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You do not have permission to view this complaint status."
        )

    status_str = complaint.status.value if hasattr(complaint.status, "value") else str(complaint.status)
    return {
        "id": complaint.id,
        "complaint_number": f"CMP-{complaint.id:04d}",
        "status": status_str,
        "updated_at": complaint.updated_at,
    }


@router.patch(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Update complaint status, category, and resolution notes (Admin only)"
)
def update_complaint_admin(
    complaint_id: int,
    update_data: ComplaintUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin),
):
    """Admin-only endpoint to update complaint status, category, and resolution notes."""
    complaint = db.query(Complaint).filter(Complaint.id == complaint_id).first()
    if not complaint:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    # Validate status transition if status provided
    if update_data.status:
        matched_status = normalize_complaint_status(update_data.status)
        if not matched_status:
            valid_statuses = [s.value for s in ComplaintStatus]
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid complaint status '{update_data.status}'. Allowed statuses: {valid_statuses}"
            )
        complaint.status = matched_status

    if update_data.category:
        cat = update_data.category.strip()
        if cat:
            complaint.category = cat

    if update_data.resolution_notes is not None:
        complaint.resolution_notes = update_data.resolution_notes.strip()

    complaint.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(complaint)

    return build_complaint_response(complaint, db)
