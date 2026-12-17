from datetime import timedelta
from app.utils.security import create_access_token

def test_successful_registration(client):
    payload = {
        "fullName": "Alice Smith",
        "email": "Alice.Smith@example.com",
        "password": "Password123!"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "alice.smith@example.com"
    assert data["user"]["full_name"] == "Alice Smith"
    assert data["user"]["role"] == "customer"
    assert "hashed_password" not in data["user"]
    assert "password" not in data["user"]

def test_registration_with_snake_case_name(client):
    payload = {
        "full_name": "Bob Jones",
        "email": "bob@example.com",
        "password": "SecurePassword123"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    assert response.json()["user"]["full_name"] == "Bob Jones"

def test_duplicate_email_registration_rejected(client):
    payload = {
        "fullName": "Duplicate User",
        "email": "dup@example.com",
        "password": "Password123!"
    }
    res1 = client.post("/api/auth/register", json=payload)
    assert res1.status_code == 201

    # Attempt to register again with same email (case variation)
    payload_dup = {
        "fullName": "Duplicate User Two",
        "email": "DUP@example.com",
        "password": "Password456!"
    }
    res2 = client.post("/api/auth/register", json=payload_dup)
    assert res2.status_code == 409
    assert "already exists" in res2.json()["detail"].lower()

def test_registration_role_tampering_ignored(client):
    payload = {
        "fullName": "Hacker User",
        "email": "hacker@example.com",
        "password": "Password123!",
        "role": "admin"
    }
    response = client.post("/api/auth/register", json=payload)
    assert response.status_code == 201
    # Role MUST be customer regardless of request payload
    assert response.json()["user"]["role"] == "customer"

def test_password_length_validation(client):
    # Too short (< 6 chars)
    res_short = client.post("/api/auth/register", json={
        "fullName": "Short Pass",
        "email": "short@example.com",
        "password": "123"
    })
    assert res_short.status_code == 422

    # Too long (> 72 chars)
    res_long = client.post("/api/auth/register", json={
        "fullName": "Long Pass",
        "email": "long@example.com",
        "password": "a" * 75
    })
    assert res_long.status_code == 422

def test_login_success(client, customer_user):
    response = client.post("/api/auth/login", json={
        "email": customer_user.email,
        "password": "CustomerPass123!"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == customer_user.email
    assert data["user"]["role"] == "customer"
    assert "hashed_password" not in data["user"]

def test_login_invalid_password(client, customer_user):
    response = client.post("/api/auth/login", json={
        "email": customer_user.email,
        "password": "WrongPassword!"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]

def test_login_nonexistent_user(client):
    response = client.post("/api/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "Password123!"
    })
    assert response.status_code == 401
    assert "Invalid email or password" in response.json()["detail"]

def test_get_current_user_profile(client, customer_headers, customer_user):
    response = client.get("/api/auth/me", headers=customer_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == customer_user.email
    assert data["id"] == customer_user.id
    assert data["role"] == "customer"

def test_auth_me_missing_token(client):
    response = client.get("/api/auth/me")
    assert response.status_code == 401
    assert "missing" in response.json()["detail"].lower()

def test_auth_me_invalid_token(client):
    response = client.get("/api/auth/me", headers={"Authorization": "Bearer invalid_garbage_token"})
    assert response.status_code == 401
    assert "invalid" in response.json()["detail"].lower()

def test_auth_me_expired_token(client, customer_user):
    # Create an expired token (-10 minutes)
    expired_token = create_access_token(
        {"sub": customer_user.email, "role": customer_user.role.value, "user_id": customer_user.id},
        expires_delta=timedelta(minutes=-10)
    )
    response = client.get("/api/auth/me", headers={"Authorization": f"Bearer {expired_token}"})
    assert response.status_code == 401
    assert "expired" in response.json()["detail"].lower() or "invalid" in response.json()["detail"].lower()
