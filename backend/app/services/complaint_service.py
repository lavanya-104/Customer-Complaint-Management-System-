import json
import uuid
from datetime import datetime, timezone
from typing import Optional, List, Dict, Any, Union
from sqlalchemy.orm import Session
from sqlalchemy import or_, desc, asc, func

from app.models.complaint import Complaint, ComplaintStatus
from app.models.note import InternalNote
from app.models.ai import AiTriagePrediction
from app.models.user import User
from app.models.customer import Customer
from app.models.order import Order
from app.models.product import Product
from app.schemas.complaint import ComplaintCreate, ComplaintUpdate, NoteCreate
from app.services.ai_nlp_service import ai_nlp_service

STATUS_ALIASES = {
    "submitted": "Submitted",
    "open": "Open",
    "under review": "Under Review",
    "under_review": "Under Review",
    "review": "Under Review",
    "in progress": "In Progress",
    "in_progress": "In Progress",
    "progress": "In Progress",
    "escalated": "Escalated",
    "resolved": "Resolved",
    "closed": "Closed",
    "cancelled": "Cancelled",
    "canceled": "Cancelled",
}

class ComplaintService:
    @staticmethod
    def normalize_status(raw_status: str) -> str:
        if not raw_status:
            return "Submitted"
        norm = raw_status.strip().lower()
        return STATUS_ALIASES.get(norm, raw_status.strip().title())

    @staticmethod
    def get_complaints(
        db: Session,
        customer_id: Optional[str] = None,
        search: Optional[str] = None,
        category: Optional[str] = None,
        status: Optional[str] = None,
        priority: Optional[str] = None,
        sentiment: Optional[str] = None,
        sort_by: str = "created_at",
        sort_order: str = "desc",
        page: int = 1,
        limit: int = 20
    ) -> Dict[str, Any]:
        query = db.query(Complaint)

        # Customer isolation filter
        if customer_id is not None:
            try:
                c_id_int = int(customer_id)
                query = query.filter(Complaint.customer_id == c_id_int)
            except (ValueError, TypeError):
                query = query.filter(Complaint.customer_record_id == str(customer_id))


        if search:
            search_fmt = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    Complaint.id.ilike(search_fmt),
                    Complaint.customer_name.ilike(search_fmt),
                    Complaint.description.ilike(search_fmt),
                    Complaint.category.ilike(search_fmt),
                    Complaint.product_name.ilike(search_fmt)
                )
            )

        if category and category != "All":
            query = query.filter(func.lower(Complaint.category) == category.strip().lower())

        if status and status != "All":
            norm_s = ComplaintService.normalize_status(status)
            query = query.filter(
                or_(
                    Complaint.status == norm_s,
                    Complaint.status.ilike(f"%{status.strip()}%")
                )
            )

        if priority and priority != "All":
            query = query.filter(func.lower(Complaint.priority) == priority.strip().lower())

        if sentiment and sentiment != "All":
            query = query.filter(func.lower(Complaint.sentiment) == sentiment.strip().lower())

        total = query.count()

        # Sorting
        sort_col = getattr(Complaint, sort_by, Complaint.created_at)
        if sort_order.lower() == "desc":
            query = query.order_by(desc(sort_col))
        else:
            query = query.order_by(asc(sort_col))

        offset = (page - 1) * limit
        items = query.offset(offset).limit(limit).all()

        formatted = [ComplaintService.format_complaint(c, db) for c in items]

        return {
            "items": formatted,
            "total": total,
            "page": page,
            "limit": limit,
            "total_pages": (total + limit - 1) // limit if limit > 0 else 1
        }

    @staticmethod
    def get_by_id(db: Session, complaint_id: str) -> Optional[Dict[str, Any]]:
        # Check direct ID match
        c = db.query(Complaint).filter(Complaint.id == str(complaint_id)).first()
        if not c:
            # Check CMP-0001 format if number provided
            if str(complaint_id).isdigit():
                formatted_num = f"CMP-{int(complaint_id):04d}"
                c = db.query(Complaint).filter(Complaint.id == formatted_num).first()
        if not c:
            return None
        return ComplaintService.format_complaint(c, db)

    @staticmethod
    def create_complaint(
        db: Session,
        data: ComplaintCreate,
        current_user: Optional[User] = None
    ) -> Dict[str, Any]:
        # Determine customer identity
        user_name = current_user.full_name if current_user else (data.customer_name or "Anonymous Customer")
        user_email = current_user.email if current_user else (data.customer_email or "customer@example.com")
        
        # Resolve user
        matched_user = None
        if current_user:
            matched_user = current_user
        else:
            matched_user = db.query(User).filter(User.email == user_email).first()

        user_id = matched_user.id if matched_user else 1

        # Resolve Customer profile if exists
        cust_profile = db.query(Customer).filter(
            or_(Customer.user_id == user_id, Customer.email == user_email)
        ).first()
        cust_record_id = cust_profile.id if cust_profile else None
        if cust_profile and not cust_profile.user_id:
            cust_profile.user_id = user_id
            db.flush()


        # Validate order reference if provided
        valid_order_id = None
        if data.order_id:
            order = db.query(Order).filter(Order.id == data.order_id).first()
            if order:
                valid_order_id = order.id

        # Validate product reference if provided
        product_name = None
        if data.product_id:
            prod = db.query(Product).filter(Product.id == data.product_id).first()
            if prod:
                product_name = prod.name

        # Generate unique Complaint ID
        total_count = db.query(Complaint).count()
        new_id = f"CMP-2026-{8800 + total_count + 1}"

        # Run AI/NLP analysis on complaint text
        desc_text = data.resolved_description
        ai_data = ai_nlp_service.analyze_text(desc_text)

        complaint = Complaint(
            id=new_id,
            customer_id=user_id,
            customer_record_id=cust_record_id,
            customer_name=user_name,
            customer_email=user_email,
            order_id=valid_order_id,
            product_id=data.product_id,
            product_name=product_name,
            category=data.category if (data.category and data.category != "Other") else ai_data.get("suggested_category", "Other"),
            description=desc_text,
            sentiment=ai_data.get("sentiment", "Neutral"),
            priority=ai_data.get("predicted_priority", "Medium"),
            status="Submitted",
            resolution_notes="",
            assigned_to="Unassigned",
            attachment_url=data.attachment_url,
            created_at=datetime.now(timezone.utc),
            updated_at=datetime.now(timezone.utc)
        )
        db.add(complaint)
        db.flush()

        # Create linked AI triage record
        prediction = AiTriagePrediction(
            id=f"ai-{new_id}",
            complaint_id=new_id,
            is_simulated=ai_data.get("is_simulated", True),
            suggested_category=ai_data.get("suggested_category"),
            confidence_score=ai_data.get("confidence_score", 0.88),
            sentiment=ai_data.get("sentiment", "Neutral"),
            sentiment_score=ai_data.get("sentiment_score", -0.4),
            predicted_priority=ai_data.get("predicted_priority", "Medium"),
            keywords_json=json.dumps(ai_data.get("keywords", [])),
            entities_json=json.dumps(ai_data.get("extracted_entities", [])),
            similar_complaints_json=json.dumps(ai_nlp_service.get_similar_cases(db, complaint.category, exclude_id=new_id)),
            recommended_resolution=ai_data.get("recommended_resolution"),
            root_cause_cluster=ai_data.get("root_cause_cluster"),
            summary=ai_data.get("summary"),
            model_version=ai_nlp_service.model_version if not ai_data.get("is_simulated") else "v1.0-rules",
            created_at=datetime.now(timezone.utc)
        )
        db.add(prediction)
        db.commit()
        db.refresh(complaint)

        return ComplaintService.format_complaint(complaint, db)

    @staticmethod
    def update_complaint(
        db: Session,
        complaint_id: str,
        updates: ComplaintUpdate
    ) -> Optional[Dict[str, Any]]:
        c = db.query(Complaint).filter(Complaint.id == str(complaint_id)).first()
        if not c and str(complaint_id).isdigit():
            c = db.query(Complaint).filter(Complaint.id == f"CMP-{int(complaint_id):04d}").first()
        if not c:
            return None

        if updates.status:
            c.status = ComplaintService.normalize_status(updates.status)

        if updates.category:
            c.category = updates.category.strip()

        if updates.priority:
            c.priority = updates.priority.strip()

        if updates.sentiment:
            c.sentiment = updates.sentiment.strip()

        res_note = updates.resolution_notes or updates.resolution
        if res_note is not None:
            c.resolution_notes = res_note.strip()

        assigned = updates.assigned_to or updates.assignedTo
        if assigned is not None:
            c.assigned_to = assigned.strip()

        c.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(c)

        if updates.status or res_note is not None:
            try:
                from app.services.complaint_resolution_engine import invalidate_engine_index
                invalidate_engine_index()
            except Exception:
                pass

        return ComplaintService.format_complaint(c, db)

    @staticmethod
    def add_note(
        db: Session,
        complaint_id: str,
        note_data: NoteCreate,
        author: str = "Admin User"
    ) -> Optional[Dict[str, Any]]:
        c = db.query(Complaint).filter(Complaint.id == str(complaint_id)).first()
        if not c and str(complaint_id).isdigit():
            c = db.query(Complaint).filter(Complaint.id == f"CMP-{int(complaint_id):04d}").first()
        if not c:
            return None

        note_id = f"note-{uuid.uuid4().hex[:8]}"
        note = InternalNote(
            id=note_id,
            complaint_id=c.id,
            author=note_data.author or author,
            text=note_data.resolved_text,
            timestamp=datetime.now(timezone.utc)
        )
        db.add(note)
        c.updated_at = datetime.now(timezone.utc)
        db.commit()
        db.refresh(note)

        return {
            "id": note.id,
            "author": note.author,
            "text": note.text,
            "timestamp": note.timestamp
        }

    @staticmethod
    def format_complaint(c: Complaint, db: Session) -> Dict[str, Any]:
        # Complaint Number formatting
        c_num = c.id
        date_str = c.created_at.strftime("%B %d, %Y") if c.created_at else "Recent"

        # Lookup product name and collection if missing
        prod_name = c.product_name
        collection_name = "Living Room"
        if c.product_id:
            p = db.query(Product).filter(Product.id == c.product_id).first()
            if p:
                if not prod_name:
                    prod_name = p.name
                if p.category:
                    collection_name = p.category

        # Internal notes formatting
        notes = [
            {"id": n.id, "author": n.author, "text": n.text, "timestamp": n.timestamp}
            for n in (c.internal_notes or [])
        ]

        # AI Triage formatting
        ai_triage = None
        analysis_resp = None
        if c.ai_triage:
            at = c.ai_triage
            ai_triage = {
                "is_simulated": at.is_simulated,
                "suggested_category": at.suggested_category,
                "confidence_score": at.confidence_score,
                "sentiment": at.sentiment,
                "sentiment_score": at.sentiment_score,
                "predicted_priority": at.predicted_priority,
                "keywords": json.loads(at.keywords_json or "[]"),
                "extracted_entities": json.loads(at.entities_json or "[]"),
                "similar_complaints": json.loads(at.similar_complaints_json or "[]"),
                "recommended_resolution": at.recommended_resolution,
                "root_cause_cluster": at.root_cause_cluster,
                "summary": at.summary
            }
            analysis_resp = {
                "id": at.id,
                "complaint_id": c.id,
                "complaintId": c.id,
                "predicted_category": at.suggested_category or c.category,
                "predictedCategory": at.suggested_category or c.category,
                "sentiment": at.sentiment,
                "confidence": at.confidence_score,
                "model_version": at.model_version,
                "modelVersion": at.model_version,
                "created_at": at.created_at
            }

        # Customer summary
        customer_summary = None
        if c.customer:
            customer_summary = {
                "id": c.customer.id,
                "full_name": c.customer.full_name,
                "fullName": c.customer.full_name,
                "email": c.customer.email,
                "role": c.customer.role
            }
        else:
            customer_summary = {
                "id": c.customer_id,
                "full_name": c.customer_name,
                "fullName": c.customer_name,
                "email": c.customer_email,
                "role": "customer"
            }

        # Order summary
        order_summary = None
        if c.order:
            order_summary = {
                "id": c.order.id,
                "order_number": f"ORD-{c.order.id:04d}",
                "orderNumber": f"ORD-{c.order.id:04d}",
                "total_amount": c.order.total_amount,
                "totalAmount": c.order.total_amount,
                "status": c.order.status,
                "created_at": c.order.created_at
            }

        return {
            "id": c.id,
            "complaint_number": c_num,
            "complaintNumber": c_num,
            "customer_id": c.customer_id,
            "customerId": c.customer_id,
            "customer_name": c.customer_name,
            "customerName": c.customer_name,
            "customer_email": c.customer_email,
            "customerEmail": c.customer_email,
            "order_id": c.order_id,
            "orderId": c.order_id,
            "product_id": c.product_id,
            "productId": c.product_id,
            "product_name": prod_name,
            "productName": prod_name,
            "collection": collection_name,
            "product_category": collection_name,
            "category": c.category,
            "description": c.description,
            "complaint_text": c.description,
            "complaintText": c.description,
            "sentiment": c.sentiment,
            "priority": c.priority,
            "status": c.status,
            "resolution": c.resolution_notes or "",
            "resolution_notes": c.resolution_notes or "",
            "resolutionNotes": c.resolution_notes or "",
            "assigned_to": c.assigned_to or "Unassigned",
            "assignedTo": c.assigned_to or "Unassigned",
            "attachment_url": c.attachment_url,
            "attachmentUrl": c.attachment_url,
            "date": date_str,
            "created_at": c.created_at,
            "createdAt": c.created_at,
            "updated_at": c.updated_at,
            "updatedAt": c.updated_at,
            "createdTimestamp": c.created_at.isoformat() if c.created_at else None,
            "updatedTimestamp": c.updated_at.isoformat() if c.updated_at else None,
            "internal_notes": notes,
            "internalNotes": notes,
            "ai_triage": ai_triage,
            "aiTriage": ai_triage,
            "analysis": analysis_resp,
            "customer": customer_summary,
            "order": order_summary
        }

complaint_service = ComplaintService()
