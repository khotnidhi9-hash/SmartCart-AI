from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class RecommendedProduct(BaseModel):
    model_config = ConfigDict(extra="forbid")

    product_id: str
    name: str
    price: float = Field(ge=0)


class ChatTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=6000)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    message: str = Field(min_length=1, max_length=6000)
    history: list[ChatTurn] = Field(default_factory=list, max_length=20)


class ChatResponse(BaseModel):
    success: bool
    reply: str
    recommended_products: list[RecommendedProduct]
