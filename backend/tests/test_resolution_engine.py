import pytest
from app.services.complaint_resolution_engine import (
    ComplaintResolutionEngine,
    normalise_category,
    load_historical_cases_from_db,
    generate_complaint_recommendation,
    get_resolution_engine,
    invalidate_engine_index,
    RESOLUTION_PLAYBOOKS,
)
from app.models.complaint import Complaint
from app.models.product import Product
from app.models.user import User, UserRole
from app.utils.security import get_password_hash, create_access_token


# =====================================================================
# 1. Category Normalization Tests
# =====================================================================

def test_category_normalization_standard_and_variations():
    assert normalise_category("Product Quality") == "product_quality"
    assert normalise_category("product-quality") == "product_quality"
    assert normalise_category("Damaged Product") == "damaged_product"
    assert normalise_category("Wrong Item") == "wrong_item"
    assert normalise_category("Missing Item") == "missing_item"
    assert normalise_category("Delivery") == "delivery_issue"
    assert normalise_category("Delivery Issue") == "delivery_issue"
    assert normalise_category("Shipping Delay") == "delivery_issue"
    assert normalise_category("Payment") == "payment_issue"
    assert normalise_category("Payment Issue") == "payment_issue"
    assert normalise_category("Double Charge") == "payment_issue"
    assert normalise_category("Refund Request") == "refund_request"
    assert normalise_category("Returns & Refunds") == "refund_request"
    assert normalise_category("Return") == "refund_request"
    assert normalise_category("Customer Service") == "other"
    assert normalise_category("Inquiry") == "other"
    assert normalise_category(None) == "other"
    assert normalise_category("") == "other"


# =====================================================================
# 2. Playbook Logic Tests for All 8 Playbooks
# =====================================================================

@pytest.mark.parametrize("category_key", list(RESOLUTION_PLAYBOOKS.keys()))
def test_each_playbook_generates_valid_structure(category_key):
    engine = ComplaintResolutionEngine([])
    complaint = {
        "complaint_id": "CMP-TEST-001",
        "category": category_key,
        "narrative": "Customer reported an operational issue with order delivery and item condition.",
        "product": "Bouclé Accent Chair",
        "collection": "Living Room",
        "sentiment": "Negative",
        "priority": "High",
        "customer_request": "Replace item immediately",
    }
    rec = engine.recommend(complaint)

    ai_intel = rec["ai_intelligence"]
    assert "recommended_action" in ai_intel
    assert "recommended_resolution" in ai_intel
    assert "required_checks" in ai_intel
    assert "reasoning" in ai_intel
    assert isinstance(ai_intel["required_checks"], list)
    assert len(ai_intel["required_checks"]) >= 2
    assert "Replace item immediately" in ai_intel["recommended_resolution"]


# =====================================================================
# 3. Historical Case Filtering Tests
# =====================================================================

def test_historical_case_filtering():
    raw_cases = [
        # Valid resolved case
        {
            "complaint_id": "CMP-HIST-1",
            "narrative": "Chair leg was cracked upon arrival",
            "category": "Damaged Product",
            "resolution": "Replacement dispatched via courier",
            "status": "Resolved",
        },
        # Valid closed case with resolution_notes
        {
            "complaint_id": "CMP-HIST-2",
            "narrative": "Package was delayed for 5 days",
            "category": "Delivery",
            "resolution_notes": "Courier tracking updated and ₹500 credit added",
            "status": "Closed",
        },
        # Invalid: Open status (must be ignored)
        {
            "complaint_id": "CMP-HIST-3",
            "narrative": "Pending investigation for wrong color",
            "category": "Wrong Item",
            "resolution": "Will look into it",
            "status": "Open",
        },
        # Invalid: In Progress status (must be ignored)
        {
            "complaint_id": "CMP-HIST-4",
            "narrative": "Under investigation",
            "category": "Payment",
            "resolution": "Processing",
            "status": "In Progress",
        },
        # Invalid: Empty resolution (must be ignored)
        {
            "complaint_id": "CMP-HIST-5",
            "narrative": "Resolved but note was blank",
            "category": "Product Quality",
            "resolution": "",
            "status": "Resolved",
        },
        # Invalid: Missing narrative
        {
            "complaint_id": "CMP-HIST-6",
            "narrative": "",
            "category": "Delivery",
            "resolution": "Refunded customer",
            "status": "Resolved",
        },
    ]

    engine = ComplaintResolutionEngine(raw_cases)
    # Only CMP-HIST-1 and CMP-HIST-2 should be indexed
    assert len(engine.cases) == 2
    indexed_ids = {c["complaint_id"] for c in engine.cases}
    assert indexed_ids == {"CMP-HIST-1", "CMP-HIST-2"}


