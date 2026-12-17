import pytest
from app.models.user import User, UserRole
from app.utils.security import get_password_hash, create_access_token

@pytest.fixture
def other_customer_user(db_session):
    user = User(
        full_name="Other Customer",
        email="other@goodspace.com",
        hashed_password=get_password_hash("OtherPass123!"),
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


def test_create_order_success_server_calculated_total(client, customer_headers, sample_products):
    payload = {
        "items": [
            {"product_id": "test-prod-01", "quantity": 2, "price": 1.0},  # Client sends fake low price
            {"product_id": "test-prod-02", "quantity": 1, "price": 0.5},
        ],
        "delivery_address": {
            "fullName": "Test Customer",
            "phone": "+91 98765 43210",
            "address": "123 Green Boulevard",
            "city": "Bengaluru",
            "state": "Karnataka",
            "pincode": "560001",
        },
        "payment_method": "UPI",
    }

    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code == 201
    data = res.json()

    # Authoritative calculation: 24999.0 * 2 + 3499.0 * 1 = 53497.0
    expected_total = 24999.0 * 2 + 3499.0 * 1
    assert data["total_amount"] == expected_total
    assert data["totalAmount"] == expected_total
    assert data["status"] == "Confirmed"
    assert data["items_count"] == 3
    assert len(data["items"]) == 2
    assert "ORD-" in data["order_number"]
    assert data["deliveryAddress"]["city"] == "Bengaluru"


def test_create_order_unauthenticated(client, sample_products):
    payload = {
        "items": [{"product_id": "test-prod-01", "quantity": 1}],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload)
    assert res.status_code == 401


def test_create_order_customer_id_tampering_ignored(client, customer_headers, customer_user, sample_products):
    payload = {
        "customer_id": 9999,  # Attempt to spoof customer ID
        "items": [{"product_id": "test-prod-01", "quantity": 1}],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code == 201
    data = res.json()
    assert data["customer_id"] == customer_user.id


def test_create_order_invalid_product_rejected(client, customer_headers, sample_products):
    payload = {
        "items": [{"product_id": "non-existent-product", "quantity": 1}],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code == 400
    assert "does not exist" in res.json()["detail"]


def test_create_order_out_of_stock_rejected(client, customer_headers, sample_products):
    # test-prod-03 is in_stock = False in conftest
    payload = {
        "items": [{"product_id": "test-prod-03", "quantity": 1}],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code == 400
    assert "out of stock" in res.json()["detail"].lower()


def test_create_order_invalid_quantity(client, customer_headers, sample_products):
    payload = {
        "items": [{"product_id": "test-prod-01", "quantity": 0}],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code in [400, 422]


def test_create_order_empty_items(client, customer_headers, sample_products):
    payload = {
        "items": [],
        "delivery_address": "Test Street",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code in [400, 422]


def test_create_order_empty_address(client, customer_headers, sample_products):
    payload = {
        "items": [{"product_id": "test-prod-01", "quantity": 1}],
        "delivery_address": "   ",
    }
    res = client.post("/api/orders", json=payload, headers=customer_headers)
    assert res.status_code == 400


def test_create_order_idempotency(client, customer_headers, sample_products):
    payload = {
        "items": [{"product_id": "test-prod-01", "quantity": 1}],
        "delivery_address": "123 Idempotency Lane",
    }
    headers = {**customer_headers, "Idempotency-Key": "unique-order-key-xyz"}

    res1 = client.post("/api/orders", json=payload, headers=headers)
    assert res1.status_code == 201
    order1 = res1.json()

    # Retry same request
    res2 = client.post("/api/orders", json=payload, headers=headers)
    assert res2.status_code == 201
    order2 = res2.json()

    assert order1["id"] == order2["id"]


def test_customer_order_history_and_isolation(client, customer_headers, other_customer_headers, sample_products):
    # Customer 1 creates an order
    res1 = client.post(
        "/api/orders",
        json={"items": [{"product_id": "test-prod-01", "quantity": 1}], "delivery_address": "C1 Addr"},
        headers=customer_headers,
    )
    assert res1.status_code == 201
    c1_order_id = res1.json()["id"]

    # Customer 2 creates an order
    res2 = client.post(
        "/api/orders",
        json={"items": [{"product_id": "test-prod-02", "quantity": 1}], "delivery_address": "C2 Addr"},
        headers=other_customer_headers,
    )
    assert res2.status_code == 201
    c2_order_id = res2.json()["id"]

    # Customer 1 views history
    my_orders = client.get("/api/orders", headers=customer_headers).json()
    assert len(my_orders) == 1
    assert my_orders[0]["id"] == c1_order_id

    # Customer 2 cannot access Customer 1's order
    forbidden_res = client.get(f"/api/orders/{c1_order_id}", headers=other_customer_headers)
    assert forbidden_res.status_code == 403

    # Customer 1 can access their own order
    ok_res = client.get(f"/api/orders/{c1_order_id}", headers=customer_headers)
    assert ok_res.status_code == 200
    assert ok_res.json()["id"] == c1_order_id


def test_admin_order_management(client, admin_headers, customer_headers, sample_products):
    # Customer creates order
    res = client.post(
        "/api/orders",
        json={"items": [{"product_id": "test-prod-01", "quantity": 1}], "delivery_address": "Admin View Addr"},
        headers=customer_headers,
    )
    order_id = res.json()["id"]

    # Admin lists all orders
    admin_list = client.get("/api/orders/admin/all", headers=admin_headers)
    assert admin_list.status_code == 200
    assert "X-Total-Count" in admin_list.headers

    # Customer trying to access admin endpoint receives 403
    cust_attempt = client.get("/api/orders/admin/all", headers=customer_headers)
    assert cust_attempt.status_code == 403

    # Admin updates order status to Shipped
    update_res = client.patch(
        f"/api/orders/{order_id}/status",
        json={"status": "Shipped"},
        headers=admin_headers,
    )
    assert update_res.status_code == 200
    assert update_res.json()["status"] == "Shipped"

    # Customer attempting to update status receives 403
    cust_update = client.patch(
        f"/api/orders/{order_id}/status",
        json={"status": "Delivered"},
        headers=customer_headers,
    )
    assert cust_update.status_code == 403

    # Invalid status receives 400
    invalid_status = client.patch(
        f"/api/orders/{order_id}/status",
        json={"status": "NonExistentStatus"},
        headers=admin_headers,
    )
    assert invalid_status.status_code == 400
