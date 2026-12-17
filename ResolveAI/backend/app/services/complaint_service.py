import json
import uuid
from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, asc
from app.models.complaint import Complaint, InternalNote, AiTriagePrediction
from app.models.customer import Customer
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate, NoteCreate
from app.services.ai_nlp_service import ai_nlp_service

class ComplaintService:
    @staticmethod
    def get_complaints(
        db: Session,
        search: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        sentiment: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        limit: int = 10
    ) -> Dict[str, Any]:
        query = db.query(Complaint)

        if search:
            search_fmt = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    Complaint.id.ilike(search_fmt),
                    Complaint.customer_name.ilike(search_fmt),
                    Complaint.complaint_text.ilike(search_fmt),
                    Complaint.category.ilike(search_fmt)
                )
            )

        if category and category != "All":
            query = query.filter(Complaint.category == category)
        if status and status != "All":
            query = query.filter(Complaint.status == status)
        if priority and priority != "All":
            query = query.filter(Complaint.priority == priority)
        if sentiment and sentiment != "All":
            query = query.filter(Complaint.sentiment == sentiment)

        total = query.count()

        # Sorting
        sort_col = getattr(Complaint, sort_by, Complaint.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_col))
        else:
            query = query.order_by(asc(sort_col))

        offset = (page - 1) * limit
        items = query.offset(offset).limit(limit).all()

        # Format items with structured AI triage and notes
        formatted = []
        for c in items:
            formatted.append(ComplaintService._format_complaint(c))

        return {
            "items": formatted,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1
        }

    @staticmethod
    def get_by_id(db: Session, complaint_id: str) -> Optional[Dict[str, Any]]:
        c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not c:
            return None
        return ComplaintService._format_complaint(c)

    @staticmethod
    def create_complaint(db: Session, data: ComplaintCreate) -> Dict[str, Any]:
        # Generate complaint ID
        count = db.query(Complaint).count()
        new_id = f"CMP-2026-{8800 + count + 1}"

        complaint = Complaint(
            id=new_id,
            customer_id=data.customer_id,
            customer_name=data.customer_name,
            customer_email=data.customer_email,
            complaint_text=data.complaint_text,
            category=data.category or "Other",
            sentiment=data.sentiment or "Neutral",
            priority=data.priority or "Medium",
            status=data.status or "Open",
            resolution=data.resolution or "",
            assigned_to=data.assigned_to or "Unassigned"
        )
        db.add(complaint)
        db.flush()

        # Automatically generate AI Triage Prediction
        ai_data = ai_nlp_service.analyze_text(data.complaint_text)
        prediction = AiTriagePrediction(
            id=f"ai-{new_id}",
            complaint_id=new_id,
            is_simulated=ai_data["is_simulated"],
            suggested_category=ai_data["suggested_category"],
            confidence_score=ai_data["confidence_score"],
            sentiment_score=ai_data["sentiment_score"],
            predicted_priority=ai_data["predicted_priority"],
            keywords_json=json.dumps(ai_data["keywords"]),
            entities_json=json.dumps(ai_data["extracted_entities"]),
            similar_complaints_json=json.dumps(["CMP-2026-8801"]),
            recommended_resolution=ai_data["recommended_resolution"],
            root_cause_cluster=ai_data["root_cause_cluster"],
            summary=ai_data["summary"]
        )
        db.add(prediction)
        db.commit()
        db.refresh(complaint)

        return ComplaintService._format_complaint(complaint)

    @staticmethod
    def update_complaint(db: Session, complaint_id: str, updates: ComplaintUpdate) -> Optional[Dict[str, Any]]:
        c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not c:
            return None

        update_dict = updates.model_dump(exclude_unset=True)
        for key, val in update_dict.items():
            setattr(c, key, val)

        db.commit()
        db.refresh(c)
        return ComplaintService._format_complaint(c)

    @staticmethod
    def add_note(db: Session, complaint_id: str, note_data: NoteCreate) -> Optional[Dict[str, Any]]:
        c = db.query(Complaint).filter(Complaint.id == complaint_id).first()
        if not c:
            return None

        note_id = f"note-{uuid.uuid4().hex[:8]}"
        note = InternalNote(
            id=note_id,
            complaint_id=complaint_id,
            author=note_data.author or "Admin User",
            text=note_data.text
        )
        db.add(note)
        db.commit()
        db.refresh(note)

        return {
            "id": note.id,
            "author": note.author,
            "text": note.text,
            "timestamp": note.timestamp
        }

    @staticmethod
    def _format_complaint(c: Complaint) -> Dict[str, Any]:
        notes = [
            {"id": n.id, "author": n.author, "text": n.text, "timestamp": n.timestamp}
            for n in c.internal_notes
        ]

        ai_triage = None
        if c.ai_triage:
            ai_triage = {
                "is_simulated": c.ai_triage.is_simulated,
                "suggested_category": c.ai_triage.suggested_category,
                "confidence_score": c.ai_triage.confidence_score,
                "sentiment_score": c.ai_triage.sentiment_score,
                "predicted_priority": c.ai_triage.predicted_priority,
                "keywords": json.loads(c.ai_triage.keywords_json or "[]"),
                "extracted_entities": json.loads(c.ai_triage.entities_json or "[]"),
                "similar_complaints": json.loads(c.ai_triage.similar_complaints_json or "[]"),
                "recommended_resolution": c.ai_triage.recommended_resolution,
                "root_cause_cluster": c.ai_triage.root_cause_cluster,
                "summary": c.ai_triage.summary
            }

        return {
            "id": c.id,
            "customer_id": c.customer_id,
            "customerId": c.customer_id,
            "customer_name": c.customer_name,
            "customerName": c.customer_name,
            "customer_email": c.customer_email,
            "customerEmail": c.customer_email,
            "order_id": getattr(c, "order_id", None),
            "orderId": getattr(c, "order_id", None),
            "product_id": getattr(c, "product_id", None),
            "productId": getattr(c, "product_id", None),
            "product_name": getattr(c, "product_name", None),
            "productName": getattr(c, "product_name", None),
            "collection": getattr(c, "collection", None),
            "product_category": getattr(c, "collection", None),
            "complaint_text": c.complaint_text,
            "complaintText": c.complaint_text,
            "category": c.category,
            "sentiment": c.sentiment,
            "priority": c.priority,
            "status": c.status,
            "resolution": c.resolution,
            "assigned_to": c.assigned_to,
            "assignedTo": c.assigned_to,
            "created_at": c.created_at,
            "createdTimestamp": c.created_at.isoformat() if hasattr(c.created_at, "isoformat") else str(c.created_at),
            "updated_at": c.updated_at,
            "updatedTimestamp": c.updated_at.isoformat() if hasattr(c.updated_at, "isoformat") else str(c.updated_at),
            "internal_notes": notes,
            "internalNotes": notes,
            "ai_triage": ai_triage,
            "aiTriage": ai_triage
        }

complaint_service = ComplaintService()