# =====================================================================
# 4. Similarity Ranking and Current-Complaint Exclusion Tests
# =====================================================================

def test_similarity_ranking_and_exclusion():
    historical_cases = [
        {
            "complaint_id": "CMP-TARGET",
            "narrative": "Minimalist desk lamp base was severely cracked during courier delivery",
            "category": "Damaged Product",
            "product": "Minimalist Desk Lamp",
            "collection": "Lighting",
            "resolution": "Dispatched replacement base with extra honeycomb bubble padding",
            "status": "Resolved",
        },
        {
            "complaint_id": "CMP-OTHER",
            "narrative": "Payment gateway duplicate charge on credit card checkout",
            "category": "Payment",
            "product": "Dining Set",
            "collection": "Kitchen & Dining",
            "resolution": "Refunded duplicate charge via bank gateway",
            "status": "Resolved",
        },
    ]

    engine = ComplaintResolutionEngine(historical_cases)

    # Search with a query matching the desk lamp
    current_complaint = {
        "complaint_id": "CMP-NEW",
        "narrative": "Desk lamp arrived with cracked ceramic base",
        "category": "Damaged Product",
        "product": "Minimalist Desk Lamp",
        "collection": "Lighting",
    }

    similar = engine.retrieve_similar_cases(current_complaint)
    assert len(similar) >= 1
    top_match = similar[0]
    assert top_match["complaint_id"] == "CMP-TARGET"
    assert top_match["same_category"] is True
    assert 0.0 < top_match["similarity"] <= 1.0

    # Ensure excluding the current complaint works even if it has an identical narrative
    identical_complaint = {
        "complaint_id": "CMP-TARGET",
        "narrative": "Minimalist desk lamp base was severely cracked during courier delivery",
        "category": "Damaged Product",
        "product": "Minimalist Desk Lamp",
        "collection": "Lighting",
    }
    similar_self = engine.retrieve_similar_cases(identical_complaint)
    # CMP-TARGET must be excluded
    assert all(c["complaint_id"] != "CMP-TARGET" for c in similar_self)


# =====================================================================
# 5. Empty Datasets & Unseen Vocabulary Tests
# =====================================================================

def test_empty_dataset_and_unseen_vocabulary():
    empty_engine = ComplaintResolutionEngine([])
    query_complaint = {
        "complaint_id": "CMP-999",
        "narrative": "Completely novel problem with xyz123 nonstandard vocabulary",
        "category": "Delivery",
    }

    similar = empty_engine.retrieve_similar_cases(query_complaint)
    assert similar == []

    recommendation = empty_engine.recommend(query_complaint)
    assert recommendation["ai_intelligence"]["similar_cases"] == []
    assert "No sufficiently similar" in recommendation["ai_intelligence"]["case_based_recommendation"]["summary"]
    assert recommendation["ai_intelligence"]["recommended_resolution"] != ""


# =====================================================================
# 6. Database Field Mapping & Resolution Extraction Tests
# =====================================================================

def test_load_historical_resolved_cases_from_db(db_session, customer_user):
    # Setup product
    prod = Product(
        id="prod-cbr-01",
        name="Artisan Stoneware Plate",
        category="Kitchen & Dining",
        description="Handcrafted ceramic plate",
        price=1299.0,
        formatted_price="₹1,299",
        stock_quantity=50
    )
    db_session.add(prod)
    db_session.commit()

    # Create resolved complaint with resolution_notes
    c_resolved = Complaint(
        id="CMP-TEST-RESOLVED",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        product_id="prod-cbr-01",
        category="Product Quality",
        description="Stoneware plate had glaze imperfection",
        resolution_notes="Dispatched replacement artisan plate via BlueDart",
        status="Resolved",
        priority="Medium",
        sentiment="Neutral"
    )
    # Create open complaint without resolution
    c_open = Complaint(
        id="CMP-TEST-OPEN",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        product_id="prod-cbr-01",
        category="Product Quality",
        description="Pending inspection on bowl",
        resolution_notes=None,
        status="Open",
        priority="High",
        sentiment="Negative"
    )
    db_session.add_all([c_resolved, c_open])
    db_session.commit()

    cases = load_historical_cases_from_db(db_session)
    resolved_ids = [c["complaint_id"] for c in cases]
    assert "CMP-TEST-RESOLVED" in resolved_ids
    assert "CMP-TEST-OPEN" not in resolved_ids

    resolved_entry = next(c for c in cases if c["complaint_id"] == "CMP-TEST-RESOLVED")
    assert resolved_entry["resolution"] == "Dispatched replacement artisan plate via BlueDart"
    assert resolved_entry["product"] == "Artisan Stoneware Plate"
    assert resolved_entry["collection"] == "Kitchen & Dining"


