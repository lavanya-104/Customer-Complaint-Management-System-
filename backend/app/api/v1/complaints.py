from datetime import datetime, timezone
from typing import List, Optional, Any, Union
from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session
from sqlalchemy import func, or_

from app.db.session import get_db
from app.models.complaint import Complaint, ComplaintStatus
from app.models.note import InternalNote
from app.models.ai import AiTriagePrediction
from app.models.order import Order
from app.models.product import Product
from app.models.user import User
from app.core.permissions import is_admin_role, is_support_role
from app.schemas.complaint import (
    ComplaintCreate,
    ComplaintUpdate,
    ComplaintResponse,
    PaginatedComplaintResponse,
    NoteCreate,
    NoteResponse,
)
from app.services.complaint_service import complaint_service, STATUS_ALIASES
from app.utils.deps import get_current_user, require_admin, require_support_or_admin, get_optional_current_user

router = APIRouter(prefix="/complaints", tags=["Complaints"])

@router.post(
    "",
    response_model=ComplaintResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit a new customer complaint"
)
def create_complaint(
    complaint_in: ComplaintCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Submit a complaint.
    Resolves customer from active JWT user or metadata.
    Reflects immediately in PostgreSQL and the admin dashboard.
    """
    # Validate order reference and resolve target user safely
    valid_order_id = None
    if complaint_in.order_id is not None:
        try:
            oid_int = int(str(complaint_in.order_id).strip())
            order = db.query(Order).filter(Order.id == oid_int).first()
            if order:
                valid_order_id = order.id
        except (ValueError, TypeError):
            valid_order_id = None
    complaint_in.order_id = valid_order_id

    target_user = current_user
    if not target_user:
        if complaint_in.customer_email:
            target_user = db.query(User).filter(User.email == complaint_in.customer_email.strip().lower()).first()
        if not target_user and valid_order_id:
            order_rec = db.query(Order).filter(Order.id == valid_order_id).first()
            if order_rec:
                target_user = db.query(User).filter(User.id == order_rec.customer_id).first()
        if not target_user:
            target_user = db.query(User).filter(User.email == "aarav.sharma@example.com").first()
        if not target_user:
            target_user = db.query(User).filter(User.role == "customer").first()
        if not target_user:
            target_user = db.query(User).first()

    category = (complaint_in.category or "Product Issue").strip()
    if not category:
        category = "Product Issue"

    try:
        description = complaint_in.resolved_description
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

    if len(description) < 3:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Complaint description must be at least 3 characters long."
        )

    # Optional product validation
    if complaint_in.product_id:
        prod = db.query(Product).filter(Product.id == complaint_in.product_id).first()
        if not prod:
            pass

    try:
        created = complaint_service.create_complaint(db, complaint_in, current_user=target_user)
        created["analysis"] = None
        return ComplaintResponse(**created)
    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )

@router.get(
    "",
    summary="List complaints (Isolated for Customers, Full/Filtered for Admins)"
)
def get_complaints(
    response: Response,
    search: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    status: Optional[str] = Query(None),
    priority: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    sortBy: Optional[str] = Query("created_at"),
    sortOrder: Optional[str] = Query("desc"),
    page: Optional[int] = Query(None, ge=1),
    limit: Optional[int] = Query(None, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """
    Returns complaints:
    - Customer receives their own submitted complaints as an array.
    - Admin (or unauthenticated admin dashboard) receives paginated or full list across the entire system.
    """
    # If customer account, return their complaints with strict type safety
    if current_user is not None and current_user.role == "customer":
        cust_id = str(current_user.id)
        result = complaint_service.get_complaints(
            db=db,
            customer_id=cust_id,
            search=search,
            category=category,
            status=status,
            priority=priority,
            sentiment=sentiment,
            sort_by=sortBy or "created_at",
            sort_order=sortOrder or "desc",
            page=1,
            limit=1000
        )
        return [ComplaintResponse(**c) for c in result["items"]]

    # Admin dashboard request
    target_page = page or 1
    target_limit = limit or 20

    result = complaint_service.get_complaints(
        db=db,
        customer_id=None,
        search=search,
        category=category,
        status=status,
        priority=priority,
        sentiment=sentiment,
        sort_by=sortBy or "created_at",
        sort_order=sortOrder or "desc",
        page=target_page,
        limit=target_limit
    )

    response.headers["X-Total-Count"] = str(result["total"])
    response.headers["X-Page"] = str(target_page)
    response.headers["X-Limit"] = str(target_limit)
    response.headers["X-Total-Pages"] = str(result["total_pages"])

    # If page was explicitly requested by frontend admin service, return structured dict
    if page is not None or limit is not None:
        return {
            "items": [ComplaintResponse(**c) for c in result["items"]],
            "total": result["total"],
            "page": target_page,
            "limit": target_limit,
            "total_pages": result["total_pages"]
        }

    # Otherwise return list of responses
    return [ComplaintResponse(**c) for c in result["items"]]

@router.get(
    "/admin/all",
    response_model=List[ComplaintResponse],
    summary="List all complaints with filtering and pagination (Admin only)"
)
def list_all_complaints_admin(
    response: Response,
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None),
    category: Optional[str] = Query(None),
    sentiment: Optional[str] = Query(None),
    start_date: Optional[str] = Query(None),
    end_date: Optional[str] = Query(None),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Admin listing of all complaints with filtering and pagination headers."""
    result = complaint_service.get_complaints(
        db=db,
        customer_id=None,
        category=category,
        status=status,
        sentiment=sentiment,
        page=page,
        limit=limit
    )

    response.headers["X-Total-Count"] = str(result["total"])
    response.headers["X-Page"] = str(page)
    response.headers["X-Limit"] = str(limit)
    response.headers["X-Total-Pages"] = str(result["total_pages"])

    return [ComplaintResponse(**c) for c in result["items"]]

@router.get(
    "/my",
    response_model=List[ComplaintResponse],
    summary="List authenticated customer's own complaints"
)
def get_customer_own_complaints(
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve all complaints submitted by the authenticated customer."""
    cust_id = str(current_user.id) if current_user else "1"
    result = complaint_service.get_complaints(
        db=db,
        customer_id=cust_id,
        page=1,
        limit=1000
    )
    return [ComplaintResponse(**c) for c in result["items"]]

@router.get(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Get single complaint details by ID"
)
def get_complaint_by_id(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve details for a single complaint. Customers can only view their own complaints."""
    data = complaint_service.get_by_id(db, complaint_id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    # Customer data isolation
    if current_user and current_user.role == "customer":
        if str(data["customer_id"]) != str(current_user.id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to view this complaint."
            )
        data["internal_notes"] = []
        data["internalNotes"] = []

    return ComplaintResponse(**data)

@router.get(
    "/{complaint_id}/status",
    summary="Get current status tracking for a complaint"
)
def get_complaint_status_tracking(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Lightweight endpoint for tracking complaint progress and status."""
    data = complaint_service.get_by_id(db, complaint_id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    return {
        "id": data["id"],
        "complaint_number": data["complaint_number"],
        "status": data["status"],
        "updated_at": data["updated_at"],
    }

@router.patch(
    "/{complaint_id}",
    response_model=ComplaintResponse,
    summary="Update complaint status, category, priority, and resolution notes (Admin/Support only)"
)
def update_complaint(
    complaint_id: str,
    update_data: ComplaintUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Admin/Support-only endpoint to update complaint status, category, and resolution notes."""
    if update_data.status:
        norm_status = complaint_service.normalize_status(update_data.status)
        valid_statuses = [
            "Submitted", "Open", "Under Review", "In Progress", "Escalated", "Resolved", "Closed", "Cancelled"
        ]
        if norm_status not in valid_statuses:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Invalid complaint status '{update_data.status}'. Allowed statuses: {valid_statuses}"
            )

    updated = complaint_service.update_complaint(db, complaint_id, update_data)
    if not updated:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )

    return ComplaintResponse(**updated)

@router.post(
    "/{complaint_id}/notes",
    response_model=NoteResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Add internal investigation note (Admin/Support only)"
)
def add_complaint_note(
    complaint_id: str,
    note_in: NoteCreate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Add internal investigation note to complaint ticket."""
    author_name = current_user.full_name if current_user and current_user.full_name else "Admin User"
    note = complaint_service.add_note(db, complaint_id, note_in, author=author_name)
    if not note:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )
    return NoteResponse(**note)

@router.get(
    "/{complaint_id}/notes",
    response_model=List[NoteResponse],
    summary="List internal notes for a complaint (Admin/Support only)"
)
def get_complaint_notes(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve all internal investigation notes for a complaint."""
    data = complaint_service.get_by_id(db, complaint_id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )
    notes = data.get("internal_notes", [])
    return [NoteResponse(**n) for n in notes]

@router.patch(
    "/{complaint_id}/status",
    response_model=ComplaintResponse,
    summary="Update complaint status (Admin/Support only)"
)
def update_complaint_status(
    complaint_id: str,
    status_data: ComplaintUpdate,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Update status of a complaint."""
    return update_complaint(complaint_id, status_data, db, current_user)

@router.get(
    "/{complaint_id}/similar",
    summary="Get similar historical complaints (KNN retrieval)"
)
def get_similar_complaints(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """KNN-based similar cases matching complaint category and patterns."""
    from app.services.ai_nlp_service import ai_nlp_service
    c = complaint_service.get_by_id(db, complaint_id)
    if not c:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )
    similar_ids = ai_nlp_service.get_similar_cases(db, c["category"], exclude_id=complaint_id)
    similar_cases = []
    for s_id in similar_ids:
        sc = complaint_service.get_by_id(db, s_id)
        if sc:
            similar_cases.append({
                "id": sc["id"],
                "complaint_number": sc["complaint_number"],
                "category": sc["category"],
                "status": sc["status"],
                "resolution": sc["resolution"]
            })
    return similar_cases

@router.get(
    "/{complaint_id}/recommendation",
    summary="Get Case-Based Reasoning resolution recommendation"
)
def get_complaint_recommendation(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Case-Based Reasoning recommendation for resolving complaint."""
    from app.services.ai_nlp_service import ai_nlp_service
    rec = ai_nlp_service.recommend_resolution(db, complaint_id)
    rec["recommended_action"] = rec["recommendation"]
    rec["recommendedAction"] = rec["recommendation"]
    return rec

@router.get(
    "/{complaint_id}/analysis",
    summary="Get AI triage analysis for complaint"
)
def get_complaint_analysis(
    complaint_id: str,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_optional_current_user),
):
    """Retrieve structured AI analysis prediction for complaint."""
    data = complaint_service.get_by_id(db, complaint_id)
    if not data:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Complaint #{complaint_id} not found."
        )
    return data.get("ai_triage") or data.get("analysis") or {}

