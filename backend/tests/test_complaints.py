import pytest
from app.models.user import User, UserRole
from app.utils.security import get_password_hash, create_access_token

@pytest.fixture
def other_customer_user(db_session):
    user = User(
        full_name="Second Customer",
        email="second@goodspace.com",
        hashed_password=get_password_hash("SecondPass123!"),
        role=UserRole.CUSTOMER,
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user

@pytest.fixture
def other_customer_headers(other_customer_user):
    token = create_access_token({
        "sub": other_customer_user.email,
        "role": other_customer_user.role.value,
        "user_id": other_customer_user.id
    })
    return {"Authorization": f"Bearer {token}"}


def test_submit_complaint_success(client, customer_headers, customer_user):
    payload = {
        "category": "Delivery Issue",
        "description": "Package arrived with damaged outer box and broken seal.",
    }
    res = client.post("/api/complaints", json=payload, headers=customer_headers)
    assert res.status_code == 201
    data = res.json()

    assert data["category"] == "Delivery Issue"
    assert data["status"] == "Submitted"
    assert data["customer_id"] == customer_user.id
    assert "CMP-" in data["complaint_number"]
    assert "CMP-" in data["complaintNumber"]
    assert data["date"] is not None
    assert data["analysis"] is None  # AI analysis is not fabricated


def test_submit_complaint_unauthenticated(client):
    payload = {
        "category": "Delivery Issue",
        "description": "Unauthenticated complaint attempt.",
    }
    res = client.post("/api/complaints", json=payload)
    assert res.status_code == 401


def test_submit_complaint_with_valid_order_reference(client, customer_headers, sample_products):
    # Customer creates an order
    order_res = client.post(
        "/api/orders",
        json={"items": [{"product_id": "test-prod-01", "quantity": 1}], "delivery_address": "Test Street"},
        headers=customer_headers,
    )
    order_id = order_res.json()["id"]

    # Customer submits complaint referencing their own order
    payload = {
        "category": "Product Issue",
        "description": "The armchair material was torn along the left armrest seam.",
        "order_id": order_id,
        "product_id": "test-prod-01",
    }
    res = client.post("/api/complaints", json=payload, headers=customer_headers)
    assert res.status_code == 201
    data = res.json()

    assert data["order_id"] == order_id
    assert data["product_id"] == "test-prod-01"
    assert data["product_name"] == "Boucle Armchair"
    assert data["productName"] == "Boucle Armchair"


def test_submit_complaint_foreign_order_rejected(client, customer_headers, other_customer_headers, sample_products):
    # Customer 2 creates an order
    order_res = client.post(
        "/api/orders",
        json={"items": [{"product_id": "test-prod-01", "quantity": 1}], "delivery_address": "C2 Street"},
        headers=other_customer_headers,
    )
    other_order_id = order_res.json()["id"]

    # Customer 1 attempts to raise complaint on Customer 2's order
    payload = {
        "category": "Delivery Issue",
        "description": "Attempting to claim someone else's order.",
        "order_id": other_order_id,
    }
    res = client.post("/api/complaints", json=payload, headers=customer_headers)
    assert res.status_code == 400
    assert "belong to your account" in res.json()["detail"].lower()


def test_submit_complaint_nonexistent_order_rejected(client, customer_headers):
    payload = {
        "category": "Delivery Issue",
        "description": "Referencing non-existent order ID.",
        "order_id": 999999,
    }
    res = client.post("/api/complaints", json=payload, headers=customer_headers)
    assert res.status_code == 404
    assert "does not exist" in res.json()["detail"].lower()


def test_submit_complaint_nonexistent_product_rejected(client, customer_headers):
    payload = {
        "category": "Product Issue",
        "description": "Referencing non-existent product.",
        "product_id": "fake-prod-999",
    }
    res = client.post("/api/complaints", json=payload, headers=customer_headers)
    assert res.status_code == 400
    assert "does not exist" in res.json()["detail"].lower()


def test_submit_complaint_validation_error(client, customer_headers):
    # Description too short
    res = client.post(
        "/api/complaints",
        json={"category": "Delivery Issue", "description": "hi"},
        headers=customer_headers,
    )
    assert res.status_code in [400, 422]


def test_customer_complaint_isolation(client, customer_headers, other_customer_headers):
    # Customer 1 submits
    c1_res = client.post(
        "/api/complaints",
        json={"category": "Delivery Issue", "description": "Customer 1 issue description"},
        headers=customer_headers,
    )
    c1_id = c1_res.json()["id"]

    # Customer 2 submits
    c2_res = client.post(
        "/api/complaints",
        json={"category": "Payment Issue", "description": "Customer 2 issue description"},
        headers=other_customer_headers,
    )
    c2_id = c2_res.json()["id"]

    # Customer 1 lists their complaints
    my_complaints = client.get("/api/complaints", headers=customer_headers).json()
    assert len(my_complaints) == 1
    assert my_complaints[0]["id"] == c1_id

    # Customer 2 cannot view Customer 1's complaint
    forbidden_res = client.get(f"/api/complaints/{c1_id}", headers=other_customer_headers)
    assert forbidden_res.status_code == 403

    # Customer 1 can view their own complaint
    ok_res = client.get(f"/api/complaints/{c1_id}", headers=customer_headers)
    assert ok_res.status_code == 200
    assert ok_res.json()["id"] == c1_id


def test_complaint_status_tracking(client, customer_headers, other_customer_headers):
    c_res = client.post(
        "/api/complaints",
        json={"category": "Payment Issue", "description": "Charged twice on UPI transfer"},
        headers=customer_headers,
    )
    complaint_id = c_res.json()["id"]

    track_res = client.get(f"/api/complaints/{complaint_id}/status", headers=customer_headers)
    assert track_res.status_code == 200
    track_data = track_res.json()
    assert track_data["status"] == "Submitted"
    assert "CMP-" in track_data["complaint_number"]

    # Other customer is forbidden
    other_track = client.get(f"/api/complaints/{complaint_id}/status", headers=other_customer_headers)
    assert other_track.status_code == 403


def test_admin_complaint_management_flow(client, admin_headers, customer_headers):
    # Customer submits complaint
    res = client.post(
        "/api/complaints",
        json={"category": "Refund Issue", "description": "Awaiting refund for 14 days without update"},
        headers=customer_headers,
    )
    complaint_id = res.json()["id"]

    # Customer cannot call admin listing
    forbidden_list = client.get("/api/complaints/admin/all", headers=customer_headers)
    assert forbidden_list.status_code == 403

    # Admin lists complaints
    admin_list = client.get("/api/complaints/admin/all", headers=admin_headers)
    assert admin_list.status_code == 200
    assert "X-Total-Count" in admin_list.headers
    assert any(c["id"] == complaint_id for c in admin_list.json())

    # Admin filters by category
    filter_res = client.get("/api/complaints/admin/all?category=Refund%20Issue", headers=admin_headers)
    assert filter_res.status_code == 200
    assert len(filter_res.json()) >= 1

    # Admin updates status to Under Review
    patch1 = client.patch(
        f"/api/complaints/{complaint_id}",
        json={"status": "Under Review"},
        headers=admin_headers,
    )
    assert patch1.status_code == 200
    assert patch1.json()["status"] == "Under Review"

    # Admin resolves complaint with resolution notes
    patch2 = client.patch(
        f"/api/complaints/{complaint_id}",
        json={
            "status": "Resolved",
            "resolution": "Refund of ₹24,999 processed via original payment method. Reference: TXN-882910.",
        },
        headers=admin_headers,
    )
    assert patch2.status_code == 200
    data2 = patch2.json()
    assert data2["status"] == "Resolved"
    assert "Refund of ₹24,999" in data2["resolution"]
    assert "Refund of ₹24,999" in data2["resolution_notes"]

    # Verify customer information is included without exposing hashed_password
    assert "customer" in data2 and data2["customer"] is not None
    assert "email" in data2["customer"]
    assert "hashed_password" not in data2["customer"]
    assert "password" not in data2["customer"]

    # Customer attempting to patch receives 403
    cust_patch = client.patch(
        f"/api/complaints/{complaint_id}",
        json={"status": "Resolved"},
        headers=customer_headers,
    )
    assert cust_patch.status_code == 403

    # Invalid status receives 400
    invalid_patch = client.patch(
        f"/api/complaints/{complaint_id}",
        json={"status": "InvalidStatus"},
        headers=admin_headers,
    )
    assert invalid_patch.status_code == 400


def test_admin_routes_prefix(client, admin_headers, customer_headers):
    # Test /api/admin/complaints and /api/admin/orders
    complaints_res = client.get("/api/admin/complaints", headers=admin_headers)
    assert complaints_res.status_code == 200

    orders_res = client.get("/api/admin/orders", headers=admin_headers)
    assert orders_res.status_code == 200

    # Customer receives 403 on both
    assert client.get("/api/admin/complaints", headers=customer_headers).status_code == 403
    assert client.get("/api/admin/orders", headers=customer_headers).status_code == 403
