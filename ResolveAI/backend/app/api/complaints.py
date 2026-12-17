from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session
from typing import Optional
from app.db.session import get_db
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate, NoteCreate, ComplaintResponse, ComplaintListResponse
from app.services.complaint_service import complaint_service

router = APIRouter(prefix="/complaints", tags=["Complaints"])

@router.get("", response_model=ComplaintListResponse)
def list_complaints(
    search: Optional[str] = None,
    category: Optional[str] = None,
    status: Optional[str] = None,
    priority: Optional[str] = None,
    sentiment: Optional[str] = None,
    sortBy: str = Query("created_at", alias="sortBy"),
    sortOrder: str = Query("desc", alias="sortOrder"),
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """
    Search, filter, sort, and paginate complaints with NLP triage enrichment.
    """
    # map frontend sort fields to model fields if necessary
    field_map = {
        "createdTimestamp": "created_at",
        "customerName": "customer_name",
        "category": "category",
        "status": "status",
        "priority": "priority",
        "sentiment": "sentiment",
        "id": "id"
    }
    mapped_sort = field_map.get(sortBy, sortBy)

    return complaint_service.get_complaints(
        db=db,
        search=search,
        category=category,
        status=status,
        priority=priority,
        sentiment=sentiment,
        sort_by=mapped_sort,
        sort_order=sortOrder,
        page=page,
        limit=limit
    )

@router.get("/{complaint_id}", response_model=ComplaintResponse)
def get_complaint(complaint_id: str, db: Session = Depends(get_db)):
    """
    Retrieve single complaint details, customer context, audit notes, and AI diagnosis.
    """
    complaint = complaint_service.get_by_id(db, complaint_id)
    if not complaint:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Complaint {complaint_id} not found")
    return complaint

@router.post("", response_model=ComplaintResponse, status_code=status.HTTP_201_CREATED)
def create_complaint(complaint_data: ComplaintCreate, db: Session = Depends(get_db)):
    """
    Log a new complaint and automatically execute AI pre-triage prediction.
    """
    return complaint_service.create_complaint(db, complaint_data)

@router.patch("/{complaint_id}", response_model=ComplaintResponse)
def update_complaint(complaint_id: str, updates: ComplaintUpdate, db: Session = Depends(get_db)):
    """
    Update complaint lifecycle status, priority, category assignment, or resolution statement.
    """
    updated = complaint_service.update_complaint(db, complaint_id, updates)
    if not updated:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Complaint {complaint_id} not found")
    return updated

@router.post("/{complaint_id}/notes")
def add_internal_note(complaint_id: str, note_data: NoteCreate, db: Session = Depends(get_db)):
    """
    Append an internal investigation note to the complaint audit trail.
    """
    note = complaint_service.add_note(db, complaint_id, note_data)
    if not note:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Complaint {complaint_id} not found")
    return note
