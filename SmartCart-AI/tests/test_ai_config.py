import pytest

from types import SimpleNamespace

import pytest

from backend.ai.gemini_client import GeminiUnavailable, InvalidModelResponse, generate_answer
from backend.config import Settings
from backend.services.product_service import product_service


def test_missing_api_key_is_reported_without_network_request():
    config = Settings(
        gemini_api_key="",
        gemini_model="gemini-3.1-flash-lite",
        max_output_tokens=500,
        max_input_chars=6000,
        max_requests_per_minute=10,
        max_chat_history=5,
        ai_temperature=0.2,
    )
    product = product_service.get("P001")
    assert product is not None
    with pytest.raises(GeminiUnavailable, match="not configured"):
        generate_answer("Recommend a laptop", [], [product], "[]", config)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        config.validate_startup()


def test_gemini_recommendation_ids_are_resolved_to_catalog_records(monkeypatch):
    product = product_service.get("P001")
    assert product is not None

    class FakeModels:
        def generate_content(self, **kwargs):
            return SimpleNamespace(
                text='{"reply":"A good match is available.","recommended_product_ids":["P001"]}'
            )

    monkeypatch.setattr(
        "backend.ai.gemini_client.genai.Client",
        lambda **kwargs: SimpleNamespace(models=FakeModels()),
    )
    reply, recommendations = generate_answer(
        "Recommend a laptop", [], [product], '[{"id":"P001"}]'
    )
    assert reply == "A good match is available."
    assert recommendations == [product]


def test_invalid_model_recommendation_is_rejected(monkeypatch):
    product = product_service.get("P001")
    assert product is not None

    class FakeModels:
        def generate_content(self, **kwargs):
            return SimpleNamespace(
                text='{"reply":"Try this.","recommended_product_ids":["P999"]}'
            )

    monkeypatch.setattr(
        "backend.ai.gemini_client.genai.Client",
        lambda **kwargs: SimpleNamespace(models=FakeModels()),
    )
    with pytest.raises(InvalidModelResponse):
        generate_answer("Recommend a laptop", [], [product], '[{"id":"P001"}]')


def test_invalid_model_json_is_rejected(monkeypatch):
    product = product_service.get("P001")
    assert product is not None

    class FakeModels:
        def generate_content(self, **kwargs):
            return SimpleNamespace(text="This is not JSON.")

    monkeypatch.setattr(
        "backend.ai.gemini_client.genai.Client",
        lambda **kwargs: SimpleNamespace(models=FakeModels()),
    )
    with pytest.raises(InvalidModelResponse):
        generate_answer("Recommend a laptop", [], [product], '[{"id":"P001"}]')
