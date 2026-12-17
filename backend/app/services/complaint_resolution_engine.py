"""
GoodSpace Hybrid Complaint Resolution Engine
Adapted from validated Colab implementation (CELL 18).

Provides:
- Explainable operational resolution playbooks for 8 dispute domains
- Robust category normalization for ResolveAI's canonical categories
- Reusable TF-IDF unigram/bigram vectorizer and cosine similarity ranking
- Historical resolved case retrieval from PostgreSQL
- Structured CBR recommendation response and draft resolution trail
- Human decision feedback hook with index invalidation
"""

from __future__ import annotations

import logging
import re
from datetime import date, datetime, timezone
from typing import Any, Dict, List, Optional, Sequence
from sqlalchemy.orm import Session
from sqlalchemy import func

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

logger = logging.getLogger(__name__)

# =========================================================================
# 1. Explainable Resolution Playbooks (Colab Cell 18)
# =========================================================================

RESOLUTION_PLAYBOOKS: Dict[str, Dict[str, Any]] = {
    "product_quality": {
        "action": "inspect_product_and_check_warranty",
        "resolution": (
            "Verify the product defect and order details. Check the applicable "
            "warranty/return policy, then recommend an eligible repair, replacement, "
            "or refund."
        ),
        "checks": [
            "Verify the order and product/SKU",
            "Confirm the reported defect",
            "Check warranty, return window, and replacement availability",
            "Present eligible options to the customer",
        ],
    },
    "damaged_product": {
        "action": "verify_damage_and_check_return_options",
        "resolution": (
            "Verify the damage and order details, then check eligibility for a "
            "replacement or refund under the applicable policy."
        ),
        "checks": [
            "Verify order and item",
            "Review evidence if required",
            "Check policy eligibility",
        ],
    },
    "wrong_item": {
        "action": "compare_received_item_with_order",
        "resolution": (
            "Compare the received item with the order record and recommend the "
            "eligible exchange, return, or correction process."
        ),
        "checks": [
            "Verify ordered and received items",
            "Confirm mismatch",
            "Check exchange/return policy",
        ],
    },
    "missing_item": {
        "action": "investigate_missing_order_item",
        "resolution": (
            "Compare order items with shipment and delivery records. Investigate "
            "the missing item before recommending reshipment or another remedy."
        ),
        "checks": [
            "Check order line items",
            "Check shipment records",
            "Check delivery evidence",
        ],
    },
    "delivery_issue": {
        "action": "check_shipment_and_escalate_if_overdue",
        "resolution": (
            "Check tracking events and expected delivery. Escalate the shipment "
            "if it is stalled or overdue."
        ),
        "checks": [
            "Check tracking status",
            "Verify expected delivery",
            "Escalate if overdue",
        ],
    },
    "payment_issue": {
        "action": "verify_payment_transaction",
        "resolution": (
            "Check payment and transaction records. Investigate failed or duplicate "
            "charges before recommending any financial action."
        ),
        "checks": [
            "Verify transaction",
            "Check duplicate charges",
            "Follow payment policy",
        ],
    },
    "refund_request": {
        "action": "check_refund_eligibility",
        "resolution": (
            "Check order status, return eligibility, and whether a refund is already "
            "pending or completed before recommending the next step."
        ),
        "checks": [
            "Verify order status",
            "Check refund eligibility",
            "Check existing refund transactions",
        ],
    },
    "other": {
        "action": "review_and_route_complaint",
        "resolution": (
            "Review the complaint, confirm the customer's desired outcome, and "
            "route it to the appropriate support team."
        ),
        "checks": [
            "Review complaint",
            "Verify order details",
            "Confirm desired outcome",
        ],
    },
}

# =========================================================================
# 2. Category Normalization (Colab Cell 18 + ResolveAI 6-Category Mapping)
# =========================================================================

