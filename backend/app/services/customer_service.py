from typing import Optional, List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.models.customer import Customer
from app.models.complaint import Complaint

class CustomerService:
    @staticmethod
    def get_customers(db: Session, search: Optional[str] = None) -> List[Dict[str, Any]]:
        query = db.query(Customer)
        if search:
            search_fmt = f"%{search.lower()}%"
            query = query.filter(
                or_(
                    Customer.id.ilike(search_fmt),
                    Customer.name.ilike(search_fmt),
                    Customer.email.ilike(search_fmt)
                )
            )
        customers = query.all()

        results = []
        for c in customers:
            total_comp = len(c.complaints)
            resolved_comp = sum(1 for comp in c.complaints if comp.status in ["Resolved", "Closed"])
            pending_comp = total_comp - resolved_comp

            results.append({
                "id": c.id,
                "user_id": c.user_id,
                "name": c.name,
                "email": c.email,
                "phone": c.phone,
                "location": c.location,
                "tier": c.tier,
                "member_since": c.member_since,
                "lifetime_orders": c.lifetime_orders,
                "total_spent": c.total_spent,
                "sentiment_trend": c.sentiment_trend,
                "notes": c.notes,
                "total_complaints": total_comp,
                "resolved_complaints": resolved_comp,
                "pending_complaints": pending_comp,
                "created_at": c.created_at
            })

        return results

    @staticmethod
    def get_by_id(db: Session, customer_id: str) -> Optional[Dict[str, Any]]:
        c = db.query(Customer).filter(Customer.id == customer_id).first()
        if not c:
            # Check by user_id
            c = db.query(Customer).filter(Customer.user_id == customer_id).first()
            if not c:
                return None

        total_comp = len(c.complaints)
        resolved_comp = sum(1 for comp in c.complaints if comp.status in ["Resolved", "Closed"])
        pending_comp = total_comp - resolved_comp

        return {
            "id": c.id,
            "user_id": c.user_id,
            "name": c.name,
            "email": c.email,
            "phone": c.phone,
            "location": c.location,
            "tier": c.tier,
            "member_since": c.member_since,
            "lifetime_orders": c.lifetime_orders,
            "total_spent": c.total_spent,
            "sentiment_trend": c.sentiment_trend,
            "notes": c.notes,
            "total_complaints": total_comp,
            "resolved_complaints": resolved_comp,
            "pending_complaints": pending_comp,
            "created_at": c.created_at
        }

customer_service = CustomerService()
