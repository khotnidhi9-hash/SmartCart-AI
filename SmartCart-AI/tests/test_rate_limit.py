from backend.services.rate_limiter import RateLimiter
from fastapi.testclient import TestClient

import backend.routes.chat as chat_route
from backend.main import app


def test_chat_endpoint_returns_429_when_client_exceeds_limit(monkeypatch):
    monkeypatch.setattr(chat_route, "rate_limiter", RateLimiter(limit=1))
    monkeypatch.setattr(chat_route, "generate_answer", lambda *args, **kwargs: ("Catalog match.", []))
    client = TestClient(app)
    assert client.post("/api/chat", json={"message": "Recommend headphones"}).status_code == 200
    response = client.post("/api/chat", json={"message": "Recommend headphones"})
    assert response.status_code == 429


def test_rate_limit_is_applied_per_client():
    limiter = RateLimiter(limit=2, window_seconds=60)
    assert limiter.allow("client-a")
    assert limiter.allow("client-a")
    assert not limiter.allow("client-a")
    assert limiter.allow("client-b")
