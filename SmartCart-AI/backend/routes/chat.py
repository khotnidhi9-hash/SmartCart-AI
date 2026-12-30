import json
import logging

from fastapi import APIRouter, HTTPException, Request

from backend.ai.gemini_client import GeminiUnavailable, InvalidModelResponse, generate_answer
from backend.ai.product_context import find_relevant_products, serialize_product_context
from backend.config import settings
from backend.schemas.chat import ChatRequest, ChatResponse, RecommendedProduct
from backend.schemas.product import Product
from backend.services.product_service import product_service
from backend.services.rate_limiter import RateLimiter

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api", tags=["chat"])
rate_limiter = RateLimiter(settings.max_requests_per_minute)
SAFE_NOT_FOUND = "I couldn't find verified information about that in our product catalog."


def _response_products(products: list[Product]) -> list[RecommendedProduct]:
    return [
        RecommendedProduct(product_id=item.id, name=item.name, price=item.price)
        for item in products
    ]


@router.post("/chat", response_model=ChatResponse)
def chat(body: ChatRequest, request: Request) -> ChatResponse:
    message = body.message.strip()
    if not message or len(message) > settings.max_input_chars:
        raise HTTPException(status_code=400, detail="Enter a message within the allowed length.")
    client_id = request.client.host if request.client else "unknown"
    if not rate_limiter.allow(client_id):
        raise HTTPException(status_code=429, detail="Too many requests. Please try again shortly.")
    products = product_service.all()
    relevant = find_relevant_products(message, products)
    history = [
        {"role": turn.role, "content": turn.content}
        for turn in body.history[-settings.max_chat_history:]
    ] if settings.max_chat_history else []
    available_context_chars = max(0, settings.max_input_chars - len(message) - 100)
    context = serialize_product_context(relevant, available_context_chars)
    if not context or context == "[]":
        return ChatResponse(success=True, reply=SAFE_NOT_FOUND, recommended_products=[])
    context_products = [Product.model_validate(item) for item in json.loads(context)]
    while history and len("\n".join(turn["content"] for turn in history)) + len(context) + len(message) > settings.max_input_chars:
        history.pop(0)
    try:
        reply, recommendations = generate_answer(message, history, context_products, context)
    except GeminiUnavailable as exc:
        logger.info("Chat request could not be completed: %s", str(exc))
        raise HTTPException(status_code=503, detail=str(exc)) from exc
    except InvalidModelResponse:
        return ChatResponse(success=True, reply=SAFE_NOT_FOUND, recommended_products=[])
    verified = {item.id for item in context_products}
    if any(item.id not in verified for item in recommendations):
        logger.warning("Rejected a recommendation outside the retrieved product context.")
        return ChatResponse(success=True, reply=SAFE_NOT_FOUND, recommended_products=[])
    return ChatResponse(
        success=True,
        reply=reply,
        recommended_products=_response_products(recommendations),
    )
