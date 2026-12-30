import json
from pathlib import Path

from pydantic import ValidationError

from backend.schemas.product import Product

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PRODUCTS_PATH = PROJECT_ROOT / "data" / "products.json"


class ProductService:
    def __init__(self, path: Path = PRODUCTS_PATH) -> None:
        self.path = path

    def all(self) -> list[Product]:
        try:
            raw_products = json.loads(self.path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise RuntimeError("The product catalog could not be loaded.") from exc
        if not isinstance(raw_products, list):
            raise RuntimeError("The product catalog must contain a JSON array.")
        try:
            return [Product.model_validate(item) for item in raw_products]
        except ValidationError as exc:
            raise RuntimeError("The product catalog contains invalid product data.") from exc

    def get(self, product_id: str) -> Product | None:
        return next((item for item in self.all() if item.id.lower() == product_id.lower()), None)

    def categories(self) -> list[str]:
        return sorted({item.category for item in self.all()})

    def search(
        self,
        query: str = "",
        category: str | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
    ) -> list[Product]:
        terms = [term for term in query.lower().split() if term]
        result = []
        for product in self.all():
            searchable = " ".join(
                [product.name, product.category, product.description, *product.specifications.values()]
            ).lower()
            if terms and not all(term in searchable for term in terms):
                continue
            if category and product.category.lower() != category.lower():
                continue
            if min_price is not None and product.price < min_price:
                continue
            if max_price is not None and product.price > max_price:
                continue
            result.append(product)
        return result


product_service = ProductService()
