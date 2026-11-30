"""Eval bug 11: GET /orders lists every order exactly once."""

from collections import Counter

from shop import create_order, item, list_orders, products_in_one_currency


def test_order_with_several_items_is_listed_once(base_url: str) -> None:
    first, second = products_in_one_currency(base_url, 2)
    created = create_order(base_url, [item(first), item(second)])

    ids = [order["id"] for order in list_orders(base_url)]

    assert ids.count(created["id"]) == 1, f"order {created['id']} is listed {ids.count(created['id'])} times"


def test_order_ids_in_the_list_are_unique(base_url: str) -> None:
    first, second, third = products_in_one_currency(base_url, 3)
    create_order(base_url, [item(first), item(second), item(third)])

    ids = [order["id"] for order in list_orders(base_url)]

    duplicates = {order_id: count for order_id, count in Counter(ids).items() if count > 1}
    assert not duplicates, f"orders listed more than once (id: times): {duplicates}"