# =====================================================================
# 7. Endpoints & Human Decision Tests
# =====================================================================

def test_recommend_resolution_api(client, admin_headers, db_session, customer_user):
    # Seed complaint
    comp = Complaint(
        id="CMP-API-01",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        category="Delivery",
        description="Package tracking stuck in transit for 6 days",
        status="Open",
        priority="High",
        sentiment="Negative"
    )
    db_session.add(comp)
    db_session.commit()

    res = client.get("/api/ai/recommend-resolution/CMP-API-01", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()

    assert data["complaint_id"] == "CMP-API-01"
    assert data["recommendation"] != ""
    assert "ai_intelligence" in data
    assert data["ai_intelligence"]["model_provenance"].startswith("GoodSpace Hybrid Complaint Resolution Engine")
    assert "draft_notice" in data


def test_recommendation_decision_approve(client, admin_headers, db_session, customer_user):
    comp = Complaint(
        id="CMP-DEC-01",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        category="Delivery",
        description="Courier failed to deliver",
        status="Open",
        priority="High",
        sentiment="Negative"
    )
    db_session.add(comp)
    db_session.commit()

    payload = {
        "decision": "approve",
        "notes": "Approved standard playbook resolution."
    }
    res = client.post("/api/ai/recommend-resolution/CMP-DEC-01/decision", json=payload, headers=admin_headers)
    assert res.status_code == 200
    assert res.json()["decision"] == "approve"

    # Verify complaint was marked resolved
    db_session.refresh(comp)
    assert comp.status == "Resolved"
    assert comp.resolution_notes is not None


def test_recommendation_decision_modify(client, admin_headers, db_session, customer_user):
    comp = Complaint(
        id="CMP-DEC-02",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        category="Payment",
        description="Charged twice during checkout",
        status="Open",
        priority="Urgent",
        sentiment="Negative"
    )
    db_session.add(comp)
    db_session.commit()

    payload = {
        "decision": "modify",
        "modified_resolution": "Refunded ₹4,599 via UPI gateway ARN 882190. Credited ₹300 courtesy voucher.",
        "notes": "Added courtesy voucher due to customer VIP tier."
    }
    res = client.post("/api/ai/recommend-resolution/CMP-DEC-02/decision", json=payload, headers=admin_headers)
    assert res.status_code == 200

    db_session.refresh(comp)
    assert comp.status == "Resolved"
    assert "ARN 882190" in comp.resolution_notes


def test_recommendation_decision_reject(client, admin_headers, db_session, customer_user):
    comp = Complaint(
        id="CMP-DEC-03",
        customer_id=customer_user.id,
        customer_name=customer_user.full_name,
        customer_email=customer_user.email,
        category="Product Quality",
        description="Customer claims slight wood grain variance",
        status="Open",
        priority="Low",
        sentiment="Neutral"
    )
    db_session.add(comp)
    db_session.commit()

    payload = {
        "decision": "reject",
        "notes": "Wood grain variance is natural characteristic; replacement not warranted."
    }
    res = client.post("/api/ai/recommend-resolution/CMP-DEC-03/decision", json=payload, headers=admin_headers)
    assert res.status_code == 200

    db_session.refresh(comp)
    # Status must remain Open!
    assert comp.status == "Open"


def test_recommendation_decision_unauthorized(client, customer_headers):
    payload = {"decision": "approve"}
    res = client.post("/api/ai/recommend-resolution/CMP-DEC-01/decision", json=payload, headers=customer_headers)
    assert res.status_code in [401, 403]
