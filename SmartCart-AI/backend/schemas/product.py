from pydantic import BaseModel, ConfigDict, Field


class Product(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str
    name: str
    category: str
    description: str
    price: float = Field(ge=0)
    rating: float = Field(ge=0, le=5)
    stock: int = Field(ge=0)
    image_url: str
    specifications: dict[str, str]
