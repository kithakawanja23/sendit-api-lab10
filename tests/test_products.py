import pytest

@pytest.fixture
def auth_headers(client, test_user):
    """Obtain Bearer token header for authenticated routes."""
    client.post("/register", json=test_user)
    response = client.post(
        "/login",
        data={"username": test_user["username"], "password": test_user["password"]}
    )
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

def test_create_product(client, auth_headers):
    """Test product creation."""
    product_data = {"name": "Test Product", "description": "A test item", "price": 99.99, "stock": 10}
    response = client.post("/products", json=product_data, headers=auth_headers)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == product_data["name"]

def test_list_products(client, auth_headers):
    """Test retrieving product list."""
    product_data = {"name": "Test Product", "description": "A test item", "price": 99.99, "stock": 10}
    client.post("/products", json=product_data, headers=auth_headers)
    response = client.get("/products", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 1

def test_get_product(client, auth_headers):
    """Test retrieving single product by ID."""
    product_data = {"name": "Test Product", "description": "A test item", "price": 99.99, "stock": 10}
    res = client.post("/products", json=product_data, headers=auth_headers)
    p_id = res.json()["id"]
    response = client.get(f"/products/{p_id}", headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == product_data["name"]

def test_get_product_not_found(client, auth_headers):
    """Test 404 response for non-existent product."""
    response = client.get("/products/99999", headers=auth_headers)
    assert response.status_code == 404

def test_update_product(client, auth_headers):
    """Test updating product fields."""
    product_data = {"name": "Test Product", "description": "A test item", "price": 99.99, "stock": 10}
    res = client.post("/products", json=product_data, headers=auth_headers)
    p_id = res.json()["id"]
    update_data = {"name": "Updated Product", "price": 149.99}
    response = client.patch(f"/products/{p_id}", json=update_data, headers=auth_headers)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Product"

def test_delete_product(client, auth_headers):
    """Test product deletion."""
    product_data = {"name": "Test Product", "description": "A test item", "price": 99.99, "stock": 10}
    res = client.post("/products", json=product_data, headers=auth_headers)
    p_id = res.json()["id"]
    response = client.delete(f"/products/{p_id}", headers=auth_headers)
    assert response.status_code == 204
    get_res = client.get(f"/products/{p_id}", headers=auth_headers)
    assert get_res.status_code == 404