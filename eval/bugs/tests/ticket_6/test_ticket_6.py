"""Eval bug 06: a created order must be answered with 201 Created."""

from shop import item, post_order, products_in_one_currency


def test_create_order_returns_201(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    response = post_order(base_url, [item(product)])

    assert response.status_code == 201, f"expected 201, got {response.status_code}: {response.text}"
    assert response.json()["status"] == "CREATED"
