import pytest

def test_full_crud_flow(client):
    """Test the complete user lifecycle: Register -> Login -> Create -> Update -> Delete."""
    # 1. Register User
    user = {
        "username": "integration_user",
        "email": "integration@example.com",
        "password": "SecurePassword123!",
        "full_name": "Integration Tester"
    }
    reg_resp = client.post("/register", json=user)
    assert reg_resp.status_code == 201

    # 2. Login User
    login_resp = client.post(
        "/login",
        data={"username": user["username"], "password": user["password"]}
    )
    assert login_resp.status_code == 200
    token = login_resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 3. Create Product
    product = {"name": "Integration Item", "description": "Full lifecycle test", "price": 250.00, "stock": 5}
    create_resp = client.post("/products", json=product, headers=headers)
    assert create_resp.status_code == 201
    product_id = create_resp.json()["id"]

    # 4. Update Product
    update = {"name": "Updated Integration Item", "price": 299.99}
    update_resp = client.patch(f"/products/{product_id}", json=update, headers=headers)
    assert update_resp.status_code == 200
    assert update_resp.json()["name"] == "Updated Integration Item"

    # 5. Delete Product
    del_resp = client.delete(f"/products/{product_id}", headers=headers)
    assert del_resp.status_code == 204

    # Verify Deletion
    verify_resp = client.get(f"/products/{product_id}", headers=headers)
    assert verify_resp.status_code == 404