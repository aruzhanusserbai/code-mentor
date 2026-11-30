"""Eval bug 03: item quantity below 1 must be rejected with 400."""

from helpers import assert_error_body
from shop import item, post_order, products_in_one_currency


def test_zero_quantity_returns_400(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    response = post_order(base_url, [item(product, 0)])

    assert_error_body(response, 400)


def test_negative_quantity_returns_400(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)

    response = post_order(base_url, [item(product, -1)])

    assert_error_body(response, 400)
