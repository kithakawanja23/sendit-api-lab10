import pytest

def test_404_error(client):
    """Test 404 handling for invalid route."""
    response = client.get("/non-existent-endpoint")
    assert response.status_code == 404

def test_unauthorized_access(client):
    """Test 401 for unauthorized access."""
    response = client.get("/products")
    assert response.status_code in [401, 422]