"""Eval bug 07: an order with an unknown product is a bad request (400), not 404."""

from helpers import assert_error_body
from shop import item, missing_product_id, post_order, products_in_one_currency


def test_unknown_product_returns_400(base_url: str) -> None:
    response = post_order(base_url, [{"productId": missing_product_id(base_url), "quantity": 1}])

    assert_error_body(response, 400)


def test_unknown_product_after_a_valid_one_returns_400(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)
    unknown = {"productId": missing_product_id(base_url), "quantity": 1}

    response = post_order(base_url, [item(product), unknown])

    assert_error_body(response, 400)
