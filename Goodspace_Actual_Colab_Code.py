# Goodspace — code collected from executed Colab cells
# Cells are listed in execution order.
# Review before running: this may include older or failed code.


# ==================== CELL 1 ====================
from __future__ import annotations

from dataclasses import dataclass, asdict
from datetime import date, datetime
from typing import Any, Dict, Iterable, List, Optional, Sequence
import re

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ==================== CELL 2 ====================
"summary": (
    "Compare the received item with the order record and recommend the "
    "eligible exchange, return, or correction process."
),
"checks": [
    "Verify ordered SKU and shipment contents",
    "Confirm the mismatch",
    "Check exchange/return policy and stock availability",
],
    },
    "missing_item": {
"action": "investigate_missing_order_item",
"summary": (
    "Compare order items with shipment and delivery records. Investigate "
    "the missing item before recommending reshipment or another remedy."
),
"checks": [
    "Check order line items",
    "Check package/shipment records",
    "Check delivery evidence and split shipments",
    "Recommend the policy-permitted next step",
],
    },
    "delivery_issue": {
"action": "check_shipment_and_escalate_if_overdue",
"summary": (
    "Check tracking events and the expected delivery date. If the shipment "
    "is stalled or overdue, escalate to the delivery/support team."
),
"checks": [
    "Check tracking status and estimated delivery date",
    "Check for carrier exceptions or delivery attempts",
    "Escalate if overdue or tracking is stalled",
],
    },
    "payment_issue": {
"action": "verify_payment_transaction",
"summary": (
    "Check payment gateway and order transaction records. Investigate a "
    "failed or duplicate charge before recommending any financial action."
),
"checks": [
    "Verify transaction IDs and payment status",
    "Check for duplicate charges or pending authorizations",
    "Follow the approved payment/refund procedure",
],
    },
    "refund_request": {
"action": "check_refund_eligibility",
"summary": (
    "Check order status, return eligibility, and whether a refund is already "
    "pending or completed. Explain the eligible next step."
),
"checks": [
    "Verify order and return status",
    "Check refund policy and eligibility",
    "Check existing refund transactions",
    "Record the decision and expected next step",
],
    },
    "other": {
"action": "review_and_route_complaint",
"summary": (
    "Review the complaint, confirm the customer's desired outcome, and "
    "route it to the appropriate support team."
),
"checks": [
    "Clarify the issue and desired outcome",
    "Verify relevant order/product information",
    "Route to the appropriate team",
],
    },
}

# ==================== CELL 3 ====================
# 1. Explainable resolution playbooks
# These are starting recommendations. 

RESOLUTION_PLAYBOOKS: Dict[str, Dict[str, Any]] = {
    "product_quality": {
        "action": "inspect_product_and_check_warranty",
        "summary": (
            "Verify the product defect and order details. Check the applicable "
            "warranty/return policy, then recommend the eligible repair, part "
            "replacement, full replacement, or refund option."
        ),
        "checks": [
            "Verify the order and product/SKU",
            "Confirm the reported defect; request evidence if policy requires it",
            "Check warranty, return window, and replacement-part availability",
            "Present eligible options to the customer",
        ],
    },
    "damaged_product": {
        "action": "verify_damage_and_check_return_options",
        "summary": (
            "Verify the order and damage evidence, then check eligibility for "
            "a replacement or refund under the applicable policy."
        ),
        "checks": [
            "Verify the order and item",
            "Review damage evidence if required",
            "Check return/refund/replacement eligibility",
        ],
    },
    "wrong_item": {
        "action": "compare_received_item_with_order",
        "summary": (
            "Compare the received item with the order record and recommend the "
            "eligible exchange, return, or correction process."
        ),
        "checks": [
            "Verify ordered SKU and shipment contents",
            "Confirm the mismatch",
            "Check exchange/return policy and stock availability",
        ],
    },
    "missing_item": {
        "action": "investigate_missing_order_item",
        "summary": (
            "Compare order items with shipment and delivery records. Investigate "
            "the missing item before recommending reshipment or another remedy."
        ),
        "checks": [
            "Check order line items",
            "Check package/shipment records",
            "Check delivery evidence and split shipments",
            "Recommend the policy-permitted next step",
        ],
    },
    "delivery_issue": {
        "action": "check_shipment_and_escalate_if_overdue",
        "summary": (
            "Check tracking events and the expected delivery date. If the shipment "
            "is stalled or overdue, escalate to the delivery/support team."
        ),
        "checks": [
            "Check tracking status and estimated delivery date",
            "Check for carrier exceptions or delivery attempts",
            "Escalate if overdue or tracking is stalled",
        ],
    },
    "payment_issue": {
        "action": "verify_payment_transaction",
        "summary": (
            "Check payment gateway and order transaction records. Investigate a "
            "failed or duplicate charge before recommending any financial action."
        ),
        "checks": [
            "Verify transaction IDs and payment status",
            "Check for duplicate charges or pending authorizations",
            "Follow the approved payment/refund procedure",
        ],
    },
    "refund_request": {
        "action": "check_refund_eligibility",
        "summary": (
            "Check order status, return eligibility, and whether a refund is already "
            "pending or completed. Explain the eligible next step."
        ),
        "checks": [
            "Verify order and return status",
            "Check refund policy and eligibility",
            "Check existing refund transactions",
            "Record the decision and expected next step",
        ],
    },
    "other": {
        "action": "review_and_route_complaint",
        "summary": (
            "Review the complaint, confirm the customer's desired outcome, and "
            "route it to the appropriate support team."
        ),
        "checks": [
            "Clarify the issue and desired outcome",
            "Verify relevant order/product information",
            "Route to the appropriate team",
        ],
    },
}

