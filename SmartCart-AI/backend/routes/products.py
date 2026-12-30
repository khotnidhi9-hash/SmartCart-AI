from fastapi import APIRouter, HTTPException, Query

from backend.schemas.product import Product
from backend.services.product_service import product_service

router = APIRouter(prefix="/api", tags=["products"])


@router.get("/products", response_model=list[Product])
def list_products(
    q: str = Query(default="", max_length=200),
    category: str | None = Query(default=None, max_length=100),
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
) -> list[Product]:
    return product_service.search(q, category, min_price, max_price)


@router.get("/products/{product_id}", response_model=Product)
def get_product(product_id: str) -> Product:
    product = product_service.get(product_id)
    if product is None:
        raise HTTPException(status_code=404, detail="Product not found.")
    return product


@router.get("/categories", response_model=list[str])
def list_categories() -> list[str]:
    return product_service.categories()


@router.get("/search", response_model=list[Product])
def search_products(q: str = Query(default="", min_length=1, max_length=200)) -> list[Product]:
    return product_service.search(q)
