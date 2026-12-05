"""Eval bug 12: GET /orders is ordered by id, oldest first."""

from shop import create_order, item, list_orders, products_in_one_currency


def test_orders_are_listed_by_ascending_id(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)
    create_order(base_url, [item(product)])
    create_order(base_url, [item(product)])

    ids = [order["id"] for order in list_orders(base_url)]

    assert ids == sorted(ids), f"expected ids in ascending order, got {ids}"


def test_newer_order_comes_after_older_one(base_url: str) -> None:
    (product,) = products_in_one_currency(base_url, 1)
    older = create_order(base_url, [item(product)])
    newer = create_order(base_url, [item(product)])

    ids = [order["id"] for order in list_orders(base_url)]

    assert ids.index(older["id"]) < ids.index(newer["id"]), f"got ids {ids}"
