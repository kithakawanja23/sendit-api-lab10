import pytest

@pytest.mark.benchmark
def test_create_product_performance(client, test_user, benchmark):
    """Benchmark product creation throughput performance."""
    client.post("/register", json=test_user)
    login_res = client.post(
        "/login",
        data={"username": test_user["username"], "password": test_user["password"]}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    product_data = {
        "name": "Performance Test Item",
        "description": "Benchmark evaluation",
        "price": 99.99,
        "stock": 10
    }

    def create_product():
        return client.post("/products", json=product_data, headers=headers)

    result = benchmark(create_product)
    assert result.status_code == 201