import pytest
from app.models.customer import Customer

@pytest.fixture
def sample_customer_record(db_session, customer_user):
    cust = Customer(
        id="CUST-1001",
        name=customer_user.full_name,
        email=customer_user.email,
        phone="+91 98765 43210",
        location="123 Test Park, Mumbai",
        user_id=customer_user.id
    )
    db_session.add(cust)
    db_session.commit()
    db_session.refresh(cust)
    return cust


def test_customers_list_as_admin(client, admin_headers, sample_customer_record):
    res = client.get("/api/customers", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    items = data.get("items", data) if isinstance(data, dict) else data
    assert isinstance(items, list)
    assert len(items) >= 1
    cust_item = next(c for c in items if c["id"] == "CUST-1001")
    assert cust_item["email"] == sample_customer_record.email
    assert cust_item["name"] == sample_customer_record.name


def test_customers_list_as_customer_forbidden(client, customer_headers):
    res = client.get("/api/customers", headers=customer_headers)
    assert res.status_code == 403


def test_customers_get_by_id(client, admin_headers, sample_customer_record):
    res = client.get(f"/api/customers/{sample_customer_record.id}", headers=admin_headers)
    assert res.status_code == 200
    data = res.json()
    assert data["id"] == sample_customer_record.id
    assert data["email"] == sample_customer_record.email
    assert "complaints_count" in data or "complaintsCount" in data


def test_customers_get_nonexistent(client, admin_headers):
    res = client.get("/api/customers/CUST-99999", headers=admin_headers)
    assert res.status_code == 404
