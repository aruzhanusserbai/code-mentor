"""Eval bug 13: a rejected order must not be saved, not even partly."""

from helpers import assert_error_body
from shop import item, list_orders, missing_product_id, post_order, products_in_one_currency


def test_rejected_order_is_not_saved(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)
    unknown = {"productId": missing_product_id(base_url), "quantity": 1}
    before = list_orders(base_url)

    response = post_order(base_url, [item(product), unknown])

    assert_error_body(response, 400)
    after = list_orders(base_url)
    new_orders = [order for order in after if order["id"] not in {o["id"] for o in before}]
    assert not new_orders, f"the rejected order was saved anyway: {new_orders}"
