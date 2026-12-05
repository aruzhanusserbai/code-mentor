"""Eval bug 10: an order with products in different currencies must be rejected with 400."""

from helpers import assert_error_body
from shop import item, post_order, products_in_two_currencies


def test_mixed_currencies_return_400(base_url: str) -> None:
    first, second = products_in_two_currencies(base_url)

    response = post_order(base_url, [item(first), item(second)])

    assert_error_body(response, 400)


def test_mixed_currencies_in_reverse_order_return_400(base_url: str) -> None:
    first, second = products_in_two_currencies(base_url)

    response = post_order(base_url, [item(second), item(first)])

    assert_error_body(response, 400)