def normalise_category(value: Any) -> str:
    """Normalize input category to one of the 8 canonical playbook keys."""
    raw = re.sub(r"[^a-z0-9]+", "_", str(value or "").strip().lower()).strip("_")
    aliases: Dict[str, str] = {
        # Colab original aliases
        "product_quality_issue": "product_quality",
        "product_defect": "product_quality",
        "quality_issue": "product_quality",
        "incorrect_item": "wrong_item",
        "late_delivery": "delivery_issue",
        "shipping_delay": "delivery_issue",
        "shipping": "delivery_issue",
        "transit_delay": "delivery_issue",
        # ResolveAI Core Categories
        "delivery": "delivery_issue",
        "payment": "payment_issue",
        "double_charge": "payment_issue",
        "returns_refunds": "refund_request",
        "return_refund": "refund_request",
        "returns_and_refunds": "refund_request",
        "returns": "refund_request",
        "refunds": "refund_request",
        "refund": "refund_request",
        "customer_service": "other",
        "customer_support": "other",
        # Product & Physical issues
        "damaged_product": "damaged_product",
        "damaged_item": "damaged_product",
        "damaged": "damaged_product",
        "damage": "damaged_product",
        "broken_item": "damaged_product",
        "missing_item": "missing_item",
        "missing_part": "missing_item",
        "missing": "missing_item",
        "order_cancellation": "other",
        "cancellation": "other",
    }
    raw = aliases.get(raw, raw)
    return raw if raw in RESOLUTION_PLAYBOOKS else "other"


def join_text(*parts: Any) -> str:
    """Join non-empty text strings with a single space."""
    return " ".join(str(p).strip() for p in parts if p is not None and str(p).strip())


def safe_date(value: Any) -> Optional[str]:
    """Safely convert datetime/date objects or strings to ISO format."""
    if value is None or value == "":
        return None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)


# =========================================================================
# 3. Hybrid Complaint Resolution Engine (Colab Cell 18)
# =========================================================================

