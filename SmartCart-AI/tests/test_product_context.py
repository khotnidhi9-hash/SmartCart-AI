from backend.ai.product_context import find_relevant_products
from backend.services.product_service import product_service


def test_budget_only_suggestion_returns_only_affordable_in_stock_products():
    results = find_relevant_products("Suggest products under 5000", product_service.all())
    assert results
    assert all(product.price <= 5000 and product.stock > 0 for product in results)


def test_specific_product_request_does_not_get_unrelated_budget_matches():
    results = find_relevant_products("Suggest a laptop under 5000", product_service.all())
    assert results == []
