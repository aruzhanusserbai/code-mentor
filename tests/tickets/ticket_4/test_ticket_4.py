"""Eval bug 04: an item without quantity must be rejected with 400."""

from helpers import assert_error_body
from shop import post_order, products_in_one_currency


def test_missing_quantity_returns_400(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    response = post_order(base_url, [{"productId": product["id"]}])

    assert_error_body(response, 400)


def test_null_quantity_returns_400(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    response = post_order(base_url, [{"productId": product["id"], "quantity": None}])

    assert_error_body(response, 400)
