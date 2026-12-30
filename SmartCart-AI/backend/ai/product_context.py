import json
import re

from backend.schemas.product import Product


def find_relevant_products(message: str, products: list[Product], limit: int = 8) -> list[Product]:
    budget_match = re.search(
        r"\b(?:under|below|less than|up to|upto|within(?: a)? budget(?: of)?)\s*(?:₹|rs\.?\s*)?([\d,]+)",
        message,
        flags=re.IGNORECASE,
    )
    budget = int(budget_match.group(1).replace(",", "")) if budget_match else None
    category_hint = (
        "Laptops"
        if re.search(r"\b(laptops?|notebooks?|computers?)\b", message, re.IGNORECASE)
        else None
    )
    words = [word for word in message.lower().split() if len(word) > 2]
    if not words:
        return []
    scored: list[tuple[int, Product]] = []
    has_catalog_match = False
    for product in products:
        if category_hint and product.category != category_hint:
            continue
        searchable = " ".join(
            [product.name, product.category, product.description, *product.specifications.values()]
        ).lower()
        score = sum(1 for word in words if word in searchable)
        has_catalog_match = has_catalog_match or score > 0
        if "headphone" in message.lower() and any(
            label in product.name.lower() for label in ("headphone", "earbud")
        ):
            score += 1
        if score and (budget is None or product.price <= budget):
            scored.append((score, product))
    if (
        not scored
        and not has_catalog_match
        and budget is not None
        and re.search(r"\b(recommend|suggest|options?|products?)\b", message, re.IGNORECASE)
    ):
        affordable = [product for product in products if product.price <= budget and product.stock > 0]
        affordable.sort(key=lambda product: product.price)
        return affordable[:limit]
    scored.sort(key=lambda item: (-item[0], item[1].price))
    return [product for _, product in scored[:limit]]


def serialize_product_context(products: list[Product], max_chars: int) -> str:
    records = []
    for product in products:
        record = product.model_dump(mode="json")
        candidate = json.dumps(records + [record], ensure_ascii=True)
        if len(candidate) > max_chars:
            break
        records.append(record)
    return json.dumps(records, ensure_ascii=True)
