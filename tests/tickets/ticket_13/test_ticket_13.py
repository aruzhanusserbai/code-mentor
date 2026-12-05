"""Eval bug 13: a rejected order must not be saved, not even partly."""

from helpers import assert_error_body
from shop import item, list_orders, post_order, products


def test_rejected_order_is_not_saved(base_url: str) -> None:
    product = products(base_url)[0]
    too_many = product["stock"] + 1000000
    before = list_orders(base_url)

    response = post_order(base_url, [item(product, quantity=1), item(product, quantity=too_many)])

    assert_error_body(response, 400)
    after = list_orders(base_url)
    new_orders = [order for order in after if order["id"] not in {o["id"] for o in before}]
    assert not new_orders, f"the rejected order was saved anyway: {new_orders}"
