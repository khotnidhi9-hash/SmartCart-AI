from fastapi.testclient import TestClient

from backend.main import app

client = TestClient(app)


def test_product_listing_and_filters():
    response = client.get("/api/products")
    assert response.status_code == 200
    assert len(response.json()) >= 20

    filtered = client.get("/api/products", params={"category": "Laptops", "max_price": 50000})
    assert filtered.status_code == 200
    assert filtered.json()
    assert all(item["category"] == "Laptops" and item["price"] <= 50000 for item in filtered.json())


def test_product_details_and_missing_product():
    response = client.get("/api/products/P001")
    assert response.status_code == 200
    assert response.json()["name"] == "AeroBook 14"
    assert client.get("/api/products/not-a-product").status_code == 404


def test_product_search_and_categories():
    response = client.get("/api/search", params={"q": "noise cancellation"})
    assert response.status_code == 200
    assert any(item["id"] == "P007" for item in response.json())
    assert "Laptops" in client.get("/api/categories").json()


def test_health_and_frontend_pages():
    with TestClient(app) as started_client:
        assert started_client.get("/api/health").json() == {"status": "ok"}
        assert started_client.get("/").status_code == 200
        assert started_client.get("/products.html").status_code == 200
        assert started_client.get("/cart.html").status_code == 200
