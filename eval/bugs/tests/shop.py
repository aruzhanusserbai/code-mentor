"""Small HTTP helpers shared by the eval bug tests."""

import json
from decimal import Decimal

import requests

TIMEOUT_SECONDS = 5


def get_json(response: requests.Response) -> object:
    # Decimal keeps money values exact (no float rounding in comparisons).
    return json.loads(response.text, parse_float=Decimal)


def products(base_url: str) -> list[dict]:
    return get_json(requests.get(f"{base_url}/products", timeout=TIMEOUT_SECONDS))


def products_in_one_currency(base_url: str, count: int) -> list[dict]:
    """Return `count` different products that share a currency."""
    by_currency: dict[str, list[dict]] = {}
    for product in products(base_url):
        by_currency.setdefault(product["currency"], []).append(product)
    for same_currency in by_currency.values():
        if len(same_currency) >= count:
            return same_currency[:count]
    raise AssertionError(f"need {count} products with the same currency")


def products_in_two_currencies(base_url: str) -> tuple[dict, dict]:
    """Return two products with different currencies."""
    first_by_currency: dict[str, dict] = {}
    for product in products(base_url):
        first_by_currency.setdefault(product["currency"], product)
    if len(first_by_currency) < 2:
        raise AssertionError("need products in at least two currencies")
    first, second = list(first_by_currency.values())[:2]
    return first, second


def missing_product_id(base_url: str) -> int:
    return max(product["id"] for product in products(base_url)) + 1000


def post_order(base_url: str, items: list[dict]) -> requests.Response:
    return requests.post(f"{base_url}/orders", json={"items": items}, timeout=TIMEOUT_SECONDS)


def create_order(base_url: str, items: list[dict]) -> dict:
    response = post_order(base_url, items)
    assert response.status_code == 201, f"expected 201, got {response.status_code}: {response.text}"
    return get_json(response)


def list_orders(base_url: str) -> list[dict]:
    response = requests.get(f"{base_url}/orders", timeout=TIMEOUT_SECONDS)
    assert response.status_code == 200, f"expected 200, got {response.status_code}: {response.text}"
    return get_json(response)


def item(product: dict, quantity: int = 1) -> dict:
    return {"productId": product["id"], "quantity": quantity}
