from fastapi.testclient import TestClient

from backend.ai.gemini_client import GeminiUnavailable, InvalidModelResponse
from backend.main import app
from backend.services.product_service import product_service
import backend.routes.chat as chat_route

client = TestClient(app)


def test_empty_and_excessively_long_messages_are_bad_requests():
    assert client.post("/api/chat", json={"message": "   "}).status_code == 400
    assert client.post("/api/chat", json={"message": "x" * 6001}).status_code == 400


def test_relevant_products_and_verified_recommendations(monkeypatch):
    def fake_answer(message, history, products, product_context):
        assert "AeroBook 14" in product_context
        assert all(product.price <= 50000 for product in products)
        product = next(item for item in products if item.id == "P001")
        return "The catalog includes a laptop in that budget.", [product]

    monkeypatch.setattr(chat_route, "generate_answer", fake_answer)
    response = client.post("/api/chat", json={"message": "Suggest a laptop under 50000"})
    assert response.status_code == 200
    assert response.json()["recommended_products"] == [
        {"product_id": "P001", "name": "AeroBook 14", "price": 42990.0}
    ]


def test_chat_skips_model_when_no_product_matches(monkeypatch):
    def unexpected_call(*args, **kwargs):
        raise AssertionError("Gemini must not be called without relevant catalog results.")

    monkeypatch.setattr(chat_route, "generate_answer", unexpected_call)
    response = client.post("/api/chat", json={"message": "What is the weather today?"})
    assert response.status_code == 200
    assert response.json()["recommended_products"] == []
    assert "couldn't find verified information" in response.json()["reply"]


def test_ai_unavailable_returns_service_unavailable(monkeypatch):
    def unavailable(*args, **kwargs):
        raise GeminiUnavailable("The AI shopping assistant is temporarily unavailable.")

    monkeypatch.setattr(chat_route, "generate_answer", unavailable)
    response = client.post("/api/chat", json={"message": "Recommend headphones"})
    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"]


def test_unverified_recommendations_fall_back_safely(monkeypatch):
    def invalid_recommendation(*args, **kwargs):
        return "Try this item.", [product_service.all()[0]]

    monkeypatch.setattr(chat_route, "generate_answer", invalid_recommendation)
    response = client.post("/api/chat", json={"message": "Recommend headphones"})
    assert response.status_code == 200
    assert response.json()["recommended_products"] == []
    assert "couldn't find verified information" in response.json()["reply"]


def test_invalid_ai_response_uses_safe_fallback(monkeypatch):
    def invalid_answer(*args, **kwargs):
        raise InvalidModelResponse("Invalid model output.")

    monkeypatch.setattr(chat_route, "generate_answer", invalid_answer)
    response = client.post("/api/chat", json={"message": "Recommend headphones"})
    assert response.status_code == 200
    assert response.json()["reply"] == "I couldn't find verified information about that in our product catalog."
