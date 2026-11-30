"""Eval bug 14: orders use the field names from the contract (camelCase)."""

from shop import create_order, item, products_in_one_currency


def test_valid_order_is_created(base_url: str) -> None:
    first, second = products_in_one_currency(base_url, 2)

    order = create_order(base_url, [item(first, 2), item(second)])

    assert len(order["items"]) == 2


def test_order_fields_match_the_contract(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    order = create_order(base_url, [item(product)])

    assert set(order) == {"id", "status", "currency", "total", "createdAt", "items"}
    assert set(order["items"][0]) == {"productId", "productName", "quantity", "unitPrice"}
