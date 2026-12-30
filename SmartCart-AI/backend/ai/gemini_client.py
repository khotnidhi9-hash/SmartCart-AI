import json
import logging
import re

from google import genai
from google.genai import types
from pydantic import BaseModel, ConfigDict, Field, ValidationError

from backend.ai.prompts import SYSTEM_INSTRUCTION
from backend.config import Settings, settings
from backend.schemas.product import Product

logger = logging.getLogger(__name__)


class GeminiUnavailable(Exception):
    pass


class InvalidModelResponse(Exception):
    pass


class ModelAnswer(BaseModel):
    model_config = ConfigDict(extra="forbid")

    reply: str = Field(min_length=1, max_length=3000)
    recommended_product_ids: list[str] = Field(default_factory=list, max_length=8)


def generate_answer(
    message: str,
    history: list[dict[str, str]],
    products: list[Product],
    product_context: str,
    config: Settings = settings,
) -> tuple[str, list[Product]]:
    if not config.gemini_api_key:
        raise GeminiUnavailable("AI shopping assistant is not configured.")
    catalog = {product.id: product for product in products}
    history_text = "\n".join(f"{turn['role']}: {turn['content']}" for turn in history)
    prompt = (
        f"Verified product catalog (JSON):\n"
        f"{product_context}\n"
        f"Recent conversation:\n{history_text}\n"
        f"Customer message:\n{message}"
    )
    try:
        client = genai.Client(
            api_key=config.gemini_api_key,
            http_options=types.HttpOptions(timeout=30_000),
        )
        response = client.models.generate_content(
            model=config.gemini_model,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION,
                temperature=config.ai_temperature,
                max_output_tokens=config.max_output_tokens,
                response_mime_type="application/json",
            ),
        )
    except Exception as exc:
        logger.warning("Gemini service request failed (%s).", type(exc).__name__)
        raise GeminiUnavailable("The AI shopping assistant is temporarily unavailable.") from exc

    try:
        raw = response.text
        if not isinstance(raw, str) or not raw:
            raise ValueError("The model returned an empty response.")
        answer = ModelAnswer.model_validate_json(raw)
        if re.search(r"\bP\d+\b", answer.reply, flags=re.IGNORECASE):
            raise ValueError("The model included product IDs in free-form text.")
        if any(product_id not in catalog for product_id in answer.recommended_product_ids):
            raise ValueError("The model recommended a product outside the supplied catalog.")
        recommended = [catalog[item_id] for item_id in dict.fromkeys(answer.recommended_product_ids)]
        if any(product.stock <= 0 for product in recommended):
            raise ValueError("The model recommended an out-of-stock product.")
        return answer.reply, recommended
    except (ValidationError, ValueError) as exc:
        logger.warning("Gemini response validation failed (%s).", type(exc).__name__)
        raise InvalidModelResponse("The model returned an answer that could not be verified.") from exc
