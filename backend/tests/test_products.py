def test_list_products_public(client, sample_products):
    response = client.get("/api/products")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert len(data) == 3
    # Verify pagination headers
    assert response.headers.get("X-Total-Count") == "3"
    assert response.headers.get("X-Page") == "1"

def test_list_products_category_filter(client, sample_products):
    response = client.get("/api/products?category=Workspace")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["category"] == "Workspace"
    assert data[0]["name"] == "Oak Desk Organizer"

def test_list_products_search(client, sample_products):
    response = client.get("/api/products?search=armchair")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert "Armchair" in data[0]["name"]

def test_list_products_sorting_price_asc(client, sample_products):
    response = client.get("/api/products?sort=price_asc")
    assert response.status_code == 200
    data = response.json()
    prices = [p["price"] for p in data]
    assert prices == sorted(prices)

def test_list_products_sorting_price_desc(client, sample_products):
    response = client.get("/api/products?sort=price_desc")
    assert response.status_code == 200
    data = response.json()
    prices = [p["price"] for p in data]
    assert prices == sorted(prices, reverse=True)

def test_list_products_pagination(client, sample_products):
    response = client.get("/api/products?page=1&limit=2")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert response.headers.get("X-Total-Pages") == "2"

def test_get_categories(client, sample_products):
    response = client.get("/api/products/categories")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    assert "Living Room" in data
    assert "Workspace" in data
    assert "Kitchen & Dining" in data

def test_get_product_detail_success(client, sample_products):
    product_id = "test-prod-01"
    response = client.get(f"/api/products/{product_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == product_id
    assert data["name"] == "Boucle Armchair"
    # Check both camelCase and snake_case compatibility
    assert "in_stock" in data and "inStock" in data
    assert "formatted_price" in data and "formattedPrice" in data

def test_get_product_detail_not_found(client, sample_products):
    response = client.get("/api/products/non-existent-id")
    assert response.status_code == 404
    assert "not found" in response.json()["detail"].lower()

def test_create_product_admin_only_forbidden_for_customer(client, customer_headers):
    payload = {
        "id": "prod-new-01",
        "name": "New Lamp",
        "category": "Lighting",
        "description": "Minimalist table lamp with warm brass finish",
        "price": 5499.0,
        "image": "/images/products/lamp.jpg"
    }
    response = client.post("/api/products", json=payload, headers=customer_headers)
    assert response.status_code == 403
    assert "admin privileges" in response.json()["detail"].lower()

def test_create_product_unauthenticated(client):
    payload = {
        "name": "New Lamp",
        "category": "Lighting",
        "description": "Minimalist table lamp with warm brass finish",
        "price": 5499.0,
        "image": "/images/products/lamp.jpg"
    }
    response = client.post("/api/products", json=payload)
    assert response.status_code == 401

def test_create_product_success_admin(client, admin_headers):
    payload = {
        "id": "prod-admin-01",
        "name": "Marble Vanity Mirror",
        "category": "Living Room",
        "description": "Heavy honed marble base standing vanity mirror",
        "price": 8999.0,
        "image": "/images/products/mirror.jpg",
        "in_stock": True,
        "rating": 4.9
    }
    response = client.post("/api/products", json=payload, headers=admin_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["id"] == "prod-admin-01"
    assert data["name"] == "Marble Vanity Mirror"
    assert data["price"] == 8999.0
    assert data["formattedPrice"] == "₹8,999"

def test_create_product_duplicate_id_rejected(client, admin_headers, sample_products):
    payload = {
        "id": "test-prod-01",  # Already in sample_products
        "name": "Duplicate Product",
        "category": "Living Room",
        "description": "Duplicate description",
        "price": 1000.0,
        "image": "/images/products/dup.jpg"
    }
    response = client.post("/api/products", json=payload, headers=admin_headers)
    assert response.status_code == 409
    assert "already exists" in response.json()["detail"].lower()

def test_create_product_validation_error(client, admin_headers):
    payload = {
        "name": "Invalid Price Product",
        "category": "Living Room",
        "description": "Description",
        "price": -50.0,  # Negative price is invalid
        "image": "/images/products/test.jpg"
    }
    response = client.post("/api/products", json=payload, headers=admin_headers)
    assert response.status_code == 422

def test_update_product_admin(client, admin_headers, sample_products):
    product_id = "test-prod-02"
    payload = {
        "price": 3999.0,
        "in_stock": False
    }
    response = client.patch(f"/api/products/{product_id}", json=payload, headers=admin_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["price"] == 3999.0
    assert data["inStock"] is False
    assert data["in_stock"] is False
    assert data["formattedPrice"] == "₹3,999"

def test_update_product_forbidden_for_customer(client, customer_headers, sample_products):
    product_id = "test-prod-02"
    response = client.patch(f"/api/products/{product_id}", json={"price": 1000.0}, headers=customer_headers)
    assert response.status_code == 403

def test_update_product_not_found(client, admin_headers):
    response = client.patch("/api/products/non-existent-product", json={"price": 1000.0}, headers=admin_headers)
    assert response.status_code == 404