# ==================== CELL 4 ====================
def _normalise_category(value: Optional[str]) -> str:
    """Map common category labels to the engine's playbook keys."""
    raw = (value or "").strip().lower()
    raw = re.sub(r"[^a-z0-9]+", "_", raw).strip("_")
    aliases = {
        "product_quality": "product_quality",
        "product_quality_issue": "product_quality",
        "product_defect": "product_quality",
        "damaged_product": "damaged_product",
        "wrong_item": "wrong_item",
        "incorrect_item": "wrong_item",
        "missing_item": "missing_item",
        "delivery_issue": "delivery_issue",
        "late_delivery": "delivery_issue",
        "payment_issue": "payment_issue",
        "refund_request": "refund_request",
    }
    return aliases.get(raw, raw if raw in RESOLUTION_PLAYBOOKS else "other")

# ==================== CELL 5 ====================
def _text(*parts: Any) -> str:
    """Join non-empty text fields into one retrieval document."""
    return " ".join(str(p).strip() for p in parts if p is not None and str(p).strip())

# ==================== CELL 6 ====================
def _iso_date(value: Any) -> Optional[str]:
    """Return a dashboard-safe ISO date/time string without inventing missing dates."""
    if value is None or value == "":
        return None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)

# ==================== CELL 7 ====================
dataclass
class HistoricalCase:
    """A historical complaint with a verified final resolution."""
    complaint_id: str
    narrative: str
    category: str
    resolution: str
    status: str = "Resolved"
    product: Optional[str] = None
    collection: Optional[str] = None
    final_outcome: Optional[str] = None