class ComplaintResolutionEngine:
    """
    Case-Based Reasoning (CBR) and Playbook Hybrid Engine.
    Uses TF-IDF unigram/bigram features and cosine similarity to find
    similar resolved historical cases and generate structured recommendations.
    """

    def __init__(
        self,
        historical_cases: Optional[Sequence[Dict[str, Any]]] = None,
        min_similarity: float = 0.10,
        max_similar_cases: int = 3,
    ):
        self.min_similarity = min_similarity
        self.max_similar_cases = max_similar_cases
        self.cases: List[Dict[str, Any]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.case_matrix: Any = None
        self.load_historical_cases(historical_cases or [])

    def load_historical_cases(self, historical_cases: Sequence[Dict[str, Any]]) -> None:
        """
        Index only resolved historical cases that have recorded resolutions.
        Excludes open cases and cases with empty resolutions.
        """
        self.cases = []

        for item in historical_cases:
            resolution = str(item.get("resolution") or item.get("resolution_notes") or "").strip()
            status = str(item.get("status") or "").strip().lower()

            if status not in {"resolved", "closed", "completed"}:
                continue
            if not resolution:
                continue
            if not item.get("complaint_id") or not item.get("narrative"):
                continue

            case = dict(item)
            case["resolution"] = resolution
            case["category_key"] = normalise_category(case.get("category"))
            case["search_text"] = join_text(
                case.get("narrative"),
                case.get("category"),
                case.get("product"),
                case.get("collection"),
            )
            self.cases.append(case)

        # Build reusable TF-IDF vectors only when there is at least one eligible case.
        if self.cases:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                sublinear_tf=True,
            )
            self.case_matrix = self.vectorizer.fit_transform(
                [case["search_text"] for case in self.cases]
            )
        else:
            self.vectorizer = None
            self.case_matrix = None

    def retrieve_similar_cases(self, complaint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Return similar resolved cases ranked by text similarity and category boost."""
        if self.vectorizer is None or self.case_matrix is None or not self.cases:
            return []

        query = join_text(
            complaint.get("narrative"),
            complaint.get("category"),
            complaint.get("product"),
            complaint.get("collection"),
        )
        if not query.strip():
            return []

        try:
            query_vector = self.vectorizer.transform([query])
            if query_vector.nnz == 0:
                # Unseen vocabulary with no match in historical corpus
                return []
            scores = cosine_similarity(query_vector, self.case_matrix).ravel()
        except Exception as e:
            logger.warning(f"[ComplaintResolutionEngine] Vector transform error: {e}")
            return []

        current_id = str(complaint.get("complaint_id") or "")
        current_category = normalise_category(complaint.get("category"))
        candidates = []

        for index, score in enumerate(scores):
            case = self.cases[index]
            # Exclude current complaint from retrieval
            if str(case.get("complaint_id")) == current_id:
                continue

            score = float(score)
            if score < self.min_similarity:
                continue

            same_category = case["category_key"] == current_category
            rank_score = score + (0.12 if same_category else 0.0)
            candidates.append((rank_score, score, same_category, case))

        candidates.sort(key=lambda row: row[0], reverse=True)
        return [
            {
                "complaint_id": str(case.get("complaint_id")),
                "category": case.get("category"),
                "product": case.get("product"),
                "collection": case.get("collection"),
                "recorded_resolution": case.get("resolution"),
                "final_outcome": case.get("final_outcome"),
                "similarity": round(score, 3),
                "same_category": same_category,
                "status": case.get("status"),
            }
            for _, score, same_category, case in candidates[: self.max_similar_cases]
        ]

    def recommend(self, complaint: Dict[str, Any]) -> Dict[str, Any]:
        """Build a structured recommendation for the GoodSpace / ResolveAI dashboard."""
        category_key = normalise_category(complaint.get("category"))
        playbook = RESOLUTION_PLAYBOOKS[category_key]
        similar_cases = self.retrieve_similar_cases(complaint)

        recommendation = playbook["resolution"]
        reasoning = [
            f"Selected the '{category_key}' playbook based on the complaint category."
        ]

        customer_request = str(complaint.get("customer_request") or "").strip()
        if customer_request:
            recommendation += (
                f" Customer's stated request: {customer_request}. "
                "Check eligibility and policy before confirming the final remedy."
            )
            reasoning.append("Included the customer's stated request.")

        if similar_cases:
            best = similar_cases[0]
            case_based = {
                "summary": (
                    f"Closest retrieved resolved case: {best['complaint_id']}. "
                    "Review its recorded resolution and outcome before reusing it."
                ),
                "closest_case": best,
                "warning": "Similarity is not a probability or guarantee of a suitable solution.",
            }
            reasoning.append("Retrieved similar resolved cases using TF-IDF cosine similarity.")
        else:
            case_based = {
                "summary": (
                    "No sufficiently similar resolved historical case was found. "
                    "Use the category playbook as a starting point and review manually."
                ),
                "closest_case": None,
                "warning": "No historical solution was invented.",
            }
            reasoning.append("No historical case passed the similarity threshold.")

        review_reasons = []
        if str(complaint.get("sentiment") or "").lower() == "negative":
            review_reasons.append("Negative sentiment: review urgency and response tone.")
        if str(complaint.get("priority") or "").lower() in {"high", "urgent", "critical"}:
            review_reasons.append("High/urgent priority: prioritise human review.")
        if not complaint.get("narrative"):
            review_reasons.append("Complaint narrative is missing.")
        if category_key == "other":
            review_reasons.append("Unrecognised category: manual triage is recommended.")

        model_name = "GoodSpace Hybrid Complaint Resolution Engine"

        # Structured response conforming to Colab Cell 18 contract + dual-case backend compatibility
        res = {
            "complaint": {
                "complaint_id": complaint.get("complaint_id"),
                "customer_name": complaint.get("customer_name"),
                "product": complaint.get("product"),
                "collection": complaint.get("collection"),
                "category": complaint.get("category"),
                "sentiment": complaint.get("sentiment"),
                "priority": complaint.get("priority"),
                "logged_at": safe_date(complaint.get("logged_at")),
                "narrative": complaint.get("narrative"),
            },
            "ai_intelligence": {
                "model_name": model_name,
                "recommended_action": playbook["action"],
                "recommended_resolution": recommendation,
                "required_checks": playbook["checks"],
                "reasoning": reasoning,
                "case_based_recommendation": case_based,
                "similar_cases": similar_cases,
                "similar_cases_found": len(similar_cases),
                "requires_admin_review": True,
                "manual_review_reasons": review_reasons,
            },
            "resolution_trail": {
                "suggested_closure_statement": recommendation,
                "status_after_generation": complaint.get("status", "In Progress"),
                "note": (
                    "Draft only. An authorised admin must commit the resolution "
                    "before the complaint is marked Resolved."
                ),
            },
            # Top-level legacy aliases for backward compatibility with existing tests and clients
            "recommendation": recommendation,
            "recommended_action": playbook["action"],
            "recommended_resolution": recommendation,
            "recommendedAction": playbook["action"],
            "recommendedResolution": recommendation,
            "confidence": round(float(similar_cases[0]["similarity"]), 2) if similar_cases else 0.85,
            "similar_cases_matched": len(similar_cases),
            "similar_complaints": [c["complaint_id"] for c in similar_cases],
            "is_simulated": False,
            "model_name": model_name,
        }
        return res


# =========================================================================
# 4. Database Integration, Case Loading & Reusable Index Management
# =========================================================================

_engine_instance: Optional[ComplaintResolutionEngine] = None
_last_resolved_count: int = -1
_last_max_updated_at: Optional[datetime] = None


def load_historical_cases_from_db(db: Session) -> List[Dict[str, Any]]:
    """
    Query all resolved/closed/completed complaints that have actual recorded
    resolutions in PostgreSQL. Joins Product to obtain collection taxonomy.
    """
    from app.models.complaint import Complaint
    from app.models.product import Product

    resolved_statuses = ["Resolved", "Closed", "Completed"]
    query = (
        db.query(Complaint)
        .filter(
            Complaint.status.in_(resolved_statuses),
            Complaint.resolution_notes.isnot(None),
            Complaint.resolution_notes != "",
        )
        .order_by(Complaint.created_at.desc())
    )
    items = query.all()

    # Pre-cache products for collection lookup
    product_map: Dict[str, str] = {}
    product_ids = [c.product_id for c in items if c.product_id]
    if product_ids:
        products = db.query(Product.id, Product.category).filter(Product.id.in_(product_ids)).all()
        product_map = {p[0]: p[1] for p in products}

    historical: List[Dict[str, Any]] = []
    for c in items:
        narrative = (c.description or "").strip()
        resolution = (c.resolution_notes or "").strip()
        if not narrative or not resolution:
            continue

        collection = product_map.get(c.product_id) if c.product_id else None

        historical.append(
            {
                "complaint_id": str(c.id),
                "narrative": narrative,
                "category": c.category,
                "resolution": resolution,
                "status": c.status,
                "product": c.product_name,
                "collection": collection,
                "final_outcome": None,  # Kept as None when unrecorded, never fabricated
                "logged_at": c.created_at,
            }
        )

    return historical


def get_resolution_engine(db: Optional[Session] = None, force_refresh: bool = False) -> ComplaintResolutionEngine:
    """
    Retrieve singleton instance of ComplaintResolutionEngine.
    Automatically refreshes the TF-IDF index when eligible cases change in PostgreSQL.
    """
    global _engine_instance, _last_resolved_count, _last_max_updated_at

    if _engine_instance is None:
        _engine_instance = ComplaintResolutionEngine()

    if db is not None:
        from app.models.complaint import Complaint
        resolved_statuses = ["Resolved", "Closed", "Completed"]

        # Check count and max updated_at for fast cache invalidation check
        stats = db.query(
            func.count(Complaint.id),
            func.max(Complaint.updated_at)
        ).filter(
            Complaint.status.in_(resolved_statuses),
            Complaint.resolution_notes.isnot(None),
            Complaint.resolution_notes != "",
        ).first()

        current_count = stats[0] if stats else 0
        current_max_updated = stats[1] if stats else None

        needs_refresh = (
            force_refresh
            or current_count != _last_resolved_count
            or current_max_updated != _last_max_updated_at
        )

        if needs_refresh:
            logger.info(
                f"[ComplaintResolutionEngine] Refreshing index from PostgreSQL "
                f"(previous count: {_last_resolved_count}, current count: {current_count})"
            )
            cases = load_historical_cases_from_db(db)
            _engine_instance.load_historical_cases(cases)
            _last_resolved_count = current_count
            _last_max_updated_at = current_max_updated

    return _engine_instance


def invalidate_engine_index() -> None:
    """Force the engine to re-index on next query."""
    global _last_resolved_count, _last_max_updated_at
    _last_resolved_count = -1
    _last_max_updated_at = None


def generate_complaint_recommendation(db: Session, complaint_id: str) -> Dict[str, Any]:
    """
    High-level entry point to recommend resolution for a complaint from PostgreSQL.
    Extracts real database fields without fabricating missing information.
    """
    from app.models.complaint import Complaint
    from app.models.product import Product

    complaint = db.query(Complaint).filter(Complaint.id == str(complaint_id)).first()
    if not complaint:
        # Fallback for unknown complaint ID
        fallback_playbook = RESOLUTION_PLAYBOOKS["other"]
        return {
            "complaint": {
                "complaint_id": str(complaint_id),
                "customer_name": None,
                "product": None,
                "collection": None,
                "category": "Other",
                "sentiment": "Neutral",
                "priority": "Medium",
                "logged_at": None,
                "narrative": "",
            },
            "ai_intelligence": {
                "model_name": "GoodSpace Hybrid Complaint Resolution Engine",
                "recommended_action": fallback_playbook["action"],
                "recommended_resolution": fallback_playbook["resolution"],
                "required_checks": fallback_playbook["checks"],
                "reasoning": ["Complaint not found in database; using standard review playbook."],
                "case_based_recommendation": {
                    "summary": "Complaint record not found.",
                    "closest_case": None,
                    "warning": "No historical data available.",
                },
                "similar_cases": [],
                "similar_cases_found": 0,
                "requires_admin_review": True,
                "manual_review_reasons": ["Complaint record does not exist in database."],
            },
            "resolution_trail": {
                "suggested_closure_statement": fallback_playbook["resolution"],
                "status_after_generation": "Open",
                "note": "Draft only. Review manually.",
            },
            "recommendation": fallback_playbook["resolution"],
            "recommended_action": fallback_playbook["action"],
            "recommended_resolution": fallback_playbook["resolution"],
            "confidence": 0.50,
            "similar_cases_matched": 0,
            "similar_complaints": [],
            "is_simulated": True,
            "model_name": "GoodSpace Hybrid Complaint Resolution Engine",
        }

    # Resolve collection from Product table if linked
    collection = None
    if complaint.product_id:
        prod = db.query(Product).filter(Product.id == complaint.product_id).first()
        if prod:
            collection = prod.category

    complaint_dict = {
        "complaint_id": str(complaint.id),
        "customer_name": complaint.customer_name,
        "product": complaint.product_name,
        "collection": collection,
        "category": complaint.category,
        "sentiment": complaint.sentiment,
        "priority": complaint.priority,
        "logged_at": complaint.created_at,
        "narrative": complaint.description,
        "customer_request": "",
        "status": complaint.status,
    }

    engine = get_resolution_engine(db)
    return engine.recommend(complaint_dict)