class ComplaintResolutionEngine:
    """
    Explainable hybrid engine:
    - Category playbook provides a safe baseline recommendation.
    - TF-IDF cosine similarity retrieves related, resolved historical cases.
    - Historical cases are only shown as case-based evidence when they contain
      an actual recorded resolution.
    """

    def __init__(
        self,
        historical_cases: Optional[Sequence[Dict[str, Any]]] = None,
        min_similarity: float = 0.15,
        max_similar_cases: int = 3,
    ):
        self.min_similarity = min_similarity
        self.max_similar_cases = max_similar_cases
        self.cases: List[Dict[str, Any]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.case_matrix = None
        self.load_historical_cases(historical_cases or [])

    def load_historical_cases(self, historical_cases: Sequence[Dict[str, Any]]) -> None:
        """
        Load cases from your DB query result.
        Expected keys: complaint_id, narrative, category, resolution, status;
        product/collection/final_outcome are optional.
        """
        self.cases = []
        for item in historical_cases:
            resolution = str(item.get("resolution") or "").strip()
            status = str(item.get("status") or "").strip().lower()
            # Only use cases that have an actual final resolution and resolved status.
            if not resolution or status not in {"resolved", "closed", "completed"}:
                continue
            if not item.get("complaint_id") or not item.get("narrative"):
                continue
            row = dict(item)
            row["category_key"] = _normalise_category(row.get("category"))
            row["search_text"] = _text(
                row.get("narrative"), row.get("category"),
                row.get("product"), row.get("collection")
            )
            self.cases.append(row)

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

    def _retrieve_similar_cases(self, complaint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Retrieve resolved cases with matching category and text similarity."""
        if not self.cases or self.vectorizer is None or self.case_matrix is None:
            return []
        query = _text(
            complaint.get("narrative"),
            complaint.get("category"),
            complaint.get("product"),
            complaint.get("collection"),
        )
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.case_matrix).ravel()
        current_id = str(complaint.get("complaint_id") or "")
        current_category = _normalise_category(complaint.get("category"))

        candidates = []
        for idx, score in enumerate(scores):
            case = self.cases[idx]
            if str(case.get("complaint_id")) == current_id:
                continue
            # Category match is a ranking boost, not a hard requirement.
            category_match = case.get("category_key") == current_category
            adjusted_score = float(score) + (0.12 if category_match else 0.0)
            if float(score) < self.min_similarity:
                continue
            candidates.append((adjusted_score, float(score), category_match, case))
        
        candidates.sort(key=lambda row: row[0], reverse=True)
        results = []
        for adjusted, raw, category_match, case in candidates[: self.max_similar_cases]:
            results.append({
                "complaint_id": str(case.get("complaint_id")),
                "category": case.get("category"),
                "product": case.get("product"),
                "collection": case.get("collection"),
                "recorded_resolution": case.get("resolution"),
                "final_outcome": case.get("final_outcome"),
                "similarity": round(raw, 3),
                "same_category": category_match,
                "status": case.get("status"),
            })
        return results

# ==================== CELL 8 ====================
dataclass
class HistoricalCase:
    """A historical complaint with a verified final resolution."""
    complaint_id: str
    narrative: str
    category: str
    resolution: str
    status: str = "Resolved"
    product: Optional[str] = None
    collection: Optional[str] = None
    final_outcome: Optional[str] = None


class ComplaintResolutionEngine:
    """
    Explainable hybrid engine:
    - Category playbook provides a safe baseline recommendation.
    - TF-IDF cosine similarity retrieves related, resolved historical cases.
    - Historical cases are only shown as case-based evidence when they contain
      an actual recorded resolution.
    """

    def __init__(
        self,
        historical_cases: Optional[Sequence[Dict[str, Any]]] = None,
        min_similarity: float = 0.15,
        max_similar_cases: int = 3,
    ):
        self.min_similarity = min_similarity
        self.max_similar_cases = max_similar_cases
        self.cases: List[Dict[str, Any]] = []
        self.vectorizer: Optional[TfidfVectorizer] = None
        self.case_matrix = None
        self.load_historical_cases(historical_cases or [])

    def load_historical_cases(self, historical_cases: Sequence[Dict[str, Any]]) -> None:
        """
        Load cases from your DB query result.
        Expected keys: complaint_id, narrative, category, resolution, status;
        product/collection/final_outcome are optional.
        """
        self.cases = []
        for item in historical_cases:
            resolution = str(item.get("resolution") or "").strip()
            status = str(item.get("status") or "").strip().lower()
            # Only use cases that have an actual final resolution and resolved status.
            if not resolution or status not in {"resolved", "closed", "completed"}:
                continue
            if not item.get("complaint_id") or not item.get("narrative"):
                continue
            row = dict(item)
            row["category_key"] = _normalise_category(row.get("category"))
            row["search_text"] = _text(
                row.get("narrative"), row.get("category"),
                row.get("product"), row.get("collection")
            )
            self.cases.append(row)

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

    def _retrieve_similar_cases(self, complaint: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Retrieve resolved cases with matching category and text similarity."""
        if not self.cases or self.vectorizer is None or self.case_matrix is None:
            return []
        query = _text(
            complaint.get("narrative"),
            complaint.get("category"),
            complaint.get("product"),
            complaint.get("collection"),
        )
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.case_matrix).ravel()
        current_id = str(complaint.get("complaint_id") or "")
        current_category = _normalise_category(complaint.get("category"))

        candidates = []
        for idx, score in enumerate(scores):
            case = self.cases[idx]
            if str(case.get("complaint_id")) == current_id:
                continue
            # Category match is a ranking boost, not a hard requirement.
            category_match = case.get("category_key") == current_category
            adjusted_score = float(score) + (0.12 if category_match else 0.0)
            if float(score) < self.min_similarity:
                continue
            candidates.append((adjusted_score, float(score), category_match, case))
        
        candidates.sort(key=lambda row: row[0], reverse=True)
        results = []
        for adjusted, raw, category_match, case in candidates[: self.max_similar_cases]:
            results.append({
                "complaint_id": str(case.get("complaint_id")),
                "category": case.get("category"),
                "product": case.get("product"),
                "collection": case.get("collection"),
                "recorded_resolution": case.get("resolution"),
                "final_outcome": case.get("final_outcome"),
                "similarity": round(raw, 3),
                "same_category": category_match,
                "status": case.get("status"),
            })
        return results

# ==================== CELL 9 ====================
def recommend(self, complaint: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate the full response consumed by the dashboard.

        Required-ish complaint keys:
        complaint_id, customer_name, product, collection, category, sentiment,
        priority, logged_at, narrative. Missing fields remain null rather than
        being fabricated.
        """
        category_key = _normalise_category(complaint.get("category"))
        playbook = RESOLUTION_PLAYBOOKS[category_key]
        similar_cases = self._retrieve_similar_cases(complaint)

        customer_request = str(complaint.get("customer_request") or "").strip()
        recommendation = playbook["summary"]
        reasoning = [
            f"Complaint category mapped to the '{category_key}' resolution playbook."
        ]

        if customer_request:
            recommendation += (
                f" Customer's stated request: {customer_request}. "
                "Check eligibility and policy before confirming the final remedy."
            )
            reasoning.append("The customer's stated request was included in the recommendation.")

        if similar_cases:
            best = similar_cases[0]
            reasoning.append(
                "Retrieved resolved historical case(s) using TF-IDF text similarity "
                "and a category-match ranking boost."
            )
            case_based_summary = (
                f"Closest resolved case: {best['complaint_id']} "
                f"(text similarity {best['similarity']:.2f}). Its recorded resolution: "
                f"{best['recorded_resolution']}"
            )
            if best.get("final_outcome"):
                case_based_summary += f" Recorded outcome: {best['final_outcome']}."
            else:
                case_based_summary += ". The final outcome was not recorded."
        else:
            case_based_summary = (
                "No sufficiently similar resolved historical case was found. "
                "Use the category playbook as the initial recommendation and have "
                "a support agent review it."
            )
            reasoning.append(
                "No historical case met the similarity threshold; no past solution was invented."
            )

        sentiment = str(complaint.get("sentiment") or "").lower()
        priority = str(complaint.get("priority") or "").lower()
        manual_review_reasons = []
        if sentiment == "negative":
            manual_review_reasons.append("Negative customer sentiment: review tone and urgency.")
        if priority in {"high", "urgent", "critical"}:
            manual_review_reasons.append("High/urgent priority: prioritise human review.")
        if not complaint.get("narrative"):
            manual_review_reasons.append("Complaint narrative is missing; recommendation may be incomplete.")
        if category_key == "other":
            manual_review_reasons.append("Category is unrecognised; route for manual triage.")

        return {
            "complaint": {
                "complaint_id": complaint.get("complaint_id"),
                "customer_name": complaint.get("customer_name"),
                "product": complaint.get("product"),
                "collection": complaint.get("collection"),
                "category": complaint.get("category"),
                "sentiment": complaint.get("sentiment"),
                "priority": complaint.get("priority"),
                "logged_at": _iso_date(complaint.get("logged_at")),
                "narrative": complaint.get("narrative"),
            },
            "ai_intelligence": {
                "model_name": "Goodspace Hybrid Resolution Engine",
                "recommended_action": playbook["action"],
                "recommended_resolution": recommendation,
                "required_checks": playbook["checks"],
                "reasoning": reasoning,
                "similar_cases": similar_cases,
                "case_based_recommendation": case_based_summary,
                "similar_cases_found": len(similar_cases),
                "requires_admin_review": True,
                "manual_review_reasons": manual_review_reasons,
            },
            "resolution_trail": {
                "suggested_closure_statement": recommendation,
                "status_after_generation": complaint.get("status", "In Progress"),
                "note": (
                    "This is a draft only. Do not mark the complaint Resolved until "
                    "an authorised admin commits the resolution."
                ),
            },
        }

# ==================== CELL 10 ====================
# 2. Local smoke test
# Replace the sample cases with actual resolved records from PostgreSQL.

if __name__ == "__main__":
    historical_cases = [
        {
            "complaint_id": "CMP00124",
            "narrative": "Office chair tilt lock slips under body weight.",
            "category": "Product Quality",
            "resolution": "Replaced the tilt-lock mechanism after inspection.",
            "status": "Resolved",
            "product": "Mesh Ergonomic Office Chair",
            "collection": "Workspace",
            "final_outcome": "Customer confirmed the chair locked correctly.",
        },
        {
            "complaint_id": "CMP00125",
            "narrative": "Desk lamp arrived with a cracked shade.",
            "category": "Damaged Product",
            "resolution": "Approved replacement after damage evidence was reviewed.",
            "status": "Resolved",
            "product": "Desk Lamp",
            "collection": "Workspace",
            "final_outcome": "Replacement delivered.",
        },
    ]

    complaint = {
        "complaint_id": "CMP-2026-8811",
        "customer_name": "Priya Sharma",
        "product": "Mesh Ergonomic Office Chair — Black",
        "collection": "Workspace",
        "category": "Product Quality",
        "sentiment": "Negative",
        "priority": "High",
        "logged_at": "2026-10-15T16:50:00",
        "narrative": (
            "The synchronous recline tilt-lock lever on the mesh ergonomic office "
            "chair slips under body weight and will not stay locked in upright "
            "working posture. It causes severe lower back strain after 30 minutes."
        ),
        "customer_request": "Repair or replacement",
        "status": "In Progress",
    }

    engine = ComplaintResolutionEngine(historical_cases=historical_cases)
    import json
    print(json.dumps(engine.recommend(complaint), indent=2, ensure_ascii=False))

# ==================== CELL 11 ====================
print([method for method in dir(ComplaintResolutionEngine)
       if not method.startswith("__")])

# ==================== CELL 12 ====================
# Resolution playbooks
# Each category maps to a recommended action and checks for the support agent.
# These are draft rules; align them with Goodspace's real policies before launch.

RESOLUTION_PLAYBOOKS = {
    "product_quality": {
        "action": "inspect_product_and_check_warranty",
        "resolution": (
            "Verify the product defect and order details. Check the applicable "
            "warranty and return policy, then recommend an eligible repair, "
            "part replacement, full replacement, or refund."
        ),
        "checks": [
            "Verify the order and product/SKU",
            "Confirm the reported defect; request evidence if policy requires it",
            "Check warranty, return window, and replacement-part availability",
            "Present eligible options to the customer",
        ],
    },
    "damaged_product": {
        "action": "verify_damage_and_check_return_options",
        "resolution": (
            "Verify the damage and order details, then check eligibility for "
            "a replacement or refund under the applicable policy."
        ),
        "checks": [
            "Verify order and item",
            "Review damage evidence if required",
            "Check refund/replacement eligibility",
        ],
    },
    "wrong_item": {
        "action": "compare_received_item_with_order",
        "resolution": (
            "Compare the received item with the order record and recommend "
            "the eligible exchange, return, or correction process."
        ),
        "checks": [
            "Verify ordered SKU and received item",
            "Confirm the mismatch",
            "Check exchange/return policy and stock availability",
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
            "Check package/shipment records",
            "Check delivery evidence and split shipments",
            "Recommend the policy-permitted next step",
        ],
    },
    "delivery_issue": {
        "action": "check_shipment_and_escalate_if_overdue",
        "resolution": (
            "Check tracking events and the expected delivery date. If the shipment "
            "is stalled or overdue, escalate to the delivery/support team."
        ),
        "checks": [
            "Check tracking status and estimated delivery date",
            "Check carrier exceptions or delivery attempts",
            "Escalate if overdue or tracking is stalled",
        ],
    },
    "payment_issue": {
        "action": "verify_payment_transaction",
        "resolution": (
            "Check payment gateway and order transaction records. Investigate a "
            "failed or duplicate charge before recommending any financial action."
        ),
        "checks": [
            "Verify transaction ID and payment status",
            "Check for duplicate charges or pending authorisations",
            "Follow the approved payment/refund procedure",
        ],
    },
    "refund_request": {
        "action": "check_refund_eligibility",
        "resolution": (
            "Check order status, return eligibility, and whether a refund is already "
            "pending or completed. Explain the eligible next step."
        ),
        "checks": [
            "Verify order and return status",
            "Check refund policy and eligibility",
            "Check existing refund transactions",
            "Record the decision and expected next step",
        ],
    },
    "other": {
        "action": "review_and_route_complaint",
        "resolution": (
            "Review the complaint, confirm the customer's desired outcome, and "
            "route it to the appropriate support team."
        ),
        "checks": [
            "Clarify the issue and desired outcome",
            "Verify relevant order/product information",
            "Route to the appropriate team",
        ],
    },
}

# ==================== CELL 13 ====================
# Helper functions
# Normalise category names so labels like "Product Quality" map to a playbook.

def normalise_category(value: Optional[str]) -> str:
    raw = (value or "").strip().lower()
    raw = re.sub(r"[^a-z0-9]+", "_", raw).strip("_")

    aliases = {
        "product_quality": "product_quality",
        "product_quality_issue": "product_quality",
        "product_defect": "product_quality",
        "damaged_product": "damaged_product",
        "wrong_item": "wrong_item",
        "incorrect_item": "wrong_item",
        "missing_item": "missing_item",
        "delivery_issue": "delivery_issue",
        "late_delivery": "delivery_issue",
        "payment_issue": "payment_issue",
        "refund_request": "refund_request",
    }
    return aliases.get(raw, raw if raw in RESOLUTION_PLAYBOOKS else "other")


def join_text(*parts: Any) -> str:
    """Join non-empty fields into one searchable text string."""
    return " ".join(
        str(part).strip()
        for part in parts
        if part is not None and str(part).strip()
    )


def safe_date(value: Any) -> Optional[str]:
    """Format dates for JSON; leave missing dates as None."""
    if value is None or value == "":
        return None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)

# ==================== CELL 14 ====================
# Main resolution engine
# It uses a rules-based baseline plus retrieval of similar RESOLVED cases.

class ComplaintResolutionEngine:
    def __init__(
        self,
        historical_cases: Optional[Sequence[Dict[str, Any]]] = None,
        min_similarity: float = 0.10,
        max_similar_cases: int = 3,
    ):
        self.min_similarity = min_similarity
        self.max_similar_cases = max_similar_cases
        self.cases = []
        self.vectorizer = None
        self.case_matrix = None
        self.load_historical_cases(historical_cases or [])

    def load_historical_cases(self, historical_cases):
        """
        Load resolved historical complaints.

        Each case should contain:
        complaint_id, narrative, category, resolution, status.
        Optional: product, collection, final_outcome.

        Only closed/resolved cases with a recorded resolution are indexed.
        """
        self.cases = []

        for item in historical_cases:
            resolution = str(item.get("resolution") or "").strip()
            status = str(item.get("status") or "").strip().lower()

            if status not in {"resolved", "closed", "completed"}:
                continue
            if not resolution:
                continue
            if not item.get("complaint_id") or not item.get("narrative"):
                continue

            case = dict(item)
            case["category_key"] = normalise_category(case.get("category"))
            case["search_text"] = join_text(
                case.get("narrative"),
                case.get("category"),
                case.get("product"),
                case.get("collection"),
            )
            self.cases.append(case)

        if self.cases:
            self.vectorizer = TfidfVectorizer(
                lowercase=True,
                stop_words="english",
                ngram_range=(1, 2),
                sublinear_tf=True,
            )

        reasoning = [
            f"Selected the '{category_key}' resolution playbook based on the complaint category."
        ]

        customer_request = str(complaint.get("customer_request") or "").strip()
        recommendation = playbook["resolution"]

        if customer_request:
            recommendation += (
                f" Customer's stated request: {customer_request}. "
                "Check policy and eligibility before confirming the final remedy."
            )
            reasoning.append("Included the customer's stated request.")

        if similar_cases:
            best_case = similar_cases[0]
            case_based_recommendation = {
                "summary": (
                    f"Closest retrieved resolved case: {best_case['complaint_id']}. "
                    "Review its recorded resolution and outcome before reusing it."
                ),
                "closest_case": best_case,
                "warning": (
                    "Similarity is a retrieval score, not a probability or guarantee "
                    "that the old resolution is suitable."
                ),
            }
            reasoning.append(
                "Retrieved historical resolved cases using TF-IDF cosine similarity "
                "and a category-match ranking boost."
            )
        else:
            case_based_recommendation = {
                "summary": (
                    "No sufficiently similar resolved historical case was found. "
                    "Use the category playbook as a starting point and review manually."
                ),
                "closest_case": None,
                "warning": (
                    "No historical solution was invented. Add actual resolved cases "
                    "from the database to enable case-based recommendations."
                ),
            }
            reasoning.append("No historical case passed the similarity threshold.")

        sentiment = str(complaint.get("sentiment") or "").lower()
        priority = str(complaint.get("priority") or "").lower()
        review_reasons = []

        if sentiment == "negative":
            review_reasons.append("Negative sentiment: review urgency and response tone.")
        if priority in {"high", "urgent", "critical"}:
            review_reasons.append("High/urgent priority: prioritise human review.")
        if not complaint.get("narrative"):
            review_reasons.append("Complaint narrative is missing.")
        if category_key == "other":
            review_reasons.append("Category is not recognised; manual triage is recommended.")

        return {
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
                "model_name": "Goodspace Hybrid Complaint Resolution Engine",
                "recommended_action": playbook["action"],
                "recommended_resolution": recommendation,
                "required_checks": playbook["checks"],
                "reasoning": reasoning,
                "case_based_recommendation": case_based_recommendation,
                "similar_cases": similar_cases,
                "similar_cases_found": len(similar_cases),
                "requires_admin_review": True,
                "manual_review_reasons": review_reasons,
            },
            "resolution_trail": {
                "suggested_closure_statement": recommendation,
                "status_after_generation": complaint.get("status", "In Progress"),
                "note": (
                    "This is a draft only. An authorised admin must commit the "
                    "resolution before the complaint is marked Resolved."
                ),
            },
        }

# ==================== CELL 15 ====================
# Example historical cases
# IMPORTANT: These are illustrative test records only, not real Goodspace data.
# Replace these with actual resolved complaints and their recorded outcomes.

historical_cases = [
    {
        "complaint_id": "DEMO-RESOLVED-001",
        "narrative": "Office chair tilt lock slips under body weight and will not stay upright.",
        "category": "Product Quality",
        "resolution": "Replaced the tilt-lock mechanism after inspection.",
        "status": "Resolved",
        "product": "Mesh Ergonomic Office Chair",
        "collection": "Workspace",
        "final_outcome": "Customer confirmed the chair locked correctly.",
    },
    {
        "complaint_id": "DEMO-RESOLVED-002",
        "narrative": "Office chair arrived with a broken armrest.",
        "category": "Damaged Product",
        "resolution": "Replacement armrest sent after evidence was reviewed.",
        "status": "Resolved",
        "product": "Office Chair",
        "collection": "Workspace",
        "final_outcome": "Customer confirmed receipt of replacement part.",
    },
    {
        "complaint_id": "DEMO-OPEN-003",
        "narrative": "My parcel is late.",
        "category": "Delivery Issue",
        "resolution": "This case is still being investigated.",
        "status": "In Progress",
        "product": "Desk",
        "collection": "Workspace",
    },
]

# ==================== CELL 16 ====================
# Example complaint based on the supplied dashboard screenshot
# Replace these values with a real complaint loaded from PostgreSQL.

complaint = {
    "complaint_id": "CMP-2026-8811",
    "customer_name": "Priya Sharma",
    "product": "Mesh Ergonomic Office Chair — Black",
    "collection": "Workspace",
    "category": "Product Quality",
    "sentiment": "Negative",
    "priority": "High",
    "logged_at": "2026-10-15T16:50:00",
    "narrative": (
        "The synchronous recline tilt-lock lever on the mesh ergonomic office "
        "chair slips under body weight and will not stay locked in upright "
        "working posture. It causes severe lower back strain after 30 minutes."
    ),
    "customer_request": "Repair or replacement",
    "status": "In Progress",
}

# ==================== CELL 17 ====================
# Create the model and generate output
# The model retrieves similar resolved cases, then builds the dashboard response.

engine = ComplaintResolutionEngine(
    historical_cases=historical_cases,
    min_similarity=0.10,
    max_similar_cases=3,
)

result = engine.recommend(complaint)

print(json.dumps(result, indent=2, ensure_ascii=False))

# ==================== CELL 18 ====================
# GOODSPACE MODEL — CLEAN FIX FOR THE NAMEERROR

import json
import re
from datetime import date, datetime
from typing import Any, Dict, Optional, Sequence

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

RESOLUTION_PLAYBOOKS = {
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
        "checks": ["Verify order and item", "Review evidence if required", "Check policy eligibility"],
    },
    "wrong_item": {
        "action": "compare_received_item_with_order",
        "resolution": (
            "Compare the received item with the order record and recommend the "
            "eligible exchange, return, or correction process."
        ),
        "checks": ["Verify ordered and received items", "Confirm mismatch", "Check exchange/return policy"],
    },
    "missing_item": {
        "action": "investigate_missing_order_item",
        "resolution": (
            "Compare order items with shipment and delivery records. Investigate "
            "the missing item before recommending reshipment or another remedy."
        ),
        "checks": ["Check order line items", "Check shipment records", "Check delivery evidence"],
    },
    "delivery_issue": {
        "action": "check_shipment_and_escalate_if_overdue",
        "resolution": (
            "Check tracking events and expected delivery. Escalate the shipment "
            "if it is stalled or overdue."
        ),
        "checks": ["Check tracking status", "Verify expected delivery", "Escalate if overdue"],
    },
    "payment_issue": {
        "action": "verify_payment_transaction",
        "resolution": (
            "Check payment and transaction records. Investigate failed or duplicate "
            "charges before recommending any financial action."
        ),
        "checks": ["Verify transaction", "Check duplicate charges", "Follow payment policy"],
    },
    "refund_request": {
        "action": "check_refund_eligibility",
        "resolution": (
            "Check order status, return eligibility, and whether a refund is already "
            "pending or completed before recommending the next step."
        ),
        "checks": ["Verify order status", "Check refund eligibility", "Check existing refund transactions"],
    },
    "other": {
        "action": "review_and_route_complaint",
        "resolution": (
            "Review the complaint, confirm the customer's desired outcome, and "
            "route it to the appropriate support team."
        ),
        "checks": ["Review complaint", "Verify order details", "Confirm desired outcome"],
    },
}


def normalise_category(value):
    raw = re.sub(r"[^a-z0-9]+", "_", str(value or "").strip().lower()).strip("_")
    aliases = {
        "product_quality_issue": "product_quality",
        "product_defect": "product_quality",
        "incorrect_item": "wrong_item",
        "late_delivery": "delivery_issue",
    }
    raw = aliases.get(raw, raw)
    return raw if raw in RESOLUTION_PLAYBOOKS else "other"


def join_text(*parts):
    return " ".join(str(p).strip() for p in parts if p is not None and str(p).strip())


def safe_date(value):
    if value is None or value == "":
        return None
    if isinstance(value, (date, datetime)):
        return value.isoformat()
    return str(value)


class ComplaintResolutionEngine:
    def __init__(
        self,
        historical_cases: Optional[Sequence[Dict[str, Any]]] = None,
        min_similarity: float = 0.10,
        max_similar_cases: int = 3,
    ):
        self.min_similarity = min_similarity
        self.max_similar_cases = max_similar_cases
        self.cases = []
        self.vectorizer = None
        self.case_matrix = None
        self.load_historical_cases(historical_cases or [])

    def load_historical_cases(self, historical_cases):
        """Index only resolved historical cases that have recorded resolutions."""
        self.cases = []

        for item in historical_cases:
            resolution = str(item.get("resolution") or "").strip()
            status = str(item.get("status") or "").strip().lower()

            if status not in {"resolved", "closed", "completed"}:
                continue
            if not resolution:
                continue
            if not item.get("complaint_id") or not item.get("narrative"):
                continue

            case = dict(item)
            case["category_key"] = normalise_category(case.get("category"))
            case["search_text"] = join_text(
                case.get("narrative"), case.get("category"),
                case.get("product"), case.get("collection")
            )
            self.cases.append(case)

        # Build TF-IDF vectors only when there is at least one eligible case.
        if self.cases:
            self.vectorizer = TfidfVectorizer(
                lowercase=True, stop_words="english",
                ngram_range=(1, 2), sublinear_tf=True
            )
            self.case_matrix = self.vectorizer.fit_transform(
                [case["search_text"] for case in self.cases]
            )
        else:
            self.vectorizer = None
            self.case_matrix = None

    def retrieve_similar_cases(self, complaint):
        """Return similar resolved cases ranked by text similarity."""
        if self.vectorizer is None or self.case_matrix is None:
            return []

        query = join_text(
            complaint.get("narrative"), complaint.get("category"),
            complaint.get("product"), complaint.get("collection")
        )
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.case_matrix).ravel()

        current_id = str(complaint.get("complaint_id") or "")
        current_category = normalise_category(complaint.get("category"))
        candidates = []

        for index, score in enumerate(scores):
            case = self.cases[index]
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
            for _, score, same_category, case in candidates[:self.max_similar_cases]
        ]

    def recommend(self, complaint):
        """Build a structured recommendation for the Goodspace dashboard."""
        # NOTE: category_key is intentionally defined INSIDE recommend().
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

        return {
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
                "model_name": "Goodspace Hybrid Complaint Resolution Engine",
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
        }


# Verify the class really has all expected methods.
print("Class loaded successfully.")
print("Methods:", [m for m in dir(ComplaintResolutionEngine) if not m.startswith("__")])
assert hasattr(ComplaintResolutionEngine, "recommend")
assert hasattr(ComplaintResolutionEngine, "retrieve_similar_cases")

# ==================== CELL 19 ====================
# ============================================================
# TEST CELL — run after the clean class-definition cell above
# ============================================================

# Demo data only. Replace these with actual resolved DB records later.
historical_cases = [
    {
        "complaint_id": "DEMO-RESOLVED-001",
        "narrative": "Office chair tilt lock slips under body weight and will not stay upright.",
        "category": "Product Quality",
        "resolution": "Replaced the tilt-lock mechanism after inspection.",
        "status": "Resolved",
        "product": "Mesh Ergonomic Office Chair",
        "collection": "Workspace",
        "final_outcome": "Customer confirmed the chair locked correctly.",
    },
    {
        "complaint_id": "DEMO-RESOLVED-002",
        "narrative": "Office chair arrived with a broken armrest.",
        "category": "Damaged Product",
        "resolution": "Replacement armrest sent after evidence was reviewed.",
        "status": "Resolved",
        "product": "Office Chair",
        "collection": "Workspace",
        "final_outcome": "Customer confirmed receipt of replacement part.",
    },
    {
        "complaint_id": "DEMO-OPEN-003",
        "narrative": "My parcel is late.",
        "category": "Delivery Issue",
        "resolution": "Still being investigated.",
        "status": "In Progress",
        "product": "Desk",
        "collection": "Workspace",
    },
]

complaint = {
    "complaint_id": "CMP-2026-8811",
    "customer_name": "Priya Sharma",
    "product": "Mesh Ergonomic Office Chair — Black",
    "collection": "Workspace",
    "category": "Product Quality",
    "sentiment": "Negative",
    "priority": "High",
    "logged_at": "2026-10-15T16:50:00",
    "narrative": (
        "The synchronous recline tilt-lock lever on the mesh ergonomic office "
        "chair slips under body weight and will not stay locked in upright "
        "working posture. It causes severe lower back strain after 30 minutes."
    ),
    "customer_request": "Repair or replacement",
    "status": "In Progress",
}

engine = ComplaintResolutionEngine(
    historical_cases=historical_cases,
    min_similarity=0.10,
    max_similar_cases=3,
)
result = engine.recommend(complaint)

print(json.dumps(result, indent=2, ensure_ascii=False))

print("\n===== DASHBOARD SUMMARY =====")
print("Complaint:", result["complaint"]["complaint_id"])
print("Customer:", result["complaint"]["customer_name"])
print("Category:", result["complaint"]["category"])
print("Sentiment:", result["complaint"]["sentiment"])
print("Priority:", result["complaint"]["priority"])
print("Recommended action:", result["ai_intelligence"]["recommended_action"])
print("Recommended resolution:", result["ai_intelligence"]["recommended_resolution"])
print("Similar resolved cases:", result["ai_intelligence"]["similar_cases_found"])
print("Admin review required:", result["ai_intelligence"]["requires_admin_review"])

# ==================== CELL 20 ====================
import zipfile
from google.colab import files

files_to_zip = [
    "goodspace_resolution_engine.py",
    "test_resolution_engine.py",
]

zip_name = "Goodspace_Complaint_Resolution_Package.zip"

with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
    for filename in files_to_zip:
        zipf.write(filename)

files.download(zip_name)

# ==================== CELL 21 ====================
from google.colab import files
import zipfile
import os

# Upload the Python files you downloaded from this chat.
uploaded = files.upload()

zip_name = "Goodspace_Complaint_Resolution_Package.zip"

with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
    for filename in uploaded.keys():
        zipf.write(filename, arcname=os.path.basename(filename))

files.download(zip_name)

# ==================== CELL 22 ====================
from google.colab import files
import zipfile
import os

# Upload the Python files you downloaded from this chat.
uploaded = files.upload()

zip_name = "Goodspace_Complaint_Resolution_Package.zip"

with zipfile.ZipFile(zip_name, "w", zipfile.ZIP_DEFLATED) as zipf:
    for filename in uploaded.keys():
        zipf.write(filename, arcname=os.path.basename(filename))

files.download(zip_name)

# ==================== CELL 23 ====================
# ============================================
# EXPORT CODE FROM YOUR CURRENT COLAB SESSION
# ============================================

import os
import zipfile
from google.colab import files
from IPython import get_ipython

# Read code cells that have been executed in this Colab session.
history = get_ipython().user_ns.get("In", [])

# Keep the original cell contents in execution order.
code_cells = [
    (i, source)
    for i, source in enumerate(history)
    if isinstance(source, str) and source.strip()
]

# Save the collected code into a single file.
code_filename = "Goodspace_Actual_Colab_Code.py"

with open(code_filename, "w", encoding="utf-8") as f:
    f.write("# Goodspace — code collected from executed Colab cells\n")
    f.write("# Cells are listed in execution order.\n")
    f.write("# Review before running: this may include older or failed code.\n\n")

    for cell_number, source in code_cells:
        f.write(f"\n# {'=' * 20} CELL {cell_number} {'=' * 20}\n")
        f.write(source)
        f.write("\n")

# Package the source file into a ZIP.
zip_filename = "Goodspace_Actual_Colab_Code.zip"

with zipfile.ZipFile(zip_filename, "w", zipfile.ZIP_DEFLATED) as z:
    z.write(code_filename)

print("Exported executed cells:", len(code_cells))
print("Created:", zip_filename)

files.download(zip_filename)
